# WQ02 · Range Six

**Campaign spoilers below.** Players can go straight to [The Long Walk](WINTER_QUARTERS_PLAY.md). The extra Antias terrain is playable there. The exercise has its own package, saves and editor source. It deliberately exposes failures that WQ03 must address.

For the v6 resolution of these findings, see [the WQ03 field trials](WQ03_ENGINE.md). This report records the v5 baseline.

## Decision

Proceed to WQ03a. Keep the two planet dimensions and the current tactical window. Give the new campaign an opt-in format with room for 2,048 event nodes, 64 groups, 128 hooks and 64 persistent actors. Keep the v5 reader, its limits and the 27,532-byte payload intact. Then tackle storage and contracts, persistent combat and the four variants. Repeat this exercise in WQ03 and again against the connected battles in WQ09.

**VERIFIED** refers to the current port on Linux and Windows executables under Wine. **APPROXIMATE** marks a substitute in the exercise. **INFERRED** marks a design decision for later work. **UNKNOWN** includes native Windows behaviour and how an unprompted player will interpret these encounters.

## Reproduce

Run from the checkout with the owner's DOS 1.03 files. The normal build prepares the three local caches. Use a fresh output directory. Keep all generated projects, traces, local art and saves private.

```sh
./scripts/build.sh
env PATH=/usr/bin:/bin cmake --build build --target btp-winter-probe -j 2
python3 tests/test_winter_trial.py
python3 tools/winter_trial.py --output work/my-range --sdl
python3 tools/author.py inspect work/my-range/source --query summary
python3 tools/author.py validate work/my-range/source
python3 tools/game_editor.py work/my-range/source
```

With the cross-build dependencies and Wine, repeat under a new name.

```sh
./scripts/build-windows.sh
env PATH="$PWD/local-deps/windows/root/usr/bin:/usr/bin:/bin" cmake --build build-windows --target btp-winter-probe -j 2
python3 tools/winter_trial.py --output work/my-range-both --sdl --windows
```

To play the exercise manually, open **My project** in the launcher and select the new `source` folder, or run the player with its own slot.

```sh
./build/btech-port --project work/my-range/game --data 'Original DOS' \
  --dialogue-data work/talk-data.bin --combat-data work/combat-data.bin \
  --world-data work/world-data.bin --save-file work/my-range/slot.btp
```

Cut the wall, then try the convoy or the range. The desk's motor pool lets you advance a minute at a time. Esc takes you onto the road. Step back to the doorway just south of the northern shed to return. The test contract refuses a fifth machine on purpose. Five-round timers force a win or withdrawal for repeatability. A win alone says nothing about whether the trucks arrived.

The generator is [winter_trial.py](../tools/winter_trial.py). Its editable source compiles twice around a map edit, save, reopen and undo. [winter_probe.c](../tests/winter_probe.c) consumes ordinary route saves, records the two combat policies, then injects obstructions, damage and shortened withdrawal timers in separate copies. Each named probe save is reloaded and written again for a byte comparison. Eight-person starts temporarily change the in-memory test roster. Never install those saves as campaign fixtures. [winter_capacity.py](../tools/winter_capacity.py) assembles the combined loading test.

## What happened on the range

### Fire along the road

**VERIFIED.** World time advances one minute per combat round here. The observer is disabled by the round-two hook after the clock moves. A vehicle occupying the next stop keeps the wagon at the previous stop. The normal manual route holds all pilots in place. The computer route assigns automatic control. The trace distinguishes concurrent shots by their individual queued effects.

| Round | Shunter stop | Manual hold | Computer |
| --- | ---: | --- | --- |
| 1 | 1 | Gun chooses unit 2 at (23,29) and hits. | Units 1 and 2 hit the gun at (50,28). The second shot destroys it. |
| 2 | 2 | Wagon cuts sight. Observer goes offline. No shot. | Lead moves to (22,28). Wagon cuts sight. |
| 3 | 3 | Gun fires again and misses. | The destroyed gun stays down. |
| 4 | 4 | Hit at (23,29). | No shot. |
| 5 | 5 | Hit at (23,29). Total armour lost is 15. | Two rounds of ammunition spent. No armour lost. |

