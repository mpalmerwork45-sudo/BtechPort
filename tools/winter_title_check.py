"""Exercise the package title using ordinary SDL keys and an isolated sound device."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import subprocess
import wave

from app_runtime import binary, default_settings
from editor_model import ProjectDocument, play_revision, encoded


def verify(game, output, windows=False):
    game = game.resolve()
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    doc = ProjectDocument(game, binary("btp-project"))
    settings = default_settings()
    opts = [
        v
        for key, value in settings.items()
        if key != "player"
        for v in ("--" + key, value)
    ]
    env = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    player = [binary("btech-port")]

    def command(args):
        if windows:
            from windows_check import WINE, arguments

            return [WINE, *arguments([player[0], *args])]
        return [*player, *args]

    if windows:
        from windows_check import environment

        env.update(environment())
        env.pop("DISPLAY", None)
        env.pop("WAYLAND_DISPLAY", None)
        player = [Path(__file__).resolve().parents[1] / "build-windows/btech-port.exe"]
    with wave.open(str(game / "title.wav")) as wav:
        frames = wav.getnframes() * 2
        assert wav.getparams()[:3] == (1, 2, 24000) and frames == 56 * 48000

    # Removing exactly one optional file leaves both runtime fingerprint and
    # every launcher/preview slot discoverable, including an old title save.
    silent = output / "without-music"
    shutil.copytree(game, silent, ignore=shutil.ignore_patterns("title.wav"))
    silent_doc = ProjectDocument(silent, binary("btp-project"))
    assert doc.validate() == silent_doc.validate() and play_revision(
        doc.manifest, doc.snapshot
    ) == play_revision(silent_doc.manifest, silent_doc.snapshot)

    if (game.parent / "source/SOURCE.json").is_file():
        source = output / "editable-without-music"
        declared = json.loads((game.parent / "source/SOURCE.json").read_bytes())[
            "files"
        ]["title.wav"]
        shutil.copytree(game.parent / "source", source)
        (source / declared).unlink()
        quiet = ProjectDocument(source, binary("btp-project"))
        assert quiet.validate() == doc.validate() and "title.wav" not in quiet.files()

    def play(name, steps, *, project=game, extra=(), resume=None, fast=False):
        folder = output / name
        folder.mkdir()
        actions = folder / "keys.txt"
        actions.write_text("\n".join(steps) + "\n")
        report = folder / "audio.json"
        args = [
            "--project",
            project,
            *opts,
            "--smoke-replay",
            "--replay",
            actions,
            "--save",
            folder / "end.btp",
            "--save-file",
            folder / "slot.btp",
            "--audio-report",
            report,
            *extra,
        ]
        if resume:
            args += ["--load", resume]
        if fast:
            args += ["--smoke-fast"]
        result = subprocess.run(
            command(args), cwd=folder, env=env, capture_output=True, timeout=120
        )
        if result.returncode:
            raise RuntimeError(result.stderr.decode(errors="replace")[-2000:])
        return json.loads(report.read_bytes())

    # Five terminal idle ticks in SDL smoke run after the last recorded key.
    # The held-title control proves actual device submission on the short route.
    def full():
        outcome = play(
            "full", ["accept", *(["idle"] * (frames // 1536 + 12)), "accept"]
        )
        assert (
            outcome["title_samples"] == frames
            and outcome["title_exits"] == 1
            and outcome["nonzero"] > frames // 2
        ), outcome
        return outcome

    with ThreadPoolExecutor(max_workers=2) as pool:
        whole = pool.submit(full)
        held = play("held", ["accept", "idle"], extra=["--effects-volume", "0"])
        assert held["title_samples"] > 0 and held["nonzero"] > 0
        checks = {}
        for name, steps, extra, project, resume in (
            ("card", ["idle"], (), game, None),
            ("early", ["accept", "accept", "accept", "cancel"], (), game, None),
            ("music-zero", ["accept", "idle"], ("--music-volume", "0"), game, None),
            ("muted", ["accept", "idle"], ("--mute",), game, None),
            ("missing", ["accept", "idle"], (), silent, None),
            ("resume-title", ["idle"], (), game, output / "held/end.btp"),
            ("resume-silent", ["idle"], (), silent, output / "held/end.btp"),
            ("resume-job", ["idle"], (), game, output / "early/end.btp"),
        ):
            checks[name] = play(
                name, steps, extra=extra, project=project, resume=resume
            )
        assert (
            checks["early"]["title_samples"] == 1536
            and checks["early"]["title_exits"] == 1
        )
        assert all(checks[n]["nonzero"] == 0 for n in checks if n != "early")
        assert checks["muted"]["opened"] == 0 and checks["music-zero"]["opened"] == 1
        for n in ("card", "resume-title", "resume-silent", "missing", "resume-job"):
            assert checks[n]["title_samples"] == 0
        checks["held"] = held
        checks["full"] = whole.result()
    (output / "report.json").write_bytes(
        encoded(
            dict(status="passed", platform="Wine" if windows else "Linux", cases=checks)
        )
    )
    return checks


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--windows", action="store_true")
    args = parser.parse_args()
    print(len(verify(args.game, args.output, args.windows)), "title checks passed")
