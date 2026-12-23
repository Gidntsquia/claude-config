"""The week's pool: what every machine of the account added, and how their parts are merged."""

import json
import re
import sys
from datetime import date
from pathlib import Path

from people import UNKNOWN_PERSON

BLOCK_RE = re.compile(r'<script type="application/json" id="roundup-data">(.*?)</script>', re.S)
# where a card's picture stands in the page; embed_pool.py fills it
FIGURE_RE = re.compile(r'(?P<open><figure\b[^>]*\bdata-snapshot="(?P<name>[^"]*)"[^>]*>)(?P<body>.*?)</figure>', re.S)


def load_pool(path):
    """Pooled week data from a JSON file or from a published roundup page (its roundup-data block)."""
    text = Path(path).expanduser().read_text(encoding="utf-8")
    if path.endswith((".html", ".htm")) or text.lstrip().startswith("<"):
        block = BLOCK_RE.search(text)
        if not block:
            sys.exit(f"{path}: no roundup-data block; this page predates pooling")
        text = block.group(1)
    return json.loads(text)


def picture_caption(entry):
    """What stands under a picture: "as of Dec 19, 2026, 1a2b3c4"."""
    day = date.fromisoformat(entry["commit_date"])
    return f"as of {day:%b} {day.day}, {day.year}, {entry['commit']}"


def host_of(device):
    """Hostname part of a device label ('user@host' -> 'host'; a bare label is its own hostname)."""
    return device.rsplit("@", 1)[-1]


def entry_host(entry):
    """Hostname of a stored pool entry; older entries without the field get it from `device`."""
    return entry.get("hostname") or host_of(entry["device"])


def session_ids(entries):
    ids = set()
    for entry in entries:
        ids.update(entry.get("misc_sessions", {}))
        for project in entry.get("projects", []):
            ids.update(project.get("sessions", {}))
    return ids


def public_contribution(c):
    """A contribution as stored in the published page: drops first prompts and local
    paths (the page may be shared publicly; other devices can't use them anyway)."""
    return {
        "device": c["device"],
        "hostname": host_of(c["device"]),
        "person": c.get("person", UNKNOWN_PERSON),
        "collected_at": c["collected_at"],
        "projects": [
            {
                "name": p["name"],
                "remote_url": p["remote_url"],
                "commits": p["commits"],
                "sessions": {
                    sid: {"start": s["start"], "usage": s["usage"], "days": s["days"]}
                    for sid, s in p["sessions"].items()
                },
            }
            for p in c["projects"]
        ],
        "misc_sessions": c["misc_sessions"],
    }


def merge_projects(contributions):
    """Merge projects across devices: same remote URL or same repo name is one project: the page, its feature links
    and its colors know a project by its name.
    Sessions merge by id, commits by hash. Local-only fields (path, prompts)
    come from whichever device has them."""
    merged = []
    for c in contributions:
        for p in c["projects"]:
            hit = next(
                (
                    m
                    for m in merged
                    if (p["remote_url"] and m["remote_url"].lower() == p["remote_url"].lower())
                    or m["name"] == p["name"]
                ),
                None,
            )
            if hit is None:
                hit = {
                    "name": p["name"],
                    "path": p.get("path", ""),
                    "remote_url": p["remote_url"],
                    "commits": [],
                    "sessions": {},
                    "devices": [],
                }
                merged.append(hit)
            hit["remote_url"] = hit["remote_url"] or p["remote_url"]
            hit["path"] = hit["path"] or p.get("path", "")
            hit["devices"].append(c["device"])
            hashes = {x["hash"] for x in hit["commits"]}
            hit["commits"] += [x for x in p["commits"] if x["hash"] not in hashes]
            for sid, s in p["sessions"].items():
                hit["sessions"][sid] = {
                    "prompt": "",
                    **s,
                    "device": c["device"],  # this machine (last) wins
                    "person": c.get("person", UNKNOWN_PERSON),
                }
    return merged


def merge_misc_sessions(contributions):
    return {
        sid: {**session, "device": c["device"], "person": c.get("person", UNKNOWN_PERSON)}
        for c in contributions
        for sid, session in c["misc_sessions"].items()
    }


def _matches_any(prefix, ids):
    return any(sid.startswith(prefix) for sid in ids)


def without_replaced_links(features, replaced_ids, other_ids):
    """The feature map without the links to this machine's earlier sessions: the skill assigns those from scratch."""
    kept = {}
    for project, links in features.items():
        left = {
            feature: [ref for ref in refs if not _matches_any(ref, replaced_ids) or _matches_any(ref, other_ids)]
            for feature, refs in links.items()
        }
        kept[project] = {feature: refs for feature, refs in left.items() if refs}
    return kept


def without_lost_links(features, ids):
    """The feature map without the links to sessions that are in no machine's part; each one is told on stderr."""
    kept = {}
    for project, links in features.items():
        for feature, refs in links.items():
            for ref in refs:
                if _matches_any(ref, ids):
                    kept.setdefault(project, {}).setdefault(feature, []).append(ref)
                else:
                    print(
                        f"warning: {project} / {feature}: session '{ref}' is no longer in the pool; link dropped",
                        file=sys.stderr,
                    )
    return kept


def authored_by(pool):
    """Which hostname wrote which card and which "Things fixed" entry of the page."""
    return {"projects": {}, "fixed": {}, **(pool.get("authored") or {})}
