"""Leden's ice tongues, south postal road and linked winter yard, in whole tiles."""

from math import sin
from PIL import Image, ImageDraw
from winter_country import SIDES
from winter_snow_art import palette, road

ORIGIN = (704, 688)
FAMILIES = ("snow", "lead", "fir", "scree", "scarp")
WIDTH = 128


def districts():
    # Two landmasses face each other across a long crooked sound. The uplands
    # on the east slope drain west into it. Walkable passes split the high ridge.
    rows = []
    for y in range(WIDTH):
        row = []
        for x in range(WIDTH):
            u = x + 2.7 * sin(y * 0.17) + 2 * sin((x + y) * 0.10)
            v = y + 2.2 * sin(x * 0.22) + 1.5 * sin((y - x) * 0.19)
            west = ((u - 29) / 27) ** 2 + ((v - 62) / 46) ** 2
            east = ((u - 91) / 32) ** 2 + ((v - 63) / 60) ** 2
            island = ((u - 48) / 9) ** 2 + ((v - 111) / 7) ** 2
            coast = min(west, east, island)
            kind = 1
            if coast < 1:
                kind = 0
                ridge = (
                    abs(u - (91 + 8 * sin(v * 0.071)))
                    if east < west
                    else abs(u - (27 + 7 * sin(v * 0.08)))
                )
                if (
                    ridge < 2.2
                    and 0.07 < coast < 0.86
                    and int(v) % 29 not in range(5, 9)
                ):
                    kind = 4
                elif ridge < 6.5 and coast < 0.9:
                    kind = 3
                elif sin(u * 0.15 + v * 0.09) + sin(v * 0.17 - u * 0.04) > 0.65:
                    kind = 2
                # Saltwater cuts extend inland from the western coast of the eastern sheet.
                if (
                    east < west
                    and u < 87
                    and min(
                        abs(v - 37 - 0.32 * (u - 72)),
                        abs(v - 61 + 0.27 * (u - 72)),
                        abs(v - 101 - 0.14 * (u - 72)),
                    )
                    < 1.9
                ):
                    kind = 1
            # The upper ice tongue narrows into the polar sea before the map limit.
            if min(x, y, 127 - x, 127 - y) < 3:
                kind = 1
            row.append(kind)
        rows.append(row)
    return rows


def shape(join, corner):
    """Cache a coherent eight-tile footprint. Corners are open only when
    all four neighbours share the material, including the diagonal."""
    cells = set()
    for y in range(8):
        for x in range(8):
            distances = (y, 7 - x, 7 - y, x)
            positions = (x, y, 7 - x, 7 - y)
            if not all(
                join & 1 << i or d >= (1, 2, 2, 1, 1, 2, 2, 1)[positions[i]]
                for i, d in enumerate(distances)
            ):
                continue
            if min(x, 7 - x) < 2 and min(y, 7 - y) < 2:
                which = 0 if x < 4 and y < 4 else 1 if y < 4 else 3 if x < 4 else 2
                if not corner & 1 << which:
                    continue
            cells.add((x, y))
    return cells


def depot(name, label, x, y, w, h, door, event, terrain, key, icon):
    ox, oy = ORIGIN
    rows = [[terrain(u, v) for u in range(x, x + w)] for v in range(y, y + h)]
    return dict(
        id=key(name),
        name=label,
        origin=[ox + x, oy + y],
        rows=rows,
        overlays=[],
        entrances=[
            dict(
                id=key(name + "-door"),
                name="post office" if name == "switch-house" else "weather hut",
                at=[2 * (door[0] - x), 2 * (door[1] - y)],
                event=key(event),
                icon=icon,
            )
        ],
    )


def roof(rows, x, y, w, h, key, industrial=False):
    prefix = "works-" if industrial else "station-"
    for j in range(h):
        for i in range(w):
            part = "roof"
            if j == h - 1:
                part = (
                    "front-l"
                    if i == 0
                    else "front-r"
                    if i == w - 1
                    else "door"
                    if i == w // 2
                    else "front"
                )
            elif i == w - 1:
                part = "lip" if j == 0 else "right"
            rows[y + j][x + i] = key(prefix + part)


