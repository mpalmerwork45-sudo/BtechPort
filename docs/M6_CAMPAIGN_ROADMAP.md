# M6 campaign architecture and production roadmap

**Batches 1–12 reviewed on 2027-01-01.** Runtime 0.7.0 supports
continuous 1,024 × 1,024 worlds, walkable settlements and independent
exploration history. New campaigns can use the CHI presentation and combat
engine with their own story and content. Try [The Last Freight](LIVING_WORLDS.md)
for persistent terrain, scheduled actors and timed travel between planets.
Try [Copper Line](CAMPAIGN_PROGRESS.md) for a paid contract and two convoy routes.
Use [The Night Shift](DISTRICT_RECIPES.md) to generate and review a district.
Use [visual inspection](VISUAL_INSPECTION.md) to compare the district with
checkpoint captures from the player.
Use [campaign routes and Narrative](CAMPAIGN_ROUTES.md) to change and test a
story branch from a shared saved scene.
Play or edit [The Bell Run](BELL_RUN.md) to try those systems together
across two planets, from Bellwater dispatch to a mine rescue and back.
Start [The Cinder Line](CINDER_LINE.md) for the first chapter of a
proposed six-chapter campaign and its measured production budget.

Use [Campaign rules](CAMPAIGN_RULES.md) to inspect or change a project,
the [CHI style guide](CHI_STYLE_GUIDE.md) to prepare references, and
[verification notes](TESTING.md#m6-batch-1) for evidence and limits. The
[existing authoring guide](AI_AUTHORING_GUIDE.md) covers commands, sources,
the editor and simulation.

## Batch and model handoff

The owner chooses the model outside the application. These are recommended
staffing and reasoning settings. The game, tools and campaign formats have
no dependency on a model or remote service. Repeat this table with updated
status and a proposed next action at every batch handoff.

| Batch | Scope | Recommended model | Effort | Status |
| ---: | --- | --- | --- | --- |
| 1 | M6 architecture and M6.1 CHI authenticity | Astra 6.3 | Max | Complete within the limits below |
| 2 | M6a capacity and M6b world editor | Sol 6.2 | XHigh | Complete |
| 3 | Inspect world editing and terrain visually | Terra 6.1 | XHigh | Complete for the trial |
| 4 | M6c geography and M6d living worlds | Astra 6.3 | Max | Complete for the prototype |
| 5 | M6e reusable RPG systems and tactical prototype | Sol 6.2 | XHigh | Complete for the prototype |
| 6 | M6f AI production tools | Astra 6.3 | Max | Complete for the district trial |
| 7 | M6g visual inspection tools | Terra 6.1 | XHigh | Complete for the inspection trial |
| 8 | M6h automated testing and M6i narrative editor | Sol 6.2 | XHigh | Complete for the route trial |
| 9 | M6j demonstration campaign | Astra 6.3 | Max | Complete for The Bell Run |
| 10 | Visual gameplay acceptance | Terra 6.1 | XHigh | Recorded runs complete, human review open |
| 11 | Independent architecture and compatibility audit | Astra 6.3 | Max | Local audit complete, native Windows and independent sign-off open |
| 12 | Campaign production plan, capacity and first chapter | Astra 6.3 | Max | Dead Weight playable and tested, first-time human review open |

When splitting batches, use the following assignments. Reviews are recommendations.
The automated checks in Batch 1 do not constitute an independent model review.

| Milestone | Implementation | Suggested review |
| --- | --- | --- |
| M6 | Astra 6.3 Max | Sol 6.2 High |
| M6.1 | Astra 6.3 XHigh | Terra 6.1 XHigh |
| M6a | Sol 6.2 XHigh | Astra 6.3 High |
| M6b | Sol 6.2 XHigh | Terra 6.1 XHigh |
| M6c | Astra 6.3 XHigh | Terra 6.1 High |
| M6d | Astra 6.3 Max | Sol 6.2 XHigh |
| M6e | Sol 6.2 XHigh | Astra 6.3 High |
| M6f | Astra 6.3 Max | Sol 6.2 High |
| M6g | Terra 6.1 XHigh | Astra 6.3 High |
| M6h | Sol 6.2 XHigh | Astra 6.3 XHigh |
| M6i | Sol 6.2 XHigh | Terra 6.1 High |
| M6j | Astra 6.3 Max | Terra 6.1 XHigh |

## Batch 1 decisions

### M6. Preserve four ways to play

| Play path | Authority for the campaign | Compatibility boundary |
| --- | --- | --- |
| Built-in Original | DOS 1.03 data and native CHI handlers | Legacy combat, original stock, existing original slots and supported GAME imports |
| Built-in Updated | Native CHI with packaged additions | Broker, Enhanced start, saved rule choice, existing Updated slots |
| Editable Original or Updated | Private edition-specific import with optional spatial, BLD, service, mission and bridge documents | Edition remains fixed. Each package and content revision owns its saves. |
| Authored game | Adventure graph, bounded Lua and package definitions | May use local CHI presentation or independent art. May opt into new capabilities as they become available. |

**Decision.** Use a separate authored game with its own package ID, modular
sources, authored events and the CHI presentation for a new story. Select
`requires` according to the assets it uses. A separate story can depend on the
player's local DOS installation. Keep projects that require no original data
fully usable. Keep the native BLD interpreter available to both original
editions and their editable imports. Add named game queries and validated
commands where multiple paths need the same rule. Keep DOS offsets and
original mission numbers confined to their existing adapters.

**VERIFIED implementation.** The edition loader, compiled gameplay settings,
new-game initialization, Space menu, save validation, validator, editor,
authoring batch operations and source compilation share the same settings
contract. Native script conditions, authored checks and Lua can query the
party's best skill and kit availability. The [contract](CAMPAIGN_RULES.md)
includes commands, failure cases and save implications.

**Scope boundary.** The existing engine still carries native and authored
state together. Most CHI service routines and named story branches remain
specific to the original campaign. The bounded quest bridge is useful for
extending an import. It is unnecessary for a new game and does not make every
native service callable from any combat hook.

### Where new work belongs

| Concern | Existing implementation and evidence | Boundary for extensions |
| --- | --- | --- |
| Launch, manifest and edition | [Content](../port/data/content.c), [project](../port/data/project.c), [gameplay policy](../port/data/gameplay.c) | Resolve defaults once per loaded package. Apply before start events. Reject unknown or unsupported combinations. |
| Simulation | [Tick dispatch](../port/core/game.c), [authored events](../port/core/events.c), [mission conditions](../port/core/mission_state.c) | Keep rules independent of SDL, Tk, frame rate and wall time. Preserve action and RNG order in released paths. |
| Original story | [BLD](../port/core/script.c), [native actions](../port/core/original_actions.c), [bridge](../port/core/chi_bridge.c) | Preserve caller state, native addressing, menu checkpoints and fallbacks. Use namespaced IDs and typed outcomes for authored work. |
| Party and progression | [Party](../port/core/party.c), [commands](../port/core/commands.c), [Lua](../port/core/lua_events.c) | Use stable identities for persistent actors and machines. Translating a person or asset to a runtime slot belongs at the boundary. |
| Travel | [Native world](../port/core/world.c), [native spatial adapter](../port/data/chi_spatial.c), [authored walking](AUTHORED_WALKING.md) | Keep CHI's seed and joining rules. For authored games, share the composed cell across painting, movement, collision, rendering, AI and discovery. |
| Combat | [Combat](../port/core/combat.c), [mission hooks](../port/core/battle_mission.c), [effects](../port/core/effects.c) | Gate new objectives, reserves and terrain changes by declared campaign features. Preserve existing resolution and presentation order. |
| Art and audio | [Pixels](../port/frontend/pixels.c), [package art](../port/frontend/art.c), [animation](../port/core/animation.c), [sound](../port/core/audio.c) | Keep dimensions, palette roles, event timing and text metrics consistent. A visual variation must not change game state. |
| Save identity | [Save envelopes](../port/data/save.c), [migration](../tools/save_migration.py) | Keep current payloads readable. A new persisted system needs explicit versioning, bounded decoding, round trips and foreign-save rejection. |
| Authoring | [Shared operations](../tools/authoring_service.py), [schemas](../schemas), [source build](CAMPAIGN_SOURCES.md) | GUI and headless operations use the same validated edits. Preserve Undo, revision checks, protection, changed-object reporting and dry runs. |

### M6.1. Establish what the game should feel like

**VERIFIED against the pre-M6 port.** A fixed set of 24 scenes per edition
covers introduction, walking, Space, settings, character inspection, map,
saves, shop entry and stock, training, effects, combat and return. Frame,
save, input and state fingerprints come from commit `5348e28`. Fresh imports
are compared with built-ins and every scene is saved, restored and rendered
again. See the [reference workflow](CHI_STYLE_GUIDE.md). A passing comparison
protects existing behaviour, including any remaining inaccuracies.

**VERIFIED against selected original observations.** The archived comparisons
also exercise the original borders, walking crops, animated frames, indoor
menus, cash, NPCs and training. Older M2 fixture data remains intact. The
verifiers translate its outdoor waits to the evidenced fractional clock.
See [outdoor cadence](M4_PORTABILITY_SWEEP.md), [sprites](M2_SPRITE_EVIDENCE.md),
[animation](M2_RUBBLE_ANIMATION_EVIDENCE.md) and [combat pacing](COMBAT_PACING.md).

**APPROXIMATE or UNKNOWN.** Wall-clock and speaker correspondence to a physical
XT, the artistic quality of new content, and unobserved DOS states remain
open. A palette warning is a request for visual review. The tool cannot judge
silhouette, visual storytelling, reading rhythm or play balance.

## Batch 2. Capacity and world editor

**VERIFIED.** Adventure v4 provides 768 sectors and 57,344 discovery cells
across all worlds and interiors. Two full-size planets and the test workshop
use 512 sectors and 32,784 cells. V1–v3 retain their limits and save identity.
The loader allocates sectors in proportion to world dimensions, composes them
at load and stores discovery independently of terrain. Measurements on the
two-planet fixture support keeping this eager approach. See the
[format and editor workflow](LARGE_WORLDS.md) and [evidence](TESTING.md#m6-batch-2).

**VERIFIED.** The Tk editor created two planets, placed a town across a sector
boundary, moved and undid the placement, made a linked variant and painted
with both brushes. The native preview resolved the masked tile under the
variant and located its own shuttle entrance. Save, reopen, source build
and Play here reached the second planet's last sector. Ordinary route inputs
crossed the settlement edge on both planets, used the interior and saved
and resumed fog, an overhead map and held entrances. The same scenario runs
with the independent sample art and supplied CHI presentation.

**Capacity planning.** A representative two-planet outline with six town
districts, six interiors and twelve operation maps fits the 64 local map
slots. Eight core characters plus twelve named workers, crew or civilians
would require twenty person definitions, above the limit of sixteen.
Six settlements with three service stocks each would require eighteen shop
stocks, above the limit of sixteen. Twenty location triggers and ten
operation zones use thirty of thirty-two regions. Three escorts and a siege
with four groups and eight hooks apiece use all sixteen groups and
thirty-two hooks. These are illustrative planning counts. Batch 4 separates
scheduled scenery and reserve stock from live encounter units. Batch 5
should measure the remaining budgets for persistent people and services.

## Batch 3. Visual inspection of terrain and editing

**VERIFIED.** The [terrain trial](TESTING.md#m6-batch-3) compares 18 editor
views to actual 320×200 CHI-style game frames. A pond crosses a settlement
and a jigsaw edge. The road, tanks, dish, shed and infirmary retain their
positions across intact, damaged and snowbound layouts on two planets.
The trial includes wall collision under a mech's second foot, a sign across
a sector corner, an animated jigsaw, a hidden patch, scrolling to all four
corners, and saving and resuming a panned overhead map. The imported CHI
editor and player agree on the initial Citadel reveal.

**Scope.** A pixel-driven walker reached the unmarked infirmary on the
snowbound layout. A first-time human player's ability to recognise and
remember these landmarks remains open. These are separate test locations.
Batch 4 tests changes at a single location over time.

## Batch 4. Geography and living worlds

**M6c VERIFIED.** Named planet and town regions can depend on a terrain
change. A single resolved surface supplies graphics, the overhead map,
collision, routing, combat rules, deployment and line of sight. The
[freight yard trial](TESTING.md#m6-batch-4) crosses the town boundary
without a prompt, saves inside and outside, cuts the west road, opens the
east wall, reseals it and reopens it from the other side. A timed link
takes the party to another planet and a separate link brings them back.
The change on Aster leaves the same coordinates on Boreal untouched.

**M6d VERIFIED.** The opt-in [clock and schedule](LIVING_WORLDS.md#clock-and-events)
sample actors on both planets when time advances. Eight checkpoint
continuations reproduce the same final saves. The freight train blocks,
clears and blocks a firing lane. The observation post stays disabled and
the lift stays empty across retreat, travel, reload and an eight-hour wait.
The Construction Kit and revisioned authoring API support the new records.

**Scope.** The trial uses 512 sectors, 32,768 discovery cells, 2 local maps,
5 regions, 2 terrain changes, 4 scheduled actors, 2 links, 2 timed events,
23 event nodes, 1 combat group and 2 hooks. A scheduled actor has a
one-tile footprint and a loop of stops. A reserve persists as a count.
The live combat slot limit and the per-battle unit lifecycle remain in place.
The clock scale and the scripted two-round encounter are test design choices.

## Batch 5. Reusable RPG and tactical systems

**VERIFIED.** In Copper Line the player gets a license, pays an entry fee,
borrows a Mallet, completes the escort objective, presents evidence and
returns the loan. Settlement deducts 85 C-bills and a 40 C-bill damage
charge from 1,800 gross pay. Reloads before and after hand-in reproduce the
same receipt, and the second hand-in pays zero. The backup rescue recruits
Ivo for a fee and obtains the manifest after retreat. Tests also exercise
insufficient funds, payoff and unsuccessful deployment.

**VERIFIED.** Four groups use five non-party slots. A 14-unit reserve
provides seven successive waves of two. The northern and southern carriers
reach their waypoints independently. In a separate ambush test, only the
northern carrier delivers and only its relationship reward is posted.
A disabled battery takes three rounds to restore, can be disabled again,
and waits for moving cover to clear the restoration tile. Retreat preserves
remaining stock, repair work, named outcomes and the condition of withdrawn
units. The same gameplay paths can be reloaded between waves or during repair.
[Reproduction and measured checks](TESTING.md#m6-batch-5)

**Scope.** Copper Line has one map, 53 event nodes, one contract, three
named combat units, four groups and six hooks. Save v56 applies to opt-in
v4 games. Contracts use existing objectives, evidence flags and relationship
counters. There are still 12 non-party slots per tactical encounter.
Run a longer siege and economy balance test in the demonstration campaign.

## Batch 6. Production tools

**M6f VERIFIED.** [Switchyard](DISTRICT_RECIPES.md) adds a linked layout
across a sector boundary. Two jobs reuse a formation at different anchors.
One fact gates the second offer. The revisioned API locates a region, its
underlying terrain, nearby markers, source ownership and direct dependencies.
The editor reviews layout, story and generated tests in a single transaction.

**Acceptance.** The headless trial identifies a sealed signal box by stable
door ID. Three alternative positions also fail. The fourth works in the
native player. One reviewed marker move leaves the hand-edited pond intact.
Both routes pass, the editor can undo the repair separately, and replay
from the retained base, recipe and repair reproduces all package bytes.
[Commands, commits and checks](TESTING.md#m6-batch-6)

**Bounds.** The candidate ranking approximates a building frontage.
The generator targets one to eight sequential jobs and a common office.
Late arrivals, unrelated earnings, alternate branches and multi-planet
itineraries need authored scenario setup. No model service runs in the kit.

## Batch 7. Visual inspection tools

**VERIFIED for the trial.** Named checkpoints produce camera and animation
captures, a composed map comparison, movement and terrain overlays, crops,
provenance and links to editable source. The trial finds a damaged join and a
shifted sprite frame. Its oversized dialogue draft is rejected before runtime
and is presented as a labelled layout simulation. Screens remain reviewable;
precise map tracing is limited to authored exploration. See
[usage and limitations](VISUAL_INSPECTION.md) and
[verification](TESTING.md#m6-batch-7).

## Batch 8. Testing and narrative editor

**M6h, verified for the trial.** Seven legal checkpoints partition eight routes
through an extended Copper Line fixture. They cover both rescues, late arrival,
withdrawal and return, exhausted waves, the loss of a named carrier, the ending
and continued play. The selected route runner shares setup saves and reports
the first differing step against uninterrupted play, with exact final save
comparison. Every trial continuation matched. A focused run can stop after the
selected scenes.

**M6i, verified in the Construction Kit.** Narrative connects dialogue,
objectives, schedules, conditions and consequences by stable ID. A writer
changed a rescue branch, played both choices, opened an event and a tile from
failing assertions, used Undo and rebuilt the original trial content.
The [authoring workflow](CAMPAIGN_ROUTES.md) and
[verification record](TESTING.md#m6-batch-8) describe the evidence.

## Batch 9. The Bell Run

**M6j, verified for the demonstration.** The [playable campaign](BELL_RUN.md)
connects four settlements on two continuous worlds. Kel hires a Jenner, earns
a freight payment, travels to Morrow and chooses how to bring six miners out.
The return road leads past familiar tanks to a ruined mill. A Phoenix Hawk
loan, one or two repair racks and a named defender carry those choices into a
repeatable siege. The breach persists. Kel can claim pay and salvage and keep
playing, including another journey to the mine.

The recipe reproduced a clean build. The editor saved a branch change,
reopened it and restored the original with Undo. Seven routes matched through
ordinary SDL inputs, checkpoint comparisons and Windows replay under Wine.
[Checks and limitations](TESTING.md#m6-batch-9) include two incomplete
world searches and the five-seed combat sample. Human recognition of the
landmarks remains open.

## Batch 10. Visual gameplay acceptance

**Verified for the recorded routes.** Two uninterrupted SDL runs reached
payday. Native and double-size inspection found an entrance screen that
obscured the map and a journal that opened on an old job. Both were fixed.
The manual detour recovered from a missed door. Sound events finished
before victory. The [acceptance record](TESTING.md#m6-batch-10) distinguishes
frame and timing checks from outstanding first-time human navigation,
listening and difficulty review. Keep all captures private.

## Batch 11. Architecture and compatibility audit

**VERIFIED locally.** [The audit](M6_COMPATIBILITY_AUDIT.md) covers
clean builds, save and format boundaries, memory, repeatable play, package
ownership and installation. Linux and Windows under Wine passed the route
checks. Native Windows desktop acceptance and a separate reviewer's sign-off
remain open. The [commands and evidence](TESTING.md#m6-batch-11) include
the historical comparison and both archive hashes.

## Batch 12. Production plan, capacity and first chapter

**VERIFIED locally.** [Dead Weight](CINDER_LINE.md) uses two continuous
planets, four settlements, two contracts, 17 people and 12 stock lists.
The [production plan](CINDER_LINE.md#production-plan) budgets 29 people
and 18 inventories. Authored v5 expands both to 32. A generated test fits
the projected definitions together. The other limits remain unchanged.
All nine routes matched across reloads and uninterrupted play. See
[commands and results](TESTING.md#m6-batch-12) for the two-planet return
journeys, changes to the settlements, multiple pilots and combat.
Chapters two through six remain proposals.

## Next campaign

The [Winter Quarters design](WINTER_QUARTERS.md) and
[production plan](WINTER_QUARTERS_PRODUCTION.md) use the M6 tools to
plan a separate adventure. Follow the WQ01–WQ14 sequence for that game.
WQ01 starts with a paid shift in Dry Creek. The Cinder Line review below
remains available as a separate task.

## Optional Cinder Line review

Use **Terra 6.1 XHigh** for Batch 13. Review Dead Weight at native size,
including the lake detour, both freight offices, the two-machine party and
the changed towns. Record a first-time player's unaided trip, where they
lose the route, how manual combat feels and whether they can get back
after withdrawing. Tune the directions and difficulty using that evidence.
Recheck both endings and old saves before adding the fifth settlement.

## Handoff after every batch

Record local commit IDs, exact runnable commands, reproduction inputs, test
counts, differences and unresolved questions. Recheck both reference trees
against entry and historical baselines. Preserve owner edits and saves.
Update this roadmap and repeat the batch/model table in the handoff. Identify
the next measurable result and any evidence still labelled INFERRED,
APPROXIMATE or UNKNOWN.
