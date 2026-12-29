#!/usr/bin/env bash
# Claude Code's status line, in the gruvbox dark colours of ~/.config/starship.toml.
# It draws often, so it starts as few programs as it can: one jq and one git. In Apple's bash 3.2 $(program) is two
# processes, a subshell and the program; $(exec program) is one.

E=$'\033['
R=$'\033[0m'

ORANGE='2;214;93;14'
YELLOW='2;215;153;33'
AQUA='2;104;157;106'
RED='2;204;36;29'
GREEN='2;152;151;26'
STEEL='2;107;114;128'
SLATE='2;53;72;97'
COBALT='2;49;110;196'
GREY='2;168;153;132'
CREAM='2;251;241;199'
WHITE='2;245;249;255'

# --- the easter eggs ---------------------------------------------------------
# About 1 session in 8 gets an egg in place of the plain mascot. The roll comes from the session id, so a session
# keeps its egg. Band i holds the rolls below BAND_HI[i] that no earlier band holds; every theme fills the same bands,
# so the odds are the same in each.
BAND_HI=(2 15 30 55 85 110 135 160 185 215 245 275 355 455 575 725 755 785 815 845 880 915 945 1245 10000)

# A row is name|counter|frames. Each drawing of a session moves a story with a counter one frame on, up to the last.
# An `even/odd` frame is two endings, chosen by the roll.
HUMPTY='🥚🧱 🥚💥🧱 🍳/🥚✨'
RED_RIDING_HOOD='🧒🔴🌲 🐺👀 🪓🐺/😈🐺'
THREE_PIGS='🐷🏠 🐺💨🏠 🐺🍲/🐷😱🐺'
BEANSTALK='🫘🌱 🌱🌿🌳 🧍🪜🌳 🧍💰🪓🌳/🗿🌳'

SQUID_EGGS=(
  'golden||✨🦑✨'
  'dragon||🐉'
  'narwhal||🦑🦄'
  'egg-hatch|hatch|🦑🥚🦑 🦑🥚🦑 🦑🥚🦑 🦑🥚🦑 🦑🥚🦑 🦑🦑🦑'
  'tortoise-hare|race|🐇╌╌╌╌╌🐢╌╌🏁 🐇╌╌╌╌🐢╌╌╌🏁 🐇╌╌╌🐢╌╌╌╌🏁 🐇╌╌🐢╌╌╌╌╌🏁 🐇╌🐢╌╌╌╌╌╌🏁 🐇🐢╌╌╌╌╌╌╌🏁 🐢🐇╌╌╌╌╌╌╌🏁 🏆🐢╌╌╌╌╌╌😴🐇'
  'seed-tree|tree|🌱 🌿 🌳 🌳🍎'
  'caterpillar|butterfly|🐛 🐛💤 🟤 🦋'
  'ghost||👻🦑'
  'shark||🦈🦑'
  'turtle-friend||🦑🐢'
  'rabbit-friend||🦑🐇'
  'twin||🦑🦑'
  'crab||🦀'
  'bubbles||🫧'
  'octopus||🐙'
  'alligator||🐊'
  "humpty|humpty|$HUMPTY"
  "red-riding-hood|redhood|$RED_RIDING_HOOD"
  'bank-heist|heist|🦑🎭 🦑💰🏦 🚔🦑/🦑💰🏝️'
  "three-pigs|pigs|$THREE_PIGS"
  'pokemon-battle|pokebattle|🦑⚡ 🦑💥 🦑🏆/🦑😵'
  "beanstalk|beanstalk|$BEANSTALK"
  'cooking-meat|cookmeat|🥩 🥩🔥 🥩💨 🍖✅/🔥🍖⚫'
  'food-snack|food|snack'
  'plain||🦑'
)
SQUID_SNACKS=(🍎 🍕 🍰 🍗)

