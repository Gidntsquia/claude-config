#!/bin/bash
# usage: screen-capture.sh [name]   a picture of the whole Windows display; prints the WSL path of the PNG
. "$HOME/.claude/local-tools/evsession.sh"
wsl_only screen-capture.sh
. "$(dirname "$(readlink -f "$0")")/winenv.sh"
name="${1:-eval_screen}"
script="$(wslpath -w "$HOME/.claude/local-tools/screen-capture.ps1")"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$script" "$WIN_HOME_W\\$name.png" > /dev/null || exit 1
echo "$WIN_HOME/$name.png"
