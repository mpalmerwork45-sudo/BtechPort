#ifndef BTP_LIVING_REPORT_H
#define BTP_LIVING_REPORT_H
#include "core/living_world.h"
#include "core/contracts.h"
#include "core/battle_mission.h"
#include <stdio.h>
/* IDs have already passed btp_content_id. Use the same state projection
   for live CLI snapshots, event traces and the playtest harness. */
static void living_report(FILE *f,const BtpState *s,const BtpResources *r)
{
    const BtpAdventure *a=btp_adventure(r);
    const BtpLivingState *v=&s->living;
    if (!v->enabled) return;
    fprintf(f,",\"living\":{\"minutes\":%u,\"changes\":{",v->minutes);
    for (unsigned i=0;i<a->change_count;++i)
        fprintf(f,"%s\"%s\":%u",i?",":"",a->changes[i].id,v->changed[i]);
    fputs("},\"actors\":{",f);
    for (unsigned i=0;i<a->actor_count;++i) {
        const BtpWorldActor *actor=&a->actors[i];const uint16_t *at=actor->stops[v->stop[i]];
        fprintf(f,"%s\"%s\":{\"enabled\":%u,\"stop\":%u,\"world\":\"%s\",\"at\":[%u,%u]}",i?",":"",
            actor->id,v->active[i],v->stop[i],a->worlds[actor->world-1].id,at[0],at[1]);
    }
    fputs("},\"stock\":{",f);
    int comma=0;
    for (unsigned i=0;i<a->group_count;++i) if (a->groups[i].finite) {
        fprintf(f,"%s\"%s\":%u",comma?",":"",a->groups[i].id,v->stock[i]);comma=1;
    }
    fputs("},\"fired\":{",f);
    for (unsigned i=0;i<a->schedule_count;++i)
        fprintf(f,"%s\"%s\":%u",i?",":"",a->schedule[i].id,v->fired[i]);
    fputs("}}",f);
    if (!s->progress.enabled) return;
    fprintf(f,",\"progress\":{\"debt\":%u,\"earnings\":%u,\"deductions\":%u,\"contracts\":{",
        s->progress.debt,btp_progress_value(s,r,BTP_CONDITION_EARNINGS,0),
        btp_progress_value(s,r,BTP_CONDITION_DEDUCTIONS,0));
    for (unsigned i=0;i<a->contract_count;++i)
        fprintf(f,"%s\"%s\":{\"status\":\"%s\",\"loan_bay\":%u,\"damage_charge\":%u}",i?",":"",
            a->contracts[i].id,btp_contract_status(s->progress.contracts[i]),s->progress.loan[i],
            btp_progress_value(s,r,BTP_CONDITION_LOAN_CHARGE,i));
    fputs("},\"units\":{",f);
    for (unsigned i=0;i<a->tactical_count;++i) {
        fprintf(f,"%s\"%s\":{\"state\":\"%s\",\"repair_left\":%u",i?",":"",
            a->tactical[i].id,btp_tactical_status(s->progress.units[i]),s->progress.repair[i]);
        BtpTacticalCondition condition;
        if (btp_battle_unit_condition(s,a,i,&condition)) {
            const BtpTacticalUnit *unit=&a->tactical[i];
            const BtpCombatGroup *g=&a->groups[unit->group];
            unsigned armour=0,structure=0;
            fprintf(f,",\"at\":[%u,%u]",condition.x,condition.y);
            if (g->actors[unit->member].unit.infantry) {
                fprintf(f,",\"health\":%u",condition.hull[1]);
            } else {
                for (unsigned k=0;k<11;++k) armour+=condition.hull[k];
                for (unsigned k=11;k<sizeof condition.hull;++k) structure+=condition.hull[k];
                fprintf(f,",\"armor\":%u,\"structure\":%u",armour,structure);
            }
        }
        fputc('}',f);
    }
    fputs("}}",f);
}
#endif
