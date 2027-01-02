#include "data/chi_missions.h"
#include "core/world.h"
#include "core/training.h"
#include "core/animation.h"
#include "core/npc.h"
#include "core/campaign.h"
#include "core/party.h"
#include "core/economy.h"
#include "core/menu.h"
#include "core/yard.h"
#include "core/events.h"
#include "data/chi_spatial.h"
#include <string.h>
#include <stdlib.h>

void btp_world_mark(BtpState *s,unsigned sprite,int x,int y)
{
    /* 103B:27C9 retains the world sector as well as the local position.
       A later encounter must not reuse debris from a different battlefield. */
    unsigned wx=(unsigned)x&2047u,wy=(unsigned)y&2047u;
    s->terrain_marks[s->terrain_next]=(BtpTerrainMark){(uint8_t)sprite,
        (uint8_t)((wy/128u)*16u+wx/128u),(uint8_t)(wx&127u),(uint8_t)(wy&127u)};
    s->terrain_next=(uint8_t)((s->terrain_next+1u)&63u);
}
void btp_world_animate_marks(BtpState *s,int camera_x,int camera_y)
{
    if (s->cache.active) return;
    for (unsigned i=0;i<64;++i) {
        BtpTerrainMark *m=&s->terrain_marks[i];
        if ((m->sprite&254u)!=124) continue;
        int dx=(m->sector&15)*128+m->x-camera_x;
        int dy=(m->sector>>4)*128+m->y-camera_y;
        if (dx>=-13 && dx<=13 && dy>=-12 && dy<=12) m->sprite^=1u;
    }
}

int btp_discovery_seen(const BtpState *s,unsigned bit)
{
    if (bit<BTP_AUTHORED_DISCOVERY) return !!(s->explored[bit/8]&(128u>>(bit%8)));
    if (!s->event.large_world || bit>=BTP_LARGE_DISCOVERY) return 0;
    return !!(s->explored_extra[(bit-BTP_AUTHORED_DISCOVERY)/8]&(128u>>(bit%8)));
}

