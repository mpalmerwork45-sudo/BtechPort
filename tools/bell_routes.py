"""Input routes for The Bell Run. Walk the road by hand in both directions."""

from bell_maps import key, HOME, AWAY
from bell_story import HAWK, JENNER
from campaign_routes import FORMAT


def action(op, **fields):
    return dict(op=op, **fields)


def see(**fields):
    return action("assert", **fields)


def choose(label):
    return action("choose", label=label)


def visit(door):
    return [action("walk", entrance=key(door)), ENTER]


def press(button, n=1):
    return action("input", action=button, repeat=n)


def vesper(x, y):
    return see(world=key("vesper"), world_at=at(HOME, x, y), phase="exploration")


def at(origin, x, y):
    return [2 * (origin[0] + x), 2 * (origin[1] + y)]


def wall(opened):
    return see(
        changed=key("breach"),
        value=int(opened),
        tile=dict(map=key("bellwater"), at=[23, 12], id=key("road-70" if opened else "fence")),
        los={"map": key("bellwater"), "from": [42, 24], "to": [51, 24], "clear": int(opened)},
    )


def funds(p):
    return p["starting_credits"] + p["delivery_pay"] - 200


PIC = action("capture")
READ = action("pages")
ENTER = action("enter")
OK = press("accept")
IDLE = press("idle")
MENU = press("menu")
GO = choose("Defend the breach")
WIN = action("battle", control="computer")
PAY = choose("Collect pay and salvage")
WAVE = key("cutters")
GUN = key("brass")
RACKS = key("racks")


# Keyboard steps cover each bend, gate and seam. Use the ordinary door
# navigator only for optional local trips where the player can start anywhere.
def carry(p):
    return [
        PIC,
        READ,
        PIC,
        press("up", 4),
        ENTER,
        PIC,
        choose("Sign for the Jenner"),
        READ,
        see(
            contract=key("delivery"),
            contract_status="active",
            credits=p["starting_credits"] - 100,
            owned_mechs=1,
        ),
        see(owns=JENNER, value=0),
        vesper(7, 16),
        PIC,
        press("right", 20),
        vesper(17, 16),
        PIC,
        wall(False),
        see(tile=dict(map=key("bellwater"), at=[14, 17], id=key("roof-182"))),
        press("right", 14),
        vesper(24, 16),
        PIC,
        press("right", 28),
        vesper(38, 16),
        see(region=key("lake-road"), value=1),
        PIC,
        press("right", 48),
        vesper(62, 16),
        PIC,
        press("up", 2),
        ENTER,
        PIC,
        choose("Hand in bell and Jenner"),
        READ,
        see(
            contract=key("delivery"),
            contract_status="paid",
            owned_mechs=0,
            earnings=p["delivery_pay"],
            credits=funds(p),
            deductions=200,
        ),
        PIC,
        choose("Sail for Morrow"),
        READ,
        PIC,
        see(world=key("morrow"), world_at=at(AWAY, 11, 54)),
        press("right", 20),
        press("up", 48),
        see(region=key("switchback"), value=1, world_at=at(AWAY, 21, 30)),
        PIC,
        press("left", 10),
        press("up", 32),
        PIC,
        press("up", 2),
        ENTER,
        see(event=key("rescue")),
        PIC,
    ]


