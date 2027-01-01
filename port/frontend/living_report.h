#ifndef BTP_LIVING_REPORT_H
#define BTP_LIVING_REPORT_H
#include "core/living_world.h"
#include <stdio.h>
/* IDs have already passed btp_content_id. Use the same state projection
   for live CLI snapshots, event traces and the playtest harness. */
static void living_report(FILE *f,const BtpState *s,const BtpAdventure *a)
{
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
}
#endif
