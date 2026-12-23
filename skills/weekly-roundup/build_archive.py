#!/usr/bin/env python3
"""Build the Roundup Archive page from archive_weeks.json (~/.claude/weekly-roundup/).

  build_archive.py --out <page.html> [--add <week.json> [--days-from <gather output.json>]]
                   [--base <published archive.html>]

--base starts from the weeks embedded in the published archive page (the shared copy every
device updates) and overwrites archive_weeks.json with them. --add then inserts or replaces
(by weekStart) one week in archive_weeks.json. A week's slices are
points of the weekly cap: they sum to 100 with Unused, or to the week's cap % when that is over 100. Weeks stored before
that held (over 100, slices summing to 100) are put right on every run. The added week must carry `days` (gather_data.py's
per-day usage); --days-from copies it from the run's output when the week file lacks it. Older
entries without `days` are kept as they are; the "Usage by day" chart shows them as empty weeks.
The chart is drawn here (daychart.py, next to this file), so any machine rebuilds the page
identically from --base.
"""

import argparse
import json
import os
import re
from pathlib import Path

import daychart

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "archive_template.html"
KEYS = ["weekStart", "label", "url", "projectCount", "totalCost", "slices", "days"]
WEEKS_RE = re.compile(r'<script type="application/json" id="weeks-data">(.*?)</script>', re.S)


# Weeks without `days` whose slices were stored as shares of a usage over the cap: (weekStart, totalCost) -> cap %
OVER_CAP = {("2026-09-27", 1580.71): 197}


def weeks_file() -> Path:
    """This machine's weeks. They live outside the config repo, so an install never ships another person's weeks;
    ROUNDUP_ARCHIVE_WEEKS=<file> overrides, and a file next to this script is used if present."""
    override = os.environ.get("ROUNDUP_ARCHIVE_WEEKS")
    if override:
        return Path(override)
    beside = HERE / "archive_weeks.json"
    return beside if beside.exists() else Path.home() / ".claude" / "weekly-roundup" / "archive_weeks.json"


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf8"))


def published_weeks(page):
    block = WEEKS_RE.search(Path(page).read_text(encoding="utf8"))
    if not block:
        raise SystemExit(f"{page}: no weeks-data block")
    return json.loads(block.group(1))


def with_week(weeks, new):
    """The weeks with `new` in the place of the one that starts on the same day, oldest first."""
    missing = [k for k in KEYS if k not in new]
    if missing:
        raise SystemExit(f"week is missing {missing}")
    others = [w for w in weeks if w["weekStart"] != new["weekStart"]]
    return sorted([*others, {k: new[k] for k in KEYS}], key=lambda w: w["weekStart"])


def in_cap_points(week):
    """The week with slices that sum to its cap %, also when it was entered over 100: its days tell the cap %."""
    listed = sum(s["pct"] for s in week["slices"])
    cap = sum(s["pct"] for day in week.get("days") or [] for s in day["segments"])
    cap = cap or OVER_CAP.get((week["weekStart"], week["totalCost"]), 0)
    if cap <= 101 or abs(listed - 100) > 1:
        return week
    slices = [{**s, "pct": round(s["pct"] * cap / listed, 2)} for s in week["slices"]]
    return {**week, "slices": slices}


def archive_page(weeks):
    # "</" would end the script element it stands in
    data = json.dumps(weeks, ensure_ascii=False).replace("</", "<\\/")
    return (
        TEMPLATE.read_text(encoding="utf8")
        .replace("__DAYCHART_CSS__", daychart.CSS)
        .replace("__DAYCHART__", daychart.archive_html(weeks))
        .replace("__WEEKS_JSON__", data)
    )


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--add")
    ap.add_argument("--base")
    ap.add_argument("--days-from", help="gather_data.py output JSON; its `days` fills the added week's when missing")
    return ap.parse_args()


def main():
    args = parse_args()
    store = weeks_file()
    weeks = read_json(store) if store.exists() else []
    if args.base:
        weeks = published_weeks(args.base)
    if args.add:
        new = read_json(args.add)
        if "days" not in new and args.days_from:
            new["days"] = read_json(args.days_from)["days"]
        weeks = with_week(weeks, new)
    given = weeks
    weeks = [in_cap_points(w) for w in weeks]
    if args.add or args.base or weeks != given:
        store.parent.mkdir(parents=True, exist_ok=True)
        store.write_text(json.dumps(weeks, indent=1, ensure_ascii=False) + "\n", encoding="utf8")
    Path(args.out).write_text(archive_page(weeks), encoding="utf8")
    print(f"{len(weeks)} weeks -> {args.out}")


if __name__ == "__main__":
    main()
