#include "core/living_world.h"
#include "core/battle_mission.h"
#include "core/combat.h"
#include "core/contracts.h"
#include "core/party.h"
#include "core/authored_services.h"
#include "data/unit_data.h"
#include <stdlib.h>
#include <string.h>

/* Groups own fixed combat IDs. Repeatable reserves reuse their own defeated
   slots. A named reserve keeps its current generation across sorties. */
static unsigned first_id(const BtpAdventure *a,unsigned group)
{
    unsigned battle=a->groups[group].battle,id=12+a->battles[battle].count;
    for (unsigned i=0;i<group;++i) if (a->groups[i].battle==battle) id+=a->groups[i].count;
    return id;
}
static unsigned group_for(const BtpAdventure *a,unsigned battle,unsigned id)
{
    for (unsigned i=0;i<a->group_count;++i) if (a->groups[i].battle==battle) {
        unsigned first=first_id(a,i);
        if (id>=first && id<first+a->groups[i].count) return i;
    }
    return BTP_COMBAT_GROUPS;
}
unsigned btp_battle_side(const BtpState *s,const BtpAdventure *a,unsigned index)
{
    (void)a;
    if (index<s->combat.friends) return BTP_SIDE_FRIENDLY;
    unsigned id=btp_combat_id(&s->combat,index);
    return s->battle_mission.active && id>=12 && id<24 ? s->battle_mission.sides[id-12] : BTP_SIDE_HOSTILE;
}
int btp_battle_hostile(const BtpState *s,unsigned actor,unsigned target)
{
    if (s->battle_mission.active && (btp_service_bay(s,btp_combat_id(&s->combat,actor)) ||
        btp_service_bay(s,btp_combat_id(&s->combat,target)))) return 0;
    if (!s->battle_mission.active) {
        unsigned friends=s->combat.friends ? s->combat.friends : 1u;
        return (actor<friends)!=(target<friends);
    }
    unsigned from=btp_battle_side(s,NULL,actor),to=btp_battle_side(s,NULL,target);
    return from==BTP_SIDE_HOSTILE ? to!=BTP_SIDE_HOSTILE : from==BTP_SIDE_FRIENDLY && to==BTP_SIDE_HOSTILE;
}
unsigned btp_battle_hostiles(const BtpState *s)
{
    unsigned count=0;
    for (unsigned i=s->combat.friends;i<s->combat.count;++i)
        if (s->combat.unit[i].record[0]!=255 && btp_battle_side(s,NULL,i)==BTP_SIDE_HOSTILE) ++count;
    return count;
}
static BtpCombatUnit actor_unit(const BtpResources *r,const BtpMissionActor *actor)
{
    const BtpSceneEnemy *e=&actor->unit;BtpCombatUnit unit={.x=e->x,.y=e->y,.direction=6,.infantry=e->infantry};
    if (e->infantry) memcpy(unit.record,btp_adventure(r)->people[e->definition].record,17);
    else {
        memcpy(unit.record,r->roster.mechs[e->definition].record,125);
        /* Mission actors have no ownership/pilot alias into the player's party. */
        unit.record[121]=unit.record[122]=255;
    }
    return unit;
}
static int vacant(const BtpAdventure *a,const BtpState *s,const BtpScene *scene,const BtpCombatUnit *u,int x,int y)
{
    if (!btp_living_stand(a,s,scene,x,y,u->infantry ? 0u : 1u+btp_vehicle_kind(u->record))) return 0;
    for (unsigned i=0;i<s->combat.count;++i) {
        const BtpCombatUnit *other=&s->combat.unit[i];
        if (other!=u && !btp_service_bay(s,btp_combat_id(&s->combat,i)) && other->record[0]!=255 && y==other->y && abs(x-other->x)<1+!u->infantry+!other->infantry) return 0;
    }
    return 1;
}
static void reset_slot(BtpState *s,unsigned slot,unsigned id)
{
    BtpCombatState *c=&s->combat;
    btp_combat_forget_target(c,id);
    memset(c->enemy_orders[slot-1],255,12);
    if (slot==1) c->enemy_movement=255;
    else c->enemy_modes[slot-2]=255;
    c->enemy_fired[slot-1]=0;
    memset(c->path[slot],2,sizeof c->path[slot]);
    c->moved[slot]=c->path_index[slot]=c->walk[slot]=c->fallback[slot]=0;
    c->plan_direction[slot]=255;
    if (c->last_target==slot || c->last_attacker==slot) {
        c->last_event=c->flash=0;
        c->shot=(BtpShot){0};
    }
    s->battle_mission.seen_dead&=~(UINT32_C(1)<<id);
    s->battle_mission.waypoint[id-12]=0;
    s->aftermath.wrecks[id]=0;
}

