"""The report on a week: every machine's usage priced, split by project, person, model, day and feature."""

import sys
from datetime import date, datetime, timedelta

from people import UNKNOWN_PERSON, assign_colors, palette_for
from pool import merge_misc_sessions, merge_projects
from pricing import (
    PRICING,
    Usage,
    base_model,
    counts_by,
    counts_by_model,
    display_name,
    is_free,
    percent,
    priced,
    total,
    usage_by_model,
)

# Model family -> color per effort level, light -> dark. Same family =
# same hue; deeper shade = higher effort. Effort None (Haiku etc.) uses the "medium" shade.
EFFORT_ORDER = ["low", "medium", "high", "xhigh", "max"]
FAMILY_COLORS = {
    "Sonnet": ["#9cc3f5", "#6ba4ee", "#3b82e0", "#2160b8", "#0f3f87"],  # blue
    "Fable": ["#d0b3f3", "#b088e8", "#8f5fd9", "#6d3cb8", "#4a2088"],  # purple
    "Opus": ["#f8c58a", "#f2a45a", "#e5822a", "#bd6112", "#8a4408"],  # orange
    "Haiku": ["#a8dfb4", "#7bc98c", "#4fb066", "#348a4b", "#1f6533"],  # green
    "Local": ["#9bd9d4", "#66c2bb", "#37a79f", "#238079", "#14605a"],  # teal (local models)
}
FAMILY_ORDER = ["Sonnet", "Fable", "Opus", "Haiku", "Local"]
DEFAULT_SHADE = EFFORT_ORDER.index("medium")
DAY_LABELS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]


def family_for(model: str) -> str:
    for fam in ("sonnet", "fable", "opus", "haiku"):
        if fam in model:
            return fam.capitalize()
    return "Local"


def _token_rows(usage):
    """One row per model, its pricing tiers together, largest first; a free local model has no usage to show."""
    rows = {}
    for model, use in usage.items():
        if not is_free(model):
            rows.setdefault(base_model(model), Usage()).add(use)
    return sorted((_model_row(model, use) for model, use in rows.items()), key=lambda r: r["fe_tokens"], reverse=True)


def _model_row(model, use):
    return {
        "model": model,
        "model_display": display_name(model),
        "raw_tokens": use.raw,
        "fe_tokens": round(use.fe, 2),
        "cost": round(use.cost, 4),
    }


def _model_breakdown(projects, misc_usage, implied_cap_fe):
    """Per-model usage across tracked projects + Misc, weighted by FE tokens
    (cost-normalized), in points of the weekly cap (sums to the week's cap %, no Unused)."""
    models = {}
    for model, use in misc_usage.items():
        models.setdefault(base_model(model), Usage()).add(use)
    for project in projects:
        for row in project["token_rows"]:
            models.setdefault(row["model"], Usage()).add(Usage(row["fe_tokens"], row["cost"], row["raw_tokens"]))
    rows = [
        {**_model_row(model, use), "usage_pct": percent(use.fe, implied_cap_fe)}
        for model, use in models.items()
        if use.fe > 0
    ]
    return sorted(rows, key=lambda r: r["fe_tokens"], reverse=True)


def _shade(effort):
    return EFFORT_ORDER.index(effort) if effort in EFFORT_ORDER else DEFAULT_SHADE


def _model_effort_breakdown(counts, implied_cap_fe):
    """Per (family, effort) breakdown for the "Usage by model" pie. Versions of one
    family (e.g. Fable 5 / 5.1) merge, since they share a color. In points of the weekly cap."""
    groups, names = {}, {}
    for (model, effort), model_counts in counts.items():
        use = priced(model_counts, model)
        if use.fe > 0:
            group = family_for(model), effort
            groups.setdefault(group, Usage()).add(use)
            names.setdefault(group, set()).add(display_name(model))
    return [
        {
            "family": family,
            "effort": effort or "default",
            "label": f"{family} · {effort or 'default'}",
            "models": sorted(names[family, effort]),
            "color": FAMILY_COLORS[family][_shade(effort)],
            "fe_tokens": round(use.fe, 2),
            "cost": round(use.cost, 4),
            "usage_pct": percent(use.fe, implied_cap_fe),
        }
        for (family, effort), use in sorted(
            groups.items(), key=lambda item: (FAMILY_ORDER.index(item[0][0]), _shade(item[0][1]))
        )
    ]


