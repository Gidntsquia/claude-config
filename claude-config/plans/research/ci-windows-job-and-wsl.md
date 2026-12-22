# What the Windows CI job runs, and how WSL is tested

Answers: how the windows-latest GitHub job is implemented, whether it uses WSL or tmux, what it proves, which tests skip there, how the WSL install and WSL tools are tested, what CI never checks about real WSL.

Researched 2026-12-16, 7:19 PM ET, tier repo; committed files read, nothing run.

## The Windows job

- `test (windows-latest)` is one leg of job `test` in `.github/workflows/install.yml` (lines 16-93), default shell `bash` (Git Bash). Added by cb88383, 2026-10-26.
- Steps: checkout with submodules; bats through `npm install -g bats` when the submodule is absent; setup-uv; Claude Code through `irm https://claude.ai/install.ps1 | iex` (`shell: pwsh`, the one non-bash step); `test/run quick` with `MSYS=winsymlinks:nativestrict`, `TEST_JOBS` 6, `TEST_MAX_TEST_S` 15, `TEST_MAX_FILE_S` 180, `TEST_MAX_RUN_S` 30; `test/run --only windows-install`.
- No machine step (`runner.os != 'Windows'`), no tmux, no WSL. `install.yml` is the only workflow and does not hold the word "wsl".

## What it proves

1. `install.sh` on native Git Bash: the 5 `windows-install` tests (copies where links fail, `--check` accepting copies, reruns refreshing unedited copies and keeping edited ones, the user's own files kept).
2. The tools' Windows-safe Python: UTF-8 in place of cp1252, CRLF output, `EST5EDT`, `cygpath -m` and `C:/` paths.
3. `test/run` itself on Git Bash (bash 5.3, npm bats).
4. The status line, agents and skills load there.

`INSTALL.md:29` offers this native install to users; nothing else tests it. `README.md:7` ends "Windows: not run"; `TESTING.md:80` says a pass "leaves out WSL's Windows side".

## What skips there

51 test files carry `# not on Windows:`; 44 are machine tier, never started on Windows. In the quick tier on Windows: 36 tmux and run-agent tests, 25 WSL-tool tests (`as_wsl` skips: "stand-in .exe scripts cannot run on Windows Git Bash") and 35 others skip.

## How WSL is tested

- Install: `scn_oswsl` (`test/helpers/install-scn.bash:241-257`, `test/machine/install-oswsl.bats`) runs `CLAUDE_CONFIG_INSTALL_OS=wsl ./install.sh --no-terminal` in a scratch home on the Linux and macOS machine steps. It never runs the terminal setup; `test/helpers/install-lib.bash:11-17` refuses `--terminal` on real WSL.
- Tools: `test/quick/wsl-tools*.bats` (34 tests) and `test/machine/wsl-tools.bats` (1) run against stand-in `cmd.exe`, `powershell.exe`, `tmux`, `wslpath` and a faked `/proc/version` (`test/helpers/wsl-tools.bash:21-26`), for real only on ubuntu-latest.
- Never checked anywhere, CI or local: OS detection on a real WSL kernel, real `/mnt/c`, real `powershell.exe`, `cmd.exe`, `schtasks.exe` and `wt.exe`, the Windows Terminal profile in real settings, Firefox opened by the openers, game-guard on real Windows processes. Linux tmux is covered by ubuntu-latest.

## A real WSL job on a GitHub Windows machine (not in the current plan)

Researched 2026-12-16, 7:20 PM ET, tier external.

- `windows-latest` (Windows Server 2025 image) has WSL2 enabled with no distribution installed (runner-images `Windows2025-Readme.md`). uutils/coreutils runs a WSL2 workflow there: 81 of its last 100 runs passed, 17 cancelled, 1 failed.
- `Vampire/setup-wsl@v7` (v7.2.0, 2026-10-14): `wsl-version` defaults to 2, offers Ubuntu-24.04, `additional-packages`, and steps run with `shell: wsl-bash {0}`. `$GITHUB_ENV` does not reach WSL steps; `env:` does.
- Setup cost measured on coreutils: 72 to 172 s across 5 runs, so a WSL job is about the current 4–5 min plus 1.5–3 min.
- Work inside WSL's own filesystem: clone or untar the source into `$HOME` in WSL, not the `/mnt/d` checkout, and run as a non-root user (coreutils' pattern). Checkout on Windows writes CRLF unless `.gitattributes` stops it, which this repo's does.
- Projects that support both keep two jobs: native Windows and WSL2 (one project checked, coreutils).
- Unverified: whether `powershell.exe` and `/mnt/c` work from inside WSL on a hosted runner (no source found either way); a throwaway step running `powershell.exe -NoProfile -Command '$PSVersionTable.PSVersion'` under `wsl-bash` would show it.
- Sources: https://github.com/Vampire/setup-wsl ; https://raw.githubusercontent.com/uutils/coreutils/main/.github/workflows/wsl2.yml ; https://github.com/actions/runner-images/blob/main/images/windows/Windows2025-Readme.md

## The two docs disagree

`INSTALL.md:29` says native Windows gets the status line (needs jq); `wiki/Setting-Up-WSL.md:11` says Git Bash "skipped the status line". `test/features.txt:12` says "the status line installed".
