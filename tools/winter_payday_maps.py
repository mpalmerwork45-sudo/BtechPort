"""Roads and working places east and north of Dry Creek, in whole tiles."""

from PIL import Image, ImageDraw

from winter_snow_art import pixels


# These grades are shared by the jigsaw surface, the local maps, and the
# job directions. Roads are traced first so every junction has matching arms.
ROADS = (
    ((24, 7), (62, 7), (62, 24), (106, 24), (106, 10), (82, 10)),
    ((44, 7), (44, -5), (50, -5)),
    ((60, 7), (60, -10), (55, -10)),
    ((82, 24), (82, 10)),
    ((86, 10), (86, 7)),
    ((96, 10), (96, 7)),
    ((101, 10), (101, 7)),
    ((74, 87), (74, 106), (80, 106), (80, 115)),
)
LIMEKILN = (72, 0)
SALT_PAN = (32, -18)
SURVEY = (72, 108)


def fixtures(paint):
    marks = {}
    for name, label, base, color, terrain in (
        ("chalk-crate", "Yellow barrel cradle", 6, 14, "wall"),
        ("scout-cab", "Scout listing into the pan", 7, 2, "wall"),
        ("skid", "Equipment on a salt sled", 7, 6, "wall"),
        ("sled-ruts", "Dragged sled marks", 7, 7, "rough"),
        ("bore", "Survey tripod and exposed core", 6, 14, "wall"),
        ("kiln-post", "Chalk road marker", 6, 15, "wall"),
        ("range-flag", "Striped range distance board", 6, 14, "wall"),
    ):
        canvas = Image.new("P", (16, 16), base)
        pen = ImageDraw.Draw(canvas)
        pen.line((0, 2, 6, 2), fill=7 if base == 6 else 15)
        pen.line((9, 14, 14, 14), fill=8)
        if name == "scout-cab":
            pen.polygon([(1, 8), (3, 3), (12, 5), (15, 11), (11, 13), (2, 11)], fill=0)
            pen.polygon([(3, 4), (12, 6), (11, 9), (2, 8)], fill=2)
            pen.line((5, 4, 10, 5), fill=10)
            pen.line((12, 7, 14, 10), fill=3)
            pen.line((4, 12, 0, 14), fill=8)
        elif name in ("chalk-crate", "skid"):
            pen.polygon([(1, 6), (4, 4), (14, 4), (15, 10), (12, 12), (1, 12)], fill=0)
            pen.rectangle((2, 6, 12, 9), fill=color)
            pen.line((3, 5, 13, 5), fill=15)
            pen.line((5, 6, 5, 10), fill=8)
            pen.line((10, 6, 10, 10), fill=8)
        elif name == "sled-ruts":
            pen.line((3, 0, 5, 6, 9, 15), fill=8)
            pen.line((8, 0, 9, 5, 14, 15), fill=8)
            pen.point((4, 11), fill=15)
        else:
            pen.line((7, 4, 7, 12), fill=0, width=2)
            pen.line((11, 8, 11, 12), fill=0, width=2)
            pen.rectangle((3, 3, 12, 8), fill=0)
            pen.rectangle((3, 3, 11, 6), fill=color)
            pen.line((3, 3, 10, 3), fill=15)
            if name == "bore":
                pen.line((7, 7, 2, 12), fill=3)
                pen.line((8, 7, 13, 12), fill=3)
        marks[name] = paint(name, label, pixels(canvas), terrain, color)
    for variant in range(4):
        canvas = Image.new("P", (16, 16), 7)
        pen = ImageDraw.Draw(canvas)
        for x, y in ((1, 2), (5, 12), (11, 8), (14, 13)):
            x, y = ((x + variant * 3) % 14, (y + variant * 5) % 14)
            pen.line((x, y, x + 1, y), fill=15 if variant % 2 else 14)
            pen.point((x + 1, y + 1), fill=8)
        marks[f"chalk-{variant}"] = paint(f"chalk-{variant}", "Quarry floor", pixels(canvas), color=7)
    for name,letter in (("freight-sign","F"),("broker-sign","B"),("repair-sign","R"),
                        ("gun-sign","G"),("scope-sign","O"),("range-sign","S")):
        strokes = {
            "F": ("111","100","110","100","100"), "B": ("110","101","110","101","110"),
            "R": ("110","101","110","101","101"), "G": ("111","100","101","101","111"),
            "O": ("111","101","101","101","111"), "S": ("111","100","111","001","111"),
        }[letter]
        canvas = Image.new("P",(16,16),7)
        pen = ImageDraw.Draw(canvas)
        pen.line((0,0,15,0),fill=15)
        pen.rectangle((4,2,12,13),fill=1)
        pen.line((4,2,12,2),fill=0)
        pen.line((4,13,15,13),fill=8)
        for y,row in enumerate(strokes,5):
            for x,on in enumerate(row,7):
                if on=="1":pen.point((x,y),fill=15)
        marks[name] = paint(name, name.replace("-", " ").title(), pixels(canvas), "wall", 9)
    # Match the authored chalk shoulder to the carriageway on the inner
    # grade. Each arm uses the same eight-pixel mouth as the CHI lanes.
    for mask in (1,3,5,6,7,9,10,11,12,13,14):
        arms = ((8,0,15,13),(9,10,15,15),(8,11,15,15),(0,10,12,15))
        canvas = Image.new("P",(16,16),7)
        pen = ImageDraw.Draw(canvas)
        pen.rectangle((8,10,15,15),fill=0)
        for i,rect in enumerate(arms):
            if mask & (1<<i):pen.rectangle(rect,fill=0)
        pen.rectangle((9,11,13,13),fill=8)
        for i,rect in enumerate(((9,0,13,12),(11,11,15,13),(9,12,13,15),(0,11,12,13))):
            if mask & (1<<i):pen.rectangle(rect,fill=8)
        marks[f"grade-{mask}"] = paint(f"grade-{mask}", "Graded chalk road", pixels(canvas), color=8)
    return marks