def _by_person(sessions, order, implied_cap_fe, color_of):
    """[{person, fe_tokens, cost, sessions, weekly_pct, color}] for a group of sessions,
    sorted by fe desc. `color_of(person)` picks the swatch."""
    usage, session_count = {}, {}
    for session in sessions:
        who = session["person"]
        for use in usage_by_model([session]).values():
            usage.setdefault(who, Usage()).add(use)
        session_count[who] = session_count.get(who, 0) + 1
    rows = [
        {
            "person": who,
            "fe_tokens": round(use.fe, 2),
            "cost": round(use.cost, 4),
            "sessions": session_count[who],
            "weekly_pct": percent(use.fe, implied_cap_fe),
            "color": color_of(who),
        }
        for who, use in usage.items()
        if use.fe > 0
    ]
    return sorted(rows, key=lambda r: (-r["fe_tokens"], order.index(r["person"])))


def _split_projects(projects, order, implied_cap_fe, colormap):
    """Give every project its `people`, its `accent` and the person who leads it."""
    for project in projects:
        project["people"] = _by_person(project["sessions"].values(), order, implied_cap_fe, lambda who: None)
    colors = assign_colors(projects, order, colormap)
    for project in projects:
        for row in project["people"]:
            row["color"] = colors[project["name"], row["person"]]
        lead = project["people"][0]["person"] if project["people"] else order[0]
        project["accent"] = colors[project["name"], lead]
        project["lead_person"] = lead


def _people_rows(sessions, order, implied_cap_fe, contributions):
    """Every person of the pool, most usage first, then those without any."""
    rows = _by_person(sessions, order, implied_cap_fe, lambda who: palette_for(who, order)["main"])
    with_usage = {r["person"] for r in rows}
    for who in order:
        if who not in with_usage:
            nothing = dict.fromkeys(("fe_tokens", "cost", "sessions", "weekly_pct"), 0)
            rows.append({"person": who, **nothing, "color": palette_for(who, order)["main"]})
    for row in rows:
        palette = palette_for(row["person"], order)
        row["palette"] = palette["name"]
        row["accents"] = palette["accents"]
        row["devices"] = [c["device"] for c in contributions if c.get("person", UNKNOWN_PERSON) == row["person"]]
    return rows


def _pie_slices(projects, misc_people, people_rows):
    """The projects pie, one slice per project x person: the person with the most usage first; within a person, their
    projects by usage, then their Misc."""
    several = len(people_rows) > 1
    slices = []
    for person_row in people_rows:
        who = person_row["person"]
        mine = [(p["name"], row) for p in projects for row in p["people"] if row["person"] == who]
        mine.sort(key=lambda named: -named[1]["fe_tokens"])
        mine += [("Misc", row) for row in misc_people if row["person"] == who]
        slices += [
            {
                "project": name,
                "person": who,
                "label": f"{name} · {who}" if several else name,
                "pct": row["weekly_pct"],
                "color": row["color"],
            }
            for name, row in mine
        ]
    return slices


def week_days(token_window_start):
    """The 8 local calendar dates of the week starting at this Sunday 22:00: the opening Sunday
    (22:00-24:00 only), Monday..Saturday, the closing Sunday (00:00-22:00)."""
    ws = datetime.fromisoformat(token_window_start).date()
    return [ws + timedelta(days=i) for i in range(8)]


def session_day_fe(session, opening_sunday, fallback):
    """{day index 0..7: FE tokens} for one session. Index = local calendar day minus the opening
    Sunday: 0 is the opening Sunday's 22:00-midnight sliver, 7 the closing Sunday. Sessions stored
    before per-day data existed count on their start day, else on `fallback` (YYYY-MM-DD)."""
    days = session.get("days") or {(session.get("start") or "")[:10]: counts_by_model([session])}
    fe = {}
    for day, models in days.items():
        try:
            index = (date.fromisoformat(day) - opening_sunday).days
        except ValueError:
            index = (date.fromisoformat(fallback) - opening_sunday).days
        index = min(max(index, 0), 7)
        for model, counts in models.items():
            fe[index] = fe.get(index, 0.0) + priced(counts, model).fe
    return fe


def _first_days(sessions):
    """{device: its earliest session day}, the day that counts for old entries with no start."""
    first = {}
    for session in sessions:
        day = (session.get("start") or "")[:10]
        if day:
            first[session["device"]] = min(day, first.get(session["device"], day))
    return first


