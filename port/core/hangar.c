#include "core/contracts.h"
#include "core/party.h"
#include "core/roster_game.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const uint8_t *bay_record(const BtpState *s,unsigned bay)
{
    return bay ? s->party.mechs[bay-1] : s->campaign.mech;
}

static void depot(const BtpState *s,const BtpAdventure *a,BtpStoredMech *item)
{
    /* An entrance is a fixed yard address regardless of the approach.
       A field depot reached by an event is anchored at the return point. */
    unsigned map=s->event.map,x=s->x_half,y=s->y_half;
    if (s->event.origin_map<a->map_count && s->event.origin_entry<a->maps[s->event.origin_map].entrance_count) {
        const BtpScene *scene=&a->maps[s->event.origin_map];
        const BtpSceneEntrance *door=&scene->entrances[s->event.origin_entry];
        if (scene->world==s->event.planet &&
            abs((int)(2*scene->origin_x+door->x)-(int)s->campaign.world_x)<=2 &&
            abs((int)(2*scene->origin_y+door->y)-(int)s->campaign.world_y)<=2) {
            map=s->event.origin_map;x=door->x;y=door->y;
        }
    }
    item->map=(uint16_t)(map+1);item->x=(uint16_t)x;item->y=(uint16_t)y;
}

static int same_depot(const BtpStoredMech *a,const BtpStoredMech *b)
{
    return a->map==b->map && a->x==b->x && a->y==b->y;
}

int btp_hangar_valid(const BtpState *s,const BtpResources *r)
{
    const BtpAdventure *a=btp_adventure(r);
    for (unsigned i=0;i<BTP_STORAGE_RACKS;++i) {
        const BtpStoredMech *item=&s->fleet.storage[i];
        const uint8_t *m=item->record;
        if (!item->map) {
            const uint8_t zero[125]={0};
            if (item->x || item->y || memcmp(m,zero,sizeof zero)) return 0;
            continue;
        }
        if (!s->event.extended || item->map>a->map_count) return 0;
        const BtpScene *scene=&a->maps[item->map-1];
        const BtpRosterMech *d=btp_roster_definition(&r->roster,m);
        if (!d || item->x>=2u*scene->visual.width || item->y>=2u*scene->visual.height) return 0;
        if (memcmp(m,d->record,17) || memcmp(m+86,d->record+86,31) ||
            m[38]!=d->record[38] || m[49]!=d->record[49] || m[50]!=d->record[50]) return 0;
        for (unsigned k=17;k<36;++k) if (m[k]>m[k+69]) return 0;
        for (unsigned k=39;k<49;++k)
            if (d->record[k]==255 ? m[k]!=255 : m[k]>d->record[k]) return 0;
        for (unsigned k=51;k<86;++k)
            if ((m[k]&127u)!=d->record[k] || (m[k]==128)) return 0;
        if ((m[36]&~m[105]) || (m[37]&~m[106]) || m[117]>3 || m[118]>2 || m[119]>2 ||
            (m[121]!=255 && m[121]>=a->person_count) || (m[122]!=255 && m[122]>=a->person_count) ||
            (m[121]!=255 && m[121]==m[122])) return 0;
    }
    return 1;
}

static void restore_crew(BtpState *s,const uint8_t previous[2],unsigned bay)
{
    /* A stored pilot preference is a stable person ID. A new assignment
       made during the tour takes priority when retrieving the old chassis. */
    for (unsigned seat=0;seat<2;++seat) {
        if (previous[seat]==255) continue;
        for (unsigned i=0;i<8;++i) if (s->party.people[i][0]!=255 &&
            s->event.people[i]==previous[seat] && s->party.people[i][12]>=4) {
            btp_party_allocate(s,i,bay,121+seat);
            break;
        }
    }
}

int btp_hangar_exchange(BtpState *s,const BtpResources *r,unsigned bay,unsigned rack)
{
    if (!s->event.extended || s->battle_mission.active || bay>=4 || rack>=BTP_STORAGE_RACKS ||
        btp_loaned_bay(s,bay) || btp_service_bay(s,bay)) return 0;
    const BtpStoredMech *old=&s->fleet.storage[rack];
    BtpStoredMech stored={0};
    depot(s,btp_adventure(r),&stored);
    if (old->map && !same_depot(old,&stored)) return 0;
    const uint8_t *m=bay_record(s,bay);
    if (m[0]!=255) {
        memcpy(stored.record,m,125);
        for (unsigned k=121;k<=122;++k)
            stored.record[k]=m[k]<8 ? s->event.people[m[k]] : 255;
    } else {
        if (btp_broker_owned(s,bay) || !old->map) return 0;
        stored=(BtpStoredMech){0};
    }
    /* Include both sides of the exchange and the new formation in one
       transaction. A blocked yard or failed allocation cannot lose a unit. */
    BtpState *next=malloc(sizeof *next);
    if (!next) return 0;
    *next=*s;
    btp_party_release_mech(next,bay);
    next->fleet.storage[rack]=stored;
    if (old->map) {
        uint8_t *returning=btp_party_mech(next,bay);
        memcpy(returning,old->record,125);
        returning[121]=returning[122]=255;
        next->party.mech_types[bay]=returning[0];
        next->campaign.owned=next->story_flags[24]=1;
        restore_crew(next,old->record+121,bay);
    }
    int ok=btp_party_can_stand(next,r,s->campaign.world_x,s->campaign.world_y);
    if (ok) {
        btp_party_recover(next,r,1);
        *s=*next;
    }
    free(next);
    return ok;
}

const char *btp_hangar_hint(const BtpState *s,const BtpResources *r)
{
    unsigned bay=s->event.page ? s->event.page-1u : s->event.selected;
    if (btp_service_bay(s,bay)) return "Machine in field service";
    if (btp_loaned_bay(s,bay)) return "Return loan to issuer";
    if (!s->event.page) return "Store or retrieve a mech";
    const BtpStoredMech *rack=&s->fleet.storage[s->event.selected];
    BtpStoredMech here={0};
    depot(s,btp_adventure(r),&here);
    if (rack->map && !same_depot(rack,&here)) return "Held at another depot";
    if (bay_record(s,bay)[0]==255) return rack->map ? "Retrieve to active bay" : "Bay and rack are empty";
    return rack->map ? "Exchange both machines" : "Store on this rack";
}

void btp_hangar_row(const BtpState *s,const BtpResources *r,unsigned row,char text[26])
{
    if (!s->event.page && row<4) {
        const uint8_t *m=bay_record(s,row);
        snprintf(text,26,"%u %.15s%s",row+1,m[0]==255 ? "Empty" : (const char *)m,
                 btp_loaned_bay(s,row) ? " loan" : "");
    } else if (row<BTP_STORAGE_RACKS) {
        const BtpStoredMech *item=&s->fleet.storage[row];
        BtpStoredMech here={0};depot(s,btp_adventure(r),&here);
        snprintf(text,26,"%u %.15s%s",row+1,item->map ? (const char *)item->record : "Free rack",
                 item->map && !same_depot(item,&here) ? " away" : "");
    } else text[0]=0;
}