void btp_world_reveal(BtpState *s)
{
    if (s->event.enabled && s->event.explore_width) {
        int x=s->campaign.world_x/16,y=s->campaign.world_y/16;
        if (!s->event.planet) { x-=(s->campaign.world_x-s->x_half)/16;y-=(s->campaign.world_y-s->y_half)/16; }
        /* The Mapper charts the current 64-tile planetary sector. Normal
           travel and interior maps keep the nine-cell discovery footprint. */
        int survey=s->event.planet && s->story_flags[49];
        int left=survey ? x/8*8 : x-1,top=survey ? y/8*8 : y-1,span=survey ? 8 : 3;
        for (int yy=top;yy<top+span;++yy) for (int xx=left;xx<left+span;++xx)
            if (xx>=0 && yy>=0 && xx<s->event.explore_width && yy<s->event.explore_height) {
                unsigned bit=s->event.explore_offset+(unsigned)yy*s->event.explore_width+(unsigned)xx;
                uint8_t mask=(uint8_t)(128u>>(bit%8));
                if (bit<BTP_AUTHORED_DISCOVERY) s->explored[bit/8]|=mask;
                else if (s->event.large_world && bit<BTP_LARGE_DISCOVERY)
                    s->explored_extra[(bit-BTP_AUTHORED_DISCOVERY)/8]|=mask;
            }
        return;
    }
    unsigned x=s->story_flags[4] ? s->campaign.world_x : btp_citadel_origin(s,0)+s->x_half;
    unsigned y=s->story_flags[4] ? s->campaign.world_y : btp_citadel_origin(s,1)+s->y_half;
    if (x>=2048 || y>=2048 || s->story_flags[58]) return;
    unsigned at=y/16u*16u+x/128u;
    if (s->story_flags[49]) {
        at=y/128u*128u+x/128u;
        for (unsigned i=0;i<8;++i) s->explored[at+16u*i]=255;
    } else {
        static const uint8_t masks[]={224,224,112,56,28,14,7,7};
        unsigned mask=masks[(x&127u)/16u];s->explored[at]|=(uint8_t)mask;
        if (at>=16) s->explored[at-16]|=(uint8_t)mask;
        if (at+16<2048) s->explored[at+16]|=(uint8_t)mask;
    }
}
int btp_atlas_center(int half_position,int extent,int visible)
{
    /* Menu positions are in half-tiles. One viewport radius in those
       units equals the visible width in tiles. Center small planets. */
    if (extent<=visible) return extent;
    if (half_position<visible) return visible;
    return half_position>2*extent-visible ? 2*extent-visible : half_position;
}
int btp_world_seen(const BtpState *s,unsigned x,unsigned y)
{
    if (s->event.enabled && s->event.explore_width) {
        if (!s->event.planet) { x-=(s->campaign.world_x-s->x_half)/16u;y-=(s->campaign.world_y-s->y_half)/16u; }
        if (x>=s->event.explore_width || y>=s->event.explore_height) return 0;
        unsigned bit=s->event.explore_offset+y*s->event.explore_width+x;
        return btp_discovery_seen(s,bit);
    }
    return x<128 && y<128 && (s->explored[y*16u+x/8u]&(128u>>(x&7u)));
}
static unsigned world_level(const BtpResources *r,const BtpState *s,int bx,int by);
static unsigned world_neighbours(const BtpResources *r,const BtpState *s,int bx,int by,unsigned level)
{
    return (world_level(r,s,bx,by-1)==level ? 1u : 0u)|
        (world_level(r,s,bx+1,by)==level ? 2u : 0u)|
        (world_level(r,s,bx,by+1)==level ? 4u : 0u)|
        (world_level(r,s,bx-1,by)==level ? 8u : 0u);
}
unsigned btp_world_mini_index(unsigned level,unsigned neighbours)
{
    /* Executed 187F:1F04: city selectors bypass terrain joining. */
    if (level>=144) return level;
    if (level==16) return 64;
    return (level>=32 ? level-16u : level)|(neighbours&15u);
}
unsigned btp_world_mini(const BtpResources *r,const BtpState *s,unsigned x,unsigned y)
{
    if (x>=128 || y>=128 || !r->world.native) return 65;
    unsigned level=world_level(r,s,(int)x,(int)y);
    unsigned mask=world_neighbours(r,s,(int)x,(int)y,level);
    return btp_world_mini_index(level,mask);
}

static unsigned device_direction(unsigned x,unsigned y,unsigned target_x,unsigned target_y)
{
    /* 0000:4405 passes packed world coordinates to 187F:0971. That
       routine narrows cross-sector deltas instead of taking the bearing
       across the whole island. Preserve its original arrow, including the
       asymmetric X word/Y byte arithmetic. */
    unsigned px=(x/128u)*256u+(x&127u),py=(y/128u)*4096u+(y&127u);
    int dx=(int16_t)(target_x-px),up=(int8_t)((py&255u)-(target_y&255u));
    if ((px>>8)<(target_x>>8)) dx&=127;
    else if ((px>>8)>(target_x>>8)) dx=(int16_t)((unsigned)dx|128u);
    if ((py&0xf000u)<(target_y&0xf000u)) up=(int16_t)((unsigned)up|0xff80u);
    else if ((py&0xf000u)>(target_y&0xf000u)) up&=127;
    return dx || up ? btp_combat_direction(0,0,dx,-up) : 0u;
}
unsigned btp_world_device_direction(unsigned x,unsigned y) { return device_direction(x,y,0x0a38u,0x8038u); }
unsigned btp_world_device_direction_resources(const BtpResources *r,unsigned x,unsigned y)
{
    return device_direction(x,y,(r->local[1].entrance_x[0]&0xff00u)|0x38u,(r->local[1].entrance_y[0]&0xf000u)|0x38u);
}

