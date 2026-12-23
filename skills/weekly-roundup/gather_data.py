#!/usr/bin/env python3
"""Gather a week's numbers for the weekly-roundup skill and print them as JSON: the repos worked on (commits, remote)
and the token and cost breakdowns. The projects' pictures come from snapshots.py; what needs judgment (key learnings,
the page itself) stays with Claude.

Pooling: several machines on one account each add their data to the week's one artifact.
Each run collects this machine's raw per-session token counts and commits, merges them with
the other devices' data from --pool-in (the published page), reports on the union, and writes
the merged pool to --pool-out for embed_pool.py to put back into the page.

Usage:
  gather_data.py --files-dir ~/files --claude-projects ~/.claude/projects \
      --window-start 2026-09-04 --window-end 2026-09-11 \
      --token-window-start "2026-09-06T22:00:00" \
      [--token-window-end "2026-09-13T22:00:00"] \
      [--cap-pct 90] --plan-cost 100 \
      [--device me@desktop] --person Sam [--pool-in this-week.html] [--pool-out pool.json] \
      [--include-ai-sandbox] [--include-project my-repo]

Who did what: --person names the owner of this machine's usage. Spellings pool fuzzily into the names in the pool and
in people_and_folders.json ("sam lee", "Samm" -> Sam). Each person gets a color scheme (first
seen: warm, second: cool, ...), used for their projects' accents, pie slices and Misc.
"""

import argparse
import getpass
import json
import socket
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # for the programs that load this file by its path
from people import UNKNOWN_PERSON, canonical_person, people_order  # noqa: E402
from pool import (  # noqa: E402
    authored_by,
    entry_host,
    host_of,
    load_pool,
    public_contribution,
    session_ids,
    without_lost_links,
    without_replaced_links,
)
from pricing import FABLE_INPUT_RATE, PRICING, TOKEN_KEYS, display_name, price_row  # noqa: E402
from repos import collect, slug_for  # noqa: E402
from week_report import report  # noqa: E402

# what other programs take from this file
__all__ = ["FABLE_INPUT_RATE", "PRICING", "TOKEN_KEYS", "display_name", "price_row", "slug_for"]

COLORS_FILE = HERE / "project_colors.json"  # "<person>|<project key>" -> accent, kept across weeks


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--files-dir", default=str(Path.home() / "files"))
    ap.add_argument("--claude-projects", default=str(Path.home() / ".claude" / "projects"))
    ap.add_argument("--window-start", required=True, help="YYYY-MM-DD, project/commit window start")
    ap.add_argument("--window-end", required=True, help="YYYY-MM-DD, project/commit window end")
    ap.add_argument("--token-window-start", required=True, help="ISO datetime, token tally window start")
    ap.add_argument(
        "--token-window-end", default=None, help="ISO datetime, token tally window end (exclusive); default: now"
    )
    ap.add_argument(
        "--cap-pct",
        type=float,
        default=None,
        help="percent of weekly cap consumed so far (whole account); the newest entry wins. Default: the pool's last entered value",
    )
    ap.add_argument("--plan-cost", type=float, required=True, help="flat-rate plan cost, $/mo")
    ap.add_argument(
        "--features-file",
        default=None,
        help="JSON {project: {feature: [session id or prefix, ...]}}; adds per-feature usage to each project. Default: the pool's saved features",
    )
    ap.add_argument(
        "--device",
        default=f"{getpass.getuser()}@{socket.gethostname()}",
        help="label for this machine's data in the pool",
    )
    ap.add_argument(
        "--person",
        default=None,
        help="who this machine's usage belongs to (e.g. Sam). Spellings pool by first word, case-insensitive. Default: this device's stored person in the pool",
    )
    ap.add_argument(
        "--pool-in",
        default=None,
        help="this week's published roundup page (.html) or pool JSON; other devices' data is merged in, this device's is replaced",
    )
    ap.add_argument("--pool-out", default=None, help="write the merged pool JSON here, for embed_pool.py")
    ap.add_argument(
        "--colors-file",
        default=str(COLORS_FILE),
        help='project color map, "<person>|<project key>" -> accent; read and updated every run (default: project_colors.json next to this script)',
    )
    ap.add_argument("--include-ai-sandbox", action="store_true")
    ap.add_argument(
        "--include-project",
        action="append",
        default=[],
        help="repo dir name to list even with no commits in the window (repeatable)",
    )
    return ap.parse_args()


def now():
    return datetime.now().isoformat(timespec="minutes")


