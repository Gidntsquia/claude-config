#!/usr/bin/env bash
# usage: .github/scripts/bash32.sh
# macOS's shell without a Mac: in the bash:3.2 image (Alpine), `bash -n` over every shell file, then the smoke tests.
# Nothing is written to the clone: it is mounted read-only and copied in.
set -eu
cd "$(dirname "$0")/../.."
docker run --rm --init -e CI -v "$PWD:/src:ro" bash:3.2 bash -euc '
  apk add -q --no-progress bats coreutils curl findutils gawk git grep jq nodejs perl procps py3-pytest python3 sed tar tmux tzdata
  adduser -D -h /work tester
  cp -R /src /work/claude-config
  chown -R tester /work
  cat > /tmp/go <<"GO"
set -eu
cd ~/claude-config
echo "bash $BASH_VERSION"
git ls-files "*.sh" "*.bash" test/run install.sh bin local-tools | while IFS= read -r f; do
  IFS= read -r line < "$f" || line=""
  case "$f:$line" in *.sh:*|*.bash:*|*:"#!"*sh) bash -n "$f" ;; esac
done
test/run --test smoke
GO
  exec su tester -s /usr/local/bin/bash -c "CI=${CI:-} PATH=/usr/local/bin:\$PATH exec bash /tmp/go"'
