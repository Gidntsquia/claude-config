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
import catalog

mcp = FastMCP(
    "research-catalog",
    instructions="Lists the earlier research files of every project's plans/research/ folder, with a note on each.",
)

PICK_DESCRIPTION = (
    "List the earlier research of every project, so that a question already answered is not researched again. Call it "
    "once, at the start of a planning session: the answer covers the whole session, because it holds the files for "
    "every part of the plan. `request` is the user's first message, word for word; when that message points at a file, "
    "add the user's own words from that file after it.\n"
    "Returns one line per research file from a project's plans/research/ folder: its absolute path, a tab, a note on the "
    "questions the file answers, a tab, its date, a tab, and the commit it was written at (`no commit` when the file "
    f"names none). With fewer than {catalog.WHOLE_UNDER} files the lines are all of them, newest first, whether they fit "
    "the request or not, so you choose by the notes. With more, one model call picks the files that fit the request, "
    f"best first: {catalog.PICKS} at most, and none when none fits. A file that a later one replaced is not listed. A note "
    "that ends `Corrected by: <file>, <what changed>` is of a file with a known error: read the named file with it. A "
    "last line in brackets gives how many files of the "
    "catalog are listed, the model calls made and the seconds taken.\n"
    f'When no pick can be made the result is one sentence that opens with "{catalog.NO_PICK.strip()}" and gives the '
    "reason (the config file could not be read, the catalog is empty, or the model call did not answer); the session "
    "goes on without picks.\n"
    "The catalog is rebuilt on every call, so a file written a minute ago is in it. A call takes under a second without "
    f"a model call and up to {catalog.LIMIT_S} seconds with one, which sends the catalog's lines and the request to "
    "Anthropic through headless `claude -p`."
)


# No return annotation: with `-> str` FastMCP also sends the text as structured output, and Claude Code then shows the
# model `{"result": "..."}` with every tab and line break escaped.
@mcp.tool(description=PICK_DESCRIPTION)
def pick(request: str):
    try:
        return catalog.pick_text(request)[1]
    except Exception as e:  # noqa: BLE001 - the planner passes the sentence on and works without picks
        return catalog.NO_PICK + catalog.sentence(
            f"the pick stopped on an error it did not expect ({type(e).__name__}: {e})"
        )


if __name__ == "__main__":
    mcp.run()
