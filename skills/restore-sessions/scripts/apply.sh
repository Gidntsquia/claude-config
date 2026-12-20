#!/usr/bin/env bash
# usage: apply.sh DIR
# Runs DIR/ops.tsv from plan.sh: creates missing tmux sessions/windows, splits new panes (never moves a pane out
# of its window, never closes anything), starts one terminal-pet per window in its top-left pane, sends exactly one
# line `cd '<cwd>' && claude --resume <id> --model <model>` + Enter to each session's pane (the transcript's model:
# without --model a resumed session takes the default model, and a session with an agent loses the agent's model),
# and opens a Windows Terminal window for each new tmux session, plus one for every other window holding a resumed
# session that no client shows ("show": S itself when no client is attached to it, else a new tmux session <S>-<W>
# grouped with S, showing window W; nothing is moved). Each is raised with win.sh front, then untop so it is not left always-on-top; "in the taskbar" if that fails.
# Exits 1 when a step ended in a WARNING; the other steps are done all the same.
# Writes DIR/actions.log (every tmux/wt command, ET times), DIR/panes-final.tsv (key pane_id target) and
# DIR/wt.tsv (tmux session or S:W, title, hwnd, status) and DIR/sent-<pane>.txt (the pane's shell screen right after the resume line). RS_TMUX_L=<name> uses tmux -L <name> (tests); RS_NO_WT=1 skips wt.exe.
# New windows use the Windows Terminal profile $RS_WT_PROFILE (default Ubuntu) so they get its font and colors;
# without -p, wt.exe gives a bare command line the base settings (no Nerd Font: icons show as blanks).
set -uo pipefail
dir="${1:?usage: apply.sh DIR}"
ops="$dir/ops.tsv"; [ -f "$ops" ] || { echo "apply.sh: no $ops (run plan.sh first)" >&2; exit 2; }
log="$dir/actions.log"; : > "$log"
L=(); [ -n "${RS_TMUX_L:-}" ] && L=(-L "$RS_TMUX_L")
# bash 3.2 (macOS) under set -u calls an empty array unbound, hence ${L[@]+...}
tmx() { tmux ${L[@]+"${L[@]}"} "$@"; }
tm() { printf '%s tmux %s\n' "$(date '+%H:%M:%S %Z')" "${L[*]-} $*" >> "$log"; tmx "$@"; }
WIN="$HOME/.claude/local-tools/win.sh"
WTP="${RS_WT_PROFILE:-Ubuntu}"
WT="$(command -v wt.exe || bash "$HOME/.claude/local-tools/win-app.sh" --path wt || echo wt.exe)"
PET="$(command -v terminal-pet || echo "$HOME/.cargo/bin/terminal-pet")"
# Two lookups kept as lines of "<map> <name><TAB><value>", the last line for a name winning (bash 3.2 has no
# declare -A): key, plan key -> pane id; win, "S:W" -> window id.
MAP=""
mset() { MAP="$MAP$1 $2	$3
"; }
mget() { printf '%s' "$MAP" | awk -F'\t' -v k="$1 $2" '$1 == k { v = $2 } END { printf "%s", v }'; }
: > "$dir/wt.tsv"; warn=()

wid() {  # S:W -> window id (resolved once); fails if the window does not exist, since an empty -t means the
  # current window and would put everything there
  local w; w=$(mget win "$1")
  [ -n "$w" ] || w=$(tm list-windows -t "=${1%%:*}" -F '#{window_index} #{window_id}' 2>/dev/null |
    awk -v w="${1#*:}" '$1 == w { print $2 }')
  [ -n "$w" ] && printf '%s' "$w"
}
pid_of() {  # plan key -> pane id (existing panes use their %id as key)
  case "$1" in new:*) mget key "$1" ;; *) printf '%s' "$1" ;; esac
}
ready() {  # wait (max 5 s) until a pane's shell has drawn its prompt, so typed keys are not echoed early
  for _ in $(seq 1 25); do [ -n "$(tmx capture-pane -p -t "$1" 2>/dev/null | tr -d '[:space:]')" ] && return; sleep 0.2; done
}
hwnds() { [ -x "$WIN" ] && "$WIN" find "$1" 2>&1 | awk '$1 ~ /^[0-9]+$/ && !/ windows? match/ { print $1 }'; }   # every window titled $1
open_wt() {  # open_wt SESSION TITLE LABEL: a Windows Terminal window attached to tmux SESSION, raised to the front
  local t="$2" label="$3" old_h attached status hwnd
  old_h=" $(hwnds "$t" | tr '\n' ' ') "   # windows with this title from an earlier run are not ours
  if [ -n "${RS_NO_WT:-}" ]; then printf '%s\t%s\t\tskipped (RS_NO_WT)\n' "$label" "$t" >> "$dir/wt.tsv"; return; fi
  printf '%s wt.exe -w new -p "%s" --title "%s" --suppressApplicationTitle wsl.exe -d %s -- tmux %s attach -t %s\n' \
    "$(date '+%H:%M:%S %Z')" "$WTP" "$t" "${WSL_DISTRO_NAME:-Ubuntu}" "${L[*]-}" "$1" >> "$log"
  "$WT" -w new -p "$WTP" --title "$t" --suppressApplicationTitle \
    wsl.exe -d "${WSL_DISTRO_NAME:-Ubuntu}" -- tmux ${L[@]+"${L[@]}"} attach -t "=$1" >/dev/null 2>&1
  for _ in $(seq 1 30); do [ -n "$(tmx list-clients -t "=$1" 2>/dev/null)" ] && break; sleep 0.5; done
  attached=$([ -n "$(tmx list-clients -t "=$1" 2>/dev/null)" ] && echo yes || echo no)
  status="in the taskbar (win.sh could not bring it to front)"; hwnd=""
  if [ -x "$WIN" ]; then
    for _ in $(seq 1 20); do
      hwnd=$(hwnds "$t" | while read -r h; do [[ "$old_h" == *" $h "* ]] || echo "$h"; done | head -1)
      [ -n "$hwnd" ] && break; sleep 0.5
    done
    if [ -n "$hwnd" ] && "$WIN" reg "$hwnd" "$t" >/dev/null 2>&1 && "$WIN" front "$hwnd" >/dev/null 2>&1; then
      "$WIN" untop "$hwnd" >/dev/null 2>&1   # front pins it always-on-top; unpin so it stays raised but can go behind
      status="frontmost"
    fi
  fi
  printf '%s\t%s\t%s\t%s (attached: %s)\n' "$label" "$t" "$hwnd" "$status" "$attached" >> "$dir/wt.tsv"
}
last_pane() { tm list-panes -t "$1" -F '#{pane_index} #{pane_id}' | sort -n | tail -1 | cut -d' ' -f2; }

