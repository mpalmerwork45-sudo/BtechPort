# Contracts and tactical encounters

Runtime 0.6.0 adds contracts and named combat units to authored v4 games.
Copper Line is an independent test campaign with an escort contract, two
freight carriers and a rescue route. It uses original project artwork and
requires no DOS files. The same campaign rules also work with the runtime's
local CHI presentation.

## Play Copper Line

Build from the repository root and give the generator a fresh output
directory. It writes the editable source, a compiled game and replay evidence.
Pillow is used for the evidence images.

```sh
./scripts/build.sh
python3 tools/convoy_demo.py --output work/copper-line
python3 tools/game_editor.py work/copper-line/source
```

Use **Play** in the editor, or launch the compiled package directly.

```sh
d=work/copper-line
./build/btech-port --project "$d/game" --save-file "$d/player.btp"
```

1. Go north to the dispatch shed and get a road license. Accept the escort
   job. The Mallet occupies a party bay and your pilot boards it.
2. Find the field radio to the east and choose **Engage at crossing**.
   Cover the two roads. The battery starts disabled and takes three rounds
   to restore. Next waves use the same spawn positions after both scouts
   in the previous wave fall. Choose computer control to see the tested route.
3. Bring the manifest back to dispatch. Open **Objective journal** from the
   Space menu and use the arrows to see the receipt and account.
4. To try the alternative, retreat from the fight and hire Ivo at dispatch
   under **Crew and accounts**. Visit the tow camp farther east. He recovers
   a duplicate manifest through the culvert. You can then settle without
   bringing either carrier through.

The scenario defence starts through the field radio. You can continue
exploring after settlement. The first passage tests contract terms and
combat behavior on one map. The scenario uses a scripted 26-round cutoff
and two-unit waves as defaults for this trial.

Append `--load "$d/crossing/checkpoint-next-wave.btp"` to resume in the
second wave, or use `checkpoint-before-payment.btp` in the same folder
to try hand-in. The checkpoints match the generated game. Use a separate
compiled directory when testing source edits so the original recipe and
saves remain available.

## Author a contract

In the project explorer open **Mission state / groups / timers** and
select **Progression → Contracts**. Create an explicit objective with
initial state **Inactive**. Each contract needs its own objective.
Define the entry fee, gross pay and fixed settlement deduction in C-bills.
Use the optional license and evidence flags to gate acceptance and hand-in.
Choose a mech or vehicle for an optional loan and set its maximum damage
charge. A contract without a loan uses no bay.

```json
{
  "id": "copper:convoy",
  "name": "Crossing escort",
  "objective": "copper:manifest-job",
  "fee": 125,
  "pay": 1800,
  "deduction": 85,
  "license": "copper:licensed",
  "evidence": "copper:manifest",
  "mech": "copper:mallet",
  "damage_fee": 2400
}
```

Use `contract` nodes with an `action` of `accept`, `settle` or `abandon`.
Each has `next`, `failure` and `unchanged` branches. Use an ordinary
`objective` node to complete the accepted objective. A `flag` node can
record a permit or item of evidence. The normal `variable` event with
`once: 1` can post a lasting relationship change after a survivor's report.

| Operation | Preconditions | Result |
| --- | --- | --- |
| Accept | Offered contract, license if required, funds for fee. A loan needs a free bay, an unassigned pilot with piloting skill and room for the resulting formation. | Debits fee, activates objective, issues and assigns the loan. A repeated acceptance while active follows `unchanged`. |
| Settle | Active contract, complete objective, evidence if required and room for the dismounted formation. | Posts gross pay, fixed deduction and damage charge together. Returns the loan, records receipt and closes the contract. A repeated hand-in follows `unchanged`. |
| Abandon | Active contract and room for the resulting formation. | Returns the loan and posts its damage charge. No gross pay or fixed settlement deduction. An active objective becomes failed. Repeating follows `unchanged`. |
| `pay_debt` | The balance is within `amount` and current funds cover it. | Pays the full balance. A zero balance follows `unchanged`. |
| `recruit` with `cost` | Free party slot, enough funds and room in formation. | Joins the named character and charges the fee once. Uses the existing recruitment event and its failure branch. |

Pay, fees, fixed deductions, recruitment cost and the maximum damage
charge each range from 0 to 999,999. Payoff `amount` ranges from 1 to
4,294,967,295 so a single payoff can clear several accumulated charges.
Progression provides up to 32 contracts. After acceptance the
borrowed machine can fight and receive ordinary services. The broker
excludes it from sale. Crew assignment cannot discard it.

The damage invoice charges for missing armour and structure points.
Divide missing points by maximum points, multiply by the agreed maximum
charge and round up once. A destroyed loan costs the maximum. A repaired
loan is billed for the damage remaining at return. Heat, ammunition and
component damage without missing points carry no separate invoice charge.
The party's credits and any shortfall are settled atomically. A shortfall
adds to the outstanding debt. Payments for later jobs arrive in the
party's account and can be used to clear debt. The account totals gross
contract pay and the acceptance, settlement and damage charges. Other
purchases and recruitment fees appear in the normal C-bill balance.