def planet(b, key, paint, yard, art, lamp, pieces):
    ground, banks, lanes, props = palette(b, key, paint)
    # These slips and piers are our own small drawings. Exchange their green
    # bank pixels for snow; preserve the timber, bearing plates and signal lamps.
    images = {i["id"]: i for i in art["images"]}
    from art_editing import DEFAULT_COLORS

    inks = {ink: f"{i:x}" for i, ink in enumerate(DEFAULT_COLORS)}
    for t in b.tiles[:]:
        name = t["id"].split(":")[1]
        if name.startswith(("span-", "gate-")) or name in ("deck", "lip"):
            lines = images[t["graphic"]]["frames"][0]
            strokes = [
                "".join(inks[row[i : i + 6]] for i in range(0, len(row), 8))
                for row in lines
            ]
            strokes = [
                r.translate(str.maketrans({"2": "7", "a": "f"})) for r in strokes
            ]
            paint(
                "winter-" + name, "Snow " + name, strokes, t["terrain"], t["mini_color"]
            )
    rail = paint("winter-rail", "Frosted rail", road(0, rail=True), color=6)
    crossing = paint("winter-level", "Level crossing", road(10, crossing=True), color=6)
    coarse = districts()
    ox, oy = ORIGIN
    # Make the mine shelf broad enough for a town. Taper the country beyond
    # the rail/post circuit along an open valley instead of clearing a rectangle.
    for by, row in enumerate(coarse):
        for bx, kind in enumerate(row):
            x, y = 8 * bx - ox, 8 * by - oy
            if ((x - 68) / 113) ** 2 + ((y - 49) / 79) ** 2 < 1:
                row[bx] = 0
    masks = {}

    def raw(kind, join, corner, variant):
        token = (kind, join, corner, variant)
        if token not in masks:
            cells = [
                [ground[(x * 3 + y * 5 + x * y + variant) % 4] for x in range(8)]
                for y in range(8)
            ]
            if kind:
                full = shape(join, corner)
                for x, y in full:
                    mask = sum(
                        1 << i
                        for i, (dx, dy) in enumerate(SIDES)
                        if (x + dx, y + dy) in full
                        or (
                            (x + dx not in range(8) or y + dy not in range(8))
                            and join & 1 << i
                        )
                    )
                    cells[y][x] = banks[FAMILIES[kind]][mask]
            masks[token] = cells
        return masks[token]

    # Paint continuous local features, then select their edge tiles and finally
    # cut the whole surface into pieces. The low road actually crosses the lead.
    left, top = -26, -23
    bed = Image.new("L", (213, 149))
    d = ImageDraw.Draw(bed)

    def line(points, kind, width):
        d.line(
            [(x - left, y - top) for x, y in points],
            fill=kind,
            width=width,
            joint="curve",
        )

    def grove(x, y, rx, ry, kind):
        d.ellipse((x - rx - left, y - ry - top, x + rx - left, y + ry - top), fill=kind)

    line([(-9, 0), (1, 6), (14, 2), (37, -4), (53, 8), (64, 12), (69, 5)], 4, 4)
    line(
        [
            (60, 23),
            (72, 33),
            (85, 36),
            (95, 50),
            (103, 57),
            (104, 69),
            (96, 78),
            (99, 88),
            (110, 100),
            (129, 105),
            (149, 102),
            (165, 108),
        ],
        1,
        3,
    )
    grove(83, 35, 8, 4, 1)
    grove(132, 105, 12, 4, 1)
    line([(32, 105), (44, 102), (53, 98), (68, 101), (75, 111), (94, 116)], 4, 5)
    for area in (
        (54, 53, 7, 4),
        (65, 57, 5, 3),
        (76, 77, 8, 4),
        (113, 81, 9, 4),
        (125, 58, 7, 4),
        (31, 74, 6, 4),
        (93, 98, 5, 4),
        (55, 28, 8, 4),
        (161, 63, 12, 6),
        (10, 89, 6, 5),
    ):
        grove(*area, 2)
    for area in (
        (42, 82, 7, 3),
        (74, 97, 5, 3),
        (116, 52, 5, 3),
        (152, 77, 9, 4),
        (54, 38, 8, 5),
    ):
        grove(*area, 3)
    codes = {
        t: i
        for i, group in enumerate((b.grass, b.water, b.trees, b.stone))
        for t in group
    }
    # Feather the source town's banks under the variant edges. Its buildings
    # remain in the overlay; moving a town must never leave a duplicate roof.
    yr = yard["rows"]
    height = len(yr)
    width = len(yr[0])
    for y in range(-7, height + 7):
        for x in range(-7, width + 7):
            xx = min(max(0, x), width - 1)
            yy = min(max(0, y), height - 1)
            distance = abs(x - xx) + abs(y - yy)
            if distance <= 4 + (xx + yy) // 3 % 3:
                bed.putpixel((x - left, y - top), codes.get(yr[yy][xx], 0))
    local = {}

    def local_kind(x, y):
        if 0 <= x - left < bed.width and 0 <= y - top < bed.height:
            return bed.getpixel((x - left, y - top))
        return 0

    def ground_at(x, y):
        return ground[(x * 3 + y * 5 + x * y) % 4]

    for j in range(bed.height):
        for i in range(bed.width):
            x, y = i + left, j + top
            kind = local_kind(x, y)
            if kind:
                join = sum(
                    1 << n
                    for n, (dx, dy) in enumerate(SIDES)
                    if local_kind(x + dx, y + dy) == kind
                )
                local[x, y] = banks[FAMILIES[kind]][join]
    # Disjoint, level clearings give wide machines a shoulder. Leave the
    # actual channels in place at both short crossings under the timber decks.
    road_cells = set()
    for x0, y0, x1, y1 in (
        (24, 63, 24, 67),
        (24, 67, 142, 67),
        (44, 67, 44, 91),
        (142, 67, 142, 91),
        (44, 91, 142, 91),
        (136, 64, 136, 67),
        (88, 88, 88, 91),
    ):
        road_cells.update((x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1))
    for x, y in road_cells:
        for dx, dy in SIDES:
            if not local_kind(x + dx, y + dy):
                local[x + dx, y + dy] = ground_at(x + dx, y + dy)
    for y in range(42, 104):
        local[68, y] = rail
    for x, y in road_cells:
        join = sum(
            1 << n
            for n, (dx, dy) in enumerate(SIDES)
            if (x + dx, y + dy) in road_cells
            or (x + dx, y + dy) in ((24, 62), (136, 63), (88, 87))
        )
        local[x, y] = crossing if x == 68 else lanes[join]
    for x, y in sorted(road_cells):
        if local_kind(x, y) == 1 and y in (67, 91):
            # Reuse a horizontal timber-deck tile purpose-drawn for this river.
            local[x, y] = key("snow-bridge")
    for x, y in ((67, 65), (69, 93)):
        local[x, y] = props["signal"]
    for x, y in ((56, 65), (57, 65), (58, 65), (113, 93), (114, 93), (115, 93)):
        local[x, y] = props["fence"]
    for x, y in ((127, 93), (128, 93), (129, 93)):
        local[x, y] = props["fence"]
    for x, y in ((139, 89), (140, 89)):
        local[x, y] = props["signal"] if x == 139 else props["plough"]
    for x, y in ((67, 43), (67, 44), (69, 101)):
        local[x, y] = props["plough"]

    def cell(x, y):
        return local.get((x, y), ground_at(x, y))

    def timber_bridge():
        im = Image.new("P", (16, 16), 8)
        d = ImageDraw.Draw(im)
        for x in range(2, 16, 4):
            d.line((x, 2, x, 13), fill=6)
            d.line((x + 1, 2, x + 1, 13), fill=0)
        for y, ink in ((0, 15), (1, 0), (13, 15), (14, 8), (15, 1)):
            d.line((0, y, 15, y), fill=ink)
        from winter_snow_art import pixels

        return pixels(im)

    paint("snow-bridge", "Timber ice crossing", timber_bridge(), color=6)
    east = depot(
        "switch-house",
        "Switch House",
        128,
        58,
        24,
        18,
        (136, 64),
        "post-office",
        cell,
        key,
        lamp,
    )
    grid = east["rows"]
    roof(grid, 5, 2, 6, 4, key)
    roof(grid, 15, 3, 4, 3, key, True)
    grid[4][12] = props["signal"]
    grid[10][11] = props["plough"]
    west = depot(
        "wind-post", "Wind Post", 80, 81, 16, 16, (88, 88), "wind-hut", cell, key, lamp
    )
    grid = west["rows"]
    roof(grid, 6, 4, 4, 3, key, True)
    grid[5][11] = props["mast"]
    grid[6][12] = props["fence"]
    # Only touched blocks need special pieces. Collect them once, independent
    # of district ordering, to make the source and portable build identical.
    touched = {}
    for (x, y), tile in local.items():
        wx, wy = x + ox, y + oy
        touched.setdefault((wx // 8, wy // 8), []).append((wx % 8, wy % 8, tile))
    known = {}
    surface = []
    for y, row in enumerate(coarse):
        strip = []
        for x, kind in enumerate(row):

            def same(dx, dy):
                return (
                    0 <= x + dx < WIDTH
                    and 0 <= y + dy < WIDTH
                    and coarse[y + dy][x + dx] == kind
                )

            join = (
                sum(1 << n for n, (dx, dy) in enumerate(SIDES) if same(dx, dy))
                if kind
                else 0
            )
            corner = sum(
                1 << n
                for n, (dx, dy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1)))
                if kind and join & 1 << n and join & 1 << ((n - 1) % 4) and same(dx, dy)
            )
            cells = raw(kind, join, corner, (x + 2 * y) % 3 if not kind else 0)
            if kind == 1 and min(x, 127 - x, y, 127 - y) <= 1:
                # At the literal map edge there is still ocean beyond the
                # camera. Show uninterrupted water, without a false ice coast.
                cells = [[banks["lead"][15]] * 8 for _ in range(8)]
            if (x, y) in touched:
                cells = [r[:] for r in cells]
                for xx, yy, tile in touched[x, y]:
                    cells[yy][xx] = tile
            token = tuple(map(tuple, cells))
            if token not in known:
                name = key(f"ice-block-{len(known)}")
                known[token] = name
                pieces.append(
                    dict(
                        id=name,
                        name="Leden " + FAMILIES[kind] + " " + str(len(known)),
                        rows=cells,
                    )
                )
            strip.append(known[token])
        surface.append(strip)
    world = dict(
        id=key("leden"),
        name="Leden",
        wading_tiles=2,
        pieces=surface,
        cities=[east["id"], west["id"]],
        patches=[],
    )
    return world, [east, west]