def cap_percent(args, pool):
    """(percent of the weekly cap, when it was entered): this run's value, else the pool's."""
    stored, stored_at = pool.get("cap_pct"), pool.get("cap_pct_at")
    if args.cap_pct is None:
        if stored is None:
            sys.exit("--cap-pct is required (no earlier value in the pool)")
        return stored, stored_at
    if stored is not None and args.cap_pct < stored:
        print(
            f"warning: --cap-pct {args.cap_pct} is lower than the {stored} entered at "
            f"{stored_at}; using {args.cap_pct} (newest entry)",
            file=sys.stderr,
        )
    return args.cap_pct, now()


def person_of_this_machine(args, pool, replaced, hostname):
    name = args.person or next((c.get("person") for c in replaced), None)
    if not name:
        sys.exit("--person is required (who does this machine's usage belong to?)")
    person = canonical_person(name, people_order(pool["devices"], pool.get("people", [])))
    if person == UNKNOWN_PERSON:
        sys.exit(f"--person {name!r}: no name in it")
    for entry in replaced:
        owner = entry.get("person", UNKNOWN_PERSON)
        if owner != person:
            sys.exit(
                f"error: hostname {hostname} is already in the pool for {owner}, "
                f"but this run is for {person}; one hostname cannot belong to two people. Nothing written."
            )
    return person


def feature_links(args, pool, replaced, others, mine):
    """{project: {feature: [session id or prefix]}}, from --features-file or the pool."""
    other_ids = session_ids(others)
    if args.features_file:
        features = json.loads(Path(args.features_file).expanduser().read_text(encoding="utf-8"))
    else:
        features = without_replaced_links(pool.get("features", {}), session_ids(replaced), other_ids)
    return without_lost_links(features, other_ids | session_ids([mine]))


def cards_to_rewrite(args, hostname, replaced, authored, projects):
    """What a second run of the same machine writes again: its own cards and "Things fixed" entries."""
    wrote = {name for name, host in authored["projects"].items() if host == hostname}
    only_here = {p["name"] for p in projects if set(p["devices"]) == {args.device}}
    return {
        "hostname": hostname,
        "replaced_collected_at": replaced[0]["collected_at"],
        "projects": sorted(wrote | only_here),
        "fixed": sorted(entry for entry, host in authored["fixed"].items() if host == hostname),
    }


def write_pool(args, merged):
    """--pool-out: this run's windows and cap with what every machine added."""
    pool = {
        "version": 1,
        "window_start": args.window_start,
        "window_end": args.window_end,
        "token_window_start": args.token_window_start,
        "token_window_end": args.token_window_end,
        "cap_pct": args.cap_pct,
        **merged,
    }
    Path(args.pool_out).expanduser().write_text(json.dumps(pool, separators=(",", ":")), encoding="utf-8")


def main():
    args = parse_args()
    pool = {"version": 1, "devices": [], "features": {}}
    if args.pool_in:
        pool = load_pool(args.pool_in)
        if pool.get("token_window_start") != args.token_window_start:
            sys.exit(
                f"--token-window-start {args.token_window_start} doesn't match the pool's "
                f"{pool.get('token_window_start')}; use the pool's window"
            )
    args.cap_pct, cap_pct_at = cap_percent(args, pool)

    hostname = host_of(args.device)
    replaced = [c for c in pool["devices"] if entry_host(c) == hostname]
    others = [c for c in pool["devices"] if entry_host(c) != hostname]
    mine = collect(args, person_of_this_machine(args, pool, replaced, hostname))
    contributions = [*others, mine]
    people = people_order(contributions, pool.get("people", []))
    features = feature_links(args, pool, replaced, others, mine)

    colors_file = Path(args.colors_file).expanduser()
    local_colors = json.loads(colors_file.read_text(encoding="utf-8")) if colors_file.exists() else {}
    colormap = {**local_colors, **pool.get("project_colors", {})}  # the page wins on conflict
    out = report(contributions, people, features, colormap, args)
    colormap = dict(sorted(colormap.items()))
    colors_file.write_text(json.dumps(colormap, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    authored = authored_by(pool)
    out["authored"] = authored
    if replaced:
        out["rewrite"] = cards_to_rewrite(args, hostname, replaced, authored, out["projects"])

    if args.pool_out:
        merged = {
            "cap_pct_at": cap_pct_at,
            "features": features,
            "authored": authored,
            "people": people,
            "project_colors": colormap,
            "days": out["days"],
            "pictures": pool.get("pictures", {}),
            "devices": [*others, public_contribution(mine)],
        }
        write_pool(args, merged)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
