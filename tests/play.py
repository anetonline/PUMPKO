#!/usr/bin/env python3
"""Calls the door over a socket, the way a BBS does, and plays it.

    tests/play.py pumpko                     plain ANSI: a new player, every page, a
                                             night put aside and taken up, hang-ups;
                                             a player from 2.0; HD in every cell size;
                                             without the art file
    OLD=path/to/2.0/pumpko-linux-x64 ...     makes that player with 2.0 itself

HD is tested by answering the way SyncTERM 2.0 does.  Anything before the
program is run as a prefix: tests/play.py arch -x86_64 ./pumpko
A Windows build with tests/wine_caller.c linked in: tests/play.py wine pumpko.exe"""
import atexit, contextlib, glob, io, os, re, select, shutil, socket, subprocess, sys, tempfile, time

APC, ST = b"\x1b_SyncTERM:", b"\x1b\\"
REV, VER = (b"1;333", b"RGTERM v1.17 (Linux)") if os.environ.get("PLAY_AS") == "rgterm" else (b"1;332", b"SyncTERM 1.10a") if os.environ.get("PLAY_AS") == "1.10" else (b"2;0", b"SyncTERM 2.0")      # who answers


class Call:
    def __init__(self, cmd, hd=None, name="Tester", env=None):
        self.dir = tempfile.mkdtemp(prefix="pumpko-play-")
        self.cwd = self.dir
        if hd:                                        # and from a long path: OpenDoors has room for 59 characters
            self.cwd = os.path.join(self.dir, "a-folder-with-a-long-name-" * 3)
            os.mkdir(self.cwd)
        self.name = name
        self.hd, self.raw, self.new, self.held, self.files = hd, b"", b"", b"", set()
        self.grid, self.x, self.y, self.seen = [[" "] * 80 for _ in range(25)], 0, 0, 0
        lis = socket.create_server(("127.0.0.1", 0))
        if cmd[0] == "wine":                          # tests/wine_caller.c in the program makes the call itself
            lis.settimeout(60)
            self.p = subprocess.Popen(cmd + ["-D", "door32.sys"], cwd=self.cwd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                      env=dict(os.environ, T_PORT=str(lis.getsockname()[1]), T_NAME=name, **(env or {})))
            self.s, _ = lis.accept()
            lis.close()
            return
        self.s = socket.create_connection(lis.getsockname())
        door, _ = lis.accept()
        lis.close()
        with open(os.path.join(self.cwd, "door32.sys"), "w") as f:
            f.write("2\n%d\n38400\nTEST\n1\n%s\n%s\n100\n120\n1\n1\n" % (door.fileno(), name, name))
        door.set_inheritable(True)                    # Windows has no pass_fds
        self.p = subprocess.Popen(cmd + ["-D", "door32.sys"], cwd=self.cwd, env=dict(os.environ, **(env or {})),
                                  **({"close_fds": False} if os.name == "nt" else {"pass_fds": (door.fileno(),)}))
        door.close()

    def answer(self, d):
        """what SyncTERM 2.0 (or, without hd, a plain ANSI terminal) replies"""
        self.held += d
        out = b""
        while True:
            m = re.search(rb"\x1b\[([<>=?]?)([0-9;]*)([a-zA-Z])|\x1b_(.*?)\x1b\\", self.held, re.S)
            a = self.held.find(b"\x1b_")
            if a >= 0 and (not m or a < m.start()):
                self.held = self.held[a:]             # an APC still arriving
                break
            if not m:
                self.held = self.held[-40:]
                break
            pre, arg, end, apc = m.groups()
            self.held = self.held[m.end():]
            if end == b"n" and arg == b"6":
                out += b"\x1b[1;1R"
            elif end == b"n" and arg == b"5":
                out += b"\x1b[0n"
            elif not self.hd:
                continue
            elif end == b"c" and pre == b"":
                out += b"\x1b[=67;84;101;114;109;%sc" % REV
            elif end == b"c" and pre == b"<":
                out += b"\x1b[<0;1;2;3;4;6;7c"
            elif end == b"n" and pre == b"=" and arg == b"3":
                out += b"\x1b[=3;%d;%dn" % (self.hd[1], self.hd[0])
            elif end == b"t" and arg == b"16":
                if VER != b"SyncTERM 1.10a":               # it has no answer to this one
                    out += b"\x1b[6;%d;%dt" % (self.hd[1], self.hd[0])
            elif apc and apc.startswith(b"SyncTERM:"):
                part = apc.split(b";")
                if apc == b"SyncTERM:VER":
                    out += APC + b"VER;" + VER + ST
                elif apc == b"SyncTERM:Q;JXL":
                    out += b"\x1b[=1;1-n"
                elif apc == b"SyncTERM:Q;midi":
                    out += b"\x1b[=7;102;1n"
                elif apc == b"SyncTERM:Q;libsndfile":
                    out += b"\x1b[=7;100;1n"
                elif part[0] == b"SyncTERM:C" and part[1] == b"L":
                    have = [n for n in self.files if n == part[2]]
                    out += APC + b"C;L\n" + b"".join(n + b"\tx\n" for n in have) + ST
                elif part[0] == b"SyncTERM:C" and part[1] == b"S":
                    self.files.add(part[2])
        if out:
            self.s.sendall(out)

    def until(self, want, secs, what):
        """read until want (a regex on the text, or a function) is there"""
        end = time.time() + secs
        while time.time() < end:
            if select.select([self.s], [], [], 0.1)[0]:
                try:
                    d = self.s.recv(65536)
                except OSError:
                    d = b""
                if not d:
                    self.fail("%s: the door hung up" % what)
                self.raw += d
                assert not VER.startswith(b"RGTERM") or b"\x1bP" not in self.raw[-len(d) - 1:], "RGTerm runs a macro by itself: half a command spills on the screen"
                self.new += d
                self.answer(d)
            if want() if callable(want) else re.search(want, self.text()):
                print("  ok:", what, flush=True)
                return
        self.fail("%s: not within %d seconds" % (what, secs))

    def text(self):
        """what's on the caller's screen: the door only sends what changed"""
        d = re.sub(rb"\x1b[_P].*?\x1b\\|\x1b\[[0-9]+\*z[0-9]+;DY=[0-9]+\x1b\\", b"", self.raw[self.seen:], flags=re.S)
        cut = d.rfind(b"\x1b")                         # an escape still arriving waits for the next look
        if cut >= 0 and not re.match(rb"\x1b\[[0-9;?=<>*]*[A-Za-z@]", d[cut:]):
            return " ".join(" ".join(r) for r in self.rows())
        self.seen = len(self.raw)
        for m in re.finditer(rb"\x1b\[([0-9;?=<>*]*)([A-Za-z@])|([^\x1b])", d, re.S):
            arg, end, ch = m.groups()
            if ch is None:
                n = [int(v) if v.isdigit() else 0 for v in arg.split(b";")]
                a = max(1, n[0])
                if end in b"Hf":
                    self.y, self.x = a - 1, (max(1, n[1]) if len(n) > 1 else 1) - 1
                elif end == b"C":
                    self.x += a
                elif end == b"D":
                    self.x = max(0, self.x - a)
                elif end == b"A":
                    self.y = max(0, self.y - a)
                elif end == b"B":
                    self.y += a
                elif end == b"J":
                    self.grid = [[" "] * 80 for _ in range(25)]
                elif end == b"K" and self.y < 25:
                    self.grid[self.y][self.x:] = [" "] * (80 - min(80, self.x))
            elif ch == b"\r":
                self.x = 0
            elif ch == b"\n":
                self.y += 1
            elif ch >= b" ":
                if self.x < 80 and self.y < 25:
                    self.grid[self.y][self.x] = ch.decode("cp437")
                self.x += 1
        return " ".join(" ".join(r) for r in self.rows())

    def rows(self):
        return ["".join(r).split() for r in self.grid]

    def key(self, k):
        self.new = b""
        self.s.sendall(k)

    def fail(self, why):
        print("FAILED:", why, "| program:", self.p.poll(), "\n last text:", self.text()[-1500:], flush=True)
        self.p.kill()
        sys.exit(1)

    def hang_up(self):
        self.s.close()
        try:
            rc = self.p.wait(20)
        except subprocess.TimeoutExpired:
            self.fail("still running 20 seconds after the caller hung up")
        if rc < 0 or rc > 255:
            self.fail("killed by signal %d, or crashed, after the caller hung up" % -rc)
        print("  ok: ends after a hang-up, exit code", rc, flush=True)
        shutil.rmtree(self.dir, ignore_errors=True)

    def enter(self):
        self.until("carve on the stone|New night|kept your place", 40, "the door opens")
        if "carve on" in self.text():
            self.key(self.name.encode())
            time.sleep(1)
            self.key(b"\r")
            self.until("BEFORE TONIGHT", 10, "who were you")
            self.key(b"4")
            self.until("New night|kept your place", 40, "the lobby")

    def night(self):
        self.key(b"n")
        self.until("Enter goes on|is gone, then", 40, "a new night")
        if "is gone" in self.text():
            self.key(b"y")
            self.until("Enter goes on", 40, "a new night, the old one gone")
        self.key(b"q")
        self.until("Sanity .*Stage 1", 40, "the first place")


