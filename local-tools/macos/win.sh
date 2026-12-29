#!/bin/bash
# The macOS win.sh: the subcommands, output lines and exit codes (1 failed, 2 usage) of WSL's, with an item's id where a window
# handle stands there (maclib.sh). A show ends the Firefox of the item before and starts one of its own on a fresh profile
# under the state folder; its pid is kept in <state>/item/<id>.pid. Only what this session started is ever ended: the user's
# own Firefox is never signalled.

usage() {
  cat << 'HELP'
usage: win.sh <command>     the evaluator's items on a Mac, each a page in a Firefox of its own; <id> = this session's number for one
  show "<title>" [...]             "shown: <id> <title> mode=firefox", or exit 1 "not shown: <cause>"
  start "<title>" [...]            the same (evshow.sh, first item)
  next <old id> "<title>" [...]    closes the old item, then shows this one (evshow.sh)
  close <id>                       ends the Firefox started for that item: "closed: <id>"
  find "<title>"                   "<id> <title>" of the one item that matches, else exit 1 "not found: N windows hold ..."
  close-cloaked ["<title>"]        forgets items never shown; without a title also ends every Firefox of this run
  me                               where the evaluator runs: "me: <tmux pane or tty> 0 0 0 0 0"
  setwin ...                       "now unchanged": the terminal is never moved
  front|untop|place|rect|list-topmost|quit     nothing to do on a Mac; exit 0
The arguments of WSL's win.sh are taken and places (X Y W H) are ignored: no window is moved or sized, no picture is taken.
"mode=browser" after a line "firefox failed: <reason>": the page opened in the default browser and stays open.
HELP
}

here="$(exec readlink -f "${BASH_SOURCE[0]}")"
. "${here%/*}/maclib.sh"
use_mac_state || {
  echo "error: no session state dir (no transcript for this cwd; set EVSHOW_STATE)"
  exit 1
}

# need <count> <usage line> <argument>...
need() {
  local count=$1 line=$2
  shift 2
  [ $# -ge "$count" ] && return
  echo "usage: win.sh $line" >&2
  exit 2
}

# ---- a Firefox for one item --------------------------------------------------------------------------------------------

# firefox_pid <id>: the recorded pid while it is still the Firefox started on that item's profile, else nothing
firefox_pid() {
  local pid=""
  if [ -s "$STATE/item/$1.pid" ]; then read -r pid < "$STATE/item/$1.pid"; fi
  case "$pid" in
    '' | *[!0-9]*) return ;;
  esac
  if [[ $(exec ps -ww -o command= -p "$pid" 2> /dev/null) == *"$STATE/ffprof/$1"* ]]; then echo "$pid"; fi
}

# shown_now: sets SHOWN, the id of the item whose Firefox is open, if any
shown_now() {
  SHOWN=""
  [ ! -s "$STATE/ffcur" ] || read -r SHOWN < "$STATE/ffcur"
}

# remove_profile <id>
remove_profile() {
  local id=$1
  [ ! -e "$STATE/ffprof/$id" ] || rm -rf "${STATE:?}/ffprof/${id:?}"
}

# end_firefox <id>: ends that item's Firefox (TERM, after 3 s KILL) and deletes its profile
end_firefox() {
  local id=$1 pid tenths=0
  pid=$(firefox_pid "$id")
  if [ -n "$pid" ]; then
    kill "$pid" 2> /dev/null
    while kill -0 "$pid" 2> /dev/null && [ "$tenths" -lt 30 ]; do
      sleep 0.1
      tenths=$((tenths + 1))
    done
    if kill -0 "$pid" 2> /dev/null; then
      kill -9 "$pid" 2> /dev/null
      sleep 0.2
    fi
  fi
  rm -f "${STATE:?}/item/${id:?}.pid"
  remove_profile "$id"
  shown_now
  [ "$SHOWN" != "$id" ] || rm -f "${STATE:?}/ffcur"
}

