#!/usr/bin/env python3
"""The model and effort an agent gets when a run names none: its agent file's, else settings.json's.

agent_defaults.py model|effort <agent> [<folder>]   prints it; <folder> is the one the run starts in
"""

import json
import os
import sys

DEFAULT_PROMPT_AGENTS = ("worker", "evaluator", "helper")  # started with "." when none is given; also in run-agent.sh
# kind: (the key in settings.json, the value when neither file has one)
SETTINGS = {"model": ("model", "sonnet"), "effort": ("effortLevel", "default")}


def agent_files(agent, folder):
    """The files that may define <agent>, the one claude takes first."""
    places = [os.getcwd(), folder, os.path.expanduser("~")]
    folders = [os.path.join(place, ".claude", "agents") for place in places if place]
    if os.environ.get("RUN_AGENT_AGENTS_DIR"):  # tests: one fixed agents folder
        folders = [os.environ["RUN_AGENT_AGENTS_DIR"]]
    return [os.path.join(place, f"{agent}.md") for place in folders]


def frontmatter(path, key):
    """The value of `<key>:` in the file's frontmatter, or ''; '' too when the file is not there."""
    try:
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
    except OSError:
        return ""
    if not lines or lines[0].strip() != "---":
        return ""
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if line.startswith(f"{key}:"):
            return line[len(key) + 1 :].strip().strip("'\"")
    return ""


def settings_value(key):
    path = os.path.join(os.path.expanduser("~"), ".claude", "settings.json")
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f).get(key, "")
    except FileNotFoundError:
        return ""
    except (OSError, ValueError, AttributeError) as e:
        print(f"{path} not read: {e}", file=sys.stderr)
        return ""


def default_for(kind, agent, folder=""):
    """kind is `model` or `effort`"""
    for path in agent_files(agent, folder):
        value = frontmatter(path, kind)
        if value:
            return value
    key, fallback = SETTINGS[kind]
    return settings_value(key) or fallback


def ignored_note(kind, value, agent, folder=""):
    """effort "extreme" (started on medium): what an `ignored:` line says of a value claude would refuse"""
    return f'{kind} "{value}" (started on {default_for(kind, agent, folder)})'


if __name__ == "__main__":
    print(default_for(*sys.argv[1:]))
