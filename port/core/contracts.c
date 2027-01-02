#include "core/contracts.h"
#include "core/commands.h"
#include "core/mission_state.h"
#include "core/party.h"
#include "core/roster_game.h"
#include <stdlib.h>
#include <string.h>

const char *btp_contract_status(unsigned state)
{
    static const char *const names[]={"offered","active","paid","abandoned"};
    return state<4 ? names[state] : "unknown";
}

const char *btp_tactical_status(unsigned state)
{
    static const char *const names[]={"ready","active","arrived","destroyed","disabled","withdrawn"};
    return state<6 ? names[state] : "unknown";
}

void btp_progress_initialize(BtpState *s,const BtpAdventure *a)
{
    s->progress=(BtpProgressState){.enabled=(uint8_t)a->progress};
    for (unsigned i=0;i<a->tactical_count;++i)
        if (a->tactical[i].disabled) s->progress.units[i]=BTP_UNIT_DISABLED;
}

int btp_loaned_bay(const BtpState *s,unsigned bay)
{
    if (s->progress.enabled && bay<4)
        for (unsigned i=0;i<BTP_CONTRACTS;++i)
            if (s->progress.loan[i]==bay+1) return 1;
    return 0;
}

int btp_service_bay(const BtpState *s,unsigned bay)
{
    return s->event.extended && bay<4 && s->fleet.service_bay==bay+1;
}

static const uint8_t *mech(const BtpState *s,unsigned bay)
{
    return bay ? s->party.mechs[bay-1] : s->campaign.mech;
}

static int condition_valid(const BtpState *s,const BtpResources *r,unsigned index)
{
    const BtpTacticalCondition *c=&s->progress.condition[index];
    if (!c->saved) {
        const BtpTacticalCondition empty={0};
        return !memcmp(c,&empty,sizeof empty);
    }
    const BtpAdventure *a=btp_adventure(r);
    if (c->saved!=1 || index>=a->tactical_count || s->progress.units[index]!=BTP_UNIT_WITHDRAWN) return 0;
    const BtpTacticalUnit *u=&a->tactical[index];
    if (u->group>=a->group_count) return 0;
    const BtpCombatGroup *g=&a->groups[u->group];
    const BtpMissionActor *actor=&g->actors[u->member];
    const BtpSceneEnemy *unit=&actor->unit;
    const BtpScene *m=&a->maps[a->battles[g->battle].map];
    if (c->x>=m->visual.width*2u || c->y>=m->visual.height*2u || c->waypoint>actor->waypoint_count) return 0;
    if (unit->infantry) {
        const uint8_t *record=a->people[unit->definition].record;
        if (c->hull[0]>record[14] || !c->hull[1] || c->hull[1]>record[15]) return 0;
        for (unsigned i=2;i<sizeof c->hull;++i) if (c->hull[i]) return 0;
        for (unsigned i=0;i<sizeof c->tuning;++i) if (c->tuning[i]) return 0;
        for (unsigned i=0;i<sizeof c->ammo;++i) if (c->ammo[i]) return 0;
        for (unsigned i=0;i<sizeof c->criticals;++i) if (c->criticals[i]) return 0;
        return 1;
    }
    const uint8_t *record=r->roster.mechs[unit->definition].record;
    for (unsigned i=0;i<sizeof c->hull;++i) if (c->hull[i]>record[86+i]) return 0;
    for (unsigned i=0;i<sizeof c->ammo;++i)
        if (record[107+i]==255 ? c->ammo[i]!=255 : c->ammo[i]>record[107+i]) return 0;
    if (c->criticals[4]&248u) return 0;
    for (unsigned i=0;i<35;++i)
        if ((c->criticals[i/8]&(1u<<(i%8))) && !record[51+i]) return 0;
    return !(c->tuning[0]&~record[105]) && !(c->tuning[1]&~record[106]) &&
        c->tuning[2]<=3 && c->tuning[3]<=2 && c->tuning[4]<=2;
}