static int place_actor(BtpState *s,const BtpResources *r,const BtpCombatGroup *g,unsigned member,
                       unsigned id,unsigned radius,int fresh)
{
    const BtpAdventure *a=btp_adventure(r);
    const BtpScene *scene=&a->maps[a->battles[g->battle].map];
    const BtpMissionActor *actor=&g->actors[member];
    BtpCombatUnit u=actor_unit(r,actor);
    unsigned resume_waypoint=0;
    if (actor->named && !fresh) {
        unsigned named=actor->named-1;
        const BtpTacticalCondition *c=&s->progress.condition[named];
        if (s->progress.units[named]==BTP_UNIT_WITHDRAWN && c->saved) {
            u.x=c->x;u.y=c->y;
            if (u.infantry) {
                u.record[14]=c->hull[0];u.record[15]=c->hull[1];
            } else {
                memcpy(u.record+17,c->hull,sizeof c->hull);
                memcpy(u.record+36,c->tuning,2);
                memcpy(u.record+117,c->tuning+2,3);
                memcpy(u.record+39,c->ammo,sizeof c->ammo);
                for (unsigned j=0;j<35;++j)
                    if (c->criticals[j/8]&(1u<<(j%8))) u.record[51+j]|=128;
            }
            /* Waypoints are local landmarks. A retreat resumes from the
               saved position and preserves every completed waypoint. */
            resume_waypoint=c->waypoint;
        }
    }
    unsigned slot=btp_combat_target(&s->combat,id);
    if (slot>=s->combat.count || s->combat.unit[slot].record[0]!=255) return 0;
    for (int distance=0;distance<=(int)radius;++distance)
        for (int dy=-distance;dy<=distance;++dy)
            for (int dx=-distance;dx<=distance;++dx) {
                if (abs(dx)!=distance && abs(dy)!=distance) continue;
                int x=(int)u.x+dx,y=(int)u.y+dy;
                if (!vacant(a,s,scene,&u,x,y)) continue;
                if (fresh) reset_slot(s,slot,id);
                u.x=(uint8_t)x;u.y=(uint8_t)y;
                s->combat.unit[slot]=u;
                s->battle_mission.units[id-12]=BTP_MEMBER_ALIVE;
                s->battle_mission.waypoint[id-12]=(uint8_t)resume_waypoint;
                if (actor->named) {
                    s->progress.units[actor->named-1]=BTP_UNIT_ACTIVE;
                    s->progress.condition[actor->named-1]=(BtpTacticalCondition){0};
                }
                return 1;
            }
    return 0;
}

static int recycled_wave_ready(const BtpState *s,const BtpCombatGroup *g,unsigned first)
{
    /* Round hooks have no partially executed orders. Wait for that
       boundary before assigning the previous wave's IDs to new units. */
    if (!g->repeatable || !s->battle_mission.in_hook || !s->battle_mission.stage) return 0;
    for (unsigned i=0;i<g->count;++i)
        if (s->battle_mission.units[first+i-12]!=BTP_MEMBER_DESTROYED) return 0;
    return 1;
}

static int reinforce(BtpState *s,const BtpResources *r,unsigned group,unsigned radius,int restoring)
{
    const BtpAdventure *a=btp_adventure(r);
    BtpBattleMissionState *m=&s->battle_mission;
    if (!a || !m->active || group>=a->group_count || radius>8 || a->groups[group].battle!=m->encounter) return 0;
    const BtpCombatGroup *g=&a->groups[group];
    unsigned first=first_id(a,group);
    int reuse=(m->deployed&(UINT64_C(1)<<group))!=0;
    if (reuse && !recycled_wave_ready(s,g,first)) return 0;
    if (g->finite && !restoring && s->living.stock[group]<g->count) return 0;
    /* A blocked final spawn cannot publish a partial wave or spend stock. */
    BtpState *candidate=malloc(sizeof *candidate);
    if (!candidate) return 0;
    *candidate=*s;
    int ok=1;
    for (unsigned i=0;i<g->count && ok;++i) {
        unsigned named=g->actors[i].named;
        if (named) {
            unsigned state=s->progress.units[named-1];
            if (state==BTP_UNIT_DISABLED) {
                candidate->battle_mission.units[first+i-12]=BTP_MEMBER_DISABLED;
                continue;
            }
            if (state==BTP_UNIT_ARRIVED || (state==BTP_UNIT_DESTROYED && !reuse)) {
                if (restoring) {
                    candidate->battle_mission.units[first+i-12]=state==BTP_UNIT_ARRIVED ? BTP_MEMBER_ARRIVED : BTP_MEMBER_DESTROYED;
                    candidate->battle_mission.seen_dead|=UINT32_C(1)<<(first+i);
                }
                continue;
            }
        }
        unsigned search=radius;
        if (named && s->progress.units[named-1]==BTP_UNIT_WITHDRAWN) search=4;
        ok=place_actor(candidate,r,g,i,first+i,search,reuse);
    }
    if (ok) {
        if (g->finite && !restoring) candidate->living.stock[group]=(uint16_t)(s->living.stock[group]-g->count);
        candidate->battle_mission.deployed|=UINT64_C(1)<<group;
        *s=*candidate;
    }
    free(candidate);
    return ok;
}

