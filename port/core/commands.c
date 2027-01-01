#include "core/commands.h"
#include "core/party.h"
#include <string.h>

const char *const btp_skill_names[BTP_PARTY_SKILLS]={
    "bow_blade","pistol","rifle","gunnery","piloting","tech","medical"
};

static int best_skill(const BtpState *s,unsigned skill)
{
    /* Native ED distinguishes a zero skill from an empty party. */
    int best=-1;
    if (skill<BTP_PARTY_SKILLS) for (unsigned i=0;i<8;++i) {
        const uint8_t *person=s->party.people[i];
        if (person[0]!=255 && person[4+skill]>best) best=person[4+skill];
    }
    return best;
}

unsigned btp_party_skill(const BtpState *s,unsigned skill)
{
    int best=best_skill(s,skill);
    return best<0 ? 0u : (unsigned)best;
}

int btp_party_has_kit(const BtpState *s,int surgery)
{ return (surgery ? s->party.advanced_kit : s->party.medical_kit)!=0; }

int btp_party_has_person(const BtpState *s, unsigned identity)
{
    for (unsigned i=0;i<8;++i)
        if (s->party.people[i][0]!=255 && s->party.people[i][0]==identity) return 1;
    return 0;
}
int btp_party_has_skill(const BtpState *s, unsigned skill, unsigned minimum)
{
    int best=best_skill(s,skill);
    return best>=0 && (unsigned)best>=minimum;
}
int btp_try_spend_credits(BtpState *s, uint32_t amount)
{
    if (s->credits<amount) return 0;
    s->credits-=amount;
    return 1;
}
int btp_grant_credits(BtpState *s,uint32_t amount)
{
    if (s->credits>UINT32_MAX-amount) return 0;
    s->credits+=amount;return 1;
}
int btp_recruit_person(BtpState *s,const uint8_t person[17])
{
    btp_party_init(s);
    if (btp_party_has_person(s,person[0])) return 0;
    for (unsigned i=1;i<8;++i) if (s->party.people[i][0]==255) {
        memcpy(s->party.people[i],person,17);s->party.x[i]=s->campaign.world_x;s->party.y[i]=s->campaign.world_y;
        return (int)i+1;
    }
    return 0;
}