def rescue(fast):
    return [
        choose("Drop steel. Lift six." if fast else "Winch them up slowly"),
        PIC,
        READ,
        see(flag=key("gunners"), value=int(fast)),
        see(variable=RACKS, value=1 if fast else 2),
        see(objective=key("lift"), status="complete"),
        press("down", 33),
        press("right", 10),
        see(world_at=at(AWAY, 21, 30)),
        PIC,
        press("down", 48),
        press("left", 20),
        press("up", 4),
        ENTER,
        choose("Return to Vesper"),
        PIC,
        READ,
        vesper(62, 16),
        see(changed=key("mill-0"), value=1, tile=dict(map=key("bellwater"), at=[14, 17], id=key("burnt-182"))),
        see(discovered=dict(world=key("morrow"), at=[AWAY[0] + 20, AWAY[1] + 29], seen=1)),
        press("left", 48),
        vesper(38, 16),
        PIC,
        press("left", 28),
        vesper(24, 16),
        PIC,
        press("left", 14),
        vesper(17, 16),
        PIC,
        MENU,
        press("up"),
        OK,
        PIC,
        OK,
        MENU,
        press("up", 2),
        OK,
        PIC,
        OK,
        press("up", 6),
        ENTER,
        PIC,
        choose("Take the watch"),
        see(contract=key("watch-loan"), contract_status="active", mech=HAWK, armor_min=128),
        see(objective=key("return"), status="complete"),
        see(owns=HAWK, value=0),
        PIC,
        wall(False),
    ]


def crossing():
    # Move an actual mounted party through the new gap, from each side.
    return [
        action("walk", world=key("vesper"), at=at(HOME, 20, 13)),
        press("right", 14),
        vesper(27, 13),
        PIC,
        press("left", 14),
        vesper(20, 13),
        PIC,
    ]


def complete_watch(p, first=True):
    return [
        WIN,
        see(
            battle_outcome="win",
            objective=key("defend"),
            status="complete",
            event=key("ring" if first else "repeat"),
            round_min=p["hold_rounds"],
            round_max=p["hold_rounds"],
        ),
        PIC,
        READ,
        wall(True),
        see(phase="exploration", alive_party=1, quit=0),
        PIC,
    ]


def collect(p):
    reward = funds(p) + 1200
    return [
        *visit("office"),
        PIC,
        PAY,
        PIC,
        READ,
        see(
            contract=key("watch-loan"),
            contract_status="paid",
            credits=reward,
            earnings=p["delivery_pay"] + 1200,
            owned_mechs=1,
            owns=JENNER,
            value=1,
            mech=JENNER,
            ammo_max=0,
            armor_max=31,
        ),
        *visit("office"),
        see(event=key("after"), credits=reward, owned_mechs=1),
        READ,
        MENU,
        press("down", 2),
        OK,
        OK,
        OK,
        PIC,
        press("up"),
        OK,
        see(phase="exploration", formation="compact"),
    ]


def refit(p, racks):
    total = funds(p) + 1200 - p["repair_cost"]
    return [
        *visit("garage"),
        choose("Replace armour"),
        see(event=key("fixed"), credits=total, variable=RACKS, value=racks - 1, mech=JENNER, armor_min=60),
        READ,
        *visit("garage"),
        choose("Replace armour"),
        see(event=key("intact" if racks > 1 else "empty"), credits=total, variable=RACKS, value=racks - 1),
        READ,
        *([choose("Leave")] if racks == 1 else []),
        *visit("garage"),
        choose("Rearm"),
        see(credits=total - 60, mech=JENNER, ammo_min=1),
        READ,
    ]


