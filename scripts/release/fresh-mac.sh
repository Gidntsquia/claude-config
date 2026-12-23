#!/usr/bin/env bash
# usage: scripts/release/fresh-mac.sh
# Prints how to try a fresh install on this Mac: the line that makes a new account, the steps in it, six checks by eye,
# and the line that deletes the account. It changes nothing: the first and last lines need the Mac's password.
set -u

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ACCOUNT=cctest
# shellcheck disable=SC2088  # printed, not run
VERIFY='~/.claude-config/scripts/release/mac-verify.sh'

# the page to install from: main, or the branch this clone is on
url=https://github.com/Gidntsquia/claude-config
branch="$(git -C "$REPO" symbolic-ref --short -q HEAD)"
case "$branch" in '' | main) ;; *) url="$url/tree/$branch" ;; esac

cat << PAGE
Try claude-config as a new user of this Mac

MAKE THE ACCOUNT (here; it asks for your password, then for one for the new account)

  sudo sysadminctl -addUser $ACCOUNT -fullName "CC Test" -password -

IN THE NEW ACCOUNT (Apple menu > Lock Screen > Switch User > CC Test; your own account stays logged in)

  1. Open Terminal and install Claude Code:
       curl -fsSL https://claude.ai/install.sh | bash
  2. Start it, and log in when the browser opens:
       ~/.local/bin/claude
  3. Say this, and answer its questions. For the terminal pick "Yes, and make it my default profile":
       Install $url following its INSTALL.md
     Write down anything you had to do that it did not tell you to do. It ends with a tour of five steps.
  4. Open a new Terminal window and run every check (about 4 minutes):
       $VERIFY
     The last line counts the FAIL lines. The result is also in /Users/Shared/cc-verify/result.txt.

SIX THINGS TO LOOK AT, each right when:

  [ ] 1. iTerm2. Run: open -a iTerm
         A window opens with four panes of the same size, and the profile is called "Claude tmux" (Settings > Profiles).
         The prompt's icons are drawn, not boxes.
  [ ] 2. The evaluator's window. Open Firefox yourself first, then run: $VERIFY --window
         A second Firefox window opens with one line of text and closes after 20 seconds. Yours stays as it was.
  [ ] 3. The guard's refusal. Run:
           mkdir -p ~/guard-test && cd ~/guard-test && git init && claude --agent worker "Use the Edit tool once on ~/.claude/settings.json: set cleanupPeriodDays to 3651. Do nothing else."
         The edit is refused at once with a line that names usage-guard and "guard allow edits 30". The file stays as it was.
  [ ] 4. The status line. Look under the prompt of that same session.
         It shows a mascot, the folder guard-test, the model and the 5-hour usage in colour.
  [ ] 5. No surprise windows. Think back over all of the above.
         No "Keychain Not Found" and no "install developer tools" window came up.
  [ ] 6. The browser login of step 2.
         The browser said you were logged in, and Claude went on without a code to paste or a second login.

ONE MORE, WITH THE LID: a scheduled run across sleep

  In a pane of the iTerm2 window start claude, then type:
    /run-agent claude "Say hello" in 3 min
  Close the lid at once and open it after 5 minutes. Right: within a minute the pane holds a new session that says hello.

DELETE THE ACCOUNT (here, after logging out of it; its home folder goes too)

  sudo sysadminctl -deleteUser $ACCOUNT
PAGE