# no first-run page, no question at the start or the end, no update, nothing sent
firefox_prefs() {
  cat << 'PREFS'
user_pref("browser.shell.checkDefaultBrowser", false);
user_pref("browser.aboutwelcome.enabled", false);
user_pref("browser.startup.homepage_override.mstone", "ignore");
user_pref("startup.homepage_welcome_url", "");
user_pref("startup.homepage_welcome_url.additional", "");
user_pref("startup.homepage_override_url", "");
user_pref("browser.startup.page", 0);
user_pref("browser.startup.firstrunSkipsHomepage", true);
user_pref("trailhead.firstrun.didSeeAboutWelcome", true);
user_pref("browser.preonboarding.enabled", false);
user_pref("termsofuse.bypassNotification", true);
user_pref("datareporting.policy.dataSubmissionPolicyBypassNotification", true);
user_pref("datareporting.policy.dataSubmissionEnabled", false);
user_pref("datareporting.healthreport.uploadEnabled", false);
user_pref("toolkit.telemetry.reportingpolicy.firstRun", false);
user_pref("browser.sessionstore.resume_from_crash", false);
user_pref("browser.sessionstore.max_resumed_crashes", -1);
user_pref("toolkit.startup.max_resumed_crashes", -1);
user_pref("browser.disableResetPrompt", true);
user_pref("browser.tabs.warnOnClose", false);
user_pref("browser.warnOnQuit", false);
user_pref("browser.warnOnQuitShortcut", false);
user_pref("browser.uitour.enabled", false);
user_pref("browser.messaging-system.whatsNewPanel.enabled", false);
user_pref("browser.newtabpage.activity-stream.asrouter.userprefs.cfr.addons", false);
user_pref("browser.newtabpage.activity-stream.asrouter.userprefs.cfr.features", false);
user_pref("app.update.auto", false);
user_pref("app.normandy.enabled", false);
user_pref("extensions.autoDisableScopes", 0);
user_pref("signon.rememberSignons", false);
PREFS
}

# started_firefox <profile folder> <page>: prints the pid. In a session of its own: it outlives this script and its shell.
# Without the variable a Firefox that starts while an update waits installs it, under the user's open Firefox too, and exits.
started_firefox() {
  MOZ_DISABLE_UPDATE_PROCESSING=1 python3 -I - "$FF_BIN" -new-instance -profile "$1" -new-window "$2" << 'PY'
import subprocess
import sys

silent = subprocess.DEVNULL
print(subprocess.Popen(sys.argv[1:], stdin=silent, stdout=silent, stderr=silent, start_new_session=True).pid)
PY
}

# wait_for_firefox <pid> <profile folder>: 10 s at most. Gone = failed, 1. prefs.js, written about 0.5 s before the window is
# drawn, = running; so is one still alive at the end.
wait_for_firefox() {
  local pid=$1 profile=$2 tenths=0
  while [ "$tenths" -lt 100 ]; do
    kill -0 "$pid" 2> /dev/null || {
      ERR="Firefox (pid $pid) exited $((tenths / 10)).$((tenths % 10)) s after its start"
      return 1
    }
    [ -e "$profile/prefs.js" ] && return
    sleep 0.1
    tenths=$((tenths + 1))
  done
}

# open_firefox <id> <page>: 1 = it failed, the reason in ERR and nothing of this try left
open_firefox() {
  local id=$1 page=$2 profile="$STATE/ffprof/$1" pid
  [ -x "$FF_BIN" ] || {
    ERR="$FF_APP is not installed"
    return 1
  }
  remove_profile "$id"
  mkdir -p "$profile" || {
    ERR="cannot make the profile folder $profile"
    return 1
  }
  firefox_prefs > "$profile/user.js"
  pid=$(started_firefox "$profile" "$page" 2> /dev/null)
  case "$pid" in
    '' | *[!0-9]*)
      remove_profile "$id"
      ERR="Firefox could not be started"
      return 1
      ;;
  esac
  echo "$pid" > "$STATE/item/$id.pid"
  wait_for_firefox "$pid" "$profile" || {
    rm -f "${STATE:?}/item/${id:?}.pid"
    remove_profile "$id"
    return 1
  }
  echo "$id" > "$STATE/ffcur"
}

# ---- showing and closing an item ---------------------------------------------------------------------------------------

# terminal_page <id>: sets PAGE, a snapshot page of the item's tmux session; 1 = the reason in ERR
terminal_page() {
  local id=$1 session capture errors rc=0
  item_get "$id" title
  session=$VALUE
  [ -d "$STATE/pages" ] || mkdir -p "$STATE/pages"
  PAGE="$STATE/pages/term-$id.html"
  capture="$STATE/pages/term-$id.ansi"
  errors="$capture.err"
  if ! "$TMUX_BIN" capture-pane -e -p -S - -t "=$session:" > "$capture" 2> "$errors"; then
    ERR="tmux: $(tr '\n' ' ' < "$errors")"
    rc=1
  elif ! TZ="$EASTERN" python3 -I "$MAC_TOOLS/termpage.py" "$session" "$PAGE" < "$capture" 2> "$errors"; then
    ERR="termpage.py: $(tail -1 "$errors")"
    rc=1
  fi
  rm -f "$capture" "$errors"
  return $rc
}

# close_item <id>: 1 = not an item of this session, or closed already
close_item() {
  local id=$1
  case "$id" in
    '' | 0) return 0 ;; # `next 0 ...`: nothing to close
  esac
  item_exists "$id" || {
    echo "refused: window $id was not opened by this session"
    return 1
  }
  item_get "$id" state
  case "$VALUE" in
    deferred)
      item_set "$id" state closed
      echo "closed: $id (recorded, never opened)"
      ;;
    closed)
      echo "not found: window $id is already closed"
      return 1
      ;;
    *)
      item_set "$id" state closed
      if item_is "$id" mode browser; then
        echo "closed: $id (the page stays in your browser: it is yours to close)"
      else
        end_firefox "$id"
        echo "closed: $id"
      fi
      ;;
  esac
}

