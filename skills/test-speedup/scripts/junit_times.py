#!/usr/bin/env python3
"""One line for every test in the JUnit XML reports Gradle and Maven left under the current folder: seconds, name."""

import sys
import xml.etree.ElementTree as ElementTree
from pathlib import Path

REPORT_FOLDERS = ("test-results", "surefire-reports")


def reports():
    for path in Path().rglob("*.xml"):
        if any(name in folder for name in REPORT_FOLDERS for folder in path.parts):
            yield path


def main():
    for path in reports():
        try:
            tests = ElementTree.parse(path).iter("testcase")
        except ElementTree.ParseError as error:
            print(f"measure.sh: report left out: {path}: {error}", file=sys.stderr)
            continue
        for test in tests:
            print(test.get("time", "0"), test.get("name"), sep="\t")


if __name__ == "__main__":
    main()
