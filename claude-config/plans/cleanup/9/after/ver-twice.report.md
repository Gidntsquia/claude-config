## Panes after the run (window x pane)

| window | pane 1 | pane 2 |
|---|---|---|
| 0:1 | claude 00000001 (~/work/alpha) | vim (was already here) |

## Checks (capture-pane, ~12 s after the last resume)

- FAIL 0:1.1 claude 00000001: 'claude --resume' appears 2 times on the shell screen
    > shell: $ cd '/tmp/rec9/home/work/alpha' && claude --resume 00000001-1111-4000-8000-000000000001 --model x
    > shell: $ cd '/tmp/rec9/home/work/alpha' && claude --resume 00000001-1111-4000-8000-000000000001 --model x
    > ──────── worker ──
    > ❯
    > auto mode on   Sonnet 5.5
    > second

Captures: /tmp/rec9/ver/capture-<pane>.txt (Claude screen) and capture-<pane>-shell.txt (shell screen)
Screenshot: (none taken)

## Not reopened
- none

## Stopped mid-task (say `continue` in that pane)
- none

## Agent or model differs from the transcript
- none