while IFS=$'\t' read -r -u 3 op a b c d e; do   # fd 3: wt.exe and powershell read stdin
  case "$op" in
    new-session)
      if tm has-session -t "=$a" 2>/dev/null; then warn+=("tmux session $a appeared meanwhile; kept it"); continue; fi
      tm new-session -d -s "$a" -c "$HOME" -x 200 -y 50 || { warn+=("new-session $a failed"); continue; }
      mset win "$a:$b" "$(tm display -p -t "=$a:" '#{window_id}')" ;;
    new-window)
      w=$(tm new-window -d -t "=$a:" -c "$HOME" -P -F '#{window_index} #{window_id}') || { warn+=("new-window in $a failed"); continue; }
      mset win "$a:$b" "${w#* }"
      [ "${w%% *}" = "$b" ] || warn+=("window $a:$b was created as $a:${w%% *}") ;;
    first-pane)
      w=$(wid "$a") || { warn+=("window $a does not exist; nothing put there"); continue; }
      mset key "$b" "$(tm list-panes -t "$w" -F '#{pane_index} #{pane_id}' | sort -n | head -1 | cut -d' ' -f2)" ;;
    split)
      w=$(wid "$a") || { warn+=("window $a does not exist; no pane split there"); continue; }
      p=$(tm split-window -d -t "$(last_pane "$w")" -c "$HOME" -P -F '#{pane_id}' 2>>"$log")
      if [ -z "$p" ]; then   # no space: re-tile and split the biggest pane
        tm select-layout -t "$w" tiled >/dev/null
        big=$(tm list-panes -t "$w" -F '#{e|*:#{pane_width},#{pane_height}} #{pane_id}' | sort -n | tail -1 | cut -d' ' -f2)
        p=$(tm split-window -d -t "$big" -c "$HOME" -P -F '#{pane_id}') || { warn+=("split in $a failed"); continue; }
      fi
      mset key "$b" "$p"; tm select-layout -t "$w" tiled >/dev/null ;;
    swap)
      p=$(pid_of "$b"); q=$(pid_of "$c")
      [ -n "$p" ] && [ -n "$q" ] || { warn+=("no pane to swap in $a; skipped"); continue; }
      tm swap-pane -d -s "$p" -t "$q" ;;
    layout)
      w=$(wid "$a") && tm select-layout -t "$w" tiled >/dev/null ;;
    pet)
      p=$(pid_of "$b"); [ -n "$p" ] || { warn+=("no pane for the pet in $a; skipped"); continue; }
      if [ ! -x "$PET" ]; then warn+=("terminal-pet not found; no pet in $a"); continue; fi
      if [ "$c" = squid ]; then cmd="cd ~ && terminal-pet"; else cmd="cd ~ && terminal-pet --pet $c"; fi
      ready "$p"; tm send-keys -t "$p" "$cmd" Enter ;;
    resume)
      p=$(pid_of "$b"); [ -n "$p" ] || { warn+=("no pane for $d in $a; not resumed"); continue; }
      q=${c//\'/\'\\\'\'}; ready "$p"
      m=${e:+ --model $e}; tm send-keys -t "$p" "cd '$q' && claude --resume $d$m" Enter
      # Save the shell screen showing the typed line now: a later resize (Windows Terminal attaching) can cut it
      # on tmux's saved screen once Claude has switched to the alternate screen.
      for _ in $(seq 1 20); do
        sc=$(tmx capture-pane -p -J -t "$p" 2>/dev/null)
        [ "$(tmx display -p -t "$p" '#{alternate_on}' 2>/dev/null)" = 1 ] && sc=$(tmx capture-pane -a -p -J -t "$p" 2>/dev/null)
        grep -qF "claude --resume $d" <<<"$sc" && break; sleep 0.1
      done
      printf '%s\n' "$sc" > "$dir/sent-${p#%}.txt" ;;
    wt)
      open_wt "$a" "tmux $a (restored)" "$a" ;;
    show)
      # a client shows S:W when it is attached to S (or a session grouped with it) and that window is current
      shown=""
      while read -r cs cw; do
        [ "$cw" = "$b" ] || continue
        [ "$cs" = "$a" ] && shown=1
        [ "$(tmx display -p -t "=$cs:" '#{session_group}' 2>/dev/null)" = "$a" ] && shown=1
      done < <(tmx list-clients -F '#{client_session} #{window_index}' 2>/dev/null)
      [ -n "$shown" ] && continue
      if [ -z "$(tmx list-clients -t "=$a" 2>/dev/null)" ] && ! tmx list-clients -F '#{client_session}' 2>/dev/null |
           { while read -r cs; do [ "$(tmx display -p -t "=$cs:" '#{session_group}' 2>/dev/null)" = "$a" ] && exit 0; done; exit 1; }; then
        # nobody watches S: show W in S itself
        tm select-window -t "=$a:$b" || { warn+=("window $a:$b not found"); continue; }
        open_wt "$a" "tmux $a (restored)" "$a"; continue
      fi
      v="$a-$b"
      if ! tm has-session -t "=$v" 2>/dev/null; then
        tm new-session -d -s "$v" -t "=$a" || { warn+=("could not make a view of $a:$b; open it with: tmux select-window -t $a:$b"); continue; }
      fi
      tm select-window -t "=$v:$b" || { warn+=("window $a:$b not found for the view"); continue; }
      open_wt "$v" "tmux $a:$b (restored)" "$a:$b" ;;
    "") ;;
    *) warn+=("unknown op: $op") ;;
  esac
done 3< "$ops"

# Where every planned pane ended up.
: > "$dir/panes-final.tsv"
while IFS=$'\t' read -r tgt role how k rest; do
  p=$(pid_of "$k"); now=""   # a pane that could not be made has no id, and tmux reads an empty -t as the current pane
  [ -z "$p" ] || now=$(tmx display -p -t "$p" '#{window_index}.#{pane_index}' 2>/dev/null)
  [ -n "$now" ] && now="${tgt%%:*}:$now"   # by its planned session: a grouped <S>-<W> view shares the window
  printf '%s\t%s\t%s\t%s\n' "$k" "$p" "${now:-gone}" "$tgt" >> "$dir/panes-final.tsv"
done < "$dir/plan.tsv"
echo "applied $(grep -c . "$ops") steps; log: $log"
cat "$dir/wt.tsv" | sed 's/^/window: /'
for w in "${warn[@]+"${warn[@]}"}"; do echo "WARNING: $w"; done
[ ${#warn[@]} -eq 0 ]
