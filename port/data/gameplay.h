#ifndef BTP_GAMEPLAY_H
#define BTP_GAMEPLAY_H
#include "data/json.h"
#include "data/resources.h"

/* Immutable settings for new campaigns. Saved player choices still live in
   BtpState. An omitted manifest section retains the released defaults. */
#define BTP_GAMEPLAY_FORMAT "btp-gameplay-v1"
typedef struct {
    uint8_t features, enhanced, allow_change, steps, speed, outtakes, configured;
} BtpGameplay;

uint8_t btp_edition_features(int updated);
BtpGameplay btp_gameplay_defaults(uint8_t features,int has_rules);
BtpGameplay btp_gameplay_profile(const BtpResources *resources);
int btp_gameplay_read(BtpJson *j,unsigned node,BtpGameplay *profile);
int btp_combat_switchable(const BtpResources *r);
int btp_combat_permitted(const BtpResources *r,unsigned enhanced);
#endif