PLANE_EGGS=(
  'golden||✨✈️✨'
  'rocket||🚀'
  'unicorn-jet||✈️🦄'
  'factory|plane-factory|✈️🏭✈️ ✈️🏭✈️ ✈️🏭✈️ ✈️🏭✈️ ✈️🏭✈️ ✈️✈️✈️'
  'runway-race|plane-race|🛩️╌╌╌╌╌✈️╌╌🏁 🛩️╌╌╌╌✈️╌╌╌🏁 🛩️╌╌╌✈️╌╌╌╌🏁 🛩️╌╌✈️╌╌╌╌╌🏁 🛩️╌✈️╌╌╌╌╌╌🏁 🛩️✈️╌╌╌╌╌╌╌🏁 ✈️🛩️╌╌╌╌╌╌╌🏁 🏆✈️╌╌╌╌╌╌😴🛩️'
  'delay-board|plane-board|✈️🕐 ✈️🕑⏳ ✈️🕒⏳⏳ 🛫✅'
  'baggage-claim|plane-baggage|🛄 🛄💼 🛄💼🎒 🧳✅'
  'ghost-flight||👻✈️'
  'bird-strike||🐦✈️'
  'bird-wingman||✈️🐦'
  'airport-cat||✈️🐈'
  'formation||✈️✈️'
  'helicopter||🚁'
  'clouds||☁️'
  'prop-plane||🛩️'
  'balloon||🎈'
  "humpty|plane-humpty|$HUMPTY"
  "red-riding-hood|plane-redhood|$RED_RIDING_HOOD"
  'flight|plane-flight|🛫 ✈️☁️ 🛬✅/✈️🌩️'
  "three-pigs|plane-pigs|$THREE_PIGS"
  'wright-brothers|plane-wright|🏖️🔧 🏖️🛩️💨 🛩️🏆/🛩️💥'
  "beanstalk|plane-beanstalk|$BEANSTALK"
  'apollo|plane-apollo|🚀🔟 🚀🔥 🚀💨 🚀🌕/🚀⚠️🌍'
  'in-flight-meal|plane-meal|snack'
  'plain||✈️'
)
PLANE_SNACKS=(🥜 🥨 🥪 🍱)

# the drawing at which each of the four snacks is finished
SNACK_DONE=(3 5 5 7)

# use_theme <squid|plane>
use_theme() {
  case "$1" in
    plane)
      EGGS=("${PLANE_EGGS[@]}")
      SNACKS=("${PLANE_SNACKS[@]}")
      PLAIN_MASCOT=✈️
      ;;
    *)
      EGGS=("${SQUID_EGGS[@]}")
      SNACKS=("${SQUID_SNACKS[@]}")
      PLAIN_MASCOT=🦑
      ;;
  esac
}

# read_egg <band>: set egg_name, egg_counter and egg_frames
read_egg() {
  IFS='|' read -r egg_name egg_counter egg_frames <<< "${EGGS[$1]}"
}

