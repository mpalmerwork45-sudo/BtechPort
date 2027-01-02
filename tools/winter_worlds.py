"""Compose the two editions of the yard and its optional title presentation."""

from hashlib import sha256
import copy
import json
from campaign_source import canonical
from PIL import Image, ImageDraw
from town_layouts import change_layout, layout_for
from winter_maps import INPUTS, key, at
from winter_leden import ORIGIN as WINTER_ORIGIN
from winter_snow_art import substitutions


def finish(doc):
    # Perform the same linked-town operation offered by the editor. The generated
    # SOURCE.json keeps the link and independent local overlays across rebuilds.
    town = key("post-yard")
    change_layout(
        doc,
        town,
        source_id=key("dry-creek"),
        name="Postal Yard",
        world=key("leden"),
        at=list(WINTER_ORIGIN),
        tiles=substitutions(doc.adventure["tiles"]),
    )
    adventure = copy.deepcopy(doc.adventure)
    yard = next(m for m in adventure["maps"] if m["id"] == town)
    anchor = {a["entrance"]: a["source"] for a in layout_for(doc, town)["anchors"]}
    services = {
        key("clinic"): ("aid station", "winter-call"),
        key("two"): ("winter stores", "viewer-desk"),
    }
    yard["entrances"] = [d for d in yard["entrances"] if anchor[d["id"]] in services]
    for door in yard["entrances"]:
        label, event = services[anchor[door["id"]]]
        door.update(name=label, event=key(event))
    # These details belong to the Leden edition and survive city.refresh. Neither
    # the plough nor the windbreak spills onto the three-tile main carriageway.
    yard["overlays"] = [
        dict(at=[19, 52], rows=[[key("station-door")]]),
        dict(at=[9, 46], rows=[[key("plough-road-2")]]),
        dict(at=[30, 45], rows=[[key("winter-plough")]]),
        dict(at=[33, 55], rows=[[key("winter-fence")] * 3]),
    ]
    audio = (INPUTS / "title.wav").read_bytes()
    manifest = dict(
        doc.manifest,
        title_audio=dict(
            event=key("opening"), file="title.wav", sha256=sha256(audio).hexdigest()
        ),
    )
    # Scatter the variant in canonical key order too. Otherwise the first
    # refresh followed by Undo would reorder its module and change its revision.
    doc.replace_all(
        doc.content,
        json.loads(canonical(adventure)),
        doc.art,
        manifest,
        dict(doc.metadata, **{"title.wav": audio}),
    )


def maker(path):
    """Make the quiet production card once at its native resolution."""
    # A stamping die, steel offcut and the gap between them. Text is rasterised
    # on this card only; gameplay uses the normal package/installation font.
    from PIL import ImageFont

    im = Image.new("RGB", (320, 200), "#09121c")
    d = ImageDraw.Draw(im)
    d.rectangle((94, 38, 225, 121), fill="#182839", outline="#486273")
    for x, y in ((98, 42), (220, 42), (98, 117), (220, 117)):
        d.point((x, y), fill="#adc7bb")
    d.polygon(
        [
            (123, 54),
            (182, 54),
            (190, 62),
            (190, 69),
            (162, 69),
            (162, 81),
            (147, 81),
            (147, 62),
            (123, 62),
        ],
        fill="#abc2bb",
    )
    d.polygon(
        [
            (123, 97),
            (147, 97),
            (151, 91),
            (162, 91),
            (166, 97),
            (189, 97),
            (196, 104),
            (130, 104),
        ],
        fill="#c6935b",
    )
    d.polygon([(130, 104), (196, 104), (196, 110), (130, 110)], fill="#665142")
    d.line((146, 84, 140, 86), fill="#edbc76")
    d.point((168, 85), fill="#edbc76")
    for y, text, size, color in (
        (138, "BATTLETECH", 13, "#dce2c6"),
        (157, "CONSTRUCTION KIT", 10, "#a4bbb7"),
    ):
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", size
        )
        # Rasterise the lettering once with hard pixel edges at 320 x 200.
        mask = Image.new("1", (320, 24))
        letters = ImageDraw.Draw(mask)
        letters.text((160, 1), text, anchor="mt", font=font, fill=1)
        im.paste(color, (0, y, 320, y + 24), mask)
    im.save(path)