def plan(p):
    opening = [GO, IDLE, PIC, see(event=key("spark")), wall(True)]
    checkpoints = [
        dict(id="approach", steps=[READ]),
        dict(id="rescue", steps=carry(p)),
        dict(id="crew", after="rescue", steps=rescue(True)),
        dict(id="steel", after="rescue", steps=rescue(False)),
        dict(id="breach", after="crew", steps=opening),
        dict(
            id="round-three",
            after="breach",
            steps=[
                OK,
                see(tactical_unit=GUN, unit_state="disabled", repair_left=GUN, value=2),
                action("battle", control="computer", until_round=3),
                see(tactical_unit=GUN, unit_state="active"),
                PIC,
            ],
        ),
        dict(id="earned", after="round-three", steps=complete_watch(p)),
        dict(id="paid", after="earned", steps=collect(p)),
        dict(
            id="slow-win",
            after="steel",
            steps=[
                *opening,
                action("battle", control="computer", until_round=3),
                see(tactical_unit=GUN, unit_state="disabled", repair_left=GUN, value=0),
                PIC,
                *complete_watch(p),
            ],
        ),
    ]

    def route(name, label, checkpoint, event, steps):
        return dict(id=name, name=label, checkpoint=checkpoint, event=key(event), steps=steps)

    cases = [
        route(
            "early",
            "Try the watch and packet before signing",
            "approach",
            "watch",
            [
                *visit("radio"),
                see(event=key("too-soon")),
                READ,
                *visit("dock"),
                see(event=key("no-job")),
                READ,
                see(
                    credits=p["starting_credits"],
                    contract=key("delivery"),
                    contract_status="offered",
                    owned_mechs=0,
                ),
                wall(False),
            ],
        ),
        route(
            "crew",
            "Lift six together, repair Brass and take payment",
            "paid",
            "rescue",
            [*refit(p, 1), *crossing(), see(phase="exploration", quit=0)],
        ),
        route(
            "steel",
            "Bring back two racks and defend without Brass",
            "slow-win",
            "rescue",
            [
                *collect(p),
                *refit(p, 2),
                *visit("radio"),
                GO,
                *complete_watch(p, False),
                see(variable=RACKS, value=1),
            ],
        ),
        route(
            "retreat",
            "Withdraw and retake the breach",
            "breach",
            "fight",
            [
                action("battle", control="retreat"),
                see(battle_outcome="retreat", stock=WAVE, value=6, objective=key("defend"), status="active"),
                READ,
                wall(True),
                *crossing(),
                *visit("radio"),
                GO,
                IDLE,
                see(stock=WAVE, value=4),
                *complete_watch(p),
                *collect(p),
            ],
        ),
        route(
            "reserve",
            "Spend armour and repeat the watch until the reserves are gone",
            "earned",
            "fit",
            [
                *visit("garage"),
                choose("Replace armour"),
                see(
                    event=key("fixed"),
                    credits=funds(p) - p["repair_cost"],
                    variable=RACKS,
                    value=0,
                    mech=HAWK,
                    armor_min=128,
                ),
                READ,
                *visit("radio"),
                GO,
                *complete_watch(p, False),
                *visit("garage"),
                choose("Replace armour"),
                see(event=key("empty"), credits=funds(p) - p["repair_cost"]),
                READ,
                choose("Leave"),
                *[
                    s
                    for _ in range(2)
                    for s in [*visit("radio"), GO, action("battle", control="retreat"), READ]
                ],
                see(stock=WAVE, value=0),
                *visit("radio"),
                GO,
                IDLE,
                see(stock=WAVE, value=0),
                see(group=key("point"), measure="alive", value=1),
                *complete_watch(p, False),
                see(earnings=p["delivery_pay"], credits=funds(p) - p["repair_cost"]),
            ],
        ),
        route(
            "return",
            "Revisit Number Nine and sail home with the salvaged Jenner",
            "paid",
            "echo",
            [
                *visit("dock"),
                choose("Sail for Morrow"),
                READ,
                *visit("mine"),
                see(event=key("crew-gone")),
                PIC,
                READ,
                *visit("ship"),
                choose("Return to Vesper"),
                see(event=key("home-again")),
                READ,
                wall(True),
                *crossing(),
                see(
                    phase="exploration",
                    alive_party=1,
                    quit=0,
                    credits=funds(p) + 1200,
                    owned_mechs=1,
                    changed=key("mill-5"),
                    value=1,
                ),
            ],
        ),
        route(
            "decline",
            "Decline the rescue and ask again",
            "rescue",
            "rescue",
            [
                choose("Wait"),
                see(objective=key("lift"), status="active"),
                *visit("ship"),
                see(event=key("no-boat")),
                READ,
                *visit("mine"),
                see(event=key("rescue"), variable=RACKS, value=1),
            ],
        ),
    ]
    return dict(format=FORMAT, max_ticks=90000, checkpoints=checkpoints, cases=cases)