def saves(ext):
    return glob.glob(os.path.join(data, "saves", "*." + ext))


cmd = sys.argv[1:]
if not cmd:
    sys.exit(__doc__)
here = os.path.dirname(os.path.abspath(cmd[-1]))
art = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "art")
home = tempfile.mkdtemp(prefix="pumpko-home-")          # the door keeps its data beside the program
atexit.register(shutil.rmtree, home, ignore_errors=True)
shutil.copytree(art, os.path.join(home, "art"))
cmd[-1] = shutil.copy2(cmd[-1], home)
data = os.path.join(home, "data")
print(subprocess.run(cmd + ["--version"], check=True, capture_output=True, text=True).stdout.strip(), flush=True)

print("plain ANSI")
c = Call(cmd)
c.enter()
for key, want, back in ((b"s", "NAMES ON THE STONES.*Nobody|NAMES ON THE STONES.*No names", b"q"), (b"h", "HOW TO STAY ALIVE", b"q"), (b"o", "OPTIONS.*Display", b"q")):
    c.key(key)
    c.until(want, 10, want.split(".")[0])
    c.key(back)
    c.until("New night|kept your place", 10, "the lobby again")
c.night()
for way in b"wasd":                                   # something may stand in the way
    c.key(bytes([way]))
    end = time.time() + 2
    while time.time() < end and len(c.new) <= 200:
        with contextlib.redirect_stdout(io.StringIO()):
            c.until(lambda: True, 1, "")
    if len(c.new) > 200:
        break
    print("  (not that way: %c)" % way, flush=True)