def terrain(brush, grid, cells, origin, marks, crust, sand):
    ox, oy = origin
    roads = {(74, 86), (73, 87), (75, 87)}
    for route in ROADS:
        for (x, y), (u, v) in zip(route, route[1:]):
            dx, dy = (u > x) - (u < x), (v > y) - (v < y)
            roads.update((x + dx * i, y + dy * i) for i in range(max(abs(u-x), abs(v-y)) + 1))

    changed = set()

    def put(x, y, tile):
        changed.add((x,y))
        if 0 <= x < 48 and 0 <= y < 64:
            grid[y][x] = tile
        else:
            cells[ox+x, oy+y] = tile

    def floor(x, y):
        return marks[f"chalk-{(x * 3 + y * 5 + x * y) % 4}"] if x >= 69 and y < 30 else brush.grass[(x+y) % 4]

    # Shape the hollow before choosing edges. The centre of the salt pan and
    # the side of the quarry visibly differ from their graded access lanes.
    pan = {(x,y) for x in range(39, 67) for y in range(-16, 2)
           if (x-53)**2 * 64 + (y+8)**2 * 144 < 10500 + 340 * ((x+2*y) % 4)}
    for x, y in pan:
        bank = sum(1<<i for i,(dx,dy) in enumerate(((0,-1),(1,0),(0,1),(-1,0))) if (x+dx,y+dy) in pan)
        put(x, y, crust[bank])
    for x in range(70, 113):
        for y in range(0, 30):
            # Rock above the loading shelf and quieter chalk within it.
            if (2*x-186)**2 + (3*y-40)**2 < 1730 + 65*((x+y)%4):
                put(x, y, floor(x, y))
    for x in range(73, 88):
        for y in range(111, 118):
            if (x-80)**2 + (y-115)**2 < 36:
                put(x, y, sand[(x+y)%4])

    masks = {1:69,2:70,3:77,4:69,5:69,6:72,7:78,8:70,9:75,
             10:70,11:76,12:73,13:78,14:71}
    # Sample the underlying road only at the declared connections. Keep
    # the grading clear for a walking transport and a second crew member.
    shoulders = {(x+dx,y+dy) for x,y in roads for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))}
    for x,y in shoulders - roads:
        if y < 74 or y > 88:
            put(x, y, floor(x, y))
    for x,y in roads - {(73, 87), (75, 87), (74, 86)}:
        mask = sum(1<<i for i,(dx,dy) in enumerate(((0,-1),(1,0),(0,1),(-1,0))) if (x+dx,y+dy) in roads)
        if (x,y)==(24,7):mask=7
        if (x,y)==(74,87):mask=14
        lane = marks.get(f"grade-{mask}") if x>=72 and y<=24 else None
        put(x,y,lane or brush.road[masks.get(mask,69)])
    # The low road bends below pale quarry spoil. Dark walls visually
    # continue into the stepped bank without narrowing the chassis lane.
    for x,y in ((63,12),(63,13),(64,13),(64,14),(65,16),(66,17),(67,18),
                (68,20),(69,21),(72,22),(73,22),(76,22),(77,22),
                (83,18),(84,17),(85,16),(85,15),(86,15)):
        put(x,y,marks[f"chalk-{(x+y)%4}"])
    for x,y,fixture in ((47,5,"kiln-post"),(63,10,"chalk-crate"),(64,10,"chalk-crate"),
                        (70,21,"kiln-post"),(105,21,"chalk-crate"),(76,102,"bore")):
        put(x,y,marks[fixture])
    # The rest of the valley's masks were chosen before the road builders
    # arrived. Recompute the banks which lost a neighbour to the new grade.
    sides = ((0,-1),(1,0),(0,1),(-1,0))
    rejoin = {tile:bank for bank in (brush.stone,brush.water,brush.trees,crust) for tile in bank}
    def get(x,y):
        return grid[y][x] if 0<=x<48 and 0<=y<64 else cells.get((ox+x,oy+y))
    rim = changed | {(x+dx,y+dy) for x,y in changed for dx,dy in sides}
    for x,y in sorted(rim):
        bank = rejoin.get(get(x,y))
        if bank is not None:
            mask = sum(1<<i for i,(dx,dy) in enumerate(sides) if get(x+dx,y+dy) in bank)
            put(x,y,bank[mask])


