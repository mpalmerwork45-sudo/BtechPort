#include "data/unit_data.h"
#include "data/definitions.h"
#include "core/combat_rules.h"
#include "core/npc.h"
#include <string.h>
#include <stdlib.h>

int btp_combat_data_decode(const uint8_t *b, size_t n, BtpCombatData *d)
{
    if (!b || !d) return 0;
    int v12=n==BTP_COMBAT_DATA_BYTES && !memcmp(b,"BTCC",4);
    int v11=v12 || (n==BTP_COMBAT_DATA_V11_BYTES && !memcmp(b,"BTCB",4));
    int v10=v11 || (n==BTP_COMBAT_DATA_V10_BYTES && !memcmp(b,"BTCA",4));
    int v9=v10 || (n==BTP_COMBAT_DATA_V9_BYTES && !memcmp(b,"BTC9",4));
    int v8=v9 || (n==BTP_COMBAT_DATA_V8_BYTES && !memcmp(b,"BTC8",4));
    int v7=v8 || (n==BTP_COMBAT_DATA_V7_BYTES && !memcmp(b,"BTC7",4));
    int v6=v7 || (n==BTP_COMBAT_DATA_V6_BYTES && !memcmp(b,"BTC6",4));
    int v5=v6 || (n==BTP_COMBAT_DATA_V5_BYTES && !memcmp(b,"BTC5",4));
    int v4=v5 || (n==BTP_COMBAT_DATA_V4_BYTES && !memcmp(b,"BTC4",4));
    int v3=v4 || (n==BTP_COMBAT_DATA_V3_BYTES && !memcmp(b,"BTC3",4));
    int v2=v3 || (n==BTP_COMBAT_DATA_V2_BYTES && !memcmp(b,"BTC2",4));
    if (!v2 && (n!=BTP_COMBAT_DATA_V1_BYTES || memcmp(b,"BTC1",4))) return 0;
    /* Expanded speaker programs make this object larger than one megabyte.
       Decode transactionally on the heap: nesting two copies exceeded the
       default Windows stack, and a bad cache must leave the caller intact. */
    BtpCombatData *v=calloc(1,sizeof *v);
    if (!v) return 0;
    size_t p = 4;
#define COPY(field) do { memcpy(v->field,b+p,sizeof v->field); p += sizeof v->field; } while (0)
    COPY(loans); COPY(weapons); COPY(arcs); COPY(locations); COPY(clusters);
    COPY(critical_start); COPY(critical_count);
    if (v2) { COPY(poses);COPY(reaction);COPY(impact); }
    if (v3) { COPY(jenner); }
    if (v4) { COPY(commando);COPY(rex_skills);COPY(rex_x);COPY(rex_y);COPY(encounter_weapons);COPY(encounter_mechs); }
    if (v5) { for (unsigned i=0;i<8;++i) { v->refit_prices[i]=(uint16_t)(b[p]|(unsigned)b[p+1]<<8);p+=2; } COPY(ammo_prices);COPY(commando_armour); }
    if (v6) { COPY(building_portraits);for (unsigned i=0;i<26;++i) if (v->building_portraits[i]>=22) goto invalid; }
    if (v7) {
        v->sound_calibration=(uint16_t)(b[p]|(unsigned)b[p+1]<<8);p+=2;
        for (unsigned i=0;i<314;++i) { v->sound_words[i]=(uint16_t)(b[p]|(unsigned)b[p+1]<<8);p+=2; }
        if (!btp_sound_programs(v)) goto invalid;
    }
    if (v8) {
        memcpy(v->medical,b+p,v9 ? 32u : 24u);p+=v9 ? 32u : 24u;
        COPY(formation_x);COPY(formation_y);COPY(mech_formation_x);COPY(mech_formation_y);
        for (unsigned i=0;i<8;++i) { v->medical_prices[i]=(uint16_t)(b[p]|(unsigned)b[p+1]<<8);p+=2; }
    }
    if (v10) {
        COPY(cache_tx);COPY(cache_ty);COPY(cache_color);COPY(cache_dx);COPY(cache_dy);
        COPY(cache_red);COPY(cache_blue);COPY(cache_yellow);
        for (unsigned i=0;i<7;++i) { v->cache_password[i]=(uint16_t)(b[p]|(unsigned)b[p+1]<<8);p+=2;if (v->cache_password[i]>=768) goto invalid; }
        COPY(cache_secret);COPY(cache_door_tiles);
        COPY(cache_mini_colors);
        for (unsigned i=0;i<33;++i) if (v->cache_tx[i]>127 || v->cache_ty[i]>127 || v->cache_color[i]>2) goto invalid;
        for (unsigned i=0;i<12;++i) if (v->cache_dx[i]>126 || v->cache_dy[i]>126 || v->cache_red[i]>33 || v->cache_blue[i]>33 || v->cache_yellow[i]>33) goto invalid;
        for (unsigned i=0;i<2;++i) for (unsigned j=0;j<250;++j) if (v->cache_mini_colors[i][j]>15) goto invalid;
    }
    if (v11) { COPY(arena_mechs);COPY(arena_spectator);COPY(urbanmech);COPY(arena_levels);COPY(arena_reduction);COPY(special_x);COPY(special_y); }
    if (v12) {
        COPY(muzzle);COPY(missile);
        for (unsigned i=0;i<3;++i) for (unsigned a=0;a<2;++a) for (unsigned j=0;j<8;++j)
            if (v->muzzle[i][a][j]<-24 || v->muzzle[i][a][j]>24) goto invalid;
        for (unsigned i=0;i<8;++i) for (unsigned j=0;j<6;++j)
            if (v->missile[i][j]<26 || v->missile[i][j]>41) goto invalid;
    }
#undef COPY
    for (unsigned i = 0; i < 15; ++i) if (v->arcs[i] > 3) goto invalid;
    for (unsigned i = 2; i < 46; ++i) if (v->locations[i] < 17 || v->locations[i] > 27) goto invalid;
    for (unsigned i = 15; i < 33; ++i)
        if (!v->weapons[i][12] || v->weapons[i][12] > 8 || v->weapons[i][11] > 20) goto invalid;
    for (unsigned i = 0; i < 8; ++i)
        if (v->critical_start[i] < 51 || v->critical_start[i]+v->critical_count[i] > 86) goto invalid;
    if (v2) {
        for (unsigned g=0;g<18;++g) for (unsigned dir=0;dir<8;++dir) {
            unsigned count=v->poses[g][dir][0];if (!count || count>8) goto invalid;
            for (unsigned j=0;j<8;++j) if (j<count ? v->poses[g][dir][j+1]>127 : v->poses[g][dir][j+1]) goto invalid;
        }
        for (unsigned i=0;i<4;++i) if (v->reaction[i]>127) goto invalid;
        for (unsigned i=0;i<3;++i) if (v->impact[i]>125) goto invalid;
    }
    *d = *v; free(v); return 1;
invalid:
    free(v); return 0;
}
unsigned btp_combat_die(uint8_t rng[3])
{
    unsigned value; do { value = btp_rng_next(rng)&7u; } while (value > 5);
    return value+1;
}
unsigned btp_combat_dice(uint8_t rng[3])
{
    unsigned first = btp_combat_die(rng); return first+btp_combat_die(rng);
}
unsigned btp_combat_direction(int x, int y, int tx, int ty)
{
    /* 187F:0971: octants include the exact 2:1 boundary in both axes. */
    int dx = tx-x, dy = y-ty;
    static const uint8_t direction[16] = {255,6,2,255,4,5,3,255,0,7,1,255,255,255,255,255};
    unsigned mask = (2*dy >= abs(dx) ? 8u : 0u) | (-2*dy >= abs(dx) ? 4u : 0u) |
        (2*dx >= abs(dy) ? 2u : 0u) | (-2*dx >= abs(dy) ? 1u : 0u);
    return direction[mask];
}
unsigned btp_combat_distance(int x, int y, int tx, int ty)
{
    unsigned dx = (unsigned)abs(tx-x), dy = (unsigned)abs(ty-y);
    return dx > dy ? dx/2+dy : dy/2+dx;
}
unsigned btp_combat_range(const BtpCombatData *d, unsigned w, int x, int y, int tx, int ty)
{
    if (w >= 33) return 3;
    if (btp_combat_distance(x,y,tx,ty) > 3) {
        if (x < tx) --tx;
        if (x > tx) ++tx;
        if (y < ty) ty -= 2;
    }
    unsigned distance = btp_combat_distance(x,y,tx,ty);
    BtpWeaponDefinition weapon=btp_weapon_definition(d,w);
    unsigned medium = weapon.medium_range, near = weapon.near_range;
    if (weapon.projectiles < 128 && w != 32) { medium *= 3; near *= 3; }
    return distance < near ? 0u : distance < medium ? 1u : distance < weapon.far_range ? 2u : 3u;
}
unsigned btp_combat_weapon_count(const BtpCombatUnit *u)
{
    if (u->infantry) return 1;
    unsigned count = 0;
    for (unsigned i = 51; i < 86; ++i) {
        unsigned type = u->record[i]&127u;
        if (type >= 16 && type <= 32) ++count;
    }
    return count;
}
unsigned btp_combat_weapon_type(const BtpCombatUnit *u,unsigned index)
{
    /* 0D43 lists the raw critical-slot value even if ammunition is empty
       or its high destroyed bit is set. Firing eligibility is separate. */
    if (u->infantry) return index ? 0u : u->record[11]+1u;
    for (unsigned i=51,n=0;i<86;++i) {
        unsigned type=u->record[i]&127u;
        if (type>=16 && type<=32 && n++==index) return u->record[i];
    }
    return 0;
}
unsigned btp_combat_range_to(const BtpCombatData *d,unsigned w,const BtpCombatUnit *a,const BtpCombatUnit *t)
{
    /* 0E31:0F53 bypasses vehicle footprint offsets for people (IDs
       4..11 and 16..23). Personal targets use their exact coordinates. */
    if (!t->infantry) return btp_combat_range(d,w,a->x,a->y,t->x,t->y);
    if (w>=33) return 3;
    unsigned distance=btp_combat_distance(a->x,a->y,t->x,t->y);
    BtpWeaponDefinition weapon=btp_weapon_definition(d,w);
    unsigned medium=weapon.medium_range,near=weapon.near_range;
    if (weapon.projectiles<128 && w!=32) { medium*=3;near*=3; }
    return distance<near ? 0u : distance<medium ? 1u : distance<weapon.far_range ? 2u : 3u;
}
/* Keep the original asymmetric mech footprint when adapting range units.
   Infantry uses its exact anchor, just as the compatibility range query does. */