/* Charge for missing armour and structure points. A wreck costs the full
   agreed rate. Round up once for the entire bill, including partial damage. */
static unsigned damage_charge(const BtpState *s,unsigned index,const BtpContract *c)
{
    unsigned bay=s->progress.loan[index];
    if (!bay) return s->progress.damage[index];
    const uint8_t *m=mech(s,bay-1);
    if (m[0]==255) return c->damage_fee;
    unsigned total=0,lost=0;
    for (unsigned i=17;i<36;++i) {
        total+=m[i+69];
        unsigned issued=s->event.extended ? s->fleet.issue[bay-1][i-17] : m[i+69];
        if (m[i]<issued) lost+=issued-m[i];
    }
    if (c->point_fee) {
        uint64_t charge=(uint64_t)lost*c->point_fee;
        return charge<c->damage_fee ? (unsigned)charge : c->damage_fee;
    }
    return total ? (unsigned)(((uint64_t)lost*c->damage_fee+total-1)/total) : 0;
}

static unsigned accept(BtpState *s,const BtpResources *r,unsigned index,const BtpContract *c)
{
    if (s->progress.contracts[index]==BTP_CONTRACT_ACTIVE) return BTP_TRANSACTION_UNCHANGED;
    const BtpAdventure *a=btp_adventure(r);
    if (s->progress.contracts[index]!=BTP_CONTRACT_OFFERED ||
        (c->license<BTP_EVENT_FLAGS && !s->event.flags[c->license]) ||
        btp_objective_state(s,a,c->objective)!=BTP_OBJECTIVE_INACTIVE || s->credits<c->fee)
        return BTP_TRANSACTION_FAILED;
    if (c->mech<BTP_DEFINITION_LIMIT) {
        unsigned bay=0,pilot=0;
        while (bay<4 && btp_broker_owned(s,bay)) ++bay;
        while (pilot<8 && (s->party.people[pilot][0]==255 || !s->party.people[pilot][8] ||
                           s->party.people[pilot][12]<4)) ++pilot;
        if (bay==4 || pilot==8) return BTP_TRANSACTION_FAILED;
        uint8_t *m=btp_party_mech(s,bay);
        memcpy(m,r->roster.mechs[c->mech].record,125);
        if (s->event.extended) {
            m[17+c->issue_panel]-=(uint8_t)c->issue_loss;
            memcpy(s->fleet.issue[bay],m+17,BTP_TACTICAL_HULL_BYTES);
        }
        s->party.mech_types[bay]=m[0];
        s->campaign.owned=s->story_flags[24]=1;
        s->progress.loan[index]=(uint8_t)(bay+1);
        btp_party_allocate(s,pilot,bay,121);
    }
    s->credits-=c->fee;
    s->event.objectives[c->objective]=BTP_OBJECTIVE_ACTIVE;
    s->progress.contracts[index]=BTP_CONTRACT_ACTIVE;
    return BTP_TRANSACTION_OK;
}

/* An authored hazard strains the same panel relative to its recorded issue
   condition. Revisiting it cannot compound a single scripted impact. */
int btp_loan_strain(BtpState *s,const BtpAdventure *a,unsigned index,unsigned points)
{
    if (!s->event.extended || s->battle_mission.active || index>=a->contract_count ||
        !s->progress.loan[index] || !a->contracts[index].issue_loss) return 0;
    unsigned bay=s->progress.loan[index]-1,panel=a->contracts[index].issue_panel;
    uint8_t *m=btp_party_mech(s,bay);
    if (m[0]==255) return 0;
    unsigned issued=s->fleet.issue[bay][panel],limit=points<issued ? issued-points : 0;
    if (m[17+panel]>limit) m[17+panel]=(uint8_t)limit;
    return 1;
}