# draw_egg <roll> <drawing number>: set mascot from egg_frames
draw_egg() {
  local roll="$1" drawing="$2" frames frame
  if [ "$egg_frames" = snack ]; then
    draw_snack "$roll" "$drawing"
    return
  fi
  read -ra frames <<< "$egg_frames"
  frame=$((drawing - 1))
  [ "$frame" -lt "${#frames[@]}" ] || frame=$((${#frames[@]} - 1))
  mascot="${frames[$frame]}"
  if [ $((roll % 2)) -eq 0 ]; then
    mascot="${mascot%/*}"
  else
    mascot="${mascot#*/}"
  fi
}

# draw_snack <roll> <drawing number>: the mascot eats, one dot more each drawing, is content once, then is plain again
draw_snack() {
  local snack=$(($1 % 4)) drawing="$2" done_at dots
  done_at="${SNACK_DONE[$snack]}"
  if [ "$drawing" -gt "$done_at" ]; then
    mascot="$PLAIN_MASCOT"
  elif [ "$drawing" -eq "$done_at" ]; then
    mascot="${PLAIN_MASCOT}😌"
  else
    printf -v dots '%*s' "$drawing" ''
    mascot="$PLAIN_MASCOT${SNACKS[$snack]}${dots// /.}"
  fi
}

# count_drawing <counter>: add one to the session's counter file and print the new count
count_drawing() {
  local file="${TMPDIR:-/tmp}/claude-statusline-$1-${session_id:-$$}.count" count=0
  [ -f "$file" ] && read -r count < "$file"
  count=$((count + 1))
  printf '%s' "$count" > "$file"
  echo "$count"
}

# the CRC of `cksum` (polynomial 04C11DB7), half a byte at a time
CRC=(0x00000000 0x04c11db7 0x09823b6e 0x0d4326d9 0x130476dc 0x17c56b6b 0x1a864db2 0x1e475005
  0x2608edb8 0x22c9f00f 0x2f8ad6d6 0x2b4bcb61 0x350c9b64 0x31cd86d3 0x3c8ea00a 0x384fbdbd)

# crc_byte <byte>: takes one more byte into crc
crc_byte() {
  crc=$(((crc << 4 & 0xffffffff) ^ CRC[crc >> 28 ^ $1 >> 4]))
  crc=$(((crc << 4 & 0xffffffff) ^ CRC[crc >> 28 ^ $1 & 15]))
}

# checksum <text>: set crc to the number `printf '%s' <text> | cksum` prints first, without the three processes
checksum() {
  local LC_ALL=C text="$1" length i byte
  length=${#text} crc=0
  for ((i = 0; i < length; i++)); do
    printf -v byte %d "'${text:i:1}"
    crc_byte $((byte & 255))
  done
  while [ "$length" -gt 0 ]; do
    crc_byte $((length & 255))
    length=$((length >> 8))
  done
  crc=$((crc ^ 0xffffffff))
}

# pick_mascot: set mascot for this session
pick_mascot() {
  local crc roll band=0 drawing=1
  checksum "${session_id:-$$-$cwd}"
  roll=$((crc % 10000))
  while [ "$roll" -ge "${BAND_HI[$band]}" ]; do
    band=$((band + 1))
  done
  read_egg "$band"
  [ -z "$egg_counter" ] || drawing=$(count_drawing "$egg_counter")
  draw_egg "$roll" "$drawing"
}

# preview <theme>...: one line per egg with every picture it can show; no counter file is touched
preview() {
  local theme band low high last roll drawing pictures
  for theme in "$@"; do
    use_theme "$theme"
    low=0
    for band in "${!BAND_HI[@]}"; do
      high="${BAND_HI[$band]}"
      read_egg "$band"
      pictures=""
      # four rolls in a row reach both endings and all four snacks
      last=$((low + 3 < high ? low + 3 : high - 1))
      for ((roll = low; roll <= last; roll++)); do
        for drawing in 1 2 3 4 5 6 7 8 9; do
          draw_egg "$roll" "$drawing"
          case " | $pictures | " in
            *" | $mascot | "*) ;;
            *) pictures+="${pictures:+ | }$mascot" ;;
          esac
          [ -n "$egg_counter" ] || break
        done
      done
      printf '%s %s-%s %s %s: %s\n' "$theme" "$low" "$high" "$egg_name" "${egg_counter:--}" "$pictures"
      low="$high"
    done
  done
}

# --- the parts of the line ---------------------------------------------------

# read_session: set model, session_id, cwd, project_dir, five_pct, week_pct, effort, context_pct, five_reset and
# week_reset (epoch seconds) from Claude Code's JSON on stdin.
# One jq prints every field on a line of its own (a newline inside a value becomes a space).
read_session() {
  {
    read -r model
    read -r session_id
    read -r cwd
    read -r project_dir
    read -r five_pct
    read -r week_pct
    read -r effort
    read -r context_pct
    read -r five_reset
    read -r week_reset
  } < <(exec jq -r '
    (.model.display_name // "?"), (.session_id // ""), (.workspace.current_dir // .cwd // "."),
    (.workspace.project_dir // ""), (.rate_limits.five_hour.used_percentage // ""),
    (.rate_limits.seven_day.used_percentage // ""), (.effort.level // ""),
    (.context_window.used_percentage // ""), (.rate_limits.five_hour.resets_at // ""),
    (.rate_limits.seven_day.resets_at // "")
    | tostring | gsub("[\r\n]"; " ")')
  # Windows jq ends its lines with CRLF, and read keeps the CR
  model="${model%$'\r'}"
  session_id="${session_id%$'\r'}"
  cwd="${cwd%$'\r'}"
  project_dir="${project_dir%$'\r'}"
  five_pct="${five_pct%$'\r'}"
  week_pct="${week_pct%$'\r'}"
  effort="${effort%$'\r'}"
  context_pct="${context_pct%$'\r'}"
  five_reset="${five_reset%$'\r'}"
  week_reset="${week_reset%$'\r'}"
  project_dir="${project_dir:-$cwd}"
}

# save_reading: both percentages, both reset times and the time of saving, on every update that brings the limits,
# for the usage guard (hooks/usage-guard: `usage_reading`). The folder is the guard's state, which a worker cannot
# write. One line: `<5h %> <week %> <5h reset> <week reset> <saved>`, epoch seconds, `-` for a figure not given.
save_reading() {
  local dir="$HOME/.cache/claude-guard" now=""
  # bash 4.2 and later print the time themselves; Apple's bash 3.2 starts `date`
  printf -v now '%(%s)T' -1 2> /dev/null || now=""
  case "$now" in "" | *[!0-9]*) now=$(exec date +%s) ;; esac
  [ -d "$dir" ] || mkdir -p "$dir" 2> /dev/null || return 0
  printf '%s %s %s %s %s\n' "$five_pct" "${week_pct:--}" "${five_reset:--}" "${week_reset:--}" "$now" > "$dir/usage-reading" 2> /dev/null || :
}

# remember_usage: the limits are missing until a session's first reply, so the last ones seen stand in for them.
# Sets reset_text, the 5-hour window's reset time in US Eastern ("3:45PM"); the cache keeps it beside its epoch, so
# `date` starts only when the window changes.
remember_usage() {
  local cache="${TMPDIR:-/tmp}/claude-statusline-usage.cache" last_five="" last_week="" last_reset="" last_text=""
  reset_text=""
  [ ! -f "$cache" ] || read -r last_five last_week last_reset last_text < "$cache"
  # a week figure of "-" holds the place of an empty one, so the fields after it stay in their columns
  [ "$last_week" != - ] || last_week=""
  if [ -z "$five_pct" ]; then
    five_pct="$last_five"
    week_pct="${week_pct:-$last_week}"
    reset_text="$last_text"
    return
  fi
  save_reading
  case "$five_reset" in
    "" | *[!0-9]*) ;;
    "$last_reset") reset_text="$last_text" ;;
    *) reset_text=$(print_eastern %-I:%M%p "$five_reset") ;;
  esac
  if [ "$five_pct $week_pct $five_reset" != "$last_five $last_week $last_reset" ]; then
    printf '%s %s %s %s\n' "$five_pct" "${week_pct:--}" "${reset_text:+$five_reset}" "$reset_text" > "$cache"
  fi
}

# base_of <path> <variable>: basename, without starting it
base_of() {
  local path="$1"
  while [ "${path%/}" != "$path" ]; do
    path="${path%/}"
  done
  printf -v "$2" '%s' "${path##*/}"
}

# read_git: set git_top and branch (the short commit when no branch is checked out), both empty outside a repo
read_git() {
  local ask=(git -C "$cwd" --no-optional-locks)
  {
    read -r git_top
    read -r branch
  } < <(exec "${ask[@]}" rev-parse --show-toplevel --abbrev-ref=loose HEAD 2> /dev/null)
  # HEAD: a repo without a commit, or no branch checked out
  if [ "$branch" = HEAD ]; then
    branch=$("${ask[@]}" symbolic-ref --short HEAD 2> /dev/null || "${ask[@]}" rev-parse --short HEAD)
  fi
  [ "${#branch}" -le 20 ] || branch="${branch:0:19}…"
}

# at_least <percentage, maybe empty or with decimals> <whole number>
at_least() {
  [ -n "$1" ] && [ "${1%%.*}" -ge "$2" ]
}

# segment <background> <text colour> <text>: add one to line, after a separator in the colour of the one before it
segment() {
  [ -z "$line" ] || line+="${E}38;$last_background;48;$1m$SEP$R"
  line+="${E}48;$1;38;$2m $3 $R"
  last_background="$1"
}

folder_segment() {
  local folder
  base_of "$project_dir" folder
  segment "$ORANGE" "$CREAM" "$mascot ${folder:-/}"
}

model_segment() {
  local background text_colour="$CREAM" label="$model"
  case "$model" in
    *Opus*)
      background="$SLATE"
      text_colour="$WHITE"
      ;;
    *Sonnet*) background="$STEEL" ;;
    *Haiku*) background="$GREEN" ;;
    *Fable*) background="$COBALT" ;;
    *) background="$YELLOW" ;;
  esac
  # the family's default version goes without its number
  case "$model" in
    "Opus 5" | "Sonnet 5" | "Haiku 4.5" | "Fable 5.1") label="${model% *}" ;;
  esac
  case "$effort" in
    "") ;;
    low) label+=" ○" ;;
    medium) label+=" ◔" ;;
    high) label+=" ◑" ;;
    xhigh) label+=" ◕" ;;
    max) label+=" ●" ;;
    *) label+=" " ;;
  esac
  segment "$background" "$text_colour" "$label"
}

