#!/usr/bin/env -S uv run --script --quiet
# /// script
# requires-python = ">=3.12"
# dependencies = ["mcp>=1.2,<2"]
# ///
"""Read-only MCP server (stdio) over the local claude-config wiki clone and agent files.

Declared inline under `mcpServers:` in agents/helper.md, so it loads for the helper agent only.
Tools: wiki_list, wiki_read, wiki_search, agent_read, workflow_status.
Run `helper-mcp/stamp-wiki` after a wiki edit to refresh the `Last synced` stamp in Workflow.md.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

from mcp.server.fastmcp import FastMCP

ROOT = Path(__file__).resolve().parent.parent  # claude-config/
WIKI = ROOT / "wiki"
AGENTS = ROOT / "agents"
AGENT_FILES = {"planner": "planner.md", "worker": "worker.md", "evaluator": "evaluator.md", "USAGE": "USAGE.txt"}
STAMP_RE = re.compile(r"^<!--\s*Last synced:\s*(?P<date>\S+)\s*\|\s*(?P<hashes>.*?)\s*-->\s*$", re.M)

mcp = FastMCP(
    "helper-wiki",
    instructions="Read-only access to the claude-config wiki pages and the planner/worker/evaluator agent files.",
)


def _pages() -> list[Path]:
    return sorted(p for p in WIKI.glob("*.md") if p.is_file())


def _page(name: str) -> Path:
    name = name.strip()
    pages = {p.name: p for p in _pages()}
    for cand in (name, f"{name}.md", name.replace(" ", "-"), f"{name.replace(' ', '-')}.md"):
        if cand in pages:
            return pages[cand]
    raise FileNotFoundError(f"No wiki page '{name}'. Pages: {', '.join(p.stem for p in _pages())}")


def _hash(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:12]


def _git(p: Path, *args: str) -> str:
    """what git prints about one file; raises OSError or subprocess.SubprocessError when git cannot say"""
    command = ["git", "-C", str(p.parent), *args, "--", p.name]
    return subprocess.run(command, check=True, capture_output=True, text=True, timeout=10).stdout.strip()


def _git_state(p: Path) -> dict:
    try:
        return {
            "last_commit": _git(p, "log", "-1", "--format=%cs") or "uncommitted",
            "uncommitted_changes": bool(_git(p, "status", "--porcelain")),
        }
    except (OSError, subprocess.SubprocessError) as e:
        return {"last_commit": "unknown", "uncommitted_changes": False, "git_error": str(e)}


def agent_hashes() -> dict[str, dict]:
    return {
        n: {"file": f"agents/{f}", "hash": _hash(AGENTS / f), **_git_state(AGENTS / f)} for n, f in AGENT_FILES.items()
    }


def read_stamp() -> dict | None:
    wf = WIKI / "Workflow.md"
    if not wf.is_file():
        return None
    m = STAMP_RE.search(wf.read_text(encoding="utf-8"))
    if not m:
        return None
    hashes = {}
    for part in m.group("hashes").split(","):
        if "=" in part:
            k, v = part.strip().split("=", 1)
            hashes[k.strip()] = v.strip()
    return {"date": m.group("date"), "hashes": hashes}


def status() -> dict:
    agents = agent_hashes()
    stamp = read_stamp()
    stamped = stamp["hashes"] if stamp else {}
    differing = [n for n, info in agents.items() if stamped.get(n) != info["hash"]]
    return {
        "stale": bool(differing),
        "wiki_stamp": stamp,
        "agents": agents,
        "differing": differing,
        "summary": _summary(agents, stamp, differing),
    }


def _summary(agents: dict[str, dict], stamp: dict | None, differing: list[str]) -> str:
    if not differing:
        return "Wiki is in step with the agent files."
    changed = [
        f"{n} changed {agents[n]['last_commit']}" + (" (uncommitted edits)" if agents[n]["uncommitted_changes"] else "")
        for n in differing
    ]
    stamped = f"guide stamped {stamp['date']}" if stamp else "Workflow.md has no stamp"
    return f"Guide may be behind the agents: {', '.join(changed)}; {stamped}"


@mcp.tool()
def wiki_list() -> str:
    """List the wiki page titles (files in claude-config/wiki/)."""
    return "\n".join(p.stem for p in _pages()) or "(no pages)"


@mcp.tool()
def wiki_read(page: str) -> str:
    """Read one wiki page in full by title, e.g. 'Getting-Started' or 'Cheat-Sheet'."""
    p = _page(page)
    return f"# file: wiki/{p.name}\n" + p.read_text(encoding="utf-8")


MAX_HITS = 200


@mcp.tool()
def wiki_search(query: str) -> str:
    """Case-insensitive search across all wiki pages. Returns matching lines as 'Page:line: text'."""
    q = query.strip().lower()
    if not q:
        raise ValueError('wiki_search needs a word to look for, e.g. wiki_search(query="evaluator")')
    hits = []
    for p in _pages():
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if q in line.lower():
                hits.append(f"{p.stem}:{i}: {line.strip()}")
    if not hits:
        return f"No lines match '{query}' in the wiki."
    cut = [f"({len(hits) - MAX_HITS} more lines match; search for a longer phrase)"] if len(hits) > MAX_HITS else []
    return "\n".join(hits[:MAX_HITS] + cut)


@mcp.tool()
def agent_read(name: str) -> str:
    """Read an agent file by name: planner, worker, evaluator, or USAGE (agents/USAGE.txt)."""
    key = name.strip()
    key = "USAGE" if key.lower() in ("usage", "usage.txt") else key.lower()
    if key not in AGENT_FILES:
        raise ValueError(f"Unknown agent '{name}'. Choose from: {', '.join(AGENT_FILES)}")
    p = AGENTS / AGENT_FILES[key]
    return f"# file: agents/{p.name}\n" + p.read_text(encoding="utf-8")


@mcp.tool()
def workflow_status() -> str:
    """Staleness check: per agent file its last commit date and content hash, the wiki's 'Last synced' stamp from Workflow.md, and stale: true when any hash differs."""
    return json.dumps(status(), indent=2)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--status":
        print(json.dumps(status(), indent=2))
    else:
        mcp.run()
