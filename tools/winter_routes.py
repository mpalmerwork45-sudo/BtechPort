"""Ordinary player inputs for The Long Walk and every first-shift invoice."""

from campaign_routes import FORMAT
from winter_maps import key, ORIGIN, START, TRUCK

PIC = dict(op="capture")
READ = dict(op="pages")
ENTER = dict(op="enter")


def press(action, repeat=1):
    return dict(op="input", action=action, repeat=repeat)


def pick(label):
    return dict(op="choose", label=label)


def see(**fields):
    return dict(op="assert", **fields)


def here(x, y):
    return see(world=key("antias"), world_at=[(ORIGIN[0]+x)*2, (ORIGIN[1]+y)*2],
               phase="exploration")


def visit(name):
    return [dict(op="walk", entrance=key(name)), ENTER]


def turn_to_clinic():
    # The first turn is a landmark. Replay these exact keys again on the
    # private winter street without consulting its door IDs or map overlay.
    return [press("left", 14), PIC, press("up", 10), PIC, press("left", 4),
            see(phase="entry"), PIC, ENTER]


def plan(p):
    base = p["starting_credits"]
    checkpoints, cases = [], []

    def save(name, steps, after=None):
        checkpoints.append(dict(id=name, steps=steps, **({"after": after} if after else {})))

    def case(name, title, start, event, steps):
        cases.append(dict(id=name, name=title, checkpoint=start, event=key(event), steps=steps))

    def receipt(damage):
        return [press("accept"), see(event=key("audit")), press("accept"), PIC,
                see(event=key("print-charge" if damage else "print-sound"),
                credits=base + (445 if damage else 480), earnings=500, deductions=55 if damage else 20,
                contract=key("loan"), contract_status="paid", owned_mechs=0),
                READ, see(event=key("office"))]

    def back_to_shop(distance):
        return [press("down", distance), see(event=key("return")),
                READ, here(24, 35), PIC, press("down", 22), here(24, 46), PIC,
                *visit("shop"), see(event=key("hand-in"))]

    def recall(other):
        return [pick("Talk to Bryan"), see(event=key("remember-"+other)), PIC,
                READ, see(event=key("office"))]

    opening = [PIC]
    for page in ("orbit", "flats", "licence", "summer", "chit", "first-steps"):
        opening.extend([press("accept"), see(event=key(page)), PIC])
    save("street", [*opening, READ, here(*START), PIC])
    save("desk", [*turn_to_clinic(), see(event=key("clinic")), PIC, pick("Take the stamped chit"), PIC, READ,
                  *visit("shop"), see(event=key("offer")), PIC], "street")
    save("fork", [pick("Ride out with Bryan"), READ, pick("Wind back the camera"), READ,
                  pick("A left sole plate"), READ, pick("Start the Shadow Hawk"), READ,
                  here(*TRUCK), see(owned_mechs=1, credits=base), PIC, press("down", 8),
                  see(event=key("fork")), PIC], "desk")
    save("lip", [pick("Leave the timber"), press("down", 10), see(event=key("lip")), READ,
                 here(24, 20), PIC, press("down", 8), see(event=key("risk"))], "fork")
    # Capture both bearings and the approach to Recovery without a pathfinder.
    # Turning back onto the joint after a safe crossing must not bill us again.
    save("keys",
         [pick("Brace the foot"), READ, press("down", 10), READ, PIC,
          press("down", 8), see(event=key("creak")), READ, PIC,
          press("down", 12), here(24, 30), PIC, press("up", 10), here(24, 25), PIC,
          press("down", 20), see(event=key("return")), READ, PIC,
          press("down", 8), PIC, press("down", 14), here(24, 46), PIC,
          press("right", 10), here(29, 46), PIC, press("up", 6), see(phase="entry"), PIC,
          ENTER, see(event=key("hand-in")), PIC], "fork")
    # Stop as soon as the contracts finish, before acknowledging Bryan.
    # The retry case walks the same path without this interruption.
    save("counterfoil", [pick("Hand over the keys"), see(event=key("walked-home"),
         credits=base+480, owned_mechs=0)], "keys")
    save("paid", receipt(False), "counterfoil")

    case("refuse", "Decline and sign later", "desk", "offer",
         [pick("Maybe later"), READ, *visit("shop"), pick("Read the ticket"), READ,
          see(event=key("offer"), credits=base), pick("Ride out with Bryan"), READ,
          pick("Try the actuator"), READ, pick("Wind back the camera"), READ,
          pick("A new actuator"), READ, pick("A left sole plate"), READ,
          pick("Start the Shadow Hawk"), READ, see(owned_mechs=1, variable=key("camera"), value=1)])
    case("tow", "Recover by tractor", "fork", "fork",
         [pick("Call the tractor"), READ, *visit("shop"), pick("Hand over the keys"),
          *receipt(False), see(variable=key("towed"), value=1), *recall("tow")])
    # Walk the borrowed Hawk beyond the northern edge, then double back
    # to the same choice. Leaving the timber does not commit to the bridge.
    case("haul", "Cross the salt pan and take the eastern haul road", "fork", "fork",
         [pick("Leave the timber"), press("up", 12), here(24, 9), PIC,
          press("up", 22), here(24, -2), PIC, press("up", 16), here(24, -10), PIC,
          press("up", 16), here(24, -18), PIC, press("up", 10), here(24, -23), PIC,
          press("down", 66), here(24, 10), PIC, press("down", 10), see(event=key("fork")),
          pick("Leave the timber"), press("down", 4), press("right", 20), here(34, 17), PIC,
          press("down", 14), see(event=key("oreg")), READ, here(34, 24), PIC,
          press("down", 12), press("left", 20), here(24, 30), *back_to_shop(10),
          pick("Hand over the keys"), *receipt(False), see(variable=key("detour"), value=1),
          *recall("haul")])
    case("damage", "Collect a reduced wage after a split", "lip", "risk",
         [pick("Force it across"), pick("Walk it home"), *back_to_shop(22),
          pick("Check the invoice"), see(event=key("costly")), READ,
          pick("Hand over the keys"), *receipt(True), see(variable=key("split"), value=1),
          *recall("split")])
    case("damaged-tow", "A tow keeps an existing charge", "lip", "risk",
         [pick("Force it across"), pick("Signal for a tow"), READ, *visit("shop"),
          pick("Hand over the keys"), *receipt(True), see(variable=key("towed"), value=1)])
    case("back", "Leave the joint and return to brace", "lip", "risk",
         [press("cancel"), here(24, 17), press("up"), pick("Brace the foot"), READ,
          press("down", 7), READ, press("down", 8), see(event=key("creak"))])
    case("clean", "Brace the foot and settle", "keys", "hand-in",
         [pick("Check the invoice"), see(event=key("clean")), READ,
          pick("Hand over the keys"), *receipt(False), see(variable=key("braced"), value=1)])
    case("retry", "Keep the keys and come back", "keys", "hand-in",
         [pick("Keep the keys for now"), *visit("shop"), pick("Hand over the keys"), *receipt(False)])
    case("repeat", "Read the slip after reloading and revisit Mara", "paid", "office",
         [pick("Why four per cent?"), READ, pick("Go outside"), *visit("shop"),
          *recall("brace"), pick("Read the pay slip"), READ, pick("Go outside"), *visit("clinic"),
          see(event=key("better"), credits=base+480, earnings=500, owned_mechs=0), PIC])
    case("ticket", "Reserve a heavy exactly once", "paid", "mess",
         [pick("Go outside"), *visit("mess"), PIC, pick("Ask about the Colonel"), READ,
          pick("Keep my money"), see(credits=base+480), *visit("mess"),
          pick("Buy ticket for 100"), READ, *visit("mess"),
          see(event=key("holder"), credits=base+380, deductions=120,
              contract=key("ticket"), contract_status="paid"), READ, PIC])
    case("camp", "Leave the camp and sign back in", "desk", "inspect",
         [pick("Ride out with Bryan"), READ, pick("Stay at the camp"), READ,
          *visit("camp"), READ, pick("Truck back to town"), *visit("shop"),
          pick("Ride out with Bryan"), READ, see(event=key("inspect"), owned_mechs=0)])
    # Cross the southern map boundary on foot and follow the lane back.
    case("yard", "Visit the pumps, sheds and north gate", "street", "clock",
         [press("right", 8), press("down", 32), here(24, 62), PIC,
          press("down", 10), here(24, 67), PIC, press("down", 8), here(24, 71), PIC,
          press("left", 10), here(19, 71), PIC, press("right", 10), press("up", 50),
          here(24, 46), PIC, *visit("three"), see(event=key("clock")), READ,
          *visit("two"), see(event=key("stores")), pick("Read the yard book"), see(phase="hangar"), PIC,
          press("cancel"), pick("Leave him to it"),
          *visit("pump"), see(event=key("fuel")), READ,
          *visit("gate"), see(event=key("gate-post")), READ])
    case("town", "Early visits and an unsigned chit", "street", "clinic",
         [press("right", 18), here(29, 46), PIC, press("up", 6), see(phase="entry"),
          press("cancel"), see(phase="exploration", credits=base), PIC, press("down", 4),
          *visit("shop"), see(event=key("missing")), READ, *visit("mess"), READ,
          *visit("clinic"), pick("Ask about the hand"), READ, see(event=key("desk")), PIC,
          pick("Ask about the job"), READ, see(event=key("desk")),
          pick("Leave"), *visit("clinic"), pick("Take the stamped chit"), READ,
          *visit("clinic"), see(event=key("signed"), credits=base), READ])
    # Walk the high road to another settlement, return along the low road
    # and read the float. Keep the result in a real remote save slot.
    save("water-office", [press("right", 8), press("down", 50), here(24, 71),
         press("right", 176), here(112, 71), PIC, press("up", 6), ENTER,
         see(event=key("water-desk")), pick("Ask about the line"), READ], "street")
    save("gauge", [press("down", 5), press("right", 12), press("down", 32), here(118, 87), PIC,
         press("left", 100), here(68, 87), press("up", 6), ENTER, READ,
         see(variable=key("gauge-read"), value=1), PIC], "water-office")
    case("reading", "Carry a reading back to Pipe End", "gauge", "water-thanks",
         [press("down", 5), press("left", 12), press("up", 32), here(62, 71),
          press("right", 100), press("up", 6), ENTER, pick("Give a gauge reading"),
          see(event=key("water-thanks"), credits=base+30, earnings=0), PIC, READ,
          press("down"), press("up", 2), ENTER, pick("Give a gauge reading"),
          see(event=key("water-again"), credits=base+30), READ,
          press("down", 5), press("left", 176), press("up", 50), here(24,46), PIC])
    # Actual menu and movement keys, with no route planner. Cross both
    # sector edges and hit a doorway partway through the four-step stride.
    for index, stride in enumerate((1, 2, 4)):
        steps = [press("menu"), press("down"), press("accept"), press("accept")]
        if index:
            steps.append(press("down", index))
        steps.extend([press("accept"), press("right", 4//stride), press("up", 4//stride),
                      here(22, 44), press("down-right", 8//stride), here(26, 48),
                      press("up-left", 4//stride), here(24, 46), PIC,
                      press("right", 4//stride), press("up-right", (6+stride-1)//stride),
                      see(phase="entry"), PIC, ENTER, see(event=key("missing")), READ])
        case(f"steps-{stride}", f"Diagonal junction and door at pace {stride}",
             "street", "missing", steps)
    return dict(format=FORMAT, max_ticks=90000, checkpoints=checkpoints, cases=cases)
