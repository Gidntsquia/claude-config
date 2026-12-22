# CI red, Dec 2026: the Linux and Docker jobs

Answers: why the GitHub CI docker job failed (Docker Hub 429), whether the Linux job fails, why the docker job's pass proves nothing, how to fix the pull and the test pattern.

Researched 2026-12-16, 6:51 PM ET, from runs 49929038489 (commit 75f2879) and 49903917873 (commit 7d1a692).

## Which jobs failed

- Run 49929038489 (started 6:12 PM ET Dec 16): `test (ubuntu-latest)` passed in 10m19s (`PASS 264 tests` quick, `PASS 472 tests` machine); `docker` passed in 56 s (`PASS 1 tests`). The run is red from `test (windows-latest)` (failed at `test/run quick`) and `test (macos-latest)` (cancelled).
- Run 49903917873 (started 4:01 PM ET Dec 16): `test (ubuntu-latest)` passed in 11m08s; `docker` failed in 14 s at `test/run docker`; Windows failed at `test/run quick`; macOS failed at `test/run quick` and `test/run machine`.
- `gh run view --log` returned 0 lines for these jobs; `gh api repos/:owner/:repo/actions/jobs/<id>/logs` worked.

## The docker failure: Docker Hub 429

- Log lines, word for word: `FAILED install: docker: every install scenario passes in a fresh ubuntu:24.04 container` and `FAIL 1 of 1`.
- Test: `test/docker/install.bats:14`, `assert_success`, status 1.
- Output: at `Dockerfile:1 >>> FROM ubuntu:24.04`: `ERROR: failed to build: failed to solve: failed to fetch oauth token: unexpected status from POST request to https://auth.docker.io/token: 429 Too Many Requests: too many failed login attempts for username or IP address`.
- Cause: Docker Hub refused the anonymous token request from the runner's shared IP. The pull is `FROM ubuntu:24.04` at `bin/release/docker-image.sh:24`, the build at line 34; the workflow's docker job (`.github/workflows/install.yml:95-107`) does no `docker login`. No defect in the repo, no time limit.
- The same test passed 2 hours later (41 s), so it fails now and then.

## The docker job's pass is hollow

- `bin/release/docker-image.sh:37` runs `bats --tap test/quick/install-*.bats`.
- Commit 04743f2 (2026-12-06) moved the install scenarios to `test/machine/install-*.bats` (16 files). The pattern now matches only `test/quick/install-keychain.bats`, whose tests skip off macOS (`mac_only`, line 11).
- So the container runs no install scenario; the test passes because it only refutes `^not ok` and checks the exit status.
- `docker run` at line 36 has no `--init`, which AGENTS.md says Linux container runs need.

## Ways to fix, ranked

1. Pull the base image from a mirror without Docker Hub's anonymous limit (`mirror.gcr.io/library/ubuntu:24.04` or `public.ecr.aws/ubuntu/ubuntu:24.04`) at `docker-image.sh:24`, plus 2–3 retries of `docker build` at line 34. Needs no secret. No page found confirms the mirror avoids the limit; that rests on how the mirror is generally known to work.
2. `docker/login-action` with a Docker Hub token secret in the docker job. The user has to create the secret.
3. Skip the test on a 429. Makes a network failure read as a pass.

Separately: line 37's pattern becomes `test/machine/install-*.bats`, `docker run` gets `--init`, and the test asserts that a nonzero number of scenarios ran. The job gets slower and may show failures the empty run has hidden since Dec 6.

Sources: `bin/release/docker-image.sh`; https://github.com/orgs/community/discussions/130794; https://forums.docker.com/t/unable-to-build-go-applicaion-using-alpine/142104.

## Practices that apply

- AGENTS.md: container runs need `docker run --init`.
- `plans/research/test-speed.md`: "fast, isolated, deterministic"; the docker tier is the only one that depends on Docker Hub and `claude.ai/install.sh` over the network.
- Time limits, `TEST_JOBS` and moving tests to the machine tier do not apply here: no Linux or Docker test hit a `took <n> s (limit ...)` line.

## Not settled

- Whether the docker test passes locally: not run (`test/run --only` cannot reach the docker tier; `test/run docker` is release-only). Docker 29.1.3 is present with its daemon up.
