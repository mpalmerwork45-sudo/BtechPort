"""Build the full Winter Quarters projection and exercise versioned campaign saves."""
import argparse
import json
import struct
import subprocess
import zlib
from copy import deepcopy
from pathlib import Path

from app_runtime import binary, default_settings
from authoring_contract import read_json
from campaign_limits import upgrade_campaign
from campaign_source import build, canonical, convert
from chi_import import output_path
from cinder_verify import budget
from editor_model import ProjectDocument, encoded
from winter_capacity import RISK, SCOPE, art_load, projection
from winter_trial import ROOT, make


def generate(out):
    legacy = out / "baseline"
    legacy.mkdir()
    make(legacy)
    doc = ProjectDocument(legacy / "game", binary("btp-project"))
    upgrade_campaign(doc, 6)
    doc.stage(out / "range-v6")
    scope = read_json(SCOPE)
    rows = budget(doc, scope)
    assert rows["status"] == "passed"
    planned = scope["planned_total"]
    limits = {k: rows["capacity"][k]["limit"] for k in RISK}
    art = art_load(doc, planned["art_pixels"])
    # Exercise both sides of every released bit-mask boundary and the last ID.
    for name, counts in [
        ("old-end", (1024, 16, 32, 32)), ("first-new", (1025, 17, 33, 33)),
        ("word-end", (1364, 32, 64, 45)), ("next-word", (1364, 33, 65, 45)),
        ("projected", tuple(planned[k] for k in RISK)), ("maximum", tuple(limits[k] for k in RISK)),
    ]:
        data = projection(doc, dict(planned, **dict(zip(RISK, counts))))
        target = out / name
        doc.stage(target)
        (target / "adventure.json").write_bytes(canonical(data))
        (target / "graphics.json").write_bytes(canonical(art))
        project = ProjectDocument(target, doc.validator)
        project.validate()
        if name == "projected":
            source = convert(project, out / "source")
            one = build(source, out / "game")
            two = build(source, out / "repeat")
            report = budget(source, scope)
            assert one["fingerprint"] == two["fingerprint"]
            assert all(r["chapter"] == r["planned"] for r in report["capacity"].values())
            report.update(fingerprint=one["fingerprint"], source_files=len(source.source_files()))
            (out / "capacity.json").write_bytes(encoded(report))
    for key in RISK:
        bad = deepcopy(data)
        bad[key].append(dict(bad[key][-1], id="load:overflow"))
        path = out / "overflow"
        doc.stage(path)
        (path / "adventure.json").write_bytes(canonical(bad))
        args = [doc.validator, "validate", path]
        one, two = [subprocess.run(args, capture_output=True, text=True) for _ in range(2)]
        assert one.returncode == two.returncode == 1 and one.stderr == two.stderr
        assert "too many definitions" in one.stderr and key in one.stderr
    return report


def check_native(out, windows=False):
    from windows_check import WINE, arguments, environment
    settings = default_settings()
    settings.pop("player")
    paths = [settings[k] for k in ("data", "dialogue-data", "combat-data", "world-data")]
    platform = "wine" if windows else "linux"
    def execute(name, args, cwd, success=True):
        env = environment()
        env.pop("DISPLAY", None)
        env.pop("WAYLAND_DISPLAY", None)
        command = ([WINE, *arguments([ROOT / "build-windows" / (name + ".exe"), *args])]
                   if windows else [binary(name), *args])
        p = subprocess.run(command, cwd=cwd, env=env, capture_output=True, text=True, timeout=60)
        if (p.returncode == 0) != success:
            raise RuntimeError((name, p.stdout[-250:], p.stderr[-500:]))
        return p
    for name in ("old-end", "first-new", "word-end", "next-word", "projected", "maximum"):
        project = out / name
        dest = out / platform / name
        dest.mkdir(parents=True)
        p = execute("btp-winter-probe", [*paths, project, "--v6-capacity"], dest)
        print(platform, name, p.stdout.strip(), flush=True)
        if windows:
            for save in dest.glob("*.btp"):
                assert save.read_bytes() == (out / "linux" / name / save.name).read_bytes()
    fleet = out / platform / "fleet"
    fleet.mkdir()
    execute("btp-winter-probe", [*paths, out / "range-v6", "--v6-fleet"], fleet)
    if windows:
        for save in fleet.glob("*.btp"):
            assert save.read_bytes() == (out / "linux/fleet" / save.name).read_bytes()
    # Recompute the checksum to reach structural validation of each defect.
    held = dest / "held.btp"
    original = held.read_bytes()
    assert original[160:164] == b"BTPv" and original[164] == 57
    args = [v for k, path in settings.items() for v in ("--" + k, str(path))] + ["--project", project]
    for name, data in (
        ("short", bytearray(original[:-1])), ("long", bytearray(original + b"\0")),
        ("future", bytearray(original)), ("queue", bytearray(original))
    ):
        if name == "future":
            data[164] += 1
        elif name == "queue":
            # The high pending counts follow the v56 prefix, events, stock,
            # named conditions, deployed bits and fired bits.
            data[160 + 27532 + 128 + 96 + 32 * 45 + 6 + 12] = 25
        struct.pack_into("<II", data, 4, len(data)-16, zlib.crc32(data[16:]))
        damaged = dest / (name + ".bad")
        damaged.write_bytes(data)
        execute("btech-headless", [*args, "--load", damaged, "--save", held], dest, False)
        if name == "future":
            execute("btech-headless", [*args, "--save", damaged], dest, False)
            assert damaged.read_bytes() == data
        assert held.read_bytes() == original
    return len(original)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--windows", action="store_true")
    p.add_argument("--windows-only", action="store_true", help="Compare a previous Linux run")
    args = p.parse_args()
    out = output_path(args.output)
    if not args.windows_only:
        out.mkdir(parents=True, exist_ok=False)
        report = generate(out)
        report["save_bytes"] = check_native(out)
        (out / "capacity.json").write_bytes(encoded(report))
    if args.windows or args.windows_only:
        print("Wine save bytes", check_native(out, True))
    print(json.loads((out / "capacity.json").read_bytes())["fingerprint"])


if __name__ == "__main__":
    main()
