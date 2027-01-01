"""The Bell Run, an original event graph. The player only sees normal v4 data."""

from bell_maps import key

JENNER = "chi-expanded:jenner-jr7-d"
HAWK = "chi-expanded:phoenix-hawk-pxh-1"

NOTES = {
    "desk": "The dispatcher offers the loan, gives directions or closes the watch after a win.",
    "port": "Hand in the bell on foot or mounted. Only a paid courier may take passage.",
    "rescue": "Choose the gun crew or a second repair rack. Both choices bring all six miners out alive.",
    "boat": "The first crossing home swaps all six parts of the mill to ruined terrain.",
    "watch": "The east watch is locked until Morrow is safe. Later watches use the same battlefield.",
    "open": "The electric wall fails on first contact. This edit survives both retreat and victory.",
    "guns": "Survivors from the cage can repair Brass in combat. A wreck stays a wreck.",
    "next-pair": "Wait until both scouts are gone before spending two more units of reserve.",
    "won": "A second watch never pays the town bounty or grants a second chassis.",
    "fit": "Only a successful repair takes both a rack and money.",
}


def story(p):
    fee = p["repair_cost"]
    gross = p["delivery_pay"]
    turns = p["hold_rounds"]

    def event(name, op, **fields):
        return dict(id=key(name), op=op, **fields)

    def say(name, text, nxt="end", face="none"):
        return event(name, "say", text=text, portrait=face, next=key(nxt))

    def choice(name, face, text, *options):
        return event(
            name,
            "choice",
            text=text,
            portrait=face,
            cancel=key("end"),
            options=[dict(label=label, next=key(target)) for label, target in options],
        )

    def do(name, op, nxt, failure="busy", **fields):
        return event(name, op, next=key(nxt), failure=key(failure), **fields)

    def flag(name, which, nxt):
        return event(name, "flag", flag=key(which), value=1, next=key(nxt))

    def check(name, yes, no, *tests):
        conditions = []
        for kind, what, value, *compare in tests:
            test = dict(kind=kind, value=value, compare=compare[0] if compare else "eq")
            if what:
                test["id"] = key(what)
            conditions.append(test)
        return event(
            name,
            "check",
            match="all",
            conditions=conditions,
            then=key(yes),
            **{"else": key(no)},
        )

    def contract(name, job, action, nxt):
        return do(name, "contract", nxt, contract=key(job), action=action, unchanged=key(nxt))

    def objective(name, job, state, nxt):
        return do(name, "objective", nxt, objective=key(job), state=state)

    events = [
        event("end", "end"),
        say(
            "wake",
            "BELLWATER, VESPER. The shift bell is down. For the first time in forty years you can hear the birds at dawn.  Walk north to the brass sign at the silver dispatch shed.",
        ),
        say("busy", "No clearance. Make room on the road and try the office again."),
        check("desk", "offer", "signed", ("contract", "delivery", "offered")),
        choice(
            "offer",
            "training",
            f"Kel! Six trapped at Number Nine. Their pumps have failed. Take our bell to Eastport. {gross} C-bills. Jenner hire and freight cost 100 each.",
            ("Sign for the Jenner", "hire"),
            ("Why the bell?", "bronze"),
            ("Leave", "end"),
        ),
        say(
            "bronze",
            "Old mine code. A tap down the drill pipe carries a mile. Tap twice for air. Three times if you can hear us.",
            "offer",
            "training",
        ),
        # The pilot approaches on foot. The mounted cursor is two half steps
        # behind the chassis, so collect each loan at a clear apron away
        # from the entrance. Otherwise the first south step re-enters it.
        contract("hire", "delivery", "accept", "roll-out"),
        do("roll-out", "transfer", "directions", map=key("bellwater"), at=[14, 32]),
        say(
            "directions",
            "Keep the lake and its twin tanks on your left as you head east through the field gate. Stop at the first silver shed beyond the dish.",
            "end",
            "training",
        ),
        check("signed", "directions", "office-paid", ("contract", "delivery", "active")),
        check(
            "office-paid",
            "cash",
            "desk-news",
            ("objective", "defend", "complete"),
            ("contract", "watch-loan", "active"),
        ),
        check("desk-news", "after", "on-call", ("contract", "watch-loan", "paid")),
        check("on-call", "summons", "ferry", ("objective", "lift", "complete")),
        say(
            "ferry",
            "The packet sails from Eastport. Ask for a berth to Morrow at the silver shed.",
            "end",
            "training",
        ),
        say(
            "summons",
            "The mill took a direct hit. Go east to the dish inside the field wall. Take the east watch.",
            "end",
            "training",
        ),
        check("port", "berth", "port-job", ("contract", "delivery", "paid")),
        check("port-job", "hand", "no-job", ("contract", "delivery", "active")),
        say(
            "no-job",
            "Road closed to freight without papers. Follow the lake road west to Bellwater dispatch.",
            "end",
            "comstar",
        ),
        choice(
            "hand",
            "comstar",
            "One cracked bell. It's still warm. I'll sign for it if you take it the rest of the way.",
            ("Hand in bell and Jenner", "consign"),
            ("Keep driving", "end"),
        ),
        objective("consign", "carry", "complete", "pay"),
        contract("pay", "delivery", "settle", "post"),
        objective("post", "lift", "active", "receipt"),
        say(
            "receipt",
            f"Jenner returned. {gross} earned less 100 freight. The packet master waves you aboard. There's a bunk next to the bell.",
            "berth",
            "comstar",
        ),
        choice(
            "berth",
            "comstar",
            "Eastport packet. Two days to Morrow. The lake road west leads home.",
            ("Sail for Morrow", "depart"),
            ("Take the west road", "end"),
        ),
        do("depart", "travel", "quayside", link=key("out")),
        check("quayside", "visiting", "morrow", ("objective", "lift", "complete")),
        say(
            "morrow",
            "MORROW QUAY. Follow the road east, then north. Turn west at the twin dishes and take the north spur to Number Nine. You'll see a silver pump house.",
        ),
        say(
            "visiting",
            "MORROW QUAY. Soot hangs over Number Nine. There's a light in the pump house again.",
        ),
        check("shaft", "echo", "rescue", ("objective", "lift", "complete")),
        choice(
            "rescue",
            "hospital",
            "Three taps from below! The cage will take six if we dump our spare armour. Or winch them up singly and keep the steel. They'll need a sick bay.",
            ("Drop steel. Lift six.", "fast"),
            ("Winch them up slowly", "slow"),
            ("Wait", "end"),
        ),
        flag("fast", "gunners", "cage"),
        say(
            "cage",
            "All six out on one lift. Two still wear militia patches. They can get Brass, our old guard 'Mech, firing again. One rack of plate left at home.",
            "safe",
            "hospital",
        ),
        do("slow", "wait", "steel", minutes=360),
        do(
            "steel",
            "variable",
            "crane",
            variable=key("racks"),
            action="add",
            value=1,
            once=1,
        ),
        say(
            "crane",
            "Six hours later the last miner comes up singing. The crew will recover here. Two racks for repairs, but nobody to man Brass.",
            "safe",
            "hospital",
        ),
        objective("safe", "lift", "complete", "wire"),
        objective("wire", "return", "active", "call"),
        say(
            "call",
            "A broken signal from Vesper. Raiders at the east wall. Take the bend back south to the grey shed at Morrow Quay. Bring our bell home!",
            "end",
            "comstar",
        ),
        check("echo", "crew-gone", "clinic", ("flag", "gunners", 1)),
        say(
            "crew-gone",
            "The cage stands empty. Six names have been scratched in the paint, each in a different hand.",
        ),
        say(
            "clinic",
            "Six enamel mugs dry on the rail outside the ward. From inside, someone whistles the shift tune.",
            "end",
            "hospital",
        ),
        check("boat", "homeward", "no-boat", ("objective", "lift", "complete")),
        say(
            "no-boat",
            "The captain wants news from Number Nine. East to the bend, north to the dishes, then west and north.",
            "end",
            "comstar",
        ),
        choice(
            "homeward",
            "comstar",
            "Vesper packet. The last bunk is yours.",
            ("Return to Vesper", "sail"),
            ("Stay on Morrow", "end"),
        ),
        do("sail", "travel", "land", link=key("back")),
        check("land", "scorch-0", "home-again", ("objective", "return", "active")),
        *[
            do(
                f"scorch-{i}",
                "terrain",
                f"scorch-{i + 1}" if i < 5 else "smoke",
                change=key(f"mill-{i}"),
                value=1,
            )
            for i in range(6)
        ],
        say(
            "smoke",
            "EASTPORT, VESPER. Smoke where the mill stood. Retrace the lake road west past the twin tanks. The watch dish is just inside the electric wall, north of the road.",
        ),
        say(
            "home-again",
            "Eastport. West along the lake to the watch dish. Keep going to reach dispatch.",
        ),
        check("watch", "relief", "too-soon", ("objective", "lift", "complete")),
        say(
            "too-soon",
            "Bellwater east watch. The packet office is east along the lake road. Dispatch is west, under the silver roof.",
        ),
        check("relief", "report", "again", ("contract", "watch-loan", "offered")),
        choice(
            "report",
            "training",
            f"We can lend you the Phoenix Hawk. Hold the breach for {turns} rounds while we get the mill hands out. Dispatch pays 1200.",
            ("Take the watch", "take"),
            ("Scout the wall", "end"),
        ),
        contract("take", "watch-loan", "accept", "checked-in"),
        # A separate confirmation lets the player save, inspect the loan or
        # return to the foundry without committing to combat on the spot.
        objective("checked-in", "return", "complete", "to-post"),
        do("to-post", "transfer", "orders", map=key("bellwater"), at=[34, 32]),
        check("again", "volunteer", "orders", ("contract", "watch-loan", "paid")),
        choice(
            "volunteer",
            "training",
            f"Another sweep. {turns} rounds. No bounty this time. Use Space to assign yourself to the salvaged 'Mech first.",
            ("Defend the breach", "fight"),
            ("Leave", "end"),
        ),
        choice(
            "orders",
            "training",
            f"Hold for {turns} rounds. Keep the Hawk on its feet. The foundry is southwest, below the road.",
            ("Defend the breach", "fight"),
            ("Leave", "end"),
        ),
        event(
            "fight",
            "battle",
            encounter=key("siege"),
            win=key("won"),
            loss=key("lost"),
            flee=key("outflanked"),
            failure=key("busy"),
        ),
        say(
            "outflanked",
            "You fall back to the watch. The breach is still open. Use the foundry southwest of here or try the watch again.",
        ),
        say(
            "lost",
            "The last truck vanishes into the smoke. Regroup at the east watch if you can.",
        ),
        # Start hooks run again on a new watch. A permanent hole, named
        # defender and finite reserve belong to the campaign, not the scene.
        check("start", "open", "guns", ("changed", "breach", 0)),
        do("open", "terrain", "spark", "end", change=key("breach"), value=1),
        say(
            "spark",
            "A white flash. Two spans of the east wall go dark. The first pair of cutters comes through the smoke.",
            "guns",
        ),
        check(
            "guns",
            "mend",
            "next-pair",
            ("flag", "gunners", 1),
            ("unit_state", "brass", "disabled"),
        ),
        do(
            "mend",
            "tactical_unit",
            "brass-call",
            "next-pair",
            unit=key("brass"),
            action="repair",
            unchanged=key("next-pair"),
        ),
        say(
            "brass-call",
            "Two voices from the cage, now on the gun channel. Give us two rounds, Kel!",
            "next-pair",
        ),
        check(
            "next-pair",
            "release",
            "end",
            ("group_alive", "cutters", 0),
            ("stock", "cutters", 2, "ge"),
        ),
        do("release", "reinforce", "end", "end", group=key("cutters"), radius=2),
        do("clear", "battle_end", "end", "end", result="win"),
        check("won", "victory", "repeat", ("objective", "defend", "active")),
        objective("victory", "defend", "complete", "ring"),
        say(
            "ring",
            "The last flatbed clears the mill. From its tailgate, three blows on a cracked bell. The mill hands wave back.  Return west to silver dispatch for pay or take another watch.",
        ),
        say(
            "repeat",
            "The watch changes. The east wall still needs a permanent fix. Your relief lights a cigarette.",
        ),
        choice(
            "cash",
            "training",
            "We saved every hand. Leave the loan here and take the old Jenner in part payment. Half armour. Dry bins.",
            ("Collect pay and salvage", "settle"),
            ("Keep the watch", "end"),
        ),
        contract("settle", "watch-loan", "settle", "claim"),
        do("handover", "transfer", "toll", map=key("bellwater"), at=[14, 32]),
        do("claim", "salvage", "handover", mech=JENNER, cost=0, unchanged=key("after")),
        say(
            "toll",
            "Tonight the bell rings for a shift that would have gone missing.  1200 C-bills paid. The Jenner is yours. Assign it with Space. The foundry southeast can repair and rearm it.",
            "end",
            "training",
        ),
        say(
            "after",
            "The bell rings at dawn again. The east watch always needs a pilot. Eastport still runs the Morrow packet.",
            "end",
            "training",
        ),
        check("foundry", "yard", "locked", ("objective", "lift", "complete")),
        say(
            "locked",
            "Foundry closed for the shift. The silver shed northwest handles dispatch.",
            "end",
            "inventor",
        ),
        choice(
            "yard",
            "inventor",
            f"One rack and {fee} C-bills for a refit. Ammo costs 60. Want to see what's left?",
            ("Replace armour", "stock"),
            ("Rearm", "reload"),
            ("Check the racks", "count"),
            ("Leave", "end"),
        ),
        check("stock", "fit", "empty", ("variable", "racks", 1, "ge")),
        do("fit", "repair", "spend", "service", cost=fee, unchanged=key("intact")),
        do(
            "spend",
            "variable",
            "fixed",
            variable=key("racks"),
            action="subtract",
            value=1,
            once=0,
        ),
        do("reload", "rearm", "loaded", "service", cost=60, unchanged=key("intact")),
        check("count", "two", "one-check", ("variable", "racks", 2)),
        check("one-check", "one", "empty", ("variable", "racks", 1)),
        say(
            "two",
            "Two racks. One from the mill and one off the packet.",
            "yard",
            "inventor",
        ),
        say("one", "Just one rack left. Make it count.", "yard", "inventor"),
        say("empty", "Bare walls. No more plate this season.", "yard", "inventor"),
        say("fixed", "The last rivet goes in. She'll hold.", "end", "inventor"),
        say("loaded", "Full bins. Watch that backblast!", "end", "inventor"),
        say("intact", "Nothing to do. Keep your money.", "end", "inventor"),
        say(
            "service",
            "I need a working machine and enough cash for the job.",
            "end",
            "inventor",
        ),
    ]

    def job(name, title, text):
        return dict(id=key(name), title=title, text=text, initial="inactive")

    def terms(name, title, obj, mech, fee, pay, deduction):
        return dict(
            id=key(name),
            name=title,
            objective=key(obj),
            mech=mech,
            fee=fee,
            pay=pay,
            deduction=deduction,
            damage_fee=0,
        )

    a = dict(
        format="btp-adventure-v4",
        schema_version=4,
        shops=[],
        flags=[key("gunners")],
        events=events,
        start=dict(
            map=key("bellwater"),
            at=[14, 32],
            event=key("wake"),
            credits=p["starting_credits"],
            party=[dict(person=key("kel"), mech="none")],
        ),
        people=[
            dict(
                id=key("kel"),
                name="Kel",
                identity="actor:0",
                attributes=[9, 10, 8],
                skills=[2, 2, 2, 4, 4, 2, 1],
                weapon=7,
                armor=2,
            )
        ],
        variables=[
            dict(
                id=key("racks"),
                name="Armour racks",
                type="counter",
                initial=1,
                maximum=2,
            )
        ],
        objectives=[
            job(
                "carry",
                "Run the bell to Eastport",
                "From Bellwater head east past the lake and the twin tanks. Stop at the first silver shed beyond the dish.",
            ),
            job(
                "lift",
                "Rescue Number Nine",
                "Take the packet to Morrow. From the quay head east then north. West at the twin dishes, north to the silver pump house.",
            ),
            job(
                "return",
                "Return to Bellwater",
                "Take the packet back to Vesper. West past the tanks to the dish inside the wall. Take the watch.",
            ),
            job(
                "defend",
                "Hold the breach",
                f"Hold for {turns} rounds at the east watch. Use the foundry southwest for repairs. Return west to dispatch to collect pay.",
            ),
        ],
        contracts=[
            terms("delivery", "The bell run", "carry", JENNER, 100, gross, 100),
            terms("watch-loan", "East watch", "defend", HAWK, 0, 1200, 0),
        ],
    )
    a.update(siege(turns))
    return a