static unsigned close_contract(BtpState *s,const BtpAdventure *a,unsigned index,const BtpContract *c,int settle)
{
    unsigned terminal=settle ? BTP_CONTRACT_PAID : BTP_CONTRACT_ABANDONED;
    unsigned state=s->progress.contracts[index];
    if (state==terminal) return BTP_TRANSACTION_UNCHANGED;
    if (state!=BTP_CONTRACT_ACTIVE) return BTP_TRANSACTION_FAILED;
    unsigned objective=btp_objective_state(s,a,c->objective);
    if (settle && (objective!=BTP_OBJECTIVE_COMPLETE ||
        (c->evidence<BTP_EVENT_FLAGS && !s->event.flags[c->evidence]))) return BTP_TRANSACTION_FAILED;

    unsigned damage=damage_charge(s,index,c);
    uint64_t funds=(uint64_t)s->credits+(settle ? c->pay : 0);
    unsigned bill=damage+(settle ? c->deduction : 0);
    uint64_t credits=funds>bill ? funds-bill : 0;
    uint64_t debt=(uint64_t)s->progress.debt+(bill>funds ? bill-funds : 0);
    if (credits>UINT32_MAX || debt>UINT32_MAX) return BTP_TRANSACTION_FAILED;
    s->credits=(uint32_t)credits;
    s->progress.debt=(uint32_t)debt;
    if (s->progress.loan[index]) {
        unsigned bay=s->progress.loan[index]-1;
        s->progress.loan[index]=0; /* Close custody before recounting occupied bays. */
        btp_party_release_mech(s,bay);
        memset(s->fleet.issue[bay],0,BTP_TACTICAL_HULL_BYTES);
    }
    s->progress.loan[index]=0;
    s->progress.damage[index]=damage;
    s->progress.contracts[index]=(uint8_t)terminal;
    if (!settle && objective==BTP_OBJECTIVE_ACTIVE) s->event.objectives[c->objective]=BTP_OBJECTIVE_FAILED;
    return BTP_TRANSACTION_OK;
}

unsigned btp_contract_command(BtpState *s,const BtpResources *r,const BtpEventNode *e)
{
    const BtpAdventure *a=btp_adventure(r);
    if (!s->progress.enabled || s->battle_mission.active || e->argument>=a->contract_count)
        return BTP_TRANSACTION_FAILED;
    /* Changing the party also changes its footprint. Charge and publish
       the new roster only if the entire resulting formation fits. */
    BtpState *candidate=malloc(sizeof *candidate);
    if (!candidate) return BTP_TRANSACTION_FAILED;
    *candidate=*s;
    unsigned index=e->argument;
    const BtpContract *c=&a->contracts[index];
    unsigned outcome=e->value==BTP_CONTRACT_ACCEPT ? accept(candidate,r,index,c) :
        close_contract(candidate,a,index,c,e->value==BTP_CONTRACT_SETTLE);
    if (outcome==BTP_TRANSACTION_OK) {
        if (candidate->progress.loan[index]!=s->progress.loan[index] &&
            !btp_party_can_stand(candidate,r,s->campaign.world_x,s->campaign.world_y))
            outcome=BTP_TRANSACTION_FAILED;
        else {
            if (candidate->progress.loan[index]!=s->progress.loan[index]) btp_party_recover(candidate,r,1);
            *s=*candidate;
        }
    }
    free(candidate);
    return outcome;
}

unsigned btp_pay_debt(BtpState *s,unsigned amount)
{
    if (!s->progress.enabled || s->battle_mission.active) return BTP_TRANSACTION_FAILED;
    if (!s->progress.debt) return BTP_TRANSACTION_UNCHANGED;
    if (s->progress.debt>amount || !btp_try_spend_credits(s,s->progress.debt)) return BTP_TRANSACTION_FAILED;
    s->progress.debt=0;
    return BTP_TRANSACTION_OK;
}

