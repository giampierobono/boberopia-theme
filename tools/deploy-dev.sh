#!/usr/bin/env bash
# Copies themes/boberopia.yaml to $BOBEROPIA_THEME_TARGET/boberopia.yaml, then
# calls frontend.reload_themes through the Home Assistant REST API.
#
# Needs BOBEROPIA_THEME_TARGET (an absolute folder named boberopia, outside any
# bober-terminal folder, e.g. <ha_config>/themes/boberopia, whose parent folder
# already exists), HA_URL and HA_TOKEN.
# Prints only the HTTP status; the token never reaches argv or the output.
set -euo pipefail

die() {
  echo "deploy-dev: $*" >&2
  exit 1
}

# check_dir PATH: the same rules as boberopia-cards/tools/safety.mjs.
check_dir() {
  local dir=$1
  [[ $dir == /* ]] || die "BOBEROPIA_THEME_TARGET must be an absolute path"
  [[ $dir != / && $dir != "${HOME%/}" ]] || die "BOBEROPIA_THEME_TARGET must not be / or the home folder"
  [[ /$dir/ != */../* && /$dir/ != */./* ]] || die "BOBEROPIA_THEME_TARGET must not contain . or .. segments"
  [[ $dir != *bober-terminal* ]] || die "BOBEROPIA_THEME_TARGET must not be inside a bober-terminal folder"
  [[ ${dir##*/} == boberopia ]] || die "BOBEROPIA_THEME_TARGET must be a folder named boberopia"
}

target=${BOBEROPIA_THEME_TARGET:-}
[[ -n ${target//[[:space:]]/} ]] || die "BOBEROPIA_THEME_TARGET must be set"
[[ -n ${HA_URL:-} && -n ${HA_TOKEN:-} ]] || die "HA_URL and HA_TOKEN must be set"
while [[ $target == */ && $target != / ]]; do target=${target%/}; done
check_dir "$target"
# Check again after symlinks resolve, so a link into another folder is refused.
check_dir "$(realpath -m -- "$target")"

src="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/themes/boberopia.yaml"
[[ -f $src ]] || die "$src not found"
# Create only the boberopia folder itself; its parent must already exist.
parent=$(dirname -- "$target")
[[ -d $parent ]] || die "the parent folder $parent does not exist; create it first"
[[ -d $target ]] || mkdir -- "$target"
cp -- "$src" "$target/boberopia.yaml"

# The header is read from stdin, so the token is not visible in the process list.
status=$(printf 'Authorization: Bearer %s\n' "$HA_TOKEN" |
  curl -sS -o /dev/null -w '%{http_code}' -X POST -H @- \
    -H 'Content-Type: application/json' -d '{}' \
    "${HA_URL%/}/api/services/frontend/reload_themes" 2>/dev/null) || status=${status:-000}
echo "$status"
[[ $status == 2?? ]]
