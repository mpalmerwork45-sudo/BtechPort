/* WQ02 is a characterization test. Inject damage and obstructions only in
   copies of the range's own saves. See docs/WQ02_TRIAL.md for desired changes. */
#include "core/battle_mission.h"
#include "core/authored_services.h"
#include "core/combat.h"
#include "core/combat_ai.h"
#include "core/contracts.h"
#include "core/living_world.h"
#include "core/party.h"
#include "core/roster_game.h"
#include "data/content.h"
#include "data/json.h"
#include "data/project.h"
#include "data/save.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static BtpError error;
static BtpResources *r;
static BtpAdventure *a;
/* Keep test copies out of the small default Windows thread stack. */
static BtpState state, before, loaded;
static BtpState *s = &state;
static BtpMap map;
#define CHECK(t)                                                                                             \
    do {                                                                                                     \
        if (!(t)) {                                                                                          \
            fprintf(stderr, "%d: %s (%s)\n", __LINE__, #t, error.text);                                      \
            exit(1);                                                                                         \
        }                                                                                                    \
    } while (0)

static unsigned group(const char *name)
{
    for (unsigned i = 0; i < a->group_count; ++i)
        if (!strcmp(a->groups[i].id, name)) return i;
    CHECK(0);
    return 0;
}
static const BtpEventNode *node(const char *name)
{
    for (unsigned i = 0; i < a->node_count; ++i)
        if (!strcmp(a->nodes[i].id, name)) return a->nodes + i;
    CHECK(0);
    return NULL;
}
static unsigned slot(unsigned g, unsigned member)
{
    CHECK(g < a->group_count && member < a->groups[g].count);
    unsigned id = 12 + member + a->battles[a->groups[g].battle].count;
    CHECK(a->groups[g].battle == s->battle_mission.encounter);
    for (unsigned i = 0; i < g; ++i)
        if (a->groups[i].battle == s->battle_mission.encounter) id += a->groups[i].count;
    unsigned n = btp_combat_target(&s->combat, id);
    CHECK(n < s->combat.count);
    return n;
}
static void resume(const char *name)
{
    char path[192];
    snprintf(path, sizeof path, "../verification/setup-%s/checkpoint-%s.btp", name, name);
    CHECK(btp_save_load(path, s, r, &error));
}
static void save(const char *name)
{
    char file[96], copy[96];
    snprintf(copy, sizeof copy, "copy-%u.btp", a->map_count);
    snprintf(file, sizeof file, "%s.btp", name);
    CHECK(btp_save_write(file, s, r, &error));
    CHECK(btp_save_load(file, &loaded, r, &error));
    CHECK(btp_save_write(copy, &loaded, r, &error));
    FILE *one = fopen(file, "rb"), *two = fopen(copy, "rb");
    CHECK(one && two);
    int ch;
    do {
        ch = fgetc(one);
        CHECK(ch == fgetc(two));
    } while (ch != EOF);
    CHECK(!ferror(one) && !ferror(two));
    fclose(one);
    fclose(two);
    *s = loaded;
}
static void start(void)
{
    btp_start(s);
    s->project = 1;
    CHECK(btp_set_combat_profile(s, r, 1));
    btp_events_start(s, r);
}
static void contact(void)
{
    resume("desk");
    CHECK(!btp_living_stand(a, s, a->maps, 40, 28, 1));
    resume("gap");
    CHECK(btp_living_stand(a, s, a->maps, 40, 28, 1));
    /* Cross the open cut from both banks and check the overhead tile. */
    CHECK(btp_living_tile(a, s, a->maps, 20, 14)->color == 7);
    for (unsigned i = 0; i < 2; ++i) {
        CHECK(btp_events_preview(s, r, "trial:range", i ? 45u : 34u, 28));
        s->living.changed[0] = 1;
        for (unsigned n = 0; n < 11; ++n) btp_game_tick(s, r, i ? BTP_LEFT : BTP_RIGHT);
        printf("crossing end %u,%u\n", s->x_half, s->y_half);
        CHECK(s->x_half == (i ? 50 : 61) && s->y_half == 44);
    }

    /* Exercise the actual movement rules on the hostile side of the cut.
       The hostile actor cannot be given scripted waypoints in v5. */
    for (unsigned cut = 0; cut < 2; ++cut) {
        resume(cut ? "gap" : "desk");
        btp_living_rules(a, s, a->maps, &map);
        BtpCombatUnit scout = {.x = 42, .y = 28, .direction = 6};
        memcpy(scout.record, r->roster.mechs[a->contracts[0].mech].record, 125);
        int8_t steps[12][2];
        btp_combat_plan(&map, 85, &scout, NULL, 36, 28, 1, 1, steps);
        int x = 42, y = 28;
        for (unsigned i = 0; i < 12 && steps[i][0] != 2; ++i) {
            x += steps[i][0];
            y += steps[i][1];
        }
        printf("east approach cut=%u end=%d,%d\n", cut, x, y);
        CHECK((x == 36 && y == 28) == cut);
    }
    resume("lane");
    save("before-signal");
    unsigned gun = slot(group("trial:battery"), 0);
    BtpCombatUnit *u = &s->combat.unit[gun];
    /* If a target occupies the crossing, the train waits instead of
       crushing it. Rewind the private test state for the clear case. */
    before = *s;
    s->combat.unit[0].x = 30;
    s->combat.unit[0].y = 28;
    CHECK(btp_living_advance(s, r, 1) && btp_living_advance(s, r, 1));
    CHECK(s->living.stop[0] == 1);
    *s = before;
    /* Scripted targets expose the difference between a locked lane and the
       current emplacement policy. The scripted drill itself runs separately. */
    for (unsigned i = 0; i < s->combat.friends; ++i) {
        s->combat.unit[i].x = (uint8_t)(i == 0 ? 28 : 20);
        s->combat.unit[i].y = (uint8_t)(28 + i * 3);
    }
    for (unsigned n = 1; n <= 3; ++n) {
        CHECK(btp_living_advance(s, r, 1));
        if (n == 2) {
            CHECK(btp_battle_unit_command(s, r, node("trial:blind-eye")) == BTP_TRANSACTION_OK);
            save("blind");
        }
        if (n == 3) {
            s->combat.unit[0].y = 34;
            s->combat.unit[0].x = 18;
            s->combat.unit[1].y = 25;
            s->combat.unit[1].x = 28;
        }
        btp_living_rules(a, s, a->maps, &map);
        CHECK(btp_battle_actor_plan(s, r, &map, gun));
        unsigned chosen = s->combat.enemy_orders[gun - 1][0], index = btp_combat_target(&s->combat, chosen);
        CHECK(index < s->combat.friends);
        BtpCombatUnit *target = &s->combat.unit[index];
        int open = btp_combat_scene_los(r, s, &map, u->x, u->y, 28, 28) > 0;
        int visible = btp_combat_scene_los(r, s, &map, u->x, u->y, target->x, target->y) > 0;
        BtpAiPlan ai;
        CHECK(btp_combat_ai_plan(s, r, &map, 0, &ai));
        BtpCombatUnit copy = *u, victim = *target;
        uint8_t seed[] = {13, 48, 77};
        BtpShot shot = {0};
        if (visible)
            shot = btp_combat_attack_profile(&copy, &victim, &r->combat, 0, -1, 0, 2, 0, NULL, seed,
                                             &r->combat_profile);
        printf("lane %u stop=%u eye=%s open=%d gun=%u,%u visible=%d sample-hit=%u damage=%u AI=%u,%u "
               "manual=hold\n",
               n, s->living.stop[0], btp_tactical_status(s->progress.units[1]), open, target->x, target->y,
               visible, shot.hit, shot.damage, ai.x, ai.y);
        CHECK(open == (n != 2) && visible == open);
        CHECK(shot.damage == (n == 2 ? 0 : 5));
        CHECK(index == (unsigned)(n == 3));
    }
    save("retargeted");
}

/* Replay the two actual policies separately from the controlled lane test.
   Record orders after they commit and impacts when a shot spends its turn. */
static void observe_fire(const char *route)
{
    char file[192];
    snprintf(file, sizeof file, "../verification/case-%s/from-checkpoint/replay.actions", route);
    FILE *stream = fopen(file, "r");
    CHECK(stream);
    resume("lane");
    char input[48];
    unsigned gun = slot(group("trial:battery"), 0), last = 0, shots = 0;
    while (fscanf(stream, "%47s", input) == 1) {
        BtpAction action;
        CHECK(btp_action_parse(input, &action));
        before = *s;
        btp_game_tick(s, r, action);
        BtpCombatState *c = &s->combat;
        if (!s->battle_mission.active || !c->round) continue;
        if (last != c->round) {
            unsigned pilot = 0;
            BtpCombatUnit *u = &c->unit[pilot];
            btp_combat_map(r, s, &map);
            int clear = btp_combat_scene_los(r, s, &map, 50, 28, u->x, u->y);
            printf("%s round=%u stop=%u eye=%s pilot=%u,%u los=%d\n", route, c->round, s->living.stop[0],
                   btp_tactical_status(s->progress.units[1]), u->x, u->y, clear);
            last = c->round;
        }
        unsigned aim = c->enemy_orders[gun - 1][0];
        if (aim != 255 && aim != before.combat.enemy_orders[gun - 1][0]) printf("  battery order=%u\n", aim);
        if (before.progress.units[1] != s->progress.units[1])
            printf("  observer now %s\n", btp_tactical_status(s->progress.units[1]));
        for (unsigned i = 0; i < c->count; ++i) {
            unsigned mask = i ? c->enemy_fired[i - 1] : c->fired;
            unsigned prior = i ? before.combat.enemy_fired[i - 1] : before.combat.fired;
            if (!(mask & ~prior)) continue;
            ++shots;
            /* Several actors can fire on the same tick. The shared last
               shot only describes the final one. Pair the queued effects
               with the actual actor to record the right impact. */
            unsigned effect = 0;
            while (effect < s->effects.count && s->effects.shots[effect].actor != i) ++effect;
            CHECK(effect < s->effects.count);
            BtpCombatEffect *impact = &s->effects.shots[effect];
            CHECK(impact->target < c->count);
            printf("  shot=%u weapon=%u target=%u at=%u,%u hit=%u dead=%u\n", c->ids[i], impact->weapon,
                   c->ids[impact->target], impact->tx, impact->ty, impact->hit, impact->dead);
        }
    }
    CHECK(!ferror(stream));
    fclose(stream);
    CHECK(!s->battle_mission.active && last == 5 && shots);
    CHECK(shots == (!strcmp(route, "manual") ? 4u : 2u));
    CHECK(s->event.node == (unsigned)(node("trial:orders") - a->nodes));
    printf("%s fired=%u\n", route, shots);
}

static void force_withdrawal(void)
{
    /* Shorten the drill's timer. Let the normal result path transfer the
       condition, clear combat and restore the desk before re-entering. */
    s->battle_mission.outcome = 3;
    for (unsigned i = 0; i < 500 && s->battle_mission.active; ++i) btp_game_tick(s, r, BTP_ACCEPT);
    CHECK(!s->battle_mission.active);
    CHECK(s->event.node == (unsigned)(node("trial:out") - a->nodes));
    btp_game_tick(s, r, BTP_ACCEPT);
    CHECK(s->event.node == (unsigned)(node("trial:orders") - a->nodes));
}
static void gallery(void)
{
    resume("service");
    unsigned g = group("trial:pair"), lift = group("trial:lift");
    BtpCombatUnit *block = &s->combat.unit[0];
    BtpCombatUnit old = *block;
    block->x = 54;
    block->y = 29;
    save("blocked");
    before = *s;
    CHECK(!btp_battle_reinforce(s, r, g, 0) && !memcmp(s, &before, sizeof before));
    *block = old;
    save("free");
    CHECK(btp_battle_reinforce(s, r, g, 0));
    save("issued");
    CHECK(s->living.stock[g] == 2);
    before = *s;
    CHECK(!btp_battle_reinforce(s, r, g, 0) && !memcmp(s, &before, sizeof before));
    CHECK(btp_battle_reinforce(s, r, lift, 0));
    save("lift-one");
    CHECK(s->living.stock[lift] == 1);
    unsigned first = slot(g, 0), second = slot(g, 1);
    BtpCombatUnit *survivor = &s->combat.unit[second];
    uint8_t armor = survivor->record[17], rounds = survivor->record[39];
    CHECK(armor && rounds && rounds < 255);
    survivor->record[17]--;
    survivor->record[39]--;
    survivor->x = 52;
    save("damaged");
    s->combat.unit[first].record[0] = 255;
    btp_battle_observe(s, a);
    CHECK(btp_battle_group_value(s, a, g, BTP_CONDITION_GROUP_DESTROYED) == 1);
    save("one-down");
    printf("pair first=%u second=%u stock=%u killed=1 survivor=%u,%u hull=%u ammo=%u\n", s->combat.ids[first],
           s->combat.ids[second], s->living.stock[g], survivor->x, survivor->y, survivor->record[17],
           survivor->record[39]);
    force_withdrawal();
    save("pair-left");
    CHECK(s->living.changed[0] && btp_living_stand(a, s, a->maps, 40, 28, 1));
    CHECK(btp_living_tile(a, s, a->maps, 20, 14)->color == 7);
    for (unsigned i = 0; i < 3; ++i) btp_game_tick(s, r, BTP_DOWN);
    btp_game_tick(s, r, BTP_ACCEPT);
    btp_game_tick(s, r, BTP_IDLE);
    CHECK(s->battle_mission.active && s->living.stock[g] == 2);
    CHECK(!btp_battle_group_value(s, a, g, BTP_CONDITION_GROUP_ALIVE));
    save("pair-gone");
    CHECK(btp_battle_reinforce(s, r, g, 0));
    save("fresh");
    CHECK(s->living.stock[g] == 0 && survivor->record[17] == armor && survivor->record[39] == rounds);
    CHECK(!btp_battle_group_value(s, a, g, BTP_CONDITION_GROUP_DESTROYED));
    printf("reissue stock=0 killed=0 reused=%u,%u position=%u,%u hull=%u ammo=%u\n", s->combat.ids[first],
           s->combat.ids[second], survivor->x, survivor->y, armor, rounds);
}
static void service(void)
{
    resume("service");
    /* The highest provisional purchase price belongs to zero-based bay 2. Damage
       it before requesting service. An invalid name must not heal the bay,
       charge the pilot, take control or prevent the machine from firing. */
    BtpCombatUnit *owned = &s->combat.unit[2];
    CHECK(owned->record[17]);
    --owned->record[17];
    CHECK(btp_combat_weapon(owned, 0) < 33);
    save("owned-damage");
    BtpEventNode order = *node("trial:mend");
    unsigned guest = order.argument, bay = slot(group("trial:bay"), 0);
    /* Party bay IDs have no namespace in tactical_unit. Never substitute
       pilot 0 for actor 0. Reject the first unrepresentable reference. */
    order.argument = a->tactical_count;
    before = *s;
    CHECK(btp_battle_unit_command(s, r, &order) == BTP_TRANSACTION_FAILED &&
          !memcmp(&before, s, sizeof before));
    order = *node("trial:mend");
    CHECK(btp_battle_unit_command(s, r, &order) == BTP_TRANSACTION_OK);
    save("repair-start");
    CHECK(s->progress.repair[guest] == 2);
    btp_battle_repair_round(s, r);
    save("one-left");
    BtpCombatUnit old = s->combat.unit[0];
    s->combat.unit[0].x = 24;
    s->combat.unit[0].y = 20;
    save("bay-blocked");
    before = *s;
    btp_battle_repair_round(s, r);
    CHECK(s->progress.repair[guest] == 1 && s->combat.unit[bay].record[0] == 255);
    CHECK(!memcmp(&before, s, sizeof before));
    force_withdrawal();
    save("bay-left");
    CHECK(s->progress.repair[guest] == 1);
    CHECK(btp_party_mech(s, 2)[17] + 1 == btp_party_mech(s, 2)[86]);
    *s = before;
    s->combat.unit[0] = old;
    save("bay-free");
    btp_battle_repair_round(s, r);
    save("returned");
    CHECK(!s->progress.repair[guest] && s->combat.unit[bay].record[0] != 255);
    CHECK(btp_combat_weapon(owned, 0) < 33 && btp_combat_weapon(&s->combat.unit[bay], 0) < 33);
    CHECK(s->credits == 5000 && btp_battle_hostile(s, bay, slot(group("trial:sentry"), 0)));
    printf("guest progress 2 1 blocked=1 withdrawn=1 released=0 credits=%u owned=unsupported\n", s->credits);
}
static void motor_pool(void)
{
    unsigned count = a->party_count;
    uint16_t fourth = a->mechs[3];
    a->party_count = 8;
    for (unsigned i = 4; i < 8; ++i) {
        a->party[i] = (uint8_t)i;
        a->mechs[i] = 256;
    }
    for (unsigned full = 1;; --full) {
        if (!full) a->mechs[3] = 256;
        start();
        CHECK(btp_party_count(&s->party) == 8);
        for (unsigned i = 0; i < 3 + full; ++i) {
            uint8_t *m = btp_party_mech(s, i);
            CHECK(m[121] == i && m[17] > 0);
            --m[17];
        }
        save(full ? "full" : "vacancy");
        before = *s;
        const BtpEventNode *issue = node("trial:sign"), *settle = node("trial:settle");
        unsigned code = btp_contract_command(s, r, issue);
        if (full) {
            CHECK(code == BTP_TRANSACTION_FAILED && !memcmp(&before, s, sizeof before));
            continue;
        }
        CHECK(code == BTP_TRANSACTION_OK);
        save("on-loan");
        CHECK(s->credits == 4975 && s->progress.loan[0] == 4 && btp_party_mech(s, 3)[121] == 3);
        CHECK(btp_contract_command(s, r, issue) == BTP_TRANSACTION_UNCHANGED);
        /* No fifth bay exists even with another four free pilots. The loan
           must not overwrite any field of the preceding three machines. */
        for (unsigned i = 0; i < 3; ++i)
            CHECK(!memcmp(btp_party_mech(&before, i), btp_party_mech(s, i), 125));
        /* The guest occupies a mission slot outside the four owned bays.
           The loan, all four pilots and the people on foot must return. */
        for (unsigned i = 0; i < 3; ++i) btp_game_tick(s, r, BTP_DOWN);
        btp_game_tick(s, r, BTP_ACCEPT);
        btp_game_tick(s, r, BTP_IDLE);
        CHECK(s->battle_mission.in_hook && s->combat.friends == 8);
        CHECK(btp_battle_unit_command(s, r, node("trial:mend")) == BTP_TRANSACTION_OK);
        save("loan-guest");
        btp_battle_repair_round(s, r);
        btp_battle_repair_round(s, r);
        CHECK(s->progress.units[2] == BTP_UNIT_ACTIVE);
        save("loan-release");
        force_withdrawal();
        save("loan-withdraw");
        CHECK(s->progress.loan[0] == 4 && btp_party_count(&s->party) == 8);
        for (unsigned i = 0; i < 4; ++i) CHECK(btp_party_mech(s, i)[121] == i);
        uint8_t *m = btp_party_mech(s, 3);
        CHECK(m[17]);
        --m[17];
        save("loan-damage");
        before = *s;
        CHECK(btp_contract_command(s, r, settle) == BTP_TRANSACTION_FAILED &&
              !memcmp(s, &before, sizeof before));
        s->event.objectives[0] = BTP_OBJECTIVE_COMPLETE;
        save("receipt");
        CHECK(btp_contract_command(s, r, settle) == BTP_TRANSACTION_OK);
        save("settled");
        unsigned charge = s->progress.damage[0];
        CHECK(charge && s->credits == 5071 - charge && !s->progress.loan[0] &&
              btp_party_mech(s, 3)[0] == 255);
        CHECK(s->party.people[3][12] >= 4 && btp_party_count(&s->party) == 8);
        CHECK(btp_contract_command(s, r, settle) == BTP_TRANSACTION_UNCHANGED);
        printf("8/4 rejected 8/3 loan bay=4 pilot=3 charge=%u credits=%u\n", charge, s->credits);
        break;
    }
    a->mechs[3] = fourth;
    a->party_count = count;
}

static void movement(void)
{
    resume("desk");
    btp_living_rules(a, s, a->maps, &map);
    BtpCombatUnit jumper = {.x = 52, .y = 24};
    memcpy(jumper.record, btp_party_mech(s, 1), 125);
    CHECK(btp_combat_points(&jumper, 2) == 3);
    for (unsigned mode = 0; mode < 4; ++mode) {
        /* Substitute a passable rough lip on the control pass. */
        if (mode == 3)
            for (unsigned k = 24; k < 30; ++k) map.tiles[11 * map.width + k] = 63;
        int8_t steps[12][2];
        btp_combat_plan(&map, 85, &jumper, NULL, 52, 21, mode > 2 ? 2 : mode, 0, steps);
        int x = jumper.x, y = jumper.y;
        for (unsigned i = 0; i < 12 && steps[i][0] != 2; ++i) {
            x += steps[i][0];
            y += steps[i][1];
        }
        printf("shelf mode=%u end=%d,%d\n", mode, x, y);
        /* Even an in-range landing across a horizontal wall must divert in
           the CHI path planner. Preserve that legacy observation for WQ03. */
        CHECK((x == 52 && y == 21) == (mode == 3));
    }
}
/* The v5 characterization has frozen saves. The v6 exercise enters the
   same drills by the desk menu and can start on a fresh machine. */
static void enter_drill(unsigned row)
{
    start();
    s->living.changed[0]=1;
    while (row--) btp_game_tick(s,r,BTP_DOWN);
    btp_game_tick(s,r,BTP_ACCEPT);
    btp_game_tick(s,r,BTP_IDLE);
    CHECK(s->battle_mission.active && s->battle_mission.in_hook);
}
static void range_lane(void)
{
    if (a->version>=6) enter_drill(0); else resume("lane");
}
static void range(void)
{
    range_lane();
    btp_living_rules(a, s, a->maps, &map);
    unsigned total = 0, bins = 0;
    const unsigned mounts[] = {8, 5, 4, 6}, supply[] = {0, 58, 18, 56};
    const unsigned heat[] = {20, 12, 15, 28};
    for (unsigned model = 0; model < 4; ++model) {
        BtpCombatUnit actor = {.x = 10, .y = 28};
        memcpy(actor.record, btp_party_mech(s, model), 125);
        const char *name = r->roster.mechs[a->mechs[model]].id;
        unsigned count = btp_combat_weapon_count(&actor), spent = 0, alpha = 0;
        CHECK(count == mounts[model]);
        printf("%s %d/%d/%d\n", name, btp_combat_points(&actor, 0), btp_combat_points(&actor, 1),
               btp_combat_points(&actor, 2));
        for (unsigned i = 0; i < count; ++i) {
            const BtpAuthoredWeapon *w = btp_authored_weapon(r->combat.definitions, actor.record, i);
            CHECK(w);
            uint8_t seed[] = {7, 11, 47};
            unsigned ammo = actor.record[39 + i], shots = ammo == 255 ? 1 : ammo;
            BtpCombatUnit dummy = {.x = (uint8_t)(actor.x + 2 * w->medium_range), .y = 28};
            memcpy(dummy.record, btp_party_mech(s, 2), 125);
            /* Measure near and stand-off fire as well as the full-bin
               medium-range drill. The range function adjusts for target
               size, and the enhanced rules own LRM bands. */
            for (unsigned band = 0; band < 2; ++band) {
                BtpCombatUnit probe = actor, mark = dummy;
                unsigned distance = band ? w->far_range - 2 : 2;
                mark.x = (uint8_t)(actor.x + distance + 2);
                mark.y = (uint8_t)(actor.y + distance / 2);
                if (!band) mark.x = (uint8_t)(actor.x + 2);
                probe.pool = 0;
                BtpCombatUnit dummy_marker = mark;
                BtpAttackQuery aim =
                    btp_combat_query(&probe, &mark, &r->combat, &r->combat_profile, i, -1, 0, 2, 0, NULL);
                uint8_t shot_seed[] = {7, 11, 47};
                BtpShot sample = btp_combat_attack_profile(&probe, &mark, &r->combat, i, -1, 0, 2, 0, NULL,
                                                           shot_seed, &r->combat_profile);
                printf("    aim=%u band=%u valid=%d minimum=%u need=%d hit=%u\n",
                       btp_combat_shot_distance(&probe, &dummy_marker), aim.band, aim.valid, aim.minimum,
                       aim.needed, sample.hit);
                CHECK(aim.valid && sample.needed == aim.needed);
                CHECK(probe.pool == w->heat);
            }
            unsigned hits = 0;
            for (unsigned n = 0; n < shots; ++n) {
                BtpCombatUnit target = dummy;
                actor.pool = 0;
                BtpAttackQuery q =
                    btp_combat_query(&actor, &target, &r->combat, &r->combat_profile, i, -1, 0, 2, 0, NULL);
                CHECK(q.valid && q.heat == w->heat);
                BtpShot result = btp_combat_attack_profile(&actor, &target, &r->combat, i, -1, 0, 2, 0, NULL,
                                                           seed, &r->combat_profile);
                CHECK(result.needed == q.needed && actor.pool == w->heat);
                hits += result.hit != 0;
            }
            printf("  %s range=%u heat=%u hits=%u/%u bin=%u\n", w->label,
                   btp_combat_shot_distance(&actor, &dummy), w->heat, hits, shots, actor.record[39 + i]);
            if (ammo != 255) {
                CHECK(actor.record[39 + i] == 0 && btp_combat_weapon(&actor, i) == 255);
                CHECK(!btp_combat_query(&actor, &dummy, &r->combat, &r->combat_profile, i, -1, 0, 2, 0, NULL)
                           .valid);
                spent += shots;
                ++bins;
            }
            ++total;
            alpha += w->heat;
        }
        CHECK(spent == supply[model]);
        actor.pool = (uint8_t)alpha;
        btp_combat_cool(&actor, -1, 0, 0);
        printf("  spent=%u alpha=%u residual=%u expected sinks=%u\n", spent, alpha, actor.heat, heat[model]);
        CHECK(actor.heat == (alpha > heat[model] ? alpha - heat[model] : 0));
        /* Query a plan with dry bins in an actual encounter. */
        range_lane();
        actor.x = s->combat.unit[model].x;
        actor.y = s->combat.unit[model].y;
        s->combat.unit[model] = actor;
        BtpAiPlan plan;
        CHECK(btp_combat_ai_plan(s, r, &map, model, &plan));
        for (unsigned i = 0; i < count; ++i)
            if (!actor.record[39 + i]) CHECK(plan.orders[i] == 255);
    }
    CHECK(total == 23 && bins == 8);
    printf("mounts=%u bins=%u\n", total, bins);
}
static void parse_load(const char *path)
{
    BtpJson json = {0};
    CHECK(btp_json_load_large(&json, path, error.text));
    printf("%s nodes=%u/%u\n", path, json.count, json.limit);
    btp_json_close(&json);
}

static void check_limits(void)
{
    FILE *file = fopen("../capacity/boundaries/limits.txt", "r");
    CHECK(file);
    char name[64], reason[120], path[160], first[256];
    unsigned count = 0;
    BtpAdventure *small = calloc(1, sizeof *small);
    BtpArt *art = calloc(1, sizeof *art);
    CHECK(small && art);
    while (fscanf(file, "%63s %119[^\r\n]", name, reason) == 2) {
        snprintf(path, sizeof path, "../capacity/boundaries/%s.json", name);
        for (unsigned attempt = 0; attempt < 2; ++attempt) {
            error.text[0] = 0;
            if (!strcmp(name, "art_pixels"))
                CHECK(!btp_art_load(path, art, error.text));
            else
                CHECK(!btp_adventure_load(path, &r->project->definitions, small, error.text));
            CHECK(strstr(error.text, reason));
            if (attempt)
                CHECK(!strcmp(error.text, first));
            else
                strcpy(first, error.text);
        }
        ++count;
        printf("refused %s\n", name);
    }
    CHECK(count == 20);
    free(art);
    free(small);
    fclose(file);
    error.text[0] = 0;
}

static void capacity(BtpContent *content, const BtpOriginalContentPaths *paths)
{
    const char *negative[] = {"events", "combat_groups", "combat_hooks", "tactical_units", "projected"};
    parse_load("../capacity/projected/adventure.json");
    parse_load("../capacity/bounded/adventure.json");
    parse_load("../capacity/bounded/graphics.json");
    CHECK(btp_content_load_project(content, "../capacity/bounded", paths, &error));
    r = content->resources;
    a = &r->project->adventure;
    CHECK(a->map_count == 544 && a->explore_cells == 33280 && r->project->graphics.used == 891904);
    CHECK(a->group_count == 16 && a->hook_count == 32 && a->tactical_count == 32 && a->node_count == 1024);
    start();
    CHECK(s->credits == 5007 && (s->event.done[127] & 128u));
    CHECK(s->battle_mission.active && s->battle_mission.pending[31]);
    save("pending-high");
    btp_game_tick(s, r, BTP_IDLE);
    CHECK(s->battle_mission.in_hook && (s->battle_mission.fired[0] & UINT32_C(0x80000000)));
    CHECK((s->battle_mission.deployed & 32768u) && s->progress.units[31] == BTP_UNIT_ACTIVE);
    CHECK(btp_living_advance(s, r, 1));
    save("high-hook");
    CHECK(s->credits == 5007 && (s->event.done[127] & 128u));
    CHECK((s->battle_mission.fired[0] & UINT32_C(0x80000000)) && (s->battle_mission.deployed & 32768u));
    CHECK(s->progress.units[31] == BTP_UNIT_ACTIVE && s->living.minutes == 1 && !s->living.fired[0]);
    printf("compiled scenes=%u discovery=%u art=%u high event=1023 group=15 hook=31 actor=31\n", a->map_count,
           a->explore_cells, r->project->graphics.used);
    for (unsigned i = 0; i < sizeof negative / sizeof *negative; ++i) {
        char directory[96], first[256];
        snprintf(directory, sizeof directory, "../capacity/%s", negative[i]);
        for (unsigned attempt = 0; attempt < 2; ++attempt) {
            error.text[0] = 0;
            CHECK(!btp_content_load_project(content, directory, paths, &error));
            CHECK(content->resources == r && strstr(error.text, "too many definitions"));
            if (attempt)
                CHECK(!strcmp(first, error.text));
            else
                strcpy(first, error.text);
        }
        printf("refused %s\n", negative[i]);
    }
    error.text[0] = 0;
    save("after-refusals");
}

/* Run each boundary with real deployed IDs. Write while the hook is pending,
   then while it is suspended with a due but undispatched planet event. */
static void fleet_exchange(void)
{
    unsigned initial_party=a->party_count;
    BtpContract initial_contract=a->contracts[0];
    a->party_count=8;
    for (unsigned i=4;i<8;++i) { a->party[i]=(uint8_t)i;a->mechs[i]=256; }
    a->contracts[0].issue_panel=1;
    a->contracts[0].issue_loss=1;
    a->contracts[0].point_fee=7;
    start();
    CHECK(btp_party_count(&s->party)==8);
    uint8_t *fourth=btp_party_mech(s,3),original[125];
    --fourth[17];
    for (unsigned i=39;i<49;++i) if (fourth[i] && fourth[i]<255) { --fourth[i];break; }
    for (unsigned i=51;i<86;++i) if (fourth[i]) { fourth[i]|=128;break; }
    memcpy(original,fourth,sizeof original);
    const BtpEventNode *issue=node("trial:sign"),*settle=node("trial:settle");
    before=*s;
    CHECK(btp_contract_command(s,r,issue)==BTP_TRANSACTION_FAILED && !memcmp(s,&before,sizeof before));
    CHECK(btp_hangar_exchange(s,r,3,7));
    save("stored");
    CHECK(s->fleet.storage[7].record[121]==3 && fourth[0]==255 && s->party.people[3][12]==8);
    CHECK(btp_contract_command(s,r,issue)==BTP_TRANSACTION_OK);
    save("borrowed");
    before=*s;
    CHECK(!btp_hangar_exchange(s,r,3,7) && !memcmp(s,&before,sizeof before));
    CHECK(!btp_progress_value(s,r,BTP_CONDITION_LOAN_CHARGE,0));
    /* Repair the issue flaw and damage a different panel. Credit stays
       attached to the correct panel and a recovered machine stays damaged. */
    ++fourth[18]; --fourth[17];
    CHECK(btp_progress_value(s,r,BTP_CONDITION_LOAN_CHARGE,0)==7);
    save("separate-panels");
    s->event.objectives[0]=BTP_OBJECTIVE_COMPLETE;
    CHECK(btp_contract_command(s,r,settle)==BTP_TRANSACTION_OK && s->credits==5064);
    ++s->x_half;
    before=*s;
    CHECK(!btp_hangar_exchange(s,r,3,7) && !memcmp(s,&before,sizeof before));
    --s->x_half;
    CHECK(btp_hangar_exchange(s,r,3,7) && !memcmp(fourth,original,sizeof original));
    CHECK(btp_party_count(&s->party)==8 && s->party.people[3][12]==3);
    save("restored");
    for (unsigned i=0;i<BTP_STORAGE_RACKS;++i) {
        if (!btp_broker_owned(s,3)) {
            memcpy(fourth,original,125);fourth[121]=fourth[122]=255;s->party.mech_types[3]=fourth[0];
        }
        CHECK(btp_hangar_exchange(s,r,3,i));
    }
    save("racks-full");
    CHECK(btp_hangar_exchange(s,r,0,0) && s->fleet.storage[0].map && btp_broker_owned(s,0));
    save("exchange-full");
    a->party_count=initial_party;
    a->contracts[0]=initial_contract;
    printf("Eight crew, four bays, eight racks; loan custody, damage and assignment restored.\n");
}

static void persistent_pair(void)
{
    start();
    s->living.changed[0]=1;
    unsigned g=group("trial:pair");
    for (unsigned i=0;i<3;++i) btp_game_tick(s,r,BTP_DOWN);
    btp_game_tick(s,r,BTP_ACCEPT);btp_game_tick(s,r,BTP_IDLE);
    CHECK(s->battle_mission.active && s->living.stock[g]==4);
    save("ready");
    CHECK(btp_battle_reinforce(s,r,g,0));
    unsigned first=slot(g,0),second=slot(g,1);
    BtpCombatUnit *survivor=&s->combat.unit[second];
    --survivor->record[17];--survivor->record[39];survivor->x=52;
    unsigned hull=survivor->record[17],ammo=survivor->record[39];
    s->combat.unit[first].record[0]=255;btp_battle_observe(s,a);btp_battle_observe(s,a);
    CHECK(s->fleet.kills[g]==1);
    save("loss");force_withdrawal();save("left");
    for (unsigned i=0;i<3;++i) btp_game_tick(s,r,BTP_DOWN);
    btp_game_tick(s,r,BTP_ACCEPT);btp_game_tick(s,r,BTP_IDLE);
    CHECK(s->living.stock[g]==2 && s->fleet.kills[g]==1 && survivor->x==52 && survivor->y==29);
    CHECK(survivor->record[17]==hull && survivor->record[39]==ammo);
    before=*s;
    CHECK(!btp_battle_reinforce(s,r,g,0) && !memcmp(&before,s,sizeof before));
    save("survivor");
    survivor->record[0]=255;btp_battle_observe(s,a);
    CHECK(s->fleet.kills[g]==2);save("lost-pair");
    s->battle_mission.stage=1;s->battle_mission.in_hook=1;
    CHECK(btp_battle_reinforce(s,r,g,0) && s->living.stock[g]==0 && s->fleet.kills[g]==2);
    CHECK(survivor->x==54 && survivor->record[17]==hull+1 && survivor->record[39]==ammo+1);
    CHECK(!btp_battle_group_value(s,a,g,BTP_CONDITION_GROUP_DESTROYED));
    save("second-generation");
}

static void aimed_lane(void)
{
    enter_drill(0);
    unsigned gun=slot(group("trial:battery"),0);
    for (unsigned i=0;i<s->combat.friends;++i) {
        s->combat.unit[i].x=(uint8_t)(i ? 20 : 28);
        s->combat.unit[i].y=(uint8_t)(28+i*3);
    }
    unsigned observer=slot(group("trial:battery"),1);
    s->combat.unit[observer].x=34;s->combat.unit[observer].y=27;
    BtpShotLane line;
    unsigned x=0,y=0;
    btp_living_rules(a,s,a->maps,&map);
    CHECK(btp_battle_actor_plan(s,r,&map,gun));
    CHECK(btp_battle_lane(s,a,&map,gun,&line) && line.count && line.x[line.count-1]==28);
    CHECK(btp_battle_intercept(s,&line,gun,&x,&y)==0);
    CHECK(btp_battle_unit_command(s,r,node("trial:blind-eye"))==BTP_TRANSACTION_OK);
    s->combat.unit[0].x=18;s->combat.unit[0].y=34;
    CHECK(btp_battle_actor_plan(s,r,&map,gun));
    CHECK(btp_battle_lane(s,a,&map,gun,&line) && btp_battle_intercept(s,&line,gun,&x,&y)==BTP_COMBAT_UNITS);
    CHECK(x==28 && y==28);
    save("empty-lane");
    s->combat.unit[1].x=40;s->combat.unit[1].y=28;
    CHECK(btp_battle_intercept(s,&line,gun,&x,&y)==1);
    s->combat.unit[1].y=31;
    CHECK(btp_living_advance(s,r,1) && btp_living_advance(s,r,1));
    btp_living_rules(a,s,a->maps,&map);
    CHECK(btp_battle_lane(s,a,&map,gun,&line) && line.x[line.count-1]>28);
    save("blocked-lane");
    CHECK(btp_living_advance(s,r,1));
    btp_living_rules(a,s,a->maps,&map);
    CHECK(btp_battle_lane(s,a,&map,gun,&line) && line.x[line.count-1]==28);
    printf("Observer, retained aim, empty lane, interception and moving obstruction passed.\n");
}

/* Replay the ordinary battle-menu inputs until the observer's fixed ground
   order actually fires. Exercise a pending projectile after loading its save. */
static void live_lane(void)
{
    aimed_lane();
    unsigned gun=slot(group("trial:battery"),0);
    FILE *keys=fopen("../../range-routes/case-manual/from-checkpoint/replay.actions","r");
    CHECK(keys);
    char input[48];
    int found=0;
    while (!found && fscanf(keys,"%47s",input)==1) {
        BtpAction action;CHECK(btp_action_parse(input,&action));
        btp_game_tick(s,r,action);
        for (unsigned j=0;j<s->effects.count;++j) {
            const BtpCombatEffect *e=&s->effects.shots[j];
            if (e->actor!=gun || e->target!=gun || e->hit) continue;
            CHECK(e->ty==28 && e->tx>=28 && e->tx<50 && s->combat.unit[gun].record[0]!=255);
            save("shot-in-flight");
            before=*s;
            btp_game_tick(s,r,BTP_IDLE);
            loaded=*s;*s=before;
            btp_game_tick(s,r,BTP_IDLE);
            CHECK(!memcmp(s,&loaded,sizeof loaded));
            found=1;break;
        }
    }
    fclose(keys);CHECK(found);
}
static void owned_service(void)
{
    enter_drill(3);
    const BtpEventNode *job=node("trial:service-owned");
    unsigned bay=2,enemy=slot(group("trial:sentry"),0);
    BtpCombatUnit *machine=&s->combat.unit[bay];
    uint8_t expected[125];
    CHECK(btp_battle_service(s,r,job)==BTP_TRANSACTION_FAILED);
    --machine->record[17];
    --machine->record[39];
    memcpy(expected,machine->record,125);
    btp_restore_chassis(expected);
    CHECK(btp_battle_service(s,r,job)==BTP_TRANSACTION_OK && s->credits==4950 && s->fleet.service_bay==3);
    CHECK(!btp_battle_hostile(s,bay,enemy) && !btp_battle_hostile(s,enemy,bay));
    before=*s;
    CHECK(btp_battle_service(s,r,job)==BTP_TRANSACTION_UNCHANGED && !memcmp(&before,s,sizeof before));
    btp_battle_repair_round(s,r);
    s->combat.unit[0].x=(uint8_t)job->x;s->combat.unit[0].y=(uint8_t)job->y;
    btp_battle_repair_round(s,r);
    CHECK(s->fleet.service_left==1 && s->credits==4950);
    save("shop-exit-blocked");
    force_withdrawal();save("shop-pending");
    CHECK(s->fleet.service_bay==3 && !btp_hangar_exchange(s,r,bay,0));
    for (unsigned i=0;i<3;++i) btp_game_tick(s,r,BTP_DOWN);
    btp_game_tick(s,r,BTP_ACCEPT);btp_game_tick(s,r,BTP_IDLE);
    CHECK(s->battle_mission.active && s->fleet.service_left==1);
    btp_battle_repair_round(s,r);
    CHECK(!s->fleet.service_bay && s->credits==4950 && machine->x==job->x && machine->y==job->y);
    CHECK(!memcmp(expected,machine->record,125) && btp_battle_hostile(s,bay,enemy));
    save("shop-released");
}

static void advanced_units(void)
{
    enter_drill(0);
    unsigned advanced=0,exploded=0,doubles=0;
    for (unsigned i=0;i<4;++i) {
        BtpCombatUnit copy=s->combat.unit[i];
        for (unsigned m=0;m<btp_combat_weapon_count(&copy);++m) {
            const BtpAuthoredWeapon *w=btp_authored_weapon(r->combat.definitions,copy.record,m);
            if (!w || w->behavior<BTP_GAUSS) continue;
            advanced|=1u<<(w->behavior-BTP_GAUSS);
            BtpCombatUnit mark=copy;
            mark.infantry=1;copy.x=mark.x=12;copy.y=mark.y=12;
            for (unsigned distance=1;distance<=w->far_range+1u;++distance) {
                mark.x=(uint8_t)(12+distance);
                unsigned actual=btp_combat_shot_distance(&copy,&mark),minimum;
                unsigned band=btp_combat_mount_range(&r->combat,&r->combat_profile,&copy,&mark,m,&minimum);
                CHECK(band==(unsigned)(actual>w->near_range)+(actual>w->medium_range)+(actual>w->far_range));
                if (w->behavior==BTP_GAUSS) CHECK(minimum==(actual<=3 ? 2u : actual<=6 ? 1u : 0u));
                else CHECK(!minimum);
            }
            if (w->behavior==BTP_MEDIUM_PULSE) {
                BtpAuthoredWeapon *definition=&r->project->definitions.weapons[w-r->combat.definitions->weapons];
                mark.x=copy.x+3;mark.y=copy.y;
                BtpAttackQuery pulse=btp_combat_query(&copy,&mark,&r->combat,&r->combat_profile,m,-1,0,2,0,NULL);
                definition->behavior=1;  /* Control for the same damage, heat, range and pilot. */
                BtpAttackQuery plain=btp_combat_query(&copy,&mark,&r->combat,&r->combat_profile,m,-1,0,2,0,NULL);
                definition->behavior=BTP_MEDIUM_PULSE;
                CHECK(pulse.valid && plain.valid && pulse.needed+2==plain.needed);
            }
            if (w->behavior==BTP_GAUSS && !exploded) {
                unsigned loc=r->combat.definitions->mount_location[copy.record[123]][m];
                for (unsigned trial=1;trial<240 && !exploded;++trial) {
                    BtpCombatUnit hit=copy;
                    uint8_t seed[]={(uint8_t)trial,27,63};
                    btp_combat_critical(&hit,&r->combat,28+loc,seed);
                    if (btp_combat_weapon_type(&hit,m)&128u) {
                        int loss=0;
                        for (unsigned n=28;n<36;++n) loss+=copy.record[n]-hit.record[n];
                        if (loss==20) exploded=1;
                    }
                }
            }
        }
        for (unsigned k=51;k<86;++k) if (copy.record[k]==35) {
            BtpCombatUnit hit=copy;
            hit.record[k]|=128;hit.pool=30;btp_combat_cool(&hit,-1,0,0);
            CHECK(hit.heat==4);
            btp_restore_chassis(hit.record);
            hit.heat=0;hit.pool=30;btp_combat_cool(&hit,-1,0,0);
            CHECK(hit.heat==2);
            ++doubles;
        }
    }
    printf("Advanced families=%u rifle critical=%u external double sinks=%u\n",advanced,exploded,doubles);
    CHECK(advanced==7 && exploded && doubles==3);
    start();
    uint8_t *nightstar=btp_party_mech(s,3);
    unsigned paid=s->credits,bin=0;
    while (bin<10 && nightstar[39+bin]==255) ++bin;
    CHECK(bin<10 && nightstar[39+bin]>0);
    --nightstar[39+bin];
    BtpEventNode reload={.op=BTP_EVENT_REARM,.value=3,.argument=4};
    CHECK(btp_authored_service(s,r,&reload)==BTP_TRANSACTION_OK);
    CHECK(nightstar[39+bin]==nightstar[107+bin] && s->credits==paid-3);
    CHECK(btp_authored_service(s,r,&reload)==BTP_TRANSACTION_UNCHANGED && s->credits==paid-3);
    save("advanced-rearm");
    printf("Three advanced weapon families and three individually repairable double sinks passed.\n");
}
static void field_equipment(void)
{
    const char *const names[]={"wq:get-medkit","wq:get-surgery","wq:issue-mapper"};
    start();s->credits=450;
    for (unsigned i=0;i<3;++i) {
        const BtpEventNode *event=node(names[i]);
        btp_events_jump(s,(unsigned)(event-a->nodes));btp_events_continue(s,r);
        CHECK(s->credits==(i ? 0u : 375u));
    }
    CHECK(s->party.medical_kit && s->party.advanced_kit && s->story_flags[49]);
    save("field-equipment");
    /* A controlled field injury compares precisely which healing table the
       real party picks, starting the expected roll from the same die state. */
    for (unsigned advanced=0;advanced<=1;++advanced) {
        unsigned skill=advanced ? 3u : 2u;
        s->party.people[0][10]=(uint8_t)skill;s->party.people[0][15]=5;s->story_flags[41]=0;
        uint8_t expected[17],rng[3];
        memcpy(expected,s->party.people[0],17);memcpy(rng,s->npc.rng,3);
        btp_heal_character(expected,r->combat.medical[skill][advanced ? 2 : 1],rng);
        CHECK(btp_party_heal(s,r,0)>0 && s->party.people[0][15]==expected[15]);
    }
    start();
    CHECK(btp_events_preview(s,r,"wq:dry-creek",40,92));
    const BtpScene *yard=btp_scene(r,s);
    unsigned scars=0;
    for (unsigned i=0;i<a->change_count;++i) {
        BtpTerrainChange *scar=&a->changes[i];
        if (strncmp(scar->id,"wq:shed-scar-",13)) continue;
        ++scars;
        int x=(int)(scar->area.x-yard->origin_x),y=(int)(scar->area.y-yard->origin_y);
        const BtpSceneTile *old=btp_living_tile(a,s,yard,x,y);
        CHECK(old && old!=&a->tiles[scar->tile] && !s->living.changed[i]);
        BtpEventNode strike={.op=BTP_EVENT_TERRAIN,.argument=i,.value=1};
        CHECK(btp_living_edit(s,r,&strike));
        CHECK(btp_living_tile(a,s,yard,x,y)==&a->tiles[scar->tile]);
    }
    CHECK(scars==3);
    save("shed-damage");
    start();
    CHECK(btp_events_preview(s,r,"wq:post-yard",20,35) && a->worlds[1].wading_tiles==2);
    s->menu.steps=4;
    for (unsigned n=0;n<10 && s->mode==BTP_EXPLORE;++n) btp_game_tick(s,r,BTP_DOWN);
    CHECK(s->blocked==BTP_WATER && s->mode==BTP_ACTIONS && s->menu.notice==5);
    save("leden-water");
    puts("Both kit tiers, Mapper, local damage and Leden deep water survived their checks.");
}

static void shoreline(void)
{
    start();
    CHECK(a->worlds[0].wading_tiles==2);
    CHECK(btp_events_preview(s,r,"wq:dry-creek",20,35));
    s->menu.steps=4;
    for (unsigned i=0;i<10 && s->mode==BTP_EXPLORE;++i) btp_game_tick(s,r,BTP_DOWN);
    CHECK(s->blocked==BTP_WATER && s->mode==BTP_ACTIONS && s->menu.notice==5);
    unsigned x=s->x_half,y=s->y_half;
    const BtpScene *scene=btp_scene(r,s);
    int tx=(int)((x+1u)/2),ty=(int)(y/2);
    CHECK(btp_living_tile(a,s,scene,tx,ty)->terrain==2 && !btp_living_deep(a,s,scene,tx,ty));
    CHECK(btp_party_block(s,r,s->campaign.world_x,s->campaign.world_y+1)==BTP_WATER);
    save("water-warning");
    btp_game_tick(s,r,BTP_ACCEPT);CHECK(s->mode==BTP_EXPLORE);
    btp_game_tick(s,r,BTP_UP);CHECK(s->x_half==x && s->y_half==y-4);
    /* A painted island in the sea and a live dry overlay are usable shore.
       Check the same physical footprint in tactical rules and route planning. */
    int wetx=tx,wety=ty+1;
    CHECK(btp_living_deep(a,s,scene,wetx,wety));
    CHECK(!btp_living_stand(a,s,scene,2*wetx,2*wety,0));
    CHECK(!btp_living_stand(a,s,scene,2*wetx,2*wety,1));
    CHECK(btp_living_stand(a,s,scene,2*wetx,2*wety,4));
    btp_living_rules(a,s,scene,&map);
    CHECK(map.authored==2 && btp_map_tile(&map,wetx,wety)==14);
    const BtpSceneTile *t=btp_living_tile(a,s,scene,wetx,wety);
    BtpTerrainChange *change=&a->changes[a->change_count++];
    unsigned tile=0;while (tile<a->tile_count && a->tiles[tile].terrain!=0) ++tile;
    CHECK(tile<a->tile_count && t->terrain==2);
    change->area=(BtpArea){.world=scene->world,.x=scene->origin_x+(unsigned)wetx,.y=scene->origin_y+(unsigned)wety,.width=1,.height=1};
    change->tile=tile;s->living.changed[a->change_count-1]=1;
    CHECK(!btp_living_deep(a,s,scene,wetx,wety) && btp_living_stand(a,s,scene,2*wetx,2*wety,0));
    CHECK(!btp_living_deep(a,s,scene,wetx,wety+1));
    --a->change_count;
    /* A constructed shore at a sector seam proves neighbouring water sees
       a dry city tile, even when planning from the other sector origin. */
    unsigned water=(unsigned)(t-a->tiles);
    int west=btp_adventure_world_at(a,scene->world,63,22);
    int east=btp_adventure_world_at(a,scene->world,64,22);
    CHECK(west>=0 && east>=0 && west!=east);
    for (int wx=59;wx<=69;++wx) for (int wy=19;wy<=25;++wy) {
        BtpScene *sector=&a->maps[wx<64 ? west : east];
        sector->cells[(wy-(int)sector->origin_y)*64+wx-(int)sector->origin_x]=(uint16_t)(wx<=63 ? tile : water);
    }
    const BtpScene *other=&a->maps[east];
    CHECK(!btp_living_deep(a,s,other,1,22) && btp_living_deep(a,s,other,2,22));
    CHECK(btp_living_ground(a,s,other,1,22,0)==BTP_CLEAR);
    CHECK(btp_living_ground(a,s,other,1,22,1)==BTP_WATER);
    CHECK(btp_living_ground(a,s,other,1,22,4)==BTP_CLEAR);
    CHECK(btp_living_ground(a,s,other,0,22,2)==BTP_WALL && btp_living_ground(a,s,other,0,22,3)==BTP_WALL);
    CHECK(btp_events_preview(s,r,"wq:dry-creek",48,44));
    for (unsigned i=0;i<12;++i) {
        CHECK(btp_party_can_stand(s,r,s->campaign.world_x,s->campaign.world_y+1));
        btp_game_tick(s,r,BTP_DOWN);
    }
    CHECK(s->mode==BTP_EXPLORE);
    printf("Depth warning survived reload, four-step retreat, bridge, hovercraft and dry overlay passed.\n");
}

static void extended_capacity(void)
{
    CHECK(a->version == 6 && a->map_count == 544 && a->explore_cells == 33280);
    unsigned event = a->node_count - 1, hook = a->hook_count - 1;
    unsigned team = a->group_count - 1, actor = a->tactical_count - 1;
    start();
    CHECK(s->event.extended && s->credits == 5007 && (s->event.done[event / 8] & (1u << (event % 8))));
    CHECK(s->battle_mission.active && s->battle_mission.pending[hook] == 1);
    CHECK(s->battle_mission.deployed & (UINT64_C(1) << team));
    CHECK(s->progress.units[actor] == BTP_UNIT_ACTIVE);
    save("pending");
    btp_game_tick(s, r, BTP_IDLE);
    CHECK(s->battle_mission.in_hook && (s->battle_mission.fired[hook / 32] & (UINT32_C(1) << (hook % 32))));
    CHECK(!s->battle_mission.pending[hook] && btp_living_advance(s, r, 1));
    save("held");
    CHECK(s->credits == 5007 && s->living.minutes == 1 && !s->living.fired[0]);
    CHECK(s->progress.units[actor] == BTP_UNIT_ACTIVE);
    printf("event %u group %u hook %u actor %u reloaded\n", event, team, hook, actor);
}

int main(int argc, char **argv)
{
    CHECK(argc == 6 || (argc == 7 && (!strcmp(argv[6], "--v6-capacity") || !strcmp(argv[6], "--v6-fleet") || !strcmp(argv[6], "--v6-water"))));
    BtpOriginalContentPaths paths = {argv[1], argv[2], argv[3], argv[4]};
    BtpContent content = {0};
    CHECK(btp_content_load_project(&content, argv[5], &paths, &error));
    r = content.resources;
    a = &r->project->adventure;
    if (argc == 7) {
        if (!strcmp(argv[6], "--v6-capacity")) extended_capacity();
        else if (!strcmp(argv[6], "--v6-water")) {
            shoreline();
            if (a->world_count==2 && !strcmp(a->worlds[1].id,"wq:leden")) field_equipment();
        }
        else { fleet_exchange();persistent_pair();live_lane();owned_service();advanced_units();range(); }
        btp_content_close(&content);
        return 0;
    }
    CHECK(a->party_count == 4 && a->person_count == 8 && a->tactical_count == 6);
    printf("state=%zu adventure=%zu condition=%zu payload=%u max=%u\n", sizeof *s, sizeof *a,
           sizeof(BtpTacticalCondition), BTP_PROGRESS_STATE_BYTES, BTP_MAX_STATE_BYTES);
    observe_fire("manual");
    observe_fire("auto");
    contact();
    gallery();
    service();
    motor_pool();
    movement();
    range();
    check_limits();
    capacity(&content, &paths);
    btp_content_close(&content);
    return 0;
}