unsigned btp_progress_value(const BtpState *s,const BtpResources *r,unsigned kind,unsigned index)
{
    const BtpAdventure *a=btp_adventure(r);
    switch (kind) {
    case BTP_CONDITION_CONTRACT:return s->progress.contracts[index];
    case BTP_CONDITION_LOAN_CHARGE:return damage_charge(s,index,&a->contracts[index]);
    case BTP_CONDITION_DEBT:return s->progress.debt;
    case BTP_CONDITION_UNIT_STATE:return s->progress.units[index];
    case BTP_CONDITION_REPAIR_LEFT:return s->progress.repair[index];
    case BTP_CONDITION_OWNS:
        for (unsigned bay=0;bay<4;++bay) {
            if (!btp_broker_owned(s,bay) || btp_loaned_bay(s,bay)) continue;
            if (btp_roster_definition(&r->roster,mech(s,bay))==&r->roster.mechs[index]) return 1;
        }
        for (unsigned i=0;i<BTP_STORAGE_RACKS;++i) {
            const BtpStoredMech *rack=&s->fleet.storage[i];
            if (rack->map && btp_roster_definition(&r->roster,rack->record)==&r->roster.mechs[index]) return 1;
        }
        return 0;
    case BTP_CONDITION_RECRUITED:
        for (unsigned i=0;i<8;++i)
            if (s->party.people[i][0]!=255 && s->event.people[i]==index) return 1;
        return 0;
    case BTP_CONDITION_EARNINGS:case BTP_CONDITION_DEDUCTIONS: {
        unsigned total=0;
        for (unsigned i=0;i<a->contract_count;++i) {
            const BtpContract *c=&a->contracts[i];
            unsigned status=s->progress.contracts[i];
            if (kind==BTP_CONDITION_EARNINGS) {
                if (status==BTP_CONTRACT_PAID) total+=c->pay;
            } else if (status!=BTP_CONTRACT_OFFERED) {
                total+=c->fee+s->progress.damage[i];
                if (status==BTP_CONTRACT_PAID) total+=c->deduction;
            }
        }
        return total;
    }
    default:return 0;
    }
}