int btp_battle_reinforce(BtpState *s,const BtpResources *r,unsigned group,unsigned radius)
{
    return reinforce(s,r,group,radius,0);
}

unsigned btp_battle_unit_command(BtpState *s,const BtpResources *r,const BtpEventNode *e)
{
    const BtpAdventure *a=btp_adventure(r);
    if (!s->progress.enabled || !s->battle_mission.in_hook || e->argument>=a->tactical_count)
        return BTP_TRANSACTION_FAILED;
    const BtpTacticalUnit *u=&a->tactical[e->argument];
    const BtpCombatGroup *g=&a->groups[u->group];
    if (g->battle!=s->battle_mission.encounter || !u->rounds) return BTP_TRANSACTION_FAILED;
    unsigned id=first_id(a,u->group)+u->member;
    uint8_t *state=&s->progress.units[e->argument],*repair=&s->progress.repair[e->argument];
    if (e->value==BTP_UNIT_REPAIR) {
        if (*state!=BTP_UNIT_DISABLED) return BTP_TRANSACTION_FAILED;
        if (*repair) return BTP_TRANSACTION_UNCHANGED;
        *repair=(uint8_t)u->rounds;
    } else {
        if (*state==BTP_UNIT_DISABLED) return BTP_TRANSACTION_UNCHANGED;
        if (*state!=BTP_UNIT_ACTIVE) return BTP_TRANSACTION_FAILED;
        unsigned slot=btp_combat_target(&s->combat,id);
        if (slot>=s->combat.count || s->combat.unit[slot].record[0]==255) return BTP_TRANSACTION_FAILED;
        s->combat.unit[slot].record[0]=255;
        reset_slot(s,slot,id);
        s->battle_mission.units[id-12]=BTP_MEMBER_DISABLED;
        *state=BTP_UNIT_DISABLED;
    }
    return BTP_TRANSACTION_OK;
}

unsigned btp_battle_service(BtpState *s,const BtpResources *r,const BtpEventNode *e)
{
    const BtpAdventure *a=btp_adventure(r);
    if (!s->event.extended || !s->battle_mission.in_hook || btp_battle_practice(s,r)) return BTP_TRANSACTION_FAILED;
    unsigned order=(unsigned)(e-a->nodes)+1u,battle=s->battle_mission.encounter+1u;
    if (s->fleet.service_bay)
        return order==s->fleet.service_order && battle==s->fleet.service_battle ? BTP_TRANSACTION_UNCHANGED : BTP_TRANSACTION_FAILED;
    const BtpScene *scene=&a->maps[a->battles[battle-1].map];
    if (s->credits<e->value || !btp_scene_stand(scene,(int)e->x,(int)e->y,1)) return BTP_TRANSACTION_FAILED;
    unsigned chosen=4,price=0,hull=0;
    for (unsigned i=0;i<s->combat.friends;++i) {
        unsigned bay=btp_combat_id(&s->combat,i);
        const uint8_t *m=s->combat.unit[i].record;
        if (bay>=4 || m[0]==255 || btp_loaned_bay(s,bay) || (e->argument && bay+1!=e->argument)) continue;
        const BtpRosterMech *d=btp_roster_definition(&r->roster,m);
        uint8_t fixed[125];memcpy(fixed,m,125);btp_restore_chassis(fixed);
        if (d && memcmp(fixed,m,125) && (chosen==4 || d->price>price)) {
            chosen=bay;price=d->price;hull=(unsigned)(d-r->roster.mechs)+1;
        }
    }
    if (chosen==4) return BTP_TRANSACTION_FAILED;
    s->credits-=e->value;s->fleet.service_bay=(uint8_t)(chosen+1);
    s->fleet.service_hull=(uint16_t)hull;s->fleet.service_order=(uint16_t)order;
    s->fleet.service_left=(uint8_t)e->count;s->fleet.service_battle=(uint8_t)battle;
    return BTP_TRANSACTION_OK;
}

