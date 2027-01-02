"""The first shift at Dry Creek. Emit editable v6 events and journal entries."""

from winter_maps import key, at, START, TRUCK, APRON

HAWK = "chi-expanded:shadow-hawk-shd-2h"

NOTES = {
    "opening": "Held title. Space starts the prologue. Esc goes to the job.",
    "orbit": "Establish the planet, season and salt flats from orbit.",
    "flats": "The trade that keeps Dry Creek alive.",
    "licence": "The pilot needs a first wage. Bryan is hiring.",
    "first-steps": "Landmarks, directions and how to find them again.",
    "clinic-door": "Return to the same desk before or after delivering the Hawk.",
    "clinic": "Mara needs a signature. Collecting the chit opens Recovery.",
    "desk": "Mara waits for questions after the nurse stamps the chit.",
    "recovery": "Check the chit, resume a job or reprint an existing receipt.",
    "offer": "Review the ticket or take the truck to the salt camp.",
    "camera": "Bryan teaches the camera comparison used later on Leden.",
    "diagnosis": "Compare a cracked plate with an actuator fault. A mistake is recoverable.",
    "fork-rules": "Brace the foot or choose either road. A revisit still permits bracing.",
    "joint-rules": "Last warning at the bridge. No extra damage without a deliberate choice.",
    "risk": "Risk a fresh split, back out or call the tractor.",
    "gate-rules": "Welcome the returning pilot. This route is optional.",
    "hand-in": "Check the invoice, then give back the borrowed machine.",
    "unload": "Close custody before either payroll contract can be accepted.",
    "invoice": "Select one of two mutually exclusive wages. Re-entry is safe.",
    "recall": "Bryan remembers the first shift even after a reload. A tow takes precedence.",
    "mess-door": "Pay once for a future test ticket. The rest of the cash stays yours.",
}