static const BtpMap *local(const BtpResources *r,unsigned id)
{
    return id<=1 ? &r->map : id==11 ? &r->destroyed : &r->local[id-1];
}
int btp_world_populated(const BtpResources *r,const BtpState *s)
{
    if (s->event.enabled) return 0; /* Authored scenes permit crew allocation. */
    int bx=(int)s->campaign.world_x/16+8,by=(int)s->campaign.world_y/16+8;
    /* The original paints town chunk descriptors into its generated sector
       before checking this neighbourhood. MTP overlays must participate,
       even when the underlying generated height is ordinary ground. */
    if (!s->story_flags[58]) for (int y=-1;y<=1;++y) for (int x=-1;x<=1;++x)
        if (btp_world_location(r,s,(int)s->campaign.world_x/2+x*8,(int)s->campaign.world_y/2+y*8)) return 1;
    if (r->world.native) {
        for (int y=by-1;y<=by+1;++y) for (int x=bx-1;x<=bx+1;++x)
            if (x>=0 && y>=0 && x<144 && y<144 && (r->world.heights[y*144+x]&128u)) return 1;
    } else for (int y=-1;y<=1;++y) for (int x=-1;x<=1;++x)
        if (btp_world_location(r,s,(int)s->campaign.world_x/2+x*8,(int)s->campaign.world_y/2+y*8)) return 1;
    return 0;
}
int btp_world_location(const BtpResources *r,const BtpState *s,int x,int y)
{
    for (unsigned id=1;id<=13;++id) {
        if (id==11) continue;
        const BtpMap *m=local(r,id);
        if (!m->entrance_x[0] || !m->entrance_y[0]) continue;
        int ox=(m->entrance_x[0]>>8)*64,oy=(m->entrance_y[0]>>12)*64;
        if (x>=ox && y>=oy && x<ox+m->width && y<oy+m->height)
            return id==1 && s->story_flags[4] ? 11 : (int)id;
    }
    return 0;
}
static unsigned world_level(const BtpResources *r,const BtpState *s,int bx,int by)
{
    if (bx<-8 || by<-8 || bx>=136 || by>=136) return 255;
    unsigned id=(unsigned)btp_world_location(r,s,8*bx,8*by);
    if (id) {
        const BtpMap *m=local(r,id==11 ? 1u : id);
        int ox=(m->entrance_x[0]>>8)*8,oy=(m->entrance_y[0]>>12)*8;
        /* 0000:3050..30BB paints 90.. chunk numbers into the generated
           height blocks. 187F:1886 then excludes these town neighbours from
           terrain joins. Overlaying tiles alone leaves cut-off forests. */
        return 144u+(unsigned)(by-oy)*(m->width/8u)+(unsigned)(bx-ox);
    }
    return r->world.heights[(unsigned)(by+8)*144u+(unsigned)(bx+8)];
}