static void service_round(BtpState *s,const BtpResources *r)
{
    BtpFleetState *f=&s->fleet;
    if (!f->service_bay || f->service_battle!=s->battle_mission.encounter+1) return;
    if (f->service_left>1) { --f->service_left;return; }
    unsigned slot=btp_combat_target(&s->combat,f->service_bay-1u);
    if (slot>=s->combat.count) return;
    BtpCombatUnit *u=&s->combat.unit[slot];
    const BtpAdventure *a=btp_adventure(r);
    const BtpEventNode *e=&a->nodes[f->service_order-1];
    const BtpScene *m=&a->maps[a->battles[s->battle_mission.encounter].map];
    if (!vacant(a,s,m,u,(int)e->x,(int)e->y)) return;
    btp_restore_chassis(u->record);
    memcpy(btp_party_mech(s,f->service_bay-1u),u->record,125);
    u->x=(uint8_t)e->x;u->y=(uint8_t)e->y;
    f->service_order=f->service_hull=0;f->service_bay=f->service_battle=f->service_left=0;
}

void btp_battle_repair_round(BtpState *s,const BtpResources *r)
{
    const BtpAdventure *a=btp_adventure(r);
    service_round(s,r);
    for (unsigned i=0;i<a->tactical_count;++i) {
        const BtpTacticalUnit *u=&a->tactical[i];
        uint8_t *left=&s->progress.repair[i];
        if (!*left || u->group>=a->group_count) continue;
        const BtpCombatGroup *g=&a->groups[u->group];
        if (g->battle!=s->battle_mission.encounter) continue;
        /* At one round left, hold if restoration would overlap a
           combatant or changed terrain. The other rounds are already paid. */
        if (*left>1 || place_actor(s,r,g,u->member,first_id(a,u->group)+u->member,0,1)) --*left;
    }
}
void btp_battle_signal(BtpState *s,const BtpAdventure *a,unsigned when,unsigned group)
{
    BtpBattleMissionState *m=&s->battle_mission;if (!m->active) return;
    for (unsigned i=0;i<a->hook_count;++i) {
        const BtpCombatHook *h=&a->hooks[i];
        if (h->battle!=m->encounter || h->when!=when ||
            (h->group<BTP_COMBAT_GROUPS && h->group!=group) || (!h->repeat && (m->fired[i/32]&(UINT32_C(1)<<(i%32))))) continue;
        if ((when==BTP_HOOK_ROUND_START || when==BTP_HOOK_ROUND_END) &&
            (m->round<h->first || (h->every ? (m->round-h->first)%h->every!=0 : m->round!=h->first))) continue;
        /* A microstep can destroy up to 24 units. Dispatch drains completely
           before another simulation boundary, keeping this queue bounded. */
        if (m->pending[i]<24) ++m->pending[i];
    }
}
int btp_battle_practice(const BtpState *s,const BtpResources *r)
{
    const BtpAdventure *a=r ? btp_adventure(r) : NULL;
    return a && s->battle_mission.active && s->battle_mission.encounter<a->battle_count &&
        a->battles[s->battle_mission.encounter].practice_mech;
}

