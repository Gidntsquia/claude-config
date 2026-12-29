# shellcheck shell=bash
# run-agent.sh: the folder a run starts in, and the agents it may name.
# shellcheck disable=SC2034 # START, MOVED, RESOLVED and RES_STATE are the answers its callers read

# start_of <caller dir>: sets START (the folder a run started from there uses, startdir.py) and MOVED (`started in
# <start> (you were in <caller>)` when they differ, else empty). On any failure: the caller's folder, no note.
start_of() {
  START=""
  MOVED=""
  IFS=$'\t' read -r START MOVED < <(exec python3 "$HERE/startdir.py" "$1") || true
  if [ ! -d "$START" ]; then
    START="$1"
    MOVED=""
  fi
}

# normalize <absolute path>: `.`, `..` and repeated slashes taken out of the text; links stay as given
normalize() {
  local IFS=/ part parts out=()
  read -r -d '' -a parts < <(printf '%s\0' "$1")
  for part in ${parts[@]+"${parts[@]}"}; do
    case "$part" in
      "" | .) ;;
      ..) [ ${#out[@]} -eq 0 ] || unset 'out[${#out[@]}-1]' ;;
      *) out+=("$part") ;;
    esac
  done
  if [ ${#out[@]} -eq 0 ]; then
    echo /
  else
    printf '/%s' "${out[@]}"
    echo
  fi
}

# resolve <dir as typed>: sets RESOLVED (absolute) and RES_STATE (exists|missing), or exits 2. A bare name is a folder
# in this one, else one beside the start folder.
resolve() {
  local typed="$1" path beside
  [ -n "$typed" ] || usage_error
  # shellcheck disable=SC2088 # a typed ~ the shell never expanded
  case "$typed" in
    "~") path="$HOME" ;;
    "~/"*) path="$HOME/${typed#\~/}" ;;
    /*) path="$typed" ;;
    */*) path="$PWD/$typed" ;;
    *)
      start_of "$PWD"
      beside="$(normalize "$START/..")"
      if [ -d "$PWD/$typed" ]; then
        path="$PWD/$typed"
      elif [ -d "$beside/$typed" ]; then
        path="$beside/$typed"
      else
        echo "no such directory: $typed (looked in $PWD, $beside)" >&2
        exit 2
      fi
      ;;
  esac
  RESOLVED=$(normalize "$path")
  if [ -d "$RESOLVED" ]; then
    RES_STATE=exists
  elif [ -e "$RESOLVED" ]; then
    echo "not a directory: $RESOLVED" >&2
    exit 2
  else
    RES_STATE=missing
  fi
}

# list_once <agent>: prints it unless list_agents, which holds `listed`, has
list_once() {
  [[ $listed != *"/$1/"* ]] || return 0
  listed+="/$1/ "
  echo "$1"
}

# list_agents [<start folder>]: the agents a run may name there (else in this folder), each once. An agent file opens
# with `---`, which the README beside it does not.
list_agents() {
  local dir file first listed=" "
  local dirs=("$HOME/.claude/agents" "${1:-$PWD}/.claude/agents")
  [ -z "${RUN_AGENT_AGENTS_DIR:-}" ] || dirs=("$RUN_AGENT_AGENTS_DIR") # tests: one fixed agents folder
  for dir in "${dirs[@]}"; do
    for file in "$dir"/*.md; do
      [ -f "$file" ] || continue
      read -r first < "$file" || true
      [[ $first == ---* ]] || continue
      file="${file##*/}"
      list_once "${file%.md}"
    done
  done
  for file in "${BUILTINS[@]}"; do list_once "$file"; done
}

# check_agent <name> <start folder>
check_agent() {
  local known
  known=$(list_agents "$2")
  [[ $'\n'$known$'\n' != *$'\n'"$1"$'\n'* ]] || return 0
  {
    echo "unknown agent: $1"
    echo "valid agents:"
    sed 's/^/  /' <<< "$known"
  } >&2
  exit 2
}
