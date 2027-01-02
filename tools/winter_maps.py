"""Dry Creek. All roads and buildings are editable terrain, in whole tiles."""

from pathlib import Path
from art_editing import import_image
from campaign_terrain import brushes
from landmark_art import draw_art
from winter_span import gate_post, span, tractor
from winter_country import country

ROOT = Path(__file__).resolve().parents[1]
INPUTS = ROOT / "examples/authoring/winter-quarters"
ORIGIN = (488, 464)  # The yard junction straddles a sector boundary.
START = (20, 46)
TRUCK = (24, 11)
APRON = (28, 46)


def key(name):
    return "wq:" + name


def at(point):
    return [2 * coordinate for coordinate in point]


# Small physical thresholds sit against the wall. The red cross on the
# clinic and the striped sill at Recovery are visible from the road.
SILL = ["00000000", "0ef0ef00", "0e00e000", "08888880",
        "07777770", "08888880", "00000000", "........"]
CROSS = ["0ffffff0", "0ff44ff0", "0ff44ff0", "04444440",
         "04444440", "0ff44ff0", "0ff44ff0", "00000000"]
LIGHT = ["...00...", "..0ee0..", "...00...", "00000000",
         "07888770", "08777880", "00000000", "........"]
# Strapped stacks of timber mark the last turn before the span.
TIMBER = [
    "22222222222222a2", "2000000000002222", "20ee7eeee7e00222", "2066866668608022",
    "2000000000000802", "20ee7eeee7e00080", "2066866668608000", "2000000000000800",
    "20ee7eeee7e00080", "2066866668608000", "2000000000000800", "2206666666660080",
    "2220000000000000", "2222088888888880", "22a2200000000000", "2222222222222222",
]