int btp_battle_mission_begin(BtpState *s,const BtpResources *r,unsigned battle)
{
    const BtpAdventure *a=btp_adventure(r);if (!a->combat_missions) return 1;
    s->battle_mission=(BtpBattleMissionState){.enabled=1,.active=1,.encounter=(uint8_t)battle,.node=s->event.node};
    BtpCombatState *c=&s->combat;
    for (unsigned i=c->friends;i<c->count;++i) {
        unsigned id=12+i-c->friends;c->ids[i]=(uint8_t)id;s->battle_mission.units[id-12]=1;
        if (!c->unit[i].infantry) c->unit[i].record[121]=c->unit[i].record[122]=255;
    }
    for (unsigned i=0;i<a->group_count;++i) if (a->groups[i].battle==battle) {
        const BtpCombatGroup *g=&a->groups[i];unsigned first=first_id(a,i);
        for (unsigned j=0;j<g->count;++j) {
            if (c->count>=BTP_COMBAT_UNITS) return 0;
            unsigned slot=c->count++;c->unit[slot]=actor_unit(r,&g->actors[j]);c->unit[slot].record[0]=255;
            c->ids[slot]=(uint8_t)(first+j);c->plan_direction[slot]=255;
            s->battle_mission.sides[first+j-12]=(uint8_t)g->side;
        }
    }
    for (unsigned i=0;i<a->group_count;++i) {
        const BtpCombatGroup *g=&a->groups[i];
        if (g->battle!=battle) continue;
        int restoring=g->finite && g->actors[0].named && s->living.stock[i]!=g->stock;
        if ((!g->reserve || restoring) && !reinforce(s,r,i,0,restoring)) return 0;
    }
    btp_battle_signal(s,a,BTP_HOOK_START,BTP_COMBAT_GROUPS);return 1;
}
unsigned btp_battle_group_value(const BtpState *s,const BtpAdventure *a,unsigned group,unsigned kind)
{
    const BtpBattleMissionState *m=&s->battle_mission;
    if (!m->enabled || group>=a->group_count || a->groups[group].battle!=m->encounter) return 0;
    if (kind==BTP_CONDITION_GROUP_DEPLOYED) return (m->deployed>>group)&1u;
    unsigned count=0,first=first_id(a,group)-12;
    for (unsigned i=0;i<a->groups[group].count;++i) {
        unsigned value=m->units[first+i];
        if (kind==BTP_CONDITION_GROUP_ALIVE ? value==BTP_MEMBER_ALIVE || value==BTP_MEMBER_ARRIVED :
            kind==BTP_CONDITION_GROUP_DESTROYED ? value==BTP_MEMBER_DESTROYED : value==BTP_MEMBER_ARRIVED) ++count;
    }
    return count;
}
void btp_battle_observe(BtpState *s,const BtpAdventure *a)
{
    BtpBattleMissionState *m=&s->battle_mission;
    if (!m->active) return;
    for (unsigned i=0;i<s->combat.count;++i) {
        unsigned id=btp_combat_id(&s->combat,i),group=group_for(a,m->encounter,id);
        if (id>=24) continue;
        const BtpMissionActor *actor=group<BTP_COMBAT_GROUPS ? &a->groups[group].actors[id-first_id(a,group)] : NULL;
        if (s->combat.unit[i].record[0]==255 && !(m->seen_dead&(UINT32_C(1)<<id)) &&
            (id<12 || m->units[id-12]==BTP_MEMBER_ALIVE || m->units[id-12]==BTP_MEMBER_ARRIVED)) {
            m->seen_dead|=UINT32_C(1)<<id;
            if (id>=12) m->units[id-12]=BTP_MEMBER_DESTROYED;
            if (actor && actor->named) {
                s->progress.units[actor->named-1]=BTP_UNIT_DESTROYED;
                if (a->groups[group].finite) ++s->fleet.kills[group];
            }
            btp_battle_signal(s,a,BTP_HOOK_DESTROYED,group);
        }
        if (actor && m->units[id-12]==BTP_MEMBER_ALIVE) {
            unsigned step=m->waypoint[id-12];
            while (step<actor->waypoint_count && s->combat.unit[i].x==actor->waypoints[step][0] &&
                s->combat.unit[i].y==actor->waypoints[step][1]) ++step;
            m->waypoint[id-12]=(uint8_t)step;
            if (actor->waypoint_count && step==actor->waypoint_count) {
                /* Arrival is only final after the battle. Surviving transports
                   can still take damage or be destroyed before withdrawal. */
                m->units[id-12]=BTP_MEMBER_ARRIVED;
                if (actor->named) s->progress.units[actor->named-1]=BTP_UNIT_ARRIVED;
                btp_battle_signal(s,a,BTP_HOOK_ARRIVAL,group);
            }
        }
    }
}

int btp_battle_unit_condition(const BtpState *s,const BtpAdventure *a,unsigned index,BtpTacticalCondition *condition)
{
    *condition=s->progress.condition[index];
    if (condition->saved) return 1;
    const BtpTacticalUnit *definition=&a->tactical[index];
    if (!s->battle_mission.active || definition->group>=a->group_count ||
        a->groups[definition->group].battle!=s->battle_mission.encounter) return 0;
    unsigned slot=btp_combat_target(&s->combat,first_id(a,definition->group)+definition->member);
    if (slot>=s->combat.count || s->combat.unit[slot].record[0]==255) return 0;
    const BtpCombatUnit *u=&s->combat.unit[slot];
    unsigned id=btp_combat_id(&s->combat,slot);
    *condition=(BtpTacticalCondition){.saved=1,.x=u->x,.y=u->y,.waypoint=s->battle_mission.waypoint[id-12]};
    if (u->infantry) {
        condition->hull[0]=u->record[14];condition->hull[1]=u->record[15];
    } else {
        memcpy(condition->hull,u->record+17,sizeof condition->hull);
        memcpy(condition->tuning,u->record+36,2);
        memcpy(condition->tuning+2,u->record+117,3);
        memcpy(condition->ammo,u->record+39,sizeof condition->ammo);
        for (unsigned i=0;i<35;++i) if (u->record[51+i]&128)
            condition->criticals[i/8]|=(uint8_t)(1u<<(i%8));
    }
    return 1;
}

