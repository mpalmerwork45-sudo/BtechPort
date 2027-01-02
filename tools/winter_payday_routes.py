"""WQ05 route plan. Every checkpoint comes from an ordinary new campaign."""

from winter_maps import ORIGIN, key
from winter_payday_story import JENNER
from winter_routes import PIC, READ, here, overhead, pick, press, see, visit


def walk(x, y):
    return dict(op="walk", world=key("antias"), at=[2*(ORIGIN[0]+x),2*(ORIGIN[1]+y)])


def scene(name, **fields):
    return see(event=key(name), **fields)


def variable(name, value, **fields):
    return see(variable=key(name), value=value, **fields)


def bout(control="hold", **fields):
    return dict(op="battle", control=control, **fields)


def capture(name, **fields):
    return [scene(name, **fields), PIC]


def plan(params):
    from winter_routes import plan as first_shift
    original = first_shift(params)
    checkpoints = [s for s in original["checkpoints"] if s["id"] in
                   ("maker", "street", "desk", "fork", "keys", "counterfoil", "paid", "post-yard", "postmark", "wind-post")]
    cases = []
    base = params["starting_credits"]
    due = base+480

    def save(name, after, *steps):
        checkpoints.append(dict(id=name, after=after, steps=list(steps)))

    def case(name, title, checkpoint, event, *steps):
        cases.append(dict(id=name,name=title,checkpoint=checkpoint,event=key(event),steps=list(steps)))

    def enter_freight():
        return [pick("Go outside"), *visit("freight-room-door"), pick("Captain Kade"), pick("Take the rescue"), READ]

    def leave_freight():
        return [pick("Leave"), *visit("shop"), pick("Find more work")]

    def last_pay(name, credits):
        return [*visit("freight-room-door"), pick("Captain Kade"),
                *capture(name, credits=credits, earnings=625, deductions=25,
                         contract=key("last-light"),contract_status="paid"),
                READ, pick("Captain Kade"), scene(name, credits=credits), READ]

    def load_barrel():
        return [pick("Ask for the barrel"),pick("Guide the load"),READ]

    def practical():
        return [*visit("three"),pick("Help at the bench"),pick("Undo the coupling"),READ,
                pick("Bleed the line first")]

    def range_from_shed():
        return [pick("Leave"), *visit("observation-door"), pick("Find Shed Three"),
                *capture("ridge-explain"), READ, pick("Go outside"), *visit("range-door")]

    def field_treatment():
        # Zero is Return; settings and inspection sit above Heal when the
        # party is on foot and owns no machine. Space selects it in SDL.
        return [press("menu"),press("down",3),press("accept"),PIC,press("accept")]

    save("last-order", "paid", *enter_freight(), *visit("scout-low"), *capture("scout-choice"))
    save("last-person", "last-order",
         pick("Cut the sled free"), *capture("rescue-person-result"), READ,
         variable("scout-result",1), *last_pay("last-person-slip",due+216))
    save("range-qualified","paid",pick("Go outside"),*practical(),
         *capture("practical-stamp",credits=due+48), READ,
         pick("Leave"),*visit("range-door"),*capture("range-menu"))
    save("drill-live","range-qualified",pick("Supervised pass"),pick("Take the Thunderbolt"),
         bout(until_event=key("drill-call")),PIC)
    save("paint-debt","paid",pick("Go outside"),*visit("repair-door"),pick("Ask about clean paint"),
         pick("Take the inspection"),pick("Full load - risk 900"),*capture("paint-crack"),
         READ,*capture("repair-desk",credits=max(0,due-876),debt=max(0,876-due)),pick("Leave"))
    save("college-tractor","paid",pick("Go outside"),*visit("three"),
         pick("Ask Mara to join"),pick("Hire Mara for 30"),READ,pick("Leave"),
         *visit("winch-door"),pick("Ask a fitter"),*capture("tractor-shortcut"),press("accept"),
         *capture("tractor-running"),READ,variable("tractor-ready",1,credits=due-30))

    case("three-paydays","Solo pilot, three wages and supper","last-person","supper-ready",
         *leave_freight(), *load_barrel(),
         # Walk the road in successive legs through its visible markers.
         walk(24,31), walk(24,7), PIC, walk(62,7), walk(62,24), PIC,
         press("right",68),PIC,*capture("switchback"),READ,walk(106,24),walk(106,10),
         *visit("gun-shed"), *capture("barrel-receipt",credits=due+552,earnings=975,deductions=39),
         READ, *range_from_shed(), scene("range-short"),pick("Buy ticket for 100"),READ,
         *visit("range-door"),pick("Supervised pass"),pick("Take the Thunderbolt"),
         bout(),*capture("drill-finish",battle_outcome="win",owned_mechs=0,party_count=1),READ,
         pick("Leave the range"), *visit("split-pin-door"),pick("Stay for supper"),
         *capture("supper-ready",credits=due+452,earnings=975,deductions=139),READ,
         variable("had-supper",1),*visit("gate"),*capture("gate-tomorrow"),READ,
         *visit("split-pin-door"),scene("supper-cleared",credits=due+452),READ)
    case("leave-the-sled","Kade pays for the pilot once","last-person","last-person-slip",
         pick("Captain Kade"),scene("last-person-slip",credits=due+216),READ,
         pick("Talk to the driver"),*capture("sima-offer"),pick("Give her time"),pick("Leave"))
    case("take-the-sled","Leave the pilot, deliver the equipment","last-order","last-sled-slip",
         pick("Pull out the sled"),READ,*last_pay("last-sled-slip",due+168),
         pick("Talk to the driver"),*capture("sima-empty"),READ,pick("Leave"))
    case("rescue-failure","The second pull fails and the retainer still settles","last-order","last-empty-slip",
         pick("Try both by hand"),PIC,pick("Keep pulling both"),READ,
         variable("scout-result",4),*last_pay("last-empty-slip",due+120),pick("Leave"),
         *visit("scout-low"),*capture("scout-quiet"),READ)
    case("two-lines","The winch can take the pilot and the equipment","college-tractor","last-both-slip",
         *visit("freight-room-door"),pick("Captain Kade"),pick("Take the rescue"),READ,
         walk(24,7),walk(60,7),walk(60,-10),PIC,*visit("scout-high"),pick("Use Teo's tractor"),
         *capture("rescue-both-result"),READ,variable("scout-result",3),
         see(changed=key("raised-scout"),value=1),see(changed=key("raised-skid"),value=1),
         *last_pay("last-both-slip",due+234),pick("Leave"),*visit("range-door"),scene("range-menu"))
    case("short-grade","A fitter opens the short barrel grade","college-tractor","barrel-receipt",
         *visit("shop"),pick("Find more work"),*load_barrel(),
         walk(24,7),walk(62,7),walk(62,23),press("down",4),press("right",40),press("up",24),
         *capture("cut-offer"),pick("Rig a safe pull"),*capture("cut-crossing"),READ,
         variable("barrel-route",2),*visit("gun-shed"),*capture("barrel-receipt",credits=due+306),READ)
    case("field-surgery","Hire the wounded driver and use Iona's surgery kit","last-person","iona-hired",
         pick("Talk to the driver"),pick("Hire Sima for 25"),READ,pick("Leave"),
         *visit("dispensary"),pick("Talk to Iona"),pick("Hire Iona for 45"),
         *capture("iona-hired",party_count=3,person=key("sima"),health_min=27),READ,
         pick("Buy surgery kit - 375"),READ,pick("Leave"),
         *field_treatment(),see(person=key("sima"),health_min=28,credits=due-229),PIC)
    case("clinic-invoice","Pay for treatment only when someone is hurt","last-person","clinic-treated",
         pick("Talk to the driver"),pick("Hire Sima for 25"),READ,pick("Leave"),
         *visit("dispensary"),pick("Treatment for 25"),
         *capture("clinic-treated",person=key("sima"),health_min=90,credits=due+166),READ,
         pick("Treatment for 25"),scene("clinic-fine",credits=due+166),READ,pick("Leave"))
    case("penniless-tally","A 900 bill produces debt and the tally still pays","paint-debt","tally-slip",
         *visit("broker-door"),pick("Read my account"),pick("Settle the debt"),
         scene("yard-short" if due<876 else "yard-even"),READ,pick("Leave"),
         *visit("shop"),pick("Find more work"),pick("Tally stock for 50"),
         pick("Count one crate"),*capture("tally-slip",credits=max(0,due-876)+48,debt=max(0,876-due)),
         READ,pick("Tally stock for 50"),pick("Count one crate"),
         scene("tally-slip",credits=max(0,due-876)+96),READ,
         variable("had-supper",0),see(changed=key("shed-scar-0"),value=0))
    if due < 878:
        cash, debt = max(0,due-876)+48, max(0,876-due)
        case("free-range","A broke pilot can qualify and practise without a stake","paint-debt","range-no-stake",
             *practical(),READ,pick("Leave"),*visit("range-door"),
             pick("Bout with Teo"),pick("Put down the stake"),
             *capture("range-no-stake",credits=cash,debt=debt,owned_mechs=0),READ,
             pick("Supervised pass"),pick("Take the Thunderbolt"),bout("retreat"),READ,
             scene("range-menu",credits=cash,debt=debt,party_count=1))
    case("clean-paint","Test gently, record the crest and return the machine","paid","paint-fine",
         pick("Go outside"),*visit("repair-door"),pick("Ask about clean paint"),pick("Take the inspection"),
         see(owned_mechs=1,credits=due),pick("Low load, copy crest"),
         *capture("paint-fine",credits=due+24,owned_mechs=0,debt=0),READ,
         pick("Ask about clean paint"),scene("paint-fine",credits=due+24),READ,
         variable("freight-crest",1))
    case("drill-resume","Save during the drill and see the marshals take the line","drill-live","drill-signal",
         bout(until_event=key("drill-signal")),PIC,bout(),
         *capture("drill-finish",battle_outcome="win",credits=due+48,owned_mechs=0,party_count=1),
         READ,see(objective=key("range-visit"),status="complete"),pick("Leave the range"))
    case("repeat-bouts","Withdraw from two bouts, then use the range again","range-qualified","teo-bout-loss",
         pick("Bout with Teo"),pick("Put down the stake"),bout("retreat"),READ,
         see(credits=due-2,battle_outcome="retreat",owned_mechs=0),
         pick("Bout with Vondra"),pick("Put down the stake"),bout("retreat"),READ,
         see(credits=due-102,battle_outcome="retreat",owned_mechs=0),
         pick("Supervised pass"),pick("Take the Thunderbolt"),bout("retreat"),READ,
         scene("range-menu",credits=due-102))
    case("range-clock","An open afternoon and a loss leave the yard quiet","range-qualified","teo-bout-loss",
         pick("Bout with Teo"),pick("Put down the stake"),bout(),
         *capture("teo-bout-loss",battle_outcome="loss",credits=due-2,owned_mechs=0,party_count=1),READ,
         pick("Leave the range"),*overhead(),walk(95,24),walk(62,24),
         variable("had-supper",0),see(changed=key("shed-scar-0"),value=0))
    case("thunderbolt-win","Pilot the loan in a paid bout","range-qualified","teo-bout-win",
         pick("Bout with Teo"),pick("Put down the stake"),bout("computer"),
         *capture("teo-bout-win",battle_outcome="win",credits=due+238,owned_mechs=0),READ)
    case("buy-and-fix","Own and service the Jenner after two wages","last-person","bay-rearm-done",
         pick("Leave"),*visit("shop"),pick("Find more work"),*load_barrel(),
         walk(24,31),walk(24,7),walk(62,7),walk(62,24),
         press("right",68),*capture("switchback"),READ,walk(106,24),walk(106,10),
         *visit("gun-shed"),READ,pick("Leave"),
         *visit("broker-door"),pick("Ask about the wreck"),pick("Buy the wreck for 650"),
         *capture("wreck-receipt",credits=due-98,mech=JENNER,ammo_max=0),READ,
         pick("Ask about the wreck"),scene("wreck-sold"),READ,pick("Leave"),
         *visit("repair-door"),pick("Repair fleet for 60"),*capture("bay-repair-done",credits=due-158),READ,
         pick("Fill bins for 35"),*capture("bay-rearm-done",credits=due-193,mech=JENNER,ammo_min=1),READ,
         pick("Repair fleet for 60"),scene("bay-sound",credits=due-193),READ,
         pick("Leave"),*visit("range-door"),pick("Buy ticket for 100"),READ,
         *visit("range-door"),pick("Supervised pass"),pick("Take the Thunderbolt"),
         bout("retreat"),READ,scene("range-menu",credits=due-293,owned_mechs=1,party_count=1),
         see(mech=JENNER,armor_min=64,armor_max=64,ammo_min=25,ammo_max=25))
    case("night-water","Read the float and keep the infirmary supplied","street","water-clinic",
         *visit("pipe-end-door"),pick("Ask about night water"),pick("Take the night shift"),READ,
         *visit("chain-nine-door"),READ,*visit("pipe-end-door"),pick("Ask about night water"),
         pick("Take the night shift"),pick("Keep the clinic tap"),
         *capture("water-clinic",credits=base+72,earnings=75,deductions=3),READ,
         pick("Ask about night water"),scene("water-clinic",credits=base+72),READ,pick("Leave"))
    case("mapper-bore","Use the issued Mapper to chart a new Antias sector","wind-post","survey-reread",
         # Follow the actual postal run to earn the instrument, then bring
         # the bore's position to Pipe End. The field remains walkable solo.
         *next(c["steps"] for c in original["cases"] if c["id"]=="mapper"),
         *visit("survey-bore-door"),pick("Record the old bore"),READ,pick("Leave the hut"),
         see(discovered=dict(world=key("antias"),at=[560,630],seen=1)),*overhead(),
         *visit("pipe-end-door"),pick("Ask about the old bore"),
         *capture("survey-reread",credits=base+96),READ,
         pick("Ask about the old bore"),scene("survey-reread",credits=base+96),READ,pick("Leave"))
    return dict(format=original["format"],max_seconds=300,max_ticks=90000,checkpoints=checkpoints,cases=cases)