int btp_progress_valid(const BtpState *s,const BtpResources *r)
{
    const BtpAdventure *a=btp_adventure(r);
    const BtpProgressState *p=&s->progress;
    if (p->enabled!=a->progress) return 0;
    if (!p->enabled) return 1;
    unsigned occupied=0;
    for (unsigned i=0;i<BTP_CONTRACTS;++i) {
        const BtpContract *c=&a->contracts[i];
        unsigned state=p->contracts[i],bay=p->loan[i];
        if (i>=a->contract_count) {
            if (state || bay || p->damage[i]) return 0;
            continue;
        }
        unsigned objective=s->event.objectives[c->objective];
        if (state>BTP_CONTRACT_ABANDONED || bay>4 || p->damage[i]>c->damage_fee ||
            (state<BTP_CONTRACT_PAID && p->damage[i]) ||
            (state==BTP_CONTRACT_OFFERED && objective!=BTP_OBJECTIVE_INACTIVE) ||
            (state==BTP_CONTRACT_ACTIVE && objective==BTP_OBJECTIVE_INACTIVE) ||
            (state==BTP_CONTRACT_PAID && objective!=BTP_OBJECTIVE_COMPLETE) ||
            (state==BTP_CONTRACT_ABANDONED && objective<BTP_OBJECTIVE_COMPLETE) ||
            (!!bay!=(state==BTP_CONTRACT_ACTIVE && c->mech<BTP_DEFINITION_LIMIT))) return 0;
        if (bay) {
            unsigned bit=1u<<(bay-1);
            const uint8_t *record=mech(s,bay-1);
            /* A v6 ticket retains custody of a wreck until the return invoice. */
            if (occupied&bit || !btp_broker_owned(s,bay-1) ||
                (!(s->event.extended && record[0]==255) &&
                 btp_roster_definition(&r->roster,record)!=&r->roster.mechs[c->mech])) return 0;
            if (s->event.extended) {
                const uint8_t *original=r->roster.mechs[c->mech].record+17;
                for (unsigned k=0;k<BTP_TACTICAL_HULL_BYTES;++k)
                    if (s->fleet.issue[bay-1][k]!=original[k]-(k==c->issue_panel ? c->issue_loss : 0)) return 0;
            }
            occupied|=bit;
        }
    }
    for (unsigned bay=0;bay<4;++bay) if (!(occupied&(1u<<bay)))
        for (unsigned i=0;i<BTP_TACTICAL_HULL_BYTES;++i) if (s->fleet.issue[bay][i]) return 0;
    for (unsigned i=0;i<BTP_COMBAT_GROUPS;++i) {
        const BtpCombatGroup *g=&a->groups[i];
        if (i>=a->group_count || !g->finite || !g->actors[0].named) {
            if (s->fleet.kills[i]) return 0;
            continue;
        }
        unsigned issued=g->stock-s->living.stock[i],current=0;
        for (unsigned j=0;j<g->count;++j) {
            unsigned status=p->units[g->actors[j].named-1];
            if ((status==BTP_UNIT_READY)!=(!issued)) return 0;
            current+=status==BTP_UNIT_DESTROYED;
        }
        if (s->fleet.kills[i]!=(issued ? issued-g->count+current : 0)) return 0;
    }
    if (s->fleet.service_bay) {
        unsigned bay=s->fleet.service_bay-1u,order=s->fleet.service_order-1u;
        if (bay>=4 || order>=a->node_count || a->nodes[order].op!=BTP_EVENT_OWNED_SERVICE ||
            !s->fleet.service_battle || s->fleet.service_battle>a->battle_count || !s->fleet.service_left ||
            s->fleet.service_left>a->nodes[order].count || !s->fleet.service_hull ||
            s->fleet.service_hull>r->roster.count || btp_loaned_bay(s,bay) ||
            btp_roster_definition(&r->roster,mech(s,bay))!=&r->roster.mechs[s->fleet.service_hull-1]) return 0;
    } else if (s->fleet.service_order || s->fleet.service_hull || s->fleet.service_battle || s->fleet.service_left) return 0;
    if (!btp_hangar_valid(s,r)) return 0;
    if (p->debt>btp_progress_value(s,r,BTP_CONDITION_DEDUCTIONS,0)) return 0;
    for (unsigned i=0;i<BTP_TACTICAL_UNITS;++i) {
        const uint8_t *fix=s->fleet.aim[i];
        if (fix[0]) {
            const BtpTacticalUnit *u=&a->tactical[i];
            if (fix[0]!=1 || i>=a->tactical_count || u->group>=a->group_count) return 0;
            const BtpCombatGroup *g=&a->groups[u->group];
            const BtpScene *m=&a->maps[a->battles[g->battle].map];
            if (!g->actors[u->member].spotter || fix[1]>=2u*m->visual.width || fix[2]>=2u*m->visual.height) return 0;
        } else if (fix[1] || fix[2]) return 0;
        if (!condition_valid(s,r,i)) return 0;
        if (i>=a->tactical_count) {
            if (p->units[i] || p->repair[i]) return 0;
            continue;
        }
        const BtpTacticalUnit *u=&a->tactical[i];
        if (p->units[i]>BTP_UNIT_WITHDRAWN || p->repair[i]>u->rounds ||
            (p->repair[i] && p->units[i]!=BTP_UNIT_DISABLED)) return 0;
        if (u->group>=a->group_count &&
            (p->units[i]!=(u->disabled ? BTP_UNIT_DISABLED : BTP_UNIT_READY) || p->repair[i])) return 0;
        if (p->units[i]==BTP_UNIT_ACTIVE && (u->group>=a->group_count || !s->battle_mission.active ||
            a->groups[u->group].battle!=s->battle_mission.encounter)) return 0;
        if (p->units[i]==BTP_UNIT_WITHDRAWN && !p->condition[i].saved) return 0;
    }
    return 1;
}