def frontage(rows, land, x, y, width, entrance, sign=None):
    # This grey roof meets the cyan fascia through a full-depth right
    # edge. The recessed front uses the 245/236/235/249 family too.
    rows[y][x:x+width] = [land(247)] + [land(241)]*(width-2) + [land(248)]
    rows[y+1][x:x+width] = [land(233)] + [land(232)]*(width-2) + [land(243)]
    rows[y+2][x:x+width] = [land(245)] + [land(236)]*(width-2) + [land(249)]
    rows[y+2][entrance] = land(235)
    if sign:
        rows[y+1][entrance] = sign


def town(brush, key, land, lamp, yard):
    rows = yard["rows"]
    frontage(rows,land,8,49,5,10)
    rows[52][10] = brush.road[69]
    rows[53][10:14] = [brush.road[i] for i in (77,70,70,75)]
    brush.vertical(rows,13,47,52)
    rows[46][13] = brush.road[71]
    brush.vertical(rows,21,53,55)
    rows[56][21] = brush.road[76]
    yard["entrances"].extend(
        dict(id=key(name),name=label,at=[2*x,2*y],event=key(event),icon=lamp)
        for name,x,y,label,event in (
            ("split-pin-door",10,52,"Split Pin","supper-door"),
            ("winch-door",21,53,"tractor bay","tractor-desk"),
        )
    )


