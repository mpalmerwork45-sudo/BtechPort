#ifndef BTP_COMMANDS_H
#define BTP_COMMANDS_H
#include "core/game.h"

/* Read-only party queries shared by native BLD, event checks and Lua.
   Names follow the seven skill columns in the character record. */
enum { BTP_PARTY_SKILLS=7 };
extern const char *const btp_skill_names[BTP_PARTY_SKILLS];
unsigned btp_party_skill(const BtpState *state,unsigned skill);
int btp_party_has_kit(const BtpState *state,int surgery);
int btp_party_has_person(const BtpState *state, unsigned identity);
int btp_party_has_skill(const BtpState *state, unsigned skill, unsigned minimum);
int btp_try_spend_credits(BtpState *state, uint32_t amount);
int btp_grant_credits(BtpState *state,uint32_t amount);
int btp_recruit_person(BtpState *state,const uint8_t person[17]);
#endif
