# shellcheck shell=bash
# Sourced by run.sh and setup_docker.sh: commands as root, and docker as whoever may use it.

# as_root <command...>: with sudo when it asks for no password, else through WSL
as_root() {
  if [ "$(id -u)" = 0 ]; then
    "$@"
  elif sudo -n true 2> /dev/null; then
    sudo "$@"
  else
    wsl.exe -u root -- "$@"
  fi
}

# run_docker <docker's arguments...>: as root while the docker group is not yet active in this shell
run_docker() {
  if docker info > /dev/null 2>&1; then
    docker "$@"
  else
    as_root docker "$@"
  fi
}