def locations(brush, key, land, lamp, origin, pieces, layout, marks, yard):
    by_id = {p["id"]:p["rows"] for p in pieces}
    ox,oy = origin
    rejoin = {tile: bank for bank in (brush.stone,brush.water,brush.trees) for tile in bank}

    def door(site, name, x, y, label, event):
        site["entrances"].append(dict(id=key(name),name=label,at=[2*x,2*y],event=key(event),icon=lamp))

    def site(name, label, at, width, height):
        x,y = ox+at[0],oy+at[1]
        rows = [[by_id[layout[v//8][u//8]][v%8][u%8] for u in range(x,x+width)]
                for v in range(y,y+height)]
        return dict(id=key(name),name=label,origin=[x,y],rows=rows,entrances=[],overlays=[])

    def hall(site, x, y, width, entrance, sign=None):
        rows = site["rows"]
        frontage(rows,land,x,y,width,entrance,marks.get(sign))
        rows[y+3][entrance] = brush.road[69]

    freight = site("freight-yard","South freight yard",(35,64),24,16)
    for name, x, label, target, sign in (
        ("freight-room-door",7,"freight tavern","freight-room","freight-sign"),
        ("broker-door",13,"broker's office","broker-desk","broker-sign"),
        ("repair-door",20,"freight repair bay","repair-desk","repair-sign"),
    ):
        hall(freight,x-2,3,5,x,sign)
        freight["rows"][7][x] = brush.road[76]
        door(freight,name,x,6,label,target)
    freight["rows"][2][10] = brush.dish
    freight["rows"][10][4] = marks["chalk-crate"]
    freight["rows"][9][10] = marks["chalk-crate"]
    for y in range(8,12):
        freight["rows"][y][17:24] = brush.field(7,1,y)[0]

    salt = site("salt-pan","Last Light pan",SALT_PAN,39,18)
    for x,y,fixture in ((19,10,"scout-cab"),(23,6,"skid"),(21,8,"sled-ruts"),
                        (22,7,"sled-ruts"),(24,8,"chalk-crate"),(17,14,"kiln-post")):
        salt["rows"][y][x] = marks[fixture]
    door(salt,"scout-low",18,13,"sinking scout","scout-arrival")
    door(salt,"scout-high",23,8,"firm bank","scout-high-arrival")

    kiln = site("limekiln","Limekiln",LIMEKILN,45,32)
    for x, label, target, name, sign in (
        (14,"gun shed","barrel-desk","gun-shed","gun-sign"),
        (24,"observation post","observation","observation-door","scope-sign"),
        (29,"Saturday range","range-office","range-door","range-sign"),
    ):
        hall(kiln,x-2,4,5,x,sign)
        door(kiln,name,x,7,label,target)
    # Apron stock, gun pit and the tall lee of the ridge are readable from
    # the two returns. Keep both paths open to wheeled and walking machines.
    for x,y in ((17,5),(19,6),(33,6),(34,5),(37,19)):
        kiln["rows"][y][x] = marks["chalk-crate"]
    kiln["rows"][5][21] = brush.dish
    kiln["rows"][19][34] = marks["kiln-post"]
    for x,y in ((11,5),(13,11),(23,11),(24,20),(25,18)):
        kiln["rows"][y][x] = brush.stone[4]

    survey = site("survey-bore","Old survey bore",SURVEY,16,16)
    hall(survey,6,4,5,8)
    survey["rows"][5][5] = marks["bore"]
    survey["rows"][6][11] = marks["bore"]
    door(survey,"survey-bore-door",8,7,"survey hut","old-survey")

    ring = dict(id=key("limekiln-ring"),name="Limekiln firing lines",origin=[0,0],
                rows=[[marks[f"chalk-{(x*x + y + y*x) % 4}"] for x in range(34)]
                      for y in range(28)], entrances=[], overlays=[])
    for x,y in ((3,5),(30,8),(6,13),(26,12),(22,24),(12,24)):
        ring["rows"][y][x] = marks["range-flag"]
    for x,y,sx,sy in ((5,7,4,3),(27,6,3,2),(5,21,4,2),(28,22,4,3)):
        brush.grove(ring["rows"],brush.stone,x,y,sx,sy)
    # Two clear firing lanes between spoil heaps with an open flanking path.
    brush.shed(ring["rows"],13,1,6,3,brush.silver)
    districts = [freight,salt,kiln,survey]
    # A city footprint can intersect a natural bank. Transition colours and
    # both tiles' joining masks must agree across the city boundary even
    # where the road or a prop just replaced the other side.
    lookup = {}
    for site in (yard, *districts):
        x,y = site["origin"]
        lookup.update(((x+i,y+j), (site["rows"],i,j))
                      for j,row in enumerate(site["rows"]) for i in range(len(row)))
    def tile_at(x,y):
        cell = lookup.get((x,y))
        return cell[0][cell[2]][cell[1]] if cell else by_id[layout[y//8][x//8]][y%8][x%8]
    sides = ((0,-1),(1,0),(0,1),(-1,0))
    outside = {}
    # Keep the Dry Creek bridge's intentional hidden river connections.
    # Only its perimeter needs to be checked against the new town overlays.
    interior = {(ox+x,oy+y) for x in range(1,47) for y in range(1,63)}
    for x,y in lookup.keys() - interior:
        candidates = [(x,y)]+[(x+dx,y+dy) for dx,dy in sides if (x+dx,y+dy) not in lookup]
        for u,v in candidates:
            bank = rejoin.get(tile_at(u,v))
            if bank is None:
                continue
            mask = sum(1<<i for i,(dx,dy) in enumerate(sides) if tile_at(u+dx,v+dy) in bank)
            cell = lookup.get((u,v))
            if cell:
                rows,i,j = cell
                rows[j][i] = bank[mask]
            elif tile_at(u,v)!=bank[mask]:
                outside[u,v] = bank[mask]
    # Stamp only revised rim cells. The underlying random piece remains
    # shareable wherever this particular settlement does not touch it.
    patches = [dict(at=[x,y],rows=[[tile]]) for (x,y),tile in sorted(outside.items())]
    return districts, ring, patches
