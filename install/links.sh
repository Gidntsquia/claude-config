# shellcheck shell=bash
# The links from ~/.claude into this clone: agents, skills, evaluator tools, and what an older install left behind.
# Sourced by install.sh.

# --- whose file is it ---

# in_clone <path> [repo path]: <path> is a link into this clone. On Windows, where an account without symlink rights
# gets copies, an identical copy of [repo path] counts too.
in_clone() {
  if [ -L "$1" ]; then
    # bash answers this itself; resolve starts a process
    [ -n "${2:-}" ] && [ "$1" -ef "$2" ] && return 0
    case "$(resolve "$1")" in
      "$REPO" | "$REPO"/*) return 0 ;;
    esac
  fi
  [ "$OS" = windows ] && [ -n "${2:-}" ] && [ -e "$1" ] && diff -rq "$1" "$2" > /dev/null 2>&1
}

# read_unedited_copies: set UNEDITED to the copies a run on Windows made and nobody edited, one path per line.
# One python start reads them all, because a python start is slow there.
read_unedited_copies() {
  UNEDITED=""
  if [ "$OS" = windows ] && [ -f "$CLAUDE_DIR/claude-config.copies" ]; then
    UNEDITED="$(config copies "$CLAUDE_DIR" unedited)"
  fi
}

is_unedited_copy() {
  [ "$OS" = windows ] && [ ! -L "$1" ] && [ -e "$1" ] || return 1
  case $'\n'"$UNEDITED"$'\n' in
    *$'\n'"${1#"$CLAUDE_DIR"/}"$'\n'*) return 0 ;;
  esac
  return 1
}

# replaceable <path> <repo path>: this installer put it there and you have not changed it
replaceable() {
  in_clone "$1" "$2" || is_unedited_copy "$1"
}

# was_ours <link> <path in the repo>: the link points into this clone, or it is broken and its target ends in that repo
# path (this installer made it for a clone that has since moved). With no saved choices, what is installed is the
# only record of what was chosen, and a moved clone leaves every one of those links broken.
was_ours() {
  in_clone "$1" && return 0
  [ -L "$1" ] && [ ! -e "$1" ] || return 1
  case "$(readlink "$1")" in
    */"$2") return 0 ;;
  esac
  return 1
}

# --- making links ---