def siege(turns):
    scene = key("siege")

    def group(name, title, side, mech, positions, **fields):
        units = [dict(kind="mech", at=at, definition=mech) for at in positions]
        if name == "guard":
            units[0]["unit"] = key("brass")
        return dict(
            id=key(name),
            name=title,
            encounter=scene,
            affiliation=side,
            reserve=int(name == "cutters"),
            units=units,
            **fields,
        )

    def hook(name, when, target, **fields):
        return dict(
            id=key(name),
            encounter=scene,
            when=when,
            event=key(target),
            repeat="always",
            **fields,
        )

    return dict(
        tactical_units=[dict(id=key("brass"), name="Brass", initial="disabled", repair_rounds=2)],
        encounters=[
            dict(
                id=scene,
                map=key("bellwater"),
                party_at=[39, 29],
                completion="scripted",
                enemies=[],
            )
        ],
        combat_groups=[
            group("guard", "Brass", "friendly", "workshop:rook", [[36, 24]]),
            # A fresh lead scout on each sortie keeps the watch playable
            # after every pair of cutters has been used up.
            group("point", "Picket", "hostile", key("cutter"), [[51, 26]]),
            group(
                "cutters",
                "Wire cutters",
                "hostile",
                key("cutter"),
                [[53, 24], [52, 29]],
                stock=8,
                repeatable=1,
            ),
        ],
        combat_hooks=[
            hook("blast", "start", "start"),
            hook("waves", "round_start", "next-pair", round=2, every=1),
            hook("relief", "round_end", "clear", round=turns, every=0),
        ],
    )
