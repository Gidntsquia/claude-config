#!/usr/bin/env -S uv run --script --quiet
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""PreToolUse guard for the assistant agent (frontmatter `hooks:`): the rules that hold whatever the agent decides.

The hook's JSON comes on stdin. Exit 2 blocks the call, with the reason on stderr for the agent to relay; exit 0
allows it. `confirmed=True` is the agent's word that the user said yes to the question, or gave a standing order.
ASSISTANT_GUARD_LOG=<path> gets one line per decision.
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.realpath(__file__))  # the real file, also when run through a link
# SERVER and load_server keep their names: the assistant project's own check of this guard reads both
SERVER = os.path.join(HERE, "..", "mcp", "server.py")

TMUX_READS = set("display-message display capture-pane capturep ls lsp lsw lsc lsb lsk lscm".split())
TMUX_OPTIONS_WITH_VALUE = {"-L", "-S", "-f", "-T", "-c"}
TYPES_TEXT = "send-keys send send-prefix paste-buffer pasteb set-buffer setb load-buffer loadb"
STARTS_PANES = "new-window neww split-window splitw new-session new respawn-pane respawnp respawn-window respawnw"
MOVES_PANES = (
    "kill-pane killp kill-window killw kill-session kill-server move-pane movep join-pane joinp break-pane breakp "
    "swap-pane swapp swap-window swapw move-window movew select-layout selectl resize-pane resizep link-window linkw "
    "unlink-window unlinkw rename-window renamew rename-session rename"
)
TOOL_INSTEAD = {
    **dict.fromkeys(TYPES_TEXT.split(), "assistant_send types into a pane and reads back that the text arrived"),
    **dict.fromkeys(STARTS_PANES.split(), "assistant_launch starts an agent in an empty shell"),
    **dict.fromkeys(
        MOVES_PANES.split(), "assistant_layout closes, moves, swaps and retiles panes and reports each step"
    ),
}
ANY_TOOL = "assistant_panes reads every pane; assistant_send, assistant_launch and assistant_layout change them"
# tmux where a command starts: the start of the line, after a separator, an opening quote of `bash -c`, or a wrapper word
TMUX_AT = re.compile(
    r"""(?:^|[;&|(){}`\n]|["'])\s*(?:(?:exec|command|sudo|env|nohup|time|xargs(?:\s+-\S+)*)\s+)*(?:[\w/.~$-]*/)?tmux(?=\s|$|["'`;&|)])""",
    re.M,
)
TMUX_CHAIN = re.compile(r"""\\;|';'|";"|\s\\$""")


def load_server():
    """the server's `panes` module, imported only for a call that names a pane: a Bash call is answered without it"""
    sys.path.insert(0, os.path.dirname(os.path.realpath(SERVER)))
    import panes

    return panes


def truthy(value) -> bool:
    return value is True or (isinstance(value, str) and value.lower() in {"true", "1", "yes"})


def bash_denial(call: dict) -> str:
    if truthy(call.get("run_in_background")):
        return (
            "blocked: no background commands and no watch scripts. Nothing runs between the user's messages; a step for "
            "later is booked with assistant_schedule, and the state is read again with assistant_panes on the next order"
        )
    return tmux_denial(str(call.get("command") or ""))


def tmux_denial(command: str) -> str:
    for found in TMUX_AT.finditer(command):
        after = command[found.end() :]
        arguments = re.split(r"(?<!\\)[;&|\n)`]", after, maxsplit=1)[0]
        subcommand = tmux_subcommand(arguments)
        reads = subcommand.startswith("list-") or subcommand in TMUX_READS
        chained = TMUX_CHAIN.search(after[: len(arguments) + 3])
        if reads and not chained:
            continue
        if reads:
            what = "a chained tmux command"
        else:
            what = f"`tmux {subcommand}`" if subcommand else "a bare `tmux`"
        return (
            f"blocked: {what} is not run from the shell. From Bash only tmux list-*, display-message and "
            f"capture-pane are allowed, one per command; use the assistant tool instead: "
            f"{TOOL_INSTEAD.get(subcommand, ANY_TOOL)}"
        )
    return ""


