#include "core/living_world.h"
#include "core/mission_state.h"
#include "data/unit_data.h"
#include <stdio.h>
#include <stdlib.h>

/* The immutable world is shared by all saves. Resolve a single layer of
   non-overlapping changes and tracks on top of the composed town terrain. */
int btp_area_contains(const BtpAdventure *a,const BtpArea *p,const BtpScene *m,unsigned x,unsigned y)
{
    return p->world==m->world && (p->world || &a->maps[p->map]==m) &&
        x-p->x<p->width && y-p->y<p->height;
}
const BtpSceneTile *btp_living_tile(const BtpAdventure *a,const BtpState *s,const BtpScene *m,int x,int y)
{
    const BtpSceneTile *base=btp_scene_tile(a,m,x,y);
    const BtpLivingState *v=&s->living;
    if (!base || !v->enabled) return base;
    unsigned wx=(unsigned)((int)m->origin_x+x),wy=(unsigned)((int)m->origin_y+y);
    for (unsigned i=0;i<a->change_count;++i)
        if (v->changed[i] && btp_area_contains(a,&a->changes[i].area,m,wx,wy)) return &a->tiles[a->changes[i].tile];
    for (unsigned i=0;i<a->actor_count;++i) {
        const BtpWorldActor *u=&a->actors[i];
        const uint16_t *at=u->stops[v->stop[i]];
        /* A blocked stop can lag the clock. Use the actual stop for both
           position and pose so waiting and reloading cannot flip the actor. */
        if (v->active[i] && u->world==m->world && at[0]==wx && at[1]==wy)
            return &a->tiles[u->stop_tiles[v->stop[i]]];
    }
    return base;
}
/* Work in composed tile coordinates, including the next sector. A bridge,
   island or dry terrain change supplies its own shoreline at the visible edge. */
int btp_living_deep(const BtpAdventure *a,const BtpState *s,const BtpScene *m,int x,int y)
{
    if (!m->world) return 0;
    int radius=(int)a->worlds[m->world-1].wading_tiles;
    if (!radius) return 0;
    const BtpSceneTile *center=btp_living_tile(a,s,m,x,y);
    if (!center || center->terrain!=2) return 0;
    for (int dy=-radius;dy<=radius;++dy) {
        int reach=radius-abs(dy);
        for (int dx=-reach;dx<=reach;++dx) {
            const BtpSceneTile *t=btp_living_tile(a,s,m,x+dx,y+dy);
            if (t && t->terrain!=2 && t->terrain!=4) return 0;
        }
    }
    return 1;
}

void btp_living_rules(const BtpAdventure *a,const BtpState *s,const BtpScene *m,BtpMap *out)
{
    *out=m->rules;
    int wading=m->world && a->worlds[m->world-1].wading_tiles;
    if (!s->living.enabled && !wading) return;
    if (wading) out->authored=2; /* Value 14 denotes deep water only on this rule map. */
    for (int y=0;y<out->height;++y) for (int x=0;x<out->width;++x) {
        uint8_t rule=btp_scene_rule(btp_living_tile(a,s,m,x,y));
        out->tiles[y*out->width+x]=(rule==15 && wading && btp_living_deep(a,s,m,x,y)) ? 14 : rule;
    }
}
/* Coordinates here are already in cells. Ground, water depth and the
   whole chassis footprint must agree across the exploration and battle maps. */
