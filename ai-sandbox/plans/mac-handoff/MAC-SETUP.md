# Mac setup for claude-config and terminal-pet

Read this page before cloning anything: <https://github.com/Gidntsquia/claude-config/blob/mac-handoff/MAC-SETUP.md>

This checklist sets up a Mac to keep working on claude-config and terminal-pet while the PC is off. Everything it uses is on GitHub: both repos, the claude-config wiki, and the `mac-handoff` branch this page lives on, which carries the plans text git ignores.

Run the steps top to bottom in Terminal, all from one folder. Any folder works. The clones land inside it, and that folder becomes your projects folder. A step marked **Mac only** was not run in the rehearsal on the PC.

## Known before you start

- The `mac-handoff` branch is public, like the rest of the repo. It holds plans and research notes with the PC's paths (`/home/jaxon/...`) in them, and no credentials. [LEFT-BEHIND.md](https://github.com/Gidntsquia/claude-config/blob/mac-handoff/LEFT-BEHIND.md) says what stayed on the PC.
- `mac-handoff` shares no history with `main`. Never merge it.
- terminal-pet's build on macOS is untested. It is Rust with no PC paths in its tracked files, and nobody has run `cargo build` or its tests on a Mac.
- The Mac window tools (the evaluator's Firefox pages, phone pictures) pass in CI on `macos-15` and haven't been tried on a real Mac since the December cleanup.
- v1.4.0 of claude-config may still be waiting to be published when you read this. `main` has the release commit either way.

## Tools

### 1. Homebrew packages (Mac only)

```bash
brew install git python tmux gh uv
```

You should see: no `missing:` line from step 4. If `brew` is missing, install it first from <https://brew.sh>.

### 2. Claude Code (Mac only)

```bash
curl -fsSL https://claude.ai/install.sh | bash
claude update
```

You should see: `claude --version` prints `2.1.296` or a higher number.

### 3. Sign in to GitHub and Claude (Mac only)

```bash
gh auth login
gh auth setup-git
git config --global user.name "<your name>"
git config --global user.email "<your email>"
claude
```

You should see: `gh auth status` prints `Logged in to github.com account Gidntsquia`, and `claude` opens after its sign-in page. Type `/exit` to leave it.

### 4. Check the tools

```bash
for t in git python3 tmux gh uv claude; do command -v "$t" >/dev/null || echo "missing: $t"; done; echo "tools checked"
```

You should see: `tools checked`, with no `missing:` line above it.

## Clones

### 5. Clone both projects and the handoff branch

```bash
git clone https://github.com/Gidntsquia/claude-config.git
git clone https://github.com/Gidntsquia/terminal-pet.git
git clone https://github.com/Gidntsquia/claude-config.wiki.git claude-config/wiki
git clone --branch mac-handoff --single-branch https://github.com/Gidntsquia/claude-config.git mac-handoff
ls -d claude-config terminal-pet claude-config/wiki mac-handoff
```

You should see: the four folder names.

### 6. The Slowpoke pet's worktree

```bash
git -C terminal-pet worktree add ../terminal-pet-slowpoke slowpoke
```

You should see: `HEAD is now at 6d536af` and the start of its commit message. If the branch is missing on GitHub the command says so. Skip it then: step 8 still makes the folder for its plans.

## Install

### 7. Install claude-config

```bash
(cd claude-config && ./install.sh --projects "$(dirname "$PWD")" --terminal --default-profile --statusline squid --settings replace && ./install.sh --check | tail -1)
```

You should see: `all checks passed`

These are the choices the PC uses. `--projects` gets the folder you are in. Without iTerm2 the installer skips the "Claude tmux" profile, and `brew install --cask iterm2 font-jetbrains-mono-nerd-font` adds both. Open a new terminal window afterwards so `~/.local/bin` is on your PATH.

## Plans text

### 8. Put the plans text in place

```bash
bash mac-handoff/restore.sh
ls claude-config/plans/PLAN.md terminal-pet/plans | head -3
```

You should see: a line per project such as `claude-config: 517 files into ...`, a `memory: 4 files into ...` line, a last line `restored <n> files, kept 0 of yours`, and then `claude-config/plans/PLAN.md`.

`restore.sh` copies each `<project>/plans` of the branch into the folder of that name beside `mac-handoff/`, and makes the folders of projects you haven't cloned, so the planner's research catalog finds their `plans/research/` notes. `plans/` is git-ignored in both repos, so `git status` stays clean. claude-config's four memory notes go to the folder Claude Code derives from the clone's path.

### 9. PC settings worth copying

The PC's `~/.claude/settings.json` sets `"model": "fable"` where the repo's says `"sonnet"`. Change it in `~/.claude/settings.json` if you want the same. Rerunning `./install.sh` with `--settings replace` writes the repo's values again.

## Working

```bash
cd claude-config && claude --agent planner
```

`claude-config/plans/PLAN.md` is the plan that was current when the PC was switched off, and `ai-sandbox/plans/` holds the plan and notes of this handoff and the v1.4.0 release.

To update an install to a newer release, tell Claude: "Update claude-config following its UPDATING.md".

## Before the trip home

```bash
bash mac-handoff/save.sh
```

You should see: `saved <n> changed files, left out 0`, then `pushed to mac-handoff` or `nothing new to commit`.

It copies the `.md` files under each project's `plans/` back into `mac-handoff/`, commits and pushes the branch. Push your code branches yourself: `git -C claude-config push` and `git -C terminal-pet push`. On the PC, clone the branch the same way as in step 5 into `/home/jaxon/files/mac-handoff` and run `bash mac-handoff/restore.sh`. It keeps every file of the PC's that differs and prints its path, so compare those by hand.
