#!/usr/bin/env -S uv run --script --quiet
# /// script
# requires-python = ">=3.12"
# dependencies = ["mcp>=1.2,<2"]
# ///
"""The planner's research pick as an MCP server (stdio, server name `research-catalog`), with one tool: `pick`.

Declared inline under `mcpServers:` in agents/planner.md, so it is connected in planner sessions and in no other;
nothing of it is in any other session's context. The tool's description below is the planner's whole knowledge of the
pick, so what comes back, how many lines, in what shape and when to call it are written there and nowhere else.
The work is done by catalog.py beside this file (`build` and `notes` there are command-line steps for people).
"""

from __future__ import annotations

import sys
from pathlib import Path

from mcp.server.fastmcp import FastMCP

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog  # noqa: E402  (catalog.py beside this file; standard library only)

mcp = FastMCP(
    "research-catalog",
    instructions="Picks earlier research files, from every project's plans/research/ "
    "folder, that are likely to help with a request.",
)

PICK_DESCRIPTION = (
    "Pick the earlier research most likely to help with a request. Call it at the start of a planning session with "
    "the user's first message, and once more for each kind of thing the plan builds, because another project may "
    "already hold the answer or the practices for that kind, and a file found here saves the researcher a search. "
    "`request` is the user's first message, word for word; when that message points at a file, add the user's own "
    "words from that file after it. In a call for a kind of thing, `request` is the user's words for it.\n"
    "Returns up to {n} lines, best first, each one research file from a project's plans/research/ folder: its "
    "absolute path, a tab, and a one-line note on the questions the file answers (empty when the file has no note). "
    "A last line in brackets gives the catalog's size, how many of the {calls} picking calls answered, and the "
    "seconds taken, so a short list can be traced to a small catalog or to calls that did not answer. Every path is a file "
    "that exists.\n"
    'When no pick can be made the result is one sentence that opens with "{no_pick}" and gives the reason (the '
    "picking calls did not answer, the config file could not be read, or the catalog is empty); the session goes on "
    "without picks.\n"
    "The catalog is rebuilt on every call, so a file written a minute ago is in it. A call can take up to {limit} "
    "seconds, and it sends the catalog's lines and the request to Anthropic through headless `claude -p` calls."
).format(n=catalog.PICKS, calls=len(catalog.SEEDS), no_pick=catalog.NO_PICK.strip(), limit=catalog.LIMIT_S)


# No return annotation: with `-> str` FastMCP also sends the text as structured output, and Claude Code then shows the
# model `{"result": "..."}` with every tab and line break escaped (seen in a planner run, 2026-12-11). Without it
# the model gets the lines as plain text.
@mcp.tool(description=PICK_DESCRIPTION)
def pick(request: str):
    try:
        return catalog.pick_text(request)[1]
    except Exception as e:  # the planner gets a sentence in every case, so it can pass the reason on and carry on
        return catalog.NO_PICK + catalog.sentence(
            f"the pick stopped on an error it did not expect ({type(e).__name__}: {e})"
        )


if __name__ == "__main__":
    mcp.run()
