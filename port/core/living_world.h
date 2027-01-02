#ifndef BTP_LIVING_WORLD_H
#define BTP_LIVING_WORLD_H
#include "core/events.h"
int btp_area_contains(const BtpAdventure *a,const BtpArea *area,const BtpScene *m,unsigned x,unsigned y);
const BtpSceneTile *btp_living_tile(const BtpAdventure *a,const BtpState *s,const BtpScene *m,int x,int y);
int btp_living_deep(const BtpAdventure *adventure,const BtpState *state,const BtpScene *scene,int x,int y);
void btp_living_rules(const BtpAdventure *a,const BtpState *s,const BtpScene *m,BtpMap *out);
BtpBlock btp_living_ground(const BtpAdventure *adventure,const BtpState *state,const BtpScene *scene,
    int x,int y,unsigned drive);
int btp_living_stand(const BtpAdventure *a,const BtpState *s,const BtpScene *m,int x,int y,unsigned drive);
int btp_living_edit(BtpState *s,const BtpResources *r,const BtpEventNode *e);
int btp_living_advance(BtpState *s,const BtpResources *r,unsigned minutes);
unsigned btp_living_contact(const BtpState *s,const BtpResources *r,int x,int y);
unsigned btp_living_due(BtpState *s,const BtpAdventure *a);
int btp_living_valid(const BtpState *s,const BtpAdventure *a);
const char *btp_living_title(const BtpAdventure *a,const BtpState *s,const char *name,char title[64]);
#endif