c.until(lambda: len(c.new) > 200, 1, "it moves")
c.key(b"f")
c.until("Flares 0", 10, "a flare")
c.key(b"p")
c.until("PAUSED", 10, "paused")
c.key(b" ")
time.sleep(1)
c.key(b"q")
c.until("Leave", 10, "asks before it leaves")
c.key(b"s")
c.until("kept your place", 10, "the night is put aside")
if len(saves("sav")) != 1 or saves("bak"):
    c.fail("not one save: %s" % os.listdir(os.path.join(data, "saves")))
c.key(b"g")
c.until("Sanity .*Flares 0.*Stage 1", 10, "it goes on, the flare still gone")
if saves("sav"):
    c.fail("the save is still there to be used twice")
if b"\x1b_" in c.raw:
    c.fail("sent SyncTERM codes to a plain terminal")
c.hang_up()
if len(saves("sav")) != 1:
    sys.exit("FAILED: the night was not kept after a hang-up")
print("  ok: the night was kept after the hang-up")
c = Call(cmd)
c.enter()
c.until("kept your place", 5, "it's offered on the next call")
c.night()
c.key(b"q")
c.until("Leave", 10, "asks")
c.key(b"y")
c.until("YOU RAN.*Score.*Any key", 10, "given up")
c.key(b" ")
c.until("New night|kept your place", 10, "the lobby")
if saves("sav") or saves("bak"):
    c.fail("a finished night is still there")
c.key(b"q")
c.until("LEAVING SO SOON", 10, "goodbye")
if c.p.wait(15):
    c.fail("exit code %d" % c.p.returncode)
print("  ok: a clean exit")

print("the dailies")
c = Call(cmd, name="Dreamer")
c.enter()
c.key(b"d")
c.until("Nightmare waiting for you", 10, "the three dailies")
c.key(b"1")
c.until("close your eyes|Enter goes on", 10, "tonight's nightmare begins")
if "close your eyes" not in c.text():                 # a holiday: it says so first
    c.key(b"q")
    c.until("close your eyes", 10, "after the holiday's page")
c.key(b"q")
c.until("THE DAILY NIGHTMARE", 20, "in the nightmare")
c.key(b"f")
c.until("Flares [01] ", 10, "a flare used")
flares = re.search(r"Flares (\d)", c.text()).group(1)
two = Call(cmd, name="Dreamer")
two.enter()
two.key(b"d")
two.until("Nightmare begun", 10, "the same player on another node")
two.key(b"1")
two.until("hasn't let go of you", 10, "gets no second nightmare")
two.hang_up()
c.hang_up()
c = Call(cmd, name="Dreamer")
c.enter()
c.key(b"d")
c.until("Nightmare begun: go on", 10, "after a dropped call")
c.key(b"1")
c.until("THE DAILY NIGHTMARE", 20, "it goes on where it was")
if "Flares " + flares not in c.text():
    c.fail("the flare came back")
