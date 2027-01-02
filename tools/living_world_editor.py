"""World records share the mission inspector, transactions and undo stack."""

import copy
from tkinter import ttk
from adventure_editing import new_id
from editor_model import EditorError
from living_world_schema import KINDS, ACTORS
from world_editing import all_worlds

PAGES = (
    ("terrain_changes", "Terrain"),
    ("world_actors", "Actors"),
    ("travel_links", "Travel"),
    ("world_events", "Schedule"),
)


def description(collection, v):
    if collection == "regions":
        return f"{v.get('kind', 'region')} / {v.get('world', v.get('map'))} {v['rect']} / {v['repeat']}"
    if collection == "terrain_changes":
        return f"{v.get('world', v.get('map'))} {v['rect']} → {v['tile']}"
    if collection == "travel_links":
        return f"{v['from']} → {v['map']} {v['at']} / {v['minutes']} min"
    if collection == "world_actors":
        return f"{v['kind']} / {v['world']} / {len(v['stops'])} stops / {v['period']} min per stop"
    return f"Minute {v['minute']} → {v['event']}"


def area_fields(form, adventure, record, rect, default, world):
    # Keep map and world namespaces distinct even if the author reused an ID.
    worlds = [w["id"] for w in all_worlds(adventure)]
    if adventure.get("schema_version", 1) >= 4:
        form.field(
            "world",
            record.get("world", world or "Local map"),
            ["Local map", *worlds],
            label="Planet or local map",
        )
    form.field(
        "map",
        record.get("map", default),
        [m["id"] for m in adventure["maps"]],
        label="Map for local coordinates",
    )
    for key, value in zip(("x", "y", "width", "height"), record.get("rect", rect or [0, 0, 1, 1])):
        form.field(key, value, label=key.title() + " (tiles)")


def area(values):
    key = "world" if values.get("world", "Local map") != "Local map" else "map"
    return {key: values[key], "rect": [int(values[k]) for k in ("x", "y", "width", "height")]}


def region_fields(form, a, record):
    form.field("kind", record.get("kind", "Standard"), ["Standard", *KINDS], label="Region type")
    form.field(
        "change",
        record.get("change", "none"),
        ["none"] + [c["id"] for c in a.get("terrain_changes", [])],
        label="Depends on terrain change",
    )
    form.field(
        "active", str(record.get("active", 1)), ["0", "1"], label="Required state (0 original, 1 changed)"
    )


