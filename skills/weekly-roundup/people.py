"""Who did what: the people of a pool, how their names are told apart, and their colors."""

import difflib
import json
import re
from pathlib import Path

# Who did the usage. Every machine's run names a person (--person); each person gets a color
# scheme, assigned in order of first appearance in the pool (first person warm, second cool,
# ...). "accents" color that person's projects; which accent a project gets is kept stable
# across weeks by project_colors.json (see assign_colors). "misc" is that person's Misc gray.
# warm and cool each hold 12 accents from opposite halves of the color wheel (warm: hues
# 305-360 and 0-57, i.e. magentas, pinks, reds, oranges, ambers, yellows, browns; cool: hues
# 100-282, i.e. greens, teals, cyans, blues, indigos, violets), in three lightness tiers so no
# two accents in a list have hue within 15 degrees and lightness within 10%.
PERSON_PALETTES = [
    {
        "name": "warm",
        "main": "#e5484d",
        "misc": "#b9a295",
        "accents": [
            "#e5484d",
            "#f0690f",
            "#dd2c85",
            "#e59a06",
            "#b931ae",
            "#a33114",
            "#d7cd09",
            "#f7806e",
            "#a71b3e",
            "#f8b859",
            "#ea86cc",
            "#844e1f",
            "#6d2655",
            "#f5ee84",
            "#dd9dae",
            "#76651e",
            "#c964b6",
            "#c9bb64",
            "#761e72",
            "#e495e1",
        ],
    },
    {
        "name": "cool",
        "main": "#2f80ed",
        "misc": "#94a3b8",
        "accents": [
            "#2f80ed",
            "#27a566",
            "#8f51d6",
            "#13a2ae",
            "#4e4ed0",
            "#2b822b",
            "#5fc6f2",
            "#13725a",
            "#7b319b",
            "#183795",
            "#81cc5c",
            "#ac97ed",
            "#9dddab",
            "#4cfac9",
            "#39266d",
            "#7e9bfc",
            "#cd8dec",
            "#26ed3d",
            "#26536d",
            "#3e6d26",
        ],
    },
    # Fallbacks for a third / fourth person.
    {
        "name": "berry",
        "main": "#a23bb6",
        "misc": "#ab9bb0",
        "accents": ["#a23bb6", "#e05297", "#6c3fcf", "#c74b7d", "#8d5be0", "#d670b5"],
    },
    {
        "name": "earth",
        "main": "#8b6b2e",
        "misc": "#a8a394",
        "accents": ["#8b6b2e", "#5f7a3b", "#a0522d", "#6b8e7b", "#b08968", "#4e6b4c"],
    },
]
# With only one person in the week's pool there is nothing to tell apart, so projects use the
# whole color wheel instead of one person's scheme (the split schemes above apply from two
# people on). Neutral grays are left out: Misc and Unused use them.
SOLO_PALETTE = {
    "name": "full",
    "main": "#2f80ed",
    "misc": "#9aa3ad",
    "accents": [
        "#e5484d",
        "#2f80ed",
        "#e8710a",
        "#7c5cff",
        "#2e9e6b",
        "#c2185b",
        "#2bb4c9",
        "#b8860b",
        "#a13e85",
        "#43a047",
        "#ff8a65",
        "#6d4c41",
    ],
}

UNKNOWN_PERSON = "Unknown"  # contributions made before --person existed
# the account's people; any fuzzy spelling of these pools into them
KNOWN_PEOPLE = json.loads(Path(__file__).with_name("people_and_folders.json").read_text(encoding="utf-8"))["people"]
FUZZY_MIN = 0.75  # difflib ratio at or above this counts as the same person


def _words(name: str):
    return [w for w in (re.sub(r"[^a-z0-9]", "", w.lower()) for w in (name or "").split()) if w]


def person_score(name: str, known: str) -> float:
    """How well any word of `name` matches `known` (0..1): exact 1.0, prefix either way (2+
    chars) 0.95, else the best difflib ratio. For the known name "Sam": "sam lee" and
    "SAM." give 1.0, "Sa" and "Samuel" 0.95."""
    k = _words(known)[0] if _words(known) else ""
    best = 0.0
    for w in _words(name):
        if w == k:
            return 1.0
        if len(w) >= 2 and (k.startswith(w) or w.startswith(k)):
            best = max(best, 0.95)
        best = max(best, difflib.SequenceMatcher(None, w, k).ratio())
    return best


def canonical_person(name: str, known) -> str:
    """The pool's spelling for this name: the closest known person (pool people, then
    KNOWN_PEOPLE) at or above FUZZY_MIN wins; otherwise the first word, capitalized."""
    words = _words(name)
    if not words:
        return UNKNOWN_PERSON
    cands = list(dict.fromkeys(list(known) + KNOWN_PEOPLE))
    best = max(cands, key=lambda k: person_score(name, k), default=None)
    if best is not None and person_score(name, best) >= FUZZY_MIN:
        return best
    word = re.sub(r"[^\w'-]", "", name.strip().split()[0])
    return word[:1].upper() + word[1:]


def people_order(contributions, stored=()):
    """Canonical people in palette order: the pool's stored order first, then new ones as they
    appear. Each person keeps the same palette for the whole week."""
    order = [p for p in stored if p]
    for c in contributions:
        p = c.get("person", UNKNOWN_PERSON)
        if p not in order:
            order.append(p)
    return order


def palette_for(person, order):
    if len(order) == 1:
        return SOLO_PALETTE
    return PERSON_PALETTES[order.index(person) % len(PERSON_PALETTES)]


def project_key(proj):
    """Stable identity of a project across weeks and machines: its GitHub remote, else its folder name."""
    return proj["remote_url"] or proj["name"]


def _next_accent(accents, used, colormap, prefix):
    """The first accent that is not used this week, else the one the map holds least often (the first one on a tie)."""
    for accent in accents:
        if accent not in used:
            return accent
    stored = [accent for key, accent in colormap.items() if key.startswith(prefix)]
    return min(accents, key=stored.count)


def assign_colors(projects, order, colormap):
    """{(project name, person): accent} for every project x person this week (a project with no
    usage gets its lead, order[0]). The accent comes from `colormap` ("<person>|<project key>",
    or "solo|<project key>" when the pool has one person) when it is there and still in that
    person's palette; otherwise _next_accent picks it and it is written to
    `colormap`. `projects` is in usage order, so bigger new projects pick first."""
    pairs = [(p, who) for p in projects for who in ([row["person"] for row in p["people"]] or order[:1])]
    prefixes = {who: "solo|" if len(order) == 1 else f"{who}|" for who in order}
    accents = {who: palette_for(who, order)["accents"] for who in order}
    used = {who: set() for who in order}
    colors = {}

    def give(project, who, accent):
        colors[project["name"], who] = accent
        used[who].add(accent)

    new = []
    for project, who in pairs:
        stored = colormap.get(prefixes[who] + project_key(project))
        if stored in accents[who]:
            give(project, who, stored)
        else:
            new.append((project, who))
    for project, who in new:
        accent = _next_accent(accents[who], used[who], colormap, prefixes[who])
        give(project, who, accent)
        colormap[prefixes[who] + project_key(project)] = accent
    return colors
