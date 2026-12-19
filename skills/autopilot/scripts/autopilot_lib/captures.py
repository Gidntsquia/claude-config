"""Pictures of a screen, taken by phone-shot.sh."""

import glob
import os
import re
import shlex
import struct
import subprocess

from .settings import LOCAL_TOOLS
from .wording import natural

NO_TOOL = "phone-shot.sh is not installed"


def phone_shot():
    """the path of phone-shot.sh; '' when it is not installed"""
    installed = os.path.join(os.path.expanduser("~"), ".claude", "local-tools", "phone-shot.sh")
    for path in (os.environ.get("AUTOPILOT_PHONE_SHOT"), installed, os.path.join(LOCAL_TOOLS, "phone-shot.sh")):
        if path and os.path.isfile(path):
            return path
    return ""


def capture(tool, base, screen, cwd):
    """(the pictures of `<kind> <source>` as <base>*.png, '' or what the tool said when it failed); earlier pictures
    of that name go first"""
    for old in pictures(base):
        os.remove(old)
    kind, source = screen.split(" ", 1)
    done = subprocess.run(
        [tool, base, kind, *shlex.split(source)], cwd=cwd, capture_output=True, text=True, check=False
    )
    taken = pictures(base)
    failed = done.returncode != 0 or not taken
    return taken, ((done.stdout + done.stderr).strip() or "no picture") if failed else ""


def pictures(base):
    """phone-shot.sh's pictures for the output name `base`, in order: <base>.png, or <base>-p1.png and so on"""
    of_base = re.compile(re.escape(base) + r"(-p\d+)?\.png")
    return sorted((path for path in glob.glob(glob.escape(base) + "*.png") if of_base.fullmatch(path)), key=natural)


def png_size(path):
    """a picture's (width, height) in pixels; (0, 0) when it cannot be read"""
    try:
        with open(path, "rb") as file:
            return struct.unpack(">II", file.read(24)[16:24])
    except (OSError, struct.error):
        return 0, 0
