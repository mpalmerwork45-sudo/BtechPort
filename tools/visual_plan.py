"""Input contract for repeatable, private visual inspection."""

from authoring_contract import ID, array, check, enum, integer, obj

FORMAT = "btp-visual-plan-v1"
NAME = dict(
    type="string", minLength=1, maxLength=48, pattern=r"^[a-zA-Z0-9][a-zA-Z0-9_-]*$"
)
SHOT = obj(
    dict(
        id=NAME,
        checkpoint=NAME,
        frames=integer(1, 16),
        interval=integer(1, 128),
        action=enum(
            "idle",
            "up",
            "down",
            "left",
            "right",
            "up-left",
            "up-right",
            "down-left",
            "down-right",
        ),
    ),
    ["id", "checkpoint"],
)
SEAM = obj(
    dict(
        id=NAME,
        collection=enum("maps", "worlds"),
        area=ID,
        at=array(integer(0, 1023), 2, 2),
        direction=enum("east", "south"),
        max_different_pixels=integer(0, 16),
    ),
    ["id", "collection", "area", "at", "direction"],
)
SPRITE = obj(
    dict(
        id=NAME,
        image=ID,
        frames=array(integer(0, 255), 2, 32),
        tolerance=integer(0, 32),
    ),
    ["id", "image", "frames"],
)
CROP = obj(
    dict(
        id=NAME,
        frame=dict(
            type="string",
            minLength=1,
            maxLength=52,
            pattern=r"^[a-zA-Z0-9][a-zA-Z0-9_-]*$",
        ),
        rect=array(integer(0, 320), 4, 4),
    ),
    ["id", "frame", "rect"],
)
DRAFT = obj(
    dict(id=ID, text=dict(type="string", minLength=1, maxLength=2048)), ["id", "text"]
)
SCHEMA = obj(
    dict(
        format={"const": FORMAT},
        shots=array(SHOT, 1, 8),
        seams=array(SEAM, 0, 32),
        sprites=array(SPRITE, 0, 16),
        crops=array(CROP, 0, 32),
        drafts=array(DRAFT, 0, 16),
    ),
    ["format", "shots"],
)


def validate(value, scenario):
    check(value, SCHEMA)
    names = [
        item["id"]
        for key in ("shots", "seams", "sprites", "crops")
        for item in value.get(key, [])
    ]
    if len(names) != len(set(names)):
        from authoring_contract import AuthoringError

        raise AuthoringError(
            "visual.duplicate", "Each shot and test needs a distinct ID."
        )
    drafts = [item["id"] for item in value.get("drafts", [])]
    if len(drafts) != len(set(drafts)):
        from authoring_contract import AuthoringError

        raise AuthoringError(
            "visual.duplicate", "Each draft event needs a distinct ID."
        )
    available = {
        step["name"]
        for step in scenario["steps"]
        if step.get("op") == "checkpoint" and "name" in step
    }
    for i, shot in enumerate(value["shots"]):
        if shot["checkpoint"] not in available:
            from authoring_contract import AuthoringError

            raise AuthoringError(
                "visual.checkpoint",
                "Name a checkpoint in the scenario.",
                f"$.shots[{i}].checkpoint",
                shot["checkpoint"],
            )
    frames = {
        shot["id"] + "-" + str(index + 1)
        for shot in value["shots"]
        for index in range(shot.get("frames", 1))
    }
    for i, crop in enumerate(value.get("crops", [])):
        from authoring_contract import AuthoringError

        x, y, w, h = crop["rect"]
        if crop["frame"] not in frames:
            raise AuthoringError(
                "visual.frame", "Choose a frame in this plan.", f"$.crops[{i}].frame"
            )
        if not w or not h or x + w > 320 or y + h > 200:
            raise AuthoringError(
                "coordinate.bounds",
                "Crops must fit inside the 320 by 200 frame.",
                f"$.crops[{i}].rect",
            )
    return value