BtpBlock btp_living_ground(const BtpAdventure *a,const BtpState *s,const BtpScene *m,int x,int y,unsigned drive)
{
    for (int side=0;side<=(drive!=0);++side) {
        const BtpSceneTile *t=btp_living_tile(a,s,m,x+side,y);
        if (!t || t->terrain==4) return BTP_WALL;
        if (t->terrain==2 && drive!=4 && btp_living_deep(a,s,m,x+side,y)) return BTP_WATER;
        if (drive>1 && !btp_vehicle_terrain(drive-1,btp_scene_rule(t))) return BTP_WALL;
    }
    return BTP_CLEAR;
}
int btp_living_stand(const BtpAdventure *a,const BtpState *s,const BtpScene *m,int x,int y,unsigned drive)
{
    if (!s->living.enabled && (!m->world || !a->worlds[m->world-1].wading_tiles)) {
        if (!btp_scene_stand(m,x,y,drive!=0)) return 0;
        return drive<=1 || (btp_vehicle_terrain(drive-1,btp_map_tile(&m->rules,x/2,y/2)) &&
            btp_vehicle_terrain(drive-1,btp_map_tile(&m->rules,x/2+1,y/2)));
    }
    if (x<0 || y<0 || x>=2*m->rules.width-2 || y>=2*m->rules.height-(drive ? 2 : 0)) return 0;
    return btp_living_ground(a,s,m,drive ? x/2 : (x+1)/2,y/2,drive)==BTP_CLEAR;
}
static int touches(const BtpAdventure *a,const BtpScene *m,const BtpArea *p,int x,int y,int mech)
{
    /* The leader can have crossed a sector before an outer follower. */
    x+=(int)(m->origin_x*2);y+=(int)(m->origin_y*2);
    if (x<0 || y<0) return 0;
    unsigned tx=(unsigned)(x+!mech)/2,ty=(unsigned)y/2;
    return btp_area_contains(a,p,m,tx,ty) || (mech && btp_area_contains(a,p,m,tx+1,ty));
}
/* Protect both the tactical occupants and the compact return formation.
   A train must never strand a retreating party inside its new footprint. */
