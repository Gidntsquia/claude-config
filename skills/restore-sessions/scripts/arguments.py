"""The command line of plan.py and find_sessions.py."""

import argparse
import sys


class Parser(argparse.ArgumentParser):
    """Its errors are one line under the name of the .sh file that was run."""

    def __init__(self, **options):
        super().__init__(formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False, **options)

    def error(self, message):
        print(f"{self.prog}: {message}", file=sys.stderr)
        sys.exit(2)
