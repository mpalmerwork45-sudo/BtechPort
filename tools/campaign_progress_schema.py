"""Contracts, named combat actors and repeatable reserves for v4 campaigns."""

from authoring_contract import ID, array, enum, integer, obj

COLLECTIONS = ("contracts", "tactical_units")
CONTRACT_STATES = ("offered", "active", "paid", "abandoned")
UNIT_STATES = ("ready", "active", "arrived", "destroyed", "disabled", "withdrawn")
CONTRACT_ACTIONS = ("accept", "settle", "abandon")
UNIT_ACTIONS = ("disable", "repair")
OPS = ("contract", "pay_debt", "tactical_unit")
CONDITIONS = (
    "contract",
    "loan_charge",
    "debt",
    "earnings",
    "deductions",
    "owns",
    "recruited",
    "unit_state",
    "repair_left",
)
CONDITION_IDS = {
    "contract": "contracts",
    "loan_charge": "contracts",
    "owns": "mechs",
    "recruited": "people",
    "unit_state": "tactical_units",
    "repair_left": "tactical_units",
}
NAME = dict(type="string", minLength=1, maxLength=63)
AMOUNT = 999999
MAX_ACCOUNT = 4294967295


def extend(schema):
    p = schema["properties"]
    amount = integer(0, AMOUNT)
    terms = dict(id=ID, name=NAME, objective=ID, fee=amount, pay=amount, deduction=amount)
    contract = obj(dict(**terms, license=ID, evidence=ID, mech=ID, damage_fee=amount), terms)
    contract["allOf"] = [
        {"if": {"required": ["mech"]}, "then": {"required": ["damage_fee"]}},
        {"if": {"required": ["damage_fee"]}, "then": {"required": ["mech"]}},
    ]
    p["contracts"] = array(contract, 0, 32)
    unit = obj(
        dict(id=ID, name=NAME, initial=enum("ready", "disabled"), repair_rounds=integer(1, 255)),
        ["id", "name", "initial"],
    )
    unit.update(
        {"if": {"properties": {"initial": {"const": "disabled"}}}, "then": {"required": ["repair_rounds"]}}
    )
    p["tactical_units"] = array(unit, 0, 32)
    group = p["combat_groups"]["items"]
    group["properties"]["repeatable"] = integer(0, 1)
    group["properties"]["units"]["items"]["properties"]["unit"] = ID
    group["allOf"] = [
        {
            "if": {"required": ["repeatable"]},
            "then": {"required": ["stock"], "properties": {"reserve": {"const": 1}}},
        }
    ]
    events = p["events"]["items"]["oneOf"]
    by_op = {e["properties"]["op"]["const"]: e for e in events}
    by_op["recruit"]["properties"]["cost"] = amount
    for op, extra in (
        ("contract", dict(contract=ID, action=enum(*CONTRACT_ACTIONS))),
        ("pay_debt", dict(amount=integer(1, MAX_ACCOUNT))),
        ("tactical_unit", dict(unit=ID, action=enum(*UNIT_ACTIONS))),
    ):
        fields = dict(id=ID, op={"const": op}, next=ID, failure=ID, unchanged=ID, **extra)
        events.append(obj(fields, fields))
    checks = by_op["check"]["properties"]["conditions"]["items"]["oneOf"]
    for kind, value in (
        ("contract", enum(*CONTRACT_STATES)),
        ("loan_charge", amount),
        ("debt", integer(0, MAX_ACCOUNT)),
        ("earnings", integer(0, MAX_ACCOUNT)),
        ("deductions", integer(0, MAX_ACCOUNT)),
        ("owns", integer(0, 1)),
        ("recruited", integer(0, 1)),
        ("unit_state", enum(*UNIT_STATES)),
        ("repair_left", integer(0, 255)),
    ):
        comparisons = (
            ("eq", "ne") if kind in ("contract", "unit_state") else ("eq", "ne", "lt", "le", "gt", "ge")
        )
        fields = dict(kind={"const": kind}, compare=enum(*comparisons), value=value)
        if kind in CONDITION_IDS:
            fields["id"] = ID
        checks.append(obj(fields, fields))
    schema["$comment"] += " Contracts and tactical progression require runtime 0.6.0 and use save version 56."


PANELS = ("left_arm", "left_torso", "left_leg", "head", "center_torso", "right_arm", "right_torso",
          "right_leg", "left_rear", "center_rear", "right_rear")


def extend_fleet(schema):
    p = schema["properties"]
    for world in (p["worlds"]["items"], p["world"]):
        world["properties"]["wading_tiles"] = integer(0, 8)
    p["combat_groups"]["items"]["properties"]["units"]["items"]["properties"]["spotter"] = ID
    contract = p["contracts"]["items"]
    contract["properties"].update(
        issue_damage=obj(dict(panel=enum(*PANELS), points=integer(1, 255)), ["panel", "points"]),
        price_per_point=integer(1, AMOUNT))
    for field in ("issue_damage", "price_per_point"):
        contract["allOf"].append({"if": {"required": [field]}, "then": {"required": ["mech"]}})
    events = p["events"]["items"]["oneOf"]
    check = next(e for e in events if e["properties"]["op"].get("const") == "check")
    fields = dict(kind={"const": "group_kills"}, id=ID, compare=enum("eq", "ne", "lt", "le", "gt", "ge"),
                  value=integer(0, 65535))
    check["properties"]["conditions"]["items"]["oneOf"].append(obj(fields, fields))
    for op, extra in (("owned_service", dict(bay=enum("most_valuable","bay_1","bay_2","bay_3","bay_4"),
                          at=array(integer(0,127),2,2),cost=integer(0,AMOUNT),
                          rounds=integer(1,255),failure=ID,unchanged=ID)), ("hangar", {}), ("load_game", {}),
                         ("supply", dict(item=enum("medical","surgery","mapper"),cost=integer(0,AMOUNT),failure=ID,unchanged=ID)),
                         ("payment", dict(cost=integer(0,AMOUNT),pay=integer(0,AMOUNT),failure=ID)),
                         ("loan_strain", dict(contract=ID, points=integer(1, 255), failure=ID))):
        fields = dict(id=ID, op={"const": op}, next=ID, **extra)
        events.append(obj(fields, fields))
    p["encounters"]["items"]["properties"]["practice_mech"] = ID
    p["encounters"]["items"]["properties"]["arm_arc"] = obj(
        dict(mech=ID, facing=enum("north", "east", "south", "west")), ["mech", "facing"])
    for event in events:
        if event["properties"]["op"].get("const") in ("say", "picture"):
            event["properties"]["sound"] = integer(1, 18)
    p["people"]["items"]["properties"]["health"] = integer(1,120)