def story(p):
    events = []

    def node(name, op, **fields):
        events.append(dict(id=key(name), op=op, **fields))

    # Keep a speaker in view through questions, answers and return visits.
    bryan = {"summer", "chit", "missing", "offer", "terms", "decline", "camp", "inspect",
             "actuator", "camera", "diagnosis", "wrong", "plate", "hand-in", "costly",
             "clean", "walked-home", "towed-home"}

    def face(name, art):
        if name in bryan:
            art = "bryan"
        if name in {"office", "levy", "teo", "print-sound", "print-charge"}:
            art = "pike"
        return dict(image=key(art)) if art != "none" else dict(portrait="none")

    def say(name, text, nxt="end", art="none"):
        node(name, "say", text=text, next=key(nxt), **face(name, art))

    def ask(name, text, *options, art="none", cancel="end"):
        node(name, "choice", text=text, cancel=key(cancel), **face(name, art),
             options=[dict(label=label, next=key(target)) for label, target in options])

    def test(name, item, yes, no, value=1, kind="variable"):
        node(name, "check", match="all",
             conditions=[dict(kind=kind, id=key(item), value=value, compare="eq")],
             then=key(yes), **{"else": key(no)})

    def act(name, op, nxt, failure="busy", **fields):
        node(name, op, next=key(nxt), failure=key(failure), **fields)

    def mark(name, item, nxt):
        act(name, "variable", nxt, variable=key(item), value=1, action="set", once=0)

    def task(name, job, nxt, state="complete"):
        act(name, "objective", nxt, objective=key(job), state=state)

    def deal(name, job, action, nxt, failure="busy"):
        act(name, "contract", nxt, failure, contract=key(job), action=action, unchanged=key(nxt))

    def ride(name, dest, nxt):
        act(name, "transfer", nxt, map=key("dry-creek"), at=at(dest))

    node("end", "end")
    say("busy", "The foreman waves you clear. Give him some room and try again.")
    # The title and all three plates have one safe skip point. Keep the
    # directions and the first job outside the skippable sequence.
    node("opening", "picture", image=key("opening"), next=key("orbit"), cancel=key("summer"))
    for name, place, detail, text, target in (
        ("orbit", "ANTIAS", "Summer, 3025",
         "Antias is a small, independent world. From orbit its salt flats look like snow. By noon a spanner left out on the salt will burn your hand.", "flats"),
        ("flats", "DRY CREEK", "The yards",
         "The Great Houses fight their wars in giant walking machines called BattleMechs. Dry Creek makes a living putting them back together.", "licence"),
        ("licence", "SHED THREE", "First shift",
         "Yesterday you earned your pilot's licence. Today the college wants its first payment. You show your card to Bryan Sayer, the yard foreman.", "summer"),
    ):
        node(name, "picture", image=key(name), heading=f"{place:<17}{detail:>21}", text=text,
             next=key(target), cancel=key("summer"))
    say("summer", "A ratchet slips. You catch it. Bryan Sayer squints at the date on your new licence. "
        '"Renn, can you walk a Shadow Hawk?" "Yes, sir." "Good. I\'ve got one out on the salt that can\'t."', "chit")
    say("chit", '"Five hundred C-bills to pilot it home. My apprentice Mara cut her hand on its foot. Take this accident chit to the infirmary. I need it stamped before I can give you the keys." He trades you the form for his ratchet.', "first-steps")
    say("first-steps", 'Bryan draws a crooked line on the back of the chit. "West past those two fuel tanks. North up the lane beside Shed 03, then west to the red cross. Bring it back to me at Recovery, Shed 01."', art="form")
    test("clinic-door", "paid", "better", "check-chit")
    test("check-chit", "chit", "signed", "clinic")
    clinic_options = (
        ("Ask about the hand", "hand"), ("Ask about the job", "splinter"),
        ("Take the stamped chit", "file"), ("Leave", "end"))
    ask("clinic", 'The nurse takes the chit. "Mara, which hand did you sign this with?" "The good one." "That\'s a relief. I was going to send you back to the college."',
        *clinic_options, art="mara")
    ask("desk", 'The nurse slides the stamped chit across the desk. Mara has an elbow on it. "Anything else?"',
        *clinic_options, art="mara")
    say("hand", '"Sliced it on a steel shaving. Tell Bryan I get his job if he does it too." Mara flexes her fingers.', "desk", "mara")
    say("splinter", '"They say the ankle motor went. Funny, isn\'t it? All those lovely fat gears, and what came off the thing was flat as a ruler."', "desk", "mara")
    mark("file", "chit", "filed")
    task("filed", "errand", "start-work")
    task("start-work", "sign-on", "signed", "active")
    say("signed", '"She\'ll mend," the nurse says. "The pencil\'s a write-off." Mara points east. "Back down to the main road, then east past the crossroads. Shed 01, by the lone tank. Bryan\'s at the striped door."', art="mara")
    say("better", 'Mara has learned to write with either hand. "Twice the chance of getting paid," she says. "Any news on that foot?"', art="mara")

    test("recovery", "paid", "office", "in-custody")
    test("in-custody", "loan", "hand-in", "unloaded", "active", "contract")
    test("unloaded", "loan", "invoice", "paperwork", "paid", "contract")
    test("paperwork", "chit", "offer", "missing")
    say("missing", '"No stamp, no start. Back west past the two tanks, north around Shed Three. Look for the red cross."')
    ask("offer", 'Bryan pins the accident chit to a test ticket. "Shadow Hawk. Eight kilometres. You bring the left foot back in one piece, we both get to eat."',
        ("Read the ticket", "terms"), ("Ride out with Bryan", "sign"), ("Maybe later", "decline"))
    say("decline", '"Take your time. It hasn\'t gone far since breakfast."')
    say("terms", "Yard rate 500 C-bills. Four per cent to repatriation. A new split costs 35. The old crack is on the sheet. Your signature goes below Major Pike's.", "offer")
    task("sign", "sign-on", "truck")
    ride("truck", TRUCK, "camp")
    say("camp", 'The truck stops beside the crippled Shadow Hawk. Bryan hands you a key. "Her gun camera caught the last two steps. Wind it back and watch that left foot."', "inspect")
    ask("inspect", "The crew blames the actuator, the motor that turns the ankle. The last frame shows a heel print in the salt. Beside it, a sliver of steel.",
        ("Wind back the camera", "read"), ("Try the actuator", "actuator"),
        ("Stay at the camp", "directions"), ("Truck back to town", "ride-home"), cancel="directions")
    say("actuator", "The ankle turns freely. Bryan lets you run it back and forth until you are quite sure of this.", "inspect")
    mark("read", "camera", "camera")
    say("camera", "You line up two frames on a paint chip. The ankle turns the same distance both times. On the second step daylight shows through the sole.", "diagnosis")
    ask("diagnosis", '"If I have to send a truck for one part," Bryan says, "what do I put on it?"',
        ("A new actuator", "wrong"), ("A left sole plate", "plate"),
        ("See the film again", "camera"), cancel="inspect")
    say("wrong", '"A good guess if we were paid by the ton. Look again. Watch the light under the heel."', "camera")
    say("plate", 'Bryan grins. "There\'s a pilot in there somewhere." He pockets the film. The old split is entered against the yard.', "ready")
    ask("ready", "The cab is hot enough to curl the paper on the dash. The start key is in your hand.",
        ("Start the Shadow Hawk", "issue"), ("Stay at the camp", "directions"),
        ("Truck back to town", "ride-home"), cancel="directions")
    say("directions", "The Hawk waits by the road. For Bryan or a ride home, go to the light at the camp hut just east of the truck.")
    ride("ride-home", APRON, "end")
    test("camp-desk", "paid", "off-duty", "camp-loan")
    test("camp-loan", "loan", "tractor", "camp-chit", "active", "contract")
    test("camp-chit", "sign-on", "camp", "visiting", "complete", "objective")
    ask("visiting", "The truck is waiting for a signed test ticket from Recovery.",
        ("Ride back to the yard", "ride-home"), ("Keep walking", "end"))
    say("off-duty", "Somebody has swept the salt from the empty cradle. A heel print remains.")
    # The truck places the player on the road. Starting again at the hut
    # uses the same safe spot so no side of the new machine clips the shed.
    ride("issue", TRUCK, "take-key")
    deal("take-key", "loan", "accept", "lift")
    say("lift", "The Shadow Hawk stands. A loose plate claps once against the heel. Go south to the stack of brown timbers. The road forks there. Bring her home to Recovery, east of the north gate.")

    def on_road(name, target):
        test(name, "loan", target, "end", "active", "contract")

    on_road("fork-rules", "fork-test")
    test("fork-test", "split", "tractor", "check-brace")
    test("check-brace", "braced", "end", "fork")
    ask("fork", "Two sleepers might brace the split. The bridge due south has a raised joint. East at the fork, the longer haul road skirts the creek.",
        ("Brace the foot", "lash"), ("Leave the timber", "end"), ("Call the tractor", "tow"))
    mark("lash", "braced", "timber")
    say("timber", "You lash two short sleepers across the split. A ridiculous boot. It takes the weight.")
    on_road("lip-rules", "check-lip")
    test("check-lip", "crossed", "end", "check-boot")
    test("check-boot", "braced", "boot", "lip")
    say("boot", "The joint stands an inch above the bridge deck. You ease the throttle back and set the timber boot square on the planks.")
    say("lip", "Ahead, a steel lip stands proud of the planks. Cross unbraced and you could split the plate. The haul road turns east back at the fork.")
    on_road("joint-rules", "old-crack")
    test("old-crack", "crack", "check-joint", "end")
    test("check-joint", "crossed", "end", "foot-check")
    test("foot-check", "braced", "safe", "risk")
    # Cancel backs clear of the joint. Re-entering from any direction
    # still has to resolve the hazard before the unbraced pilot can cross.
    ask("risk", "The bare heel catches. One more step will open the crack. A new split costs you 35 C-bills.",
        ("Back to the fork", "back-up"), ("Force it across", "damage"),
        ("Call the tractor", "tow"), cancel="back-up")
    ride("back-up", (24, 17), "end")
    mark("safe", "crossed", "creak")
    say("creak", "The sleepers creak and hold. Straight south through the gate, then east to the striped sill at Recovery.")
    act("damage", "loan_strain", "split-plate", contract=key("loan"), points=1)
    mark("split-plate", "split", "cross")
    mark("cross", "crossed", "bill")
    ask("bill", "A piece of the sole falls into the creek. That's 35 C-bills gone, even if the tractor takes you home. Recovery is south through the gate, then east.",
        ("Walk it home", "end"), ("Signal for a tow", "tow"))
    ask("tractor", "The tractor is standing by. Bryan can winch the Hawk onto a low loader and take you straight to the yard. Any new damage stays on your bill.",
        ("Walk it home", "end"), ("Signal for a tow", "tow"))
    mark("tow", "towed", "winch")
    ride("winch", APRON, "unhook")
    say("unhook", 'The driver eases you off the trailer. "I didn\'t see a thing." Recovery is just north. Walk up to the striped sill.')
    on_road("haul-rules", "haul-check")
    test("haul-check", "detour", "end", "detour")
    mark("detour", "detour", "oreg")
    say("oreg", "The loaded ore trucks have pressed the road quite flat. Stay on it. Turn west at the bend, then south through the north gate.")
    on_road("gate-rules", "check-gate")
    test("check-gate", "gate", "end", "gate")
    mark("gate", "gate", "return")
    say("return", 'Gill waves you in. "My first one came in on its knees." Turn east at the crossroads. Recovery is the striped doorway by the single tank.')

    ask("hand-in", 'Bryan crouches beside the heel. "It came in higher than it went out. I suppose that counts for something."',
        ("Check the invoice", "estimate"), ("Hand over the keys", "return-loan"),
        ("Keep the keys for now", "end"))
    test("estimate", "loan", "clean", "costly", 0, "loan_charge")
    say("clean", "Nothing fresh on the heel. You will clear 480 C-bills after repatriation.", "hand-in")
    say("costly", "The split has run right through. Repatriation takes 20 and a new plate takes 35. You will clear 445 C-bills.", "hand-in")
    task("return-loan", "delivery", "unload")
    deal("unload", "loan", "settle", "invoice")
    # Closing the loan records the actual bill. A reprinted slip reads that receipt.
    mark("invoice", "paid", "welcome-back")
    test("welcome-back", "towed", "towed-home", "walked-home")
    say("towed-home", '"I sent you to walk it," says Bryan. The driver looks away. "You did get it home." He slips a copy of the film into your hand.', "audit")
    say("walked-home", 'Bryan lays the film beside your ticket. "Keep a copy. One day somebody will tell you it never happened."', "audit")
    say("audit", 'Major Pike pulls the pencil out from behind his ear. "Hold on. They charged you for the old crack." He strikes out a line. "The yard can pay for its own mistakes."', "print", "pike")
    test("print", "loan", "print-sound", "print-charge", 0, "loan_charge")
    for wage, plate in (("sound", 0), ("charge", 35)):
        # Pad to a whole 25-character row at a time. Authored strings are
        # printable ASCII, and the player handles the actual wrapping.
        lines = ["DRY CREEK   PAY OFFICE", "Recovery         500",
                 "Repatriation 4%  -20", f"New damage       {'-35' if plate else '  0'}",
                 "--------------------", f"Paid             {480-plate}", "C-bills     O. Pike"]
        say("print-"+wage, "".join(text.ljust(25) for text in lines).rstrip(), "office")
    ask("office", 'You fold the slip around your college bill. Enough for the first instalment, with a little to spare. "Looking for Teo Costa?" Pike nods south. "Night mess. Follow the light round Shed 04."',
        ("Why four per cent?", "levy"), ("Read the pay slip", "print"),
        ("Ask about the test", "teo"), ("Talk to Bryan", "recall"), ("Go outside", "end"))
    say("levy", '"Somebody carries you off in a crate, that fund buys you back." Pike folds the ledger shut. "It was here before I was."', "office")
    say("teo", '"Teo runs the guns at Limekiln. A test ticket gets you a Saturday in somebody else\'s heavy. I\'d wait till after he eats."', "office")
    test("recall", "towed", "remember-tow", "remember-heel")
    test("remember-heel", "split", "remember-split", "remember-road")
    test("remember-road", "detour", "remember-haul", "remember-boot")
    test("remember-boot", "braced", "remember-brace", "remember-film")
    say("remember-tow", 'Bryan nods at the tractor. "Between ourselves, the first time I called him out, he had to pull me out of the cab as well."', "office", "bryan")
    say("remember-split", 'Bryan hands you half a sole. "Expensive paperweight. Next time, put a sleeper under it."', "office", "bryan")
    say("remember-haul", '"Saw your tracks out by the ore trucks," says Bryan. "Took me a month to find that road."', "office", "bryan")
    say("remember-brace", 'Your timber boot is on his bench. Bryan has put a price tag on it. "Already had two offers."', "office", "bryan")
    say("remember-film", 'Bryan is threading the film back through the reader. "Never cut till you have the camera. Remember that."', "office", "bryan")

    test("mess-door", "paid", "mess-check", "dinner")
    say("dinner", "A shot from up at Limekiln rattles the cutlery. A sergeant catches a salt cellar in mid-air without looking up from his napkin.", art="teo")
    test("mess-check", "ticket", "holder", "mess", "paid", "contract")
    ask("mess", 'Teo Costa draws a battle on a napkin. "That stain? Where the Colonel got me. Range is shut today. A hundred C-bills buys you a turn in a heavy BattleMech on Saturday."',
        ("Buy ticket for 100", "buy"), ("Ask about the Colonel", "vondra"),
        ("Keep my money", "end"), art="teo")
    say("vondra", '"Vondra eats with the night shift. He fixed our clock last week." Teo looks at the clock. "I think it\'s last week."', "mess", "teo")
    # Booking is an ordinary entry fee, charged once. The paid contract
    # is the stub the range can honour when it opens in WQ05.
    deal("buy", "ticket", "accept", "reserve", "short")
    task("reserve", "saturday", "stamp")
    deal("stamp", "ticket", "settle", "holder")
    say("holder", 'Teo taps your ticket. "One heavy, Saturday. Keep it dry." He puts the napkin in his pocket and calls for the clock to be put back.', art="teo")
    say("short", '"Come back with a hundred. You can keep the napkin."', art="teo")
    say("clock", "There is a clock over the bench in Shed Three. It strikes two. A moment later it strikes two again. The apprentices keep working.")
    ask("stores", 'A clerk scrapes old colours from a shoulder plate. "Need a rack? I keep the yard book here."',
        ("Read the yard book", "racks"), ("Leave him to it", "end"))
    node("racks", "hangar", next=key("stores"))
    say("fuel", '"Mara? West of here, round the end of Three. Red cross. For water work, take the south lane past the sheds. Turn east at the two tanks. The pipe road runs to the water office."')
    say("gate-post", '"North over the bridge for the salt camp. Follow the road south into town for Recovery. Single tank, striped door."')

    # Either direction round the loop is legitimate. A reading taken before
    # meeting the clerk is still good when the player reaches the office.
    ask("water-desk", 'A woman keeps the water ledger under a brick. A gust rattles the tin roof. "Dry Creek drinks what we send. Lately it drinks more than we send."',
        ("Ask about the line", "water-line"), ("Give a gauge reading", "water-check"), ("Leave", "end"))
    say("water-line", '"Go east to the bend, south to the low road, then west. Chain Nine has a little dish beside the gauge house. Bring me the reading off the brass float. I pay thirty."')
    test("water-check", "gauge-paid", "water-again", "water-slip")
    test("water-slip", "gauge-read", "water-pay", "water-empty")
    say("water-empty", 'She looks at the blank space in her book. "I can already tell them what I think. I need the number."')
    act("water-pay", "reward", "water-mark", credits=30)
    mark("water-mark", "gauge-paid", "water-thanks")
    say("water-thanks", 'She writes SIX against the nine she had pencilled in. "Three feet lost between here and the intake. That narrows it down." She counts thirty C-bills into your hand.')
    say("water-again", 'Your entry is still there, in ink now. She puts a thumb beside it. "The ditch crew went out at dawn."')
    mark("read-gauge", "gauge-read", "gauge-float")
    say("gauge-float", 'Wind hisses over the overflow. Inside the gauge house a brass float knocks against the six-foot mark. The last reading on the board was nine. Someone has chalked below it: PIPE END WATER OFFICE, HIGH ROAD.')
    def job(name, title, text, initial="inactive"):
        return dict(id=key(name), title=title, text=text, initial=initial)

    def contract(name, title, job_id, fee=0, pay=0, deduction=0, **fields):
        return dict(id=key(name), name=title, objective=key(job_id),
                    fee=fee, pay=pay, deduction=deduction, **fields)

    names = (("pilot", "Renn"), ("gill", "Gill"), ("kit", "Pat"))
    return dict(
        format="btp-adventure-v6", schema_version=6, flags=[], shops=[], encounters=[],
        people=[dict(id=key(person), name=label, identity=f"actor:{i}",
                     attributes=[9, 9, 10], skills=[1, 2, 2, 2, 3, 3, 1], weapon=4, armor=1)
                for i, (person, label) in enumerate(names)],
        start=dict(map=key("dry-creek"), at=at(START), event=key("opening"),
                   credits=p["starting_credits"], party=[dict(person=key("pilot"), mech="none")]),
        events=events,
        variables=[dict(id=key(name), name=label, type="boolean", initial=int(name=="crack"))
                   for name, label in [
                       ("gauge-read", "Read the Chain Nine float"), ("gauge-paid", "Reading entered in the water ledger"),
                       ("chit", "Accident chit stamped"), ("crack", "Left sole split at issue"),
                       ("camera", "Gun camera read"), ("braced", "Timber lashed on"),
                       ("split", "Fresh damage"), ("crossed", "Bridge crossed"),
                       ("towed", "Tractor called"), ("detour", "Used haul road"),
                       ("gate", "Came through north gate"), ("paid", "First payday")]],
        objectives=[
            job("errand", "Mara's accident chit", "Infirmary, west of Shed 03. West past both tanks, north up the lane, then west to the red cross. Take the stamped chit to Bryan at Recovery in Shed 01.", "active"),
            job("sign-on", "Report to Bryan", "Bring the stamped chit to Recovery, Shed 01 by the lone tank. Follow the main road east, then north to the striped entrance. Take the truck to the salt camp."),
            job("delivery", "The Long Walk", "Go south. Brace the left foot or take the east loop. Return through the north gate to Recovery, striped sill by the lone tank."),
            job("saturday", "Saturday ticket", "One test in a heavy at Limekiln. Keep this stub. The range is closed for the day.")],
        contracts=[
            contract("loan", "Recovery wage", "delivery", mech=HAWK, pay=500, deduction=20,
                     damage_fee=35, price_per_point=35, issue_damage=dict(panel="left_leg", points=1)),
            contract("ticket", "Test reservation", "saturday", fee=100)],
    )
