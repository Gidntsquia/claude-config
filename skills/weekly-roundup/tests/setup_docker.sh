#!/usr/bin/env bash
# Install Docker Engine (docker.io) via apt if missing, start it, add the user to the docker group.
set -euo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/root.sh"

if ! command -v docker > /dev/null 2>&1; then
  as_root apt-get update
  as_root apt-get install -y docker.io
fi
if ! docker info > /dev/null 2>&1 && ! as_root docker info > /dev/null 2>&1; then
  as_root service docker start || as_root systemctl start docker
  for _ in $(seq 1 20); do
    as_root docker info > /dev/null 2>&1 && break
    sleep 1
  done
fi
case " $(id -nG "$USER") " in
  *" docker "*) ;;
  *) as_root usermod -aG docker "$USER" ;;
esac
said="$(run_docker run --rm hello-world)"
[[ $said == *"Hello from Docker"* ]] && echo "docker OK"
