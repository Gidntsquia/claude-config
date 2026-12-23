# Fewer login prompts

Do option 1 first: it is free, and it fixes the likeliest cause of a daily prompt. `scripts/login-check.sh` tells you
which cause your machine has.

A login lasts about 28 days and using Claude does not extend it. One prompt a month on each machine is normal. A
prompt every day is not.

## The options, best first

| | Option | What it does | What it costs | When to choose it |
| --- | --- | --- | --- | --- |
| 1 | Update Claude Code to 2.1.354 or later and restart every open session | Older versions fail every prompt once the sign-in has expired, if a leftover `~/.claude/.oauth_refresh.lock` folder has a file in it | Nothing. You still log in about every 28 days | Always, first |
| 2 | Never copy a saved login to another machine or container | Two copies of one login get each other logged out. This repo's container test did that and now uses a token of its own | One `claude setup-token` a year | Always |
| 3 | Give unattended runs (`claude -p`) a token of their own | They no longer share the login your open sessions use | A year-long secret to keep safe, and a change in each script that starts them | Daily prompts go on for a week after 1 and 2 |
| 4 | Use the one-year token for every session | One browser sign-in a year | No Remote Control and no claude.ai connectors. Publishing artifacts may stop: the docs ask for a `/login` session, though it worked in a test on 2026-12-23. A year-long secret on disk | You use none of those and still get prompts |
| 5 | Use an API key | There is no login that ends | Every use is billed on top of your subscription, and artifacts cannot be published | You have no subscription |
| 6 | Keep fewer sessions open at once | Fewer sessions try to renew the login at the same moment | You work with fewer panes | The check finds no cause and the prompts come while many sessions run |

Never put a token or key in `settings.json`: this repo is public and that file is part of it.

## On the Windows PC (WSL)

1. At the next prompt, before you log in, run this in a WSL terminal, in your clone of this repo:
   `scripts/login-check.sh`. The last line names the cause and the fix.
2. Close every Claude session, then run `claude update`. `claude --version` must say 2.1.354 or later.
3. Run `scripts/login-check.sh --fix`. It moves a leftover lock folder aside. While a `claude` still runs it changes
   nothing and lists what to close.
4. If the last line says `wrong clock`, run `wsl --shutdown` in PowerShell (it closes everything open in WSL), then
   open WSL again.
5. If Claude still asks, run `claude auth login` once.
6. Run `scripts/login-check.sh` once a day for a week. `New login since last check: no` means the login held. A `YES`
   more than once in 28 days means the prompt came back: go on to option 3.

Every run adds a line to `~/.claude/login-check.log`. No token is printed or saved there.

## On the Mac

1. Restart sessions that have been open since before an update: they still run the old version.
2. Run `scripts/login-check.sh`. The Mac keeps its login in the Keychain, and the check reads only the date of that
   item.
3. If the prompts go on, run `claude doctor` and look for `macOS Keychain is not writable`. Unlock the login keychain
   in Keychain Access if it says so.

## Making a token (options 2 to 4)

`claude setup-token` opens the browser and prints a token that lasts a year. Save it where only you can read it:

- Mac: `security add-generic-password -U -s claude-config-rehearsal -a "$USER" -w`, then paste the token when asked.
- WSL: `(umask 077; mkdir -p ~/.config/claude-config; cat > ~/.config/claude-config/oauth-token)`, paste the token,
  press Enter, then Ctrl+D.

The release rehearsal (Mac only) and the weekly-roundup container test read it from there.

Sources: [authentication](https://code.claude.com/docs/en/authentication),
[login problems](https://code.claude.com/docs/en/troubleshoot-install),
[artifacts](https://code.claude.com/docs/en/artifacts),
[changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md).