unsigned btp_world_tile(const BtpResources *r,const BtpState *s,int x,int y)
{
    int id=btp_world_location(r,s,x,y);
    if (id) {
        const BtpMap *m=local(r,(unsigned)id);
        if (id==11) m=&r->map; /* MAP11 retains MAP1's world origin. */
        int ox=(m->entrance_x[0]>>8)*64,oy=(m->entrance_y[0]>>12)*64;
        unsigned tile=btp_mission_tile_resources(s,local(r,(unsigned)id),r,x-ox,y-oy);
        return id==2 && s->yard.active==2 ? btp_yard_tile(s,tile,x-ox,y-oy) : tile;
    }
    if (r->world.native) {
        if (x<0 || y<0 || x>=1024 || y>=1024) return 255;
        return btp_chi_world_rule(r,btp_world_generated(r,s,x,y));
    }
    if (!r->world.loaded || x<BTP_WORLD_ORIGIN || y<BTP_WORLD_ORIGIN ||
        x>=BTP_WORLD_ORIGIN+BTP_WORLD_SIDE || y>=BTP_WORLD_ORIGIN+BTP_WORLD_SIDE) return 255;
    return r->world.tiles[(unsigned)(y-BTP_WORLD_ORIGIN)*BTP_WORLD_SIDE+(unsigned)(x-BTP_WORLD_ORIGIN)];
}
unsigned btp_world_generated(const BtpResources *r,const BtpState *s,int x,int y)
{
    /* Explicit world edits form the underlay. Callers compose native towns
       above it, just as they do above the original generated landscape. */
    unsigned edited=btp_chi_world_override(r,x,y);if (edited) return edited;
    unsigned level=world_level(r,s,x/8,y/8);
    return btp_generated_joined_tile(&r->world,x,y,world_neighbours(r,s,x/8,y/8,level));
}
unsigned btp_world_descriptor(const BtpResources *r,const BtpState *s,int x,int y)
{
    if (x<0 || y<0 || x>=1024 || y>=1024) return 255;
    unsigned id=(unsigned)btp_world_location(r,s,x,y);
    if (id) {
        const BtpMap *m=local(r,id==11 ? 1u : id);
        int ox=(m->entrance_x[0]>>8)*64,oy=(m->entrance_y[0]>>12)*64;
        /* 0000:3084 paints consecutive 90.. town chunk descriptors. */
        return 144u+(unsigned)(y-oy)/8u*(m->width/8u)+(unsigned)(x-ox)/8u;
    }
    if (!r->world.native) return 255;
    unsigned level=world_level(r,s,x/8,y/8),mask=world_neighbours(r,s,x/8,y/8,level);
    /* 187F:1584 returns the raw height OR the joining mask. Texture and
       TINYLAND base indices are different projections of this descriptor. */
    return level|mask;
}
int btp_world_deep_crossing(const BtpResources *r,const BtpState *s,unsigned x,unsigned y,int dx,int dy)
{
    if (!r->world.native || x>=2048 || y>=2048) return 0;
    /* 0000:1C12..1CC1 checks only crossings of a 16-half-step terrain
       block. 187F:13D9 returns descriptor 0F for level-zero water joined
       to water on all four sides. People and vehicles share this check. */
    int bx=(int)(x/16u),by=(int)(y/16u),crossed=0;
    if (dx<0 && !(x&15u)) { --bx;crossed=1; }
    if (dx>0 && (x&15u)==15u) { ++bx;crossed=1; }
    if (dy<0 && !(y&15u)) { --by;crossed=1; }
    if (dy>0 && (y&15u)==15u) { ++by;crossed=1; }
    if (!crossed) return 0;
    const BtpChiTile *authored=btp_chi_generated_cell(r,btp_world_generated(r,s,((int)x+dx+1)/2,((int)y+dy)/2));
    if (authored && !authored->water) return 0;
    /* Literal dry tiles can make a causeway through generated deep water.
       The older generator-offset definitions still keep native depth rules. */
    if (btp_chi_world_override(r,((int)x+dx+1)/2,((int)y+dy)/2) && authored && authored->rule>=16) return 0;
    /* Test the same painted descriptors as the original 1314 viewport.
       The generated underlay is deep water at the cache island (MAP13), but
       its stored land block interrupts the all-water mask. The leader,
       followers and route finder must all see that island before testing depth. */
    return !world_level(r,s,bx,by) && world_neighbours(r,s,bx,by,0)==15u;
}
void btp_world_step(BtpState *s,const BtpResources *r,BtpAction a)
{
    uint16_t old_x=s->campaign.world_x,old_y=s->campaign.world_y;
    int gx=s->x_half,gy=s->y_half;
    if (s->map_id) {
        const BtpMap *m=local(r,s->map_id==11 ? 1u : s->map_id);
        gx+=(m->entrance_x[0]>>8)*128;gy+=(m->entrance_y[0]>>12)*128;
    }
    if (btp_action_moves(a)) {
        s->player_walk=btp_walk_next(s->player_walk,btp_player_direction(s->facing),btp_player_direction((unsigned)a));
        s->facing=(uint8_t)a;
        int x=gx+btp_action_dx(a),y=gy+btp_action_dy(a);
        if (x<0 || y<0 || x>=2048 || y>=2048) s->blocked=BTP_EDGE;
        else if (!btp_world_location(r,s,x/2,y/2) &&
            btp_world_deep_crossing(r,s,(unsigned)gx,(unsigned)gy,btp_action_dx(a),btp_action_dy(a))) {
            s->blocked=BTP_WATER;btp_menu_open(s);s->campaign.ui=BTP_MENU_MESSAGE;s->menu.notice=5;
        }
        /* The arena's temporary gate 139 must not leak into town travel:
           roof/building tiles 115..138 still block ordinary movement. */
        else if (!btp_party_can_stand(s,r,x,y)) s->blocked=BTP_WALL;
        else { gx=x;gy=y;s->blocked=BTP_CLEAR; }
        static const uint8_t frames[8][4]={{0,1,2,3},{4,5,6,7},{6,7,4,5},{5,6,7,4},
            {8,9,10,11},{12,13,14,15},{15,12,13,14},{14,15,12,13}};
        unsigned direction=btp_player_direction((unsigned)a),next=0;
        if (s->campaign.mech_direction==direction) for (unsigned i=0;i<4;++i)
            if (frames[direction][i]==s->campaign.mech_walk) next=(i+1)%4;
        s->campaign.mech_walk=frames[direction][next];s->campaign.mech_direction=(uint8_t)direction;
    }
    s->campaign.world_x=(uint16_t)gx;s->campaign.world_y=(uint16_t)gy;
    if (s->campaign.mounted) {
        unsigned mount=s->party.people[0][12];
        if (!mount) { s->campaign.mech_x=(uint16_t)gx;s->campaign.mech_y=(uint16_t)gy; }
    }
    unsigned id=(unsigned)btp_world_location(r,s,gx/2,gy/2);
    if (id!=s->map_id) {
        s->script=(BtpScriptState){0};s->entry_slot=0;s->campaign.building=0;
        s->map_id=(uint8_t)id;
        btp_npc_enter(s,local(r,id));
    }
    if (id) {
        const BtpMap *m=local(r,id==11 ? 1 : id);
        gx-=(m->entrance_x[0]>>8)*128;gy-=(m->entrance_y[0]>>12)*128;
    }
    s->x_half=(uint16_t)gx;s->y_half=(uint16_t)gy;
    btp_party_follow(s,r,old_x,old_y);
}
void btp_world_clock(BtpState *s,const BtpResources *r,BtpAction action)
{
    /* The same outdoor cadence drives towns, encounters and the economy;
       a two/four-step key still consumes only one update. */
    if (btp_outdoor_due(&s->campaign.world_clock,action)) {
        btp_world_animate_marks(s,s->campaign.world_x,s->campaign.world_y);
        /* Restore roaming actors in older town saves on their first outdoor
           update. Use this clock's existing RNG/economy work exactly once. */
        if (!s->npc.enabled && s->map_id && s->map_id<=10) btp_npc_enter(s,local(r,s->map_id));
        unsigned roll=btp_rng_next(s->npc.rng);
        for (unsigned i=20;i<=22;++i) if (s->story_flags[i]) --s->story_flags[i];
        if (s->story_flags[29]) --s->story_flags[29];
        if (s->story_flags[41]) --s->story_flags[41];
        /* Use the same pinned market content as the cadet clock. */
        if (s->story_flags[23]--==0) btp_economy_market_resources(s,r);
        if (btp_chi_mission(r,BTP_MIS_ENCOUNTER_ENABLED) && !(roll&s->story_flags[36]) && s->story_flags[4] && !s->story_flags[58]) (void)btp_campaign_random(s,r);
        if (s->mode==BTP_EXPLORE) btp_npc_advance(s,local(r,s->map_id));
    }
}
void btp_world_move(BtpState *s,const BtpResources *r,BtpAction a)
{
    ++s->tick;btp_world_step(s,r,a);btp_world_clock(s,r,a);
}
void btp_world_actions(BtpState *s,const BtpResources *r,BtpAction a)
{
    btp_menu_input(s,r,a);
}
