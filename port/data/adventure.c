#include "data/adventure.h"
#include "data/json.h"
#include "data/unit_data.h"
#include "core/commands.h"
#include <string.h>
#include <stdlib.h>
#include <stdio.h>

static int string(BtpJson *j,unsigned n,const char *key,char *out,size_t size)
{ return btp_json_string(j,btp_json_field(j,n,key),out,size); }
static int number(BtpJson *j,unsigned n,const char *key,unsigned lo,unsigned hi,unsigned *out)
{ return btp_json_uint(j,btp_json_field(j,n,key),lo,hi,out); }
static int option(BtpJson *j,unsigned n,const char *key,const char *const *names,unsigned count,unsigned *out)
{
    char text[64];unsigned field=btp_json_field(j,n,key);
    if (!btp_json_string(j,field,text,sizeof text)) return 0;
    for (unsigned i=0;i<count;++i) if (!strcmp(text,names[i])) { *out=i;return 1; }
    return btp_json_error(j,field,"unsupported option");
}
static int ids(BtpJson *j,const char *key,void *base,size_t stride,unsigned maximum,unsigned *count,unsigned *nodes)
{
    unsigned array=btp_json_field(j,1,key);if (!btp_json_type(j,array,'[')) return 0;
    for (unsigned n=j->nodes[array].first;n;n=j->nodes[n].next) {
        if (*count==maximum) return btp_json_error(j,n,"too many definitions");
        char *id=(char *)base+stride * *count;
        if (!string(j,n,"id",id,64)) return 0;
        if (!btp_content_id(id,1)) return btp_json_error(j,n,"expected namespaced stable ID");
        for (unsigned i=0;i<*count;++i) if (!strcmp((char *)base+stride*i,id)) return btp_json_error(j,n,"duplicate ID");
        nodes[(*count)++]=n;
    }
    return 1;
}
static int reference(BtpJson *j,unsigned field,const void *base,size_t stride,unsigned count,unsigned *out)
{
    char id[64];if (!btp_json_string(j,field,id,sizeof id)) return 0;
    for (unsigned i=0;i<count;++i) if (!strcmp((const char *)base+stride*i,id)) { *out=i;return 1; }
    return btp_json_error(j,field,"unresolved ID");
}
#define REF(j,n,key,base,count,out) reference(j,btp_json_field(j,n,key),base,sizeof *(base),count,out)
static int next(BtpJson *j,unsigned n,const char *key,const BtpAdventure *a,uint16_t *out)
{ unsigned v;if (!REF(j,n,key,a->nodes,a->node_count,&v)) return 0;*out=(uint16_t)v;return 1; }
static const char *const objective_states[]={"inactive","active","complete","failed"};
static int pair(BtpJson *j,unsigned node,unsigned max,unsigned *x,unsigned *y);

/* Translate town-relative areas once. Sector crossings and return journeys
   then use the same rectangle, even where the city straddles a seam. */
static int area(BtpJson *j,unsigned n,BtpAdventure *a,BtpArea *r)
{
    unsigned width,height,ox=0,oy=0;
    if (btp_json_optional(j,n,"world")) {
        if (!REF(j,n,"world",a->worlds,a->world_count,&r->world)) return 0;
        const BtpAuthoredWorld *w=&a->worlds[r->world++];
        width=w->width;height=w->height;r->map=BTP_SCENES;a->living=1;
    } else {
        if (!REF(j,n,"map",a->maps,a->local_count,&r->map)) return 0;
        const BtpScene *m=&a->maps[r->map];
        width=m->visual.width;height=m->visual.height;r->world=m->world;
        ox=m->origin_x;oy=m->origin_y;
    }
    unsigned rect=btp_json_field(j,n,"rect"),v[4],i=0;
    if (!btp_json_type(j,rect,'[')) return 0;
    for (unsigned k=j->nodes[rect].first;k;k=j->nodes[k].next) {
        if (i==4 || !btp_json_uint(j,k,i<2 ? 0u : 1u,1024,&v[i])) return 0;
        ++i;
    }
    if (i!=4 || v[0]+v[2]>width || v[1]+v[3]>height)
        return btp_json_error(j,rect,"region rectangle must fit its local map or world");
    r->x=ox+v[0];r->y=oy+v[1];r->width=v[2];r->height=v[3];return 1;
}
static int overlaps(const BtpArea *p,const BtpArea *q)
{
    return p->world==q->world && (p->world || p->map==q->map) &&
        p->x<q->x+q->width && q->x<p->x+p->width && p->y<q->y+q->height && q->y<p->y+p->height;
}
static int free_site(BtpJson *j,unsigned n,const BtpAdventure *a,const BtpArea *p,unsigned changes,unsigned actors)
{
    for (unsigned k=0;k<changes;++k) if (overlaps(p,&a->changes[k].area))
        return btp_json_error(j,n,"overlapping terrain changes or actor tracks");
    for (unsigned i=0;i<actors;++i) {
        const BtpWorldActor *actor=&a->actors[i];
        for (unsigned k=0;k<actor->count;++k) {
            BtpArea q={BTP_SCENES,actor->world,actor->stops[k][0],actor->stops[k][1],1,1};
            if (overlaps(p,&q)) return btp_json_error(j,n,"actor tracks overlap");
        }
    }
    for (unsigned i=0;i<a->local_count;++i) {
        const BtpScene *m=&a->maps[i];
        for (unsigned k=0;k<m->entrance_count;++k) {
            BtpArea q={i,m->world,m->origin_x+(m->entrances[k].x+1u)/2,m->origin_y+m->entrances[k].y/2,1,1};
            if (overlaps(p,&q)) return btp_json_error(j,n,"site covers an entrance");
        }
    }
    return 1;
}
static int living_definitions(BtpJson *j,BtpAdventure *a)
{
    unsigned records[BTP_TERRAIN_CHANGES];
    if (a->version<4) {
        const char *const fields[]={"terrain_changes","world_actors","travel_links","world_events"};
        for (unsigned i=0;i<4;++i) if (btp_json_optional(j,1,fields[i]))
            return btp_json_error(j,1,"living worlds require adventure v4");
        return 1;
    }
    if (btp_json_optional(j,1,"terrain_changes")) {
        if (!ids(j,"terrain_changes",a->changes,sizeof *a->changes,BTP_TERRAIN_CHANGES,&a->change_count,records)) return 0;
        for (unsigned i=0;i<a->change_count;++i) {
            BtpTerrainChange *c=&a->changes[i];unsigned n=records[i];
            if (!string(j,n,"name",c->name,sizeof c->name) || !area(j,n,a,&c->area) ||
                !REF(j,n,"tile",a->tiles,a->tile_count,&c->tile) || !free_site(j,n,a,&c->area,i,0) || !btp_json_done(j,n)) return 0;
        }
    }
    if (btp_json_optional(j,1,"world_actors")) {
        const char *const kinds[]={"npc","vehicle","train","post"};
        if (!ids(j,"world_actors",a->actors,sizeof *a->actors,BTP_WORLD_ACTORS,&a->actor_count,records)) return 0;
        for (unsigned i=0;i<a->actor_count;++i) {
            BtpWorldActor *c=&a->actors[i];unsigned n=records[i],stops=btp_json_field(j,n,"stops");
            if (!string(j,n,"name",c->name,sizeof c->name) || !option(j,n,"kind",kinds,4,&c->kind) ||
                !REF(j,n,"world",a->worlds,a->world_count,&c->world) || !REF(j,n,"tile",a->tiles,a->tile_count,&c->tile) ||
                !number(j,n,"period",1,BTP_COUNTER_MAX,&c->period) || !btp_json_type(j,stops,'[')) return 0;
            const BtpAuthoredWorld *w=&a->worlds[c->world++];
            c->event=BTP_EVENT_NODES;
            if (btp_json_optional(j,n,"event") && !next(j,n,"event",a,&c->event)) return 0;
            for (unsigned z=j->nodes[stops].first;z;z=j->nodes[z].next) {
                BtpArea q={BTP_SCENES,c->world,0,0,1,1};
                if (c->count==BTP_WORLD_STOPS || !pair(j,z,1023,&q.x,&q.y) || q.x>=w->width || q.y>=w->height)
                    return btp_json_error(j,z,"expected up to 64 stops within the planet");
                if (!free_site(j,z,a,&q,a->change_count,i)) return 0;
                c->stops[c->count][0]=(uint16_t)q.x;c->stops[c->count++][1]=(uint16_t)q.y;
            }
            if (!c->count) return btp_json_error(j,n,"actor needs at least one stop");
            /* Optional poses change only the drawing. Keep movement, cover
               and the overhead map constant when the vehicle turns. */
            unsigned poses=btp_json_optional(j,n,"stop_tiles");
            if (poses && !btp_json_type(j,poses,'[')) return 0;
            unsigned pose=poses ? j->nodes[poses].first : 0;
            const BtpSceneTile *base=&a->tiles[c->tile];
            for (unsigned k=0;k<c->count;++k) {
                unsigned tile=c->tile;
                if (poses) {
                    if (!pose) return btp_json_error(j,poses,"expected one tile per actor stop");
                    if (!reference(j,pose,a->tiles,sizeof *a->tiles,a->tile_count,&tile)) return 0;
                    if (a->tiles[tile].terrain!=base->terrain || a->tiles[tile].color!=base->color)
                        return btp_json_error(j,pose,"stop tile must match actor terrain and mini_color");
                    pose=j->nodes[pose].next;
                }
                c->stop_tiles[k]=(uint16_t)tile;
            }
            if (pose) return btp_json_error(j,poses,"expected one tile per actor stop");
            if (!btp_json_done(j,n)) return 0;
        }
    }
    if (btp_json_optional(j,1,"travel_links")) {
        if (!ids(j,"travel_links",a->links,sizeof *a->links,BTP_TRAVEL_LINKS,&a->link_count,records)) return 0;
        for (unsigned i=0;i<a->link_count;++i) {
            BtpTravelLink *c=&a->links[i];unsigned n=records[i];
            if (!string(j,n,"name",c->name,sizeof c->name) || !REF(j,n,"from",a->worlds,a->world_count,&c->from) ||
                !REF(j,n,"map",a->maps,a->local_count,&c->map) || !pair(j,btp_json_field(j,n,"at"),127,&c->x,&c->y) ||
                !number(j,n,"minutes",1,BTP_COUNTER_MAX,&c->minutes) || !btp_json_done(j,n)) return 0;
            const BtpScene *m=&a->maps[c->map];++c->from;
            if (!m->world || c->from==m->world || !btp_scene_stand(m,(int)c->x,(int)c->y,0))
                return btp_json_error(j,n,"travel must land on clear ground on another planet");
        }
    }
    if (btp_json_optional(j,1,"world_events")) {
        if (!ids(j,"world_events",a->schedule,sizeof *a->schedule,BTP_WORLD_EVENTS,&a->schedule_count,records)) return 0;
        for (unsigned i=0;i<a->schedule_count;++i) {
            BtpWorldEvent *c=&a->schedule[i];unsigned n=records[i];
            if (!number(j,n,"minute",1,BTP_TIME_LIMIT,&c->minute) || !next(j,n,"event",a,&c->event) || !btp_json_done(j,n)) return 0;
        }
    }
    if (a->change_count || a->actor_count || a->link_count || a->schedule_count) a->living=1;
    return 1;
}
static int mission_definitions(BtpJson *j,BtpAdventure *a)
{
    unsigned records[BTP_VARIABLES],count=0;
    if (btp_json_optional(j,1,"variables")) {
        if (!ids(j,"variables",a->variables,sizeof *a->variables,a->version>=3 ? BTP_VARIABLES : BTP_LEGACY_VARIABLES,&count,records)) return 0;
        a->variable_count=count;
        for (unsigned i=0;i<count;++i) {
            unsigned n=records[i],kind;BtpMissionVariable *v=&a->variables[i];
            const char *const types[]={"boolean","counter"};
            if (!string(j,n,"name",v->name,sizeof v->name) || !option(j,n,"type",types,2,&kind)) return 0;
            v->boolean=kind==0;v->maximum=1;
            if (!v->boolean && !number(j,n,"maximum",1,BTP_COUNTER_MAX,&v->maximum)) return 0;
            if (!number(j,n,"initial",0,v->maximum,&v->initial) || !btp_json_done(j,n)) return 0;
        }
    }
    count=0;
    if (btp_json_optional(j,1,"regions")) {
        if (!ids(j,"regions",a->regions,sizeof *a->regions,BTP_REGIONS,&count,records)) return 0;
        a->region_count=count;
        for (unsigned i=0;i<count;++i) {
            unsigned n=records[i];BtpMissionRegion *r=&a->regions[i];
            const char *const repeats[]={"once","always"};
            const char *const kinds[]={"district","road","terrain","encounter","settlement"};
            if (!string(j,n,"name",r->name,sizeof r->name) || !area(j,n,a,&r->area) ||
                !option(j,n,"repeat",repeats,2,&r->repeat)) return 0;
            if (btp_json_optional(j,n,"kind")) {
                if (!option(j,n,"kind",kinds,5,&r->kind)) return 0;
                a->living=1;
            }
            if (btp_json_optional(j,n,"change")) {
                if (!REF(j,n,"change",a->changes,a->change_count,&r->change) || !number(j,n,"active",0,1,&r->active)) return 0;
                ++r->change;
            }
            r->enter=r->leave=BTP_EVENT_NODES;
            if (btp_json_optional(j,n,"enter") && !next(j,n,"enter",a,&r->enter)) return 0;
            if (btp_json_optional(j,n,"leave") && !next(j,n,"leave",a,&r->leave)) return 0;
            if (!btp_json_done(j,n)) return 0;
        }
    }
    if (a->variable_count || a->region_count) a->mission_state=1;
    return 1;
}
static int progression_definitions(BtpJson *j,BtpAdventure *a,const BtpDefinitions *d)
{
    unsigned records[BTP_CONTRACTS>BTP_TACTICAL_UNITS ? BTP_CONTRACTS : BTP_TACTICAL_UNITS];
    if (btp_json_optional(j,1,"contracts")) {
        if (a->version<4) return btp_json_error(j,1,"contracts require adventure v4");
        if (!ids(j,"contracts",a->contracts,sizeof *a->contracts,BTP_CONTRACTS,&a->contract_count,records)) return 0;
        for (unsigned i=0;i<a->contract_count;++i) {
            BtpContract *c=&a->contracts[i];
            unsigned n=records[i];
            c->license=c->evidence=BTP_EVENT_FLAGS;
            c->mech=BTP_DEFINITION_LIMIT;
            if (!string(j,n,"name",c->name,sizeof c->name) ||
                !REF(j,n,"objective",a->objectives,a->objective_count,&c->objective) ||
                !number(j,n,"fee",0,BTP_CONTRACT_AMOUNT,&c->fee) ||
                !number(j,n,"pay",0,BTP_CONTRACT_AMOUNT,&c->pay) ||
                !number(j,n,"deduction",0,BTP_CONTRACT_AMOUNT,&c->deduction)) return 0;
            const BtpObjective *objective=&a->objectives[c->objective];
            if (!objective->explicit_state || objective->initial!=BTP_OBJECTIVE_INACTIVE)
                return btp_json_error(j,n,"contract needs an explicit objective initially inactive");
            for (unsigned k=0;k<i;++k)
                if (a->contracts[k].objective==c->objective)
                    return btp_json_error(j,n,"each contract needs its own objective");
            if (btp_json_optional(j,n,"license") && !REF(j,n,"license",a->flags,a->flag_count,&c->license)) return 0;
            if (btp_json_optional(j,n,"evidence") && !REF(j,n,"evidence",a->flags,a->flag_count,&c->evidence)) return 0;
            if (btp_json_optional(j,n,"mech")) {
                if (!REF(j,n,"mech",d->mechs,d->mech_count,&c->mech) ||
                    !number(j,n,"damage_fee",0,BTP_CONTRACT_AMOUNT,&c->damage_fee)) return 0;
                if (a->version>=6 && btp_json_optional(j,n,"price_per_point") &&
                    !number(j,n,"price_per_point",1,BTP_CONTRACT_AMOUNT,&c->point_fee)) return 0;
                if (a->version>=6 && btp_json_optional(j,n,"issue_damage")) {
                    unsigned damage=btp_json_field(j,n,"issue_damage");
                    char panel[32];
                    if (!string(j,damage,"panel",panel,sizeof panel)) return 0;
                    while (c->issue_panel<11 && strcmp(panel,btp_body_name(c->issue_panel))) ++c->issue_panel;
                    if (c->issue_panel==11 || d->mechs[c->mech].vehicle ||
                        !number(j,damage,"points",1,d->mechs[c->mech].armor[c->issue_panel],&c->issue_loss) ||
                        !btp_json_done(j,damage))
                        return btp_json_error(j,damage,"choose a mech armour panel and damage within its capacity");
                }
            }
            if (!btp_json_done(j,n)) return 0;
        }
    }
    if (btp_json_optional(j,1,"tactical_units")) {
        if (a->version<4) return btp_json_error(j,1,"named tactical units require adventure v4");
        if (!ids(j,"tactical_units",a->tactical,sizeof *a->tactical,a->version>=6 ? BTP_TACTICAL_UNITS : BTP_V5_TACTICAL_UNITS,&a->tactical_count,records)) return 0;
        const char *const states[]={"ready","disabled"};
        for (unsigned i=0;i<a->tactical_count;++i) {
            BtpTacticalUnit *u=&a->tactical[i];
            unsigned n=records[i];
            u->group=BTP_COMBAT_GROUPS;
            if (!string(j,n,"name",u->name,sizeof u->name) || !option(j,n,"initial",states,2,&u->disabled)) return 0;
            if (btp_json_optional(j,n,"repair_rounds") &&
                !number(j,n,"repair_rounds",1,BTP_REPAIR_ROUNDS,&u->rounds)) return 0;
            if (u->disabled && !u->rounds) return btp_json_error(j,n,"disabled unit needs repair_rounds");
            if (!btp_json_done(j,n)) return 0;
        }
    }
    if (a->contract_count || a->tactical_count) a->progress=1;
    return 1;
}

