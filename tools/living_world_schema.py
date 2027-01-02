"""Optional geography, schedules and travel in standalone v4 campaigns."""

from authoring_contract import ID, array, enum, integer, obj

KINDS = ("district", "road", "terrain", "encounter", "settlement")
ACTORS = ("npc", "vehicle", "train", "post")
MAX_MINUTE = 1_000_000_000
COLLECTIONS = ("terrain_changes", "world_actors", "travel_links", "world_events")


def extend(schema):
    p = schema["properties"]
    region = p["regions"]["items"]
    name = region["properties"]["name"]
    rect = dict(
        type="array",
        minItems=4,
        maxItems=4,
        items=integer(0, 1024),
        prefixItems=[integer(0, 1023), integer(0, 1023), integer(1, 1024), integer(1, 1024)],
    )
    area = dict(map=ID, world=ID, rect=rect)
    location = [dict(required=["map"]), dict(required=["world"])]
    region["properties"].update(**area, kind=enum(*KINDS), change=ID, active=integer(0, 1))
    region["required"].remove("map")
    region.update(oneOf=location, dependentRequired={"change": ["active"], "active": ["change"]})
    change = obj(dict(id=ID, name=name, tile=ID, **area), ["id", "name", "tile", "rect"])
    change.update(oneOf=location)
    p["terrain_changes"] = array(change, 0, 128)
    duration = integer(1, 1_000_000)
    actor = obj(
        dict(
            id=ID,
            name=name,
            kind=enum(*ACTORS),
            world=ID,
            tile=ID,
            event=ID,
            period=duration,
            stops=array(array(integer(0, 1023), 2, 2), 1, 64),
            stop_tiles=array(ID, 1, 64),
        ),
        ["id", "name", "kind", "world", "tile", "period", "stops"],
    )
    p["world_actors"] = array(actor, 0, 32)
    travel = {
        "id": ID,
        "name": name,
        "from": ID,
        "map": ID,
        "at": array(integer(0, 127), 2, 2),
        "minutes": duration,
    }
    p["travel_links"] = array(obj(travel, list(travel)), 0, 64)
    p["world_events"] = array(
        obj(dict(id=ID, minute=integer(1, MAX_MINUTE), event=ID), ["id", "minute", "event"]), 0, 64
    )
    group = p["combat_groups"]["items"]
    group["properties"]["stock"] = integer(0, 65535)
    group.update(dependentSchemas={"stock": {"properties": {"reserve": {"const": 1}}}})
    events = p["events"]["items"]["oneOf"]
    ops = {e["properties"]["op"]["const"]: e for e in events}
    for key, extra in (
        ("terrain", dict(change=ID, value=integer(0, 1))),
        ("actor", dict(actor=ID, value=integer(0, 1))),
        ("wait", dict(minutes=duration)),
        ("travel", dict(link=ID)),
    ):
        fields = dict(id=ID, op={"const": key}, next=ID, failure=ID, **extra)
        events.append(obj({**fields, "portrait": ops["end"]["properties"]["portrait"]}, list(fields)))
    conditions = ops["check"]["properties"]["conditions"]["items"]["oneOf"]
    for key, limit in (
        ("minutes", MAX_MINUTE),
        ("enabled", 1),
        ("changed", 1),
        ("stop", 63),
        ("stock", 65535),
    ):
        fields = dict(
            kind={"const": key}, compare=enum("eq", "ne", "lt", "le", "gt", "ge"), value=integer(0, limit)
        )
        if key != "minutes":
            fields["id"] = ID
        conditions.append(obj(fields, list(fields)))
    schema["$comment"] += " Living world features require runtime 0.5.0 and use save version 55."
