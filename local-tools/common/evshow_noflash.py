#!/usr/bin/env python3
"""Did a window of this run show before its moment? One line, "no-flash: PASS (...)" or "no-flash: FAIL (...)" with exit 1.
usage: evshow_noflash.py <state folder>

It fails when a sample taken before a window's show has the window on the screen, or when a window was visible for more than
one composed frame (16 ms) before win-app.sh hid it. Files read:
  hidden         win-app.sh --hidden: "<time> hidden: <HWND> <ms when visible> <ms when hidden> <title>"
  launched.txt   "<HWND>|<title>"
  zlog           win.sh zlog: "t HH:MM:SS.fff", then "<HWND>|<topmost>|<cloaked>|<iconic>|<L T W H>|<title>" per window
  history        evshow.sh: "show-start HH:MM:SS.fff", then "shown: <HWND> ..."
A window never shown may not be on the screen before the first show either."""

import re
import sys
from pathlib import Path

ONE_FRAME_MS = 16
TEST_TERMINAL = "evstandin"  # how the titles of the harness's stand-in terminals start: no item of the run


def lines_of(path):
    return path.read_text(encoding="utf-8", errors="replace").splitlines() if path.exists() else []


def seconds(clock):
    hours, minutes, rest = clock.split(":")
    return int(hours) * 3600 + int(minutes) * 60 + float(rest)


def counted_on(time, start):
    """a clock second counted on from the run's first one, so a run that passes midnight stays in order"""
    return start + (time - start + 43200) % 86400 - 43200


def hide_times(lines):
    """{window: (ms when visible, ms when hidden)}"""
    times = {}
    for line in lines:
        match = re.search(r"hidden: (\d+) (\d+) (\d+) ?(.*)$", line)
        if match and not match.group(4).startswith(TEST_TERMINAL):
            times[match.group(1)] = int(match.group(2)), int(match.group(3))
    return times


def launched_windows(lines):
    for line in lines:
        window, bar, title = line.partition("|")
        if bar and not title.startswith(TEST_TERMINAL):
            yield window


def samples(lines):
    """[(time, the window lines of that moment)], the times counted on from the first"""
    found = []
    for line in lines:
        if line.startswith("t "):
            time = seconds(line[2:].strip())
            start = found[0][0] if found else time
            found.append((counted_on(time, start), []))
        elif found:
            found[-1][1].append(line)
    return found


def show_times(history, start):
    """({window: second its show started}, the first of the run's show starts or None)"""
    shows, starts = {}, []
    for line in history:
        started = re.match(r"show-start (\d\d:\d\d:\d\d\.\d+)", line)
        shown = re.match(r"shown: (\d+) ", line)
        if started:
            starts.append(counted_on(seconds(started.group(1)), start))
        elif shown and starts:
            shows[shown.group(1)] = starts[-1]
    return shows, min(starts, default=None)


def on_screen_place(fields):
    """where the window stood, "L T W H", when it could be seen: not cloaked or minimized, wider than a splash, on a monitor"""
    cloaked, iconic, place = fields[2], fields[3], fields[4]
    if not re.fullmatch(r"-?\d+ -?\d+ -?\d+ -?\d+", place):
        return None
    left, _, width, _ = map(int, place.split())
    return place if cloaked == "0" and iconic == "0" and width > 300 and left > -1000 else None


def early_windows(taken, windows, shows, first_show):
    """a sentence for every sample that has one of the run's windows on the screen before its show"""
    for time, lines in taken:
        for line in lines:
            fields = line.split("|")
            if len(fields) < 6 or fields[0] not in windows:
                continue
            show = shows.get(fields[0], first_show)
            place = on_screen_place(fields)
            if place and show is not None and time < show:
                yield (
                    f"{fields[0]} on-screen at {place} before its show (sample t={time:.3f}s, show-start {show:.3f}s)"
                )


def verdict(state):
    """(whether it passed, the line)"""
    hidden = [line for line in lines_of(state / "hidden") if "hidden: " in line]
    if not hidden and not (state / "zlog").exists():
        return False, "no-flash: FAIL (no hidden log and no zlog in this session's state dir)"
    times = hide_times(hidden)
    windows = set(times) | set(launched_windows(lines_of(state / "launched.txt")))
    taken = samples(lines_of(state / "zlog"))
    shows, first_show = show_times(lines_of(state / "history"), taken[0][0] if taken else 0.0)
    early = list(early_windows(taken, windows, shows, first_show))
    slow = [
        f"{window} hide {gone - visible} ms ({visible}->{gone})"
        for window, (visible, gone) in times.items()
        if gone - visible > ONE_FRAME_MS
    ]
    if early or slow:
        return False, f"no-flash: FAIL ({'; '.join(early[:3] + slow[:3])}; {len(taken)} zlog samples)"
    longest = max((gone - visible for visible, gone in times.values()), default=0)
    span = max(time for time, _ in taken) - min(time for time, _ in taken) if taken else 0.0
    return True, (
        f"no-flash: PASS ({len(times)} window(s) hidden before first paint, max exposure {longest} ms, "
        f"{len(taken)} zlog samples over {span:.1f} s, {len(windows)} run window(s) never on-screen before their show)"
    )


def main():
    passed, line = verdict(Path(sys.argv[1] if len(sys.argv) > 1 else "."))
    print(line)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
