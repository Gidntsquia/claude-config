#!/usr/bin/env python3
"""check.py [out_dir]: check the pooled data of the scenarios run.sh ran: out/S1 to out/S4, each with a week.html.

Prints a PASS or FAIL line per check; exit 1 when one failed. The expected numbers are in expected.json.
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from pricing import PRICING  # noqa: E402

EXPECTED = json.loads((HERE / "expected.json").read_text(encoding="utf-8"))
MACHINE_A, MACHINE_B = "root@machine-a", "root@machine-b"
TERMINAL_COLOR = re.compile(r"\x1b\[[0-9;?<>]*[a-zA-Z]")
failures = []


def check(name, ok, detail=""):
    if ok:
        print(f"PASS {name}")
    else:
        failures.append(name)
        print(f"FAIL {name}  -- {detail}")


def near(a, b):
    return abs(a - b) <= max(1.0, abs(b) * 1e-6)


def text_of(html):
    return re.sub(r"<[^>]+>", "", html)


# ---- what a pool holds ----


def fable_tokens(sessions):
    """These sessions' tokens as Fable input tokens of the same cost. Counted here, not with gather_data's function."""
    total = 0.0
    for session in sessions:
        for model, efforts in session["usage"].items():
            price = PRICING.get(model) or PRICING["claude-sonnet-5"]
            for count in efforts.values():
                cost = (
                    count["input"] * price["in"]
                    + count["output"] * price["out"]
                    + count["cache_read"] * price["in"] * price.get("cache_read_mult", 0.1)
                    + count["cache_5m"] * price["in"] * 1.25
                    + count["cache_1h"] * price["in"] * 2.0
                ) / 1e6
                total += cost / 10.0 * 1e6
    return total


def sessions_of(device):
    """All sessions of one machine: those outside its projects (Misc), then each project's."""
    sessions = list(device["misc_sessions"].values())
    for project in device["projects"]:
        sessions += project["sessions"].values()
    return sessions


def project_of(device, name):
    return next((p for p in device["projects"] if p["name"] == name), None)


def pool_in(scenario, html):
    blocks = re.findall(r'<script type="application/json" id="roundup-data">(.*?)</script>', html, re.S)
    check(f"{scenario}: exactly one roundup-data block", len(blocks) == 1, f"found {len(blocks)}")
    return json.loads(blocks[0]) if blocks else None


def without_run_order(pool):
    """The pool without what may differ between two orders of the same runs."""
    pool = json.loads(json.dumps(pool))
    for key in ("features", "cap_pct", "cap_pct_at"):
        pool.pop(key, None)
    pool["people"] = sorted(pool.get("people", []))  # palette order follows run order; names must match
    pool["devices"].sort(key=lambda device: device["device"])
    for device in pool["devices"]:
        device.pop("collected_at", None)
        device["projects"].sort(key=lambda project: project["name"])
    return pool


# ---- S1 to S3: both machines in one pool ----


def check_people(scenario, pool, devices):
    check(
        f"{scenario}: devices are exactly machine-a and machine-b",
        sorted(devices) == [MACHINE_A, MACHINE_B],
        sorted(devices),
    )
    who = {name: device.get("person") for name, device in devices.items()}
    check(f"{scenario}: person per machine == {EXPECTED['person']} (spellings pooled)", who == EXPECTED["person"], who)
    people = sorted(set(EXPECTED["person"].values()))
    check(f"{scenario}: pool people == {people}", sorted(pool.get("people", [])) == people, pool.get("people"))