unsigned btp_combat_shot_distance(const BtpCombatUnit *a,const BtpCombatUnit *t)
{
    int x=t->x,y=t->y;
    if (!t->infantry && btp_combat_distance(a->x,a->y,x,y)>3) {
        if (a->x<x) --x;else if (a->x>x) ++x;
        if (a->y<y) y-=2;
    }
    return btp_combat_distance(a->x,a->y,x,y);
}
unsigned btp_combat_profile_range(const BtpCombatData *d,const BtpCombatProfile *p,
    unsigned w,const BtpCombatUnit *a,const BtpCombatUnit *t,unsigned *minimum)
{
    if (minimum) *minimum=0;
    if (!p || !btp_combat_profile_lrm(w)) return btp_combat_range_to(d,w,a,t);
    unsigned range=btp_combat_shot_distance(a,t)/p->scale;if (!range) range=1;
    if (minimum && range<=p->minimum) *minimum=p->minimum+1u-range;
    return range<=p->short_range ? 0u : range<=p->medium_range ? 1u : range<=p->long_range ? 2u : 3u;
}
unsigned btp_combat_weapon(const BtpCombatUnit *u, unsigned index)
{
    if (u->infantry) return index == 0 && u->record[11] < 15 ? u->record[11] : 255;
    unsigned count = 0;
    if (index >= 11 || !u->record[39+index]) return 255;
    for (unsigned i = 51; i < 86; ++i) {
        unsigned type = u->record[i]&127u;
        if (type >= 16 && type <= 32 && count++ == index) return (unsigned)u->record[i]-1u;
    }
    return 255;
}
int btp_combat_points(const BtpCombatUnit *u, unsigned movement)
{
    if (!u->infantry && btp_vehicle_kind(u->record)) {
        if (movement==2 || u->record[118]>=2) return 0;
        int points=(int)u->record[49]-(int)u->record[118];
        return movement==1 ? (3*points+1)/2 : points;
    }
    /* 0E31:046F passes the normalized robot ID + 4 to 103B:2474.
       In this early encounter that reads an inactive party slot and selects
       its minimum of three points, rather than the direct enemy default six. */
    if (u->infantry) {
        /* Executed 103B:2474 uses dexterity, then halves the allowance for
           armour IDs above one. Infantry Run shares this allowance. */
        if (movement==2) return 0;
        unsigned points=3u*u->record[2]/4u;if (points<3) points=3;
        if (u->record[13]>1) points/=2u;
        return (int)(points>8 ? 8 : points);
    }
    int points = (int)btp_mech_walk_points(u->record); unsigned left = u->record[36], right = u->record[37];
    if (movement == 2) points = (int)btp_mech_jump_points(u->record);
    else {
        if (!((left|right)&8u)) points = 1;
        else {
            unsigned damaged = (left&8u) == 0 || (right&8u) == 0;
            if (damaged) points = (points+1)/2;
            for (unsigned mask = 4; mask; mask >>= 1) {
                if (!(left&mask)) { --points; damaged = 1; }
                if (!(right&mask)) { --points; damaged = 1; }
                if (damaged && !points) points = 1;
            }
        }
        points -= u->heat/5;
        if (movement == 1) points += points/2+(int)(btp_mech_walk_points(u->record)&1u);
    }
    return u->heat == 30 || points < 0 ? 0 : points;
}
void btp_combat_cool(BtpCombatUnit *u, int movement, unsigned steps, unsigned terrain)
{
    if (u->infantry) return;
    /* Conventional vehicles dissipate their designed energy-weapon load;
       movement and ballistic weapons do not build mech heat. */
    if (btp_vehicle_kind(u->record)) { u->heat=u->pool=0;if (u->burning) --u->burning;return; }
    int amount = movement+1;
    if (amount == 3 && steps > 3) amount = (int)steps;
    amount += 5*u->record[117] - u->record[38] + u->pool;
    for (unsigned i = 51; i <= 85; ++i) amount -= (u->record[i]==34) + 2*(u->record[i]==35);
    if (u->burning) { amount += 6; --u->burning; }
    if (u->cover && terrain < 16) amount -= 4;
    int heat = (int)(uint8_t)(u->heat+amount);
    if (heat >= 128) heat -= 256;
    u->heat = (uint8_t)(heat < 0 ? 0 : heat > 30 ? 30 : heat); u->pool = 0;
}
static unsigned working(const BtpCombatUnit *u, unsigned start, unsigned count)
{
    unsigned active = 0;
    for (unsigned i = 0; i < count; ++i) active += u->record[start+i] != 0 && u->record[start+i] < 128;
    return active;
}
static unsigned break_component(BtpCombatUnit *u, unsigned start, unsigned count, uint8_t rng[3])
{
    if (!working(u,start,count)) return 0;
    unsigned i = btp_rng_next(rng)&3u;
    for (unsigned tries = 0; tries < count+4; ++tries) {
        if (i >= count) i = 0;
        if (u->record[start+i] && u->record[start+i] < 128) { u->record[start+i] |= 128; return 1; }
        ++i;
    }
    return 0;
}
static int critical(BtpCombatUnit *u, const BtpCombatData *d, unsigned loc, uint8_t rng[3])
{
    if (loc < 28 || loc > 35) return 0;
    unsigned roll = btp_combat_dice(rng), hits = roll >= 8 ? (roll-8)/2+1 : 1;
    if (!u->record[loc]) {
        unsigned start = d->critical_start[loc-28], count = d->critical_count[loc-28];
        for (unsigned i = 0; i < count; ++i) if (u->record[start+i]) u->record[start+i] |= 128;
        if (loc == 28) u->record[36] &= 15;
        if (loc == 33) u->record[37] &= 15;
        if (loc == 30) u->record[36] &= 240;
        if (loc == 35) u->record[37] &= 240;
        return 0;
    }
    while (hits) {
        if (loc == 29 || loc == 34) {
            unsigned start = loc == 29 ? 58u : 72u;
            if (!break_component(u,start,7,rng)) break;
            --hits;
        } else if (loc == 31) {
            roll = btp_combat_die(rng);
            if (roll == 1 || roll == 6) { if (!u->record[120]) continue; u->record[120] = 255; --hits; }
            if (roll == 2 || roll == 5) { if (u->record[119] >= 2) continue; ++u->record[119]; --hits; }
            if (roll == 3) { u->record[31] = 0; return 1; }
            if (roll == 4) hits -= break_component(u,85,1,rng);
        } else if (loc == 32) {
            if (btp_combat_die(rng) <= 3) {
                unsigned index = btp_combat_die(rng) <= 3 ? 118u : 117u;
                ++u->record[index]; --hits;
                if (u->record[index] >= (index == 118 ? 2u : 3u)) { u->record[32] = 0; return 1; }
            } else hits -= break_component(u,83,2,rng);
        } else {
            unsigned right = loc >= 33, arm = loc == 28 || loc == 33;
            unsigned actuator = right ? 37u : 36u, mask = arm ? 240u : 15u;
            unsigned start = arm ? (right ? 65u : 51u) : (right ? 81u : 79u), count = arm ? 7u : 2u;
            if (!(u->record[actuator]&mask) && !working(u,start,count)) break;
            roll = btp_combat_die(rng);
            if (roll >= 3 && (u->record[actuator]&mask)) {
                unsigned bit = (8u>>(roll-3)) << (arm ? 4 : 0);
                if (!(u->record[actuator]&bit)) continue;
                u->record[actuator] &= (uint8_t)~bit; --hits;
            } else hits -= break_component(u,start,count,rng);
        }
    }
    return 0;
}
int btp_combat_critical(BtpCombatUnit *u,const BtpCombatData *d,unsigned loc,uint8_t rng[3])
{
    if (!d->definitions || u->infantry || !btp_roster_custom(u->record)) return critical(u,d,loc,rng);
    uint8_t old[35];memcpy(old,u->record+51,sizeof old);
    int dead=critical(u,d,loc,rng);
    /* Count each live rifle exactly once, even when loss of the section
       breaks several critical slots at once. Its ammunition is inert. */
    static const uint8_t transfer[8]={1,4,1,255,255,6,4,6};
    for (unsigned k=0,ordinal=0;k<35;++k) {
        unsigned component=old[k]&127u;
        if (component<16 || component>32) continue;
        const BtpAuthoredWeapon *w=btp_authored_weapon(d->definitions,u->record,ordinal++);
        if (!w || w->behavior!=BTP_GAUSS || (old[k]&128u) || !(u->record[51+k]&128u)) continue;
        unsigned part=d->definitions->mount_location[u->record[123]][ordinal-1],points=20;
        while (points && part<8) {
            unsigned lost=u->record[28+part]<points ? u->record[28+part] : points;
            u->record[28+part]-=(uint8_t)lost;points-=lost;
            if (!u->record[28+part] && (part==3 || part==4)) dead=1;
            part=transfer[part];
        }
    }
    return dead;
}
static void apply_damage(BtpCombatUnit *u, const BtpCombatData *d, unsigned loc, unsigned damage,
    uint8_t rng[3], BtpShot *shot)
{
    if (btp_vehicle_kind(u->record)) {
        unsigned armor=u->record[loc],taken=armor<damage ? armor : damage;
        u->record[loc]=(uint8_t)(armor-taken);damage-=taken;
        if (damage) {
            unsigned structure=loc+11u;armor=u->record[structure];taken=armor<damage ? armor : damage;
            u->record[structure]=(uint8_t)(armor-taken);++shot->criticals;
            /* Explicit simplified vehicle model: a penetrated region can
               damage the motive system or one weapon in that region. Any
               exhausted hull/turret structure destroys the vehicle. */
            if (!u->record[structure]) shot->destroyed=1;
            else if (btp_combat_die(rng)<=2 && u->record[118]<2) ++u->record[118];
            else if (d->definitions && u->record[123]<d->definitions->mech_count) {
                const BtpMechDefinition *model=&d->definitions->mechs[u->record[123]];
                for (unsigned i=0;i<model->count;++i) if (d->definitions->mount_location[u->record[123]][i]==loc-17 && u->record[51+i]<128) { u->record[51+i]|=128;break; }
            }
        }
        return;
    }
    static const uint8_t overflow[11] = {29,32,34,18,21,18,255,255,23,21,23};
    while (damage && !shot->destroyed) {
        unsigned available = u->record[loc], taken = available < damage ? available : damage;
        u->record[loc] = (uint8_t)(available-taken); damage -= taken;
        if (available && !u->record[loc] && (loc == 28 || loc == 33)) shot->toppled = 1;
        if (loc >= 28) {
            /* 0E31:11AB prints one Critical! for each structural region
               reached, including a region reduced to zero by this shot. */
            ++shot->criticals;
            if (btp_combat_critical(u,d,loc,rng)) shot->destroyed = 1;
        }
        if ((loc == 31 || loc == 32) && !u->record[loc]) shot->destroyed = 1;
        if (!damage || shot->destroyed) break;
        loc = loc <= 24 ? loc+11 : overflow[loc-25];
        if (loc == 255) shot->destroyed = 1;
    }
}
int btp_combat_can_kick(const BtpCombatUnit *u)
{
    return !u->infantry && !btp_vehicle_kind(u->record) && u->record[0] != 255 && (u->record[36]&8u) && (u->record[37]&8u);
}
BtpAttackQuery btp_combat_query(const BtpCombatUnit *a,const BtpCombatUnit *t,
    const BtpCombatData *d,const BtpCombatProfile *profile,unsigned index,int movement,
    unsigned steps,unsigned skill,unsigned unit_id,const uint8_t *explored)
{
    BtpAttackQuery q={.band=3};int kick=!a->infantry && index==11;
    unsigned w=kick ? 32u : btp_combat_weapon(a,index);
    if ((kick && !btp_combat_can_kick(a)) || w>=33 || a->heat>=30) return q;
    BtpWeaponDefinition weapon=btp_unit_weapon_definition(d,a,index);
    unsigned range=btp_combat_mount_range(d,profile,a,t,index,&q.minimum);q.band=range;
    if (range>=3) return q;
    static const uint8_t movement_penalty[13] = {0,0,0,1,1,2,2,3,3,3,4,4,4};
    if (a->infantry) skill=a->record[4+weapon.skill];
    int needed = (kick ? 3 : (int)(2*range+4)) + movement+1 + movement_penalty[steps > 12 ? 12 : steps] - (int)skill;
    if (kick) {
        /* 12E8:02C3 passes the raw enemy ID to 0E31:1B44. For IDs 12..15
           C724+125*id+36/37 lands inside CB0C's explored-map bytes. Preserve
           that original bug: its penalty varies with exploration history,
           rather than always assuming six absent actuators. */
        for (unsigned leg=36;leg<=37;++leg) {
            unsigned bits=unit_id>=12 && unit_id<16 ? explored ? explored[125u*unit_id-1000u+leg] : 0u : a->record[leg];
            for (unsigned mask=1;mask<=4;mask<<=1) needed += !(bits&mask);
        }
    }
    if (!a->infantry && a->record[119]) needed += 2;
    if (!a->infantry) needed += (a->heat >= 8)+(a->heat >= 13)+(a->heat >= 17)+(a->heat >= 24);
    needed += (int)(t->cover/(t->infantry ? 2u : 8u));
    const BtpAuthoredWeapon *mount=a->infantry ? NULL : btp_authored_weapon(d->definitions,a->record,index);
    if (mount && mount->behavior==BTP_MEDIUM_PULSE) needed-=2;
    needed+=(int)q.minimum;q.needed=needed;q.heat=weapon.heat;q.valid=1;
    /* Enumerate probabilities, not random draws. damage36 estimates raw
       damage before location armour/criticals; it is not a promised outcome. */
    for (unsigned first=1;first<=6;++first) for (unsigned second=1;second<=6;++second) {
        unsigned roll=first+second;q.hit36+=(int)roll>=needed;
        unsigned damage=kick ? a->record[16]/5u : weapon.damage;
        if (t->infantry) {
            damage=weapon.projectiles&128u ? (weapon.damage&15u)+7u*(weapon.damage>>4)/2u : 127u;
            if (t->record[14]) damage/=2;
            damage*=weapon.projectiles&127u;
            if (damage>t->record[15]) damage=t->record[15];
        } else if (weapon.projectiles&128u) damage=0;
        else if (!kick && weapon.projectiles>1) damage*=d->clusters[7u*roll+weapon.projectiles];
        q.damage36+=damage;
    }
    return q;
}
BtpShot btp_combat_attack_profile(BtpCombatUnit *a,BtpCombatUnit *t,const BtpCombatData *d,
    unsigned index,int movement,unsigned steps,unsigned skill,unsigned unit_id,const uint8_t *explored,
    uint8_t rng[3],const BtpCombatProfile *profile)
{
    int kick=!a->infantry && index==11;BtpShot shot={0};
    BtpAttackQuery q=btp_combat_query(a,t,d,profile,index,movement,steps,skill,unit_id,explored);
    if (!q.valid) return shot;
    unsigned w=kick ? 32u : btp_combat_weapon(a,index);
    BtpWeaponDefinition weapon=btp_unit_weapon_definition(d,a,index);
    if (!a->infantry && !kick && a->record[39+index]!=255) --a->record[39+index];
    if (!a->infantry) a->pool=(uint8_t)(a->pool+weapon.heat);
    int needed=q.needed;
    shot.needed = (int16_t)needed;
    if (t->infantry) {
        unsigned damage=127, count=weapon.projectiles;
        if (count&128u) {
            damage=weapon.damage&15u;
            for (unsigned n=weapon.damage>>4;n;--n) damage+=btp_combat_die(rng);
        }
        if (!damage) damage=1;
        count&=127u;
        shot.hit=(uint8_t)((int)btp_combat_dice(rng)>=needed);
        for (unsigned n=0;n<count;++n) {
            if (!shot.hit) break;
            shot.hit=1;
            /* 12E8:0867 halves the caller's damage local itself. Subsequent
               pellets reuse that reduced amount while armour remains. */
            if (t->record[14]) {
                if (t->record[14]>=damage/2) { damage/=2;t->record[14]=(uint8_t)(t->record[14]-damage); }
                else { damage-=t->record[14];t->record[14]=0; }
            }
            unsigned taken=t->record[15]<damage ? t->record[15] : damage;
            t->record[15]=(uint8_t)(t->record[15]-taken);shot.damage=(uint8_t)(shot.damage+taken);
        }
        shot.destroyed=(uint8_t)!t->record[15];return shot;
    }
    unsigned incoming = btp_combat_direction(a->x,a->y,t->x,t->y);
    if (incoming == 255) incoming = 0;
    unsigned arc = d->arcs[7+(int)t->direction-(int)incoming];
    shot.location = d->locations[11*arc+btp_combat_dice(rng)];
    if (btp_vehicle_kind(t->record)) {
        unsigned relative=(btp_combat_direction(t->x,t->y,a->x,a->y)+8u-t->direction)&7u;
        shot.location=(uint8_t)(relative<=1 || relative==7 ? 17 : relative<=3 ? 22 : relative<=5 ? 23 : 18);
        if (t->record[101] && btp_combat_die(rng)==6) shot.location=21;
    }
    unsigned damage = weapon.damage, cluster = weapon.projectiles;
    if (kick) { damage=a->record[16]/5u;if (!btp_vehicle_kind(t->record)) shot.location=d->locations[3+(btp_rng_next(rng)&8u)]; }
    /* Small personal arms consume the location dice but cannot damage a mech. */
    if (cluster&128u) { shot.location=0;return shot; }
    if (cluster > 1) damage *= d->clusters[7*btp_combat_dice(rng)+cluster];
    shot.hit = (uint8_t)((int)btp_combat_dice(rng) >= needed);
    if (shot.hit) {
        shot.damage = (uint8_t)damage;
        if (w==11 && !btp_vehicle_kind(t->record)) t->burning=3;
        else apply_damage(t,d,shot.location,damage,rng,&shot);
    }
    return shot;
}
BtpShot btp_combat_attack_unit(BtpCombatUnit *a,BtpCombatUnit *t,const BtpCombatData *d,
    unsigned index,int movement,unsigned steps,unsigned skill,unsigned unit_id,const uint8_t *explored,uint8_t rng[3])
{
    return btp_combat_attack_profile(a,t,d,index,movement,steps,skill,unit_id,explored,rng,NULL);
}
BtpShot btp_combat_attack(BtpCombatUnit *a, BtpCombatUnit *t, const BtpCombatData *d,
    unsigned index, int movement, unsigned steps, unsigned skill, uint8_t rng[3])
{
    return btp_combat_attack_unit(a,t,d,index,movement,steps,skill,0,NULL,rng);
}
BtpShot btp_combat_shoot(BtpCombatUnit *a, BtpCombatUnit *t, const BtpCombatData *d,
    unsigned index, int movement, unsigned steps, unsigned skill, uint8_t rng[3])
{
    return btp_combat_attack(a,t,d,index,movement,steps,skill,rng);
}
