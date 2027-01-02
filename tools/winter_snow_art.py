"""Original 16-pixel winter terrain and rail furniture. North is up, light is NW."""

from PIL import Image, ImageDraw
from landmark_art import TANK, DISH

INK = "0123456789abcdef"


def pixels(canvas):
    return [
        "".join(INK[i] for i in canvas.crop((0, y, 16, y + 1)).getdata())
        for y in range(16)
    ]


def snow(variant):
    im = Image.new("P", (16, 16), 7)
    d = ImageDraw.Draw(im)
    # Short windswept lips, with quiet ground between them. Each lip has
    # one flat glint and an offset shadow, never a field of white pixels.
    for x, y, length in (
        ((1, 4, 5), (9, 12, 3)),
        ((6, 7, 6),),
        ((-2, 13, 6), (11, 3, 2)),
        ((3, 9, 3),),
    )[variant % 4]:
        d.line((x + 1, y + 1, x + length, y + 1), fill=8)
        d.line((x, y, x + length - 1, y), fill=15)
        d.point((x + length, y - 1), fill=15)
    return im


def wilderness(kind, mask, variant=0):
    im = snow(variant)
    # Curved joins are decided in tile space. Never spill trees or cliff
    # faces onto the snow shoulder beyond their declared exposed edge.
    offsets = (3, 3, 2, 2, 2, 1, 1, 2, 2, 3, 3, 4, 4, 4, 3, 3)
    for y in range(16):
        for x in range(16):
            edges = (y, 15 - x, 15 - y, x)
            edge = min(
                (
                    z - offsets[(x if side in (0, 2) else y)]
                    for side, z in enumerate(edges)
                    if not mask & (1 << side)
                ),
                default=16,
            )
            if edge < 0:
                continue
            if kind == "lead":
                color = (15, 11, 3)[min(edge, 2)] if edge < 3 else 1
                if edge > 4 and (
                    (y == 6 and x in (8, 9, 10)) or (y == 14 and x in (2, 3))
                ):
                    color = 3
            elif kind == "fir":
                # Two firs at different heights, with snow on the windward boughs.
                color = 8 if edge < 2 else 7
                for cx, top, size in ((4, 5, 8), (11, 1, 11)):
                    h = y - top
                    if h == size and abs(x - cx) < 2:
                        color = 0
                    elif 0 <= h < size:
                        half = max(0, h // 2 - (1 if h in (4, 7) else 0))
                        if abs(x - cx) <= half:
                            color = (
                                15
                                if x <= cx and (h in (2, 5, 8) or h == 0)
                                else 3
                                if x < cx
                                else 1
                            )
            elif kind == "scree":
                # Low drifts with three broken boulders, leaving grey footing
                # visible all the way across. White caps face the wind.
                color = im.getpixel((x, y))
                for cx, cy, r in ((3, 4, 2), (10, 10, 3), (14, 3, 1)):
                    if abs(x - cx) + abs(y - cy) <= r:
                        color = 15 if y < cy else 8 if y == cy else 1
            else:
                # An uninterrupted cliff mass. Draw the tall exposed face at
                # the downhill boundary; an interior tile has only a hairline
                # fissure so adjacent cells cannot produce corrugated stripes.
                color = 7
                if edge <= 2:
                    color = 15
                if not mask & 4 and y >= 8 + (x // 5) % 2:
                    color = 1 if y > 12 or x in (2, 8, 9, 14) else 8
                elif (x, y) in ((3, 3), (4, 4), (4, 5), (5, 6), (6, 6), (7, 7)):
                    color = 8
                elif edge > 4 and (x, y) in ((10, 3), (11, 3), (12, 2)):
                    color = 15
            im.putpixel((x, y), color)
    return pixels(im)


def road(mask, rail=False, crossing=False):
    im = snow(1)
    d = ImageDraw.Draw(im)
    if rail or crossing:
        for y in range(2, 16, 5):
            d.rectangle((4, y, 13, y + 1), fill=6)
            d.line((4, y + 2, 13, y + 2), fill=8)
        for x in (5, 12):
            d.line((x, 0, x, 15), fill=15)
            d.line((x + 1, 0, x + 1, 15), fill=0)
    if mask:
        # A cleared strip, two wheel ruts and a lip of ploughed snow.
        ends = ((10, -4), (20, 10), (10, 20), (-4, 10))
        for width, ink in ((9, 15), (7, 8), (3, 7)):
            for i, end in enumerate(ends):
                if mask & (1 << i):
                    d.line(((10, 10), end), fill=ink, width=width)
            d.rectangle(
                (10 - width // 2, 10 - width // 2, 10 + width // 2, 10 + width // 2),
                fill=ink,
            )
    if crossing:
        for x in (5, 12):
            d.line((x, 6, x, 15), fill=0)
            d.line((x + 1, 6, x + 1, 15), fill=7)
    return pixels(im)


def building(part, industrial):
    im = snow(3)
    d = ImageDraw.Draw(im)
    if part in ("roof", "lip", "right", "ridge"):
        d.rectangle((0, 0, 15, 15), fill=7 if industrial else 3)
        d.line((0, 3, 15, 3), fill=15)
        d.line((0, 5, 15, 5), fill=8 if industrial else 1)
        d.line((0, 12, 15, 12), fill=15 if industrial else 7)
        if industrial:
            # Snow collects against a raised rib on the broad shed roof.
            d.line((3, 0, 3, 15), fill=8)
            d.line((2, 0, 2, 15), fill=15)
            d.line((4, 5, 12, 5), fill=7)
        else:
            d.line((2, 7, 12, 7), fill=3)
            d.line((2, 8, 12, 8), fill=1)
            d.line((1, 0, 1, 15), fill=3)
            d.line((0, 0, 0, 15), fill=7)
        if part in ("right", "lip"):
            d.polygon(((11, 0), (15, 4), (15, 15), (11, 15)), fill=8)
            d.line((10, 0, 10, 15), fill=15)
            d.line((15, 4, 15, 15), fill=0)
        if part == "ridge":
            d.rectangle((4, 1, 11, 5), fill=1)
            d.line((3, 0, 10, 0), fill=15)
        return pixels(im)
    # The front wall is recessed under the snow cornice. End the shadow
    # above the entrance cell so a doorway always has visible ground.
    right = part == "front-r"
    left = part == "front-l"
    x0 = 2 if left else 0
    x1 = 12 if right else 15
    d.rectangle((x0, 0, x1, 1), fill=15)
    d.rectangle((x0, 2, x1, 13), fill=8 if industrial else 3)
    d.line((x0, 3, x1, 3), fill=0)
    d.line((x0, 13, x1, 13), fill=0)
    if part == "door":
        d.rectangle((4, 5, 11, 13), fill=1)
        d.line((4, 5, 11, 5), fill=14)
        d.line((7, 7, 7, 13), fill=8)
        d.line((5, 14, 11, 14), fill=15)
        d.line((6, 15, 12, 15), fill=8)
    elif not left and not right:
        d.rectangle((4, 5, 11, 8), fill=1)
        d.line((4, 5, 9, 5), fill=11)
    if right:
        d.polygon(((12, 1), (15, 4), (15, 15), (12, 13)), fill=1)
    return pixels(im)


def fixture(kind):
    im = snow(2)
    d = ImageDraw.Draw(im)
    if kind in ("tank", "dish"):
        source = TANK if kind == "tank" else DISH
        for y, line in enumerate(source):
            for x, c in enumerate(line):
                if c != "2":
                    im.putpixel((x, y), int(c, 16))
        return pixels(im)
    if kind == "mast":
        d.polygon(((4, 14), (11, 14), (8, 5)), fill=8)
        d.line((8, 2, 8, 14), fill=0)
        d.line((2, 4, 13, 4), fill=0)
        d.line((2, 3, 6, 3), fill=15)
        d.rectangle((11, 1, 14, 3), fill=12)
    elif kind == "signal":
        d.rectangle((7, 4, 9, 14), fill=0)
        d.line((6, 13, 11, 13), fill=8)
        d.rectangle((5, 1, 10, 7), fill=0)
        d.rectangle((6, 2, 8, 3), fill=12)
        d.point((7, 5), fill=10)
    elif kind == "yard-wall":
        d.polygon(((0, 3), (15, 3), (15, 7), (0, 7)), fill=7)
        d.line((0, 3, 15, 3), fill=15)
        d.rectangle((0, 8, 15, 12), fill=4)
        d.line((0, 13, 15, 13), fill=0)
        d.line((5, 8, 9, 12), fill=8)
    elif kind == "fence":
        for x in (1, 11):
            d.line((x, 4, x + 2, 14), fill=0, width=2)
        d.line((0, 6, 15, 4), fill=15, width=2)
        d.line((0, 8, 15, 6), fill=6, width=2)
        d.line((0, 10, 15, 8), fill=8)
    elif kind == "plough":
        d.polygon(((1, 6), (10, 4), (14, 7), (14, 12), (4, 14), (1, 12)), fill=0)
        d.polygon(((1, 5), (10, 3), (14, 6), (4, 9)), fill=14)
        d.polygon(((4, 9), (14, 6), (14, 10), (4, 13)), fill=6)
        d.rectangle((6, 1, 10, 4), fill=1)
        d.line((6, 1, 10, 1), fill=15)
    return pixels(im)


def palette(b, key, paint):
    """Build editable tiles and the source-to-variant substitution table."""
    ground = [
        paint(f"snow-{i}", f"Wind-packed snow {i + 1}", pixels(snow(i)))
        for i in range(4)
    ]
    banks = {}
    for kind, terrain, color in (
        ("lead", "water", 1),
        ("fir", "woods", 3),
        ("scree", "rough", 8),
        ("scarp", "wall", 15),
    ):
        banks[kind] = [
            paint(
                f"{kind}-{i}",
                f"{kind.title()} edge {i}",
                wilderness(kind, i),
                terrain,
                color,
            )
            for i in range(16)
        ]
    lanes = {
        i: paint(f"plough-road-{i}", f"Ploughed lane {i}", road(i), color=8)
        for i in range(1, 16)
    }
    props = {
        kind: paint("winter-" + kind, kind.title(), fixture(kind), "wall", color)
        for kind, color in (
            ("tank", 4),
            ("dish", 11),
            ("mast", 12),
            ("signal", 12),
            ("fence", 6),
            ("plough", 14),
            ("yard-wall", 4),
        )
    }
    for industrial in (True, False):
        for part in (
            "roof",
            "lip",
            "right",
            "ridge",
            "front",
            "front-r",
            "front-l",
            "door",
        ):
            paint(
                ("works-" if industrial else "station-") + part,
                part + " in snow",
                building(part, industrial),
                "wall",
                8 if industrial else 3,
            )
    return ground, banks, lanes, props


def substitutions(tiles):
    """Names, rather than palette indices, keep the editor refresh reproducible."""
    result = {}
    lanes = {69: 5, 70: 10, 71: 14, 72: 6, 73: 12, 75: 9, 76: 11, 77: 3, 78: 7}
    roof = {
        121: "roof",
        117: "lip",
        123: "right",
        115: "door",
        116: "front",
        124: "front-l",
        125: "front",
        126: "front-r",
        241: "roof",
        247: "roof",
        248: "lip",
        233: "roof",
        231: "ridge",
        232: "roof",
        243: "right",
        242: "right",
        245: "front-l",
        236: "front",
        235: "door",
        249: "front-r",
    }
    old_roof = {
        182: "roof",
        179: "lip",
        180: "right",
        181: "front-r",
        183: "front",
        184: "front-l",
    }
    direct = {
        "crossroad": "plough-road-15",
        "ruts": "snow-2",
        "tank": "winter-tank",
        "dish": "winter-dish",
        "timber": "winter-fence",
        "land-230": "winter-signal",
        "land-214": "winter-yard-wall",
    }
    for tile in tiles:
        name = tile["id"].removeprefix("wq:")
        family, _, num = name.rpartition("-")
        n = int(num) if num.isdigit() else 0
        target = direct.get(name)
        if family in ("grass", "salt", "crust", "sand", "slip"):
            target = f"snow-{n % 4}"
        elif family in ("wood", "stone", "bank"):
            target = {"wood": "fir", "stone": "scree", "bank": "lead"}[family] + f"-{n}"
        elif family == "pan-road":
            target = "plough-road-5"
        elif family in ("land", "road") and n in lanes:
            target = f"plough-road-{lanes[n]}"
        elif family == "land" and n in roof:
            target = ("works-" if n < 200 else "station-") + roof[n]
        elif family == "roof" and n in old_roof:
            target = "station-" + old_roof[n]
        elif name.startswith(("span-", "gate-")) or name in ("deck", "lip"):
            target = "winter-" + name
        if target:
            result[tile["id"]] = "wq:" + target
    return result
