# Shell: practices, tools, proof

The oldest shell the project runs on decides what may be used: macOS ships bash 3.2.

## Rules

From https://google.github.io/styleguide/shellguide.html unless a line says otherwise:

1. Every expansion is quoted; lists are arrays, passed as `"${files[@]}"`.
2. Function variables are `local`, and `local x` stands apart from `x=$(cmd)`, because `local` hides the command's exit code.
3. All functions stand together, and `main "$@"` is the last line.
4. `[[ … ]]` and `(( … ))` in bash; no `eval`; no aliases.
5. A command's result is checked: `cd "$dir" || exit 1`, `if ! mv …; then`.
6. Messages and errors go to stderr.
7. A builtin in place of a process: `${path##*/}` for `basename`.
8. A pipe that does not fit one line has one command a line.
9. Shell is for calling other programs. Work on data or real control flow belongs in a script language (the guide: over 100 lines).
10. A comment at the top says what the script is for; others give a reason.

Not mechanically: rewriting each script over 100 lines when it mostly calls other tools; `set -e` everywhere, which does not stop
where people expect (https://mywiki.wooledge.org/BashFAQ/105); taking out `|| true` where failure is fine, as for a `grep` that may
find nothing (say so beside it if it is not plain).

Not in bash 3.2: associative arrays, `mapfile`, `${x,,}`, `${x@Q}`, `local -n`, `|&`, negative indexes; an empty array under
`set -u` is written `${a[@]+"${a[@]}"}`. https://git.savannah.gnu.org/cgit/bash.git/tree/NEWS

## Tools

| Command | Finds |
|---|---|
| `uvx --from shellcheck-py shellcheck --severity=warning <files>` | unquoted (SC2086, SC2046), masked status (SC2155), `cd` unchecked (SC2164), `a && b \|\| c` (SC2015), unused (SC2034, SC2329), argument never passed (SC2120) |
| `uvx --from shfmt-py shfmt -i 2 -ci -sr -d <files>` | layout; take the indent the project has |
| `npx jscpd --format bash .` | duplicates |

https://www.shellcheck.net/wiki/ . "Unused" is wrong for a function called through a trap or a name built at run time.

## Proof

Comments and layout: in a clean shell that sources both versions, `declare -f` prints the same functions; for a script without
functions compare `shfmt -mn` of both. Behaviour: stdout, stderr and exit code of each command line, with a fixed `PATH`, `HOME`
and `TZ`, and stand-ins for the programs that touch the machine.

## Only a reader finds

`2>/dev/null || true` on a step whose failure leaves the next one working on nothing; the same `grep | sed | awk` in several
places; a file read once for each field; a `sleep` in place of waiting for the thing itself.
