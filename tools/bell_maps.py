"""The Bell Run. Compose continuous terrain first, then cut out editable town maps."""

from landmark_art import draw_art, DISH, TANK

# Origins are on jigsaw boundaries. The lake road crosses the middle of
# Vesper, in both directions, with a town on each side of the sector seam.
HOME = (472, 496)
AWAY = (712, 176)
TOWNS = (
    ("bellwater", "Bellwater", 0, 0, 32, 32),
    ("eastport", "Eastport", 56, 0, 24, 32),
    ("nine", "Number Nine", 0, 0, 32, 24),
    ("quay", "Morrow Quay", 0, 40, 32, 24),
)


def key(name):
    return "bell:" + name


def maps(art):
    tiles = []

    def tile(name, graphic, kind, mini, sheet="chi:land"):
        tiles.append(
            dict(
                id=key(name),
                sheet=sheet,
                graphic=graphic,
                terrain=kind,
                mini_color=mini,
            )
        )
        return key(name)

    # N/E/S/W bank masks select the edge pieces on the local CHI sheet.
    water, stone, trees = [
        [tile(f"{name}-{i}", base + i, kind, color) for i in range(16)]
        for name, base, kind, color in (
            ("bank", 0, "water", 1),
            ("stone", 48, "rough", 8),
            ("wood", 32, "woods", 10),
        )
    ]
    grass = [tile(f"grass-{i}", 64 + i, "clear", 2) for i in range(4)]
    road = {i: tile(f"road-{i}", i, "clear", 7) for i in (69, 70, 72, 73, 75, 76, 77)}
    fence = tile("fence", 87, "wall", 11)
    doors = draw_art(
        art,
        "Brass bell",
        [
            "...00...",
            "..0ee0..",
            ".0efe60.",
            ".0efe60.",
            ".0eee60.",
            "0eeeee60",
            "00066000",
            "...00...",
        ],
        8,
        "bell",
    )[0][0]
    tank, dish = [
        tile(
            name,
            draw_art(art, name, lines, prefix="bell")[0][0],
            "wall",
            14,
            "package:art",
        )
        for name, lines in (("tank", TANK), ("dish", DISH))
    ]
    slate = (182, 179, 180, 181, 183, 184)
    silver = (121, 237, 238, 240, 239, 244)
    roof = {i: tile(f"roof-{i}", i, "wall", 3 if i in slate else 9) for i in slate + silver}
    ruin = {i: tile(f"burnt-{i}", i, "wall", 6, "chi:destroyed") for i in slate}

    def field(w, h, n=0):
        return [[grass[(x * x + 3 * y + x * y + y // 3 + n) % 4] for x in range(w)] for y in range(h)]

    def grove(grid, bank, x, y, rx, ry):
        # The outline is evaluated across map and jigsaw edges before slicing.
        cells = {
            (i, j)
            for j in range(y - ry, y + ry + 1)
            for i in range(x - rx, x + rx + 1)
            if (i - x) ** 2 * ry**2 + (j - y) ** 2 * rx**2 <= rx**2 * ry**2
        }
        for i, j in cells:
            mask = sum(
                bit
                for bit, at in (
                    (1, (i, j - 1)),
                    (2, (i + 1, j)),
                    (4, (i, j + 1)),
                    (8, (i - 1, j)),
                )
                if at in cells
            )
            grid[j][i] = bank[mask]

    def shed(grid, x, y, w, h, parts=slate):
        mid, tr, right, br, bottom, bl = map(roof.get, parts)
        for row in range(h - 1):
            grid[y + row][x : x + w] = [mid] * (w - 1) + [right if row else tr]
        grid[y + h - 1][x : x + w] = [bl] + [bottom] * (w - 2) + [br]

    def horizontal(grid, y, left, right):
        grid[y][left : right + 1] = [road[70]] * (right - left + 1)

    def vertical(grid, x, top, bottom):
        for row in grid[top : bottom + 1]:
            row[x] = road[69]

    v = field(80, 32)
    for bank, x, y, w, h in (
        (trees, 5, 3, 4, 2),
        (stone, 17, 4, 5, 2),
        (trees, 27, 5, 3, 3),
        (water, 35, 9, 6, 4),
        (trees, 44, 5, 3, 3),
        (trees, 51, 12, 3, 2),
        (water, 57, 24, 6, 4),
        (trees, 68, 5, 6, 3),
        (stone, 75, 21, 3, 6),
        (trees, 6, 26, 4, 3),
        (water, 18, 26, 5, 3),
        (trees, 33, 25, 8, 5),
        (stone, 45, 22, 4, 3),
        (trees, 68, 27, 4, 2),
    ):
        grove(v, bank, x, y, w, h)
    horizontal(v, 16, 3, 69)
    vertical(v, 3, 12, 16)
    v[16][3] = road[77]
    vertical(v, 69, 12, 16)
    v[16][69] = road[75]
    for row in range(5, 25):
        if row not in (15, 16, 17):
            v[row][23] = fence
    # The short north spur stops at the east wall. A second, passable
    # approach opens through this wall in the first round of the siege.
    horizontal(v, 12, 19, 22)
    horizontal(v, 12, 24, 28)
    vertical(v, 28, 12, 16)
    v[12][28], v[16][28] = road[73], road[76]
    shed(v, 5, 8, 5, 4, silver)
    shed(v, 9, 19, 5, 3)
    shed(v, 14, 17, 4, 3)
    shed(v, 2, 18, 4, 4, silver)
    shed(v, 13, 7, 5, 3)
    shed(v, 60, 10, 5, 3, silver)
    shed(v, 66, 8, 6, 4)
    shed(v, 62, 19, 6, 4)
    shed(v, 69, 19, 3, 3, silver)
    # The twin tanks sit one tile clear of the bank, with a line of
    # roadside scrub leading to a single dish outside Eastport.
    grove(v, trees, 45, 11, 2, 2)
    grove(v, trees, 9, 6, 2, 1)
    grove(v, trees, 2, 9, 1, 1)
    grove(v, trees, 58, 7, 3, 2)
    v[13][38] = v[13][40] = tank
    v[14][54] = dish
    v[10][17] = dish
    v[12][59] = v[11][59] = tank

    m = field(32, 64, 2)
    for bank, x, y, w, h in (
        (stone, 6, 8, 4, 6),
        (stone, 20, 4, 7, 3),
        (water, 26, 12, 4, 4),
        (stone, 22, 21, 6, 3),
        (stone, 7, 26, 5, 3),
        (stone, 26, 32, 3, 6),
        (water, 11, 37, 4, 7),
        (trees, 4, 39, 2, 5),
        (stone, 7, 58, 4, 3),
        (stone, 24, 58, 5, 4),
        (trees, 24, 45, 5, 3),
    ):
        grove(m, bank, x, y, w, h)
    vertical(m, 16, 14, 30)
    horizontal(m, 30, 16, 21)
    vertical(m, 21, 30, 54)
    horizontal(m, 54, 8, 21)
    m[30][16], m[30][21], m[54][21] = road[77], road[73], road[75]
    grove(m, stone, 10, 32, 3, 2)
    grove(m, stone, 25, 26, 3, 1)
    m[29][19] = m[29][20] = dish
    shed(m, 14, 9, 5, 4, silver)
    shed(m, 6, 17, 6, 4)
    shed(m, 9, 48, 5, 4)
    shed(m, 3, 46, 4, 5, silver)
    shed(m, 24, 49, 4, 4, silver)
    for x, y in ((12, 10), (12, 11), (12, 12), (19, 15), (19, 16), (16, 49), (16, 50)):
        m[y][x] = tank

    def door(name, title, x, y, event):
        return dict(id=key(name), name=title, at=[2 * x, 2 * y], event=key(event), icon=doors)

    entrances = [
        [
            door("office", "Bell dispatch", 7, 14, "desk"),
            door("radio", "East watch", 17, 13, "watch"),
            door("garage", "Foundry", 11, 22, "foundry"),
        ],
        [door("dock", "Packet office", 62 - 56, 14, "port")],
        [door("mine", "Flooded shaft", 16, 13, "shaft")],
        [door("ship", "Vesper packet", 11, 12, "boat")],
    ]
    worlds, scenes, regions, pieces = [], [], [], []

    def cut(grid, x, y, w, h):
        return [row[x : x + w] for row in grid[y : y + h]]

    def piece(name, rows):
        pid = key(f"piece-{len(pieces)}")
        pieces.append(dict(id=pid, name=name, rows=rows))
        return pid

    # Give the two hinterlands different distributions. Each piece has a
    # grass verge, so even remote repeated pieces have continuous banks.
    plain = piece("Meadow", field(8, 8))
    wild = []
    for i, bank in enumerate([trees, water, stone]):
        variants = []
        for n, (x, y, rx, ry) in enumerate(((3, 3, 2, 2), (4, 3, 2, 1), (3, 4, 1, 2), (4, 4, 2, 2))):
            g = field(8, 8, n)
            grove(g, bank, x, y, rx, ry)
            variants.append(piece(("Copse", "Pond", "Shale")[i] + f" {n + 1}", g))
        wild.append(variants)
    for index, (planet, grid, (ox, oy)) in enumerate((("Vesper", v, HOME), ("Morrow", m, AWAY))):
        palette = [plain] * 4 + wild[0] * (1 if index else 3) + wild[1] + wild[2] * (4 if index else 1)
        landscape = [
            [
                palette[(x * 51 + y * 17 + (x * y % 97) * 13 + (x * x + y * y) % 71) % len(palette)]
                for x in range(128)
            ]
            for y in range(128)
        ]
        world = dict(id=key(planet.lower()), name=planet, cities=[], patches=[], pieces=landscape)
        worlds.append(world)
        for i in range(index * 2, index * 2 + 2):
            name, title, x, y, w, h = TOWNS[i]
            world["cities"].append(key(name))
            scenes.append(
                dict(
                    id=key(name),
                    name=title,
                    origin=[ox + x, oy + y],
                    rows=cut(grid, x, y, w, h),
                    overlays=[],
                    entrances=entrances[i],
                )
            )
            regions.append(
                dict(
                    id=key(name + "-limits"),
                    name=title,
                    kind="settlement",
                    map=key(name),
                    rect=[0, 0, w, h],
                    repeat="always",
                )
            )
        # Only the country between towns belongs to a road jigsaw. Under
        # the town there is grass, so moving a town never leaves ghost roofs.
        for y in range(0, len(grid), 8):
            for x in range(0, len(grid[0]), 8):
                country = 24 <= y < 40 if index else 32 <= x < 56
                landscape[(oy + y) // 8][(ox + x) // 8] = (
                    piece(f"{planet} road {x // 8},{y // 8}", cut(grid, x, y, 8, 8)) if country else plain
                )
    regions.extend(
        [
            dict(
                id=key("lake-road"),
                world=worlds[0]["id"],
                name="Twin Tanks",
                kind="road",
                rect=[HOME[0] + 32, HOME[1] + 14, 24, 5],
                repeat="always",
            ),
            dict(
                id=key("switchback"),
                world=worlds[1]["id"],
                name="Dish Bend",
                kind="road",
                rect=[AWAY[0] + 15, AWAY[1] + 28, 9, 5],
                repeat="always",
            ),
        ]
    )

    def change(name, label, rect, tile):
        return dict(id=key(name), name=label, map=key("bellwater"), rect=rect, tile=tile)

    changes = [change("breach", "East breach", [23, 12, 1, 2], road[70])]
    # Keep the exact six roof joins when switching to the ruined graphics.
    for n, (x, y, w, h) in enumerate(
        (
            (14, 17, 3, 2),
            (17, 17, 1, 1),
            (17, 18, 1, 1),
            (17, 19, 1, 1),
            (15, 19, 2, 1),
            (14, 19, 1, 1),
        )
    ):
        changes.append(change(f"mill-{n}", "Burnt mill " + str(n + 1), [x, y, w, h], ruin[slate[n]]))
    links = [
        {
            "id": key(name),
            "name": label,
            "from": key(source),
            "map": key(dest),
            "at": [22, 28] if dest == "quay" else [12, 32],
            "minutes": 2880,
        }
        for name, label, source, dest in (
            ("out", "Morrow packet", "vesper", "quay"),
            ("back", "Vesper packet", "morrow", "eastport"),
        )
    ]
    return dict(
        maps=scenes,
        tiles=tiles,
        jigsaws=pieces,
        worlds=worlds,
        regions=regions,
        travel_links=links,
        terrain_changes=changes,
    )