def check_projects(scenario, devices):
    names = sorted(project["name"] for device in devices.values() for project in device["projects"])
    check(
        f"{scenario}: projects are exactly alpha-app and beta-tool (once each)",
        names == ["alpha-app", "beta-tool"],
        names,
    )
    for name, want in EXPECTED["projects"].items():
        homes = [device for device in devices if project_of(devices[device], name)]
        check(f"{scenario}: {name} belongs to {want['device']} only", homes == [want["device"]])
        if want["device"] in homes:
            project = project_of(devices[want["device"]], name)
            commits = len(project["commits"])
            check(
                f"{scenario}: {name} commits == {want['commits']} (in-window only)", commits == want["commits"], commits
            )
            tokens = fable_tokens(project["sessions"].values())
            check(f"{scenario}: {name} FE tokens == {want['fe_tokens']:.0f}", near(tokens, want["fe_tokens"]), tokens)


def check_machines(scenario, devices):
    for name, want in EXPECTED["machines"].items():
        if name not in devices:
            check(f"{scenario}: {name} present", False)
            continue
        misc = devices[name]["misc_sessions"].values()
        check(
            f"{scenario}: {name} Misc sessions == {want['misc_sessions']}",
            len(misc) == want["misc_sessions"],
            len(misc),
        )
        tokens = fable_tokens(misc)
        check(
            f"{scenario}: {name} Misc FE == {want['misc_fe_tokens']:.0f}", near(tokens, want["misc_fe_tokens"]), tokens
        )
        check_machine_total(scenario, name, devices[name], f"{name} ")


def check_machine_total(scenario, name, device, label=""):
    want = EXPECTED["machines"][name]
    sessions = sessions_of(device)
    check(f"{scenario}: {label}sessions == {want['sessions']}", len(sessions) == want["sessions"], len(sessions))
    tokens = fable_tokens(sessions)
    check(f"{scenario}: {label}total FE == {want['fe_tokens']:.0f}", near(tokens, want["fe_tokens"]), tokens)


def check_legend(scenario, html):
    """The projects pie's legend: the person with the most usage first, each person's projects and then their Misc."""
    legend = re.search(r'<ul class="legend">(.*?)</ul>', html, re.S)
    items = re.findall(r"<li>(.*?)</li>", legend[1] if legend else "", re.S)
    texts = [text_of(item).replace("&middot;", "·").strip() for item in items]
    labels = [re.sub(r"[\d.]+%$", "", text).strip() for text in texts if not text.startswith("Unused")]
    slices = [[part.strip() for part in label.split("·", 1)] for label in labels if "·" in label]

    usage = Counter()
    for name, want in EXPECTED["machines"].items():
        usage[EXPECTED["person"][name]] += want["fe_tokens"]
    people = [person for person, _ in usage.most_common()]

    owners = [person for _, person in slices]
    in_one_block_each = owners == sorted(owners, key=owners.index)
    misc_last = all([project for project, owner in slices if owner == person][-1:] == ["Misc"] for person in people)
    check(
        f"{scenario}: pie legend grouped by person, most usage first {people}, Misc last per person",
        len(slices) == len(labels) == 4 and in_one_block_each and list(dict.fromkeys(owners)) == people and misc_last,
        labels,
    )


def check_week(scenario, pool):
    cap = EXPECTED["cap_pct"][scenario]
    check(f"{scenario}: cap_pct == {cap}", pool.get("cap_pct") == cap, pool.get("cap_pct"))
    window = [pool.get(key) for key in ("window_start", "token_window_start")]
    check(
        f"{scenario}: window_start / token_window_start as expected",
        window == [EXPECTED["window_start"], EXPECTED["token_window_start"]],
        tuple(window),
    )


def check_both_machines(scenario, pool, html):
    devices = {device["device"]: device for device in pool["devices"]}
    check_people(scenario, pool, devices)
    check_projects(scenario, devices)
    check_machines(scenario, devices)
    check_legend(scenario, html)
    check_week(scenario, pool)


# ---- S4: A, then A again, equals a single run of A ----


def check_rerun_pool(pool):
    check("S4: pool devices length is 1", len(pool["devices"]) == 1, len(pool["devices"]))
    if not pool["devices"]:
        return
    device = pool["devices"][0]
    check("S4: hostname field == machine-a", device.get("hostname") == "machine-a", device.get("hostname"))
    check_machine_total("S4", MACHINE_A, device)
    project = project_of(device, "alpha-app")
    commits = len(project["commits"]) if project else None
    want = EXPECTED["projects"]["alpha-app"]["commits"]
    check(f"S4: alpha-app commits == {want}", commits == want, commits)


