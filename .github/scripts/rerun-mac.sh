#!/bin/bash
# rerun-mac.sh <run id>: rerun an `install` run whose macOS job was cancelled before any step ran (GitHub found
# no Mac runner). Such a job tested nothing, so the rerun hides no result; the run stays red until the Mac
# tests ran and passed. A job that ran a step is never rerun. At most attempt 8 (run 51445652466 got a Mac on its fifth). Prints one line.
# GH_REPO names the repository (GitHub sets it in the workflow); gh needs `actions: write`.
set -euo pipefail
run="${1:?usage: rerun-mac.sh <run id>}"
repo="${GH_REPO:?GH_REPO is not set}"
max=8

attempt="$(gh api "repos/$repo/actions/runs/$run" --jq '.run_attempt')"
# the jobs of this attempt only (the default, filter=latest)
jobs="$(gh api "repos/$repo/actions/runs/$run/jobs?per_page=100" \
  --jq '.jobs[] | [.name, (.conclusion // "none"), ((.steps // []) | length | tostring)] | @tsv')"

unstarted=0 ran_and_failed=""
while IFS=$'\t' read -r name conclusion steps; do
  [ -n "$name" ] || continue
  case "$conclusion" in success | skipped | neutral) continue ;; esac
  if [[ "$name" == *macos* && "$conclusion" == cancelled && "$steps" == 0 ]]; then
    unstarted=$((unstarted + 1))
  else
    ran_and_failed="$name"
  fi
done <<< "$jobs"

if [ "$unstarted" -eq 0 ]; then
  echo "not rerun: run $run has no macOS job cancelled before its first step"
elif [ -n "$ran_and_failed" ]; then
  # --failed would rerun that job too, and a job that ran a step is never rerun unchanged
  echo "not rerun: run $run also has job '$ran_and_failed', which ran and did not pass"
elif [ "$attempt" -ge "$max" ]; then
  echo "not rerun: run $run is at attempt $attempt of $max"
else
  gh run rerun "$run" --failed --repo "$repo" > /dev/null
  echo "rerun: run $run attempt $((attempt + 1)), $unstarted macOS job(s) had no runner"
fi
