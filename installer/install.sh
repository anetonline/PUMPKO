#!/bin/sh
# Installs PUMPKO, or brings an older one up to date:
#   install.sh                asks where, and what your BBS is called
#   install.sh --update DIR   what the updater runs: no questions
# Settings, players, scores and credentials that are there stay as they are.
# Nothing is ever deleted but the one new file that was being written.
set -eu
GAME=PUMPKO
low=pumpko
ROOT=$(cd "$(dirname "$0")/.." && pwd)
die() { printf '%s\n' "$*" >&2; exit 1; }
busy() {
    if command -v ps >/dev/null; then ps -A -o comm= | sed 's|.*/||' | grep -qx -e "$GAME" -e "$low"
    else cat /proc/[0-9]*/comm 2>/dev/null | grep -qx -e "$GAME" -e "$low"; fi
}
if [ "${1:-}" = --update ]; then
    DEST=${2:?which folder}
    [ -f "$DEST/pumpko.json" ] || die "$DEST isn't a $GAME folder."
    asked=0
else
    echo "$GAME $(cat "$ROOT/release.version")"; echo
    d=/sbbs/xtrn/PUMPKO; [ -d /sbbs ] || d=$HOME/PUMPKO
    printf 'Folder to install in (if you have it already, the one it is in) [%s]: ' "$d"; read -r DEST || exit 1
    DEST=${DEST:-$d}
    asked=1
fi
case $DEST in /) die "Not there.";; /*) ;; *) die "The folder's whole path, please, from / on.";; esac
[ ! -L "$DEST/docs" ] && [ ! -L "$DEST/art" ] || die "docs or art is a link to somewhere else: not touched."
[ $asked = 0 ] || ! busy || die "Somebody is playing. Run this again when they're done."
up=$DEST; while [ ! -d "$up" ]; do up=$(dirname "$up"); done
OWNER=$(ls -ldn "$up" | awk '{ print $3 ":" $4 }')          # as root, what's made here is the BBS's, not root's
mine() { [ "$(id -u)" != 0 ] || chown "$OWNER" "$@" 2>/dev/null || :; }
new=1; [ ! -f "$DEST/pumpko.json" ] || new=0
for d in "$DEST" "$DEST/docs" "$DEST/art" "$DEST/data"; do [ -d "$d" ] || { mkdir -p "$d" && mine "$d"; }; done
BACKUP=
WRITING=
LIST=$(cd "$ROOT" && find . -type f ! -path './installer/*' | sed 's|^\./||' | sort)
undo() {
    trap - EXIT
    [ -z "$WRITING" ] || rm -f -- "$WRITING"
    [ -z "$BACKUP" ] || for r in $LIST; do [ ! -f "$BACKUP/$r" ] || cp -p "$BACKUP/$r" "$DEST/$r"; done
    die "It didn't work. What was there is there again."
}
trap undo EXIT
trap 'exit 1' HUP INT TERM
for r in $LIST; do
    t=$DEST/$r
    [ ! -L "$t" ] && [ ! -d "$t" ] || { echo "$t isn't a plain file." >&2; exit 1; }
    if [ -f "$t" ]; then
        ! cmp -s "$ROOT/$r" "$t" || continue
        if [ -z "$BACKUP" ]; then BACKUP=$(mktemp -d "$DEST/update-backup.XXXXXXXX"); mine "$BACKUP"; fi
        mkdir -p "$(dirname "$BACKUP/$r")"; cp -p "$t" "$BACKUP/$r"
    fi
    WRITING=$t.new.$$
    cp "$ROOT/$r" "$WRITING"
    case $r in PUMPKO|PUMPKO-UPDATE) chmod 755 "$WRITING";; *) chmod 644 "$WRITING";; esac
    mine "$WRITING"
    mv -f "$WRITING" "$t"
    WRITING=
done
trap - EXIT
[ -z "$BACKUP" ] || echo "What was replaced is in $BACKUP"
if [ $asked = 0 ]; then echo "Your settings, players and scores are as they were."; exit 0; fi
if [ $new = 1 ]; then
    (cd "$DEST" && ./PUMPKO --setup) || echo "That wasn't finished: run ./PUMPKO --setup in $DEST later."
    for f in pumpko.json scores.json chat.json; do [ ! -f "$DEST/$f" ] || mine "$DEST/$f"; done
else echo "Your settings, players and scores are as they were. To change the settings: ./PUMPKO --setup"; fi
echo
echo "Done. $DEST/docs/INSTALL.txt tells how to put it on your BBS."
