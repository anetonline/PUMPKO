# Building PUMPKO

C99 with CMake. OpenDoors 6.5.0 is in `third_party/OpenDoors` (with one fix, already
applied: `patches/opendoors-send-stall.patch`) and is built along.

    cmake -S . -B build && cmake --build build

## A release, from Linux

    util/build_all.sh                     Linux x64, Pi ARM64, Windows x86 and x64
    util/make_release.py --sign KEY.pem   packages, source, release.txt and release.sig

This needs `gcc`, `gcc-aarch64-linux-gnu`, `gcc-mingw-w64`, `cmake`, `openssl` and
Python 3. The version is in `src/version.h`, and the line the updater shows in
`updater/notes.txt`.

The FreeBSD and macOS programs are built and played by GitHub
(`.github/workflows/build.yml`). To package them too, before `make_release.py`:

    gh run download RUN_ID -n pumpko-freebsd -D build-freebsd
    gh run download RUN_ID -n pumpko-macos -D build-macos

Everything in `releases/v<version>/` goes on a GitHub release tagged `v<version>`.
`PUMPKO-UPDATE` reads `release.txt` and `release.sig` from the latest one. The key
isn't in this repository and must never be; its public half is `updater/release-public.pem`.

## Tests

    cmake -S . -B build-test -DPK_TESTING=ON && cmake --build build-test
    ctest --test-dir build-test --output-on-failure    robots play the rules
    tests/play.py build-static/pumpko                  plays it over a socket, like a BBS
    tests/test_update.py                               the installer and the updater
    tests/test_scores.py PUMPKO DRIVER scorehub.py     the scores, against a hub

## Things that matter

- Windows must link `OpenDoors::StaticConsole` (CMakeLists.txt does).
- The world's rules (`world.c`), a boss fight (`fight.c`) and the Curse (`curse.c`) know
  nothing of the screen. Their structs have no pointers: they are the saved game. Raise
  `SAVE_VERSION` in `src/saves.h` when one changes.
- Every random number of a night comes from its own seed. The dailies depend on that.
- Every month is as hard as every other, because they share a board: `tests/test_months.c`
  holds each one against October.
- A player is `data/profile-<hash of the caller's ID>.tsv`, as in 1.x and 2.0.

## A month

`src/month_MM.c` has the words. `tools/<month>.py` has the places, `<month>_who.py` the lobby,
the scare and the monsters, `<month>_bosses.py` the bosses. `tools/make_art.py MM` makes
`src/art_MM.c` and `art/pumpko-MM.art` of them; a normal build doesn't need that. It takes
Python 3 with NumPy and Pillow, and `cjxl` from libjxl. `make_music.py` and `make_sounds.py`
are the rest.
