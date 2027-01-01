"""Dead Weight, the opening chapter of The Cinder Line. Emit ordinary v5 data."""

from cinder_maps import key, LOCALS

HAWK = "chi-expanded:phoenix-hawk-pxh-1"
JENNER = "chi-expanded:jenner-jr7-d"
TREBUCHET = "chi-expanded:trebuchet-tbt-5n"
ROOK = "workshop:rook"
KITE = "workshop:kite"

NOTES = {
    "desk-entry": "Pell offers the audit, pays for evidence, then commissions a return trip for the crew.",
    "outbound": "Passage is always free. The crew can explore or collect a missing document without getting stranded.",
    "foreman": "Sera can release the roll once. Returning later opens the extraction site.",
    "copy": "Publishing unlocks the court order. A sealed copy earns extra cash and leaves the guards in place.",
    "first-pay": "The scales release payment only on Calder. The north gate opens before the second offer.",
    "order": "Avoid a fight with the court order or make a stand at the Cut.",
    "cover": "The guards withdraw when the train clears the siding. Retreat leaves the workers at the Cut.",
    "loaded": "An empty yard is the local record of a successful extraction.",
    "inbound": "Return to High Lift. Only a packet carrying the crew changes the freight yard.",
    "home": "After both payments, return to town or leave the chapter from the weighhouse.",
    "talk-kit": "Kit can sign up as a second pilot at Salt Pier. A hired actor disappears from the street.",
}


