"""gather_data.py over one made-up machine: no Claude, no Docker, no network. Run: uv run pytest skills/weekly-roundup/tests"""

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
A = "root@machine-a"


def machine(tmp_path, m):
    root = tmp_path / f"root-{m}"
    mf.make_repo(root, m)
    for project, sessions in mf.SESSIONS[m].items():
        slug = slug_for(root / "files" / project) if project != "scratch" else "-root-scratch"
        for number, session in enumerate(sessions):
            mf.write_session(root / ".claude" / "projects" / slug, session, number)
    return root


def run(root, device, person, pool_out, *more):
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
        "--colors-file",
        str(root / "project_colors.json"),
        "--person",
        person,
        "--pool-out",
        str(pool_out),
        *more,
    ]
    r = subprocess.run(cmd, check=False, capture_output=True, text=True, env={**os.environ, "TZ": "EST5EDT"})
    assert r.returncode == 0, r.stderr
    return r


def total(rows, key="weekly_pct"):
    return pytest.approx(sum(row[key] for row in rows), abs=0.1)


# why: branch week_report.py:_split
def test_roundup_first_run_then_two_people_over_the_cap(tmp_path):
    out = tmp_path / "p.json"
    r = run(machine(tmp_path, "a"), A, "Jet", out, "--cap-pct", "50")
    pool = json.loads(out.read_text(encoding="utf-8"))
    assert len(pool["devices"]) == 1 and pool["devices"][0]["hostname"] == "machine-a"
    assert "rewrite" not in json.loads(r.stdout)
    assert json.loads(r.stdout)["unused_pct"] == 50

    page, features = tmp_path / "page.html", tmp_path / "features.json"
    page.write_text("<body></body>", encoding="utf-8")
    subprocess.run([sys.executable, str(SKILL / "embed_pool.py"), "--pool", out, "--html", page], check=True)
    links = {"alpha-app": {"Login": ["aaaaaaa1-0000-4000-8000-000000000001"]}, "beta-tool": {"Search": ["bbbbbbb1"]}}
    features.write_text(json.dumps(links), encoding="utf-8")
    joined = ("--pool-in", str(page), "--features-file", str(features), "--cap-pct", "180")
    week = json.loads(run(machine(tmp_path, "b"), "root@machine-b", "Jaxon", out, *joined).stdout)
    assert week["unused_pct"] == 0
    assert total([*week["projects"], week["misc"]]) == 180
    assert total(week["pie_slices"], "pct") == 180
    assert total(week["people"]) == 180
    assert total(week["model_breakdown"], "usage_pct") == 180
    assert total(week["model_effort_breakdown"], "usage_pct") == 180
    assert total(week["days"], "total_pct") == 180
    assert {p["name"]: len(p["features"]) for p in week["projects"]} == {"alpha-app": 2, "beta-tool": 1}
    for project in week["projects"]:
        assert total(project["people"]) == project["weekly_pct"]
        assert total(project["features"]) == project["weekly_pct"]
        for feature in project["features"]:
            assert total(feature["models"]) == feature["weekly_pct"]
            assert total(feature["people"]) == feature["weekly_pct"]