static int mission_condition(BtpJson *j,unsigned n,BtpAdventure *a,const BtpDefinitions *d,BtpMissionCondition *c)
{
    const char *const kinds[]={"flag","variable","objective","region","group_alive","group_destroyed","group_deployed","group_arrived","combat_round",
        "credits","party_skill","has_kit","minutes","changed","enabled","stop","stock",
        "contract","loan_charge","debt","earnings","deductions","owns","recruited","unit_state","repair_left","group_kills"};
    const char *const comparisons[]={"eq","ne","lt","le","gt","ge"};
    if (!option(j,n,"kind",kinds,sizeof kinds/sizeof *kinds,&c->kind) || !option(j,n,"compare",comparisons,6,&c->compare)) return 0;
    unsigned maximum=1;
    switch (c->kind) {
    case BTP_CONDITION_FLAG:if (!REF(j,n,"id",a->flags,a->flag_count,&c->argument)) return 0;break;
    case BTP_CONDITION_REGION:if (!REF(j,n,"id",a->regions,a->region_count,&c->argument)) return 0;break;
    case BTP_CONDITION_OBJECTIVE:
        if (!REF(j,n,"id",a->objectives,a->objective_count,&c->argument) ||
            !option(j,n,"value",objective_states,4,&c->value)) return 0;
        break;
    case BTP_CONDITION_VARIABLE:
        if (!REF(j,n,"id",a->variables,a->variable_count,&c->argument)) return 0;
        maximum=a->variables[c->argument].maximum;break;
    case BTP_CONDITION_COMBAT_ROUND:maximum=65535;break;
    case BTP_CONDITION_MINUTES:a->living=1;maximum=BTP_TIME_LIMIT;break;
    case BTP_CONDITION_CHANGED:if (!REF(j,n,"id",a->changes,a->change_count,&c->argument)) return 0;break;
    case BTP_CONDITION_ENABLED:case BTP_CONDITION_STOP:
        if (!REF(j,n,"id",a->actors,a->actor_count,&c->argument)) return 0;
        if (c->kind==BTP_CONDITION_STOP) maximum=a->actors[c->argument].count-1;
        break;
    case BTP_CONDITION_GROUP_KILLS:
        if (a->version<6 || !REF(j,n,"id",a->groups,a->group_count,&c->argument) ||
            !a->groups[c->argument].finite || !a->groups[c->argument].actors[0].named)
            return btp_json_error(j,n,"lifetime kills require a named finite v6 reserve");
        maximum=a->groups[c->argument].stock;break;
    case BTP_CONDITION_STOCK:
        if (!REF(j,n,"id",a->groups,a->group_count,&c->argument)) return 0;
        if (!a->groups[c->argument].finite) return btp_json_error(j,n,"stock requires a finite reserve");
        maximum=65535;break;
    case BTP_CONDITION_CONTRACT:case BTP_CONDITION_LOAN_CHARGE:
        if (!REF(j,n,"id",a->contracts,a->contract_count,&c->argument)) return 0;
        maximum=c->kind==BTP_CONDITION_CONTRACT ? BTP_CONTRACT_ABANDONED : BTP_CONTRACT_AMOUNT;
        break;
    case BTP_CONDITION_DEBT:case BTP_CONDITION_EARNINGS:case BTP_CONDITION_DEDUCTIONS:
        a->progress=1;maximum=UINT32_MAX;break;
    case BTP_CONDITION_OWNS:
        a->progress=1;
        if (!REF(j,n,"id",d->mechs,d->mech_count,&c->argument)) return 0;
        break;
    case BTP_CONDITION_RECRUITED:
        a->progress=1;
        if (!REF(j,n,"id",a->people,a->person_count,&c->argument)) return 0;
        break;
    case BTP_CONDITION_UNIT_STATE:case BTP_CONDITION_REPAIR_LEFT:
        if (!REF(j,n,"id",a->tactical,a->tactical_count,&c->argument)) return 0;
        maximum=c->kind==BTP_CONDITION_UNIT_STATE ? BTP_UNIT_WITHDRAWN : BTP_REPAIR_ROUNDS;
        break;
    case BTP_CONDITION_CREDITS:maximum=UINT32_MAX;break;
    case BTP_CONDITION_PARTY_SKILL:
        if (!option(j,n,"id",btp_skill_names,BTP_PARTY_SKILLS,&c->argument)) return 0;
        maximum=4;break;
    case BTP_CONDITION_HAS_KIT: {
        const char *const kits[]={"medical","surgery"};
        if (!option(j,n,"id",kits,2,&c->argument)) return 0;
        if (c->compare>1) return btp_json_error(j,n,"kit checks require eq or ne");
        break;
    }
    default:
        if (!REF(j,n,"id",a->groups,a->group_count,&c->argument)) return 0;
        maximum=c->kind==BTP_CONDITION_GROUP_DEPLOYED ? 1u : a->groups[c->argument].count;break;
    }
    if (c->compare>1 && c->kind<BTP_CONDITION_GROUP_ALIVE && (c->kind!=BTP_CONDITION_VARIABLE || a->variables[c->argument].boolean))
        return btp_json_error(j,n,"ordered comparisons require a counter or combat count");
    if (c->kind==BTP_CONDITION_CONTRACT) {
        const char *const states[]={"offered","active","paid","abandoned"};
        if (c->compare>1 || !option(j,n,"value",states,4,&c->value)) return btp_json_error(j,n,"compare contract status with eq or ne");
    } else if (c->kind==BTP_CONDITION_UNIT_STATE) {
        const char *const states[]={"ready","active","arrived","destroyed","disabled","withdrawn"};
        if (c->compare>1 || !option(j,n,"value",states,6,&c->value)) return btp_json_error(j,n,"compare unit state with eq or ne");
    } else if (c->kind!=BTP_CONDITION_OBJECTIVE && !number(j,n,"value",0,maximum,&c->value)) return 0;
    return btp_json_done(j,n);
}
static int pair(BtpJson *j,unsigned node,unsigned max,unsigned *x,unsigned *y)
{
    if (!btp_json_type(j,node,'[')) return 0;
    unsigned a=j->nodes[node].first,b=a ? j->nodes[a].next : 0;
    if (!a || !b || j->nodes[b].next) return btp_json_error(j,node,"expected [x, y]");
    return btp_json_uint(j,a,0,max,x) && btp_json_uint(j,b,0,max,y);
}
static int rows(BtpJson *j,unsigned field,BtpAdventure *a,BtpScene *m,unsigned ox,unsigned oy,int overlay)
{
    if (!btp_json_type(j,field,'[')) return 0;
    unsigned width=0,height=0;
    for (unsigned n=j->nodes[field].first;n;n=j->nodes[n].next) {
        char row[65];unsigned len=0;
        if (a->version==1) { if (!btp_json_string(j,n,row,sizeof row)) return 0;len=(unsigned)strlen(row); }
        else {
            if (!btp_json_type(j,n,'[')) return 0;
            for (unsigned c=j->nodes[n].first;c;c=j->nodes[c].next) ++len;
        }
        if (!len || (height && len!=width) || oy+height>=64 || ox+len>64 ||
            (overlay && (oy+height>=m->visual.height || ox+len>m->visual.width))) return btp_json_error(j,n,"rows must form a rectangle inside the map (maximum 64 x 64)");
        width=len;
        unsigned cell=j->nodes[n].first;
        for (unsigned x=0;x<len;++x) {
            unsigned t=0;
            if (a->version==1) {
                if (overlay && row[x]==' ') continue;
                while (t<a->tile_count && a->tiles[t].key!=(unsigned char)row[x]) ++t;
                if (t==a->tile_count) return btp_json_error(j,n,"row contains an undefined tile key");
            } else {
                if (overlay && j->nodes[cell].type=='"' && !strcmp(j->nodes[cell].text," ")) { cell=j->nodes[cell].next;continue; }
                if (!reference(j,cell,a->tiles,sizeof *a->tiles,a->tile_count,&t)) return 0;
                cell=j->nodes[cell].next;
            }
            m->cells[(oy+height)*64+ox+x]=(uint16_t)t;
        }
        ++height;
    }
    if (!height || (!overlay && (height<16 || width<16))) return btp_json_error(j,field,"map must be 16..64 tiles in each dimension");
    if (!overlay) { m->visual.width=(uint8_t)width;m->visual.height=(uint8_t)height; }
    return 1;
}
int btp_adventure_world_at(const BtpAdventure *a,unsigned world,int x,int y)
{
    if (!world || world>a->world_count) return -1;
    const BtpAuthoredWorld *w=&a->worlds[world-1];
    if (x<0 || y<0 || (unsigned)x>=w->width || (unsigned)y>=w->height) return -1;
    return (int)(w->base+(unsigned)y/64*(w->width/64)+(unsigned)x/64);
}
const BtpSceneTile *btp_scene_tile(const BtpAdventure *a,const BtpScene *m,int x,int y)
{
    if (m->world) {
        int wx=(int)m->origin_x+x,wy=(int)m->origin_y+y,index=btp_adventure_world_at(a,m->world,wx,wy);
        if (index<0) return NULL;
        m=&a->maps[index];x=wx-(int)m->origin_x;y=wy-(int)m->origin_y;
    }
    if (x<0 || y<0 || x>=m->visual.width || y>=m->visual.height) return NULL;
    return &a->tiles[m->cells[y*64+x]];
}
uint8_t btp_scene_rule(const BtpSceneTile *tile)
{
    static const uint8_t rules[]={0,31,15,47,85};
    return rules[tile->terrain];
}
static void compile_map(BtpAdventure *a,BtpScene *m)
{
    m->rules.width=m->visual.width;m->rules.height=m->visual.height;m->rules.authored=1;
    for (unsigned y=0;y<m->visual.height;++y) for (unsigned x=0;x<m->visual.width;++x) {
        BtpSceneTile *t=&a->tiles[m->cells[y*64+x]];unsigned at=y*m->visual.width+x;
        m->visual.tiles[at]=(uint8_t)(t->graphic&255u);m->rules.tiles[at]=btp_scene_rule(t);
    }
}
static int jigsaws(BtpJson *j,BtpAdventure *a)
{
    unsigned jigsaws=btp_json_optional(j,1,"jigsaws"),definitions[BTP_JIGSAWS];
    if (jigsaws) {
        if (!ids(j,"jigsaws",a->jigsaws,sizeof *a->jigsaws,BTP_JIGSAWS,&a->jigsaw_count,definitions)) return 0;
        for (unsigned i=0;i<a->jigsaw_count;++i) {
            unsigned z=definitions[i],grid=btp_json_field(j,z,"rows"),y=0;
            BtpJigsaw *piece=&a->jigsaws[i];
            if (!string(j,z,"name",piece->name,sizeof piece->name) || !btp_json_type(j,grid,'[')) return 0;
            for (unsigned r=j->nodes[grid].first;r;r=j->nodes[r].next) {
                unsigned x=0;if (y==8 || !btp_json_type(j,r,'[')) return btp_json_error(j,r,"jigsaw must be 8x8 tiles");
                for (unsigned c=j->nodes[r].first;c;c=j->nodes[c].next) {
                    unsigned tile;if (x==8 || !reference(j,c,a->tiles,sizeof *a->tiles,a->tile_count,&tile)) return btp_json_error(j,c,"jigsaw must contain 8x8 valid tile IDs");
                    piece->cells[y*8+x++]=(uint16_t)tile;
                }
                if (x!=8) return btp_json_error(j,r,"jigsaw must be 8x8 tiles");
                ++y;
            }
            if (y!=8 || !btp_json_done(j,z)) return btp_json_error(j,z,"jigsaw must be 8x8 tiles");
        }
    }
    return 1;
}
static int grow_maps(BtpJson *j,unsigned n,BtpAdventure *a,unsigned count)
{
    if (!count || count>BTP_SCENES) return btp_json_error(j,n,"invalid scene count");
    BtpScene *maps=realloc(a->maps,count*sizeof *maps);
    if (!maps) return btp_json_error(j,n,"cannot allocate authored scenes");
    a->maps=maps;
    memset(maps+a->map_count,0,(count-a->map_count)*sizeof *maps);
    return 1;
}

