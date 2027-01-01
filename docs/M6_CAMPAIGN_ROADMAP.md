# M6 campaign architecture and production roadmap

**Batch 1 delivered on 2027-01-01.** The runtime reports 0.3.0. New campaigns
can share the CHI presentation and combat engine while owning their story,
worlds and rules. The target for subsequent batches is two continuous planets
at least 1,024 by 1,024 tiles each, towns on the same walkable surface, and
persistent consequences that survive a return trip.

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
| 2 | M6a capacity and M6b world editor | Sol 6.2 | XHigh | Next |
| 3 | Inspect world editing and terrain visually | Terra 6.1 | XHigh | Planned |
| 4 | M6c geography and M6d living worlds | Astra 6.3 | Max | Planned |
| 5 | M6e reusable RPG systems | Sol 6.2 | XHigh | Planned |
| 6 | M6f AI production tools | Astra 6.3 | Max | Planned |
| 7 | M6g visual inspection tools | Terra 6.1 | XHigh | Planned |
| 8 | M6h automated testing and M6i narrative editor | Sol 6.2 | XHigh | Planned |
| 9 | M6j demonstration campaign | Astra 6.3 | Max | Planned |
| 10 | Visual gameplay acceptance | Terra 6.1 | XHigh | Planned |
| 11 | Independent architecture and compatibility audit | Astra 6.3 | Max | Planned |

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

## Work after Batch 1

These are proposed acceptance criteria. Resolve new format names and budgets
against measurements before freezing them. Previously released campaigns must
continue to work unchanged.

### Batch 2. Capacity and world editor

**M6a.** First measure a reproducible fixture with two 1,024² terrain worlds,
town overlays and a separate interior. The existing [v3 limits](CAMPAIGN_CAPACITY.md)
share 256 sectors of 64² tiles and 16,384 discovery cells. One 1,024² world uses
all of both budgets. Two need 512 sectors and 32,768 discovery cells before
interiors. Existing support for 16 world IDs does not solve this. Also measure
the current cap of 16 person definitions, 16 shops, 32 regions, 16 combat
groups and 32 hooks against a representative campaign outline.

Prototype an opt-in larger format. Load immutable pieces by stable IDs, store
per-world discovery and sparse changes separately, keep allocations off the
stack, and check multiplication and upper bounds at every load. Compare
resident memory, load/save time, package size, route planning and editor
latency before picking between eager composition and chunk caching. Decode
older saves through their original readers. Exercise a high-numbered sector,
two planets with identical local coordinates, returning from a separate
interior, an old save and explicit rejection of over-budget packages.

**M6b.** Give the editor a zoomable overview, named settlements, layer controls,
painting with pieces and individual tiles, linked layouts with independent
art variants and preview of the actual runtime composition. Keep entrances and
events aligned through move, clone, Undo and rebuild. Make a new planet in
the GUI, place a town across a sector boundary, step into it normally, save,
reload and walk back out without a town-transition dialog. Run that route
on both planets through the existing [route probes](WORLD_ROUTE_VERIFICATION.md).

### Batch 3. Visual inspection of terrain and editing

Inspect the GUI and actual 320×200 game frames side by side. Check TINYLAND,
water, joins, blocked footprints, entrance markers, edge scrolling, overlays,
jigsaw seams and an intact/damaged/snowbound layout. Preserve recognisable
routes and landmark relationships across variants. Include a blind navigation
test with the destination marker hidden. Record wrong tiles and coordinates
with a reproducible tool sequence and before/after frame.

### Batch 4. Geography and living worlds

**M6c.** Add named districts, roads, terrain and encounter zones, settlement
boundaries and travel between planets. Support persistent terrain changes
that alter collision, line of sight, pathfinding, the overhead view and
encounters together. Use an authored link for the interplanetary journey.
A town remains walkable terrain. Test crossing, saving on either side,
backtracking, a cut road and a wall breached from both directions.

