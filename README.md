<div align="center">

# 🎃 PUMPKO 3.0


**You picked a pumpkin. He came home with you.**

A horror adventure for your BBS. A new one every month of the year.

by StingRay (Jerry Reed), A-Net Online BBS

![He's glad you came](docs/images/lobby.png)

</div>

It's dark, your lantern is running out of oil, and something in a pumpkin mask is
breathing right behind you. Except it isn't a mask.

In 3.0 you walk the patch yourself. You look for a stone face that knows a riddle,
because it has the key. You look for the gate, and there's always something standing
behind it. And the whole time HE is out there looking for you. You can't kill him. You
can hide. Mind what's already hiding in there.

| | |
|---|---|
| ![Walking](docs/images/walk.png) | ![A boss](docs/images/boss.png) |
| **Walk, hide, fight.** Traps, hollow walls, chests that bite, a car with something asleep in the trunk. | **96 bosses.** Each one tells you what it's about to do. If you listen, you live. |
| ![Found you](docs/images/scare.png) | ![The Curse](docs/images/curse.png) |
| **He hunts you.** When you hear breathing, he's close. | **Three dailies:** a nightmare, a hunt and a curse. The same for everybody, on every BBS. |

## Twelve months, and he dresses for all of them

![All twelve](docs/images/months.png)

Every month has its own story, eight places, eight bosses, monsters, riddles, pictures
and words, and it changes by itself on the first. Every month is as hard as every other,
so the scores share one board. And some nights of the year aren't like the others.
Friday the 13th is one. We're not telling you the rest.

| Month | Story | Month | Story |
|---|---|---|---|
| January | The Frozen Midnight | July | The Firework Rebellion |
| February | The Heartbreak Engine | August | The Undertow Arcade |
| March | The Stolen Spring | September | The Bell After Dark |
| April | The Storm-Egg Heist | October | A Halloween Nightmare |
| May | The Thorn Queen | November | The Feast of Shadows |
| June | The Sun That Would Not Set | December | The Midnight Sleigh |

## What's in it

- **HD pictures, jump scares, music and sound** in SyncTERM and RGTerm (HD from
  SyncTERM 1.10, music from 2.0). Everybody else gets
  half-block art in 16, 256 or 24-bit color, down to a plain ANSI terminal.
- Keyboard, **mouse** and **gamepad**.
- Five kinds of people to be: Carver, Warden, Alchemist, Scout and Medium.
- **Saved nights.** Hang up in the middle and it's there when you call back.
- **InterBBS scores** for the stories and each daily, and a chat lobby shared with
  callers of other A-Net games. Both are up to you.
- No settings that make it easier: every BBS plays the same game.
- Built on [OpenDoors](https://github.com/RealDeuce/OpenDoors): DOOR32.SYS and every other
  drop file it understands. Windows 32- and 64-bit, Linux x86-64, Raspberry Pi (ARM64),
  FreeBSD and macOS.

## Putting it on your BBS

Get the zip for your system from the
[releases](https://github.com/anetonline/pumpko/releases) and unzip it. On Windows run
`PUMPKO-SETUP.exe`, on everything else `sh INSTALL.sh`. Then
[docs/INSTALL.txt](docs/INSTALL.txt) has the settings for Synchronet, Mystic, ENiGMA½ and
others. To look at it without a BBS: `./PUMPKO -L`

**From 1.x or 2.0:** install into the folder PUMPKO is in now. Your players, settings, hub
credentials and old scores stay, and nothing on your menu has to change. The old scores
are "Classic" now, and the new game starts with clean boards.

**Updates:** run `PUMPKO-UPDATE` in the door's folder. It gets the newest release from right
here, checks A-Net's signature on it, keeps a copy of what it replaces and leaves your data
alone. With `--auto` it doesn't ask, so it can run at night by itself.

| Document | For |
|---|---|
| [INSTALL.txt](docs/INSTALL.txt) | setting up the door on your BBS |
| [SYSOP-GUIDE.txt](docs/SYSOP-GUIDE.txt) | commands, files, the calendar |
| [PLAYING.txt](docs/PLAYING.txt) | players: how to stay alive |
| [INTERBBS-SCORES.txt](docs/INTERBBS-SCORES.txt), [SHARED-CHAT.txt](docs/SHARED-CHAT.txt) | sharing with other BBSes |
| [ONLINE-UPDATES.txt](docs/ONLINE-UPDATES.txt) | the updater |
| [RELEASE-NOTES.txt](docs/RELEASE-NOTES.txt) | what's new |
| [BUILDING.md](docs/BUILDING.md) | building from source |

Found something broken? Open an issue with your PUMPKO version, system, BBS software and
terminal. Never include credential JSON files, shared secrets, or private signing keys in
an issue or commit.

## Credits

PUMPKO, since the first haunted patch: StingRay / Jerry Reed, A-Net Online BBS.
OpenDoors: Brian Pirie, Deuce and contributors, under the GNU LGPL 2.1
(`docs/OPENDOORS-LICENSE.txt`); the source it was built with is in this repository. All art,
music and sounds were made for this game. MIT license.