def story(p):
    survey, escort, turns = p["survey_pay"], p["escort_pay"], p["hold_rounds"]
    events, shops = [], []

    def node(name, op, **fields):
        events.append(dict(id=key(name), op=op, **fields))

    def say(name, text, nxt="end", face="none"):
        node(name, "say", text=text, next=key(nxt), portrait=face)

    def ask(name, face, text, *choices):
        node(
            name,
            "choice",
            text=text,
            portrait=face,
            cancel=key("end"),
            options=[dict(label=label, next=key(target)) for label, target in choices],
        )

    def act(name, op, nxt, failure="busy", **fields):
        node(name, op, next=key(nxt), failure=key(failure), **fields)

    def test(name, kind, what, value, yes, no):
        node(
            name,
            "check",
            match="all",
            conditions=[dict(kind=kind, id=key(what), value=value, compare="eq")],
            then=key(yes),
            **{"else": key(no)},
        )

    def flag(name, which, nxt):
        node(name, "flag", flag=key(which), value=1, next=key(nxt))

    def contract(name, which, action, nxt):
        act(
            name,
            "contract",
            nxt,
            contract=key(which),
            action=action,
            unchanged=key(nxt),
        )

    def task(name, which, state, nxt):
        act(name, "objective", nxt, objective=key(which), state=state)

    node("end", "end")
    say(
        "arrival",
        "WEIGHHOUSE, CALDER. Your Phoenix Hawk is the only machine on the platform. The ore train came in without a driver. Walk NORTH to the yellow diamond at the silver roof.",
    )
    say("busy", "Pell taps the scales. No clearance. Check your party and try again.")
    test("desk-entry", "contract", "audit", "offered", "offer", "audit-open")
    ask(
        "offer",
        "training",
        f"Pell here. Eleven rail hands shipped home in a sealed car. I weighed it. Empty. Bring me the load roll from the Cut on Sleet. {survey} C-bills, less 100 for freight.",
        ("Take the audit", "sign"),
        ("Show me the car", "car"),
        ("Leave", "end"),
    )
    say(
        "car",
        "The doors are welded shut. Under the axle, scratched into the paint, you find eleven names. The last one is Pell.",
        "daughter",
    )
    say(
        "daughter",
        "My girl drives that engine. You find her, tell her the carrots came up.",
        "offer",
        "training",
    )
    contract("sign", "audit", "accept", "directions")
    say(
        "directions",
        "Follow the road EAST past the grain towers to High Lift. Book the Sleet packet at the silver shed beside the dish. On Sleet go WEST to the Cut. Ask Sera for the roll.",
        "end",
        "training",
    )
    test("audit-open", "contract", "audit", "active", "has-roll", "escort-check")
    test("has-roll", "flag", "roll", 1, "hand-in", "directions")
    ask(
        "hand-in",
        "training",
        "Pell unrolls the paper against the glass. Eleven thumbprints at the bottom. Eleven men and women alive.",
        ("File the audit", "complete-audit"),
        ("Keep the roll", "end"),
    )
    task("complete-audit", "audit-work", "complete", "first-pay")
    contract("first-pay", "audit", "settle", "raise-gate")
    act("raise-gate", "terrain", "receipt", change=key("gate"), value=1)
    say(
        "receipt",
        f"Pell counts out {survey - 100} C-bills. The north gate goes dark. A line of families files through. Somebody has told them about your next job.",
        "next-offer",
        "training",
    )
    test("escort-check", "contract", "escort", "offered", "next-offer", "on-duty")
    ask(
        "next-offer",
        "training",
        f"Bring them back. All eleven. The packet is paid up. I'll give you {escort} C-bills when they're home. The company has guards at the siding.",
        ("Bring the crew home", "take-escort"),
        ("I need a refit", "end"),
    )
    contract("take-escort", "escort", "accept", "brief")
    say(
        "brief",
        "Take the east road and the Sleet packet again. Go west to Sera at the Cut. Get the crew out and bring them back here. My shed southeast of the scales can patch your Hawk.",
        "end",
        "training",
    )
    test("on-duty", "contract", "escort", "paid", "home", "aboard")
    test("aboard", "flag", "crew", 1, "receipt-check", "brief")
    test("receipt-check", "flag", "landed", 1, "discharge", "brief")
    ask(
        "discharge",
        "training",
        "You bring the crew through the gate. A girl in grease-stiff overalls looks at Pell and says, 'I hope you left me some carrots.'",
        ("Settle the escort", "close-escort"),
        ("Stay for a while", "end"),
    )
    task("close-escort", "escort-work", "complete", "last-pay")
    contract("last-pay", "escort", "settle", "supper")
    say(
        "supper",
        f"{escort} C-bills. Eleven extra places at supper. The train goes out under its own steam at dawn.",
        "home",
        "training",
    )
    ask(
        "home",
        "training",
        "Chapter one complete. An empty car goes back to Sleet. This time someone has signed their name to it.",
        ("Keep exploring", "end"),
        ("Close the chapter", "epilogue"),
    )
    node(
        "epilogue",
        "finish",
        text="THE CINDER LINE   /   DEAD WEIGHT   Eleven home. No freight unaccounted for.   Press Space to leave.",
    )

    ask(
        "outbound",
        "comstar",
        "HIGH LIFT. Packet to Salt Pier on Sleet. Three days out, company tariff. No fare due.",
        ("Board for Sleet", "sail"),
        ("Stay on Calder", "end"),
    )
    act("sail", "travel", "land-sleet", link=key("out"))
    say(
        "land-sleet",
        "SALT PIER, SLEET. To the Cut go WEST. Follow the road south around the washout, north past the lake, then west to the silver roof by a dish. Kit hires on southeast of here.",
    )
    ask(
        "inbound",
        "comstar",
        "SALT PIER. The return ship is taking on water. We have space on the lower deck.",
        ("Board for Calder", "return"),
        ("Stay on Sleet", "end"),
    )
    act("return", "travel", "manifest", link=key("back"))
    test("manifest", "flag", "crew", 1, "unloaded", "land-calder")
    test("unloaded", "flag", "landed", 1, "land-calder", "stack")
    act("stack", "terrain", "unload", change=key("loads"), value=1)
    flag("unload", "landed", "family")
    say(
        "family",
        "HIGH LIFT, CALDER. Eleven boots hit the ramp. Eleven more. Fresh tanks stand by the north gate at Weighhouse. Follow the road WEST to Pell for your pay.",
    )
    say(
        "land-calder",
        "HIGH LIFT, CALDER. The road WEST runs past the grain towers to Pell at Weighhouse.",
    )

    test("foreman", "contract", "audit", "offered", "stranger", "asked")
    say(
        "stranger",
        "Sera shuts the ledger. Get a warrant from Pell at Weighhouse on Calder. The packet leaves Salt Pier, east around the lake.",
        "end",
        "lounge",
    )
    test("asked", "flag", "roll", 1, "second-visit", "copy")
    ask(
        "copy",
        "lounge",
        "Sera slips you the load roll. 'They're here. Company won't let them go until they sign away their pay.' The wire clerk offers 500 for your silence.",
        ("Broadcast the names", "publish"),
        ("Seal the roll for 500", "silence"),
        ("Let me think", "end"),
    )
    flag("publish", "public", "wire")
    say(
        "wire",
        "The clerk reads every name over the open wire. By the third, people on Calder are joining in. Their lawyer files for a release order.",
        "proof",
        "comstar",
    )
    act("silence", "reward", "envelope", credits=500)
    say(
        "envelope",
        "You pocket 500 C-bills. The clerk burns the carbon. Sera says, 'So the guards stay. I hope you know how to use that machine.'",
        "proof",
        "lounge",
    )
    flag("proof", "roll", "return-roll")
    say(
        "return-roll",
        "Take the roll EAST around the lake to Salt Pier. Board for Calder and go WEST to Pell. Sign for the second job there.",
    )
    test("second-visit", "contract", "escort", "active", "lifted", "already-paid")
    test("already-paid", "contract", "escort", "paid", "quiet", "return-roll")
    say(
        "quiet",
        "The place is quiet. Somebody has put a pot of carrots on a windowsill.",
        "end",
        "lounge",
    )
    test("lifted", "flag", "crew", 1, "go-back", "legal")
    test("legal", "flag", "public", 1, "order", "force")
    ask(
        "order",
        "lounge",
        "The court order came through. The captain says he never learned to read. He knows what that seal means, though.",
        ("Serve the order", "release"),
        ("Cover the train", "cover"),
        ("Wait", "end"),
    )
    say(
        "release",
        "The captain snaps a salute and steps off the track. The crew push a truck out of the yard. Eleven people climb aboard.",
        "loaded",
        "lounge",
    )
    ask(
        "force",
        "lounge",
        f"The guards are moving in. Keep them busy for {turns} rounds while the crew drive out. With the wire quiet there'll be no help from Calder.",
        ("Cover the train", "cover"),
        ("Wait", "end"),
    )
    node(
        "cover",
        "battle",
        encounter=key("siding"),
        win=key("clear"),
        loss=key("fallback"),
        flee=key("fallback"),
        failure=key("busy"),
    )
    say(
        "hold",
        f"The first truck is moving. Hold for {turns} rounds. Stay alive. You can withdraw and try again.",
        "end",
    )
    say(
        "almost",
        "Last truck! Pell's daughter is hanging off the tailgate with a red flag.",
    )
    act("relief", "battle_end", "end", "end", result="win")
    say(
        "fallback",
        "The crew duck back into the bunkhouse. Sera will try again when you're ready.",
    )
    say(
        "clear",
        "A red flag waves twice from the far bank. The company guards let you go.",
        "loaded",
    )
    act("loaded", "terrain", "count", change=key("truck"), value=1)
    flag("count", "crew", "go-back")
    say(
        "go-back",
        "Eleven accounted for. Go EAST around the lake to Salt Pier, take the Calder packet, then WEST to Weighhouse to collect.",
    )

    ask(
        "garage",
        "inventor",
        "RIVET AND PLATE. We kept a bay open for you. Work on the lead machine?",
        ("Repair for 150", "patch"),
        ("Rearm for 50", "reload"),
        ("Medic for 40", "aid"),
        ("Leave", "end"),
    )
    for name, op, cost in (
        ("patch", "repair", 150),
        ("reload", "rearm", 50),
        ("aid", "heal", 40),
    ):
        act(name, op, "fixed", "short", cost=cost, unchanged=key("intact"), slot=0)
    say("fixed", "Good to go. Watch the crossing.", "garage", "inventor")
    say("intact", "Already in good shape. No charge.", "garage", "inventor")
    say(
        "short",
        "Check your cash and bring the patient or machine into the bay.",
        "end",
        "inventor",
    )

    for _, person, label, _, _, line in LOCALS:
        if person != "kit":
            say("talk-" + person, label + " - " + line)
    ask(
        "talk-kit",
        "none",
        "Kit Vale. Pilot, fitter, sometime railway medic. Got a spare seat? I'll cross with you for 200 C-bills.",
        ("Hire Kit", "hire"),
        ("No thanks", "end"),
    )
    act("hire", "recruit", "signed", "short", person=key("kit"), cost=200)
    say(
        "signed",
        "Kit takes the spare headset. Press Space, then Allocate men in 'Mechs to give her a seat.",
    )

    # Inventory belongs to the district and to the type of sale.
    # Each exchange offers three distinct pools through the real broker UI.
    for shop, title, stock in (
        ("scrap", "Weighhouse", ((ROOK,), (KITE, ROOK), (JENNER, ROOK))),
        ("lift-shop", "High Lift", ((KITE,), (KITE, JENNER), (HAWK, JENNER))),
        ("pit", "The Cut", ((ROOK, TREBUCHET), (KITE, TREBUCHET), (TREBUCHET,))),
        (
            "salt-shop",
            "Salt Pier",
            ((ROOK, HAWK), (JENNER,), (TREBUCHET, HAWK, JENNER)),
        ),
    ):
        lots = []
        for band, items in zip(("Yard", "Line", "Reserve"), stock):
            name = shop + "-" + band.lower()
            shops.append(dict(id=key(name), stock=list(items)))
            lots.append((band + " stock", name))
            node(name, "shop", shop=key(name), next=key("end"))
        ask(
            shop,
            "broker",
            title + " exchange. Which sale are you here for?",
            *lots,
            ("Leave", "end"),
        )

    people = [
        dict(
            id=key("vale"),
            name="Ellis",
            identity="actor:0",
            attributes=[10, 10, 9],
            skills=[2, 2, 2, 4, 4, 2, 1],
            weapon=7,
            armor=2,
        )
    ]
    for i, (_, person, name, *_) in enumerate(LOCALS, 1):
        people.append(
            dict(
                id=key(person),
                name=name,
                identity=f"actor:{i}",
                attributes=[8, 9, 8],
                skills=[1, 1, 2, 3, 3, 4, 3]
                if person == "kit"
                else [1, 1, 1, 0, 0, 1, 1],
                weapon=4,
                armor=1,
            )
        )

    def deal(name, title, pay, evidence):
        return dict(
            id=key(name),
            name=title,
            objective=key(name + "-work"),
            fee=0,
            pay=pay,
            deduction=100 if name == "audit" else 0,
            evidence=key(evidence),
        )

    def job(name, title, text):
        return dict(id=key(name + "-work"), title=title, text=text, initial="inactive")

    def hook(name, event, when, **fields):
        return dict(
            id=key(name),
            event=key(event),
            when=when,
            repeat="always",
            encounter=key("siding"),
            **fields,
        )

    return dict(
        format="btp-adventure-v5",
        schema_version=5,
        people=people,
        shops=shops,
        events=events,
        flags=list(map(key, ("roll", "public", "crew", "landed"))),
        start=dict(
            map=key("scales"),
            at=[20, 40],
            event=key("arrival"),
            credits=p["starting_credits"],
            party=[dict(person=key("vale"), mech=HAWK)],
        ),
        objectives=[
            job(
                "audit",
                "Audit the empty car",
                "East to High Lift. Sail to Sleet. West around the lake to Sera. Return east with the roll, sail home and go west to Pell.",
            ),
            job(
                "escort",
                "Extract the crew",
                f"Return to Sera at the Cut. Use the court order or hold {turns} rounds. Return via Salt Pier. Bring eleven home to Pell.",
            ),
        ],
        contracts=[
            deal("audit", "Empty car", survey, "roll"),
            deal("escort", "Eleven home", escort, "landed"),
        ],
        encounters=[
            dict(
                id=key("siding"),
                map=key("cut"),
                party_at=[23, 39],
                completion="scripted",
                enemies=[],
            )
        ],
        combat_groups=[
            dict(
                id=key("guards"),
                name="Rail police",
                encounter=key("siding"),
                affiliation="hostile",
                reserve=0,
                units=[
                    dict(kind="mech", at=[43, 40], definition=ROOK),
                    dict(kind="mech", at=[47, 36], definition=KITE),
                ],
            )
        ],
        combat_hooks=[
            hook("departure", "hold", "start"),
            hook("tailgate", "almost", "round_start", round=turns - 1, every=0),
            hook("safe", "relief", "round_end", round=turns, every=0),
        ],
    )