/* Check the shape and sector budget before materializing the terrain. */
static int world_dimensions(BtpJson *j,unsigned grid,unsigned *width,unsigned *height)
{
    if (!btp_json_type(j,grid,'[')) return 0;
    for (unsigned r=j->nodes[grid].first;r;r=j->nodes[r].next) {
        if (*height==128 || !btp_json_type(j,r,'[')) return btp_json_error(j,r,"world exceeds 128x128 jigsaws");
        unsigned x=0;
        for (unsigned c=j->nodes[r].first;c;c=j->nodes[c].next)
            if (++x>128) return btp_json_error(j,c,"world exceeds 128x128 jigsaws");
        if (!x || (*height && x!=*width)) return btp_json_error(j,r,"world rows must form a rectangle");
        *width=x;
        ++*height;
    }
    if (!*width || !*height || *width%8 || *height%8)
        return btp_json_error(j,grid,"world dimensions must be multiples of eight jigsaws (8..128)");
    return 1;
}

static int world(BtpJson *j,unsigned n,BtpAdventure *a,int plural)
{
    if (a->world_count==BTP_WORLDS) return btp_json_error(j,n,"at most 16 worlds");
    BtpAuthoredWorld *w=&a->worlds[a->world_count++];unsigned wi=a->world_count;
    if (!a->jigsaw_count || !string(j,n,"id",w->id,64) || !btp_content_id(w->id,1) || !string(j,n,"name",w->name,64)) return btp_json_error(j,n,"world needs jigsaws and a namespaced ID");
    for (unsigned i=0;i+1<wi;++i) if (!strcmp(a->worlds[i].id,w->id)) return btp_json_error(j,n,"duplicate world ID");
    if (a->version>=6 && btp_json_optional(j,n,"wading_tiles") &&
        !number(j,n,"wading_tiles",0,8,&w->wading_tiles)) return 0;
    unsigned grid=btp_json_field(j,n,"pieces"),width=0,height=0;
    if (!world_dimensions(j,grid,&width,&height)) return 0;
    unsigned sectors=width*height/64;
    if (a->map_count-a->local_count+sectors>(a->version>=4 ? BTP_LARGE_WORLD_SECTORS : BTP_WORLD_SECTORS))
        return btp_json_error(j,n,a->version>=4 ? "worlds share at most 768 sectors (3145728 tiles)" :
            "worlds share at most 256 sectors (1048576 tiles)");
    if (!grow_maps(j,n,a,a->map_count+sectors)) return 0;
    w->width=8*width;w->height=8*height;w->base=a->map_count;w->explore_offset=a->explore_cells;
    a->explore_cells+=width*height;
    for (unsigned y=0;y<w->height;y+=64) for (unsigned x=0;x<w->width;x+=64) {
        BtpScene *m=&a->maps[a->map_count++];m->origin_x=x;m->origin_y=y;m->world=wi;m->explore_offset=w->explore_offset;m->explore_width=width;m->explore_height=height;m->visual.width=m->visual.height=64;
        if (plural) snprintf(m->id,sizeof m->id,"world:planet-%u-sector-%u-%u",wi,x/64,y/64);
        else snprintf(m->id,sizeof m->id,"world:sector-%u-%u",x/64,y/64);
        for (unsigned k=0;k<a->local_count;++k) if (!strcmp(m->id,a->maps[k].id)) return btp_json_error(j,n,"map uses a reserved generated sector ID");
        snprintf(m->name,sizeof m->name,"%s",w->name);
    }
    unsigned py=0;
    for (unsigned r=j->nodes[grid].first;r;r=j->nodes[r].next,++py) {
        unsigned px=0;
        for (unsigned c=j->nodes[r].first;c;c=j->nodes[c].next,++px) {
            unsigned piece;
            if (!reference(j,c,a->jigsaws,sizeof *a->jigsaws,a->jigsaw_count,&piece)) return 0;
            BtpScene *m=&a->maps[w->base+(py/8)*(width/8)+px/8];
            unsigned at=(py%8)*8*64+(px%8)*8;
            for (unsigned y=0;y<8;++y)
                memcpy(m->cells+at+y*64,a->jigsaws[piece].cells+y*8,8*sizeof(uint16_t));
        }
    }
    unsigned patches=btp_json_field(j,n,"patches");if (!btp_json_type(j,patches,'[')) return 0;
    unsigned count=0;
    for (unsigned p=j->nodes[patches].first;p;p=j->nodes[p].next) {
        unsigned ox,oy,yy=0,ww=0,rs=btp_json_field(j,p,"rows");
        if (++count>4096 || !pair(j,btp_json_field(j,p,"at"),1023,&ox,&oy) || !btp_json_type(j,rs,'[')) return btp_json_error(j,p,"invalid world patch");
        for (unsigned r=j->nodes[rs].first;r;r=j->nodes[r].next) {
            unsigned xx=0;if (yy==64 || !btp_json_type(j,r,'[')) return btp_json_error(j,r,"patch exceeds 64x64");
            for (unsigned c=j->nodes[r].first;c;c=j->nodes[c].next) {
                unsigned t;int at=btp_adventure_world_at(a,wi,(int)(ox+xx),(int)(oy+yy));
                if (xx==64 || at<0 || !reference(j,c,a->tiles,sizeof *a->tiles,a->tile_count,&t)) return btp_json_error(j,c,"patch must fit inside world");
                BtpScene *m=&a->maps[at];m->cells[((oy+yy)&63u)*64+((ox+xx)&63u)]=(uint16_t)t;++xx;
            }
            if (!xx || (yy && xx!=ww)) return btp_json_error(j,r,"patch rows must form a rectangle");
            ww=xx;++yy;
        }
        if (!yy || !btp_json_done(j,p)) return btp_json_error(j,p,"empty world patch");
    }
    unsigned cities=btp_json_field(j,n,"cities");if (!btp_json_type(j,cities,'[')) return 0;
    for (unsigned c=j->nodes[cities].first;c;c=j->nodes[c].next) {
        unsigned city;if (!reference(j,c,a->maps,sizeof *a->maps,a->local_count,&city)) return 0;
        BtpScene *src=&a->maps[city];
        if (src->world || src->origin_x+src->visual.width>w->width || src->origin_y+src->visual.height>w->height) return btp_json_error(j,c,"duplicate city or city outside world");
        for (unsigned k=0;k<a->local_count;++k) {
            const BtpScene *other=&a->maps[k];if (other->world!=wi) continue;
            if (src->origin_x<other->origin_x+other->visual.width && other->origin_x<src->origin_x+src->visual.width &&
                src->origin_y<other->origin_y+other->visual.height && other->origin_y<src->origin_y+src->visual.height)
                return btp_json_error(j,c,"cities overlap on this world");
        }
        src->world=wi;src->explore_offset=w->explore_offset;src->explore_width=width;src->explore_height=height;
        for (unsigned y=0;y<src->visual.height;++y) for (unsigned x=0;x<src->visual.width;++x) {
            unsigned wx=src->origin_x+x,wy=src->origin_y+y;BtpScene *m=&a->maps[btp_adventure_world_at(a,wi,(int)wx,(int)wy)];
            m->cells[(wy&63u)*64+(wx&63u)]=src->cells[y*64+x];
        }
        for (unsigned i=0;i<src->entrance_count;++i) {
            unsigned wx=2*src->origin_x+src->entrances[i].x,wy=2*src->origin_y+src->entrances[i].y;
            BtpScene *m=&a->maps[btp_adventure_world_at(a,wi,(int)(wx/2),(int)(wy/2))];
            if (m->entrance_count==64) return btp_json_error(j,c,"world sector exceeds 64 entrances");
            BtpSceneEntrance *door=&m->entrances[m->entrance_count++];*door=src->entrances[i];door->x=(uint8_t)(wx&127u);door->y=(uint8_t)(wy&127u);
        }
    }
    for (unsigned i=w->base;i<a->map_count;++i) compile_map(a,&a->maps[i]);
    return btp_json_done(j,n);
}
int btp_scene_stand(const BtpScene *m,int x,int y,int mech)
{
    if (x<0 || y<0 || x>=2*m->rules.width-2 || y>=2*m->rules.height-(mech ? 2 : 0)) return 0;
    unsigned tile=btp_map_tile(&m->rules,mech ? x/2 : (x+1)/2,y/2);
    return tile<85 && (!mech || btp_map_tile(&m->rules,x/2+1,y/2)<85);
}
static int combat_definitions(BtpJson *j,BtpAdventure *a,const BtpDefinitions *d)
{
    unsigned records[BTP_COMBAT_HOOKS];
    if (btp_json_optional(j,1,"combat_groups")) {
        if (!ids(j,"combat_groups",a->groups,sizeof *a->groups,a->version>=6 ? BTP_COMBAT_GROUPS : BTP_V5_COMBAT_GROUPS,&a->group_count,records)) return 0;
        for (unsigned i=0;i<a->group_count;++i) {
            unsigned n=records[i];BtpCombatGroup *g=&a->groups[i];
            const char *const sides[]={"hostile","friendly","neutral"};
            if (!string(j,n,"name",g->name,sizeof g->name) || !REF(j,n,"encounter",a->battles,a->battle_count,&g->battle) ||
                !option(j,n,"affiliation",sides,3,&g->side) || !number(j,n,"reserve",0,1,&g->reserve)) return 0;
            if (btp_json_optional(j,n,"stock")) {
                if (!g->reserve) return btp_json_error(j,n,"only a reserve group can have stock");
                if (!number(j,n,"stock",0,65535,&g->stock)) return 0;
                g->finite=a->living=1;
            }
            if (btp_json_optional(j,n,"repeatable")) {
                if (a->version<4 || !g->finite) return btp_json_error(j,n,"repeatable waves require a v4 reserve with stock");
                if (!number(j,n,"repeatable",0,1,&g->repeatable)) return 0;
                a->progress=1;
            }
            const BtpScene *map=&a->maps[a->battles[g->battle].map];
            unsigned units=btp_json_field(j,n,"units");if (!btp_json_type(j,units,'[')) return 0;
            for (unsigned z=j->nodes[units].first;z;z=j->nodes[z].next) {
                if (g->count==12) return btp_json_error(j,z,"at most 12 units per combat group");
                BtpMissionActor *actor=&g->actors[g->count++];BtpSceneEnemy *unit=&actor->unit;
                unsigned kind,definition,x,y;const char *const kinds[]={"mech","person"};
                if (!option(j,z,"kind",kinds,2,&kind) || !reference(j,btp_json_field(j,z,"definition"),
                    kind ? (const void *)a->people : (const void *)d->mechs,
                    kind ? sizeof *a->people : sizeof *d->mechs,kind ? a->person_count : d->mech_count,&definition) ||
                    !pair(j,btp_json_field(j,z,"at"),127,&x,&y)) return 0;
                *unit=(BtpSceneEnemy){.x=(uint8_t)x,.y=(uint8_t)y,.infantry=(uint8_t)kind,.definition=(uint16_t)definition};
                if (btp_json_optional(j,z,"unit")) {
                    unsigned index;
                    if (!REF(j,z,"unit",a->tactical,a->tactical_count,&index)) return 0;
                    BtpTacticalUnit *u=&a->tactical[index];
                    if (u->group<BTP_COMBAT_GROUPS || (g->reserve && (a->version<6 || !g->finite || u->rounds || u->disabled)) || (u->rounds && kind))
                        return btp_json_error(j,z,"named unit needs one initial slot, and repair needs a vehicle or mech");
                    u->group=i;u->member=g->count-1;
                    actor->named=index+1;
                }
                if (!btp_scene_stand(map,(int)x,(int)y,!kind)) return btp_json_error(j,z,"group deployment anchor must be accessible terrain");
                if (btp_json_optional(j,z,"movement")) {
                    const char *const movement[]={"walk","run"};if (!option(j,z,"movement",movement,2,&actor->movement)) return 0;
                }
                if (!kind && d->mechs[definition].vehicle &&
                    (!btp_vehicle_terrain(d->mechs[definition].vehicle,btp_map_tile(&map->rules,(int)x/2,(int)y/2)) ||
                     !btp_vehicle_terrain(d->mechs[definition].vehicle,btp_map_tile(&map->rules,(int)x/2+1,(int)y/2))))
                    return btp_json_error(j,z,"group vehicle cannot deploy on this terrain");
                if (a->version>=6 && btp_json_optional(j,z,"spotter")) {
                    unsigned eye;
                    if (!actor->named || kind || g->reserve || !REF(j,z,"spotter",a->tactical,a->tactical_count,&eye))
                        return btp_json_error(j,z,"a spotter requires a named fixed mech or vehicle");
                    actor->spotter=eye+1;
                }
                unsigned waypoints=btp_json_optional(j,z,"waypoints");
                if (waypoints) {
                    if ((a->version<6 && g->side==BTP_SIDE_HOSTILE) || !btp_json_type(j,waypoints,'[')) return btp_json_error(j,z,"waypoints require a friendly or neutral actor");
                    for (unsigned p=j->nodes[waypoints].first;p;p=j->nodes[p].next) {
                        if (actor->waypoint_count==BTP_ACTOR_WAYPOINTS || !pair(j,p,127,&x,&y)) return btp_json_error(j,p,"at most 16 half-tile waypoints");
                        if (!btp_scene_stand(map,(int)x,(int)y,!kind)) return btp_json_error(j,p,"waypoint is blocked or outside encounter map");
                        if (!kind && d->mechs[definition].vehicle &&
                            (!btp_vehicle_terrain(d->mechs[definition].vehicle,btp_map_tile(&map->rules,(int)x/2,(int)y/2)) ||
                             !btp_vehicle_terrain(d->mechs[definition].vehicle,btp_map_tile(&map->rules,(int)x/2+1,(int)y/2))))
                            return btp_json_error(j,p,"vehicle cannot reach waypoint terrain");
                        actor->waypoints[actor->waypoint_count][0]=(uint8_t)x;actor->waypoints[actor->waypoint_count++][1]=(uint8_t)y;
                    }
                }
                if (!btp_json_done(j,z)) return 0;
            }
            if (g->reserve) for (unsigned k=1;k<g->count;++k)
                if (!!g->actors[k].named!=!!g->actors[0].named)
                    return btp_json_error(j,n,"name every member of a persistent reserve");
            if (!g->count || !btp_json_done(j,n)) return btp_json_error(j,n,"combat group needs units");
        }
    }
    for (unsigned g=0;g<a->group_count;++g) for (unsigned k=0;k<a->groups[g].count;++k) {
        BtpMissionActor *gun=&a->groups[g].actors[k];
        if (!gun->spotter) continue;
        const BtpTacticalUnit *eye=&a->tactical[gun->spotter-1];
        if (eye->group>=a->group_count || a->groups[eye->group].battle!=a->groups[g].battle ||
            a->groups[eye->group].side!=a->groups[g].side || gun->spotter==gun->named ||
            gun->waypoint_count || a->groups[g].side==BTP_SIDE_NEUTRAL)
            return btp_json_error(j,1,"spotter and stationary battery need distinct actors on the same side in one encounter");
    }
    if (btp_json_optional(j,1,"combat_hooks")) {
        if (!ids(j,"combat_hooks",a->hooks,sizeof *a->hooks,a->version>=6 ? BTP_COMBAT_HOOKS : BTP_V5_COMBAT_HOOKS,&a->hook_count,records)) return 0;
        for (unsigned i=0;i<a->hook_count;++i) {
            unsigned n=records[i];BtpCombatHook *h=&a->hooks[i];
            const char *const kinds[]={"start","round_start","round_end","destroyed","arrival"},*const repeats[]={"once","always"};
            h->group=BTP_COMBAT_GROUPS;
            if (!REF(j,n,"encounter",a->battles,a->battle_count,&h->battle) || !option(j,n,"when",kinds,5,&h->when) ||
                !option(j,n,"repeat",repeats,2,&h->repeat) || !next(j,n,"event",a,&h->event)) return 0;
            if (h->when==BTP_HOOK_ROUND_START || h->when==BTP_HOOK_ROUND_END) {
                if (!number(j,n,"round",1,65535,&h->first) || !number(j,n,"every",0,65535,&h->every)) return 0;
            }
            if (h->when==BTP_HOOK_ARRIVAL || (h->when==BTP_HOOK_DESTROYED && btp_json_optional(j,n,"group"))) {
                if (!REF(j,n,"group",a->groups,a->group_count,&h->group) || a->groups[h->group].battle!=h->battle)
                    return btp_json_error(j,n,"hook group must belong to the same encounter");
            }
            if (!btp_json_done(j,n)) return 0;
        }
    }
    for (unsigned i=0;i<a->battle_count;++i) {
        unsigned count=a->battles[i].count;
        for (unsigned k=0;k<a->group_count;++k) if (a->groups[k].battle==i) count+=a->groups[k].count;
        if (!count || count>12) return btp_json_error(j,1,"each encounter needs 1..12 non-party units including reserves");
        if (a->battles[i].scripted) a->combat_missions=1;
    }
    if (a->group_count || a->hook_count) a->combat_missions=1;
    if (a->combat_missions) a->mission_state=1;
    return 1;
}
static int combat_hook_routes(BtpJson *j,const BtpAdventure *a,const unsigned *nodes)
{
    uint8_t seen[BTP_EVENT_NODES]={0};unsigned queue[BTP_EVENT_NODES],count=0;
    for (unsigned i=0;i<a->hook_count;++i) {
        unsigned n=a->hooks[i].event;if (!seen[n]) { seen[n]=1;queue[count++]=n; }
    }
    for (unsigned at=0;at<count;++at) {
        unsigned n=queue[at];const BtpEventNode *e=&a->nodes[n];unsigned edges[6],length=0;
        switch (e->op) {
        case BTP_EVENT_END:break;
        case BTP_EVENT_PICTURE:
            edges[length++]=0;
            if (e->next[5]!=BTP_EVENT_NODES) edges[length++]=5;
            break;
        case BTP_EVENT_SAY:case BTP_EVENT_FLAG:edges[length++]=0;break;
        case BTP_EVENT_REWARD:case BTP_EVENT_IF:case BTP_EVENT_VARIABLE:case BTP_EVENT_OBJECTIVE:
        case BTP_EVENT_TERRAIN:case BTP_EVENT_ACTOR:case BTP_EVENT_CHECK:case BTP_EVENT_REINFORCE:case BTP_EVENT_BATTLE_END:edges[length++]=0;edges[length++]=1;break;
        case BTP_EVENT_OWNED_SERVICE:case BTP_EVENT_TACTICAL_UNIT:edges[length++]=0;edges[length++]=1;edges[length++]=2;break;
        case BTP_EVENT_CHOICE:case BTP_EVENT_LUA:
            for (unsigned i=0;i<e->count;++i) edges[length++]=i;
            edges[length++]=5;break;
        default:return btp_json_error(j,nodes[n],"combat hook cannot start a battle, use services, transfer, wait, travel, recruit or finish the game. Use end to resume combat");
        }
        for (unsigned i=0;i<length;++i) { unsigned target=e->next[edges[i]];if (!seen[target]) { seen[target]=1;queue[count++]=target; } }
    }
    return 1;
}
int btp_adventure_load(const char *path,const BtpDefinitions *d,BtpAdventure *out,char error[256])
{
    BtpAdventure *a=calloc(1,sizeof *a);BtpJson j={0};int ok=0;char text[64];unsigned v;
    unsigned tiles[BTP_SCENE_TILES],maps[BTP_LOCAL_SCENES],people[BTP_SCENE_PEOPLE],shops[BTP_SCENE_SHOPS],battles[BTP_SCENE_BATTLES],nodes[BTP_EVENT_NODES];
    if (!a) return 0;
    if (!btp_json_load_large(&j,path,error)) goto done;
    const char *const formats[]={"btp-adventure-v1","btp-adventure-v2","btp-adventure-v3","btp-adventure-v4","btp-adventure-v5","btp-adventure-v6"};
    if (!string(&j,1,"format",text,sizeof text) || !number(&j,1,"schema_version",1,6,&a->version) ||
        strcmp(text,formats[a->version-1])) {
        btp_json_error(&j,1,"expected btp-adventure-v1/v2/v3/v4/v5/v6 with matching schema version");goto done;
    }
    /* v3 and later use versioned mission persistence, even before the first
       variable or objective is added. Old packages keep byte-identical saves. */
    a->mission_state=a->version>=3;
    a->progress=a->version>=6; /* Even a small v6 project writes the same versioned save layout. */
    unsigned event_limit=a->version>=6 ? BTP_EVENT_NODES :
        a->version>=3 ? BTP_V5_EVENT_NODES : BTP_LEGACY_EVENT_NODES;
    unsigned local_limit=a->version>=3 ? BTP_LOCAL_SCENES : BTP_LEGACY_LOCAL_SCENES;
    unsigned local=btp_json_field(&j,1,"maps"),local_count=0;
    if (!btp_json_type(&j,local,'[')) goto done;
    for (unsigned m=j.nodes[local].first;m;m=j.nodes[m].next) {
        if (++local_count>local_limit) { btp_json_error(&j,m,"too many definitions");goto done; }
    }
    if (!grow_maps(&j,local,a,local_count)) goto done;
    if (!ids(&j,"tiles",a->tiles,sizeof *a->tiles,a->version==1 ? 64u : BTP_SCENE_TILES,&a->tile_count,tiles) ||
        !ids(&j,"maps",a->maps,sizeof *a->maps,a->version>=3 ? BTP_LOCAL_SCENES : BTP_LEGACY_LOCAL_SCENES,&a->map_count,maps) ||
        !ids(&j,"people",a->people,sizeof *a->people,a->version>=5 ? BTP_SCENE_PEOPLE : 16u,&a->person_count,people) ||
        !ids(&j,"shops",a->shops,sizeof *a->shops,a->version>=5 ? BTP_SCENE_SHOPS : 16u,&a->shop_count,shops) ||
        !ids(&j,"encounters",a->battles,sizeof *a->battles,a->version>=3 ? BTP_SCENE_BATTLES : BTP_LEGACY_SCENE_BATTLES,&a->battle_count,battles) ||
        !ids(&j,"events",a->nodes,sizeof *a->nodes,event_limit,&a->node_count,nodes)) goto done;
    if (!a->tile_count || !a->map_count || !a->person_count || !a->node_count) { btp_json_error(&j,1,"tiles, maps, people and events cannot be empty");goto done; }
    unsigned flags=btp_json_field(&j,1,"flags");if (!btp_json_type(&j,flags,'[')) goto done;
    for (unsigned n=j.nodes[flags].first;n;n=j.nodes[n].next) {
        if (a->flag_count==64) { btp_json_error(&j,n,"too many flags");goto done; }
        char *id=a->flags[a->flag_count];if (!btp_json_string(&j,n,id,64)) goto done;
        if (!btp_content_id(id,1)) { btp_json_error(&j,n,"expected namespaced flag ID");goto done; }
        for (unsigned k=0;k<a->flag_count;++k) if (!strcmp(id,a->flags[k])) { btp_json_error(&j,n,"duplicate flag ID");goto done; }
        ++a->flag_count;
    }
    unsigned objectives=btp_json_optional(&j,1,"objectives");
    if (objectives) {
        if (!btp_json_type(&j,objectives,'[')) goto done;
        for (unsigned n=j.nodes[objectives].first;n;n=j.nodes[n].next) {
            if (a->objective_count==(a->version>=3 ? BTP_OBJECTIVES : BTP_LEGACY_OBJECTIVES)) {
                btp_json_error(&j,n,a->version>=3 ? "at most 128 objectives" : "at most 32 objectives (upgrade to adventure v3 for 128)");goto done;
            }
            BtpObjective *o=&a->objectives[a->objective_count];
            if (!string(&j,n,"id",o->id,sizeof o->id) || !btp_content_id(o->id,1) ||
                !string(&j,n,"title",o->title,sizeof o->title) || !string(&j,n,"text",o->text,sizeof o->text)) goto done;
            if (btp_json_optional(&j,n,"initial")) {
                if (!option(&j,n,"initial",objective_states,4,&o->initial)) goto done;
                o->explicit_state=1;a->mission_state=1;
            } else if (!REF(&j,n,"active",a->flags,a->flag_count,&o->active) ||
                !REF(&j,n,"complete",a->flags,a->flag_count,&o->complete)) goto done;
            if (!btp_json_done(&j,n)) goto done;
            for (unsigned i=0;i<a->objective_count;++i) if (!strcmp(a->objectives[i].id,o->id)) { btp_json_error(&j,n,"duplicate objective ID");goto done; }
            char lines[96][28];if (btp_event_lines(o->text,lines)>13) { btp_json_error(&j,n,"objective text exceeds 13 wrapped lines");goto done; }
            ++a->objective_count;
        }
    }
    for (unsigned i=0;i<a->tile_count;++i) {
        unsigned n=tiles[i];BtpSceneTile *t=&a->tiles[i];char key[2];
        const char *const sheets[]={"chi:land","chi:destroyed","package:tiles","package:art"},*const terrain[]={"clear","rough","water","woods","wall"};
        if (a->version==1) {
            if (!string(&j,n,"key",key,sizeof key) || key[0]==' ') goto done;
            t->key=(uint8_t)key[0];
            for (unsigned k=0;k<i;++k) if (a->tiles[k].key==t->key) { btp_json_error(&j,n,"duplicate tile key");goto done; }
        }
        if (!option(&j,n,"sheet",sheets,a->version==1 ? 3u : 4u,&v)) goto done;
        t->sheet=(uint8_t)v;
        if (t->sheet==3) { if (!string(&j,n,"graphic",t->image,sizeof t->image)) goto done;t->graphic=65535; }
        else { if (!number(&j,n,"graphic",0,t->sheet==2 && a->version>=2 ? 4095u : 249u,&v)) goto done;t->graphic=(uint16_t)v; }
        if (!option(&j,n,"terrain",terrain,5,&v)) goto done;
        t->terrain=(uint8_t)v;
        if (!number(&j,n,"mini_color",0,15,&v) || !btp_json_done(&j,n)) goto done;
        t->color=(uint8_t)v;
    }
    for (unsigned i=0;i<a->map_count;++i) {
        unsigned n=maps[i];BtpScene *m=&a->maps[i];
        if (!string(&j,n,"name",m->name,sizeof m->name) || !pair(&j,btp_json_field(&j,n,"origin"),a->version>=4 ? 1008 : 960,&m->origin_x,&m->origin_y) ||
            !rows(&j,btp_json_field(&j,n,"rows"),a,m,0,0,0)) goto done;
        if (a->version>=4 && (m->origin_x+m->visual.width>1024 || m->origin_y+m->visual.height>1024)) {
            btp_json_error(&j,n,"map extends beyond 1024x1024 tiles");goto done;
        }
        unsigned overlays=btp_json_field(&j,n,"overlays");if (!btp_json_type(&j,overlays,'[')) goto done;
        unsigned count=0;
        for (unsigned o=j.nodes[overlays].first;o;o=j.nodes[o].next) {
            unsigned x,y;if (++count>32) { btp_json_error(&j,o,"at most 32 overlays per map");goto done; }
            if (!pair(&j,btp_json_field(&j,o,"at"),63,&x,&y) || !rows(&j,btp_json_field(&j,o,"rows"),a,m,x,y,1) || !btp_json_done(&j,o)) goto done;
        }
        compile_map(a,m);
        for (unsigned k=0;a->version==1 && k<i;++k) {
            const BtpScene *b=&a->maps[k];
            if (m->origin_x<b->origin_x+b->visual.width && b->origin_x<m->origin_x+m->visual.width &&
                m->origin_y<b->origin_y+b->visual.height && b->origin_y<m->origin_y+m->visual.height) { btp_json_error(&j,n,"world map extents overlap; use local overlays instead");goto done; }
        }
        unsigned doors=btp_json_field(&j,n,"entrances");if (!btp_json_type(&j,doors,'[')) goto done;
        for (unsigned door=j.nodes[doors].first;door;door=j.nodes[door].next) {
            if (m->entrance_count==BTP_SCENE_ENTRANCES) { btp_json_error(&j,door,"at most 16 entrances per map");goto done; }
            BtpSceneEntrance *e=&m->entrances[m->entrance_count++];unsigned x,y;
            e->person=255;e->icon=65535;
            if (!string(&j,door,"id",e->id,64) || !btp_content_id(e->id,1) || !string(&j,door,"name",e->name,sizeof e->name) ||
                !pair(&j,btp_json_field(&j,door,"at"),127,&x,&y) || !next(&j,door,"event",a,&e->event)) goto done;
            unsigned person=btp_json_optional(&j,door,"person");
            if (person) { if (!reference(&j,person,a->people,sizeof *a->people,a->person_count,&v)) goto done;e->person=(uint8_t)v; }
            unsigned icon=btp_json_optional(&j,door,"icon");
            if (icon && (a->version<2 || !btp_json_string(&j,icon,e->image,sizeof e->image))) goto done;
            if (!btp_json_done(&j,door)) goto done;
            e->x=(uint8_t)x;e->y=(uint8_t)y;
            if (!btp_scene_stand(m,(int)x,(int)y,0)) { btp_json_error(&j,door,"entrance must be on accessible ground in front of the building");goto done; }
            for (unsigned k=0;k+1<m->entrance_count;++k) if (!strcmp(e->id,m->entrances[k].id) || (e->x==m->entrances[k].x && e->y==m->entrances[k].y)) { btp_json_error(&j,door,"duplicate entrance ID/position");goto done; }
        }
        if (!btp_json_done(&j,n)) goto done;
    }
    a->local_count=a->map_count;
    if (a->version>=2) {
        if (!jigsaws(&j,a)) goto done;
        unsigned single=btp_json_optional(&j,1,"world"),many=btp_json_optional(&j,1,"worlds");
        if (single && many) { btp_json_error(&j,many,"choose world or worlds, not both");goto done; }
        if (single && !world(&j,single,a,0)) goto done;
        if (many) {
            if (!btp_json_type(&j,many,'[')) goto done;
            for (unsigned n=j.nodes[many].first;n;n=j.nodes[n].next) if (!world(&j,n,a,1)) goto done;
        }
    }
    /* Local interiors not placed on a planet still need their own discovery
       region. They must never reveal terrain on a planet at the same XY. */
    if (a->world_count || a->version>=3) for (unsigned i=0;i<a->local_count;++i) {
        BtpScene *m=&a->maps[i];if (m->world) continue;
        m->explore_offset=a->explore_cells;
        m->explore_width=(m->origin_x%8+m->visual.width+7)/8;
        m->explore_height=(m->origin_y%8+m->visual.height+7)/8;
        a->explore_cells+=m->explore_width*m->explore_height;
        if (a->explore_cells>(a->version>=4 ? BTP_LARGE_DISCOVERY : BTP_AUTHORED_DISCOVERY)) {
            btp_json_error(&j,1,"worlds and unplaced local maps exceed discovery capacity");goto done;
        }
    }
    for (unsigned i=0;i<a->person_count;++i) {
        unsigned n=people[i];uint8_t *p=a->people[i].record;
        a->people[i].graphic=65535;
        unsigned image=btp_json_optional(&j,n,"image");
        if (image && !btp_json_string(&j,image,a->people[i].image,sizeof a->people[i].image)) goto done;
        const char *const names[]={"chi:jason","chi:rex","chi:edward","chi:russ","chi:rick","chi:zeke","chi:possum","chi:marco","chi:rusty","chi:hunter"};
        unsigned identity=btp_json_field(&j,n,"identity");
        if (!btp_json_string(&j,identity,text,sizeof text)) goto done;
        for (v=0;v<10 && strcmp(text,names[v]);++v) {}
        if (v==10) {
            /* Match canonical decimal keys. In particular actor:01 must
               never become a second spelling for an occupied slot. */
            unsigned maximum=a->version>=5 ? BTP_SCENE_PEOPLE : 10u;
            for (v=0;v<maximum;++v) {
                char label[16];snprintf(label,sizeof label,"actor:%u",v);
                if (!strcmp(text,label)) break;
            }
            if (v==maximum) { btp_json_error(&j,identity,"unsupported actor identity");goto done; }
        }
        unsigned name=btp_json_optional(&j,n,"name");
        if (name && !btp_json_string(&j,name,a->people[i].name,sizeof a->people[i].name)) goto done;
        if (a->version>=5) {
            if (v>=10 && !a->people[i].name[0]) { btp_json_error(&j,n,"new actor identities require a name");goto done; }
            for (unsigned k=0;k<i;++k) if (a->people[k].record[0]==v) {
                btp_json_error(&j,identity,"duplicate actor identity");goto done;
            }
        }
        p[0]=(uint8_t)v;
        const char *const keys[]={"attributes","skills"};
        for (unsigned k=0;k<2;++k) {
            unsigned array=btp_json_field(&j,n,keys[k]),count=0;
            if (!btp_json_type(&j,array,'[')) goto done;
            for (unsigned z=j.nodes[array].first;z;z=j.nodes[z].next) {
                if (count==(k ? 7u : 3u) || !btp_json_uint(&j,z,k ? 0u : 2u,k ? 4u : 12u,&v)) { btp_json_error(&j,z,"invalid attributes/skills array");goto done; }
                p[(k ? 4u : 1u)+count++]=(uint8_t)v;
            }
            if (count!=(k ? 7u : 3u)) { btp_json_error(&j,array,"wrong attributes/skills count");goto done; }
        }
        if (!number(&j,n,"weapon",0,13,&v)) goto done;
        p[11]=(uint8_t)v;
        if (!number(&j,n,"armor",0,5,&v)) goto done;
        static const uint8_t armor[]={0,25,40,30,50,50};p[12]=8;p[13]=(uint8_t)v;p[14]=armor[v];p[15]=(uint8_t)(10*p[1]);
        if (btp_json_optional(&j,n,"health")) {
            if (a->version<6 || !number(&j,n,"health",1,p[15],&v)) goto done;
            p[15]=(uint8_t)v;
        }
        if (!btp_json_done(&j,n)) goto done;
    }
    for (unsigned i=0;i<a->shop_count;++i) {
        unsigned n=shops[i],array=btp_json_field(&j,n,"stock");BtpSceneShop *s=&a->shops[i];
        if (!btp_json_type(&j,array,'[')) goto done;
        for (unsigned z=j.nodes[array].first;z;z=j.nodes[z].next) {
            if (s->count==256 || !reference(&j,z,d->mechs,sizeof *d->mechs,d->mech_count,&v)) goto done;
            for (unsigned k=0;k<s->count;++k) if (s->stock[k]==v) { btp_json_error(&j,z,"duplicate stock ID");goto done; }
            s->stock[s->count++]=(uint16_t)v;
        }
        if (!s->count || !btp_json_done(&j,n)) { btp_json_error(&j,n,"shop stock cannot be empty");goto done; }
    }
    for (unsigned i=0;i<a->battle_count;++i) {
        unsigned n=battles[i];BtpSceneBattle *b=&a->battles[i];
        if (btp_json_optional(&j,n,"completion")) {
            const char *const modes[]={"eliminate","scripted"};if (!option(&j,n,"completion",modes,2,&b->scripted)) goto done;
        }
        if (btp_json_optional(&j,n,"practice_mech")) {
            if (a->version<6 || !REF(&j,n,"practice_mech",d->mechs,d->mech_count,&v) || d->mechs[v].vehicle) {
                btp_json_error(&j,n,"practice_mech requires an adventure v6 BattleMech");goto done;
            }
            b->practice_mech=v+1;
            a->combat_missions=1;
        }
        unsigned arc=btp_json_optional(&j,n,"arm_arc");
        if (arc) {
            const char *const compass[]={"north","east","south","west"};
            if (a->version<6 || !REF(&j,arc,"mech",d->mechs,d->mech_count,&v) || d->mechs[v].vehicle ||
                !option(&j,arc,"facing",compass,4,&b->arc_facing) || !btp_json_done(&j,arc)) {
                btp_json_error(&j,n,"arm_arc requires a v6 BattleMech and a cardinal facing");goto done;
            }
            b->arc_mech=v+1;
            a->combat_missions=1;
        }
        if (!REF(&j,n,"map",a->maps,a->map_count,&b->map) || !pair(&j,btp_json_field(&j,n,"party_at"),127,&b->x,&b->y)) goto done;
        BtpScene *m=&a->maps[b->map];
        if (!btp_scene_stand(m,(int)b->x,(int)b->y,0) || !btp_scene_stand(m,(int)b->x,(int)b->y-2,1)) { btp_json_error(&j,n,"party spawn is blocked");goto done; }
        unsigned array=btp_json_field(&j,n,"enemies"),mechs=0,infantry=0;
        if (!btp_json_type(&j,array,'[')) goto done;
        for (unsigned z=j.nodes[array].first;z;z=j.nodes[z].next) {
            if (b->count==12) { btp_json_error(&j,z,"at most 12 enemies");goto done; }
            BtpSceneEnemy *e=&b->enemies[b->count++];const char *const types[]={"mech","person"};unsigned x,y;
            if (!option(&j,z,"kind",types,2,&v)) goto done;
        e->infantry=(uint8_t)v;
            if (!reference(&j,btp_json_field(&j,z,"definition"),v ? (const void *)a->people : (const void *)d->mechs,
                v ? sizeof *a->people : sizeof *d->mechs,v ? a->person_count : d->mech_count,&v) ||
                !pair(&j,btp_json_field(&j,z,"at"),127,&x,&y) || !btp_json_done(&j,z)) goto done;
            e->definition=(uint16_t)v;e->x=(uint8_t)x;e->y=(uint8_t)y;
            if (!btp_scene_stand(m,(int)x,(int)y,!e->infantry) || (e->infantry ? ++infantry>8 : ++mechs>4)) { btp_json_error(&j,z,"enemy spawn blocked or exceeds 4 mechs / 8 infantry");goto done; }
            if (!e->infantry && d->mechs[v].vehicle &&
                (!btp_vehicle_terrain(d->mechs[v].vehicle,btp_map_tile(&m->rules,(int)x/2,(int)y/2)) ||
                 !btp_vehicle_terrain(d->mechs[v].vehicle,btp_map_tile(&m->rules,(int)x/2+1,(int)y/2)))) {
                btp_json_error(&j,z,"enemy vehicle cannot use this terrain");goto done;
            }
            for (unsigned k=0;k+1<b->count;++k) if (abs((int)x-b->enemies[k].x)<3 && abs((int)y-b->enemies[k].y)<3) { btp_json_error(&j,z,"enemy spawns overlap");goto done; }
        }
        if (!btp_json_done(&j,n)) goto done;
    }
    if (!living_definitions(&j,a) || !mission_definitions(&j,a) ||
        !progression_definitions(&j,a,d) || !combat_definitions(&j,a,d)) goto done;
    for (unsigned i=0;i<a->node_count;++i) {
        unsigned n=nodes[i];BtpEventNode *e=&a->nodes[i];
        const char *const ops[]={"end","say","choice","if","flag","reward","recruit","transfer","shop","battle","lua","finish","picture","repair","rearm","heal","salvage","variable","objective","check","reinforce","battle_end",
            "call","return","chi_native","chi_if","chi_sound","chi_film","terrain","actor","travel","wait",
            "contract","pay_debt","tactical_unit","loan_strain","hangar","owned_service","load_game","supply","payment"};
        if (!option(&j,n,"op",ops,sizeof ops/sizeof *ops,&e->op)) goto done;
        if (a->version==1 && e->op==BTP_EVENT_PICTURE) { btp_json_error(&j,n,"picture requires adventure v2");goto done; }
        if (btp_json_optional(&j,n,"sound") && (a->version<6 ||
            (e->op!=BTP_EVENT_PICTURE && e->op!=BTP_EVENT_SAY) || !number(&j,n,"sound",1,18,&e->sound))) {
            btp_json_error(&j,n,"sound requires a v6 say or picture and a program from 1 to 18");goto done;
        }
        e->picture=65535;unsigned image=btp_json_optional(&j,n,"image");
        if (image && (a->version<2 || !btp_json_string(&j,image,e->image,sizeof e->image) ||
            (e->op!=BTP_EVENT_PICTURE && e->op!=BTP_EVENT_SAY && e->op!=BTP_EVENT_CHOICE && e->op!=BTP_EVENT_FINISH))) goto done;
        if (e->op==BTP_EVENT_PICTURE && !image) { btp_json_error(&j,n,"picture event requires an image");goto done; }
        if (e->op==BTP_EVENT_PICTURE) {
            /* Bare pictures retain full-screen placement. A caption reserves
               the bottom 72 pixels, with separate heading and prompt rows. */
            unsigned caption=btp_json_optional(&j,n,"text"),heading=btp_json_optional(&j,n,"heading");
            unsigned cancel=btp_json_optional(&j,n,"cancel");
            e->next[5]=BTP_EVENT_NODES;
            if (cancel) {
                unsigned target;
                if (!reference(&j,cancel,a->nodes,sizeof *a->nodes,a->node_count,&target)) goto done;
                e->next[5]=(uint16_t)target;
            }
            if (heading && !btp_json_string(&j,heading,e->heading,sizeof e->heading)) goto done;
            if (heading && !caption) { btp_json_error(&j,n,"picture heading requires caption text");goto done; }
            if (caption) {
                char lines[4][39];
                if (!btp_json_string(&j,caption,e->text,153)) goto done;
                unsigned count=btp_picture_lines(e->text,lines);
                if (!count || count>4) { btp_json_error(&j,n,"picture caption needs 1-4 rows of 38 characters");goto done; }
            }
        }
        unsigned portrait=btp_json_optional(&j,n,"portrait");
        if (portrait) {
            const char *const art[]={"none","broker","training","lounge","prison","inventor","cinema","hospital","comstar","clothes","video-hut","mayor"};
            if (!option(&j,n,"portrait",art,12,&e->portrait)) goto done;
        }
        if (e->op==BTP_EVENT_SAY || e->op==BTP_EVENT_FINISH || e->op==BTP_EVENT_CHOICE) if (!string(&j,n,"text",e->text,e->op==BTP_EVENT_CHOICE ? 241 : sizeof e->text)) goto done;
        if (e->op==BTP_EVENT_CHOICE) {
            unsigned options=btp_json_field(&j,n,"options");if (!btp_json_type(&j,options,'[')) goto done;
            for (unsigned z=j.nodes[options].first;z;z=j.nodes[z].next) {
                if (e->count==5) { btp_json_error(&j,z,"at most five choices plus cancel");goto done; }
                if (!string(&j,z,"label",e->labels[e->count],25) || !next(&j,z,"next",a,&e->next[e->count]) || !btp_json_done(&j,z)) goto done;
                ++e->count;
            }
            if (!e->count || !next(&j,n,"cancel",a,&e->next[5])) goto done;
        } else if (e->op!=BTP_EVENT_END && e->op!=BTP_EVENT_RETURN && e->op!=BTP_EVENT_CHI_IF && e->op!=BTP_EVENT_FINISH && e->op!=BTP_EVENT_LUA && e->op!=BTP_EVENT_IF && e->op!=BTP_EVENT_BATTLE && e->op!=BTP_EVENT_CHECK) {
            if (!next(&j,n,"next",a,&e->next[0])) goto done;
        }
        switch (e->op) {
        case BTP_EVENT_OWNED_SERVICE: {
            const char *const bays[]={"most_valuable","bay_1","bay_2","bay_3","bay_4"};
            if (a->version<6 || !option(&j,n,"bay",bays,5,&e->argument) ||
                !number(&j,n,"cost",0,BTP_CONTRACT_AMOUNT,&e->value) ||
                !number(&j,n,"rounds",1,255,&e->count) || !pair(&j,btp_json_field(&j,n,"at"),127,&e->x,&e->y) ||
                !next(&j,n,"failure",a,&e->next[1]) || !next(&j,n,"unchanged",a,&e->next[2])) goto done;
            a->progress=1;break;
        }
        case BTP_EVENT_SUPPLY: {
            const char *const kinds[]={"medical","surgery","mapper"};
            if (a->version<6 || !option(&j,n,"item",kinds,3,&e->argument) ||
                !number(&j,n,"cost",0,BTP_CONTRACT_AMOUNT,&e->value) ||
                !next(&j,n,"failure",a,&e->next[1]) || !next(&j,n,"unchanged",a,&e->next[2])) goto done;
            break;
        }
        case BTP_EVENT_PAYMENT:
            if (a->version<6 || !number(&j,n,"cost",0,BTP_CONTRACT_AMOUNT,&e->value) ||
                !number(&j,n,"pay",0,BTP_CONTRACT_AMOUNT,&e->argument) ||
                !next(&j,n,"failure",a,&e->next[1])) goto done;
            break;
        case BTP_EVENT_LOAD_GAME:case BTP_EVENT_HANGAR:
            if (a->version<6) { btp_json_error(&j,n,"this service requires adventure v6");goto done; }
            break;
        case BTP_EVENT_LOAN_STRAIN:
            if (a->version<6 || !REF(&j,n,"contract",a->contracts,a->contract_count,&e->argument) ||
                !a->contracts[e->argument].issue_loss || !next(&j,n,"failure",a,&e->next[1]) ||
                !number(&j,n,"points",1,255,&e->value)) {
                btp_json_error(&j,n,"loan_strain requires v6 and a contract with a damaged issue panel");goto done;
            }
            break;
        case BTP_EVENT_CONTRACT:case BTP_EVENT_PAY_DEBT:case BTP_EVENT_TACTICAL_UNIT: {
            const char *const contract_actions[]={"accept","settle","abandon"},*const unit_actions[]={"disable","repair"};
            a->progress=1;
            if (!next(&j,n,"failure",a,&e->next[1]) || !next(&j,n,"unchanged",a,&e->next[2])) goto done;
            if (e->op==BTP_EVENT_CONTRACT) {
                if (!REF(&j,n,"contract",a->contracts,a->contract_count,&e->argument) ||
                    !option(&j,n,"action",contract_actions,3,&e->value)) goto done;
            } else if (e->op==BTP_EVENT_TACTICAL_UNIT) {
                if (!REF(&j,n,"unit",a->tactical,a->tactical_count,&e->argument) ||
                    !option(&j,n,"action",unit_actions,2,&e->value)) goto done;
                if (!a->tactical[e->argument].rounds) {
                    btp_json_error(&j,n,"disable and repair require a unit with repair_rounds");goto done;
                }
                if (a->tactical[e->argument].group==BTP_COMBAT_GROUPS) {
                    btp_json_error(&j,n,"assign this named unit to a combat group before scheduling its repair");goto done;
                }
            } else if (!number(&j,n,"amount",1,UINT32_MAX,&e->value)) goto done;
            break;
        }
        case BTP_EVENT_TERRAIN:case BTP_EVENT_ACTOR:case BTP_EVENT_TRAVEL:case BTP_EVENT_WAIT:
            a->living=1;
            if (!next(&j,n,"failure",a,&e->next[1])) goto done;
            if (e->op==BTP_EVENT_WAIT) {
                if (!number(&j,n,"minutes",1,BTP_COUNTER_MAX,&e->value)) goto done;
            } else if (e->op==BTP_EVENT_TRAVEL) {
                if (!REF(&j,n,"link",a->links,a->link_count,&e->argument)) goto done;
            } else {
                if (!number(&j,n,"value",0,1,&e->value)) goto done;
                if (e->op==BTP_EVENT_ACTOR) {
                    if (!REF(&j,n,"actor",a->actors,a->actor_count,&e->argument)) goto done;
                } else if (!REF(&j,n,"change",a->changes,a->change_count,&e->argument)) goto done;
            }
            break;
        case BTP_EVENT_CALL:
            if (!REF(&j,n,"event",a->nodes,a->node_count,&e->argument) || !next(&j,n,"cancel",a,&e->next[2]) ||
                !next(&j,n,"failure",a,&e->next[1])) goto done;
            break;
        case BTP_EVENT_RETURN: {
            const char *const outcomes[]={"success","failure","cancel"};
            if (!option(&j,n,"result",outcomes,3,&e->value)) goto done;
            break;
        }
        case BTP_EVENT_CHI_NATIVE:
            if (!string(&j,n,"call",e->text,64) || !btp_content_id(e->text,1) ||
                !next(&j,n,"failure",a,&e->next[1]) || !next(&j,n,"cancel",a,&e->next[2])) goto done;
            break;
        case BTP_EVENT_CHI_IF:
            if (!number(&j,n,"story_index",0,99,&e->argument) || !number(&j,n,"value",0,255,&e->value) ||
                !next(&j,n,"then",a,&e->next[0]) || !next(&j,n,"else",a,&e->next[1])) goto done;
            break;
        case BTP_EVENT_CHI_SOUND:case BTP_EVENT_CHI_FILM:
            if (!number(&j,n,e->op==BTP_EVENT_CHI_SOUND ? "program" : "film",e->op==BTP_EVENT_CHI_SOUND ? 1u : 0u,
                e->op==BTP_EVENT_CHI_SOUND ? 18u : 21u,&e->argument) || !next(&j,n,"failure",a,&e->next[1])) goto done;
            break;
        case BTP_EVENT_REINFORCE:
            if (!REF(&j,n,"group",a->groups,a->group_count,&e->argument) || !number(&j,n,"radius",0,8,&e->value) ||
                !next(&j,n,"failure",a,&e->next[1])) goto done;
            break;
        case BTP_EVENT_BATTLE_END: {
            const char *const outcomes[]={"win","loss","flee"};
            if (!option(&j,n,"result",outcomes,3,&e->value) || !next(&j,n,"failure",a,&e->next[1])) goto done;
            break;
        }
        case BTP_EVENT_VARIABLE: {
            const char *const actions[]={"set","add","subtract"};
            if (!REF(&j,n,"variable",a->variables,a->variable_count,&e->argument) ||
                !option(&j,n,"action",actions,3,&e->x) ||
                !number(&j,n,"value",0,a->variables[e->argument].maximum,&e->value) ||
                !number(&j,n,"once",0,1,&e->y) || !next(&j,n,"failure",a,&e->next[1])) goto done;
            if (a->variables[e->argument].boolean && e->x) { btp_json_error(&j,n,"boolean variables support set only");goto done; }
            break;
        }
        case BTP_EVENT_OBJECTIVE:
            if (!REF(&j,n,"objective",a->objectives,a->objective_count,&e->argument) ||
                !option(&j,n,"state",objective_states,4,&e->value) || !next(&j,n,"failure",a,&e->next[1])) goto done;
            if (!a->objectives[e->argument].explicit_state) { btp_json_error(&j,n,"objective command requires a state-based objective");goto done; }
            break;
        case BTP_EVENT_CHECK: {
            const char *const modes[]={"all","any"};
            if (!option(&j,n,"match",modes,2,&e->value) || !next(&j,n,"then",a,&e->next[0]) ||
                !next(&j,n,"else",a,&e->next[1])) goto done;
            unsigned conditions=btp_json_field(&j,n,"conditions");
            if (!btp_json_type(&j,conditions,'[')) goto done;
            for (unsigned z=j.nodes[conditions].first;z;z=j.nodes[z].next) {
                if (e->count==BTP_CONDITIONS) { btp_json_error(&j,z,"at most eight conditions");goto done; }
                if (!mission_condition(&j,z,a,d,&e->conditions[e->count++])) goto done;
            }
            if (!e->count) { btp_json_error(&j,conditions,"at least one condition required");goto done; }
            break;
        }
        case BTP_EVENT_REPAIR:case BTP_EVENT_REARM:case BTP_EVENT_HEAL:case BTP_EVENT_SALVAGE: {
            if (!number(&j,n,"cost",0,999999,&e->value) || !next(&j,n,"failure",a,&e->next[1]) ||
                !next(&j,n,"unchanged",a,&e->next[2])) goto done;
            if (e->op==BTP_EVENT_SALVAGE) {
                if (!REF(&j,n,"mech",d->mechs,d->mech_count,&e->x)) goto done;
            } else {
                unsigned slot=btp_json_optional(&j,n,"slot");
                if (slot) { if (!btp_json_uint(&j,slot,0,e->op==BTP_EVENT_HEAL ? 7u : 3u,&v)) goto done;e->argument=v+1u; }
            }
            break;
        }
        case BTP_EVENT_LUA: {
            /* Resolve the package script after all manifest inputs load. */
            if (!string(&j,n,"script",e->text,64) || !btp_content_id(e->text,1) || !next(&j,n,"failure",a,&e->next[5])) goto done;
            unsigned routes=btp_json_field(&j,n,"routes");if (!btp_json_type(&j,routes,'[')) goto done;
            for (unsigned z=j.nodes[routes].first;z;z=j.nodes[z].next) {
                if (e->count==5) { btp_json_error(&j,z,"at most five Lua routes");goto done; }
                if (!reference(&j,z,a->nodes,sizeof *a->nodes,a->node_count,&v)) goto done;
                e->next[e->count++]=(uint16_t)v;
            }
            if (!e->count) { btp_json_error(&j,routes,"Lua needs declared command routes");goto done; }break;
        }
        case BTP_EVENT_IF:case BTP_EVENT_FLAG:
            if (!REF(&j,n,"flag",a->flags,a->flag_count,&e->argument) || !number(&j,n,"value",0,1,&e->value)) goto done;
            if (e->op==BTP_EVENT_IF && (!next(&j,n,"then",a,&e->next[0]) || !next(&j,n,"else",a,&e->next[1]))) goto done;
            break;
        case BTP_EVENT_REWARD:
            if (!number(&j,n,"credits",1,999999,&e->value) || !next(&j,n,"failure",a,&e->next[1])) goto done;
            break;
        case BTP_EVENT_RECRUIT:
            if (!REF(&j,n,"person",a->people,a->person_count,&e->argument) || !next(&j,n,"failure",a,&e->next[1])) goto done;
            if (btp_json_optional(&j,n,"cost")) {
                if (!number(&j,n,"cost",0,BTP_CONTRACT_AMOUNT,&e->value)) goto done;
                a->progress=1;
            }
            break;
        case BTP_EVENT_TRANSFER:
            if (!REF(&j,n,"map",a->maps,a->map_count,&e->argument) || !pair(&j,btp_json_field(&j,n,"at"),127,&e->x,&e->y) || !next(&j,n,"failure",a,&e->next[1])) goto done;
            if (!btp_scene_stand(&a->maps[e->argument],(int)e->x,(int)e->y,0)) { btp_json_error(&j,n,"transfer destination is blocked");goto done; }break;
        case BTP_EVENT_SHOP:if (!REF(&j,n,"shop",a->shops,a->shop_count,&e->argument)) goto done;
            break;
        case BTP_EVENT_BATTLE:
            if (!REF(&j,n,"encounter",a->battles,a->battle_count,&e->argument) || !next(&j,n,"win",a,&e->next[0]) ||
                !next(&j,n,"loss",a,&e->next[1]) || !next(&j,n,"flee",a,&e->next[2]) || !next(&j,n,"failure",a,&e->next[3])) goto done;
            break;
        default:break;
        }
        if (e->op==BTP_EVENT_SAY || e->op==BTP_EVENT_FINISH || e->op==BTP_EVENT_CHOICE) {
            char lines[96][28];unsigned count=btp_event_lines(e->text,lines);
            if (!count || (e->op==BTP_EVENT_CHOICE && count+e->count>21)) { btp_json_error(&j,n,"text/choices exceed the event panel; split into a say node first");goto done; }
        }
        if (!btp_json_done(&j,n)) goto done;
    }
    if (a->progress && a->version<4) { btp_json_error(&j,1,"campaign progression requires adventure v4");goto done; }
    if (a->progress) a->living=1;
    if (a->living && a->version<4) { btp_json_error(&j,1,"living worlds require adventure v4");goto done; }
    if (a->living) a->mission_state=1;
    if (!combat_hook_routes(&j,a,nodes)) goto done;
    unsigned start=btp_json_field(&j,1,"start");
    if (!REF(&j,start,"map",a->maps,a->map_count,&a->start_map) || !pair(&j,btp_json_field(&j,start,"at"),127,&a->start_x,&a->start_y) ||
        !REF(&j,start,"event",a->nodes,a->node_count,&a->start_event) || !number(&j,start,"credits",0,999999,&a->credits)) goto done;
    unsigned party=btp_json_field(&j,start,"party"),mech_count=0;
    if (!btp_json_type(&j,party,'[')) goto done;
    for (unsigned n=j.nodes[party].first;n;n=j.nodes[n].next) {
        unsigned person,mech;
        if (a->party_count==8 || !REF(&j,n,"person",a->people,a->person_count,&person) || !string(&j,n,"mech",text,sizeof text)) goto done;
        if (!strcmp(text,"none")) mech=256;
        else if (!REF(&j,n,"mech",d->mechs,d->mech_count,&mech)) goto done;
        for (unsigned k=0;k<a->party_count;++k) if (a->people[a->party[k]].record[0]==a->people[person].record[0]) { btp_json_error(&j,n,"duplicate party identity");goto done; }
        if ((!a->party_count && a->people[person].record[0]) || (mech<256 && (++mech_count>4 || !a->people[person].record[8]))) { btp_json_error(&j,n,"CHI party needs Jason first, at most four mechs and trained pilots");goto done; }
        a->party[a->party_count]=(uint8_t)person;a->mechs[a->party_count++]=(uint16_t)mech;
        if (!btp_json_done(&j,n)) goto done;
    }
    if (!a->party_count || !btp_scene_stand(&a->maps[a->start_map],(int)a->start_x,(int)a->start_y,0)) { btp_json_error(&j,start,"party/start position invalid");goto done; }
    if (!btp_json_done(&j,start) || !btp_json_done(&j,1)) goto done;
    a->loaded=1;memcpy(a->source_digest,j.source_digest,32);
    free(out->maps);
    *out=*a;
    a->maps=NULL;
    ok=1;
done:
    if (!ok && error && !*error) btp_json_error(&j,1,"invalid or excessive adventure definition");
    btp_json_close(&j);free(a->maps);free(a);return ok;
}
unsigned btp_picture_lines(const char *input,char lines[4][39])
{
    unsigned count=0;
    while (*input) {
        input+=strspn(input," ");
        if (!*input) break;
        if (count==4) return 5; /* Report overflow without writing a fifth row. */
        size_t n=strlen(input);
        if (n>38) { n=38;while (n && input[n]!=' ') --n;if (!n) n=38; }
        memcpy(lines[count],input,n);lines[count++][n]=0;input+=n;
    }
    return count;
}
unsigned btp_event_lines(const char *input,char lines[96][28])
{
    unsigned count=0;
    while (*input && count<96) {
        while (*input==' ' || *input=='\n') ++input;
        if (!*input) break;
        size_t n=strcspn(input,"\n");
        if (n>25) { n=25;while (n && input[n]!=' ') --n;if (!n) n=25; }
        memcpy(lines[count],input,n);lines[count++][n]=0;input+=n;
    }
    return count;
}
