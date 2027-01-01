#ifndef BTP_WORLD_H
#define BTP_WORLD_H
#include "core/game.h"
/* Original generated sectors with the authentic local MAP1 overlay.
   Current early-campaign barriers still prevent outer travel. */
unsigned btp_world_tile(const BtpResources *resources,const BtpState *state,int x,int y);
unsigned btp_world_generated(const BtpResources *resources,const BtpState *state,int x,int y);
int btp_world_deep_crossing(const BtpResources *resources,const BtpState *state,unsigned x,unsigned y,int dx,int dy);
unsigned btp_world_descriptor(const BtpResources *resources,const BtpState *state,int x,int y);
int btp_world_location(const BtpResources *resources,const BtpState *state,int x,int y);
int btp_world_populated(const BtpResources *resources,const BtpState *state);
void btp_world_move(BtpState *state,const BtpResources *resources,BtpAction action);
void btp_world_step(BtpState *state,const BtpResources *resources,BtpAction action);
void btp_world_clock(BtpState *state,const BtpResources *resources,BtpAction action);
void btp_world_actions(BtpState *state,const BtpResources *resources,BtpAction action);
void btp_world_reveal(BtpState *state);
void btp_world_mark(BtpState *state,unsigned sprite,int x,int y);
/* 0000:2A93 toggles visible fire after each actual map redraw. The saved
   sprite byte names the next frame; rendering uses the previously drawn one. */
void btp_world_animate_marks(BtpState *state,int camera_x,int camera_y);
int btp_world_seen(const BtpState *state,unsigned x,unsigned y);
/* V4 overhead map, one pixel per world tile between the title and footer. */
enum { BTP_ATLAS_WIDTH=320, BTP_ATLAS_HEIGHT=168 };
int btp_atlas_center(int half_position,int extent,int visible);
int btp_discovery_seen(const BtpState *state,unsigned bit);
unsigned btp_world_mini(const BtpResources *resources,const BtpState *state,unsigned x,unsigned y);
unsigned btp_world_device_direction(unsigned x,unsigned y);
unsigned btp_world_device_direction_resources(const BtpResources *r,unsigned x,unsigned y);
unsigned btp_world_mini_index(unsigned level,unsigned neighbours);
#endif
