# Installing claude-config

For a Claude session installing this repo on a new machine, started by a message like "Install https://github.com/Gidntsquia/claude-config following its INSTALL.md". Run the steps in order and stop only where it says STOP. Never edit a file in the user's `~/.claude`, shell rc files or terminal settings by hand: `./install.sh` makes every change, leaves the user's own files in place unless a flag says to replace them, and is safe to rerun.

## 1. Check the tools

Claude Code is already running, so `claude` is there. On macOS start with the part below; elsewhere run `command -v git bash python3 || command -v python`. If `git` or `python3` is missing, ask once with AskUserQuestion whether to install it, then run `sudo apt-get install -y git python3` (Ubuntu/WSL) or `winget install Git.Git Python.Python.3.12` (Windows). If the user says no, STOP and tell them which tool is missing.

On every system check `ls ~/.local/bin/uv || command -v uv`. The run-agent and assistant MCP servers start through `uv` and do not start without it; the rest of the install works either way. If it is missing, install it: `curl -LsSf https://astral.sh/uv/install.sh | sh` (uv's own installer, into `~/.local/bin`; it needs no password and no Homebrew).

`tmux` is needed only if the user picks the terminal setup in step 4. Check for it then, and install it after a yes: `sudo apt-get install -y tmux`, or on macOS with Homebrew as below.

### macOS

- **git and python3**: run `xcode-select -p`. Do not trust `command -v git python3`: a new Mac has both names in `/usr/bin` as stand-ins that only open an "install developer tools" window. When it prints a folder, both are there. When it fails, ask once with AskUserQuestion whether to install Apple's Command Line Tools (free, about 5 to 15 minutes), then run `xcode-select --install`, tell the user to click **Install** in the window that opens, and wait until `xcode-select -p` prints a folder. If the user says no, STOP and say that git and python3 are missing.
- **Homebrew** is needed only for a missing `tmux`, Firefox or iTerm2. Look for it with `ls /opt/homebrew/bin/brew /usr/local/bin/brew`, not with `command -v brew`: a new account's shell does not have its folder on PATH. Run it by the path that prints. The same goes for `tmux`: `ls /opt/homebrew/bin/tmux /usr/local/bin/tmux` (`./install.sh` finds it there and puts the folder on PATH).
- **No Homebrew, and one of those three is missing**: it asks for the Mac password, which you cannot type, so the user runs it. Tell them to open Terminal, paste this line, and come back when it says "Installation successful!". Their account must be an administrator.

  ```
  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
  ```

- **`brew install` says a folder is not writable**: another account on this Mac owns Homebrew. The user runs the same `brew install` line in that account; what it installs is there for this one too.
- **Firefox**: check `ls -d /Applications/Firefox.app`. The evaluator shows each item as a page in a separate Firefox that it closes again, and makes its phone pictures with the same Firefox, headless. Without it items open in the default browser and there are no phone pictures (`./install.sh --check` prints `WARN Firefox not installed: items open in the default browser, no phone pictures`). If it is missing, say so in one line and offer `brew install --cask firefox`; the install goes on either way.
- **iTerm2** is needed only for the terminal setup's "Claude tmux" profile: check `ls -d /Applications/iTerm.app` when the user picks it, and offer `brew install --cask iterm2`. Without it `tmux-quad` opens the four panes in any terminal.

## 2. Clone

Clone into `~/.claude-config` unless the user named another folder in their message:

```
git clone https://github.com/Gidntsquia/claude-config ~/.claude-config
```

If the address in the message names a branch (`.../tree/<branch>`), add `--branch <branch>` to that command.

If the folder already holds a clone of this repo, run `git -C ~/.claude-config pull --ff-only` instead. Call the folder `$REPO`; every command below runs in it.

## 3. Look at the machine

- OS: `uname -s`. `Darwin` is macOS. `Linux` with `microsoft` in `/proc/version` and `$WSL_DISTRO_NAME` set is WSL (a Docker container on a WSL PC has the first but not the second). Other `Linux` is plain Linux. `MINGW*` or `MSYS*` is native Windows in Git Bash.
- Read what is in `~/.claude` already: `ls -la ~/.claude ~/.claude/agents ~/.claude/skills` and `~/.claude/settings.json` (note `model` and `statusLine`). Do not change anything.
- If `~/.claude/claude-config.json` exists, this machine was installed before: run `./install.sh` with no flags (it prints "reusing saved choices"), skip to step 6, and ask none of the questions.

On native Windows without WSL, tell the user before the questions: agents, skills, the settings merge, CLAUDE.md and the status line (it needs `jq`) install from Git Bash, but tmux and the terminal setup need WSL (https://github.com/Gidntsquia/claude-config/wiki/Setting-Up-WSL). Leave out the terminal question and pass `--no-terminal`.

## 4. Ask four questions

Ask all four in one AskUserQuestion call. The first option of each is the default and carries "(Recommended)".

1. **Projects folder**: where do your projects live? `~/files` (Recommended), `~/code`, `~/Projects`. "Other" lets them type a path. → `--projects <folder>`
2. **Terminal setup**: open new terminal tabs as tmux with 4 Claude panes in the projects folder, with the starship prompt and a Nerd Font check, through a Windows Terminal (WSL) or iTerm2 (macOS) "Claude tmux" profile? Options: "Yes, and make it my default profile", "Yes, keep my default profile", "No". Put the first option first and mark it Recommended when there is no `~/.tmux.conf` and no custom terminal profile (on WSL the distro's Windows Terminal profile has no `commandline`; on macOS `~/Library/Application Support/iTerm2/DynamicProfiles` is empty or missing); otherwise put "No" first and mark it Recommended. → `--terminal --default-profile`, `--terminal`, or `--no-terminal`. On plain Linux there is no profile, so offer "Yes" (`--terminal`) and "No".
3. **Status line**: Jaxon's squid (Recommended when `settings.json` has no `statusLine`), the plane (Jaxon's squid with a plane mascot and easter eggs), or keep mine (Recommended when they have one). → `--statusline squid|plane|keep`
4. **settings.json**: merge (Recommended: your values stay, the repo adds only keys you don't have, and permission lists are combined), keep mine (no change), or replace (use the repo's file; yours is deleted and no copy is kept). → `--settings merge|keep|replace`

Agents and skills are always installed. If the user picked the terminal setup and `tmux` is missing, install it now (step 1).

## 5. Install

```
./install.sh --projects <folder> <terminal flags> --statusline <choice> --settings <choice>
```

If the user's own agents, skills or commands have the same name as the repo's, theirs stay and it printed each one as `kept yours: <path> (repo's not installed)`. Ask one AskUserQuestion per name (up to four per call):

- **Keep mine, skip Jaxon's** (Recommended): nothing more to do. → `<name>=skip`
- **Keep both**: yours stays; the repo's is added as `<name>-claude-config` (`claude --agent <name>-claude-config`). → `<name>=keep`
- **Use Jaxon's**: yours is deleted and no copy is kept. Say so in the option's description. → `<name>=replace`

If any answer is not the first, rerun the same command with `--agent-clash <name>=<answer>,<name>=<answer>` added. Remember every `<name>=keep` for the tour.

macOS: if it printed `Install the Nerd Font or the prompt shows boxes:`, run the command on the line after it. It puts the font into this account's `~/Library/Fonts`.

If it exits 1 or 2, show the user the last lines it printed and STOP.

If it printed a line starting with `@` for CLAUDE.md, tell the user that their CLAUDE.md was left alone and that adding that one line to it pulls in the repo's rules. Do not add it yourself.

## 6. Check

Run `./install.sh --check`. Every line must be PASS or SKIP and the last line `all checks passed`. On a FAIL, rerun step 5 once; if it still fails, show the FAIL lines and STOP.

## 7. Tour

Run `bash ~/.claude/statusline.sh --preview` (skip it if they kept their status line), then send this text, filling in `<projects>` and adding one line per kept agent (`Your planner stayed; mine is claude --agent planner-claude-config.`). Leave out step 2 if they said no to the terminal setup.

```
Installed. Five steps to get going:

1. Under every Claude prompt you'll see a status line like
   🦑 my-app | main | Opus | 5h 21%: the folder, the git branch, the model
   (each model has its own color), and how much of your 5-hour usage is gone.
   The list above shows the mascots that appear as that number climbs.
2. Open a new terminal tab: it opens tmux with 4 panes in <projects>.
   WSL: run wt.exe. Mac: run open -a iTerm and pick the "Claude tmux" profile.
   Ctrl+B then an arrow key moves between panes.
3. Each project goes through three agents, run from the project's folder:
     claude --agent planner         asks what you want, writes plans/PLAN.md
     claude --agent worker "."      builds it
     claude --agent evaluator "."   runs it and asks you if it works
   Not sure what's next? claude --agent helper walks you through it.
4. The beginner's guide: https://github.com/Gidntsquia/claude-config/wiki/Getting-Started
5. Try this now:
     mkdir <projects>/my-first-app && cd $_ && claude --agent planner

To update later, tell Claude: "update my claude-config following its UPDATING.md".
```