def _daily_usage(projects, misc_sessions, pie_slices, implied_cap_fe, token_window_start):
    """The `days` output: 8 entries (opening Sunday, Mon..Sat, closing Sunday), each with one segment per project x
    person (and Misc per person) that used tokens that day, in weekly-cap % (same basis as the pie),
    colored like that pie slice, largest first (pie order on ties)."""
    dates = week_days(token_window_start)
    sessions = [(p["name"], s) for p in projects for s in p["sessions"].values()]
    sessions += [("Misc", s) for s in misc_sessions.values()]
    first_days = _first_days(s for _name, s in sessions)
    fe = {}  # (project, person) -> [fe per day]
    for name, session in sessions:
        row = fe.setdefault((name, session["person"]), [0.0] * len(dates))
        fallback = first_days.get(session["device"], dates[0].isoformat())
        for index, day_fe in session_day_fe(session, dates[0], fallback).items():
            row[index] += day_fe
    days = []
    for i, day in enumerate(dates):
        segments = [
            {"project": s["project"], "person": s["person"], "color": s["color"], "pct": pct}
            for s in pie_slices
            if (pct := percent(fe[s["project"], s["person"]][i], implied_cap_fe)) > 0
        ]
        segments.sort(key=lambda s: -s["pct"])
        days.append(
            {
                "date": day.isoformat(),
                "label": DAY_LABELS[i % 7],
                "segments": segments,
                "total_pct": percent(sum(row[i] for row in fe.values()), implied_cap_fe),
            }
        )
    return days


def _session_rows(sessions, usage, implied_cap_fe):
    rows = []
    for sid, models in usage.items():
        fe = sum(models.values())
        rows.append(
            {
                "id": sid,
                "start": sessions[sid]["start"],
                "prompt": sessions[sid].get("prompt", ""),
                "device": sessions[sid]["device"],
                "person": sessions[sid]["person"],
                "fe_tokens": round(fe, 2),
                "weekly_pct": percent(fe, implied_cap_fe),
            }
        )
    return sorted(rows, key=lambda r: r["start"] or "")


def _assign_features(project_name, wanted, session_ids):
    """{session id: feature}; a session goes to the first feature that names it. A link that matches none is told."""
    assigned = {}
    for feature, refs in wanted.items():
        for ref in refs:
            hits = [sid for sid in session_ids if sid.startswith(ref)]
            if not hits:
                print(f"warning: {project_name} / {feature}: no session matches '{ref}'", file=sys.stderr)
            for sid in hits:
                assigned.setdefault(sid, feature)
    return assigned


def _split(fe_by_name, implied_cap_fe, named):
    """One row per name, largest first, each in points of the weekly cap. `named(name)` starts the row."""
    return [
        {**named(name), "fe_tokens": round(fe, 2), "weekly_pct": percent(fe, implied_cap_fe)}
        for name, fe in sorted(fe_by_name.items(), key=lambda kv: kv[1], reverse=True)
    ]


def _feature_rows(sessions, usage, assigned, order, implied_cap_fe):
    """Per feature (and "Other" for the sessions without one): usage, and its split by model family and person."""
    members = {}
    for sid in usage:
        members.setdefault(assigned.get(sid, "Other"), []).append(sid)
    rows = []
    for feature, sids in members.items():
        families, people = {}, {}
        for sid in sids:
            who = sessions[sid]["person"]
            for model, fe in usage[sid].items():
                families[family_for(model)] = families.get(family_for(model), 0.0) + fe
                people[who] = people.get(who, 0.0) + fe
        fe_total = sum(families.values())
        rows.append(
            {
                "name": feature,
                "fe_tokens": round(fe_total, 2),
                "weekly_pct": percent(fe_total, implied_cap_fe),
                "sessions": len(sids),
                "models": _split(
                    families,
                    implied_cap_fe,
                    lambda f: {"family": f, "color": FAMILY_COLORS[f][EFFORT_ORDER.index("high")]},
                ),
                "people": _split(
                    people, implied_cap_fe, lambda who: {"person": who, "color": palette_for(who, order)["main"]}
                ),
            }
        )
    return sorted(rows, key=lambda f: (f["name"] == "Other", -f["fe_tokens"]))