# end_item_before <id>: the Firefox of the item shown before this one goes first, whoever asked
end_item_before() {
  local before
  shown_now
  before=$SHOWN
  [ -n "$before" ] && [ "$before" != "$1" ] || return 0
  end_firefox "$before"
  if item_is "$before" state shown; then item_set "$before" state closed; fi
}

# still_shown <id>: 1 = not shown yet, or the user has quit its Firefox since
still_shown() {
  item_is "$1" state shown || return 1
  ! item_is "$1" mode firefox || [ -n "$(firefox_pid "$1")" ]
}

say_shown() {
  item_get "$1" mode
  echo "shown: $1 $2 mode=$VALUE"
  clock
  echo "shown-at $NOW"
}

# show_item <title> [<old id to close>]
show_item() {
  local title=$1 old=${2:-} id failure mode=firefox
  id=$(items_titled "$title")
  id=${id%%$'\n'*} # the newest
  if [ -n "$old" ] && [ "$old" != "$id" ]; then close_item "$old" > /dev/null; fi
  [ -n "$id" ] || {
    echo "not shown: no window matches '$title' (this session recorded no item under that title)"
    return 1
  }
  if still_shown "$id"; then
    say_shown "$id" "$title"
    return
  fi
  end_item_before "$id"
  item_get "$id" target
  PAGE=$VALUE
  if item_is "$id" kind term; then
    terminal_page "$id" || {
      echo "not shown: $ERR"
      return 1
    }
  fi
  open_firefox "$id" "$PAGE" || {
    echo "firefox failed: $ERR"
    failure=$("$OPEN_BIN" "$PAGE" 2>&1) || {
      echo "not shown: open: $(printf '%s' "$failure" | tr '\n' ' ')"
      return 1
    }
    mode=browser
  }
  item_set "$id" mode "$mode"
  item_set "$id" state shown
  say_shown "$id" "$title"
}

# ---- the other commands ------------------------------------------------------------------------------------------------

me() {
  local place=${TMUX_PANE:-}
  [ -n "$place" ] || place=$(ancestor_tty)
  [ -n "$place" ] || {
    echo "not found: 0 windows hold this session (no tmux pane and no tty)"
    exit 1
  }
  echo "me: $place 0 0 0 0 0"
}

find_item() {
  local ids id count list=""
  ids=$(items_titled "$1")
  count=$(printf '%s' "$ids" | grep -c .)
  if [ "$count" -eq 1 ]; then
    item_get "$ids" title
    echo "$ids $VALUE"
    return
  fi
  for id in $ids; do
    item_get "$id" state
    list="$list${list:+; }$id|$VALUE"
    item_get "$id" title
    list="$list|$VALUE"
  done
  echo "not found: $count windows hold '$1'${list:+: $list}"
  return 1
}

# close_never_shown [<title>]: forgets the items never shown; without a title, the end of a run, no Firefox of it stays
close_never_shown() {
  local id pid_file
  for id in $(items_titled "${1:-}"); do
    item_is "$id" state deferred || continue
    item_set "$id" state closed
    item_get "$id" title
    echo "closed: $id (recorded, never opened) $VALUE"
  done
  [ -z "${1:-}" ] || return 0
  for pid_file in "$STATE"/item/*.pid; do
    [ -e "$pid_file" ] || continue
    end_firefox "$(basename "$pid_file" .pid)"
  done
  rm -rf "${STATE:?}/ffprof" "${STATE:?}/ffcur"
}

command=${1:-}
[ $# -gt 0 ] && shift
case "$command" in
  me) me ;;
  show)
    need 1 'show "<title>" [X Y W H] [timeout-s]' "$@"
    show_item "$1"
    ;;
  start)
    need 1 'start "<title>" X Y W H s TX TY TW TH <term id> [picture.png]' "$@"
    show_item "$1"
    ;;
  next)
    need 2 'next <old id> "<title>" X Y W H s <term id> [picture.png] [TX TY TW TH]' "$@"
    show_item "$2" "$1"
    ;;
  close)
    need 1 'close <id>' "$@"
    close_item "$1"
    ;;
  find)
    need 1 'find "<title>"' "$@"
    find_item "$1"
    ;;
  close-cloaked) close_never_shown "${1:-}" ;;
  setwin) echo "now unchanged" ;;
  front | untop | place | rect | list-topmost | quit) ;;
  *)
    usage
    exit 2
    ;;
esac
