#!/usr/bin/env bash
# usage: scripts/release/check-version.sh [tag]
# Exits 0 only when pyproject.toml, uv.lock and the top released heading of CHANGELOG.md (the first `## v...`, under
# `## Unreleased`) name the same version, and prints it. With a tag (v1.4.0), that must name it too.
# The v1.3.1 tag was made with pyproject.toml still at 1.3.0: run this on the release commit before tagging.
set -u
case "${BASH_SOURCE[0]}" in */*) cd "${BASH_SOURCE[0]%/*}/../.." || exit 2 ;; *) cd ../.. || exit 2 ;; esac

# read by bash itself: every full test run asks, and sed, awk and head were nine programs
pyproject="" lock="" changelog="" found=""
while IFS= read -r line; do
  [[ $line =~ ^version\ *=\ *\"(.*)\" ]] || continue
  pyproject="${BASH_REMATCH[1]}"
  break
done < pyproject.toml
while IFS= read -r line; do
  [ "${line%$'\r'}" != 'name = "claude-config"' ] || found=1
  [ -n "$found" ] && [[ $line =~ ^version\ =\ \"(.*)\" ]] || continue
  lock="${BASH_REMATCH[1]}"
  break
done < uv.lock
while IFS= read -r line; do
  [[ $line =~ ^'## v'([^\ ]*) ]] || continue
  changelog="${BASH_REMATCH[1]%$'\r'}"
  break
done < CHANGELOG.md

failed=0
differs() {
  echo "FAIL check-version: $1 names ${2:-no version}, pyproject.toml names ${pyproject:-no version}"
  failed=1
}
[ -n "$pyproject" ] || differs pyproject.toml ""
[ "$lock" = "$pyproject" ] || differs uv.lock "$lock"
[ "$changelog" = "$pyproject" ] || differs "CHANGELOG.md's top released heading" "$changelog"
if [ $# -gt 0 ]; then
  [ "${1#v}" = "$pyproject" ] || differs "the tag $1" "${1#v}"
fi
[ "$failed" -eq 0 ] || exit 1
echo "$pyproject"