**Failure.** The automatic run can destroy the gun before blindness matters. The separate controlled test keeps it alive. With its first target at (28,28) the gun has a clear shot, then loses sight behind the train. Move that target to (18,34) and put someone else at (28,25). The disabled observer stays down but the gun acquires the new target and the sample shot deals five points there. The corresponding lead AI destinations were (28,28), (28,26) and (24,28). See `before-signal`, `blind` and `retargeted`.

**WQ03c acceptance.** Save the last observed line in tactical coordinates. After the spotter goes down, keep firing along it. A newcomer off that line must be safe. Test an empty lane, the first intervening obstacle, an occupied stop and the train's departure. Use the same grid for sight, player warnings, automatic movement and impact. A scar or flash should explain the danger without requiring a text lesson.

### Replacement stock and persistence

**VERIFIED.** Block the second position at (54,29). The two-unit request fails with byte-identical state. Clear the cell and both deploy together, reducing stock from four to two. Repeating the order while they live also leaves state identical. The single lift issues one replacement per visit until both are spent. The keyboard route withdraws twice and the two sorties record 90 then 94 armour damage, plus two structure on the second.

**Failure.** Kill member 14. Move member 15 to (52,29), take one armour point and spend one round. Its tested panel now reads 35 and the bin reads 7. Withdraw, reload and return. Stock is still two but no member is deployed. Another issue spends both, recycles IDs 14 and 15, shows zero kills and puts the second at (54,29) with 36 armour and 8 rounds. Naming a reserve member fails native validation. Compare `one-down`, `pair-left`, `pair-gone` and `fresh`.

**WQ03c acceptance.** Restore the surviving member at (52,29) with 35 and 7, keep two fresh units in reserve and count the first kill once. Associate a generation with each issued unit. Recheck the whole deployment before spending any stock. Checkpoint the pending request, partial loss, return, last kill and exhaustion. Preserve the distinction between lifetime kills and the current generation.

### Service, guests and property

**VERIFIED.** A disabled named guest takes two rounds. A pilot on the exit at (24,20) keeps the guest off the field with one round left. Repeating that round leaves every byte unchanged. Withdrawal preserves the remaining round. Rewind to the blocked save, clear the exit and the next round restores one armed ally. No money changes hands.

**Failure.** The most expensive owned chassis is in zero-based bay 2. With one new point of damage it remains able to fire. The command addresses named tactical units only. An out-of-bounds reference fails atomically and no owned-bay selector exists. Damage remains after withdrawal. The successful guest repair cannot establish the behaviour of a paid repair on an owned machine.

**VERIFIED.** Eight trained people with four damaged owned machines cannot accept a fifth. No charge or reassignment occurs. With three owned machines the loan occupies the fourth bay with pilot 3. All eight people deploy, the guest releases alongside them and withdrawal preserves all four assignments. One point of new loan damage costs 7. Premature settlement leaves state unchanged. The final balance is 5,064 from 5,000 less 25, plus 100, less 4 and 7. Returning the scout frees one bay and its pilot. A second settlement does nothing.

**WQ03b–c acceptance.** Make a reversible duty swap possible without deleting, selling or healing property. Preserve hull, bins, crew policy, critical damage and location. Reserve exactly one service position at the site. Disable firing for the serviced machine and preserve the price, progress and exit across withdrawal. Test return on both sides of a blocked exit, an occupied loan bay, full storage and issue of new equipment. Keep original and borrowed property separate. Compare new damage by location against the issue condition.

### Breach and travel

**VERIFIED.** The west and east sight checks fail through the closed wall and pass through the cut when the wagon is clear. The persistent change replaces the four cells at x 20, y 13–16 with road. The composed tile, overhead colour, keyboard crossing, live return after withdrawal and tactical movement agree. The hostile drive planner starting at (42,28) ends at (42,17) behind the closed wall and (36,28) with the opening. The two neutral trucks and the allied guide each reach their last waypoint. Arrival is asserted separately from the timer. The route captures the overhead map and the return journey.

**APPROXIMATE.** The friendly guide represents a routed actor. A hostile with scripted waypoints is refused by the loader. A directly planned east-side approach tests its drive rules. A hostile pursuit through a changing wall still needs a live campaign test. Open the cut at a safe battle boundary and verify return from the other side and re-entry with a full formation.