def edit(editor, collection, new, identity, rect, world, tile):
    from adventure_editor import Form

    doc = editor.document
    a = doc.adventure
    if a.get("schema_version", 1) < 4:
        raise EditorError("Enable large worlds (v4) to use terrain changes, actors, travel or schedules.")
    worlds = all_worlds(a)
    planets = [w["id"] for w in worlds]
    events = [e["id"] for e in a["events"]]
    listing = editor.listings[collection]
    identity = identity or next(iter(listing.selection()), None)
    if not new and not identity:
        return
    old = next((r for r in a.get(collection, []) if r["id"] == identity), None) if not new else None
    if not new and not old:
        raise EditorError("This definition is no longer in the project.")
    label = {
        "terrain_changes": "Terrain change",
        "world_actors": "Scheduled actor",
        "travel_links": "Travel link",
        "world_events": "Timed event",
    }[collection]
    record = old or dict(id=new_id(doc, collection, collection.rstrip("s")), name=label)
    if collection == "world_actors" and not planets:
        raise EditorError("Create a planet before adding an actor.")
    if collection == "travel_links" and (len(planets) < 2 or not any(w["cities"] for w in worlds)):
        raise EditorError("Travel needs two planets and a destination map placed on one of them.")
    f = Form(editor, label)
    f.field("id", record["id"])
    if collection != "world_events":
        f.field("name", record["name"])
    if collection == "terrain_changes":
        area_fields(f, a, record, rect, editor.owner.scene()["id"], world)
        hint = "The event applies a replacement tile to the rectangle. Turning it off reveals the original terrain."
    if collection in ("terrain_changes", "world_actors"):
        tiles = [t["id"] for t in a["tiles"]]
        f.field("tile", record.get("tile", tile or tiles[0]), tiles, label="Tile for appearance and movement")
    if collection == "world_actors":
        f.field("kind", record.get("kind", "npc"), ACTORS)
        f.field("world", record.get("world", world or planets[0]), planets)
        f.field("period", record.get("period", 5), label="Minutes per stop")
        f.field("event", record.get("event", "none"), ["none", *events], label="On contact")
        stops = record.get("stops", [rect[:2] if rect else [0, 0]])
        f.field("stops", "  ".join(f"{x},{y}" for x, y in stops), label="Planet tiles in route order")
        f.field("stop_tiles", "  ".join(record.get("stop_tiles", [])), label="Tile IDs per stop (optional)")
        hint = ("Enter pairs such as 10,12  11,12  12,12. The route loops. For different poses, "
                "enter one tile ID per stop in the same order, separated by spaces. "
                "Use the same terrain and overhead colour. Leave blank for one drawing throughout.")
    elif collection == "world_events":
        f.field("minute", record.get("minute", 60), label="Absolute minute from game start")
        f.field("event", record.get("event", events[0]), events)
        hint = "Runs once after the current event or combat ends. Earlier times run first."
    elif collection == "travel_links":
        source = record.get("from", world or planets[0])
        destinations = [m for w in worlds for m in w["cities"]]
        default = next((m for w in worlds if w["id"] != source for m in w["cities"]), destinations[0])
        f.field("from", source, planets, label="Departure planet")
        f.field("map", record.get("map", default), destinations, label="Landing map on another planet")
        for key, v in zip(("x", "y"), record.get("at", [12, 12])):
            f.field(key, v, label=f"Landing {key.upper()} (local half-tiles)")
        f.field("minutes", record.get("minutes", 720), label="Travel time in minutes")
        hint = "Use a travel event at the departure terminal. Define a separate link for the return journey."
    ttk.Label(f.body, text=hint, wraplength=490, padding=10).grid(
        row=f.row, column=0, columnspan=3, sticky="w"
    )

    def apply(v):
        if old and old["id"] != v["id"]:
            raise EditorError("Existing IDs stay stable. Create a new definition to change identity.")
        item = {k: v[k] for k in ("id", "name", "tile", "kind", "world", "from") if k in v}
        if v.get("event", "none") != "none":
            item["event"] = v["event"]
        if collection == "terrain_changes":
            item.pop("world", None)
            item.update(area(v))
        if collection == "world_actors":
            item["period"] = int(v["period"])
            try:
                points = [[int(n) for n in pair.split(",")] for pair in v["stops"].split()]
                if not 1 <= len(points) <= 64 or any(len(point) != 2 for point in points):
                    raise ValueError
            except ValueError as exc:
                raise EditorError("Use 1 to 64 tile pairs like 10,12  11,12.") from exc
            item["stops"] = points
            poses = v["stop_tiles"].split()
            if poses:
                if len(poses) != len(points):
                    raise EditorError("Supply one tile ID per stop or leave the field blank.")
                item["stop_tiles"] = poses
        if collection == "travel_links":
            item.update(map=v["map"], minutes=int(v["minutes"]), at=[int(v["x"]), int(v["y"])])
        if collection == "world_events":
            item.update(minute=int(v["minute"]))
        data = copy.deepcopy(doc.adventure)
        rows = data.setdefault(collection, [])
        if old:
            rows[rows.index(old)] = item
        else:
            rows.append(item)
        doc.replace_adventure(data)
        doc.validate()
        editor.owner.refresh()
        editor.refresh()
        listing.selection_set(item["id"])
        listing.see(item["id"])

    f.submit(apply)
    return f


def draw(world, planet, towns, z):
    canvas = world.canvas
    origins = {m["id"]: m["origin"] for m in towns}
    for collection, color in (("regions", "#ffc177"), ("terrain_changes", "#ff86ce")):
        for v in world.adventure.get(collection, []):
            if v.get("world") == planet:
                ox, oy = 0, 0
            elif v.get("map") in origins:
                ox, oy = origins[v["map"]]
            else:
                continue
            x, y, w, h = v["rect"]
            x += ox
            y += oy
            canvas.create_rectangle(
                x * z, y * z, (x + w) * z, (y + h) * z, outline=color, width=2, dash=(5, 3), tags=collection
            )
            if z >= 8:
                canvas.create_text(
                    x * z + 3, y * z + 3, text=v["name"], anchor="nw", fill=color, tags=collection
                )
    for actor in world.adventure.get("world_actors", []):
        if actor["world"] != planet:
            continue
        points = [((x + 0.5) * z, (y + 0.5) * z) for x, y in actor["stops"]]
        if len(points) > 1:
            canvas.create_line(*points, points[0], fill="#80ffff", width=2, dash=(3, 2), tags="world_actors")
        for i, (x, y) in enumerate(points):
            canvas.create_oval(
                x - 3,
                y - 3,
                x + 3,
                y + 3,
                fill="#fff" if i else "#80ffff",
                outline="#142029",
                tags="world_actors",
            )
        if z >= 8:
            canvas.create_text(
                *points[0], text=actor["name"], anchor="sw", fill="#80ffff", tags="world_actors"
            )
