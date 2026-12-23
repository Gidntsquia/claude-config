"""The work of login-check.sh: the facts about this machine's Claude login, one cause with its fix, one log line.

No token is read: the login's date is the file's or the Keychain item's own, and of `claude auth status` only the
`Sign-in` line is used.
"""

import argparse
import email.utils
import os
import re
import socket
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import NamedTuple, Optional

CONFIG = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
LOCK = CONFIG / ".oauth_refresh.lock"
LOG = Path.home() / ".claude" / "login-check.log"
KEYCHAIN_ITEM = "Claude Code-credentials"
FIXED_IN = (2, 1, 354)  # a file in a leftover lock folder no longer stops the renewal
CLOCK_LIMIT = 60  # seconds
# plain http: a clock that is far off fails every https certificate, and only the Date header is read
TIME_URLS = ("http://www.google.com", "http://www.cloudflare.com")
SHELLS = ("bash", "sh", "node", "bun")  # what `ps` names first when claude is a script
NO_CAUSE = "no cause found: run again at the next prompt, before logging in"


class Lock(NamedTuple):
    exists: bool
    files: int


class SignIn(NamedTuple):
    text: str
    ends: Optional[float]  # epoch seconds


def output_of(*command: str) -> str:
    """What the command printed; "" when it is missing, hangs or prints nothing"""
    try:
        done = subprocess.run(
            command, check=False, capture_output=True, stdin=subprocess.DEVNULL, timeout=30, encoding="utf-8"
        )
    except (OSError, subprocess.TimeoutExpired, UnicodeDecodeError):
        return ""
    return done.stdout


def eastern(epoch: float) -> str:
    return time.strftime("%Y-%m-%d %I:%M %p ET", time.localtime(epoch))


def claude_version() -> Optional[tuple]:
    found = re.match(r"(\d+)\.(\d+)\.(\d+)", output_of("claude", "--version"))
    return tuple(int(part) for part in found.groups()) if found else None


def version_text(version: Optional[tuple]) -> str:
    if version is None:
        return "not found (no `claude` on PATH)"
    against = "older than 2.1.354" if version < FIXED_IN else "2.1.354 or later"
    return f"{'.'.join(map(str, version))} ({against})"


def read_lock() -> Lock:
    if not LOCK.exists():
        return Lock(False, 0)
    return Lock(True, sum(len(files) for _, _, files in os.walk(LOCK)))


def lock_text(lock: Lock) -> str:
    return f"there, holds {lock.files} file{'' if lock.files == 1 else 's'}" if lock.exists else "none"


