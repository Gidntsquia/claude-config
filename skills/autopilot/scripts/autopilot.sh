#!/usr/bin/env bash
# autopilot.sh: the script under the unattended workflow (director -> orchestrator -> builders, checkers, judge).
# Every subcommand prints one status line. The work is in autopilot.py beside this file (python3, stdlib only).
#   autopilot.sh init [--from <run folder>] | validate | try
#   autopilot.sh start [--builders N] [--session-usd D] [--rounds N]   the director's steps
#   autopilot.sh worktrees | directions [--restart] | launch <k|all> [--restart] | check <k|all> [--restart] | drop <k>
#   autopilot.sh status | wait [--minutes M] | judge [--restart] | round | phase
#   autopilot.sh gallery [--restart] | report [--against <run folder>] | cleanup | evaluator
#                                                                      after the last phase, in that order
#   autopilot.sh merge [--restart]                                     after the user's yes, run by the evaluator
#   autopilot.sh self-check | finish --what "<text>" --start "<command>" | assume "<text>" [--not-done]
#                                                                      run by a builder inside its worktree
# Every subcommand takes --run <id> (not needed when the project has one unfinished run, or inside a run's job).
here="$(readlink -f "${BASH_SOURCE[0]}" 2> /dev/null || python3 -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "${BASH_SOURCE[0]}")"
here="${here%/*}"
py=python3
command -v python3 > /dev/null 2>&1 || py=python
# imported, not run as a file: python keeps the compiled form of a module only, and compiling takes longer than most subcommands.
# Its folder takes the first place in sys.path, which -c gives to the working folder: a project's own json.py stays out.
exec "$py" -c 'import sys; sys.path[0] = sys.argv.pop(1); import autopilot; autopilot.main()' "$here" "$@"
