#!/bin/bash
# Uploads the committed website to the web host by FTPS. Nothing on the host is deleted.
# Settings, git-ignored: local/deploy.env (DEPLOY_HOST, DEPLOY_TARGET) and local/deploy.netrc.
# DEPLOY_CACERT names another certificate authority; the tests need it.
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
settings=$root/local/deploy.env
netrc=$root/local/deploy.netrc

die() {
  echo "deploy: $1" >&2
  exit 1
}

setting() {
  sed -n "s/^$1=//p" "$settings" | tail -n 1
}

# The target folder, relative to where the FTP login starts; "." is that folder itself.
target_folder() {
  local path
  path=$(setting DEPLOY_TARGET)
  [ "$path" != . ] || { echo . && return; }
  path=${path#/}
  path=${path%/}
  [[ $path =~ ^[A-Za-z0-9._/-]+$ ]] || return 1
  [[ /$path/ != */./* && /$path/ != */../* && /$path/ != *//* ]] || return 1
  echo "$path"
}

read_settings() {
  [ -f "$settings" ] || die "local/deploy.env is missing"
  [ -f "$netrc" ] || die "local/deploy.netrc is missing"
  [[ $(ls -l "$netrc") == -???------* ]] || die "chmod 600 local/deploy.netrc"
  host=$(setting DEPLOY_HOST)
  [ -n "$host" ] || die "DEPLOY_HOST is not set"
  target=$(target_folder) || die "DEPLOY_TARGET must name a folder, or . for the login folder"
  base=ftp://$host/ folder="the login folder"
  [ "$target" = . ] || base+=$target/ folder="the folder $target"
}

# What is uploaded must be what was committed.
require_clean() {
  local changes
  changes=$(git -C "$root" status --porcelain --untracked-files=all -- web)
  [ -z "$changes" ] || die "commit or remove these first:"$'\n'"$changes"
}

committed_files() {
  git -C "$root" -c core.quotepath=off ls-files -- web/.htaccess web/public web/src
}

# Access rules first, then code, then the pages that use it.
website_files() {
  local all rules='(^|/)\.(htaccess|user\.ini)$'
  all=$(grep -v '^web/src/config\.php$' <<<"$1")
  grep -E "$rules" <<<"$all"
  grep -Ev "$rules" <<<"$all" | grep '^web/src/'
  grep -Ev "$rules" <<<"$all" | grep '^web/public/'
}

# curl would cut or rewrite other names in the upload address, onto another file.
require_plain_names() {
  local odd
  odd=$(LC_ALL=C grep -v '^[A-Za-z0-9._/-]*$' <<<"$1") || return 0
  die "rename these first, only letters, digits and . _ - are uploaded:"$'\n'"$odd"
}

# Names are checked before any filtering: git quotes some, which the filters would then drop.
files_to_upload() {
  local committed
  committed=$(committed_files)
  require_plain_names "$committed"
  website_files "$committed"
}

# -q must come first: it keeps a .curlrc from weakening the connection.
ftps() {
  curl -q --globoff --silent --show-error --ssl-reqd --netrc-file "$netrc" --connect-timeout 20 \
    --max-time 600 ${DEPLOY_CACERT:+--cacert "$DEPLOY_CACERT"} "$@"
}

upload() {
  local file uploads=()
  while IFS= read -r file; do
    uploads+=(-T "$root/$file" "$base${file#web/}")
  done <<<"$1"
  ftps --fail-early --ftp-create-dirs --write-out '%{exitcode} %{url}\n' "${uploads[@]}"
}

# The portal has no index file at its top; a website there means "." points at the wrong login.
refuse_website() {
  [ "$target" = . ] && grep -qi '^index\.' <<<"$1" || return 0
  die "the login folder on $host holds another website (index file): nothing uploaded"
}

die_unlisted() {
  local status=$1 reason
  case $status in
    67) reason="$host refused the login: check login and password in local/deploy.netrc" ;;
    35 | 51 | 58 | 59 | 60 | 64 | 77 | 80 | 83 | 90 | 91)
      reason="TLS or certificate failure with $host" ;;
    9) reason="$folder is missing on $host, or the login may not open it" ;;
    *) reason="cannot list $folder on $host (curl error $status)" ;;
  esac
  die "$reason: nothing uploaded"
}

# Listing the folder first tells the causes apart before anything is uploaded.
check_access() {
  local listing
  listing=$(ftps --list-only "$base") || die_unlisted $?
  refuse_website "$listing"
}

report() {
  local code url
  while read -r code url; do
    [ "$code" = 0 ] || die "upload failed at ${url#"$base"}, run again"
    echo "web/${url#"$base"}"
  done <<<"$1"
}

main() {
  local files result status=0
  read_settings
  require_clean
  files=$(files_to_upload)
  check_access
  result=$(upload "$files") || status=$?
  report "$result"
  [ "$status" = 0 ] || die "upload failed, run again"
}

main