void btp_battle_end_units(BtpState *s,const BtpAdventure *a,int retreat)
{
    if (!s->battle_mission.active) return;
    btp_battle_observe(s,a);
    for (unsigned i=0;i<a->tactical_count;++i) if (s->progress.units[i]==BTP_UNIT_ACTIVE) {
        BtpTacticalCondition *condition=&s->progress.condition[i];
        if (btp_battle_unit_condition(s,a,i,condition) && !retreat && !a->groups[a->tactical[i].group].reserve) {
            const BtpTacticalUnit *definition=&a->tactical[i];
            const BtpSceneEnemy *anchor=&a->groups[definition->group].actors[definition->member].unit;
            condition->x=anchor->x;condition->y=anchor->y;condition->waypoint=0;
        }
        s->progress.units[i]=BTP_UNIT_WITHDRAWN;
    }
}
unsigned btp_battle_hook(BtpState *s,const BtpAdventure *a)
{
    BtpBattleMissionState *m=&s->battle_mission;
    for (unsigned i=0;i<a->hook_count;++i) if (m->pending[i]) {
        --m->pending[i];
        if (!a->hooks[i].repeat && (m->fired[i/32]&(UINT32_C(1)<<(i%32)))) continue;
        m->fired[i/32]|=UINT32_C(1)<<(i%32);return a->hooks[i].event;
    }
    return BTP_EVENT_NODES;
}
/* The observer supplies a cell. Once sight is lost neither the reticle nor
   the projectile can follow a hidden target. Terrain is retraced on demand. */
int btp_battle_lane(const BtpState *s,const BtpAdventure *a,const BtpMap *map,unsigned actor,BtpShotLane *lane)
{
    lane->count=0;
    if (!s->event.extended || !s->battle_mission.active || actor>=s->combat.count) return 0;
    unsigned id=btp_combat_id(&s->combat,actor),g=group_for(a,s->battle_mission.encounter,id);
    if (g==BTP_COMBAT_GROUPS) return 0;
    const BtpMissionActor *gun=&a->groups[g].actors[id-first_id(a,g)];
    const BtpCombatUnit *unit=&s->combat.unit[actor];
    if (!gun->spotter || unit->record[0]==255) return 0;
    const uint8_t *fix=s->fleet.aim[gun->named-1];
    if (fix[0]) btp_combat_trace(map,s->gate,unit->x,unit->y,fix[1],fix[2],lane);
    return 1;
}
unsigned btp_battle_intercept(const BtpState *s,const BtpShotLane *lane,unsigned gun,unsigned *x,unsigned *y)
{
    for (unsigned j=0;j<lane->count;++j) {
        *x=lane->x[j];*y=lane->y[j];
        if (!j) continue;
        for (unsigned i=0;i<s->combat.count;++i) {
            const BtpCombatUnit *u=&s->combat.unit[i];
            if (i!=gun && !btp_service_bay(s,btp_combat_id(&s->combat,i)) && u->record[0]!=255 && u->y==*y && abs((int)u->x-(int)*x)<=!u->infantry) return i;
        }
    }
    return BTP_COMBAT_UNITS;
}
/* A scenario can fix the hull heading of one model. Resolve actual fitted
   locations, even for predicted AI positions. At 45 degrees both arms bear.
   A lateral target masks the far arm and the rear cone masks both. */
