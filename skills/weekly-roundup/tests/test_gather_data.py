"""Merge rules of gather_data.py: no Claude, no Docker, no network. Run: uv run pytest skills/weekly-roundup/tests"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(SKILL))
import make_fixtures as mf  # noqa: E402  fake repos + session jsonl
from gather_data import slug_for  # noqa: E402

TWS = "2026-10-04T22:00:00"
A, B = "root@machine-a", "root@machine-b"


def machine(tmp_path, m):
    root = tmp_path / f"root-{m}"
    mf.make_repo(root, m)
    for project, sessions in mf.SESSIONS[m].items():
        slug = slug_for(root / "files" / project) if project != "scratch" else "-root-scratch"
        for number, session in enumerate(sessions):
            mf.write_session(root / ".claude" / "projects" / slug, session, number)
    return root


def run(root, device, person, pool_in=None, pool_out=None, features=None, cap="50", expect_ok=True, colors=None):
    cmd = [
        sys.executable,
        str(SKILL / "gather_data.py"),
        "--files-dir",
        str(root / "files"),
        "--claude-projects",
        str(root / ".claude" / "projects"),
        "--window-start",
        "2026-10-04",
        "--window-end",
        "2026-10-11",
        "--token-window-start",
        TWS,
        "--token-window-end",
        "2026-10-11T22:00:00",
        "--plan-cost",
        "100",
        "--device",
        device,
        "--cap-pct",
        cap,
        "--colors-file",
        str(colors or root / "project_colors.json"),
    ]
    if person:
        cmd += ["--person", person]
    if pool_in:
        cmd += ["--pool-in", str(pool_in)]
    if pool_out:
        cmd += ["--pool-out", str(pool_out)]
    if features:
        cmd += ["--features-file", str(features)]
    r = subprocess.run(cmd, check=False, capture_output=True, text=True, env={**os.environ, "TZ": "EST5EDT"})
    assert (r.returncode == 0) == expect_ok, r.stderr
    return r


@pytest.fixture
def world(tmp_path):
    return {"a": machine(tmp_path, "a"), "b": machine(tmp_path, "b"), "tmp": tmp_path}


def pool_of(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def test_first_run_one_entry(world):
    out = world["tmp"] / "p.json"
    r = run(world["a"], A, "Jet", pool_out=out)
    p = pool_of(out)
    assert len(p["devices"]) == 1 and p["devices"][0]["hostname"] == "machine-a"
    assert "rewrite" not in json.loads(r.stdout)
