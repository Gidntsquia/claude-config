#!/usr/bin/env bash
# usage: scripts/release/check-version.sh [tag]
# Exits 0 only when pyproject.toml, uv.lock and the top released heading of CHANGELOG.md (the first `## v...`, under
# `## Unreleased`) name the same version, and prints it. With a tag (v1.4.0), that must name it too.
# The v1.3.1 tag was made with pyproject.toml still at 1.3.0: run this on the release commit before tagging.
set -u
cd "$(dirname "${BASH_SOURCE[0]}")/../.." || exit 2

pyproject="$(sed -n 's/^version *= *"\(.*\)"/\1/p' pyproject.toml | head -1)"
lock="$(awk '/^name = "claude-config"$/ { found = 1; next } found && /^version = / { gsub(/version = |"/, ""); print; exit }' uv.lock)"
changelog="$(sed -n 's/^## v\([^ ]*\).*/\1/p' CHANGELOG.md | head -1)"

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
