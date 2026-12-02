#!/usr/bin/env bash
# Geometry Lab dedicated Linux runtime. Reuse CBDK's pinned official archive policy.
# Provenance: CBDK a3a126f546728aa41dd209cfbed665cc3ceeb935 blender-smoke.yml
# and Geometry Lab 9f500e1aefd9a6cf9f9798c428d9c0821fbef79e infra-entry workflow.
set -euo pipefail
umask 077
version=4.4.3
digest=8d3be07d2bc412b502c6bfe3cfe3e22195a4164076867da987ce148d73c27946
archive="blender-$version-linux-x64.tar.xz"
root="${GL_RUNTIME_ROOT:-${XDG_CACHE_HOME:-$HOME/.cache}/geometry-lab-runtime}"
mkdir -p "$root/archives" "$root/sessions"
root="$(cd "$root" && pwd -P)"
path="$root/archives/$archive"
# Lock only this dedicated archive; no shared CBDK config or state modified.
exec 9>"$root/archive.lock"
flock -x 9
if [[ -e "$path" || -L "$path" ]]; then
  echo "GL_ARCHIVE_REUSE $version" >&2
else
  if [[ "${GL_RUNTIME_OFFLINE:-0}" == 1 ]]; then
    echo "GL_BLOCKED_ARCHIVE_MISSING: $path" >&2
    exit 21
  fi
  tmp="$(mktemp "$root/archives/.download.XXXXXXXX")"
  trap 'rm -f -- "$tmp"' EXIT
  if ! curl --fail --location --proto '=https' --proto-redir '=https' --retry 2 --connect-timeout 20 --max-time 240 "https://download.blender.org/release/Blender4.4/$archive" -o "$tmp"; then
    echo "GL_OFFICIAL_MIRROR_FALLBACK $version" >&2
    curl --fail --location --proto '=https' --proto-redir '=https' --retry 1 --connect-timeout 20 --max-time 180 "https://mirror.blender.org/release/Blender4.4/$archive" -o "$tmp"
  fi
  printf '%s  %s\n' "$digest" "$tmp" | sha256sum --check --strict >&2
  mv -- "$tmp" "$path"
  trap - EXIT
fi
# Every use, including cache hits, verifies the immutable pin before extraction.
test -f "$path" && test ! -L "$path"
printf '%s  %s\n' "$digest" "$path" | sha256sum --check --strict >&2
session="$(mktemp -d "$root/sessions/run.XXXXXXXX")"
trap 'rm -rf -- "$session"' EXIT
tar -xJf "$path" -C "$session"
bin="$session/blender-$version-linux-x64/blender"
test -x "$bin"
mkdir -p "$session/user/scripts" "$session/user/config" "$session/user/datafiles"
# Shell-quoted exports for local use; GitHub env file uses raw values.
{
 printf 'export GL_RUNTIME_SESSION=%q\n' "$session"
 printf 'export BLENDER_PATH=%q\n' "$bin"
 printf 'export BLENDER_USER_SCRIPTS=%q\n' "$session/user/scripts"
 printf 'export BLENDER_USER_CONFIG=%q\n' "$session/user/config"
 printf 'export BLENDER_USER_DATAFILES=%q\n' "$session/user/datafiles"
} > "$session/env.sh"
if [[ -n "${GITHUB_ENV:-}" ]]; then
 for value in "$session" "$bin"; do [[ "$value" != *$'\n'* ]]; done
 {
  printf 'GL_RUNTIME_SESSION=%s\n' "$session"
  printf 'BLENDER_PATH=%s\n' "$bin"
  printf 'BLENDER_USER_SCRIPTS=%s\n' "$session/user/scripts"
  printf 'BLENDER_USER_CONFIG=%s\n' "$session/user/config"
  printf 'BLENDER_USER_DATAFILES=%s\n' "$session/user/datafiles"
 } >> "$GITHUB_ENV"
fi
trap - EXIT
flock -u 9
printf '%s\n' "$session/env.sh"