**Tool finding.** In the `road` case, immediately after closing the overhead, replace the ten Left inputs with a walk request targeting world (52,44) from (62,44). The path finder reported `route.unreachable` while ten ordinary Left inputs reached that exact point. Preserve the keyboard replay. Investigate the search treatment of moving obstructions and formations before using a failed search as proof of an impossible route.

## The four machines

The [editable numeric records and source hashes](../examples/authoring/winter-quarters/trial-units.json) are adapted from the MegaMek mm-data contributors' pinned records under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The original game supplies presentation assets locally. Prices follow the catalogue convention of 350 per ton plus 500 per mount, with three C-bills per expended round. Campaign sale prices remain open.

| Model | Walk / run / jump | Armour / internal | Mounted weapons and finite shots | Heat fired / sinks / remaining | Provisional price / full reload |
| --- | --- | --- | --- | --- | --- |
| [BL-6-KNT](https://github.com/MegaMek/mm-data/blob/41c091a1318d70b3d7cdb56eaa191f84ddf25115/data/mekfiles/meks/3050U/Black%20Knight%20BL-6-KNT.mtf) | 4 / 6 / 0 | 208 / 114 | PPC, two large, four medium and one small laser | 39 / 20 / 19 | 30,250 / 0 |
| [HGN-732](https://github.com/MegaMek/mm-data/blob/41c091a1318d70b3d7cdb56eaa191f84ddf25115/data/mekfiles/meks/3050U/Highlander%20HGN-732.mtf) | 3 / 5 / 3 | 277 / 138 | Gauss 16, LRM 20 × 12, SRM 6 × 30, two medium lasers | 17 / 12 / 5 | 34,000 / 174 |
| [KGC-000](https://github.com/MegaMek/mm-data/blob/41c091a1318d70b3d7cdb56eaa191f84ddf25115/data/mekfiles/meks/3050U/King%20Crab%20KGC-000.mtf) | 3 / 5 / 0 | 286 / 152 | Two AC/20 × 5 each, LRM 15 × 8, large laser | 27 / 15 / 12 | 37,000 / 54 |
| [NSR-9J](https://github.com/MegaMek/mm-data/blob/41c091a1318d70b3d7cdb56eaa191f84ddf25115/data/mekfiles/meks/3058Uu/Nightstar%20NSR-9J.mtf) | 3 / 5 / 0 | 293 / 145 | Two Gauss × 28 each, ER PPC, two medium pulse lasers, small laser | 26 / 28 / 0 | 36,250 / 168 |

**VERIFIED.** All 23 mounts fire against fresh targets at close, medium and longer distances. Shot coordinates in the rules probe are synthetic. They test range bands independently of map sight. The shortest laser's extra sample remains in its medium band. All eight finite mount bins empty after 132 shots in the medium drill. Empty weapons cease to resolve and the planner issues no empty-bin orders in four checks. Both LRMs have a six-point close penalty at distance two. Cooling values are for a stationary full volley on clear ground with no prior heat. The heat test is separate from the single-mount ammunition test.

**APPROXIMATE.** Three weapon types use existing effects and behaviours. A Gauss rifle uses AC/10 behaviour with 15 damage, 1 heat and thresholds 21/45/66. It currently has no minimum penalty. Audit the [Gauss weapon and ammunition critical rules](https://www.sarna.net/wiki/Gauss_rifle) before implementing them. The ER PPC uses PPC behaviour with 10 damage, 15 heat and 21/42/69. The medium pulse uses medium laser behaviour with 6 damage, 4 heat and 6/12/18. Its hit bonus is absent. The Nightstar uses a 22-point engine allowance plus four and two external cooling points to approximate 14 double sinks. Critical loss of one double sink remains unmodelled.

The King Crab's split autocannons occupy arm mounts. Shared bins are divided among individual guns. Armour and structure preserve point totals. Construction materials, CASE, the XL engine and active probe have no distinct effects here. The Highlander jump reaches (52,21) across a rough lip from (52,24) but diverts to (55,24) at a solid wall. The original planner charges a lower jump cost and still tests blocking cells. Keep the old rule in CHI. Prefer a rough landing approach for the authored shelf unless the campaign needs an opt-in traversal rule.

**WQ03d acceptance.** Test each new weapon's usable distance, pilot modifiers, AI preferred distance, salvage and repair stock, inspection, simultaneous shots and saves. Test volley selection against heat and scarce ammunition. The dry-bin checks do not establish good target or range selection. Provide four recognisable silhouettes, matching inspection plates and distinct effects before their public debut. The trial borrows the Locust gait for the King Crab and red Stinger for the other three. It has no bespoke sound or portraits. The four complete 8-direction, 4-pose, 24 × 24 gait sets alone would cost 73,728 pixels within the existing six-machine allowance.

## Capacity and storage

The [estimate](winter-quarters-budget.json) has 23 rows. The bounded project contains 32 maps, including 24 placed cities and eight 64 × 64 interiors, two 1,024 × 1,024 surfaces, 512 sectors, 33,280 discovery cells, 960 tile definitions, 480 jigsaws and 891,904 pixels. Generated repeated ground, text and blank screens measure volume. The final content may put more pressure on the parser. All rows match the estimate except these four.

| Collection | Planned | v5 ceiling | First refused count | Proposed opt-in ceiling |
| --- | ---: | ---: | ---: | ---: |
| Events | 1,364 | 1,024 | 1,025 | 2,048 |
| Groups | 51 | 16 | 17 | 64 |
| Hooks | 106 | 32 | 33 | 128 |
| Tactical units | 45 | 32 | 33 | 64 |

**VERIFIED.** The bounded native load produced 544 scenes. The full projection stops at event index 1,024. Each of the four overages is also tested in isolation. The other 18 independently reachable limits each reject one extra item, including 1,048,577 pixels. Discovery cannot independently exceed 57,344 cells under the other ceilings. At most 768 sectors and 64 unplaced maps with both origins misaligned consume 54,336 cells. The two additional format refusals cover a named reserve and a hostile waypoint. Invalid definitions are tried twice. Failed full project loads preserve the previous playable content and save.

| Measurement | Linux x64 | Windows x64 under Wine |
| --- | ---: | ---: |
| State / adventure structure / condition bytes | 29,024 / 2,566,024 / 43 | same |
| Save header / progress payload / total bytes | 160 / 27,532 / 27,692 | same |
| Bounded adventure nodes of 300,000 | 216,421 | same |
| Projected adventure nodes of 300,000 | 219,465 | same |
| Graphics nodes of 300,000 | 5,918 | same |
| Three fresh play-here launches to frame, ms | 265, 266, 264 | 419, 423, 420 |

The measurements include process launch and local dependencies. The Wine server was warm. Bounded adventure, projected adventure and art were 5,850,508, 5,926,490 and 7,220,129 bytes respectively against separate 16 MiB limits. The Linux validator took 266 ms and source conversion took 2.19 seconds. The bounded source used 3,083 files. Keeping this image grouping and adding the missing modules gives 3,545 of 4,096. More single-frame modules, longer IDs and real dialogue can change these figures. Recount before setting new parser or source limits.

**INFERRED.** Keep the 12 non-party slots and use per-encounter masks or a bounded wider queue. The 1,140-byte payload margin cannot take 32 more conditions with their two status bytes each. Those alone need 1,440 bytes. Adding 128 bytes for event completion and 96 bytes for extra group stock gives an estimated 29,196 payload bytes before storage, new orders or headers, assuming the current layout without packing or reuse of reserved bytes. Size the next version from its actual encoder. Keep the layout explicit and versioned, leave earlier slots alone and test interrupted writes. Test event 1,023, group 15, hook 31 and actor 31 again. A save in the last hook already retains a completed reward, active high actor and due but undispatched world event. Add the next index and last index tests in the new format.

## Evidence

The recorded run is under `work/wq02/range/`. Use `verification/report.json` for the eight routes, `probe/trace.txt` for actual and controlled fire, `probe/report.json` and `probe-wine/report.json` for the 31 extra saves and timings, and `capacity/report.json` for counts and refusals. See the [test log](TESTING.md#wq02--range-six) for seeds, fingerprints and checks. This exercise covers individual risks. The connected siege, human playability, final pacing, visual fidelity of the new machines and native Windows acceptance remain open.