usage_segment() {
  local usage="" week background="$AQUA"
  [ -z "$context_pct" ] || printf -v usage 'ctx %.0f%%' "$context_pct"
  if [ -n "$five_pct" ]; then
    printf -v week '5h %.0f%%' "$five_pct"
    usage+="${usage:+ }$week${reset_text:+ →$reset_text}"
  fi
  # the week is worth a look only once it runs low
  if at_least "$week_pct" 70; then
    printf -v week '7d %.0f%%' "$week_pct"
    usage+="${usage:+ }$week"
  fi
  if at_least "$five_pct" 90 || at_least "$week_pct" 90; then
    background="$RED"
  fi
  [ -z "$usage" ] || segment "$background" "$CREAM" "$usage"
}

# print_eastern <date format> [epoch]: the time now, or at epoch, in US Eastern. Only as $(print_eastern ...): it
# becomes the date program.
print_eastern() {
  # US Eastern spelled out: Git Bash on Windows has no zone files, and there America/New_York silently reads as UTC.
  # The variable is a test's stand-in zone.
  local zone="${STATUSLINE_GUARD_TZ:-EST5EDT,M3.2.0,M11.1.0}"
  if [ -z "${2:-}" ]; then
    TZ="$zone" exec date "+$1"
  else
    # GNU date takes -d @epoch, macOS date takes -r epoch: the system's own first on a Mac
    case "${OSTYPE:-}" in
      darwin*) TZ="$zone" exec /bin/date -r "$2" "+$1" ;;
    esac
    TZ="$zone" date -d "@$2" "+$1" 2> /dev/null || TZ="$zone" date -r "$2" "+$1"
  fi
}

