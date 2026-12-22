**What exists:** a GitHub workflow, "rerun-mac", that runs after every failed test run. It reruns a Mac job that got no machine and ran no step, up to 4 tries.

**What it did so far (on GitHub):**

| Failed run | What it said |
|---|---|
| Dec 17, 9:20 PM ET | not rerun: no Mac job without a machine |
| Dec 17, 9:36 PM ET | not rerun: no Mac job without a machine |

Both right: those runs failed for real reasons.

**Not yet seen:** a real no-machine Mac job rerun by it. The one such job since (run 50162671696) came before the workflow was on main; the worker reran it by hand and it passed.
