# weekly-roundup pooling test

Two Docker containers (`machine-a`, `machine-b`) with fake git repos and fake Claude sessions each run
`/weekly-roundup` for the current week against a throwaway Roundup Archive; `check.py` verifies the pooled data.

Prerequisites: WSL2 with sudo or `wsl.exe -u root`, a token of `claude setup-token` (WSL: in
`~/.config/claude-config/oauth-token`, mode 600; Mac: the Keychain item `claude-config-rehearsal`), Windows Firefox.
`setup_docker.sh` installs Docker Engine (`docker.io`) if missing. Without the token `run.sh` stops and says how to make it.

This machine's own login is never copied into a container: a copied login logs the machine out. A session
with the token could publish an artifact on 2026-12-23. The docs say publishing needs a `/login` session, so if the
first page is ever refused, `run.sh` asks you to log in once inside each container (two links, two codes), and signs
those logins out and removes them at the end.

Run everything: `skills/weekly-roundup/tests/run.sh`
Headless `claude -p` has no Artifact tool, so `cc.sh` drives interactive `claude` in tmux inside each container
(root needs `IS_SANDBOX=1` for `--dangerously-skip-permissions`). `run.sh --interactive` opens one terminal per
container instead, for driving the scenarios by hand.

Scenarios (each on a fresh archive):
- S1 A (cap 40) then B (cap 55): first run creates the page, second joins it; newest cap (55) wins.
- S2 B (55) then A (40): same pool in the other order; cap is 40.
- S4 A (cap 40), then A again (no cap): same machine rerun must equal one run: one device, one card per project, one Things-fixed text each, week listed once in the archive, second-run log says "replaced this machine's earlier data".
- S3 A, B, then A again with no cap: the rerun replaces A's data, no duplicates; cap stays 55.

Each run also names who the usage belongs to with a different fuzzy spelling (A: "Jet" / "jett" / "jet Lee",
B: "Jaxson" / "jax"), so the checks prove they pool into one "Jet" and one "Jaxon".
Checks (`check.py`, nonzero exit on FAIL): devices, person per machine and pool people, per-project
device/commits/FE tokens, per-machine Misc, per-machine totals, cap, windows, S1==S2==S3 pools. Expected numbers:
`expected.json` (from `make_fixtures.py`).
Output: `out/` (gitignored): logs per run and `week.html` per scenario. S3's page opens in Firefox.

Cost: each scenario is 3-4 full claude runs (about 11 interactive runs in all) on this account. Throwaway artifacts are
listed at the end; delete them yourself. The real archive and host `state.json` are never touched.
