# Winter Quarters · Production plan

**WQ01–04 complete · Antias and Leden are playable · 2 January 2027**<br>
[Play or edit Two Worlds](WINTER_QUARTERS_PLAY.md) · [Current verification](WQ04_TWO_WORLDS.md#verification)<br>
[Read the campaign, including the ending](WINTER_QUARTERS.md) · [Estimated content budget](winter-quarters-budget.json)

**Next is WQ05, Several paydays.** Antias and Leden now have playable two-way journeys, working destinations and separate discovery. The first shift, postal survey, title and field equipment are available from the launcher. [WQ04 results](WQ04_TWO_WORLDS.md)

This plan starts from BtechPort commit `2861b24`, runtime 0.7.0 and the owner's *Winter Quarters* draft 02. The [M6 roadmap](M6_CAMPAIGN_ROADMAP.md) records the prior tool work. The Bell Run and The Cinder Line remain playable examples. Winter Quarters has a separate source project, package, launcher entry and save family. The archived first shift uses v5. The current two-world project uses v6.

## Who does what, and when

Use the model settings below as recommendations for the owner. No change of model, remote service or autonomous author is required by the product. Rows 05–14 remain planned. Return a playable build or a reproducible test of the named risk at each handoff. Supply the current table and recommend the next row. Split a row into small commits whenever engine, editor, data and art can be tested independently.

| Batch | What to deliver | Lead | Effort | Depends on |
| --- | --- | --- | --- | --- |
| WQ01 | **Delivered** · [The Long Walk](WINTER_QUARTERS_PLAY.md), first paid shift, first save | Astra 6.3 | Max | Current kit |
| WQ02 | **Delivered** · [Range Six](WQ02_TRIAL.md), seven experiments, four machines costed and Antias terrain | Astra 6.3 | Max | 01 |
| WQ03 | **Delivered** · [Engine, ownership, range rules and the first Antias circuit](WQ03_ENGINE.md) | Sol 6.2 | XHigh | 02 |
| WQ04 | **Delivered** · [Two worlds, two yards, title, music and first visual review](WQ04_TWO_WORLDS.md) | Astra 6.3 | Max | 01, 03 |
| WQ05 | Several paydays, crew, ownership, range and open Antias | Sol 6.2 | XHigh | 03, 04 |
| WQ06 | The north gate, aftermath, pursuit and simulator | Astra 6.3 | Max | 05 |
| WQ07 | Leden, evidence, grave and confrontation | Astra 6.3 | Max | 04, 06 |
| WQ08 | Three joint operations and the revealed reserve | Sol 6.2 | XHigh | 07 |
| WQ09 | Four connected siege battles with withdrawal and repair | Astra 6.3 | Max | 02, 03, 08 |
| WQ10 | Last signal, commissioning and first unfair victory | Astra 6.3 | Max | 03, 09 |
| WQ11 | Breakout, passenger defence, inquiry and both returns | Astra 6.3 | Max | 10 |
| WQ12 | Complete optional work, balance and art across the full journey | Sol 6.2 | XHigh | 11 |
| WQ13 | Cold play, art, controls, audio, accessibility and route audit | Terra 6.1 | XHigh | 12 |
| WQ14 | Resolve findings, compatibility, editable release and player guide | Astra 6.3 | Max | 13 |

**Recommended sequence** — begin WQ05 with a second payday and the first recruit who changes what Renn can do. Group 04–05, 06–08, 09–11 and 12–14 for production. Review the familiarity of the town at 05, the first unaided arrival at 07 and the complete ending at 11. The postal survey is an optional college exercise. A player can keep the winter landscape unfamiliar until the main journey by walking past the trainer.

During 05–08, prepare the four unit illustrations, rival crews, siege sounds and test saves from regular gameplay. During 09–11, finish optional contracts away from the mountain. Work on separate source modules. Rebuild from a shared revision before accepting any change. Keep one owner for the save codec and one for campaign continuity.

## What we have and where it stops

**Verified baseline** means an existing implementation, reference check or authoring trial. **Proposed** means work budgeted for this campaign. The distinction matters most where two individually working features have never been combined.

| Need | Verified baseline and evidence | Proposed extension or decision |
| --- | --- | --- |
| Continuous surfaces | [Large worlds](LARGE_WORLDS.md) supports 64-tile sectors, composed towns, linked layouts, overhead discovery and detached maps. | Two full planets. Dry Creek and the old workshops share a street plan. The mountain has its own maps. Place productive travel corridors first. |
| Physical change | [Living worlds](LIVING_WORLDS.md) has one replacement tile per rectangle, scheduled single-tile actors, finite stock, moving cover and timed planet links. | Disjoint shell scars, door-safe blockages, heat and the breach. Measure an exact crossing under fire. A world actor alone cannot run a tactical artillery battery. |
| Wages | [Contracts](CAMPAIGN_PROGRESS.md) support acceptance, loans, licence, evidence, deductions, abandonment, debt, recruitment and receipts. [Loan code](../port/core/contracts.c) copies a complete chassis and bills missing hull and armour against the undamaged machine. | Define the issue condition, left-foot liability and safe recovery. Charge only new loss. Saturday bouts need replayable terms. |
| Crew and property | Eight people, four active machines. Ordinary recruitment, allocation, sale and loan restrictions exist. | Account for guests, stored machines and crews at capacity. Preserve the old lance while fielding all four recovered machines. |
| A changing fight | [Combat missions](COMBAT_MISSIONS.md) has routes, reserve groups, round hooks and explicit win, loss and withdrawal. Named units can retain damage and position. | Tactical triggers, fixed firing lanes, intact survivors of a spent wave, timed work on an owned machine and safe evacuation. |
| Late machines | [Definitions](../port/data/definitions.c) supports 17 weapon behaviours, ten mounts and up to 30 heat sinks. Local roster examples include SHD-2H, MAD-3R and HGN-733. | Audit the precise four variants in the draft. Gauss needs real behaviour. The Highlander and other catalogue relatives need variant checks. |
| Presentation | [Authored CHI screens](GAME_DIRECTION.md#what-the-player-actually-renders) support a held title, captioned panoramas, inserts, prose and choices. [Steel at Dawn](music/README.md) exists as a listening study. | Bind owned title audio, stop it on skip, keep panel context, give receipts room, support a closing tableau that returns to play. |
| Production tools | [Editable modules](CAMPAIGN_SOURCES.md), [district recipes](DISTRICT_RECIPES.md), [narrative routes](CAMPAIGN_ROUTES.md) and [visual inspection](VISUAL_INSPECTION.md) already exist. | Add editor, inspection, validation, undo and scenario support alongside every new gameplay feature. Keep ordinary builds offline. |

## Cost the whole story before filling the map

**Approximate planning allowances.** The [budget file](winter-quarters-budget.json) uses the kit's existing `btp-campaign-budget-v1` totals. The extra `estimate` section allocates first-use counts by act and frames by size. Recurring objects count once. A speaker in a scene can use prose and an insert without occupying a recruitable person slot. A payroll activity can be a service without owning a new contract. Recount real objects after each row of the build plan.

| Resource | Initial estimate | v5 limit | Decision |
| --- | ---: | ---: | --- |
| Planets / sectors | 2 / 512 | 16 / 768 | Keep full dimensions. |
| Discovery cells | 33,280 | 57,344 | 32,768 on the two surfaces plus eight detached 64 × 64 interiors at most in this estimate. |
| Local maps | 32 | 64 | Allow 24 placed districts and eight interiors. Check the 16 entrances per map separately. |
| People / stores | 29 / 21 | 32 / 32 | Leave three spare actor identities. Count crew and templates together. |
| Event nodes | **1,364** | **1,024** | Trial 2,048 with larger completion masks. |
| Combat groups / hooks | **51 / 106** | **16 / 32** | Trial 64 groups and 128 hooks globally. Prefer encounter-local indices for active masks. |
| Persistent tactical units | **45** | **32** | Trial 64 named conditions with versioned storage. |
| Encounters / contracts | 28 / 14 | 64 / 32 | Keep structural capacity. Show consumption by mission. |
| Objectives / flags / variables | 53 / 52 / 102 | 128 / 64 / 128 | Keep typed facts. Reserve late recovery and ending states. |
| Regions / terrain changes | 26 / 92 | 32 / 128 | Budget the first salvo and persistent siege damage up front. |
| Moving world actors / one-off events / links | 24 / 28 / 6 | 32 / 64 / 64 | Reserve an explicit trip back, and verify every destination. |
| Tile definitions / jigsaws | 960 / 928 | 4,096 / 1,024 | Cost world patches separately at 4,096 per planet. |
| Authored pixels | 891,904 | 1,048,576 | Count every animation frame. Retain 156,672 pixels in reserve. |

**Measured against v5.** The projected campaign exceeds v5 by 340 events, 35 groups, 74 hooks and 13 tactical units. The [WQ02 trial](WQ02_TRIAL.md#capacity-and-storage) reproduced each overflow in a separate load. Carry the four proposed ceilings into WQ03a and measure again with the new encoder. Keep 12 non-party tactical slots per encounter including all reserve slots, and at most 16 waypoints per routed actor unless a measured scenario requires more.

The art allowance covers four 320 × 200 plates, 48 single 88 × 88 frames, 384 additional 16 × 16 frames, six complete 24 × 24 eight-direction four-pose sets and another 96 frames at 24 × 24. Reuse native land and appropriate existing sprites through local references. A custom film uses multiple frames. Recount it before approving another illustration. Measure JSON bytes and nodes separately against the loader's 16 MiB and 300,000-node constraints.

## The first three batches in detail

### WQ01 · Put a pay slip in the player's hand

**Delivered in the current player.** The [first-shift checks](TESTING.md#wq01--the-long-walk)
cover the opening, 16 routes, the isolated winter corner, six slots, editing,
and resuming after payroll. A fresh player's judgement of the directions
is still open. The Saturday purchase is a paid reservation for WQ05.
The revised first shift uses 130 events, six objectives, four contracts and 239,872
art pixels. The whole-game estimate still exceeds the four limits above.

1. **Make the real project.** Use the stable package ID `winter-quarters`, with a versioned modular source, CHI presentation, explicit Enhanced default and one-step starting pace. Keep speed, outtakes and walking preferences. Build against the locally supplied data through the existing launcher preparation. Put the chapter on the launcher as a clearly identified work in progress with **New**, **Continue** and **Open editor**.
2. **Draw one complete approach.** Use real local ground references, the two tanks, north gate, paired roads, four sheds, dish, infirmary, Recovery, mess and a readable shortcut. Keep the longer world under it. Build an unadvertised test of the winter variant now. Do not populate kilometres of scenery before the corner works.
3. **Give the street a purpose.** Script the injury chit, first visit and return, Bryan's diagnosis, the fee and a choice of route. Give the map a quiet first frame and one busy frame. Paint the infirmary insert. Include a complete held opening card. Finish the title treatment and playback in 04.
4. **Make the provisional cost real.** For a v5 rehearsal, keep the pre-existing crack in a declared job variable. Bind route choice, bracing and a warned impact to a settlement outcome. Issue the machine on a zero-value loan. At return, settle one of two mutually exclusive payroll tickets for 500, with a total deduction of 20 or 55. The receipt explains the 20 levy and any 35 charge. Guard payment and loan return against repetition or interruption. Label this approximation in the handoff. The ordinary inspect screen still sees the nominal chassis until 03.
5. **End on freedom.** Put the player back on the same street with the correct cash, a changed answer, access to a useful purchase and a lead on Teo. The player can decline the ticket and return later. Keep unfinished exits honest and the trip home playable.

**Accept** after a clean delivery, a damaged delivery, a tow, a refusal then acceptance, a repeated visit and an interrupted hand-in all work in the native player. Each receipt must reconcile with actual cash. Compare uninterrupted and resumed saves. Test entrances and the junction approached diagonally at 1, 2 and 4 steps. A first-time player should be able to explain what is wrong, what they owe, what they earned and where they would go next.

### WQ02 · Try the hardest ten minutes early

**Delivered.** See [the findings and reproduction steps](WQ02_TRIAL.md) and [the verification record](TESTING.md#wq02--range-six). The experiments below are the baseline for WQ03. [Antias](WINTER_QUARTERS_PLAY.md#see-the-new-terrain) also gained local CHI joins, salt pans and dunes without changing the engine or save format.

Build a disposable fixture separate from the campaign. Share the actual definitions under test. Use a short train crossing, one observation post and lane, one lift with two replacements, a carrier pair with four units of stock, a service bay, a breach and two trucks. Use separate small encounters where the current format requires it. Save before and after every irreversible order. Test for these failures deliberately.

| Experiment | Evidence to collect | If it fails |
| --- | --- | --- |
| Blind a gun just as the train crosses. Move a target out of the last lane. | Aim, impact, blockage and manual / computer decisions for each round. | Add a locked line attack evaluated on the combat grid. Use one source of truth for preview, cover and resolution. |
| Block one spawn cell, kill one carrier, leave, then return. | Stock, live identities, damage, ammo, position and total kills. | Persist the surviving member and its generation. Pending deployment spends stock exactly once after a complete placement. |
| Start a repair on the most valuable player machine. Block its exit. | Which machine can shoot, who pays, progress after retreat and a safe release. | Implement one reserved bay per site. Keep the damaged condition and the transaction in the save. |
| Blow the wall, return from the other side and send Pike through. | Collision, fire, overhead, retreat and enemy approach all agree. | Resolve one common persistent terrain change at a safe battle boundary. |
| Arrive with eight people, four owned damaged machines and an active loan in a separate case. | Assignment and ownership before, during and after guest service, final issue and return. | Add explicit reserve storage and release terms. Test rejection of impossible transfers with byte-identical state. |
| Fire each proposed variant at its intended range, jump the shelf and empty the bins. | Count missing behaviours, ammunition, heat, mounts, required art and AI mistakes. | Schedule the exact data and engine changes for 03. Mark each approximation until its intended role works. |
| Load projected content, plus one extra at each limit. | Native sizes, parser consumption, high ID round trips, deterministic failure, preview latency and save sizes. | Use the smallest measured extension that fits the game with a margin. Repeat on Windows and Linux. |

The fixture can expose a limitation. Preserve a failing example and a precise expected result. Do not certify the whole siege from individual demonstrations. Cost the campaign before selecting the format and use the combined fixture again in 03 and 09.

### WQ03 · A small set of reusable changes

**Delivered.** The original acceptance criteria below explain the decisions. Measurements, remaining approximations and reproduction commands are in the [WQ03 handoff](WQ03_ENGINE.md).

**03a · Capacity and saves.** Provisionally reserve a new opt-in authored adventure version and a new save reader, subject to the actual versions free at implementation. Version 6 and save 57 are candidates. Keep earlier readers, byte sizes, content fingerprints, defaults, launch paths and slot locations intact. Reject unsupported versions before touching a slot. Leave existing projects at their present versions on open.

* [State layout](../port/core/game.h) currently gives a v56 progress payload of 27,532 bytes against a 28,672-byte maximum. The 1,140-byte difference is smaller than 32 more named records at 45 bytes each. Measure the complete payload, headers separately, before choosing bounds. Keep bounded versioned sections and explicit encoding. Review stack usage, copy size and validation of short, malformed and oversized saves.
* [Battle state](../port/core/battle_mission.c) uses a 16-bit deployed mask, a 32-bit fired mask and a bounded hook queue. Preserve stable IDs across all groups. Map active groups and hooks to encounter-local slots, or extend the masks and queue with a versioned encoder. Exercise index 15/16, 31/32, 63/64 and the last valid ID. Check completion bits above event 1,023 and script, editor and replay references. Preserve old constant-dependent sizes in [state encoding](../port/core/state_codec.c).
* Change the native reader and writer, schema, capabilities, budgets, source compiler, editor, validation and headless inspection together. Test a deterministic upgrade on a copy. Do a worst-case save during a hook and a queued world event. Rebuild an old game twice and compare results. Preserve previous playable builds for returning players.

**03b · Work and ownership.** Add a loan's starting condition and an authored restriction for an unreliable location where necessary. Track new loss by location relative to issue. Repairing a different panel cannot erase new damage. Limit charges to the agreed fee. Define tow, destruction, abandonment, return and debt. Convert the WQ01 approximation and replay both invoices. Use covered wages divisible by 25 so four per cent is integral. Show gross, levy, damage, debt and final credit. Keep disposal proceeds and third-party payments separate.

Store inactive machines with stable ownership, equipment, hull, ammunition, criticals, assignment policy and location. Budget at least the complete former lance plus room for displaced guests and a future acquisition. Support a temporary field command without selling property or deleting pilots. Prevent storing or selling borrowed machines in violation of their ticket. At a full roster, offer a reversible duty swap. Require a valid outgoing and returning formation before committing. Show the same facts in bay, inspection, payroll, broker and save. Add a named pilot preference only if it can travel through both formats and fit the panel. Otherwise choose a fixed lead and keep second person.

**03c · Combat.** Support the minimal missing mechanics proved in 02. Define shot lanes, finite wave identity, an owned machine in service, arrival under fire and replacement timing. Persist only the facts needed after withdrawal. Prevent duplicate kills, supplies and deliveries. Keep scripted episodes condition-driven. Aim at the tactical position. Exploration regions currently observe the battle's return point. Hook handlers can suspend the fight, but ordinary transfers, recruitment and shop services must wait for safe post-combat events.

**03d · Units.** Build a variant sheet for the Nightstar NSR-9J, King Crab KGC-000, Highlander HGN-732 and Black Knight BL-6-KNT. Document the translation of every armament, defence, jump capability and heat assumption to this combat model. Extend the weapon definition and editor for Gauss where the 17 existing behaviours fall short. Trace ammo, damage, heat, AI range selection, inspection, repair stock, effects and save/load through both manual and computer fire. Audit advanced energy weapons and heat dissipation too. Keep the rules opt-in for this campaign. No silent substitution of a similar designation.

**Accept** after the integrated WQ02 trial passes, the paid shift remains playable, the editor can alter the new definitions, the measured budget fits, high IDs survive load and the compatibility checks below pass. If needed, deliver 03a–d as separate handoffs. Preserve the working WQ01 package while its replacement is tested.

## Exploring both planets

Dry Creek is the player's first home. Give Antias and Leden each a network of settlements, working sites and stretches of country that players can get to know. Travel happens on the continuous planetary surface. Let a player follow a road past the end of an assignment, discover another community, find work there and return by a different route.

| Deliver in | What players can do | How to check it |
| --- | --- | --- |
| WQ04, both surfaces | Leave the starting settlement, cross at least two sector boundaries, reach a second inhabited place and find a remote site on a side route. Give each route a recognisable junction, an intermediate landmark and a reason to visit its far end. | Walk each planet in both directions from a clean save. Use the descriptions and overhead map. Record the landmarks, sector crossings, destination entrances and one alternate return. Save away from town, reload and finish the journey. |
| WQ05 on Antias, WQ07 on Leden | Hear a local give directions, investigate a lead in another district, and discover something worthwhile without accepting a main-story job. Vary the rewards across repairs, people, work, local knowledge and shortcuts. | Start a playtester with only the premise. Record where they chose to go, what drew them there, what they found and whether they could find their own way back. |
| WQ08–12 | Revisit distant places and see the consequences of earlier work. Let a player leave the main route during quiet periods without accidentally advancing a major story beat. | Run one expedition on each planet before and after a major change. Confirm local state, discovery, resources and party placement on return. |

Use the planned 24 placed districts and eight interior maps as a shared budget. Put destinations in distinct terrain basins. A stretch of salt pan can show low ridges and tyre tracks towards a pump station, while a ridge road can reveal the lights of a settlement before the turnoff. Build the route at walking scale and verify its distant silhouettes in the overhead map. The town, first delivery and two-planet capacity fixture each establish different things. Sign off exploration only on the connected, playable routes.

## Build out the campaign

### WQ04 · Two worlds and the title

**Delivered.** The playable routes, equipment, two full-surface atlases, save comparisons and remaining human playtest are recorded in the [WQ04 handoff](WQ04_TWO_WORLDS.md).

Set down the major catchments, long roads, rail, secondary crossings, impassable ridges and planned settlements on both full surfaces. Give each continent a distinctive outline in the overhead map. Test a road on either side of a 64-tile sector line and a town spanning it. World and local-map origins are whole tiles. Entrances and tactical positions use half-tiles. Pin the shared corner and approach with coordinates in tests.

Create a winter town with `city.variant` and approved tile substitutions. Use the explicit `city.refresh` workflow for shared streets, with different local events, survivors and overlays. Review each inherited entrance. Run a deliberate edit, undo, rebuild and compare both planet routes. A town variant is an editor relationship. Make Dry Creek's raid damage a separate set of runtime changes within the same town. Keep changed rectangles, actor stops and doors disjoint.

Finish the title, integrate the owned track through an optional package binding and test cold start, muted sound, early skip, entire playback, missing audio, resume and quit. Keep the music off during ordinary gameplay. Finish the 01 street to release quality. **Accept** on a blind approach in winter, a readable map and two sets of player captures at the same camera positions.

### WQ05 · Several paydays

Complete 02–04, Teo's tractor, two pubs, the college, water works, broker, range, medical and repair visits, and the first group of optional jobs. Give the player at least two ways to qualify, one cheap hire and a machine worth wanting. A Saturday bout uses declared entry, stake, loan, return and repeat rules. Close every attempt exactly once. Keep a free shift available when broke. Show the stakes before accepting.

Let the player recruit a medic with medical skill 3 or higher and use the purchased Field Surgery Kit on an actual injury. Give the Mapper a legible use on an optional Antias expedition. Keep ordinary map reading and early wages accessible before buying equipment.

Use the existing clock for movement, timed transport and background traffic. Author major shifts as choices. Skipping ahead samples schedules, so process critical decisions explicitly. A long walk, a lost bout and a player reading slowly must all leave the raid unstarted. **Accept** after the three-payday route, a heavily indebted route and a player spending most of a session off the main road. Ask which machine and which person they would go back for.

### WQ06 · The first salvo

Stage 05–06 on the inhabited town. Preserve both signed documents and the player's recording in every branch. Make the timing legible with Teo's voice in text, two discharges, the dust gap and silence. Fix each hit to a location. Account for a player standing where a new obstruction would appear. Defer a blocked change safely, keeping the story and rescue route usable.

Use a real adjacent freight office, a booking and a one-way outward link. Run the voyage scenes together around the transition. Pilot the simulator at least once in testing. Verify with both manual and computer targeting that the approach prevents the second gun from bearing. Use a shared, scoped arc rule for the simulator and the later attack. **Accept** three distinct rescue priorities, one bad outcome and a delayed departure with no lost property, a consistent crew list and a working simulator exit.

### WQ07 · Leden and the recording

Deliver 07–09 in playable order. Use an actual wounded actor or an explicit patient carried by the expedition. The infirmary can be reached without a marker. Stage the two evidence orders and optional second visits. Keep the historical dates, fee, charter, motive, grave and targeting evidence recoverable without a particular hire, item sale or clever solution. Provide captions and a simple comparison. **Accept** when a new player can explain who fired, who gave the order, why the ship had berths and why Bryan still hesitates. Record where they learned each answer.

### WQ08 · The colonel under orders

Deliver 10–12. Deploy Vondra as a controllable guest with a reversible slot swap. Handle his disablement, evacuation and recovery in each attempt. Demonstrate both the quiet flank and the shoulder position. Give the player the same angle and warning as the simulator, then try moving him, screening him and intercepting. Show how the fuel haul changes the next stage. **Accept** a solo start and an eight-person start, depleted and generous fuel outcomes, a retreat, a school convoy ambush and a reason to enter the mountain the player understands.

### WQ09 · The mountain

Connect 13–16 with return access. Reuse the trial as an automated regression. Draw and edit the military installation separately. The train schedule, blinded lanes, lifts, feeds, emptied racks, bay, hole and gun steps all need a visual state and a combat consequence.

Keep an inventory for each finite supply. For a given source, initial strength equals undeployed stock plus active survivors, withdrawn survivors, destroyed and permanently diverted units. Record arrival separately from death. Destroying a feed prevents deployment of its remaining stock. Do not count replacements as repairs. A blocked deployment must spend nothing. Avoid an infinite wait when a pair cannot deploy. Offer a route to close its feed or a declared stand-down.

**Accept** two complete approaches, retreat before and after a wave, single-machine workshop use, and an exit with the breach open or shut. Inspect every boundary on reload. Prove that destroying every emplacement is possible. The last audible motor should have a real source.

### WQ10 · The last signal

Deliver 17–18. Separate the two objective IDs and retain the exact shared text. Bryan's path to the beacon is physical. A struggling defence can lose helpers without stranding the next story scene. Caption the landing checks. Let the player hear the last one before changing pictures. Keep pickup, pilot assignment, ammo, guest departures and loss of the command Marauder consistent with the hangar.

**Accept** a troubled and a flawless rescue, swapped and full crews, an overnight save, inspection of all four machines and a first engagement where the player fires the decisive shots. No forced cutscene victory. A freshly commissioned lance ought to be a pleasure even on the fourth attempt.

### WQ11 · The way back

Deliver 19–20. Turn the camera back to the actual breached wall and cleared positions. Reuse terrain and survivor facts. Assign separate identities to Pike's new column. Give each evacuation vehicle a named load and a terminal result at safety. Test same-round destruction and arrival with a documented priority. Settle every passenger once. Show what happens if nobody gets through. Preserve a separate courier and witness route for the evidence where necessary.

Let the player keep uncommitted assets. Present both the memorial and the option to stay. Ending with a held picture and a return to exploration avoids the usual terminal `finish` action. **Accept** a perfect defence, losses on either road, return to Antias, a winter on Leden and a paid postscript on each planet. Revisit the gate, book passage both ways and save after the credits.

### WQ12–14 · Finish and release

* **12 · Content complete.** Finish all twelve optional jobs and test each where it first becomes available. Flesh out towns, differentiated repeat visits, prices, dry humour, new parts and repairs. Time three journeys, one cautious, one direct and one obsessed with building a lance. Count repeated fights and stretches with no decision. Remove dull travel and redundant explanation. Keep the optional discoveries.
* **13 · Fresh eyes.** Have a reviewer who has not read the story and a human first-time player try the opening, first arrival, school ambush and finale without hints. Record unassisted reactions before discussing solutions. Audit colours, movement, sound, captions, input, difficulty and route failures. List every remaining issue with a saved reproduction and its severity. Keep the human review open until it actually happens.
* **14 · Release.** Resolve blocking issues, retest affected routes and replay the full game. Package a launcher entry, editable personal source, local data preparation, version notes and spoiler-free quick start. Test a clean install with missing and supplied DOS data. Test paths containing spaces. Restore from each save slot. Preserve older playable packages and saves. Only announce supported platforms and playthroughs actually checked.

## A practical brief for the next author

Use the [authoring guide](AI_AUTHORING_GUIDE.md) and [editable sources](CAMPAIGN_SOURCES.md). Keep the story in editable data, ordinary event graphs and short bounded scripts where needed. A mechanic that needs access to tactical state belongs in the deterministic core with a documented author-facing operation. Keep Winter Quarters names out of the combat rules.

**Source organisation.** Use stable, namespaced object IDs, short ASCII player text and clear editor descriptions. Separate the common roster, economy, two world surfaces, linked yard layout, district overlays, each operation's events, reusable services, art, dialogue and route tests. Keep author notes out of the player text. Let the editor and command interface edit the same files. Preserve manual corrections. Have the generator propose a reviewable patch against a known revision and keep hand-finished districts intact.

**Example handoff for 01**

| Field | The Long Walk |
| --- | --- |
| Owns | The gate-to-infirmary walk, north road, Recovery, fee and first receipt. |
| Reads | Licence, starting funds, crew capacity, chit, issue condition and location. |
| Writes | Accepted job, camera technique, foot diagnosis, brace, new damage, tow, settled wage and one payday. |
| Must leave alone | Raid readiness until the rest of the requirements hold, weather in the other town, earned property and previous saves. |
| Visual anchors | Two tanks, the turn, Mara's hand, bad sole plate, north gate, itemised receipt. |
| Repeat visits | Recover directions or chit, read terms, resume the job, collect once, read receipt afterwards. |
| Failure and escape | Decline, retry, leave the road, tow, cancel a menu, reload mid-return, arrive with a blocked exit. |
| Proof to hand over | Editable sources, compiled fingerprint, route results, before/after cash, native frames, unresolved limitations, launch instructions. |

Maintain an explicit register of shared facts. Use separate identifiers for the first pursuit and the final rescue, for example `wq:hunt-vondra` and `wq:rescue-vondra`. Store the following facts by the entity they describe.

| Owner | State to preserve | Test that catches a bad implementation |
| --- | --- | --- |
| Pay clerk | Gross, levy, damage, advance, debt, number of settled shifts. | Reload before and after settlement. A repeated collection has no effect. |
| Yard and crew | Ownership, location, duty, injury, friendships, survivors, jobs closed at departure. | Return with empty bays and then with all bays full. Nobody silently vanishes. |
| Investigation | Seen evidence, copies on file, alignment, confrontation and broadcast. | Reverse the order of discoveries. Ask about a document again after the field falls. |
| Fortress | Observer targets, stock, active waves, kills, feeds, bay work, wall and gun steps. | Leave on a blocked spawn and return. Count every machine and round. |
| Evacuation | Vehicle, manifest, arrival, loss, passengers staying, garrison and donated equipment. | Save on the last arrival. Nobody boards twice or testifies after dying. |
| Postscript | Inquiry, memorial, winter, open gate and passage availability. | Return twice from each world and re-enter the office. |

### What has to look and sound right

Use the original installation and [private CHI sheets](CHI_STYLE_GUIDE.md) to set the standard. Follow [Drawing places the player can remember](CAMPAIGN_ART.md). New scenes need their own composition. The kit examples are useful for exercising features. Keep extracted imagery, original data, captures and any private working material outside commits. Track the origin of new assets and local dependencies.

* **Terrain.** Judge a 320 × 200 player frame, then integer enlargement. Leave the 104-pixel left panels intact. A 216 × 200 field shows only 13½ by 12½ tiles. Draw 16 × 16 roofs with depth to the lower right, usable entrances, grounded shadows, continuous roads and vegetation edges. Use quieter stretches between working clusters. No floating bells, diamonds, debug shapes or colour-coded quest paths.
* **Movement.** Check 8 × 8 people and 24 × 24 machines on streets, against snow, beside doors and through every direction and pose. Keep one gait advance per movement input. Test everyone in the formation, including strangers on the flanks. Review standing, walking, jump, firing and destruction at the actual playback rate.
* **Rooms.** Supply the 88 × 88 insert, one telling gesture and a reason for returning. Test the 25-column, 20-row prose view. Check the 240-byte choice body, at most five labels of 24 characters, combined 21-row rule, footer and prices. Use printable ASCII in actual game strings, e.g. Ines. Test the longest valid name. Check the six slots and the last item using Space, Return, keypad, arrows and Escape.
* **Sound.** At the yard, a delayed report rattles the supper things. At the ridge the same gun sounds near. The raid leaves Teo's line dead. A lift motor precedes the shutter. Give all four cues visual equivalents. Drain or cancel sounds at their event boundaries. Check early skip, combat speed, audible idle, withdrawal and full silence at the grave.
* **Visual checks.** Capture equivalent states in the player and editor. Compare walks, seams, overlays, masks, fonts, sprite origins, selection and frame timing. Use the pixel-to-source link in visual inspection. Inject one wrong tile edge, one misregistered pose and one overflowing line in a disposable copy to prove the checks work. A matching screenshot establishes stability. A player who can read the road establishes clarity.

### A route suite that can grow with the game

Use real new-game prefixes shared by the [route runner](CAMPAIGN_ROUTES.md). Save at the gate, before delivery, before the shift, at the gangway, outside the winter corner, before confronting Vondra, at the school, the slope, gallery lift, bay, wall, beacon, cradle and basin. Fork short tests from a checked save on the **same** build. Archive a matching snapshot with every reported failure. Rebuild affected prefixes when content changes. At batch boundaries, compare against a fresh uninterrupted run.

| Journey | What it proves |
| --- | --- |
| Careful mechanic | Clean return, prepared tractor, both rescues, apprentices saved, gun alignment solved, all trucks home. |
| Impatient pilot | Damaged loan, debt, lost bout, hurried departure, optional hints, thin supplies and a viable ending. |
| Collector | Full party, favourite chassis, occupied bays, guest rotation, old lance restored and new machines accounted for. |
| Sceptic | Docket first, alternate evidence order, delayed broadcast, quiet-flank Vondra, no optional recruits. |
| Siege survivor | Reserve blocked, retreat mid-wave, repair blocked, reopened route, wall blown and exploited. |
| Defender | Wall intact, alternate artillery solution, loss on both approaches in separate runs, evidence sent regardless. |
| Resident and visitor | Leave equipment, leave a garrison, or stay. See the inquiry, open the gate where appropriate, travel, earn money and reload. |

Run combinations where systems interact, particularly full crews with a damaged guest, a pending hook with a blocked reinforcement and a late casualty at an arrival. Exercise manual orders, per-machine computer control and interruption. Use deterministic runs to find regressions and unaided play to judge whether the surprise, directions, personalities and victory work.

### Evidence at every handoff

1. Report the build, commit IDs, tested scope, known gaps, exact play and edit commands, seed, evidence folder and next recommended batch. Keep tests and saves isolated from the owner's games. Record both reference trees on entry and verify on exit. Preserve unrelated changes.
2. Use `python3 tools/author.py capabilities`, then `inspect PROJECT --query summary` and `validate PROJECT` through the same tool. Build twice to fresh destinations, compare runtime fingerprints, open a personal copy and verify that Save, Undo, Build and Play agree. Reconcile the [cost sheet](winter-quarters-budget.json) against actual capacity.
3. Run the affected native and Python tests, route checks and an SDL keyboard run. Compare saved bytes, damage, money, crew, discovery, story state and rendered results. Keep the human questions separate. See [M6 regression commands](TESTING.md#m6-batch-12).
4. On an engine, schema, save or launcher change, include Original, Updated, both local editable imports, v1–v5 projects, The Bell Run and The Cinder Line. Recheck the 48 existing CHI scenes with `python3 tools/chi_fidelity.py check --scenes-only`. Supply Linux and Windows results separately. Mark Wine results explicitly. Check a native Windows installation before claiming native acceptance.
5. Label implementation, measurements, approximations and unknowns. Run the provenance and release guards on staged changes. Commit only reviewed sources and documentation. Keep local captures, generated packages, private data and player saves out of history.

**The final test** — give a player the game and no plot summary. Hours later, when the snow clears, watch which way they walk.