c.key(b"q")
c.until("Leave", 10, "asks")
c.key(b"y")
c.until("YOU PINCH YOURSELF.*Score.*Any key", 10, "given up")
c.key(b" ")
c.until("Nightmare done", 10, "it's used up")
c.key(b"1")
c.until("can't have it twice", 10, "no second try")
c.key(b"2")
c.until("No gate tonight|Enter goes on", 10, "the hunt")
if "No gate tonight" not in c.text():
    c.key(b"q")
    c.until("No gate tonight", 10, "after the holiday's page")
c.key(b"q")
c.until("THE DAILY HUNT", 20, "running")
time.sleep(5)
c.hang_up()
c = Call(cmd, name="Dreamer")
c.enter()
c.key(b"d")
time.sleep(1)
c.key(b"3")
c.until("dead are listening", 10, "the seance")
c.key(b"zzzzz\r")
c.until("Nobody blew", 10, "a wrong word")
c.key(b"zzzzz\r")
c.until("asked that already", 10, "the same one again costs nothing")
c.hang_up()
c = Call(cmd, name="Dreamer")
c.enter()
c.key(b"d")
time.sleep(1)
c.key(b"3")
c.until("Z Z Z Z Z", 10, "after a dropped call the question is still asked")
for w in (b"zzzza", b"zzzzb", b"zzzzd", b"zzzzf", b"zzzzg"):
    c.key(w + b"\r")                          # as fast as they come: none may get lost
c.until("It was .[A-Z]{5}.*Any key", 20, "all the candles are out")
c.key(b" ")
c.until("Curse done", 10, "used up")
c.key(b"3")
c.until("won't talk to you again", 10, "no second try")
c.key(b"q")
time.sleep(1)
c.key(b"s")
c.until("NAMES ON THE STONES", 10, "the scores")
c.key(b"c")
c.until("how many candles", 10, "the Curse's board")
c.hang_up()

print("a player from 1.x or 2.0")
old = os.environ.get("OLD")
if old:
    was = os.path.join(home, "was")
    shutil.copytree(os.path.dirname(os.path.abspath(old)), was)
    c = Call([os.path.join(was, os.path.basename(old))], name="Old Timer")
    c.until("SILENT", 20, "2.0 asks about sound")
    c.key(b"n")
    time.sleep(1.5)
    c.until("(?i)handle|name", 20, "2.0 asks for a name")
    for k in (b"|12Rot|14ten", b"\r", b"y", b"f", b"3"):
        time.sleep(1.5)
        c.key(k)
    time.sleep(2)
    c.p.kill()
    made = glob.glob(was + "/**/profile-*.tsv", recursive=True)
    if len(made) != 1:
        c.fail("2.0 made no profile")
    print("  2.0 wrote", os.path.basename(made[0]), open(made[0]).read().strip())
    shutil.copy2(made[0], data)
    c = Call(cmd, name="Old Timer")
    c.until("Rotten the Alchemist", 40, "still who they were")
    c.hang_up()
else:
    print("  (skipped: OLD isn't set)")

print("HD")
for cell in () if VER == b"SyncTERM 1.10a" else ((8, 16), (9, 16), (8, 14), (8, 8)):      # there HD is only for who picks it
    c = Call(cmd, hd=cell, name="Hd%dx%d" % cell)
    c.enter()
    c.night()
    c.until(lambda: b"P;Paste;B=1" in c.raw and c.files, 20, "%dx%d: pictures and sprites" % cell)
    c.hang_up()
c = Call(cmd, hd=(8, 12), name="Odd")
c.enter()
c.night()
c.hang_up()
shutil.rmtree(os.path.join(home, "art"))
c = Call(cmd, hd=(8, 16), name="Noart")
c.enter()
c.key(b"o")
if VER == b"SyncTERM 1.10a":                               # Auto leaves HD alone there: pick it
    for _ in range(4):
        time.sleep(.5)
        c.key(b"d")
c.until("sysop needs to copy", 10, "without the art file it says why")
c.key(b"q")
time.sleep(1)
c.night()
c.hang_up()
print("PASS play")