def tmux_subcommand(arguments: str) -> str:
    """the first word that is neither an option of tmux itself nor that option's value"""
    words = iter(word.strip("\"'") for word in arguments.split())
    for word in words:
        if word in TMUX_OPTIONS_WITH_VALUE:
            next(words, None)
        elif not word.startswith("-"):
            return word
    return ""


def launch_denial(call: dict) -> str:
    if truthy(call.get("force")) and not truthy(call.get("confirmed")):
        return (
            "blocked: assistant_launch(force=True) takes an occupied pane and needs confirmed=True, set when the pane is "
            "this project's own done or idle pane and the order starts its next agent, or when the user's order names "
            "what to replace. Without force the launch goes into an empty shell"
        )
    return ""


def send_denial(call: dict) -> str:
    panes = load_server()
    import tmux
    from pane_lookup import one_pane

    if not tmux.in_tmux():
        return ""
    everyone = panes.list_panes()
    targets = call.get("pane_ids", [])
    if isinstance(targets, str):
        targets = re.split(r"[\s,]+", targets.strip(" ,"))
    for target in targets:
        pane = one_pane(everyone, str(target), tmux.my_session())
        if pane is None:
            continue  # the tool refuses it, with the ids that exist
        name = panes.mention(pane)
        if pane["state"] == "pet":
            return (
                f"blocked: {name} is the {pane.get('pet') or 'terminal'} pet; pets take no text "
                "(close its window instead if that is the order)"
            )
        if pane["id"] == tmux.self_pane() and not truthy(call.get("self")):
            return f"blocked: {name} is my own pane; typing into it needs self=True and an order that names it"
        if call.get("answer") and pane.get("judgement"):
            return (
                f"blocked: {name} is on a judgement call ({pane.get('question')!r}, options {pane.get('options')}); "
                "quote it to the user instead of answering"
            )
    return ""


def layout_denial(call: dict) -> str:
    panes = load_server()
    import tmux
    from pane_lookup import one_pane

    if not tmux.in_tmux():
        return ""
    target = str(call.get("target") or "")
    session = str(call.get("session") or "") or tmux.my_session()
    pane = one_pane(panes.list_panes(), target, session) if target else None
    name = panes.mention(pane) if pane else ""
    if pane and call.get("action") == "close":
        if pane["state"] == "pet":
            pet = pane.get("pet")
            return (
                f"blocked: {name} is the {pet or 'terminal'} pet; close its window (`close the {pet} window`) to end "
                "it with the window"
            )
        if pane["id"] == tmux.self_pane() and not (truthy(call.get("self")) or truthy(call.get("include_self"))):
            return (
                f"blocked: {name} is my own pane; it closes only when the order names me and you answered yes to "
                "`this closes me too` (then self=True)"
            )
    busy = pane is None or pane["state"] in {"running", "waiting", "trust"}
    if busy and truthy(call.get("force")) and not truthy(call.get("confirmed")):
        what = name or (f"window {target}" if target else "the retile")
        return (
            f"blocked: force=True on {what} needs confirmed=True, set after the user said yes to an AskUserQuestion "
            "naming the pane, or gave a standing order such as 'stop asking before restarts'"
        )
    return ""


RULES = {
    "Bash": bash_denial,
    "mcp__assistant__assistant_launch": launch_denial,
    "mcp__assistant__assistant_send": send_denial,
    "mcp__assistant__assistant_layout": layout_denial,
}


def log_decision(line: str) -> None:
    path = os.environ.get("ASSISTANT_GUARD_LOG")
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def main() -> int:
    call = json.load(sys.stdin)
    tool = call.get("tool_name", "")
    if tool not in RULES:
        return 0
    arguments = call.get("tool_input") or {}
    denial = RULES[tool](arguments)
    if denial:
        log_decision(f"BLOCK {denial}")
        print(denial, file=sys.stderr)
        return 2
    log_decision(f"allow {tool.removeprefix('mcp__assistant__assistant_')} {json.dumps(arguments)[:200]}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001 - a guard that fails must block: exit 1 would let the call through
        print(
            f"blocked: the assistant's guard failed before it could check this call ({type(e).__name__}: {e})",
            file=sys.stderr,
        )
        sys.exit(2)
