"""gather_data.py over one made-up machine: no Claude, no Docker, no network. Run: uv run pytest skills/weekly-roundup/tests"""

import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(SKILL))
import make_fixtures as mf  # noqa: E402  fake repos + session jsonl
from gather_data import slug_for  # noqa: E402

TWS = "2026-10-04T22:00:00"
A = "root@machine-a"


def machine(tmp_path, m):
    root = tmp_path / f"root-{m}"
    mf.make_repo(root, m)
    for project, sessions in mf.SESSIONS[m].items():
        slug = slug_for(root / "files" / project) if project != "scratch" else "-root-scratch"
        for number, session in enumerate(sessions):
            mf.write_session(root / ".claude" / "projects" / slug, session, number)
    return root


def run(root, device, person, pool_out):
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
        "50",
        "--colors-file",
        str(root / "project_colors.json"),
        "--person",
        person,
        "--pool-out",
        str(pool_out),
    ]
    r = subprocess.run(cmd, check=False, capture_output=True, text=True, env={**os.environ, "TZ": "EST5EDT"})
    assert r.returncode == 0, r.stderr
    return r


def test_first_run_one_entry(tmp_path):
    out = tmp_path / "p.json"
    r = run(machine(tmp_path, "a"), A, "Jet", out)
    pool = json.loads(out.read_text(encoding="utf-8"))
    assert len(pool["devices"]) == 1 and pool["devices"][0]["hostname"] == "machine-a"
    assert "rewrite" not in json.loads(r.stdout)