def _list_sessions(project, wanted, order, implied_cap_fe):
    """Turn the project's sessions into their output rows and, when features are given for it, add `features`."""
    sessions = project["sessions"]
    usage = {}  # session id -> {model: fe}, without what costs nothing
    for sid, session in sessions.items():
        fe = {model: use.fe for model, use in usage_by_model([session]).items() if use.fe > 0}
        if fe:
            usage[sid] = fe
    project["sessions"] = _session_rows(sessions, usage, implied_cap_fe)
    if not wanted:
        return
    assigned = _assign_features(project["name"], wanted, usage)
    unassigned = [row["id"] for row in project["sessions"] if row["id"] not in assigned]
    if unassigned:
        project["unassigned_sessions"] = unassigned
    project["features"] = _feature_rows(sessions, usage, assigned, order, implied_cap_fe)


def _device_rows(contributions, sessions, implied_cap_fe):
    """The page's "Data sources" drawer; each session counts once, toward the device that reported it."""
    rows = []
    for c in contributions:
        mine = [s for s in sessions if s["device"] == c["device"]]
        use = total(use for s in mine for use in usage_by_model([s]).values())
        rows.append(
            {
                "device": c["device"],
                "person": c.get("person", UNKNOWN_PERSON),
                "collected_at": c["collected_at"],
                "sessions": len(mine),
                "fe_tokens": round(use.fe, 2),
                "cost": round(use.cost, 4),
                "weekly_pct": percent(use.fe, implied_cap_fe),
            }
        )
    return rows


def _add_totals(projects):
    for project in projects:
        usage = usage_by_model(project["sessions"].values())
        whole = total(usage.values())
        project["token_rows"] = _token_rows(usage)
        project["fe_total"] = round(whole.fe, 2)
        project["cost_total"] = round(whole.cost, 4)


def report(contributions, order, features, colormap, args):
    """The JSON that gather_data.py prints. `order` is the people in palette order; new accents go into `colormap`."""
    projects = merge_projects(contributions)
    misc_sessions = merge_misc_sessions(contributions)
    sessions = [s for p in projects for s in p["sessions"].values()] + list(misc_sessions.values())

    _add_totals(projects)
    misc_usage = usage_by_model(misc_sessions.values())
    misc = total(misc_usage.values())
    counts = counts_by(sessions, lambda model, effort: (model, effort or None))

    combined_fe = sum(p["fe_total"] for p in projects) + misc.fe
    implied_cap_fe = combined_fe / (args.cap_pct / 100) if args.cap_pct else combined_fe
    for project in projects:
        project["weekly_pct"] = percent(project["fe_total"], implied_cap_fe)
    projects.sort(key=lambda p: p["weekly_pct"], reverse=True)

    _split_projects(projects, order, implied_cap_fe, colormap)
    misc_people = _by_person(misc_sessions.values(), order, implied_cap_fe, lambda who: palette_for(who, order)["misc"])
    people_rows = _people_rows(sessions, order, implied_cap_fe, contributions)
    pie_slices = _pie_slices(projects, misc_people, people_rows)
    days = _daily_usage(projects, misc_sessions, pie_slices, implied_cap_fe, args.token_window_start)

    for project in projects:
        _list_sessions(project, features.get(project["name"]), order, implied_cap_fe)
        project["commits"] = [commit["subject"] for commit in project["commits"]]

    return {
        "window_start": args.window_start,
        "window_end": args.window_end,
        "token_window_start": args.token_window_start,
        "token_window_end": args.token_window_end,
        "cap_pct": args.cap_pct,
        "plan_cost": args.plan_cost,
        "people": people_rows,
        "pie_slices": pie_slices,
        "days": days,
        "devices": _device_rows(contributions, sessions, implied_cap_fe),
        "implied_cap_fe": round(implied_cap_fe, 2),
        "combined_cost": round(sum(p["cost_total"] for p in projects) + misc.cost, 4),
        "projects": projects,
        "misc": {
            "fe_total": round(misc.fe, 2),
            "cost_total": round(misc.cost, 4),
            "weekly_pct": percent(misc.fe, implied_cap_fe),
            "people": misc_people,
        },
        "unused_pct": round(max(0, 100 - args.cap_pct), 2),
        "model_breakdown": _model_breakdown(projects, misc_usage, implied_cap_fe),
        "model_effort_breakdown": _model_effort_breakdown(counts, implied_cap_fe),
        "unpriced_models": sorted({model for model, _effort in counts if model not in PRICING}),
    }