def login_changed() -> str:
    """When the saved login was last written, by a login or by a renewal"""
    if sys.platform == "darwin":
        # without -w and -g `security` prints the item's attributes only, never the secret
        found = re.search(r'"mdat".*"(\d{14})Z', output_of("security", "find-generic-password", "-s", KEYCHAIN_ITEM))
        if found:
            changed = datetime.strptime(found.group(1), "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
            return f"{eastern(changed.timestamp())} (Keychain)"
    try:
        return f"{eastern((CONFIG / '.credentials.json').stat().st_mtime)} (.credentials.json)"
    except OSError:
        return "no saved login found"


def read_sign_in() -> SignIn:
    """The end of the login from `claude auth status --text`; nothing else of its output is kept"""
    status = output_of("claude", "auth", "status", "--text")
    line = re.search(r"^Sign-in[\w ]*: *([\w ,.:()+-]{1,120})$", status, re.MULTILINE)
    if not line:
        return SignIn("not shown (not logged in, or Claude Code before 2.1.318)", None)
    end = re.search(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(\.\d+)?Z", line.group(1))
    if not end:
        return SignIn(line.group(1), None)
    ends = datetime.strptime(end.group(1), "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc).timestamp()
    return SignIn(eastern(ends), ends)


def clock_offset() -> Optional[int]:
    """Seconds this clock is ahead of internet time (behind: negative), or None when no time could be had"""
    for url in TIME_URLS:
        header = re.search(r"^date: *(.+?)\s*$", output_of("curl", "-sI", "-m", "8", url), re.MULTILINE | re.IGNORECASE)
        there = email.utils.parsedate_tz(header.group(1)) if header else None
        if there:
            return round(time.time() - email.utils.mktime_tz(there))
    return None


def clock_text(offset: Optional[int]) -> str:
    if offset is None:
        return "not checked (no internet time)"
    if abs(offset) <= 2:  # the header has whole seconds and took a moment to arrive
        return "right"
    return f"{abs(offset)} s {'ahead' if offset > 0 else 'behind'}"


def is_claude(words: list) -> bool:
    names = [os.path.basename(word) for word in words[:2]]
    if names[0].lstrip("-") in SHELLS and len(names) > 1:
        return names[1] == "claude" or "claude-code/cli" in words[1]
    return names[0] == "claude"


def running_claudes() -> list:
    """One text per claude process: its pid, terminal and agent. Its other arguments may hold a prompt, so they stay out"""
    found = []
    for line in output_of("ps", "-A", "-o", "pid=,tty=,args=").splitlines():
        pid, tty, *words = line.split()
        if words and is_claude(words):
            agent = re.search(r" --agent[ =]([\w-]+)", line)
            found.append(f"pid {pid} on {tty}{f' (agent {agent.group(1)})' if agent else ''}")
    return found


def last_logged_end() -> Optional[str]:
    """The sign-in end this machine's newest log line gives that has one"""
    try:
        lines = LOG.read_text(encoding="utf-8").splitlines()
    except OSError:
        return None
    for line in reversed(lines):
        fields = line.split(" | ")
        if len(fields) > 1 and fields[1] == socket.gethostname():
            end = re.search(r"sign-in ends (\d{4}-\d\d-\d\d \d\d:\d\d [AP]M ET)", line)
            if end:
                return end.group(1)
    return None


def new_login_text(sign_in: SignIn, before: Optional[str]) -> str:
    """A login keeps its end date for life, so another end date means somebody logged in again"""
    if sign_in.ends is None or before is None:
        return "not known (needs an end date now and in an earlier run)"
    return "no" if sign_in.text == before else f"YES (its end was {before})"


def find_cause(
    version: Optional[tuple], lock: Lock, offset: Optional[int], sign_in: SignIn, before: Optional[str]
) -> str:
    if version and version < FIXED_IN and lock.files:
        return "leftover lock: update, then run with --fix"
    if offset is not None and abs(offset) > CLOCK_LIMIT:
        return "wrong clock: set this machine's time (WSL: run `wsl --shutdown` in Windows, then open it again)"
    ended = None
    if sign_in.ends is not None:
        ended = sign_in.text if sign_in.ends <= time.time() else None
    elif before and time.mktime(time.strptime(before, "%Y-%m-%d %I:%M %p ET")) <= time.time():
        ended = before  # claude no longer gives the date of a login that is over; an earlier run wrote it down
    if ended:
        return f"login ended on {ended}: log in once, lasts about 28 days"
    return NO_CAUSE


def fix_lock() -> Optional[Path]:
    """Moves the lock folder to a dated name beside it"""
    if not LOCK.exists():
        return None
    aside = LOCK.with_name(f"{LOCK.name}.{time.strftime('%Y-%m-%d-%H%M%S')}")
    LOCK.rename(aside)
    return aside


def write_log(fields: list) -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as log:
        log.write(" | ".join(fields) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(prog="login-check.sh", description="Why Claude Code asks to log in again.")
    parser.add_argument("--fix", action="store_true", help="move a leftover refresh lock aside while no claude runs")
    wants_fix = parser.parse_args().fix
    os.environ["TZ"] = "EST5EDT,M3.2.0,M11.1.0"  # US Eastern by rule: a small WSL install may have no zone files
    time.tzset()

    # the lock and the processes first: the `claude` calls below could change both
    lock, claudes, before = read_lock(), running_claudes(), last_logged_end()
    version, changed, offset, sign_in = claude_version(), login_changed(), clock_offset(), read_sign_in()
    cause = find_cause(version, lock, offset, sign_in, before)
    new_login = new_login_text(sign_in, before)

    print(f"Claude Code:           {version_text(version)}")
    print(f"Refresh lock folder:   {lock_text(lock)}")
    print(f"Saved login changed:   {changed}")
    print(f"Sign-in ends:          {sign_in.text}")
    print(f"New login since last check: {new_login}")
    print(f"Clock:                 {clock_text(offset)}")
    print(f"claude processes:      {len(claudes)}")

    failed = False
    if wants_fix and claudes:
        failed = True
        print("--fix changed nothing, because claude is running. Close these, then run it again:")
        print("\n".join(f"  {claude}" for claude in claudes))
    elif wants_fix:
        aside = fix_lock()
        print(f"--fix moved the lock folder to {aside}" if aside else "--fix: there is no lock folder to move")
        if aside and lock.files:
            old = version and version < FIXED_IN
            cause = f"leftover lock: moved aside{'; now run `claude update`' if old else ', log in once if asked'}"

    write_log(
        [
            eastern(time.time()),
            socket.gethostname(),
            f"Claude Code {version_text(version)}",
            f"lock {lock_text(lock)}",
            f"login changed {changed}",
            f"sign-in ends {sign_in.text}",
            f"new login {new_login}",
            f"clock {clock_text(offset)}",
            f"{len(claudes)} claude running",
            cause,
        ]
    )
    print(cause)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
