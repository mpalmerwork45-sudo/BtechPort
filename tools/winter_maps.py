"""Dry Creek. All roads and buildings are editable terrain, in whole tiles."""

from pathlib import Path
from art_editing import import_image
from campaign_terrain import brushes
from landmark_art import draw_art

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
# A stack of cribbing and a pair of striped uprights frame the cut.
TIMBER = [
    "2222222222222222", "2222222222222222", "2200000000000022", "20eee66666666002",
    "2066600000000080", "2000000000000080", "20eee66666666000", "2066600000000080",
    "2000000000000080", "20eee66666666000", "2066600000000080", "2000000000000080",
    "2208888888888880", "2220000000000000", "2222222222222222", "2222222222222222",
]


def maps(art):
    for name, label in (("opening", "Winter Quarters"), ("mara", "Mara signs the chit"),
                        ("bryan", "Bryan checks the film"), ("pike", "Pike checks the slip"),
                        ("teo", "Teo explains the battle")):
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
    tug = paint("tug", "Yard tractor", [
        "2222222222222222", "2222220000002222", "222220eeeeee0222",
        "222220b333b60222", "222220b333b60002", "200000e666ee0660",
        "0eeeeeee60e60000", "0f66666660e60222", "0e0006ee00000002",
        "0088806008888802", "2087800088778802", "2088802088778802",
        "2200088808888002", "2222222220000222", "2222222222222222",
        "2222222222222222"], color=14)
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
    deck = paint("deck", "Steel deck", ["8888888888888888", "7777777777777777",
                  "7877777777777787", "0000000000000000"] * 4)
    joint = paint("lip", "Loose expansion joint", [
        "8888888888888888", "7777777777777777", "7877777777777787",
        "0000000000000000", "ffffffffffffffff", "ee0000eeee0000ee",
        "e0000eeee0000eee", "0000eeee0000eeee", "0000000000000000",
        "8888888888888888", "7877777777777787", "0000000000000000",
        "8888888888888888", "7777777777777777", "7877777777777787",
        "0000000000000000"])

    grid = b.field(48, 64)

    def row(x, y, *indices):
        grid[y][x:x+len(indices)] = [land(idx) for idx in indices]

    def hall(x, y, width, vents):
        # Native ribbed roof, clipped right side and a shallow south face.
        row(x, y, *([121] * (width - 1)), 117)
        row(x, y+1, *([121] * (width - 1)), 123)
        for dx in vents:
            grid[y+1][x+dx] = land(119)
        row(x, y+2, *([121] * (width - 1)), 123)
        row(x, y+3, 124, *([116] * (width - 2)), 126)

    # The lake and the tree line are composed before cutting any pieces.
    for bank, x, y, rx, ry in (
        (b.trees, 5, 9, 4, 7), (b.stone, 15, 5, 6, 3),
        (b.stone, 32, 6, 6, 3), (b.trees, 42, 14, 4, 6),
        (b.water, 18, 25, 13, 3), (b.stone, 6, 30, 3, 2),
        (b.trees, 15, 32, 5, 2), (b.stone, 30, 32, 3, 1),
        (b.water, 42, 41, 4, 10), (b.trees, 5, 43, 3, 8),
        (b.trees, 12, 54, 3, 4), (b.trees, 35, 57, 7, 4),
        (b.stone, 5, 59, 3, 3), (b.water, 18, 60, 4, 2),
    ):
        b.grove(grid, bank, x, y, rx, ry)

    b.vertical(grid, 24, 4, 61)
    b.horizontal(grid, 17, 24, 34)
    b.horizontal(grid, 30, 24, 34)
    b.vertical(grid, 34, 17, 30)
    for x, y, idx in [(24, 17, 78), (34, 17, 73), (34, 30, 75), (24, 30, 78)]:
        row(x, y, idx)
    # Planked crossing. Both sides leave enough clearance for a moving Hawk.
    for y in range(22, 29):
        grid[y][23:26] = [joint if y == 24 else deck] * 3
    # Leave both rows above the lower bend clear for the Hawk's shoulders.
    for y in (21, 27, 35):
        row(21, y, 97)
        row(26, y, 97)
    grid[14][21] = grid[15][21] = grid[15][20] = stack
    b.shed(grid, 26, 9, 4, 3)
    grid[10][30] = b.dish
    grid[13][29] = b.tank
    grid[26][36] = stack

    # The four bays face onto the north road and its east-west cross street.
    # Preserve these bearings for Leden. Doors belong to their own maps.
    row(12, 35, *([214] * 9))
    row(27, 35, *([214] * 10))
    b.horizontal(grid, 46, 9, 37)
    grid[46][24] = crossroad
    for x, top, bottom in ((13, 41, 46), (19, 43, 46), (29, 43, 46), (29, 53, 56)):
        b.vertical(grid, x, top, bottom)
        if bottom == 46:
            row(x, bottom, 76)
    row(11, 41, 70, 70, 73)
    b.horizontal(grid, 56, 24, 29)
    row(24, 56, 78)
    row(29, 56, 75)

    hall(15, 39, 6, (1, 2))
    grid[40][21] = b.dish
    grid[48][15] = grid[48][16] = grid[40][34] = b.tank
    b.shed(grid, 17, 49, 5, 4)
    hall(27, 39, 6, (1, 4))
    grid[42][31] = land(115)
    # A raised blue inset roof differentiates the mess and the little clinic.
    for x, y, width in ((9, 38, 4), (27, 49, 6)):
        row(x, y, 247, *([241] * (width-2)), 248)
        row(x, y+1, 233, *([232] * (width-2)), 243)
        row(x, y+2, 245, *([236] * (width-2)), 249)
    row(28, 52, 244, 239, 239, 239, 240)
    # Enamel number boards make the turns in Mara's directions legible
    # even with the doorway off screen. Each is a separate editable tile.
    digits = ("75557", "26227", "71747", "71717", "55711")
    for n, (x, y) in enumerate(((29, 40), (19, 50), (19, 40), (29, 50)), 1):
        sign = ["7777777777777778", "7000000000000000", "7071111111111700"]
        for left, right in zip(digits[0], digits[n]):
            strokes = "".join("ee" if int(d) & bit else "11"
                              for d in (left, right) for bit in (4, 2, 1))
            sign.extend(["70" + strokes[:6] + "1" + strokes[6:] + "0"] * 2)
        sign.extend(["7071111111111700", "7000000000000000", "8000000000000000"])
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
        door("three", "third shed", 19, 43, "clock", icon=lamp),
        door("two", "stores", 19, 53, "stores", icon=lamp),
        door("gate", "gate post", 27, 36, "gate-post", person=key("gill")),
        door("pump", "fuel stop", 17, 47, "fuel", person=key("kit")),
        door("camp", "salt camp", 28, 12, "camp-desk", icon=lamp),
    ]
    yard = dict(id=key("dry-creek"), name="Dry Creek", origin=list(ORIGIN),
                rows=grid, entrances=doors, overlays=[])
    # Only the approach is populated in WQ01. Keep continuous countryside
    # behind the town, including when the author moves it to another sector.
    pieces = []
    for i, bank in enumerate((None, b.trees, b.stone, b.water)):
        cells = b.field(8, 8, i)
        if bank:
            b.grove(cells, bank, 4, 4, 2, 2)
        pieces.append(dict(id=key(f"block-{i}"), name=("Plain", "Creek", "Ridge", "Pool")[i], rows=cells))
    landscape = [[pieces[(x*37 + y*13 + (x*y)%43) % 4 if (x+y)%3 else 0]["id"]
                  for x in range(128)] for y in range(128)]
    for y in range(ORIGIN[1]//8 - 1, (ORIGIN[1]+64)//8 + 1):
        for x in range(ORIGIN[0]//8 - 1, (ORIGIN[0]+48)//8 + 1):
            landscape[y][x] = pieces[0]["id"]
    world = dict(id=key("antias"), name="Antias", pieces=landscape, patches=[], cities=[yard["id"]])

    def area(name, title, rect, event):
        return dict(id=key(name), name=title, rect=rect, map=yard["id"],
                    kind="road", repeat="always", enter=key(event))

    tractor = dict(id=key("yard-tug"), name="Recovery tractor", world=world["id"],
                   kind="vehicle", tile=tug, period=2,
                   stops=[[ORIGIN[0]+x, ORIGIN[1]+45] for x in (33, 32, 31, 30, 31, 32)])
    return dict(maps=[yard], tiles=b.tiles, worlds=[world], jigsaws=pieces,
                world_actors=[tractor], regions=[
        area("fork", "Cribbing stack", [22, 15, 5, 2], "fork-rules"),
        area("warning", "North span", [22, 20, 5, 3], "lip-rules"),
        area("joint", "Broken joint", [22, 24, 5, 2], "joint-rules"),
        area("bypass", "Haul road", [32, 24, 5, 2], "haul-rules"),
        area("north", "North gate", [22, 35, 5, 1], "gate-rules"),
        dict(id=key("yard"), name="Dry Creek", map=yard["id"], rect=[8, 35, 30, 23],
             kind="settlement", repeat="always"),
    ])
