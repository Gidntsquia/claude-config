## Panes after the run (window x pane)

| window | pane 1 | pane 2 |
|---|---|---|
| 0:1 | claude 00000001 (~/work/alpha) | vim (was already here) |

## Checks (capture-pane, ~12 s after the last resume)

- PASS 0:1.1 claude 00000001: prompt shown; agent (none); mode auto; model Sonnet 5.5
    > shell: $ cd '/tmp/rec9/home/work/alpha' && claude --resume 00000001-1111-4000-8000-000000000001 --model x
    > ────────
    > ❯
    > auto mode on Sonnet 5.5

Captures: /tmp/rec9/ver/capture-<pane>.txt (Claude screen) and capture-<pane>-shell.txt (shell screen)
Screenshot: (none taken)

## Not reopened
- none

## Stopped mid-task (say `continue` in that pane)
- 00000001 ~/work/alpha

## Agent or model differs from the transcript
- 00000001: no agent in the transcript (/clear-ed session), came back without one