# copies link made on this run, recorded when install.sh ends
COPIED=()
record_copies() {
  if [ ${#COPIED[@]} -gt 0 ]; then
    config copies "$CLAUDE_DIR" record "${COPIED[@]}"
  fi
}

# the folder of the last link, and where it really is: most links go into the same few folders
LINK_DIR=""
LINK_REAL=""

# link <source> <target>: make <target> a link to <source>. A link already there is replaced; a real file of yours stays
# where it is and the repo's is not installed. It never writes inside the clone and never fails without saying why.
link() {
  local source="$1" target="$2" real error replace=""
  if [ "${target%/*}" != "$LINK_DIR" ]; then
    LINK_DIR="${target%/*}"
    LINK_REAL="$(resolve "$LINK_DIR")"
  fi
  real="$LINK_REAL/${target##*/}"
  case "$real" in
    "$REPO" | "$REPO"/*)
      echo "install: refusing to link $target: it resolves to $real, inside the clone ($REPO). Remove the link at $(dirname "$target") and rerun." >&2
      exit 1
      ;;
  esac
  if [ -L "$target" ]; then
    replace=fn # one start of ln replaces the old link, also one to a folder
  elif [ -e "$target" ] && replaceable "$target" "$source"; then
    rm -rf "${target:?}"
  elif [ -e "$target" ]; then
    echo "  kept yours: $target (repo's not installed)"
    return 0
  fi
  if error="$(ln "-s$replace" "$source" "$target" 2>&1)"; then
    return 0
  fi
  [ -z "$replace" ] || rm -f "${target:?}"
  if [ "$OS" = windows ] && cp -R "$source" "$target"; then
    COPIED+=("$target")
    echo "  (copied $target: this Windows account cannot make symlinks; rerun install.sh after updates)"
    return 0
  fi
  echo "install: could not link $target: ${error:-ln -s failed}" >&2
  exit 1
}

# --- what an older install left behind ---

# relink_moved: links made for a clone that has since moved, or for the layout before v1.3.
# A link under ~/.claude whose target ends in its own path below ~/.claude (skills/<name> -> .../skills/<name>) and is
# now missing, or sits in another clone of this repo, came from this installer. It is pointed at this clone, or
# removed when this repo no longer has that file. Nothing of yours matches: your files are not such links.
relink_moved() {
  local path target inside old_clone was error
  for path in "$CLAUDE_DIR"/* "$CLAUDE_DIR"/skills/* "$CLAUDE_DIR"/agents/* "$CLAUDE_DIR"/hooks/*; do
    [ -L "$path" ] || continue
    if [ -e "$path" ] && in_clone "$path"; then
      continue
    fi
    target="$(readlink "$path")"
    inside="${path#"$CLAUDE_DIR"/}"
    old_clone="${target%/"$inside"}"
    [ "$old_clone" != "$target" ] || continue
    was="was $target, now missing"
    if [ -e "$path" ]; then
      [ -f "$old_clone/install.sh" ] && [ -d "$old_clone/skills/run-agent" ] || continue
      was="was $target, another clone"
    fi
    rm "${path:?}"
    if [ ! -e "$REPO/$inside" ]; then
      echo "  removed $path ($was; this repo has no $inside any more)"
      continue
    fi
    if ! error="$(ln -s "$REPO/$inside" "$path" 2>&1)"; then
      echo "install: could not link $path: $error" >&2
      exit 1
    fi
    echo "  relinked $path ($was)"
  done
}

# make_own_folders: the folders this installer fills one item at a time must be real folders. Before v1.3
# ~/.claude/hooks was one link to the clone's hooks/, and filling it wrote into the clone.
make_own_folders() {
  local folder
  for folder in "$CLAUDE_DIR/skills" "$CLAUDE_DIR/hooks"; do
    if [ -L "$folder" ] && { in_clone "$folder" || [ ! -e "$folder" ]; }; then
      rm "${folder:?}"
      echo "  $folder was a link (older layout); it is now a folder of its own"
    fi
  done
  mkdir -p "$CLAUDE_DIR/skills" "$CLAUDE_DIR/hooks"
}

# --- agents, skills and CLAUDE.md ---

repo_agents() {
  local file
  for file in "$REPO"/agents/*.md; do
    [ -z "$(sed -n '1,5{/^name:/p;}' "$file")" ] || basename "$file" .md
  done
}

repo_skills() {
  local file
  for file in "$REPO"/skills/*/SKILL.md; do
    basename "${file%/SKILL.md}"
  done
}

# agents_whole: ~/.claude/agents is (or can be) one link to the repo's agents/, not a folder of your own
agents_whole() {
  [ ! -e "$CLAUDE_DIR/agents" ] && [ ! -L "$CLAUDE_DIR/agents" ] || replaceable "$CLAUDE_DIR/agents" "$REPO/agents"
}

# clash_mode <name>: keep, replace or skip from --agent-clash, or nothing
clash_mode() {
  local item mode=""
  for item in ${CLASH//,/ }; do
    case "$item" in
      "$1="*)
        mode="${item#*=}"
        break
        ;;
      *=*) ;;
      *) mode="$item" ;;
    esac
  done
  echo "$mode"
}

# renamed <file> <name>: the file with -claude-config added to the name in its frontmatter
renamed() {
  sed "s/^name: *$2 *\$/name: $2-claude-config/" "$1"
}

add_agent_beside_yours() {
  renamed "$REPO/agents/$1.md" "$1" > "$CLAUDE_DIR/agents/$1-claude-config.md"
  echo "  agent $1: kept yours; the repo's is $1-claude-config (claude --agent $1-claude-config)"
}

add_skill_beside_yours() {
  local source="$REPO/skills/$1" target="$CLAUDE_DIR/skills/$1-claude-config" file
  rm -rf "${target:?}"
  mkdir -p "$target"
  for file in "$source"/*; do
    [ "${file##*/}" = SKILL.md ] || link "$file" "$target/${file##*/}"
  done
  renamed "$source/SKILL.md" "$1" > "$target/SKILL.md"
  echo "  skill $1: kept yours; the repo's is /$1-claude-config"
}

# install_item <agent|skill> <name> <its path under ~/.claude and in the repo>
install_item() {
  local kind="$1" name="$2" source="$REPO/$3" target="$CLAUDE_DIR/$3"
  if replaceable "$target" "$source" || { [ ! -e "$target" ] && [ ! -L "$target" ]; }; then
    link "$source" "$target"
    return
  fi
  case "$(clash_mode "$name")" in
    keep) "add_${kind}_beside_yours" "$name" ;;
    replace)
      rm -rf "${target:?}"
      link "$source" "$target"
      echo "  $kind $name: now the repo's (yours deleted)"
      ;;
    skip) echo "  $kind $name: kept yours, repo's skipped" ;;
    *) echo "  kept yours: $target (repo's not installed)" ;;
  esac
}

