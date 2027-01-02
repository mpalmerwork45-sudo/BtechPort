#ifndef BTP_CONTRACTS_H
#define BTP_CONTRACTS_H
#include "core/events.h"

enum { BTP_TRANSACTION_OK, BTP_TRANSACTION_FAILED, BTP_TRANSACTION_UNCHANGED };

void btp_progress_initialize(BtpState *state,const BtpAdventure *adventure);
int btp_progress_valid(const BtpState *state,const BtpResources *resources);
unsigned btp_contract_command(BtpState *state,const BtpResources *resources,const BtpEventNode *event);
int btp_loan_strain(BtpState *state,const BtpAdventure *adventure,unsigned contract,unsigned points);
int btp_service_bay(const BtpState *state,unsigned bay);
int btp_hangar_valid(const BtpState *state,const BtpResources *resources);
int btp_hangar_exchange(BtpState *state,const BtpResources *resources,unsigned bay,unsigned rack);
const char *btp_hangar_hint(const BtpState *state,const BtpResources *resources);
void btp_hangar_row(const BtpState *state,const BtpResources *resources,unsigned row,char text[26]);
unsigned btp_pay_debt(BtpState *state,unsigned amount);
int btp_loaned_bay(const BtpState *state,unsigned bay);
unsigned btp_progress_value(const BtpState *state,const BtpResources *resources,unsigned kind,unsigned index);
const char *btp_contract_status(unsigned state);
const char *btp_tactical_status(unsigned state);
#endif
