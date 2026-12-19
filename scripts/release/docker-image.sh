#!/usr/bin/env bash
# usage: scripts/release/docker-image.sh
# Builds a fresh ubuntu:24.04 image with git, curl, python3, tmux and Claude Code (native installer), copies this
# clone in (its git history and tags, plus the tracked and untracked files as they are now, not git-ignored ones),
# and prints the image's name. test/run installs in it when it exists; scripts/release/rehearsal.sh updates in it (from
# older releases, which is why the history is there). Needs Docker. The base image comes from mirror.gcr.io, because
# Docker Hub answered the CI runner's shared address with 429; when that pull fails the next try builds from Docker
# Hub. The build is tried up to 3 times, 20 s apart.
set -eu
R="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
IMG=claude-config-install-test
CTX="$(mktemp -d)"
trap 'rm -rf "$CTX"' EXIT
if git -C "$R" rev-parse --git-dir >/dev/null 2>&1; then
  git clone -q "$R" "$CTX/clone"
  git -C "$CTX/clone" checkout -q "$(git -C "$R" rev-parse HEAD)"
  ( cd "$R" && git diff -z --name-only --no-renames --diff-filter=D HEAD ) | ( cd "$CTX/clone" && xargs -0 rm -f -- )
else
  mkdir -p "$CTX/clone"
fi
( cd "$R" && git ls-files -z --cached --others --exclude-standard | while IFS= read -r -d '' f; do [ -e "$f" ] && printf '%s\0' "$f"; done \
  | tar --null -T - -cf - ) | tar -xf - -C "$CTX/clone"
cat > "$CTX/Dockerfile" <<'DOCKER'
ARG BASE
FROM $BASE
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      git curl ca-certificates python3 tmux bash && rm -rf /var/lib/apt/lists/*
RUN useradd -m -d /tester -s /bin/bash tester
USER tester
WORKDIR /tester
RUN curl -fsSL https://claude.ai/install.sh | bash
COPY --chown=tester:tester clone /tester/claude-config
ENV PATH=/tester/.local/bin:$PATH
DOCKER
BASE=mirror.gcr.io/library/ubuntu:24.04
try=1
while :; do
  if ! docker pull -q "$BASE" >/dev/null; then
    echo "docker-image.sh: try $try: could not pull $BASE" >&2
    [ "$BASE" = ubuntu:24.04 ] || next=ubuntu:24.04
  elif docker build -q --build-arg BASE="$BASE" -t "$IMG" "$CTX" >/dev/null; then break
  else echo "docker-image.sh: try $try: the build from $BASE failed" >&2; fi
  [ "$try" -lt 3 ] || { echo "docker-image.sh: no image after 3 tries" >&2; exit 1; }
  try=$((try + 1)); BASE="${next:-$BASE}"
  sleep 20
done
echo "docker-image.sh: built from $BASE" >&2
echo "$IMG"