**M6d.** Add deterministic time, schedules, persistent NPC and vehicle
identities, world events and bounded updates for inactive areas. Define how
rounds, exploration, menus, travel and fast-forward advance time. Save the
clock and pending work. Prototype a train moving through a firing lane, a
disabled observation point, a finite off-map reserve and an empty lift. A
retreat, reload or visit to the other world must not replenish that reserve.

### Batch 5. Reusable RPG and tactical systems

**M6e.** Define contracts, earnings and deductions, debt, licenses, temporary
loans, ownership, damage-based fees, recruitment, relationships, evidence,
recovery and aftermath through shared commands and conditions. Give each
operation a cost, preconditions, outcome and idempotent completion. Test
rounding, a failed or repeated hand-in and an alternate rescue.

Budget a separate combat prototype within this batch. The [current encounter
adapter](../port/data/adventure.c) allows 12 **non-party units in total**,
including friendlies, neutrals and undeployed reserves. Hook routes prohibit
services and retreat resets local groups. Demonstrate a persistent reserve
larger than the live slot count, reusable disabled emplacements, moving cover,
repairing a single unavailable unit over several rounds, two independently
protected convoy routes and consequences per survivor. Resolve exhausted,
blocked, retreat and interrupted-save cases. Split this work into additional
increments if needed before claiming a full siege is feasible in production.

### Batches 6 and 7. Production and visual inspection tools

**M6f.** Extend the revisioned authoring API with stable region and object
queries, shared map layouts, reusable encounter templates, narrative facts,
contract chains and scenario generation. Keep batches small enough to
review and undo. A headless agent should build one district from a recipe,
find relevant references, preview changes, fix a failing route by ID, and
reproduce the same package from clean inputs without overwriting hand edits.

**M6g.** Add camera and animation captures at declared checkpoints, comparison
of a map with its runtime view, overlays for movement and collision,
and a browsable visual report with crops and asset provenance. Trace visible
pixels to a layer, entity or definition. Deliberately introduce a bad join,
misaligned sprite and text overflow. Find each with a coordinate or object
link. Keep aesthetic decisions reviewable by a person.

### Batch 8. Testing and narrative editor

**M6h.** Partition long campaigns into reproducible routes with legal
checkpoints. Cover alternate rescues, different arrival times, retreat,
return, exhausted waves, critical losses, endings and continued play. Replay
from checkpoints and from the start, compare outcome and saved state, and
report the earliest divergence. Do not require a complete campaign run for
each local edit.

**M6i.** Show objectives, dialogue, schedules, conditions, connected objects
and consequences in one workflow. Make duplicate display titles safe by
keeping distinct IDs. Navigate directly from a failing assertion to the event
or tile. Prove a writer can change one branch, play it from both sides, Undo
and rebuild without a raw JSON edit.

### Batches 9 through 11. Playable proof and acceptance

**M6j.** Deliver a small original campaign before scaling content. Demonstrate
a paid delivery in a loaned unit, a rescue with more than one outcome, a
changed settlement, travel to a second planet and navigation by remembered
landmarks. Include one short repeatable siege with scarce repairs, a persistent
breach and a return along the same route. Leave the party playable afterward.
Verify through a clean recipe build, editor round trip and ordinary inputs.

**Batch 10.** Inspect uninterrupted play at native scale and integer zoom.
Review UI, motion, art direction, readability, encounter pacing, audio order
and transitions against local CHI evidence. Play an unfamiliar route and
record both successes and deviations. Keep all captures private.

**Batch 11.** Independently review file formats, memory, simulation determinism,
version gates, migration, ownership, private asset handling, regression evidence
and reproducibility. Rebuild Linux and Windows, check an actual Windows desktop
when available, verify old saves in their original profiles and exercise the
new game from a clean user installation.

## Handoff after every batch

Record local commit IDs, exact runnable commands, reproduction inputs, test
counts, differences and unresolved questions. Recheck both reference trees
against entry and historical baselines. Preserve owner edits and saves.
Update this roadmap and repeat the batch/model table in the handoff. Identify
the next measurable result and any evidence still labelled INFERRED,
APPROXIMATE or UNKNOWN.
