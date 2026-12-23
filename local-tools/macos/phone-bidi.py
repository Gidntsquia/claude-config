#!/usr/bin/env python3
"""Phone picture of a page on macOS, drawn by the installed Firefox and no other browser, python3 stdlib only.
usage: phone-bidi.py <out-base> <url>
       phone-bidi.py --stop <folder>          ends the Firefox that PHONE_KEEP=<folder> kept

Starts Firefox headless as an instance of its own (no window; the user's Firefox and profile are not touched) and drives it over
WebDriver BiDi: viewport 390x844 css px, devicePixelRatio 2. A page up to one phone screen (844 css px) is <out-base>.png, as
tall as its content; a taller one is cut into <out-base>-p1.png, -p2.png ...: each at most 780x1688, ending between text lines,
table rows and pictures. <out-base>.cuts.json keeps what phone-cuts.js measured. Prints "png <path> WxH" per part, exit 0.
Without a picture: ONE line "phone-shot.sh: no picture: <reason>", exit 1, and no file. The Firefox it started is ended before
it exits.

PHONE_FIREFOX_APP=<Firefox.app>   another Firefox than /Applications/Firefox.app
PHONE_PORT_WAIT=<s>               how long its port may stay silent, 20
PHONE_SETTLE_MS=<ms>              the wait after the page has loaded, 500
PHONE_OVERLAY_SCROLLBARS=0        gives the page classic scroll bars (the test of the 375 px case)
PHONE_WINDOW=1680x640             (phone-shot.sh --desktop) only the top of the page in that window, 1x, one PNG and no cuts
PHONE_KEEP=<folder>               keeps the Firefox for the next run with the same folder, which saves its start"""

import base64
import contextlib
import json
import os
import signal
import struct
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from bidi import Fail
from headless_firefox import HeadlessFirefox, KeptFirefox

WIDTH, SCREEN = map(int, (os.environ.get("PHONE_WINDOW") or "390x844").split("x"))
DESKTOP = WIDTH > 390
SCALE = 1 if DESKTOP else 2
STOP_SIGNALS = (signal.SIGTERM, signal.SIGHUP, signal.SIGINT)
# a Mac set to "always show scroll bars" (a mouse, a CI runner) gives the page 375 css px beside a 15 px bar
HIDE_SCROLL_BAR = f"""if (document.documentElement.clientWidth < {WIDTH}) {{
  const style = document.createElement("style");
  style.textContent = "html{{scrollbar-width:none!important}}";
  document.documentElement.appendChild(style);
}} 0"""


def cuts_script():
    here = os.path.dirname(os.path.realpath(__file__))
    for path in (os.path.join(here, "phone-cuts.js"), os.path.join(here, "..", "common", "phone-cuts.js")):
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as file:
                return file.read()
    raise Fail("phone-cuts.js is not installed (run ./install.sh)")


class PhonePage:
    """a page open in a tab of phone size"""

    def __init__(self, firefox, url):
        self.bidi, self.tab = firefox.bidi, firefox.tab
        self.resize(SCREEN)
        self.bidi.command("browsingContext.navigate", context=self.tab, url=url, wait="complete")
        self.evaluate(HIDE_SCROLL_BAR)
        time.sleep(float(os.environ.get("PHONE_SETTLE_MS") or 500) / 1000)

    def resize(self, height):
        size = {"width": WIDTH, "height": height}
        self.bidi.command("browsingContext.setViewport", context=self.tab, viewport=size, devicePixelRatio=SCALE)

    def evaluate(self, script):
        return self.bidi.command("script.evaluate", target={"context": self.tab}, awaitPromise=False, expression=script)

    def measure(self):
        """(what phone-cuts.js says, the page's height, its parts as (top, bottom))"""
        answer = self.evaluate(cuts_script())
        try:
            measured = json.loads(answer["result"]["value"])
            return measured, measured["height"], [(float(top), float(bottom)) for top, bottom in measured["parts"]]
        except (KeyError, TypeError, ValueError):
            raise Fail("BiDi script.evaluate: the page gave no height") from None

    def picture(self, top, height):
        """the PNG of one stretch of the page: one screen per capture, so none is ever too tall, however long the page"""
        clip = {"type": "box", "x": 0, "y": top, "width": WIDTH, "height": height}
        answer = self.bidi.command("browsingContext.captureScreenshot", context=self.tab, origin="document", clip=clip)
        png = base64.b64decode(answer.get("data") or "")
        width, _ = png_size(png)
        if width != WIDTH * SCALE:
            raise Fail(f"Firefox drew the page {width} px wide, not {WIDTH * SCALE}")
        return png


def png_size(png):
    if png[:8] != b"\x89PNG\r\n\x1a\n":
        raise Fail("BiDi browsingContext.captureScreenshot: the data is not a PNG")
    return struct.unpack(">II", png[16:24])


def take_pictures(page, base):
    """([(path, PNG)] of the page, (path, content) of its cuts.json, None for a desktop window)"""
    if DESKTOP:
        return [(f"{base}.png", page.picture(0, SCREEN))], None
    measured, height, parts = page.measure()
    if len(parts) == 1 and height <= SCREEN:  # short content: no blank tail
        height = max(120, int(height))
        page.resize(height)
        pictures = [(f"{base}.png", page.picture(0, height))]
    else:
        pictures = [
            (f"{base}-p{number}.png", page.picture(top, bottom - top)) for number, (top, bottom) in enumerate(parts, 1)
        ]
    return pictures, (f"{base}.cuts.json", f"{json.dumps(measured)}\n".encode())


def write_all(files):
    """every file under its name, or none of them"""
    scratch = [(f"{path}.tmp-{os.getpid()}", path, content) for path, content in files]
    try:
        for written, _, content in scratch:
            with open(written, "wb") as file:
                file.write(content)
        for written, path, _ in scratch:
            os.replace(written, path)
    finally:
        for written, _, _ in scratch:
            with contextlib.suppress(FileNotFoundError):
                os.remove(written)


def shoot(base, url):
    app = os.environ.get("PHONE_FIREFOX_APP") or "/Applications/Firefox.app"
    if not os.access(os.path.join(app, "Contents", "MacOS", "firefox"), os.X_OK):
        raise Fail(f"{app} is not installed")
    with HeadlessFirefox(app, os.environ.get("PHONE_KEEP") or None) as firefox:
        try:
            firefox.open_tab()
            pictures, cuts = take_pictures(PhonePage(firefox, url), base)
            write_all([*([cuts] if cuts else []), *pictures])
        finally:
            ignore_stop_signals()  # while Firefox is ended
    for path, png in pictures:
        width, height = png_size(png)
        print(f"png {path} {width}x{height}")


def ignore_stop_signals():
    for number in STOP_SIGNALS:
        signal.signal(number, signal.SIG_IGN)


def stop(*_):
    ignore_stop_signals()
    raise KeyboardInterrupt


def main(argv):
    if len(argv) != 2:
        print("usage: phone-bidi.py <out-base> <url> | phone-bidi.py --stop <folder>", file=sys.stderr)
        return 2
    if argv[0] == "--stop":
        kept = KeptFirefox(argv[1])
        kept.end(kept.read())
        kept.release()
        return 0
    for number in STOP_SIGNALS:
        signal.signal(number, stop)
    try:
        shoot(*argv)
    except Fail as why:
        reason = str(why)
    except KeyboardInterrupt:
        reason = "stopped"
    except OSError as error:
        reason = error.strerror or str(error)
    else:
        return 0
    print(f"phone-shot.sh: no picture: {reason}")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
