# Winter Quarters · Several Paydays

[Play and edit Winter Quarters](WINTER_QUARTERS_PLAY.md) · [Production plan](WINTER_QUARTERS_PRODUCTION.md)

The first Recovery receipt opens the next jobs and Saturday range in Dry Creek. The new
districts are on Antias and connect by road to the existing yard and pumping
stations. The Leden trainer remains available. Both planets have continuous
1,024 × 1,024 surfaces and separate discoveries. The range has a small tactical
map and returns to the same office. The Split Pin closes this chapter.

## Campaign design and outcomes

This section gives away job outcomes and the conditions for the next chapter.

| Job or service | What the player does | Recorded result |
| --- | --- | --- |
| Last Light | Get the job from Kade in the freight tavern. Approach the scout by the low track or scout the firm bank from the north. The player can cut the sled free, recover the gear, use Teo's working winch or insist on a blind pull after the warning. | Rescue, recovered equipment, both, or neither. Kade pays the 120 C-bill retainer in every case and adds 96 for the driver or 48 for the sled. The visible pan changes with the result. Finding the driver alive makes Sima available to hire. |
| Limekiln barrel | Collect the weight ticket at Recovery. Follow the wide south switchback or use a fitter or the repaired winch to take the short grade. | The freight crew follows the player's route choice through staged scenes. The wider road costs 12 game minutes and the short grade five. Delivery pays 336 C-bills after the levy. Visit the observation post any time before supper to record the sight line. |
| College and tractor | Help Mara at the bench or make Teo's tractor hold its fuel prime. Mara can fix it if hired. | The practical pays 48 C-bills once. Either job admits the player to the Saturday range. A third option is the 100 C-bill reservation. |
| Saturday range | Try four supervised rounds without a stake, or fight Teo or Vondra in paid matches. Their stakes are 50 and 100 C-bills. Wins pay 240 and 480 after levy. Paid bouts end on destruction, withdrawal or the marshal's call after eight rounds. | The centre issues a Thunderbolt to the lead pilot. Crew, wounds, real machines, assignments and ammunition stay in the yard. A loss or withdrawal forfeits the stake. A failed deployment issues a refund. Each bout can be repeated. |
| Clean Paint | Use the freight repair bay's loan to test a weak weld and decide whether to keep a copy of the crest. | The safe inspection pays 24 after levy. Choosing the high stop after the warning opens the weld and costs 900. The loan is returned and any shortfall goes on the yard account. |
| Night Water | Read the float at Chain Nine for the Pipe End engineer. Decide whether to keep the clinic tap open. | A valve decision and 72 C-bills after levy. The infirmary tank and reserve enter the dialogue. |
| Tally and old survey | Count stock for Bryan when money is short. Follow a spur to the old bore and take its position to Pipe End. | A tally pays 48 per five game minutes and the bore pays 96 once. The free Mapper earned through the Leden run reveals this whole Antias sector while exploring it. |

The three main receipts are **Recovery**, **Last Light** and **Limekiln**.
After settling them, look through the scope and make a supervised pass or
attempt a bout. Any completed range visit counts. Vondra invites the crew to
supper at the Split Pin. Walking, reading or repeated bouts leave the yard
open at this point. WQ06 will pick up from the supper receipt.

Mara costs 30 and brings technical skill 4. Iona costs 45 and brings medical
skill 3. Sima costs 25 and joins with 27 of 90 health. Dry Creek sells the
MedKit for 75 and the Field Surgery Kit for 375. A medic can treat the injury
in the field. The clinic restores the entire party for 25 when somebody is
hurt. The broker's used Jenner is 650 with empty bins and worn armour.
Its neighbours quote 60 for fleet repair and 35 to refill ammunition.
Stores and the repair bay share access to the hangar. The broker also sells
regular stock and takes used machines.

## Maps and artwork

The camp junction and paired yellow cradles lead to the two grades east of
Dry Creek. In the north, a tilted scout and sled marks distinguish the near
and far approaches to the pan. Along the pipe road, the old bore's tripod
marks the turn off the working road. The freight yard and Limekiln use roof
signs above street-facing doors. Check the actual threshold from the street.

The four new Antias districts overlay the same jigsaw terrain used when
walking outside. Local banking masks are recalculated where a grade or a
town edge cuts through a bank. The installed copy uses authentic joins from
the player's local data. The portable recipe builds from editable tiles and
retains CHI resource references. The nine new screens use original generated
illustrations reduced to native 88 × 88 inserts. The title and *Steel at Dawn*
remain in the project. [Image prompts and crop coordinates](../examples/authoring/winter-quarters/art-prompts.json)

Authors can find the new content in `tools/winter_payday_story.py`,
`tools/winter_payday_maps.py` and `tools/winter_payday_routes.py` or browse the same records
in the unpacked source. Open `wq:recovery-work`, `wq:last-offer`, `wq:range-menu`
or `wq:supper-door` in **Story and links**. The range uses the ordinary combat
engine, an encounter practice loan and repeatable till payments. [Practice encounter setup](COMBAT_MISSIONS.md#practice-encounters)

## Verification

Run the acceptance suite in a fresh directory after building the application
and configuring the local DOS data and caches. The second command checks the
portable terrain. Add `--windows` for Windows executables under Wine, and
build `btp-winter-probe` for each platform if testing the shoreline.

```sh
cmake --build build --target btp-winter-probe
python3 tools/winter_verify.py --output work/wq05-check --local-joins --shoreline --sdl
python3 tools/winter_verify.py --output work/wq05-portable-check --shoreline
python3 -m unittest discover -s tests -p test_winter_quarters.py
python3 tools/native_smoke.py --editor-winter-only
```

Each verification directory includes the paired native street captures,
both overhead maps, the acceptance replays and a saved city refresh and undo.
Checkpoints are reached by ordinary play from a fresh game. The route suite
compares each continuation with the same route from the start.

| Check | Recorded result |
| --- | --- |
| Installed and portable recipes | Both reproduced from clean sources. Each passed 18 WQ05 routes from 16 checkpoints and 27 earlier routes from 13 checkpoints. The installed recipe uses 11 authored maps, 780 jigsaws and 454 event nodes. |
| New route coverage | Both barrel grades, four rescue results, three paydays and supper, hauling debt and access to a free range pass, live practice saves, prizes, repeated withdrawal, fleet repair and rearm, night water, field surgery and the Mapper expedition. |
| SDL and Wine | All 18 installed routes replayed in SDL. Windows matched 672 native frames and the saved state checkpoints in both continuation and uninterrupted runs. The two platforms produced matching water, field gear and terrain-change saves. Both clinic routes were rerun after correcting the field-treatment wording. |
| Construction Kit | The Linux desktop test used the launcher, six slots and cold Continue. It edited an introduction and a branch, jumped to a test map issue, undid changes, built and played. The Python suite passed 15 cases. |
| Map review | The final Dry Creek, freight yard, Limekiln, survey bore and range frontage had no native structural join warnings. The salt pan uses custom tiles and was checked in the player from both approaches. |
| Compatibility and references | All 95 CTests passed on each platform. The original source-library inventory matched all 1,287 entries. |

The installed package fingerprint is
`6629a085b8e07bd5e4b312b65e6c38183c8f30708c684410dd30921466c7c3b6`.
Local evidence from this run is under `work/wq05/installed`, `work/wq05/portable`
and `work/wq05/review-*`.

Windows runtime checks use Wine. A first-time human playthrough and wider
balance testing are part of the later cold-play milestone.
