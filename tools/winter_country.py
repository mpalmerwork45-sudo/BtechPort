"""Antias terrain. Build the regional outlines before selecting CHI edge tiles."""

from random import Random
from winter_basins import arid_regions, dry_piece, dry_tile, sand_tiles

SIDES = ((0, -1), (1, 0), (0, 1), (-1, 0))


def salt_tiles(paint):
    """A sun-bleached crust with a ragged grass margin and shallow fissures."""

    def crust(mask, variant=0, road=False):
        rows = dry_tile(mask, salt=True, variant=variant)
        return [line[:8] + "07888807" for line in rows] if road else rows

    bank = [
        paint(f"salt-{i}", f"Salt pan edge {i}", crust(i), color=7) for i in range(16)
    ]
    inside = [bank[15]] + [
        paint(f"crust-{i}", f"Salt crust {i}", crust(15, i), color=7)
        for i in range(1, 4)
    ]
    road = [
        paint(f"pan-road-{i}", "Salt road", crust(i, road=True), color=8)
        for i in (15, 11)
    ]
    return bank, inside, road


def regions(seed):
    """Broad uplands, broken coasts and lowlands in 8-tile units."""
    rng = Random(seed)
    height = [[0] * 128 for _ in range(128)]
    # Interpolate a few scales of relief. Independent noise per square would
    # scatter single-cell islands evenly over the entire planet.
    for spacing, amplitude in ((32, 42), (16, 24), (8, 13), (4, 7), (2, 3)):
        n = 128 // spacing + 1
        samples = [
            [rng.randint(-amplitude, amplitude) for _ in range(n)] for _ in range(n)
        ]
        for y, row in enumerate(height):
            j, dy = divmod(y, spacing)
            for x in range(128):
                i, dx = divmod(x, spacing)
                top = (spacing - dx) * samples[j][i] + dx * samples[j][i + 1]
                bottom = (spacing - dx) * samples[j + 1][i] + dx * samples[j + 1][i + 1]
                row[x] += ((spacing - dy) * top + dy * bottom) // (spacing * spacing)

    # Raise a low shelf around Dry Creek on wet seeds. Preserve some of
    # the original relief so the shelf does not draw a circle on the map.
    # Reuse distant relief to give the shelf an irregular edge. Sample a
    # snapshot so traversal order cannot change the resulting coastline.
    rough = [row[:] for row in height]
    for y, row in enumerate(height):
        for x, z in enumerate(row):
            # Keep the outer ocean continuous. Cut valleys in the high
            # ground so it does not become a single wall of scree.
            radius = (2 * x - 127) ** 2 + (2 * y - 127) ** 2
            z -= max(0, radius - 8800) // 175
            z -= max(0, 8 - min(x, y, 127 - x, 127 - y)) * 12
            shape = rough[(y * 3) % 128][(x * 3) % 128]
            distance = (x - 64) ** 2 + (y - 62) ** 2
            rise = 14 - distance // 8 + shape // 2
            z = max(z, min(-6 + shape // 4, rise) + z // 8)
            if z >= 12:
                z -= rng.randrange(11)
            row[x] = z
    surface = []
    for row in height:
        terrain = []
        surface.append(terrain)
        for z in row:
            if z < -19:
                terrain.append("sea")
            elif z < -10:
                terrain.append("scrub")
            elif z < 2:
                terrain.append("plain")
            elif z < 12:
                terrain.append("wood")
            else:
                terrain.append("ridge")
    # Remove isolated high and low spots before shaping the actual banks.
    original = [line[:] for line in surface]
    for y in range(1, 127):
        for x in range(1, 127):
            neighbours = [original[y + dy][x + dx] for dx, dy in SIDES]
            for other in neighbours:
                if neighbours.count(other) >= 3:
                    surface[y][x] = other
                    break
    arid_regions(height, surface)
    return height, surface


def district(grid, b, salt, sand, playa, origin, freight):
    """Draw both sides of the yard boundary in a single local coordinate space."""
    crust, inside, road = salt
    ox, oy = origin
    # Terrain is stamped in whole-tile coordinates relative to Dry Creek.
    # Town structures, road junctions and mission markers are laid on top.
    ground = {}

    def run(bank, points):
        # Vary the width between bends to form a drainage line or escarpment.
        for (x, y, r), (u, v, s) in zip(points, points[1:]):
            steps = max(abs(u - x), abs(v - y), 1)
            for i in range(steps + 1):
                cx = x + round((u - x) * i / steps)
                cy = y + round((v - y) * i / steps)
                size = r + round((s - r) * i / steps)
                for dy in range(-size, size + 1):
                    for dx in range(-size, size + 1):
                        if dx * dx + dy * dy <= size * size:
                            ground[cx + dx, cy + dy] = bank

    # The dry creek enters under the western bluffs and pools at the bridge.
    run(b.trees, [(-24, 6, 3), (-10, 11, 7), (-5, 16, 4), (4, 17, 2), (9, 13, 2)])
    run(b.stone, [(-24, 14, 2), (-14, 19, 3), (-6, 20, 2), (4, 19, 1)])
    run(b.water, [(-26, 23, 2), (-14, 24, 1), (-5, 22, 2), (4, 25, 2), (12, 24, 3)])
    run(b.trees, [(-16, 36, 5), (-7, 33, 3), (-4, 41, 5), (4, 43, 3)])
    run(b.trees, [(-12, 52, 3), (-4, 50, 2), (2, 54, 1)])
    run(b.stone, [(6, 0, 2), (12, -7, 3), (20, -9, 1), (36, -13, 4), (49, -6, 2)])
    run(b.stone, [(38, 5, 2), (43, 2, 1), (49, 4, 2), (54, 11, 3), (63, 14, 1)])
    run(b.trees, [(39, 18, 1), (45, 19, 3), (53, 23, 4), (58, 17, 2), (66, 18, 2)])
    run(b.stone, [(38, 28, 2), (43, 26, 1), (49, 30, 3), (61, 31, 2)])
    run(b.water, [(43, 42, 3), (51, 40, 2), (57, 45, 4), (63, 41, 1)])
    run(b.trees, [(37, 58, 3), (45, 61, 2), (52, 59, 5), (56, 55, 2)])
    run(b.water, [(18, 60, 1), (11, 64, 2), (5, 70, 4), (-6, 68, 2)])
    run(b.stone, [(12, 79, 1), (22, 74, 3), (29, 75, 2), (38, 70, 3)])
    run(b.trees, [(-12, -11, 4), (-6, -16, 3), (1, -14, 1)])
    run(b.water, [(-7, -13, 1), (3, -17, 3), (9, -14, 1)])
    # White salt fingers reach the road from the north, breaking up near
    # the timber stack. Leave the green shelf under the camp and its icons.
    run(crust, [(14, -2, 2), (23, -4, 4), (31, -6, 3), (40, -6, 1)])
    run(crust, [(24, -4, 3), (24, 2, 4), (24, 10, 2), (24, 13, 1)])
    run(crust, [(19, 10, 2), (22, 9, 2), (22, 4, 1)])
    run(crust, [(10, 15, 1), (16, 13, 2), (20, 13, 1)])
    run(crust, [(16, 16, 1), (14, 17, 1), (11, 18, 0)])
    for y in range(9, 14):
        for x in range(26, 31):
            ground.pop((x, y), None)
    # Wind scours a pass from the pan to the dunefield north of camp.
    run(sand[0], [(6, -24, 3), (16, -23, 5), (24, -21, 4), (36, -24, 3)])
    run(sand[0], [(24, -21, 3), (25, -17, 2), (24, -14, 1)])
    run(playa, [(20, -23, 1), (27, -23, 2), (30, -22, 0)])
    # Cut the approach through the ridge. Leave the last miles unpaved.
    for y in range(-20, -6):
        if ground.get((24, y)) is b.stone:
            ground.pop((24, y))
    # A spur sheltering the north path and two slivers of quarry spoil.
    run(b.stone, [(16, -18, 2), (21, -14, 1), (22, -12, 1)])
    run(b.stone, [(30, -19, 2), (33, -18, 1), (36, -19, 0)])
    run(b.stone, [(36, 12, 1), (38, 15, 1), (38, 17, 0)])
    run(b.stone, [(36, 20, 0), (37, 22, 1), (38, 23, 0)])

    banks = (b.trees, b.water, b.stone, crust)
    by_tile = {t: bank for bank in banks for t in bank}
    by_tile.update((t, crust) for t in inside)
    grass = set(b.grass)
    for y, row in enumerate(grid):
        for x, tile in enumerate(row):
            if tile in by_tile:
                ground[x, y] = by_tile[tile]
            elif tile not in grass:
                ground.pop((x, y), None)
    # Keep the creek beneath the bridge connected to both banks.
    for x in range(23, 26):
        for y in range(22, 29):
            ground[x, y] = b.water
    for y in range(4, 14):
        ground[24, y] = crust
    for y in range(4, 14):
        ground[23, y] = ground[25, y] = crust
    # Grade the pump road before choosing adjacent ridge faces.
    for x in range(19, 25):
        ground.pop((x, 71), None)
    for y in range(64, 71):
        ground.pop((24, y), None)
    cells = {}
    for (x, y), bank in ground.items():
        mask = sum(
            1 << bit
            for bit, (dx, dy) in enumerate(SIDES)
            if ground.get((x + dx, y + dy)) is bank
        )
        tile = bank[mask]
        # The smaller pan meets ochre sand directly, without a green rim.
        if bank is sand[0] and y <= -19:
            mask |= sum(
                1 << bit
                for bit, (dx, dy) in enumerate(SIDES)
                if ground.get((x + dx, y + dy)) is playa
            )
            tile = bank[mask]
        if bank in (crust, playa) and mask == 15:
            tile = (
                inside[(x * 13 + y * 7 + x * y) % 4]
                if (x + 3 * y) % 5 == 1
                else inside[0]
            )
        if bank is sand[0] and mask == 15 and (x + 2 * y) % 4 == 1:
            tile = sand[1][1 + (x * y + y) % 3]
        if 0 <= x < 48 and 0 <= y < 64:
            if 23 <= x <= 25 and 22 <= y <= 28:
                continue
            grid[y][x] = tile
        else:
            cells[ox + x, oy + y] = tile
    for y in range(4, 14):
        grid[y][24] = road[0 if ground.get((24, y + 1)) is crust else 1]
    # The southern lane actually goes past the town, ending at a pump
    # station in the gap between the ponds and the broken ridge.
    b.vertical(grid, 24, 62, 63)
    for y in range(64, 71):
        cells[ox + 24, oy + y] = b.road[69]
    cells[ox + 24, oy + 71] = b.road[75]
    for x in range(20, 24):
        cells[ox + x, oy + 71] = b.road[70]
    cells[ox + 19, oy + 71] = b.road[77]
    cells[ox + 19, oy + 70] = b.road[69]
    cells[ox + 19, oy + 69] = b.tank
    cells[ox + 18, oy + 69] = b.tank
    cells[ox + 20, oy + 68] = b.dish
    from winter_pump_country import pipe_roads
    pipe_roads(b, cells, origin, freight)
    return cells


def country(b, key, grid, origin, paint, seed, joins_source=None, *, freight, payday=None):
    salt = salt_tiles(paint)
    sand = sand_tiles(paint)
    playa = [
        paint(f"playa-{i}", f"Dry lake {i}", dry_tile(i, salt=True, playa=True))
        for i in range(15)
    ] + [salt[0][15]]
    scrub = [key(f"scrub-{i}") for i in range(16)]
    for i, name in enumerate(scrub):
        b.tiles.append(
            dict(
                id=name,
                sheet="chi:land",
                graphic=i + 16,
                terrain="clear",
                mini_color=10,
            )
        )
    fields = {"sea": b.water, "wood": b.trees, "ridge": b.stone, "scrub": scrub}
    # A rock tile can stand for a cliff in the high western divide. Separate
    # IDs keep the valley scree traversable everywhere else on the planet.
    _, biome = regions(seed)
    for y,row in enumerate(biome):
        for x,kind in enumerate(row):
            if kind=="ridge" and x<52 and 16<y<105:
                row[x]="bluff"
    fields["bluff"]=[]
    for i in range(16):
        name=key(f"bluff-{i}")
        b.tiles.append(dict(id=name,sheet="chi:land",graphic=48+i,terrain="wall",mini_color=0))
        fields["bluff"].append(name)
    # The outer ocean has no real shore. Place deep water right up to the
    # map limit, closing just the outward mask where coordinate space ends.
    edge_sea={}
    sea_boundary_tile=key('ocean-horizon')
    b.tiles.append(dict(id=sea_boundary_tile,sheet='chi:land',graphic=15,terrain='water',mini_color=1))
    fields.update(salt=salt[0], sand=sand[0])
    details = {"salt": salt[1], "sand": sand[1]}
    # The editable city is aligned to the piece lattice. Its underlying
    # pieces stay clear so moving the town never strands its old buildings.
    local = district(grid, b, salt, sand, playa, origin, freight)
    if payday is not None:
        from winter_payday_maps import terrain
        terrain(b, grid, local, origin, payday, salt[0], sand[1])
    ox, oy = (v // 8 for v in origin)
    # Only clear the actual footprint and occupied fringe. A rectangular
    # grass buffer would reveal the shape of the overlay on the overview.
    for y in range(oy, oy + 8):
        for x in range(ox, ox + 6):
            biome[y][x] = "plain"
    blocks = {}
    for (x, y), cell in local.items():
        biome[y // 8][x // 8] = "plain"
        # A native join can reach the very last square on a closed side.
        # Leave turf opposite a hand-painted bank so two caps never abut.
        for dx, dy in SIDES:
            if (x + dx, y + dy) not in local and (x // 8, y // 8) != (
                (x + dx) // 8,
                (y + dy) // 8,
            ):
                biome[(y + dy) // 8][(x + dx) // 8] = "plain"
        blocks.setdefault((x // 8, y // 8), []).append((x % 8, y % 8, cell))

    pieces, known, templates = [], {}, {}

    def template(kind, joins, corners, variant):
        if joins_source and kind not in details:
            offsets = joins_source(16 if kind == "plain" else joins, variant)
            return [
                [b.grass[n - 64] if n >= 64 else fields[kind][n] for n in row]
                for row in offsets
            ]
        if kind in details:
            return dry_piece(
                fields[kind],
                details[kind],
                b.field(8, 8, variant),
                joins,
                variant,
                kind == "salt",
            )
        # Opposite sides share a four-tile mouth. At each end widen it only
        # when all four pieces around that corner contain the same terrain.
        cells = b.field(8, 8, variant)
        if kind == "plain":
            return cells
        bank = fields[kind]
        footprint = set()
        edges = (
            (2, 1, 1, 2, 2, 1, 2, 2),
            (2, 2, 2, 1, 1, 1, 2, 2),
            (2, 2, 1, 1, 2, 3, 2, 2),
        )
        for y in range(8):
            for x in range(8):
                depth = (y, 7 - x, 7 - y, x)
                along = (x, y, 7 - x, 7 - y)
                if min(depth) == 0:
                    side = depth.index(0)
                    pos = along[side]
                    corner = (side + int(pos >= 6)) % 4
                    if joins & (1 << side) and (
                        2 <= pos < 6 or corners & (1 << corner)
                    ):
                        footprint.add((x, y))
                elif all(
                    joins & (1 << bit) or d >= edges[(variant + bit) % 3][along[bit]]
                    for bit, d in enumerate(depth)
                ):
                    footprint.add((x, y))
        # Let occasional grassy clearings break up the deep canopy or scree.
        if joins == 15 and variant and kind != "sea":
            footprint.difference_update(((2, 3), (3, 3), (3, 4), (4, 4), (4, 5)))
        for x, y in footprint:
            mask = sum(
                1 << i
                for i, (dx, dy) in enumerate(SIDES)
                if (x + dx, y + dy) in footprint
                or (
                    joins & (1 << i)
                    and (x + dx not in range(8) or y + dy not in range(8))
                )
            )
            cells[y][x] = bank[mask]
        return cells

    landscape = []
    for y, line in enumerate(biome):
        strip = []
        for x, kind in enumerate(line):
            def same(dx,dy):
                if not (0<=x+dx<128 and 0<=y+dy<128):
                    return False
                other=biome[y+dy][x+dx]
                # Swept scree and a steep bluff share their rocky footprint.
                return other==kind or {other,kind}=={"ridge","bluff"}
            joins=sum(1<<i for i,(dx,dy) in enumerate(SIDES) if same(dx,dy))
            # NW, NE, SE, SW. Opposite blocks agree even at a concave bay.
            corners = sum(
                1 << i
                for i, (dx, dy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1)))
                if joins & (1 << i)
                and joins & (1 << ((i - 1) % 4))
                and same(dx,dy)
            )
            variant = (x * 7 + y * 11 + x * y) % 3
            if joins_source and kind not in details:
                corners = 0
                variant = (x + y) & 3
                if kind == "plain":
                    joins = variant = 0
            elif kind == "plain":
                joins = corners = 0
            elif kind in details:
                corners = 0
                # Vary the direction of the prevailing scarp on a long rim.
                variant = (x + 3 * y + x // 5 + y // 7) % (
                    4 if joins in (15, 7, 11, 13, 14) else 2
                )
            elif joins == 15:
                variant = int((x * 7 + y * 11 + x * y) % 13 == 0)
            elif corners:
                variant = 0
            code = kind, joins, corners, variant
            if code not in templates:
                templates[code] = template(*code)
            cells = templates[code]
            if kind=="sea" and min(x,127-x,y,127-y)<=1:
                boundary=(x==0,x==127,y==0,y==127)
                if boundary not in edge_sea:
                    sea=[]
                    for yy in range(8):
                        line=[]
                        for xx in range(8):
                            rim=(xx==0 and x==0 or xx==7 and x==127 or
                                 yy==0 and y==0 or yy==7 and y==127)
                            line.append(sea_boundary_tile if rim else b.water[15])
                        sea.append(line)
                    edge_sea[boundary]=sea
                cells=edge_sea[boundary]
            if (x, y) in blocks:
                cells = [row[:] for row in cells]
                for u, v, tile in blocks[x, y]:
                    cells[v][u] = tile
                name = "Dry Creek"
            else:
                name = kind.title()
                if joins_source and kind not in details:
                    name = "CHI " + name
            token = tuple(map(tuple, cells))
            if token not in known:
                identity = key(f"block-{len(pieces)}")
                pieces.append(
                    dict(id=identity, name=f"{name} {len(pieces)}", rows=cells)
                )
                known[token] = identity
            strip.append(known[token])
        landscape.append(strip)
    return landscape, pieces