def maps(art, *, terrain_seed=3025, joins_source=None, paydays=True):
    for name, label in (("maker", "Construction Kit"), ("opening", "Winter Quarters"), ("orbit", "Antias from orbit"),
                        ("flats", "The repair yards"), ("licence", "First day at the gate"),
                        ("form", "Accident chit"), ("mara", "Mara signs the chit"),
                        ("bryan", "Bryan checks the film"), ("pike", "Pike checks the slip"),
                        ("teo", "Teo explains the battle")):
        screen = import_image(INPUTS / (name + ".png"), "wq", art["images"])
        screen.update(id=key(name), name=label)
        art["images"].append(screen)
    if paydays:
        from winter_payday_story import SCENES
        for name, label in SCENES.items():
            screen = import_image(INPUTS / (name + ".png"), "wq", art["images"])
            screen.update(id=key(name), name=label)
            art["images"].append(screen)

    b = brushes(art, key, "wq", "Recovery threshold", SILL)
    cross = draw_art(art, "Infirmary cross", CROSS, 8, "wq")[0][0]
    lamp = draw_art(art, "Mess light", LIGHT, 8, "wq")[0][0]
    stack = key("timber")
    b.tiles.append(dict(id=stack, sheet="package:art", terrain="wall", mini_color=6,
                        graphic=draw_art(art, "Cribbing", TIMBER, prefix="wq")[0][0]))
    # Select named local bank references, never embed decoded CHI pixels.
    def land(idx):
        if idx in b.road:
            return b.road[idx]
        name = key(f"land-{idx}")
        if not any(t["id"] == name for t in b.tiles):
            road = 69 <= idx <= 78
            b.tiles.append(dict(id=name, sheet="chi:land", graphic=idx,
                                terrain="clear" if road else "wall", mini_color=7 if road else 9))
        return name

    def paint(name, label, rows, terrain="clear", color=7):
        image = draw_art(art, label, rows, prefix="wq")[0][0]
        b.tiles.append(dict(id=key(name), sheet="package:art", terrain=terrain,
                            mini_color=color, graphic=image))
        return key(name)

    # A yellow tractor shuttles between the single tank and the apron.
    # It passes behind the mechanic, never across a threshold. A clear
    # base lets the player pass it without trapping a borrowed machine.
    west, east = tractor(paint)
    ruts = paint("ruts", "Oil tracks", [
        "2222222222222222", "2222222222222222", "2222262222222222",
        "2266662222666662", "6626226666222226", "2222222222222222",
        "2222222222222222", "2222222222222222", "2222222222222222",
        "2222222222222222", "2666222226622222", "6222666666266666",
        "2222226662222222", "2222222222222222", "2222a22222222222",
        "2222222222222222"], color=2)
    # The DOS lane set has T pieces and elbows. Supply the missing four-way
    # as editable artwork, with an off-centre carriageway to meet all sides.
    crossroad = paint("crossroad", "Four way crossing", [
        "2222222207888807", "2222222207888807", "2222a22207888807",
        "2222222207888807", "2222222207888807", "2222222207888807",
        "2222222207888807", "2222222207888807", "2222222207888807",
        "0000000007888800", "7777777777888877", "8888888888888888",
        "8888888888888888", "8888888888888888", "0000000007888800",
        "7777777707888877"])
    grid = b.field(48, 64)

    def row(x, y, *indices):
        grid[y][x:x+len(indices)] = [land(idx) for idx in indices]

    # The final edge masks are resolved across the town border in country().
    for bank, x, y, rx, ry in (
        (b.trees, 5, 9, 4, 7), (b.stone, 15, 5, 6, 3),
        (b.stone, 32, 6, 6, 3), (b.trees, 42, 14, 4, 6),
        (b.water, 18, 25, 13, 3), (b.stone, 6, 30, 3, 2),
        (b.trees, 15, 32, 5, 2), (b.stone, 30, 32, 3, 1),
        (b.water, 42, 41, 4, 10), (b.trees, 5, 43, 3, 8),
        (b.trees, 12, 54, 3, 4), (b.trees, 35, 57, 7, 4),
        (b.stone, 5, 59, 3, 3), (b.water, 18, 60, 4, 2),
        (b.water, 12, 22, 3, 2), (b.water, 17, 28, 4, 2),
        (b.water, 8, 27, 3, 1), (b.water, 29, 24, 2, 2),
        (b.water, 39, 38, 2, 4), (b.water, 43, 49, 2, 5),
        (b.trees, 7, 38, 2, 2), (b.trees, 4, 48, 3, 3),
        (b.trees, 14, 34, 3, 1), (b.trees, 40, 18, 3, 2),
        (b.trees, 33, 54, 2, 3), (b.trees, 9, 10, 2, 3),
        (b.stone, 36, 8, 4, 2), (b.stone, 17, 7, 2, 3),
    ):
        b.grove(grid, bank, x, y, rx, ry)
    b.vertical(grid, 24, 4, 61)
    b.horizontal(grid, 17, 24, 34)
    b.horizontal(grid, 30, 24, 34)
    b.vertical(grid, 34, 17, 30)
    for x, y, idx in [(24, 17, 78), (34, 17, 73), (34, 30, 75), (24, 30, 78)]:
        row(x, y, idx)
    # Keep the shore masks on both banks. The bearing plates and posts
    # are part of the crossing, never freestanding corners over the water.
    for y, strip in enumerate(span(paint), 22):
        grid[y][23:26] = strip
    grid[14][21] = grid[15][21] = grid[15][20] = stack
    b.shed(grid, 26, 9, 4, 3)
    grid[10][30] = b.dish
    grid[13][29] = b.tank
    grid[26][36] = stack

    # The four bays face onto the north road and its east-west cross street.
    # Preserve these bearings for Leden. Doors belong to their own maps.
    row(12, 35, *([214] * 9))
    row(27, 35, *([214] * 10))
    grid[35][11] = grid[35][26] = gate_post(paint, west=False)
    grid[35][37] = grid[35][21] = gate_post(paint, west=True)
    b.horizontal(grid, 46, 9, 37)
    grid[46][24] = crossroad
    for x, top, bottom in ((13, 41, 46), (19, 43, 46), (29, 43, 46), (29, 53, 56)):
        b.vertical(grid, x, top, bottom)
        if bottom == 46:
            row(x, bottom, 76)
    # A turn meets Mara's sill from below. Link both southern sheds
    # around the back of the yard with a second through crossing.
    row(11, 41, 77, 70, 73)
    b.vertical(grid, 19, 53, 56)
    b.horizontal(grid, 56, 19, 29)
    row(19, 56, 77)
    grid[56][24] = crossroad
    row(29, 56, 75)

    # Shed Three has a shorter western wing. End its roof at the recess
    # and carry the exposed east face down to the corner of the long bay.
    row(15, 39, 121, 121, 121, 121, 121, 117)
    row(15, 40, 121, 121, 121, 121, 121, 123)
    row(15, 41, 124, 125, 126, 121, 121, 123)
    row(18, 42, 124, 115, 126)
    grid[40][21] = b.dish
    grid[48][15] = grid[48][16] = grid[40][34] = b.tank
    b.shed(grid, 17, 49, 5, 4)

    # Align the opening with the 01 sign, approach road and live sill.
    # The returns (119) belong at a change of roof depth.
    row(27, 39, 121, 121, 121, 121, 121, 117)
    row(27, 40, 121, 121, 121, 121, 121, 123)
    row(27, 41, 121, 121, 121, 121, 121, 123)
    row(27, 42, 124, 116, 115, 125, 116, 126)
    # The little clinic has a rooftop fixture. The mess steps down and
    # right onto a second frontage, with its door under the number board.
    row(9, 38, 247, 241, 241, 248)
    row(9, 39, 233, 231, 232, 243)
    row(9, 40, 245, 236, 235, 249)
    row(27, 49, 247, 241, 241, 241, 248)
    row(27, 50, 233, 232, 232, 231, 243, 248)
    row(27, 51, 245, 236, 236, 236, 249, 242)
    row(28, 52, 245, 235, 236, 236, 249)
    # Enamel number boards make the turns in Mara's directions legible
    # even with the doorway off screen. Each is a separate editable tile.
    digits = ("75557", "26227", "71747", "71717", "55711")
    for n, (x, y) in enumerate(((29, 40), (19, 50), (19, 40), (29, 50)), 1):
        sign = ["ffffffffffffff78", "f111111111111170"]
        for left, right in zip(digits[0], digits[n]):
            strokes = "".join("ee" if int(d) & bit else "11"
                              for d in (left, right) for bit in (4, 2, 1))
            sign.extend(["7" + strokes[:6] + "1" + strokes[6:] + "70"] * 2)
        sign.extend(["7111111111111170", "7777777777777770", "8088888888888880", "8800000000000000"])
        grid[y][x] = paint(f"bay-{n}", f"Shed {n}", sign, "wall", 9)
    for x, y in ((10, 48), (34, 49), (35, 49), (18, 37)):
        grid[y][x] = stack
    for x, y in ((9, 43), (33, 44), (20, 54), (26, 54)):
        grid[y][x] = land(230)
    grid[45][30:34] = [ruts] * 4

    def door(name, label, x, y, target, **attrs):
        return dict(id=key(name), name=label, at=at((x, y)), event=key(target), **attrs)

    doors = [
        door("clinic", "infirmary", 11, 41, "clinic-door", icon=cross),
        door("shop", "Recovery bay", 29, 43, "recovery", icon=b.doors),
        door("mess", "night mess", 29, 53, "mess-door", icon=lamp),
        door("three", "third shed", 19, 43, "college-door" if paydays else "clock", icon=lamp),
        door("two", "stores", 19, 53, "stores", icon=lamp),
        door("gate", "gate post", 27, 36, "gate-post-new" if paydays else "gate-post", person=key("gill")),
        door("pump", "fuel stop", 17, 47, "fuel", person=key("kit")),
        door("camp", "salt camp", 28, 12, "camp-desk", icon=lamp),
    ]
    # A counter next to the clinic remains open after Mara gets back to work.
    doors.append(door("dispensary","medical supplies",10,41,"kit-counter",icon=lamp))
    yard = dict(id=key("dry-creek"), name="Dry Creek", origin=list(ORIGIN),
                rows=grid, entrances=doors, overlays=[])
    # Match the local rock, water and forest edges to the regional terrain.
    for index in (71, 78):
        b.road[index] = land(index)
    from winter_pump_country import rail_tiles
    freight=rail_tiles(paint)
    marks = None
    if paydays:
        from winter_payday_maps import fixtures, town
        marks = fixtures(paint)
        town(b, key, land, lamp, yard)
    landscape, pieces = country(b, key, grid, ORIGIN, paint, terrain_seed, joins_source,
                                freight=freight, payday=marks)
    from winter_pump_country import settlements
    # Raised pipe and red handwheel mark the low-road bend at walking scale.
    valve = paint("valve", "Intake valve", [
        "2222222222222222", "2222222000222222", "2222220444022222", "222220c040c02222",
        "2222204040402222", "222220c040c02222", "2222220444022222", "2222222080222222",
        "2220000770000222", "2207777ff7777022", "2208888778888022", "2200000880000022",
        "2222208778022222", "2222220880222222", "2222222000022222", "2222222222222222"], "wall", 4)
    districts = [yard, *settlements(b, key, ORIGIN, pieces, landscape, lamp, valve)]
    arenas, joins = [], []
    if paydays:
        from winter_payday_maps import locations
        new_sites, ring, joins = locations(b, key, land, lamp, ORIGIN, pieces, landscape, marks, yard)
        districts.extend(new_sites)
        arenas.append(ring)
    world = dict(id=key("antias"), name="Antias", wading_tiles=2, pieces=landscape, patches=joins, cities=[d["id"] for d in districts])

    def area(name, title, rect, event):
        return dict(id=key(name), name=title, rect=rect, map=yard["id"],
                    kind="road", repeat="always", enter=key(event))

    # Face the direction of arrival, including the move from stop 5 to 0.
    shuttle = dict(id=key("yard-tug"), name="Recovery tractor", world=world["id"],
                   kind="vehicle", tile=west, period=2,
                   stop_tiles=[east, west, west, west, east, east],
                   stops=[[ORIGIN[0]+x, ORIGIN[1]+45] for x in (33, 32, 31, 30, 31, 32)])
    from winter_leden import planet
    winter, stops = planet(b,key,paint,yard,art,lamp,pieces)
    # The survey links run the college trainer. One minute to settle into
    # the controls; crew, earnings, discovery and the job ticket stay yours.
    links=[dict(id=key(name),name=label,**{"from":key(source)},map=key(dest),at=at(point),minutes=1)
           for name,label,source,dest,point in (
               ("survey-out","Postal survey reel","antias","post-yard",START),
               ("survey-back","Leave the trainer","leden","dry-creek",(19,54)))]
    scars=[dict(id=key("shed-scar-"+str(n)),name="Shed Three damage "+str(n),
                map=yard["id"],rect=rect,tile=b.ruin[b.slate[n]])
           for n,rect in enumerate(([16,39,3,1],[20,40,1,2],[18,42,2,1]))]
    if paydays:
        scars.extend([
            dict(id=key("raised-scout"),name="Raised scout",map=key("salt-pan"),
                 rect=[19,10,1,1],tile=key("sled-ruts")),
            dict(id=key("raised-skid"),name="Raised equipment",map=key("salt-pan"),
                 rect=[23,6,1,1],tile=key("sled-ruts")),
            dict(id=key("tractor-mend"),name="Teo's running tractor",map=key("dry-creek"),
                 rect=[22,54,1,1],tile=east),
        ])
    grades = [
        dict(id=key(name),name=title,map=key("limekiln"),rect=rect,kind="road",repeat="always",enter=key(name))
        for name,title,rect in (("rim-switchback","Barrel switchback",[22,22,5,5]),
                                ("rim-short","Steep chalk cut",[8,14,5,3]))
    ] if paydays else []
    return dict(maps=districts+stops+arenas, tiles=b.tiles, worlds=[world,winter], jigsaws=pieces,
                travel_links=links,terrain_changes=scars,
                world_actors=[shuttle], regions=[
        area("fork", "Cribbing stack", [22, 15, 5, 2], "fork-rules"),
        area("warning", "North span", [22, 20, 5, 3], "lip-rules"),
        area("joint", "Broken joint", [22, 24, 5, 2], "joint-rules"),
        area("bypass", "Haul road", [32, 24, 5, 2], "haul-rules"),
        area("north", "North gate", [22, 35, 5, 1], "gate-rules"),
        dict(id=key("yard"), name="Dry Creek", map=yard["id"], rect=[8, 35, 30, 23],
             kind="settlement", repeat="always"),
    ]+grades)
