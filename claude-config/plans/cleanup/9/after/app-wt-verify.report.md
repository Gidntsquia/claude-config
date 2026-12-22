## Panes after the run (window x pane)

| window | pane 1 | pane 2 | pane 3 | pane 4 |
|---|---|---|---|---|
| 0:1 | pet: dog | claude 00000012 (~/work/idle) | claude 00000014 (~/work/edge) | claude 00000001 (~/work/alpha) |
| 1:1 | pet: cat | claude 00000002 (~/work/beta) | claude 00000003 (~/work/gamma) | claude 00000004 (~/work/delta) |
| 1:2 | pet: squid | claude 00000005 (~/work/eps) | claude 00000007 (~/work/resumed) | claude 0000000f (~/work/it's) |
| 1:3 | pet: cat | claude 00000016 (~/work/edge3) |

## Checks (capture-pane, ~12 s after the last resume)

- FAIL 0:1.1 pet dog: pane runs sleep
- PASS 0:1.2 claude 00000012: prompt shown; agent worker; mode auto; model Sonnet 5.5
    > shell: $ cd '/tmp/rec9/home/work/idle' && claude --resume 00000012-1111-4000-8000-000000000018 --model claude-sonnet-5-5
    > ──────── worker ──
    > ❯
    > auto mode on   Sonnet 5.5
- PASS 0:1.3 claude 00000014: prompt shown; agent worker; mode auto; model Sonnet 5.5
    > shell: $ cd '/tmp/rec9/home/work/edge' && claude --resume 00000014-1111-4000-8000-000000000020 --model claude-sonnet-5-5
    > ──────── worker ──
    > ❯
    > auto mode on   Sonnet 5.5
- PASS 0:1.4 claude 00000001: prompt shown; agent worker; mode auto; model Sonnet 5.5
    > shell: $ cd '/tmp/rec9/home/work/alpha' && claude --resume 00000001-1111-4000-8000-000000000001 --model claude-sonnet-5-5
    > ──────── worker ──
    > ❯
    > auto mode on   Sonnet 5.5
- FAIL 1:1.1 pet cat: pane runs sleep
- FAIL 1:1.2 claude 00000002: agent: expected my one, shows worker; mode: expected plan, shows auto
    > shell: $ cd '/tmp/rec9/home/work/beta' && claude --resume 00000002-1111-4000-8000-000000000002 --model claude-sonnet-5-5
    > ──────── worker ──
    > ❯
    > auto mode on   Sonnet 5.5
- FAIL 1:1.3 claude 00000003: agent: expected (none), shows worker
    > shell: $ cd '/tmp/rec9/home/work/gamma' && claude --resume 00000003-1111-4000-8000-000000000003 --model claude-sonnet-5-5
    > ──────── worker ──
    > ❯
    > auto mode on   Sonnet 5.5
- FAIL 1:1.4 claude 00000004: model: expected Opus 5, shows Sonnet 5.5
    > shell: $ cd '/tmp/rec9/home/work/delta' && claude --resume 00000004-1111-4000-8000-000000000004 --model claude-opus-5
    > ──────── worker ──
    > ❯
    > auto mode on   Sonnet 5.5
- FAIL 1:2.1 pet squid: pane runs sleep
- PASS 1:2.2 claude 00000005: prompt shown; agent worker; mode auto; model Sonnet 5.5
    > shell: $ cd '/tmp/rec9/home/work/eps' && claude --resume 00000005-1111-4000-8000-000000000005 --model claude-sonnet-5-5
    > ──────── worker ──
    > ❯
    > auto mode on   Sonnet 5.5
- PASS 1:2.3 claude 00000007: prompt shown; agent worker; mode auto; model Sonnet 5.5
    > shell: $ cd '/tmp/rec9/home/work/resumed' && claude --resume 00000007-1111-4000-8000-000000000007 --model claude-sonnet-5-5
    > ──────── worker ──
    > ❯
    > auto mode on   Sonnet 5.5
- PASS 1:2.4 claude 0000000f: prompt shown; agent worker; mode auto; model Sonnet 5.5
    > shell: $ cd '/tmp/rec9/home/work/it'\''s' && claude --resume 0000000f-1111-4000-8000-000000000015 --model claude-sonnet-5-5
    > ──────── worker ──
    > ❯
    > auto mode on   Sonnet 5.5
- FAIL 1:3.1 pet cat: pane runs sleep
- PASS 1:3.2 claude 00000016: prompt shown; agent worker; mode auto; model Sonnet 5.5
    > shell: $ cd '/tmp/rec9/home/work/edge3' && claude --resume 00000016-1111-4000-8000-000000000022 --model claude-sonnet-5-5
    > ──────── worker ──
    > ❯
    > auto mode on   Sonnet 5.5

Captures: /tmp/rec9/app/capture-<pane>.txt (Claude screen) and capture-<pane>-shell.txt (shell screen)
Screenshot: (none taken)
Windows Terminal window "tmux 0 (restored)" (tmux 0): frontmost (attached: yes)
Windows Terminal window "tmux 1 (restored)" (tmux 1): in the taskbar (win.sh could not bring it to front) (attached: yes)
Windows Terminal window "tmux 1:2 (restored)" (tmux 1:2): in the taskbar (win.sh could not bring it to front) (attached: yes)
Windows Terminal window "tmux 1:3 (restored)" (tmux 1:3): in the taskbar (win.sh could not bring it to front) (attached: yes)

## Not reopened
- 0000000e ~/work/gone: cwd no longer exists: /tmp/rec9/home/work/gone
- j ~/work/j: cwd no longer exists: /tmp/rec9/home/work/j
- 00000008 ~/work/headless: headless run (claude -p, entrypoint sdk-cli)
- 00000009 ~/work/restore: a /restore-sessions run
- 0000000a ~/work/empty: empty: no Claude reply in it
- 0000000b ~/work/plans/x: test/temporary folder (plans/ in its path)
- 0000000c ~/work/eval_9: test/temporary folder (eval_9/ in its path)
- 0000000d ~/work/alpha: older session in ~/work/alpha (newest there: 00000001)

## Stopped mid-task (say `continue` in that pane)
- 00000001 ~/work/alpha
- 00000003 ~/work/gamma
- 00000004 ~/work/delta
- 00000005 ~/work/eps

## Agent or model differs from the transcript
- 00000002: agent my one in the transcript, worker now
- 00000003: agent (none) in the transcript, worker now
- 00000004: model Opus 5 in the transcript, Sonnet 5.5 now
- 00000003: no agent in the transcript (/clear-ed session), came back without one
