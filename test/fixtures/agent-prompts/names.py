"""names.py <repo>   what the agent files name is there, for test/agents.bats, in one process where the shell took sixty.

Each of the eight agent files opens with a frontmatter that names it, and every repo file, installed script, `.sh` name,
run-agent option, MCP tool and agent they name exists. Prints `ok <n> names`, or what is missing, a line each.
"""

import os
import re
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
AGENTS = "planner worker evaluator researcher plan-checker report-checker report-writer helper".split()
TEXTS = {name: (REPO / f"agents/{name}.md").read_text(encoding="utf-8") for name in AGENTS}
EVERY = "\n".join(TEXTS.values())
SERVERS = [REPO / f"{folder}/server.py" for folder in ("skills/run-agent/mcp", "planner-mcp", "helper-mcp")]
count = 0
missing = []


def named(pattern: str) -> list[str]:
    return sorted(re.findall(pattern, EVERY))


def once(pattern: str) -> list[str]:
    return sorted(set(named(pattern)))


def check(there: bool, what: str) -> None:
    global count
    count += 1
    if not there:
        missing.append(what)


def runs(path: str) -> bool:
    return os.access(REPO / path, os.X_OK)


def field(text: str, key: str) -> str:
    """the value of a one-line key in the frontmatter that opens the file"""
    front = re.match(r"---\n(.*?)^---$", text, re.S | re.M)
    found = re.search(rf"^{key}: (.*)$", front[1], re.M) if front else None
    return found[1] if found else ""


for name, text in TEXTS.items():
    if field(text, "name") != name or not field(text, "description"):
        missing.append(f"frontmatter:{name}")

# claude-config.json is written by the installer; wiki/ is a separate clone
paths = [path.rstrip(".") for path in named(r"\$(?:CFG|REPO)/([A-Za-z0-9_./-]+)")]
paths = [path for path in paths if path != "claude-config.json" and not path.startswith("wiki/")]
paths += named(r"`((?:docs|skills|agents|local-tools|helper-mcp)/[A-Za-z0-9_./-]+\.(?:md|sh|py|mjs|jsonl?))")
for path in paths:
    check((REPO / path).exists(), path)
for path in once(r"~/\.claude/(skills/[A-Za-z0-9_./-]+\.(?:sh|py|mjs))"):
    check(runs(path), path)
for script in once(r"[A-Za-z0-9_-]+\.sh"):  # every script ships for macOS and for WSL
    shared = ("skills/run-agent/scripts", "skills/autopilot/scripts", "local-tools/common")
    both = all(runs(f"local-tools/{system}/{script}") for system in ("macos", "wsl"))
    check(both or any(runs(f"{folder}/{script}") for folder in shared), script)

script = (REPO / "skills/run-agent/scripts/run-agent.sh").read_text(encoding="utf-8")
main = re.search(r"^main\(\) \{$.*?^\}$", script, re.S | re.M)[0]
options = {option for line in re.findall(r"^ *(--[a-z| -]+)\)", main, re.M) for option in re.split(r"[| ]+", line)}
for option in once(r"run-agent\.sh (--[a-z-]+)"):
    check(option in options, f"run-agent.sh:{option}")

tools = set()
for server in SERVERS:
    for given, function in re.findall(
        r"^ *@mcp\.tool(.*)\n(?:async )?def ([a-z_]+)", server.read_text(encoding="utf-8"), re.M
    ):
        tools |= {function, *re.findall(r'name="([a-z_]+)"', given)}
for tool in once(r"mcp__(?:run-agent|helper-wiki|research-catalog)__([a-z_]+)"):
    check(tool in tools, tool)

agents = set(named(r"--agent ([a-z][a-z-]+)"))
for listed in re.findall(r"^tools:.*Agent\(([^)]*)\)", EVERY, re.M):
    agents |= set(listed.replace(" ", "").split(","))
for agent in sorted(agents):
    check((REPO / f"agents/{agent}.md").is_file(), f"agent:{agent}")
for name, text in TEXTS.items():  # one told to start agents has the tool for it
    if re.search(r"(Agent tool starts|those Agent calls|with the Agent tool)", text):
        check(bool(re.search(r"(^|,)Agent(,|\(|$)", field(text, "tools").replace(" ", ""))), f"no-Agent-tool:{name}")

if count < 40:
    missing.append(f"only {count} names found: a pattern above no longer matches")
print("\n".join(missing) or f"ok {count} names")
