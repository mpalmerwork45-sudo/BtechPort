"""Checkpoint and uninterrupted play of the freight line from ordinary inputs."""

from campaign_routes import FORMAT
from cinder_maps import key, HOME, AWAY, LOCALS
from cinder_story import HAWK, ROOK


def action(op, **fields):
    return dict(op=op, **fields)


def see(**fields):
    return action("assert", **fields)


def pick(text):
    return action("choose", label=text)


def entrance(name):
    return [action("walk", entrance=key(name)), ENTER]


def move(direction, n=1):
    return action("input", action=direction, repeat=n)


def place(origin, x, y):
    return see(
        world=key("calder" if origin == HOME else "sleet"),
        world_at=[(origin[0] + x) * 2, (origin[1] + y) * 2],
        phase="exploration",
    )


PIC = action("capture")
READ = action("pages")
ENTER = action("enter")
BATTLE = action("battle", control="computer")


def crossing():
    return [
        move("down"),
        place(HOME, 10, 20),
        move("right", 128),
        place(HOME, 74, 20),
        PIC,
        move("up", 2),
        ENTER,
        pick("Board for Sleet"),
        READ,
        place(AWAY, 74, 20),
        PIC,
        move("left", 32),
        move("down", 12),
        move("left", 20),
        place(AWAY, 48, 26),
        PIC,
        move("left", 20),
        move("up", 12),
        move("left", 56),
        place(AWAY, 10, 20),
        PIC,
        move("up", 2),
        ENTER,
    ]


def returning():
    return [
        move("down"),
        place(AWAY, 10, 20),
        move("right", 56),
        move("down", 12),
        move("right", 40),
        move("up", 12),
        move("right", 32),
        place(AWAY, 74, 20),
        move("up", 2),
        ENTER,
        pick("Board for Calder"),
        READ,
        place(HOME, 74, 20),
        PIC,
        move("left", 52),
        place(HOME, 48, 20),
        PIC,
        move("left", 76),
        place(HOME, 10, 20),
        PIC,
        move("up", 2),
        ENTER,
    ]