install_agents() {
  local name folder
  if agents_whole; then
    link "$REPO/agents" "$CLAUDE_DIR/agents"
    echo "  agents: linked $CLAUDE_DIR/agents -> $REPO/agents"
    return
  fi
  echo "  agents: you have your own $CLAUDE_DIR/agents, so each repo agent is added next to yours"
  for name in $(repo_agents); do
    install_item agent "$name" "agents/$name.md"
  done
  # folders the report-writer agent reads
  for folder in agents/report-writer agents/evals; do
    if replaceable "$CLAUDE_DIR/$folder" "$REPO/$folder" || [ ! -e "$CLAUDE_DIR/$folder" ]; then
      link "$REPO/$folder" "$CLAUDE_DIR/$folder"
    else
      echo "  $folder is yours; left alone"
    fi
  done
}

install_skills() {
  local name
  for name in $(repo_skills); do
    install_item skill "$name" "skills/$name"
  done
  echo "  skills: $(repo_skills | tr '\n' ' ')"
}

install_claude_md() {
  if [ ! -e "$CLAUDE_DIR/CLAUDE.md" ] || replaceable "$CLAUDE_DIR/CLAUDE.md" "$REPO/CLAUDE.md"; then
    link "$REPO/CLAUDE.md" "$CLAUDE_DIR/CLAUDE.md"
    echo "  CLAUDE.md: linked"
  else
    echo "  CLAUDE.md: yours is left as it is. To use the repo's rules too, add this line to $CLAUDE_DIR/CLAUDE.md:"
    echo "      @$REPO/CLAUDE.md"
  fi
}

# --- evaluator tools ---
# They open, place, show and close the windows of an evaluator run, take phone pictures and make file pages.
# local-tools/common/ is for every system; each install gets its own system's folder beside it and no other.

# tool_names <folder under local-tools/>...: the tools in them, one per line
tool_names() {
  local folder file
  for folder in "$@"; do
    for file in "$REPO/local-tools/$folder"/*; do
      [ ! -f "$file" ] || echo "${file##*/}"
    done
  done
}

# is_tool_here <name>: it is a tool of this system
is_tool_here() {
  [ -f "$REPO/local-tools/common/$1" ] || { [ -n "$TOOLS_OS" ] && [ -f "$REPO/local-tools/$TOOLS_OS/$1" ]; }
}

# remove_old_tools: links of an earlier install to another system's tools, a moved clone or a tool that is gone
remove_old_tools() {
  local path target why
  for path in "$CLAUDE_DIR"/local-tools/*; do
    [ -L "$path" ] && ! is_tool_here "${path##*/}" || continue
    target="$(readlink "$path")"
    case "$target" in
      */wsl/local-tools/* | */local-tools/wsl/* | */local-tools/macos/* | */local-tools/common/*) ;;
      *) continue ;;
    esac
    rm "${path:?}"
    why="no longer in this repo"
    if tool_names common wsl macos | grep -xF -e "${path##*/}" > /dev/null; then
      why="not a tool of this OS"
    fi
    echo "  removed $path (was $target: $why)"
  done
}

install_tools() {
  local folder name
  mkdir -p "$CLAUDE_DIR/local-tools"
  remove_old_tools
  for folder in common $TOOLS_OS; do
    for name in $(tool_names "$folder"); do
      link "$REPO/local-tools/$folder/$name" "$CLAUDE_DIR/local-tools/$name"
    done
  done
  echo "  evaluator tools: local-tools/common${TOOLS_OS:+ and local-tools/$TOOLS_OS} linked into $CLAUDE_DIR/local-tools"
  if [ "$OS" = mac ] && ! has_firefox_app; then
    echo "  Firefox is not installed: the evaluator opens each item in your default browser and cannot make phone pictures (brew install --cask firefox)."
  fi
  if [ "$OS" = wsl ]; then
    if [ ! -e "$CLAUDE_DIR/CLAUDE.local.md" ] || in_clone "$CLAUDE_DIR/CLAUDE.local.md"; then
      link "$REPO/wsl/CLAUDE.local.md" "$CLAUDE_DIR/CLAUDE.local.md"
    else
      echo "  CLAUDE.local.md is yours; the WSL notes are in $REPO/wsl/CLAUDE.local.md"
    fi
    echo "  WSL: local-tools and CLAUDE.local.md"
  fi
}

# --- shell commands ---
# Last in this file, and the same in check.sh: the usage guard reads the first 200 lines of every script a Claude
# session starts, and refuses one that names the guard's own files there.

install_commands() {
  mkdir -p "$HOME/.local/bin" "$CLAUDE_DIR/hooks"
  link "$REPO/bin/run-agent" "$HOME/.local/bin/run-agent"
  # the usage guard: the worker's launch limits (hooks in settings.json) and the user's `guard` command
  link "$REPO/hooks/usage-guard" "$CLAUDE_DIR/hooks/usage-guard"
  link "$REPO/hooks/usage-guard/guard" "$HOME/.local/bin/guard"
  # the format hook: nothing runs it until settings.json has its PostToolUse entry, which is the user's to add
  link "$REPO/hooks/format-on-edit" "$CLAUDE_DIR/hooks/format-on-edit"
}
