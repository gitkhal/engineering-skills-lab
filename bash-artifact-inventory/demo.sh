#!/usr/bin/env bash
# Work exclusively on a temporary copy of the synthetic fixture.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
cp -R -- "$here/samples/build" "$tmp/build"
bash "$here/inventory.sh" snapshot "$tmp/build" > "$tmp/manifest.json"
printf 'Initial verification:\n'
bash "$here/inventory.sh" verify "$tmp/build" "$tmp/manifest.json"
printf 'new synthetic line\n' >> "$tmp/build/output.txt"
printf '\nAfter a local modification:\n'
status=0
bash "$here/inventory.sh" verify "$tmp/build" "$tmp/manifest.json" || status=$?
if [[ "$status" -ne 1 ]]; then
  printf 'Expected drift exit code 1, received %s\n' "$status" >&2
  exit 1
fi
printf 'Drift detected as expected.\n'