# guard_text: set guard, usage-guard's part (hooks/usage-guard), "guard 7/30 12.4M FE", and "unlocked→21:00" while `guard allow`
# is in force. Empty until the project's first counted launch of the day.
guard_text() {
  local root="$git_top" name folder today count="" fe="" allowed_until=""
  if [ "$project_dir" != "$cwd" ]; then # read_git asked about cwd
    root=$(exec git -C "$project_dir" rev-parse --show-toplevel 2> /dev/null) || root="$project_dir"
  fi
  root="${root:-$project_dir}"
  base_of "$root" name
  folder="$HOME/.cache/claude-guard/$name"
  [ -d "$folder" ] || return
  today=$(print_eastern %F)
  [ -f "$folder/$today.count" ] && read -r count < "$folder/$today.count"
  [ "${count:-0}" -gt 0 ] || return
  guard=" guard $count/30"

  [ -f "$folder/$today.fe" ] && read -r fe < "$folder/$today.fe"
  case "$fe" in
    "" | 0.0) ;;
    *) guard+=" ${fe}M FE" ;;
  esac
  # the FE figure comes from a log scan too slow for a status line: it is made again in the background every 2 minutes
  if [ -z "$(find "$folder/$today.fe" -mmin -2 2> /dev/null)" ] && [ -x "$HOME/.claude/hooks/usage-guard/guard" ]; then
    touch "$folder/$today.fe"
    "$HOME/.claude/hooks/usage-guard/guard" fe-refresh "$root" > /dev/null 2>&1 &
  fi

  [ -f "$folder/allow" ] && read -r allowed_until < "$folder/allow"
  if [ "${allowed_until:-0}" -gt "$(exec date +%s)" ]; then
    guard+=" unlocked→$(print_eastern %H:%M "$allowed_until")"
  fi
}

draw_line() {
  local model session_id cwd project_dir five_pct week_pct effort context_pct five_reset reset_text git_top branch guard
  local mascot egg_name egg_counter egg_frames line="" last_background=""
  # CLAUDE_STATUSLINE_NF=1 (install.sh --terminal sets it): the coloured blocks touch, with no bar between them
  SEP="|"
  [ "${CLAUDE_STATUSLINE_NF:-0}" != 1 ] || SEP=""
  read_session
  remember_usage
  pick_mascot
  read_git
  folder_segment
  [ -z "$branch" ] || segment "$AQUA" "$CREAM" "$branch"
  model_segment
  usage_segment
  line+="${E}38;${last_background}m$SEP$R"
  guard=""
  guard_text
  [ -z "$guard" ] || line+="${E}38;${GREY}m$guard$R"
  printf '%s\n' "$line"
}

main() {
  # upper and lower case spelled out: bash 3.2 has no ${word,,}, and tr is one more program
  case "${1:-} ${2:-}" in
    "--preview ") preview squid plane ;;
    "--preview "[Ss][Qq][Uu][Ii][Dd]) preview squid ;;
    "--preview "[Pp][Ll][Aa][Nn][Ee]) preview plane ;;
    --preview*)
      echo "usage: statusline.sh --preview [squid|plane]" >&2
      exit 1
      ;;
    *)
      case "${CLAUDE_STATUSLINE_THEME:-}" in
        [Pp][Ll][Aa][Nn][Ee]) use_theme plane ;;
        *) use_theme squid ;;
      esac
      draw_line
      ;;
  esac
}

main "$@"
