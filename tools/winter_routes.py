"""Ordinary player inputs for the first shift, the pipe road and the postal reel."""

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
    # Follow the first corner on either planet with the same movement keys.
    return [press("left", 14), PIC, press("up", 10), PIC, press("left", 4),
            see(phase="entry"), PIC, ENTER]


def overhead():
    return [press("menu"), press("up"), press("accept"), PIC, press("cancel")]


def postal_routes(base, save, case):
    # Locations are whole tiles from the winter yard. Assertions use the
    # player's actual planetary position, including beyond city boundaries.
    def leden(x, y):
        return see(world=key("leden"), world_at=[(704+x)*2, (688+y)*2], phase="exploration")

    def door(event, distance=6):
        return [press("up", distance), see(phase="entry"), PIC, ENTER, see(event=key(event)), PIC]

    def bearings(x, y):
        return [leden(x, y), PIC]

    def sit(invitation="survey-offer"):
        return [pick("Try the survey trainer"), see(event=key(invitation)), PIC,
                pick("Sit at the viewer"), see(event=key("post-revisit" if invitation=="survey-repeat" else "post-arrival")), PIC, READ, leden(*START)]

    back_lane = [press("left", 10), *door("viewer-desk")]
    yard_to_desk = [press("right", 8), press("down", 20), *back_lane]
    road_to_desk = [press("up", 22), *bearings(24, 56), *back_lane]
    high_road = [press("right", 8), press("down", 42), *bearings(24, 67),
                 press("right", 40), *bearings(44, 67)]
    copy_wind = [pick("Copy the wind reading"), see(event=key("west-wind")), PIC, READ,
                 see(variable=key("wind-reading"), value=1)]
    file_card = [pick("File the route card"), see(event=key("filed-card"),
                 objective=key("postal-run"), status="complete"), PIC, READ]
    stop_reel = [pick("Stop the reel"), see(event=key("off-reel")), READ, here(19, 54),
                 see(credits=base, deductions=0, earnings=0, owned_mechs=0)]

    save("post-yard", [press("right", 8), press("down", 20), press("left", 10),
         *door("stores"), pick("Try the survey trainer"), pick("Leave the reel"),
         see(event=key("stores"), objective=key("postal-run"), status="inactive"),
         *sit(), see(objective=key("postal-run"), status="active", credits=base),
         *overhead()], "street")
    save("postmark", [*high_road, press("right", 26), *bearings(57, 67),  # snow fences
         press("right", 22), *bearings(68, 67), *overhead(),              # rail signal
         press("right", 120), *bearings(128, 67), press("right", 16), *bearings(136, 67),
         *door("post-office"), pick("Ask for the postmark"), see(event=key("stamp-first")),
         PIC, READ, see(variable=key("postmark"), value=1)], "post-yard")
    save("wind-post", [press("down", 5), press("right", 12), *bearings(142, 67),
         press("down", 48), *bearings(142, 91), press("left", 108), *bearings(88, 91),
         *door("wind-hut"), *copy_wind, *overhead(),
         see(world=key("leden"), discovered=dict(world=key("leden"), at=[704+88, 688+88], seen=1),
             credits=base, objective=key("postal-run"), status="active")], "postmark")

    case("mail-return", "File the saved reading and revisit the finished reel", "wind-post", "filed-card",
         [press("down", 5), press("left", 88), *bearings(44, 91), press("up", 48),
          *bearings(44, 67), press("left", 40), *bearings(24, 67), *road_to_desk,
          *file_card, *stop_reel, *door("stores", 2), *sit("survey-repeat"), *yard_to_desk,
          pick("File the route card"), see(event=key("file-copy")), PIC, READ, *stop_reel,
          see(objective=key("postal-run"), status="complete", variable=key("chit"), value=0,
              contract=key("loan"), contract_status="offered")])
    case("mail-low-first", "Read the mast first and walk the high road home", "post-yard", "stamp-weather",
         [*high_road, press("down", 48), *bearings(44, 91), press("right", 88),
          *bearings(88, 91), *door("wind-hut"), pick("Find the post office"), READ, *copy_wind,
          press("down", 5), press("right", 108), *bearings(142, 91), press("up", 48),
          *bearings(142, 67), press("left", 12), *door("post-office"),
          pick("Ask for the postmark"), see(event=key("stamp-weather")), PIC, READ,
          press("down", 5), press("left", 136), *bearings(68, 67),
          press("left", 88), *bearings(24, 67), *road_to_desk, *file_card, *stop_reel])
    case("mail-early", "Return with one entry and resume the reel", "postmark", "need-wind",
         [press("down", 5), press("left", 224), *bearings(24, 67), *road_to_desk,
          pick("File the route card"), see(event=key("need-wind")), PIC, READ, *stop_reel,
          *door("stores", 2), *sit(), see(variable=key("postmark"), value=1),
          see(variable=key("wind-reading"), value=0, objective=key("postal-run"), status="active")])
    case("mail-aid", "Take the infirmary corner and stop an empty reel", "post-yard", "winter-call",
         [*turn_to_clinic(), see(event=key("winter-call"), variable=key("chit"), value=0), PIC, READ,
          press("right", 3), press("down", 10), press("right", 22), *bearings(24, 46),
          press("down", 20), *back_lane, pick("File the route card"), see(event=key("need-postmark")),
          READ, pick("Read the bearings"), PIC, READ, *stop_reel])
    # A hidden corner of the current sector becomes charted only on issuing
    # the physical Mapper. Keep the map on Leden and on Antias independent.
    case("mapper", "Earn the college Mapper and survey an Antias sector", "wind-post", "mapper-packed",
         [press("down",5),press("left",88),press("up",48),press("left",40),*road_to_desk,
          *file_card,*stop_reel,*door("stores",2),
          see(discovered=dict(world=key("antias"),at=[450,570],seen=0)),
          pick("Ask about the Mapper"),see(event=key("mapper-packed"),credits=base,
              discovered=dict(world=key("antias"),at=[450,570],seen=1)), PIC,READ,
          pick("Ask about the Mapper"),see(event=key("mapper-owned"),credits=base),READ,
          pick("Leave him to it"),*overhead()])
    case("mail-loan", "Bring back Recovery's loan before using the trainer", "keys", "survey-keys",
         [pick("Keep the keys for now"), *visit("two"), pick("Try the survey trainer"),
          see(event=key("survey-keys"), world=key("antias"), credits=base,
              contract=key("loan"), contract_status="active", owned_mechs=1,
              objective=key("postal-run"), status="inactive"), PIC, READ,
          pick("Leave him to it"), *visit("shop"), see(event=key("hand-in"))])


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

    save("maker", [see(event=key("maker")), PIC])
    opening = [press("accept"), see(event=key("opening")), PIC,
               press("accept"), see(event=key("begin")), PIC,
               press("accept"), see(event=key("orbit")), PIC]
    for page in ("flats", "licence", "summer", "chit", "first-steps"):
        opening.extend([press("accept"), see(event=key(page)), PIC])
    save("street", [*opening, READ, here(*START), PIC], "maker")
    case("title-slots", "Open Continue, cancel the slot chooser and start", "maker", "continue",
         [press("cancel"), see(event=key("opening")), press("cancel"), see(event=key("begin")),
          pick("Continue"), see(phase="load"), PIC, press("down", 5), PIC, press("cancel"),
          see(event=key("begin")), pick("New game"), see(event=key("orbit")), press("cancel"),
          see(event=key("summer")), READ, here(*START)])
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
          *visit("two"), see(event=key("stores")), pick("Check the storage bays"), see(phase="hangar"), PIC,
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
    case("pipe-low-first", "Visit Chain Nine first and return by the high pipe road", "street", "water-thanks",
         [press("right", 8), press("down", 50), here(24, 71), press("right", 76), here(62, 71),
          press("down", 32), here(62, 87), press("right", 12), here(68, 87), PIC,
          press("up", 6), ENTER, see(event=key("gauge-float")), READ, *overhead(),
          press("down", 5), press("right", 100), here(118, 87), press("up", 32), here(118, 71),
          press("left", 12), press("up", 6), ENTER, pick("Give a gauge reading"),
          see(event=key("water-thanks"), credits=base+30), READ, *overhead(),
          press("down", 5), press("left", 176), press("up", 50), here(24, 46), PIC])
    postal_routes(base, save, case)
    case("medical-rolls","Buy the two medical rolls after payday","paid","get-surgery-packed",
         [pick("Go outside"),*visit("dispensary"),pick("Buy MedKit - 75"),
          see(event=key("get-medkit-packed"),credits=base+405),READ,
          pick("Buy surgery kit - 375"),see(event=key("get-surgery-packed"),credits=base+30),PIC,READ,
          pick("Buy surgery kit - 375"),see(event=key("kit-owned"),credits=base+30),READ,
          pick("Buy MedKit - 75"),see(event=key("kit-owned"),credits=base+30),READ,pick("Leave")])
    if base<75:
        case("medical-credit","Ask at the dispensary before the first wage","street","kit-short",
             [*visit("dispensary"),pick("Buy MedKit - 75"),see(event=key("kit-short"),credits=base),
              READ,pick("Leave"),see(phase="exploration")])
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
