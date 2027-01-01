#include "data/gameplay.h"
#include "data/project.h"
#include <string.h>

uint8_t btp_edition_features(int updated)
{
    return (uint8_t)(BTP_FEATURE_EXPLICIT | (updated ? BTP_FEATURE_BROKER|BTP_FEATURE_ENHANCED : 0));
}

BtpGameplay btp_gameplay_defaults(uint8_t features,int has_rules)
{
    uint8_t enhanced=(uint8_t)((features&BTP_FEATURE_ENHANCED) && has_rules);
    return (BtpGameplay){.features=features,.enhanced=enhanced,.allow_change=enhanced,.steps=1,.speed=2};
}

BtpGameplay btp_gameplay_profile(const BtpResources *r)
{
    if (r->project && r->project->gameplay.features) return r->project->gameplay;
    uint8_t flags=BTP_FEATURE_EXPLICIT;
    if (btp_resources_feature(r,BTP_FEATURE_BROKER)) flags|=BTP_FEATURE_BROKER;
    if (btp_resources_feature(r,BTP_FEATURE_ENHANCED)) flags|=BTP_FEATURE_ENHANCED;
    return btp_gameplay_defaults(flags,r->combat_profile.fingerprint!=0);
}

static int option(BtpJson *j,unsigned n,const char *key,unsigned maximum,uint8_t *out)
{
    unsigned field=btp_json_optional(j,n,key),value;
    if (!field) return 1;
    if (!btp_json_uint(j,field,0,maximum,&value)) return 0;
    *out=(uint8_t)value;return 1;
}

int btp_gameplay_read(BtpJson *j,unsigned n,BtpGameplay *profile)
{
    if (!n) return 1;
    BtpGameplay p=*profile;char value[32];
    if (!btp_json_type(j,n,'{') || !btp_json_string(j,btp_json_field(j,n,"format"),value,sizeof value)) return 0;
    if (strcmp(value,BTP_GAMEPLAY_FORMAT)) return btp_json_error(j,n,"unsupported gameplay format");
    unsigned combat=btp_json_optional(j,n,"combat_default");
    if (combat) {
        if (!btp_json_string(j,combat,value,sizeof value)) return 0;
        if (!strcmp(value,"legacy")) p.enhanced=0;
        else if (!strcmp(value,"enhanced")) p.enhanced=1;
        else return btp_json_error(j,combat,"expected legacy or enhanced");
    }
    if (!option(j,n,"allow_combat_change",1,&p.allow_change) ||
        !option(j,n,"movement_steps",4,&p.steps) || !option(j,n,"combat_speed",5,&p.speed) ||
        !option(j,n,"outtakes",2,&p.outtakes) || !btp_json_done(j,n)) return 0;
    if (p.steps!=1 && p.steps!=2 && p.steps!=4)
        return btp_json_error(j,btp_json_field(j,n,"movement_steps"),"expected 1, 2 or 4 half-steps");
    /* A preset may narrow the edition's policy, never supply missing rules
       or turn editable Original into Updated by adding roster entries. */
    if ((p.enhanced || p.allow_change) && !profile->allow_change)
        return btp_json_error(j,n,"Enhanced combat and switching require the Updated rules profile");
    p.configured=1;*profile=p;return 1;
}

int btp_combat_switchable(const BtpResources *r)
{
    return btp_resources_feature(r,BTP_FEATURE_ENHANCED) && r->combat_profile.fingerprint &&
        (!r->project || !r->project->gameplay.configured || r->project->gameplay.allow_change);
}

int btp_combat_permitted(const BtpResources *r,unsigned enhanced)
{
    if (enhanced>1 || (enhanced && (!btp_resources_feature(r,BTP_FEATURE_ENHANCED) || !r->combat_profile.fingerprint))) return 0;
    const BtpGameplay *p=r->project ? &r->project->gameplay : NULL;
    return !p || !p->configured || p->allow_change || p->enhanced==enhanced;
}
