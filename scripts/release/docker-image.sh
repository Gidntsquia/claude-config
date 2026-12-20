#!/usr/bin/env bash
# usage: scripts/release/docker-image.sh
# Builds a fresh ubuntu:24.04 image with git, curl, python3, tmux and Claude Code (native installer), copies this
# clone in (its git history and tags, plus the tracked and untracked files as they are now, not git-ignored ones),
# and prints the image's name. test/run installs in it when it exists; scripts/release/rehearsal.sh updates in it (from
# older releases, which is why the history is there). Needs Docker.
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/install-lib.bash"

IMAGE=claude-config-install-test
# Docker Hub answered the CI runner's shared address with 429, so the mirror comes first
BASES=(mirror.gcr.io/library/ubuntu:24.04 ubuntu:24.04 ubuntu:24.04)
PAUSE_S=20

write_dockerfile() {
  cat << 'DOCKER'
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
}

# build <base image> <context folder>
build() {
  docker pull -q "$1" > /dev/null && docker build -q --build-arg BASE="$1" -t "$IMAGE" "$2" > /dev/null
}

main() {
  local base
  context="$(mktemp -d)" # global: the trap removes it
  trap 'rm -rf "${context:?}"' EXIT
  git clone -q "$REPO" "$context/clone"
  git -C "$context/clone" checkout -q "$(git -C "$REPO" rev-parse HEAD)"
  remove_deleted_files "$context/clone"
  copy_present_files "$context/clone"
  write_dockerfile > "$context/Dockerfile"
  for base in "${BASES[@]}"; do
    [ "$base" = "${BASES[0]}" ] || sleep "$PAUSE_S"
    if build "$base" "$context"; then
      echo "docker-image.sh: built from $base" >&2
      echo "$IMAGE"
      return
    fi
    echo "docker-image.sh: no image from $base" >&2
  done
  echo "docker-image.sh: no image after ${#BASES[@]} tries" >&2
  return 1
}

main