```json
{"id":"copper:settle","op":"contract","contract":"copper:convoy","action":"settle",
 "next":"copper:settled","failure":"copper:missing","unchanged":"copper:closed"}
```

An adventure v6 event can also accept an entry fee, pay a repeatable prize or
exchange the two in a single `payment` command. Set `cost`, `pay`, `next` and
`failure`. The party must have the full cost before the exchange. If funds are
short or the resulting balance would overflow, the party keeps its money and
the event takes `failure`. This changes the C-bill balance only. Use contracts
for posted wages, deductions, loan damage and debt, and `reward` for a payment
that can be claimed once. Put the command after the player's acceptance.

Adventure v6 people can declare starting `health`. Omit it for full health,
or give a value from 1 through ten times the person's constitution. Recruiting
the person copies this initial health into the party. The usual treatment
services and field gear then use their actual injuries.

## Author a tactical encounter

Use **Progression → Named units** to give convoy members and emplacements
individual IDs. In **Groups**, assign each ID to one member of an initial
group. A named record can be prepared before assigning it to a group. A
repair command requires the assignment and a vehicle or mech with a
repair duration. Give the carriers separate waypoint lists and use
ordinary arrival hooks for their dispatches.

* **Repeatable reserve.** Set `reserve: 1`, `stock` and `repeatable: 1`.
  A `reinforce` node fills all the group's slots or takes its failure
  branch. Use round hooks for subsequent waves once every member of the
  previous wave is defeated. Invalid terrain, occupied spawn positions
  and insufficient stock leave the group and stock as they were.
* **Repair.** Define a named unit with `repair_rounds` of 1 to 255.
  `tactical_unit` with `action: "repair"` starts work on a disabled
  unit in a combat hook. Completed rounds tick the repair. It waits
  at one round remaining while the original anchor is blocked. Starting
  a repair that's underway follows `unchanged`. A ready repairable
  unit with no waypoints holds position and can fire.
* **Disable.** The `disable` action takes an active repairable unit out
  of action without counting it as destroyed. That unit can receive
  another repair order. This represents a fault or damage that the
  authored scene can repair. Destruction is final for the named unit.
* **Outcomes.** `unit_state` gives the state of an individual member.
  A carrier at its last waypoint is `arrived` and can still be attacked
  before the battle ends. Surviving arrivals and casualties carry into
  the campaign. Other survivors are `withdrawn`. After a retreat they
  keep position, route progress, hull damage, critical damage and ammo.
  Re-entry searches up to four half-tiles around a survivor's position.
  A completed fight sends unarrived survivors to their authored rally points.

There are 32 named tactical unit records per campaign. Combat retains
12 non-party slots, including each reserve group's deployed wave capacity.
The same group can fill its slots repeatedly. Stock can exceed 12 and
remains spent if the player leaves. Unnamed wave survivors give way to a
fresh wave when the encounter restarts and the group deploys again.
A rebuilt emplacement starts with the condition in its definition.
Heat and held combat orders are local to an encounter. These rules are
enough to stage a multi-wave fight and convoy aftermath. Campaign siege
balance and a general repair economy for independently roaming units
remain outside this trial.

## Queries, authoring and saves

Use `check` with the following conditions. All ID arguments are stable
project IDs. Match state names with `eq` or `ne`.

| Condition | ID and value |
| --- | --- |
| `contract` | Contract ID and `offered`, `active`, `paid` or `abandoned` |
| `loan_charge` | Contract ID and current or settled damage charge |
| `debt`, `earnings`, `deductions` | Number, with no ID |
| `owns`, `recruited` | Mech definition or person ID and 0 or 1. Loaned bays are excluded from `owns`. |
| `unit_state` | Tactical unit ID and `ready`, `active`, `arrived`, `destroyed`, `disabled` or `withdrawn` |
| `repair_left` | Tactical unit ID and countdown in rounds |

Lua can read `game.contract(id)` for state and charge,
`game.account()` for debt, gross pay and deductions, and
`game.tactical_unit(id)` for state and repair countdown. Return a declared
continuation to perform a game action. The command and editor use the same
native checks.

The revisioned authoring API accepts `object.put`, `object.patch` and
`object.remove` for `contracts` and `tactical_units`. Inspect their
budgets in `author.py inspect`. The scenario runner exposes the ledger and
unit state in `progress`. A `battle` step can use `until_event` to hold
at a named combat hook for an assertion, choice or checkpoint. For example,
the next-wave check uses these steps.

```json
[
  {"op":"battle","control":"computer","until_event":"copper:wave-arrival"},
  {"op":"assert","stock":"copper:reserve","value":10},
  {"op":"checkpoint","name":"next-wave"}
]
```

Campaigns opt into save v56 by using progression definitions, commands,
conditions or repeatable reserves. The `BTPu` payload appends 1,636 bytes
to the v55 living world layout. A full project save is 27,692 bytes and
binds to the exact compiled package. The extension stores debt and 32
damage charges as little-endian 32-bit fields, contract states, loan bays,
tactical states, repair countdowns and 32 condition records. Each
condition record stores position, waypoint, health or armour and
structure, actuator and system damage, ammunition and destroyed components.
Keep a released campaign revision alongside its saves.

[Reproduce the Copper Line checks](TESTING.md#m6-batch-5)