static int occupied(const BtpState *s,const BtpResources *r,const BtpArea *p,int x,int y)
{
    const BtpAdventure *a=btp_adventure(r);const BtpScene *m=&a->maps[s->event.map];
    if (s->event.phase==BTP_EVENT_FIGHTING || s->battle_mission.active) {
        for (unsigned i=0;i<s->combat.count;++i) {
            const BtpCombatUnit *u=&s->combat.unit[i];
            if (u->record[0]!=255 && touches(a,m,p,u->x,u->y,!u->infantry)) return 1;
        }
        m=&a->maps[s->event.return_map];x=s->campaign.return_x;y=s->campaign.return_y;
    }
    unsigned people=0,mechs=0;
    for (unsigned i=0;i<8;++i) if (s->party.people[i][0]!=255 && s->party.people[i][12]>=8) {
        if (touches(a,m,p,x+r->combat.formation_x[people],y+r->combat.formation_y[people],0)) return 1;
        ++people;
    }
    for (unsigned i=0;i<4;++i) {
        const uint8_t *record=i ? s->party.mechs[i-1] : s->campaign.mech;
        if (record[0]==255) continue;
        if (touches(a,m,p,x+r->combat.mech_formation_x[mechs],y+r->combat.mech_formation_y[mechs],1)) return 1;
        ++mechs;
    }
    return 0;
}
static BtpArea stop_area(const BtpWorldActor *u,unsigned stop)
{
    return (BtpArea){BTP_SCENES,u->world,u->stops[stop][0],u->stops[stop][1],1,1};
}
unsigned btp_living_contact(const BtpState *s,const BtpResources *r,int x,int y)
{
    const BtpAdventure *a=btp_adventure(r);
    for (unsigned i=0;i<a->actor_count;++i) {
        const BtpWorldActor *u=&a->actors[i];
        if (!s->living.active[i] || u->event==BTP_EVENT_NODES || u->world!=s->event.planet) continue;
        BtpArea p=stop_area(u,s->living.stop[i]);
        if (occupied(s,r,&p,x,y)) return u->event;
    }
    return BTP_EVENT_NODES;
}
int btp_living_edit(BtpState *s,const BtpResources *r,const BtpEventNode *e)
{
    const BtpAdventure *a=btp_adventure(r);BtpLivingState *v=&s->living;
    unsigned i=e->argument;
    if (e->op==BTP_EVENT_TERRAIN) {
        if (v->changed[i]==e->value) return 1;
        if (occupied(s,r,&a->changes[i].area,s->x_half,s->y_half)) return 0;
        v->changed[i]=(uint8_t)e->value;
    } else {
        if (v->active[i]==e->value) return 1;
        const BtpWorldActor *u=&a->actors[i];
        unsigned k=e->value ? v->minutes/u->period%u->count : v->stop[i];
        BtpArea p=stop_area(u,k);
        if (occupied(s,r,&p,s->x_half,s->y_half)) return 0;
        v->stop[i]=(uint8_t)k;
        v->active[i]=(uint8_t)e->value;
    }
    return 1;
}
int btp_living_advance(BtpState *s,const BtpResources *r,unsigned minutes)
{
    BtpLivingState *v=&s->living;if (!v->enabled) return 1;
    if (minutes>BTP_TIME_LIMIT-v->minutes) return 0;
    v->minutes+=minutes;
    const BtpAdventure *a=btp_adventure(r);
    /* Sample the timetable directly, even for inactive planets. No loop
       proportional to journey duration. Occupied stops are retried next tick. */
    for (unsigned i=0;i<a->actor_count;++i) if (v->active[i]) {
        const BtpWorldActor *u=&a->actors[i];unsigned k=v->minutes/u->period%u->count;
        if (v->stop[i]==k) continue;
        BtpArea p=stop_area(u,k),old=stop_area(u,v->stop[i]);
        if (!occupied(s,r,&p,s->x_half,s->y_half) && !occupied(s,r,&old,s->x_half,s->y_half))
            v->stop[i]=(uint8_t)k;
    }
    return 1;
}
unsigned btp_living_due(BtpState *s,const BtpAdventure *a)
{
    unsigned first=BTP_WORLD_EVENTS;
    for (unsigned i=0;i<a->schedule_count;++i)
        if (!s->living.fired[i] && a->schedule[i].minute<=s->living.minutes &&
            (first==BTP_WORLD_EVENTS || a->schedule[i].minute<a->schedule[first].minute)) first=i;
    if (first==BTP_WORLD_EVENTS) return BTP_EVENT_NODES;
    s->living.fired[first]=1;return a->schedule[first].event;
}
int btp_living_valid(const BtpState *s,const BtpAdventure *a)
{
    const BtpLivingState *v=&s->living;
    if (v->enabled!=a->living || v->minutes>BTP_TIME_LIMIT) return 0;
    if (!v->enabled) return 1;
    for (unsigned i=0;i<BTP_TERRAIN_CHANGES;++i) if (v->changed[i]>(i<a->change_count)) return 0;
    for (unsigned i=0;i<BTP_WORLD_ACTORS;++i)
        if (v->active[i]>(i<a->actor_count) || v->stop[i]>=(i<a->actor_count ? a->actors[i].count : 1u)) return 0;
    for (unsigned i=0;i<BTP_WORLD_EVENTS;++i)
        if (v->fired[i]>(i<a->schedule_count && a->schedule[i].minute<=v->minutes)) return 0;
    for (unsigned i=0;i<BTP_COMBAT_GROUPS;++i) {
        const BtpCombatGroup *g=&a->groups[i];
        if (v->stock[i]>g->stock || (g->finite && (g->stock-v->stock[i])%g->count)) return 0;
        if (g->finite && (s->battle_mission.deployed&(UINT64_C(1)<<i)) && v->stock[i]==g->stock) return 0;
    }
    return 1;
}
const char *btp_living_title(const BtpAdventure *a,const BtpState *s,const char *name,char title[64])
{
    if (!s->living.enabled) return name;
    unsigned minutes=s->living.minutes;
    for (unsigned i=0;i<a->region_count;++i)
        if (btp_mission_region(s,a,i)) { name=a->regions[i].name;break; }
    snprintf(title,64,"D%u %02u:%02u %.22s",minutes/1440+1,minutes/60%24,minutes%60,name);
    return title;
}
