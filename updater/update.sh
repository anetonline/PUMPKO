#!/bin/sh
# __GAME__-UPDATE: brings the door up to date from its GitHub releases.
#   ./__GAME__-UPDATE           asks before it installs anything
#   ./__GAME__-UPDATE --check   only says whether there's a newer one
#   ./__GAME__-UPDATE --auto    doesn't ask: for cron, or a nightly event
# Nothing is installed unless the release is signed by A-Net and what came
# down is what was signed.  Your settings, players and scores aren't touched,
# and what's replaced is kept in update-backup.*
set -eu
GAME=__GAME__
REPO=__REPO__
PLATFORM=__PLATFORM__
BASE=https://github.com/$REPO/releases
low=$(printf %s "$GAME" | tr '[:upper:]' '[:lower:]')
DEST=$(cd "$(dirname "$0")" && pwd -P)
MODE=${1:-ask}
case $MODE in ask|--check|--auto) ;; *) echo "Usage: $0 [--check | --auto]"; exit 2;; esac
say() { printf '%s\n' "$*"; }
die() { printf '%s\n' "$*" "Nothing was changed." >&2; exit 1; }
CURRENT=$(cat "$DEST/release.version" 2>/dev/null || echo 0.0.0)
number() { printf '%s\n' "$1" | grep -Eqx '[0-9]{1,4}\.[0-9]{1,4}\.[0-9]{1,4}'; }
number "$CURRENT" || CURRENT=0.0.0
for t in openssl tar awk; do command -v $t >/dev/null || die "The updater needs $t."; done
TMP=$(mktemp -d "${TMPDIR:-/tmp}/$low-update.XXXXXXXX")
GATE=$DEST/.$low-maintenance
gated=0
finish() {
    for f in key.pem release.txt release.sig package install.sh; do rm -f -- "$TMP/$f"; done
    rmdir "$TMP" 2>/dev/null || :
    [ $gated = 0 ] || rm -f -- "$GATE"
}
trap finish EXIT
trap 'exit 1' HUP INT TERM
cat > "$TMP/key.pem" <<'KEY'
__PUBLIC_KEY__
KEY
get() {                                    # address, file, most bytes
    if command -v curl >/dev/null; then curl -q --fail --silent --show-error --location --proto '=https' --connect-timeout 15 --speed-limit 500 --speed-time 60 --max-filesize "$3" --output "$2" "$1"
    elif command -v fetch >/dev/null; then fetch -q -T 60 -o "$2" "$1"
    else die "The updater needs curl."; fi
}
hash_of() { if command -v sha256sum >/dev/null; then sha256sum "$1"; elif command -v shasum >/dev/null; then shasum -a 256 "$1"; else sha256 -r "$1"; fi | cut -c1-64; }
newer() { awk -v a="$1" -v b="$2" 'BEGIN { split(a, x, "."); split(b, y, "."); for (i = 1; i <= 3; i++) if (x[i] + 0 != y[i] + 0) exit !(x[i] + 0 > y[i] + 0); exit 1 }'; }
busy() {
    if command -v ps >/dev/null; then ps -A -o comm= | sed 's|.*/||' | grep -qx -e "$GAME" -e "$low"
    else cat /proc/[0-9]*/comm 2>/dev/null | grep -qx -e "$GAME" -e "$low"; fi
}
[ "$MODE" = --auto ] || say "$GAME $CURRENT - looking for a newer one..."
get "$BASE/latest/download/release.txt" "$TMP/release.txt" 16384 && get "$BASE/latest/download/release.sig" "$TMP/release.sig" 1024 || die "Can't get the release list from GitHub."
openssl dgst -sha256 -verify "$TMP/key.pem" -signature "$TMP/release.sig" "$TMP/release.txt" >/dev/null 2>&1 || die "The release isn't signed by A-Net."
# from here on it's what A-Net signed; it's still only read, never run
field() { awk -v k="$1" 'index($0, k "=") == 1 { print substr($0, length(k) + 2); exit }' "$TMP/release.txt"; }
[ "$(field game)" = "$low" ] || die "That release is of another game."
NEW=$(field version); number "$NEW" || die "The release list isn't right."
if ! newer "$NEW" "$CURRENT"; then [ "$MODE" = --auto ] || say "You have the newest."; exit 0; fi
say "$GAME $NEW is out. You have $CURRENT."
say "$(field notes)"
[ "$MODE" != --check ] || exit 0
set -- $(field "$PLATFORM")                # file, size, sha256, where the installer is in it, how long it is
[ $# = 5 ] || die "It isn't there for $PLATFORM yet."
printf '%s\n' "$1" | grep -Eqx '[A-Za-z0-9._-]+' && printf '%s\n' "$3" | grep -Eqx '[0-9a-f]{64}' && printf '%s\n' "$2$4$5" | grep -Eqx '[0-9]+' || die "The release list isn't right."
[ -w "$DEST" ] || die "This account can't write in $DEST."
if [ "$MODE" = ask ]; then
    printf 'Install it now? Y/N [N]: '; read -r answer || answer=
    case $answer in Y|y) ;; *) say "Not now, then."; exit 0;; esac
fi
say "Getting $1 ($(($2 / 1048576)) MB)..."
get "$BASE/download/v$NEW/$1" "$TMP/package" "$2" || die "The download failed."
[ "$(wc -c < "$TMP/package" | tr -d ' ')" = "$2" ] && [ "$(hash_of "$TMP/package")" = "$3" ] || die "What came down isn't what was signed."
tail -c +$(($4 + 1)) "$TMP/package" | head -c "$5" > "$TMP/install.sh"
[ "$(wc -c < "$TMP/install.sh" | tr -d ' ')" = "$5" ] || die "Can't write the installer. Is the disk full?"
# new callers are told to come back later; then nobody may be left inside
(set -C; echo "The sysop is updating" > "$GATE") 2>/dev/null || die "Another update is running. If it isn't, remove $GATE"
gated=1
if busy; then say "Somebody is playing. Try again when they're done."; exit 0; fi
sh "$TMP/install.sh" --update "$DEST" || die "The installer couldn't do it."
say "$GAME is now $NEW."
