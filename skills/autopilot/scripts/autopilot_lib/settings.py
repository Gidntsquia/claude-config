"""Where this skill's files are, and the numbers and variables that steer a run."""

import os

SCRIPTS = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
SH = os.path.join(SCRIPTS, "autopilot.sh")
START = "import sys; sys.path[0] = sys.argv.pop(1); import autopilot; autopilot.main()"  # as autopilot.sh does
RUN_AGENT = os.path.join(SCRIPTS, "..", "..", "run-agent", "scripts")
LOCAL_TOOLS = os.path.join(SCRIPTS, "..", "..", "..", "local-tools", "common")

POLL = float(os.environ.get("AUTOPILOT_POLL", "5"))
WAIT = POLL / 5  # the fixed waits are written for the default poll and shrink with it (tests set 0.1)
CHECK_TIMEOUT = 1800
SESSION_USD = 6.0
ROUNDS_CAP = 3

SHORT_MAX = 60
TITLE_WORDS = 8
WHAT_WORDS = 25
