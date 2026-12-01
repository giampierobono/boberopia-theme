#!/usr/bin/env bash
# Rewrites tests/fixtures/cards-palette.json from the cards repo's palette.ts.
# Usage: tools/sync-palette.sh <path-to-boberopia-cards>
set -euo pipefail

die() {
  echo "sync-palette: $*" >&2
  exit 1
}

[[ $# -eq 1 ]] || die "usage: tools/sync-palette.sh <path-to-boberopia-cards>"
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
palette_ts=$1/src/shared/palette.ts
[[ -f $palette_ts ]] || die "not found: $palette_ts"

tmp=$(mktemp "$root/tests/fixtures/.palette.XXXXXX")
trap 'rm -f "$tmp"' EXIT
python3 "$root/tools/palette.py" "$palette_ts" >"$tmp" || die "could not parse $palette_ts"
chmod 0644 "$tmp"
mv "$tmp" "$root/tests/fixtures/cards-palette.json"
trap - EXIT