def check_rerun_page(html):
    titles = re.findall(r'<div class="card-title">(?:<a [^>]*>)?([^<]+)', html)
    check("S4: one deep-dive card for alpha-app", titles.count("alpha-app") == 1, titles)
    check("S4: no card title repeated", len(titles) == len(set(titles)), titles)
    rows = [row for row in re.findall(r"<tr.*?</tr>", html, re.S) if "machine-a" in row]
    check("S4: one Data sources row for machine-a", len(rows) == 1, len(rows))


def check_rerun_fixed(html, authored):
    """The "Things fixed" list: one entry, written by machine-a."""
    ids = re.findall(r'data-fixed-id="([^"]+)"', html)
    check("S4: no duplicated Things-fixed id", len(ids) == len(set(ids)), ids)
    section = re.search(r"Things fixed(.*?)(?=<h[1-4]|</section>|$)", html, re.S)
    items = re.findall(r"<li[ >].*?</li>", section[1] if section else "", re.S)
    texts = [" ".join(text_of(item).split()) for item in items]
    check("S4: no duplicated Things-fixed text", len(texts) == len(set(texts)), texts)
    by = authored.get("projects", {}).get("alpha-app")
    check("S4: authored.projects.alpha-app == machine-a", by == "machine-a", authored)
    fixed = authored.get("fixed", {})
    check(
        "S4: every Things-fixed id is authored by machine-a",
        set(ids) <= set(fixed) and set(fixed.values()) <= {"machine-a"},
        (ids, fixed),
    )
    check("S4: one Things-fixed entry on the page", len(ids) == 1, ids)


def check_rerun_log(log):
    said = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
    check(
        "S4: second-run log says it replaced this machine's earlier data",
        "replaced this machine's earlier data" in said.replace("’", "'"),
        "string not in S4/a-2.log",
    )
    check(
        "S4: second-run log shows the script's rewrite output",
        "replaced_collected_at" in TERMINAL_COLOR.sub("", said),
        "no rewrite value (replaced_collected_at) in S4/a-2.log",
    )


def check_rerun_archive(page):
    if not page.exists():
        check("S4: archive.html present", False, "no S4/archive.html")
        return
    data = re.search(r'id="weeks-data"[^>]*>(.*?)</script>', page.read_text(encoding="utf-8"), re.S)
    weeks = json.loads(data[1]) if data else []
    check("S4: test archive lists the week once", len(weeks) == 1, weeks)


def check_rerun(folder):
    page = folder / "week.html"
    if not page.exists():
        check("S4: week.html present", False, "no S4/week.html")
        return
    html = page.read_text(encoding="utf-8")
    pool = pool_in("S4", html) or {"devices": []}
    check_rerun_pool(pool)
    check_rerun_page(html)
    check_rerun_fixed(html, pool.get("authored", {}))
    check_rerun_log(folder / "a-2.log")
    check_rerun_archive(folder / "archive.html")


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "out"
    pools = {}
    for scenario in ("S1", "S2", "S3"):
        page = out / scenario / "week.html"
        html = page.read_text(encoding="utf-8") if page.exists() else ""
        pool = pool_in(scenario, html) if page.exists() else None
        if pool is None:
            check(f"{scenario}: pool present", False, "no week.html / block")
        else:
            pools[scenario] = without_run_order(pool)
            check_both_machines(scenario, pool, html)
    if len(pools) == 3:
        check("S1 == S2 (ignoring collected_at, features, cap_pct)", pools["S1"] == pools["S2"], "pools differ")
        check("S3 == S1 (rerun replaced, did not duplicate)", pools["S3"] == pools["S1"], "pools differ")
    check_rerun(out / "S4")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