int btp_battle_bears(const BtpState *s,const BtpResources *r,const BtpCombatUnit *gun,const BtpCombatUnit *target,unsigned mount)
{
    if (!s->battle_mission.active || gun->infantry || mount>=10) return 1;
    const BtpAdventure *a=btp_adventure(r);
    if (!a || s->battle_mission.encounter>=a->battle_count) return 1;
    const BtpSceneBattle *b=&a->battles[s->battle_mission.encounter];
    if (b->arc_mech!=1u+gun->record[123] || !r->combat.definitions) return 1;
    unsigned part=r->combat.definitions->mount_location[gun->record[123]][mount];
    if (part!=0 && part!=5) return 1;
    static const int x[]={0,1,0,-1},y[]={-1,0,1,0};
    int dx=(int)target->x-gun->x,dy=(int)target->y-gun->y;
    int ahead=dx*x[b->arc_facing]+dy*y[b->arc_facing];
    int right=dy*x[b->arc_facing]-dx*y[b->arc_facing];
    return ahead>=(part==0 ? right : -right);
}
int btp_battle_actor_plan(BtpState *s,const BtpResources *r,const BtpMap *map,unsigned index)
{
    const BtpAdventure *a=btp_adventure(r);BtpCombatState *c=&s->combat;
    unsigned id=btp_combat_id(c,index),group=group_for(a,s->battle_mission.encounter,id);
    if (group==BTP_COMBAT_GROUPS) return 0;
    const BtpMissionActor *actor=&a->groups[group].actors[id-first_id(a,group)];
    int emplacement=actor->spotter || (actor->named && a->tactical[actor->named-1].rounds && !actor->waypoint_count);
    unsigned side=a->groups[group].side;
    if (!emplacement && side==BTP_SIDE_HOSTILE && !actor->waypoint_count) return 0;
    unsigned step=s->battle_mission.waypoint[id-12];
    if (!actor->waypoint_count && !emplacement && side==BTP_SIDE_FRIENDLY) return 0; /* ordinary allied guard */
    uint8_t *mode=index==1 ? &c->enemy_movement : &c->enemy_modes[index-2];*mode=255;
    memset(c->enemy_orders[index-1],255,12);memset(c->path[index],2,sizeof c->path[index]);
    if (step<actor->waypoint_count) {
        *mode=(uint8_t)actor->movement;
        btp_combat_plan_actor(map,s,index,actor->waypoints[step][0],actor->waypoints[step][1],*mode,c->path[index]);
    }
    /* Friendly escorts follow their route while returning fire; neutral
       transports move only. Neither is a selectable owned party member. */
    if (side!=BTP_SIDE_NEUTRAL) {
        unsigned target=BTP_COMBAT_UNITS,distance=UINT32_MAX,observer=index;
        uint8_t *fix=actor->spotter ? s->fleet.aim[actor->named-1] : NULL;
        if (fix) {
            const BtpTacticalUnit *eye=&a->tactical[actor->spotter-1];
            observer=btp_combat_target(c,first_id(a,eye->group)+eye->member);
        }
        for (unsigned i=0;i<c->count;++i) if (btp_battle_hostile(s,index,i) && c->unit[i].record[0]!=255) {
            if (fix && (observer>=c->count || c->unit[observer].record[0]==255 ||
                btp_combat_scene_los(r,s,map,c->unit[observer].x,c->unit[observer].y,c->unit[i].x,c->unit[i].y)<=0)) continue;
            unsigned next=btp_combat_distance(c->unit[index].x,c->unit[index].y,c->unit[i].x,c->unit[i].y);
            if (next<distance) { distance=next;target=i; }
        }
        if (fix) {
            if (target<c->count) { fix[0]=1;fix[1]=c->unit[target].x;fix[2]=c->unit[target].y; }
            target=fix[0] ? index : BTP_COMBAT_UNITS; /* The marked gun owns its ground order. */
        }
        if (target<c->count) {
            for (unsigned i=0;i<btp_combat_weapon_count(&c->unit[index]);++i)
                if (fix || btp_battle_bears(s,r,&c->unit[index],&c->unit[target],i))
                    c->enemy_orders[index-1][i]=(uint8_t)btp_combat_id(c,target);
        }
    }
    return 1;
}
int btp_battle_mission_valid(const BtpState *s,const BtpAdventure *a)
{
    const BtpBattleMissionState *m=&s->battle_mission;
    if (m->enabled!=a->combat_missions || m->active>1 || m->in_hook>1 || m->stage>2 || m->outcome>3) return 0;
    if (!m->enabled) { BtpBattleMissionState zero={0};return !memcmp(m,&zero,sizeof zero); }
    if (m->encounter==255) {
        BtpBattleMissionState empty={.enabled=1,.encounter=255};return !memcmp(m,&empty,sizeof empty);
    }
    if (m->encounter>=a->battle_count || m->node>=a->node_count ||
        a->nodes[m->node].op!=BTP_EVENT_BATTLE || a->nodes[m->node].argument!=m->encounter ||
        (m->in_hook && !m->active) || (!m->active && m->stage)) return 0;
    unsigned total=a->battles[m->encounter].count;
    uint64_t groups=0;
    for (unsigned i=0;i<a->group_count;++i) if (a->groups[i].battle==m->encounter) {
        total+=a->groups[i].count;
        groups|=UINT64_C(1)<<i;
    }
    for (unsigned i=0;i<BTP_COMBAT_HOOKS;++i) {
        int belongs=i<a->hook_count && a->hooks[i].battle==m->encounter;
        int fired=(m->fired[i/32]&(UINT32_C(1)<<(i%32)))!=0;
        if (m->pending[i]>24 || (!belongs && (fired || m->pending[i]))) return 0;
    }
    if (m->deployed&~groups || m->seen_dead&UINT32_C(0xff000000)) return 0;
    for (unsigned i=0;i<12;++i) {
        unsigned group=group_for(a,m->encounter,12+i);
        if (m->units[i]>BTP_MEMBER_DISABLED || m->sides[i]!=(group<BTP_COMBAT_GROUPS ? a->groups[group].side : 0u) ||
            (i>=total && (m->units[i] || m->waypoint[i]))) return 0;
        if (group<BTP_COMBAT_GROUPS) {
            unsigned member=i+12-first_id(a,group);
            const BtpMissionActor *actor=&a->groups[group].actors[member];
            if (m->waypoint[i]>actor->waypoint_count ||
                (!actor->named && (!!m->units[i]!=!!(m->deployed&(UINT64_C(1)<<group)))) ||
                (!actor->named && m->units[i]==BTP_MEMBER_DISABLED)) return 0;
            if (actor->named && m->active) {
                unsigned state=s->progress.units[actor->named-1];
                const unsigned states[]={BTP_UNIT_READY,BTP_UNIT_ACTIVE,BTP_UNIT_DESTROYED,BTP_UNIT_ARRIVED,BTP_UNIT_DISABLED};
                int waiting=a->groups[group].reserve && !(m->deployed&(UINT64_C(1)<<group)) && state==BTP_UNIT_READY;
                if (m->units[i] ? state!=states[m->units[i]] : !waiting && state!=BTP_UNIT_DESTROYED && state!=BTP_UNIT_ARRIVED)
                    return 0;
            }
        } else if (m->waypoint[i] || m->units[i]==BTP_MEMBER_DISABLED) return 0;
        if (m->active && i<total) {
            unsigned slot=btp_combat_target(&s->combat,12+i);if (slot>=s->combat.count) return 0;
            if ((m->units[i]!=BTP_MEMBER_ALIVE && m->units[i]!=BTP_MEMBER_ARRIVED) && s->combat.unit[slot].record[0]!=255) return 0;
        }
    }
    if (m->active && a->battles[m->encounter].practice_mech) {
        /* The range's loan lives only in tactical unit zero. The parked
           company (including its original pilot assignments) stays intact. */
        if (s->combat.friends!=1 || s->combat.ids[0] || s->combat.unit[0].infantry ||
            s->combat.unit[0].record[121]!=0 || s->aftermath.eject) return 0;
    }
    return !m->active || m->round==s->combat.round;
}
static void put32(uint8_t *b,uint32_t v) { for (unsigned i=0;i<4;++i) b[i]=(uint8_t)(v>>(8*i)); }
static uint32_t get32(const uint8_t *b) { return b[0]|(uint32_t)b[1]<<8|(uint32_t)b[2]<<16|(uint32_t)b[3]<<24; }
void btp_battle_mission_encode(const BtpState *s,uint8_t b[BTP_BATTLE_MISSION_BYTES])
{
    const BtpBattleMissionState *m=&s->battle_mission;memset(b,0,BTP_BATTLE_MISSION_BYTES);
    b[0]=1;b[1]=m->active;b[2]=m->in_hook;b[3]=m->encounter;b[4]=m->stage;b[5]=m->outcome;
    b[6]=(uint8_t)m->node;b[7]=(uint8_t)(m->node>>8);b[8]=(uint8_t)m->round;b[9]=(uint8_t)(m->round>>8);
    b[10]=(uint8_t)m->deployed;b[11]=(uint8_t)(m->deployed>>8);put32(b+12,m->fired[0]);put32(b+16,m->seen_dead);
    memcpy(b+20,m->pending,32);memcpy(b+52,m->units,12);memcpy(b+64,m->waypoint,12);memcpy(b+76,m->sides,12);
}
int btp_battle_mission_decode(BtpState *s,const uint8_t b[BTP_BATTLE_MISSION_BYTES])
{
    if (b[0]!=1 || b[1]>1 || b[2]>1 || b[4]>2 || b[5]>3) return 0;
    for (unsigned i=88;i<BTP_BATTLE_MISSION_BYTES;++i) if (b[i]) return 0;
    BtpBattleMissionState *m=&s->battle_mission;
    *m=(BtpBattleMissionState){.enabled=1,.active=b[1],.in_hook=b[2],.encounter=b[3],.stage=b[4],.outcome=b[5],
        .node=(uint16_t)(b[6]|(unsigned)b[7]<<8),.round=(uint16_t)(b[8]|(unsigned)b[9]<<8),.deployed=(uint16_t)(b[10]|(unsigned)b[11]<<8),
        .fired={get32(b+12)},.seen_dead=get32(b+16)};
    memcpy(m->pending,b+20,32);memcpy(m->units,b+52,12);memcpy(m->waypoint,b+64,12);memcpy(m->sides,b+76,12);
    return 1;
}
