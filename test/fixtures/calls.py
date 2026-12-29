"""calls.py <script.py> <folder>   several calls of one Python script in this one process, for a test that reads them.

Stdin holds a line a step, its parts apart by tabs:
    <name> <argument>...   the script's `main` with these arguments; what it printed goes to <folder>/step.<name> and its
                           exit status to <folder>/step.<name>.rc, where `saw <name>` (test/helpers/common.bash) reads them
    $ <shell command>      between two calls: a file the next call reads, or a look at what the last one left
    > <file> <line>...     the same for a file that holds these lines, without a shell; >> adds them to it
The script is loaded once: a python start a call was most of such a test's seconds.
"""

import importlib.util
import os
import subprocess
import sys
from pathlib import Path


def call(module, arguments: list[str], out: Path) -> int:
    """One run of the script's main, with its output (and that of what it starts) in the file."""
    sys.stdout.flush()
    sys.stderr.flush()
    kept = os.dup(1), os.dup(2)
    with out.open("wb") as file:
        os.dup2(file.fileno(), 1)
        os.dup2(file.fileno(), 2)
        sys.argv = [module.__file__, *arguments]
        try:
            status = module.main()
        except SystemExit as stop:
            status = stop.code if isinstance(stop.code, int) else int(bool(stop.code))
        finally:
            sys.stdout.flush()
            sys.stderr.flush()
            os.dup2(kept[0], 1)
            os.dup2(kept[1], 2)
            os.close(kept[0])
            os.close(kept[1])
    return int(status or 0)


def main() -> None:
    script, folder = Path(sys.argv[1]), Path(sys.argv[2])
    sys.path.insert(0, str(script.parent))
    spec = importlib.util.spec_from_file_location("called_script", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for line in sys.stdin.read().splitlines():
        words = line.split("\t")
        if words[0] == "$":
            subprocess.run(words[1], shell=True, check=True)
        elif words[0] in (">", ">>"):
            with open(words[1], "w" if words[0] == ">" else "a", encoding="utf-8", newline="\n") as file:
                file.write("".join(f"{text}\n" for text in words[2:]))
        elif line.strip():
            status = call(module, [word for word in words[1:] if word], folder / f"step.{words[0]}")
            (folder / f"step.{words[0]}.rc").write_text(f"{status}\n", encoding="utf-8")


if __name__ == "__main__":
    main()