def plan(p):
    base = p["starting_credits"]
    checkpoints = [
        dict(
            id="scales",
            steps=[PIC, READ, place(HOME, 10, 20), see(owns=HAWK, value=1), PIC],
        ),
        dict(
            id="signed",
            after="scales",
            steps=[
                move("up", 2),
                ENTER,
                PIC,
                pick("Show me the car"),
                READ,
                pick("Take the audit"),
                READ,
                see(contract=key("audit"), contract_status="active", credits=base),
            ],
        ),
        dict(
            id="roll", after="signed", steps=[*crossing(), see(event=key("copy")), PIC]
        ),
    ]
    cases = []

    def case(name, title, checkpoint, event, steps):
        cases.append(
            dict(
                id=name,
                name=title,
                checkpoint=checkpoint,
                event=key(event),
                steps=steps,
            )
        )

    case(
        "early",
        "Visit Sera without the warrant",
        "scales",
        "foreman",
        [
            move("up", 2),
            ENTER,
            pick("Leave"),
            *crossing(),
            see(event=key("stranger")),
            READ,
            *returning(),
            see(
                event=key("offer"),
                contract=key("audit"),
                contract_status="offered",
                credits=base,
            ),
        ],
    )
    case(
        "kit",
        "Recruit Kit and open a stock list",
        "signed",
        "talk-kit",
        [
            *entrance("dock"),
            pick("Board for Sleet"),
            READ,
            *entrance("meet-kit"),
            PIC,
            pick("Hire Kit"),
            READ,
            see(recruited=key("kit"), value=1, party_count=2, credits=base - 200),
            PIC,
            *entrance("salt-yard"),
            pick("Reserve stock"),
            see(phase="shop"),
            PIC,
        ],
    )
    for branch in ("wire", "sealed"):
        public = branch == "wire"
        extra = 0 if public else 500
        balance = base + extra + p["survey_pay"] - 100
        checkpoints.append(
            dict(
                id=branch,
                after="roll",
                steps=[
                    pick("Broadcast the names" if public else "Seal the roll for 500"),
                    PIC,
                    READ,
                    see(flag=key("roll"), value=1, credits=base + extra),
                    see(flag=key("public"), value=int(public)),
                    *returning(),
                    pick("File the audit"),
                    READ,
                    see(
                        credits=balance,
                        contract=key("audit"),
                        contract_status="paid",
                        changed=key("gate"),
                        value=1,
                        tile=dict(map=key("scales"), at=[18, 13], id=key("road-69")),
                    ),
                    PIC,
                ],
            )
        )
        checkpoints.append(
            dict(
                id=branch + "-cut",
                after=branch,
                steps=[
                    pick("Bring the crew home"),
                    READ,
                    see(contract=key("escort"), contract_status="active"),
                    *crossing(),
                    see(event=key("order" if public else "force")),
                    PIC,
                ],
            )
        )
        if not public:
            checkpoints.append(
                dict(
                    id="siding",
                    after="sealed-cut",
                    steps=[
                        pick("Cover the train"),
                        action("battle", control="computer", until_round=2),
                        PIC,
                    ],
                )
            )
        complete = (
            [pick("Serve the order")]
            if public
            else [
                BATTLE,
                see(
                    battle_outcome="win",
                    round_min=p["hold_rounds"],
                    round_max=p["hold_rounds"],
                ),
            ]
        )
        total = balance + p["escort_pay"]
        case(
            branch,
            "Read the names on air and serve the order"
            if public
            else "Keep the roll private and hold the siding",
            "wire-cut" if public else "siding",
            "copy",
            [
                *complete,
                PIC,
                READ,
                see(
                    changed=key("truck"),
                    value=1,
                    tile=dict(map=key("cut"), at=[12, 16], id=key("grass-1")),
                ),
                PIC,
                see(flag=key("crew"), value=1),
                *returning(),
                see(
                    changed=key("loads"),
                    value=1,
                    tile=dict(map=key("scales"), at=[14, 15], id=key("tank")),
                ),
                pick("Settle the escort"),
                READ,
                see(
                    event=key("home"),
                    credits=total,
                    earnings=p["survey_pay"] + p["escort_pay"],
                    deductions=100,
                    contract=key("escort"),
                    contract_status="paid",
                ),
                PIC,
                pick("Keep exploring"),
                *entrance("desk"),
                see(event=key("home"), credits=total),
                *(
                    [pick("Keep exploring"), see(phase="exploration", quit=0)]
                    if public
                    else [pick("Close the chapter"), PIC, READ, see(phase="complete")]
                ),
                PIC,
            ],
        )
    case(
        "retreat",
        "Withdraw and try the same crossing again",
        "sealed-cut",
        "cover",
        [
            pick("Cover the train"),
            action("battle", control="retreat"),
            see(battle_outcome="retreat"),
            READ,
            see(flag=key("crew"), value=0),
            *entrance("bunk"),
            see(event=key("force")),
        ],
    )
    case(
        "delay",
        "Leave the decision open",
        "roll",
        "copy",
        [
            pick("Let me think"),
            see(flag=key("roll"), value=0),
            *entrance("bunk"),
            see(event=key("copy")),
        ],
    )
    ok, esc = move("accept"), move("cancel")
    steps = []
    for place_name, person, *_ in LOCALS:
        if person == "kit":
            continue
        if person == "min":
            steps.extend([*entrance("dock"), pick("Board for Sleet"), READ])
        steps.extend(
            [*entrance("meet-" + person), see(event=key("talk-" + person)), READ]
        )
    steps.extend(
        [
            *entrance("pier"),
            pick("Board for Calder"),
            READ,
            *entrance("garage"),
            pick("Repair for 150"),
            see(event=key("intact")),
            READ,
            pick("Leave"),
            see(credits=base, phase="exploration"),
        ]
    )
    case(
        "people",
        "Visit all street witnesses and check the repair shed",
        "signed",
        "garage",
        steps,
    )
    steps = []
    for door in ("yard", "lift-yard", "cut-yard", "salt-yard"):
        if door == "cut-yard":
            steps.extend([*entrance("dock"), pick("Board for Sleet"), READ])
        for band in ("Yard", "Line", "Reserve"):
            steps.extend(
                [*entrance(door), pick(band + " stock"), see(phase="shop"), esc]
            )
    steps.append(see(phase="exploration", credits=base))
    case(
        "markets",
        "Open every exchange and each of its three sales",
        "signed",
        "scrap",
        steps,
    )
    # Take an actual pilot to a second machine, through a sector transition
    # and across planets. Every allocation, purchase and payment is player input.
    checkpoints.append(
        dict(
            id="pair",
            after="wire",
            steps=[
                pick("Bring the crew home"),
                READ,
                *entrance("dock"),
                pick("Board for Sleet"),
                READ,
                *entrance("meet-kit"),
                pick("Hire Kit"),
                READ,
                *entrance("salt-yard"),
                pick("Yard stock"),
                ok,
                move("down"),
                ok,
                PIC,
                move("down"),
                ok,
                PIC,
                move("up"),
                ok,
                PIC,
                see(credits=base + p["survey_pay"] - 1300, owns=ROOK, value=1),
                esc,
                esc,
                esc,
                esc,
                see(phase="exploration", party_count=2, owned_mechs=2),
                move("menu"),
                move("down", 2),
                ok,
                move("down"),
                ok,
                move("down"),
                ok,
                PIC,
                move("down"),
                ok,
                see(phase="exploration"),
                PIC,
            ],
        )
    )
    case(
        "pair",
        "Hire Kit, buy and crew a Rook and return with both machines",
        "pair",
        "talk-kit",
        [
            *entrance("bunk"),
            pick("Serve the order"),
            READ,
            *entrance("pier"),
            pick("Board for Calder"),
            READ,
            see(world=key("calder"), party_count=2, owned_mechs=2),
            PIC,
            *entrance("desk"),
            pick("Settle the escort"),
            READ,
            see(
                event=key("home"),
                recruited=key("kit"),
                value=1,
                alive_party=2,
                owned_mechs=2,
            ),
            pick("Keep exploring"),
            PIC,
        ],
    )
    return dict(format=FORMAT, max_ticks=90000, checkpoints=checkpoints, cases=cases)
