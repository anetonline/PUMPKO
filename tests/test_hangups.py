#!/usr/bin/env python3
"""Lines dropped at the worst moment, and two nodes at once: nothing may pay twice.

    cmake -S . -B build-dev -DPK_DEV=ON && cmake --build build-dev
    tests/test_hangups.py build-dev/pumpko       (needs the shortcut keys of PK_DEV)"""
import contextlib, io, os, re, sys, time
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "play.py")
exec(compile(open(__file__).read().split('print("plain ANSI")')[0], "play.py", "exec"))

def look(c):
    """whatever has arrived, without a word about it"""
    with contextlib.redirect_stdout(io.StringIO()): c.until(lambda: True, 1, "")
    return c.text()
def kept(c):
    time.sleep(1)
    m = re.search(r"Night put aside at (\d+)", look(c))
    return int(m.group(1)) if m else None
def call(name):
    c = Call(cmd, name=name); c.enter(); return c
def turns(c, keys, turns=40):
    """to the page after the fight"""
    for _ in range(turns):
        c.until("Stamina|Any key goes on", 40, "the boss's turn, or over")
        if "Any key goes on" in c.text(): return
        for k in keys: c.key(k); time.sleep(.3)
        for _ in range(60):
            time.sleep(.1); now = look(c)
            if "Any key goes on" in now: return
            if "Stamina" in now: break
    c.fail("the fight never ended")

print("a boss pays once")
c = call("Farmer"); c.night(); c.key(b"3"); turns(c, (b"0", b"1")); c.hang_up()
c = call("Farmer"); before = kept(c); c.key(b"g")
c.until("Any key goes on", 30, "after the dropped line the fight is over"); c.hang_up()
c = call("Farmer")
if kept(c) != before: c.fail("the score went from %s to %s" % (before, kept(c)))
c.key(b"g"); c.until("Any key goes on", 30, "still over"); c.key(b" "); c.until("Enter goes on", 30, "and the night goes on"); c.key(b"q"); c.until("Stage 2", 40, "at the next place")
time.sleep(1); c.hang_up()
c = call("Farmer"); after = kept(c)
if not after or not before + 250 < after < before + 1500: c.fail("paid %s, then %s" % (before, after))
print("  ok: paid once: %d, then %d" % (before, after)); c.hang_up()

print("the dead stay dead")
c = call("Victim"); c.night(); c.key(b"3"); turns(c, (b"6",)); c.hang_up()
c = call("Victim"); c.key(b"g"); c.until("Any key goes on", 30, "the lost fight"); c.key(b" "); c.until("HE KEPT YOU.*Score", 30, "and the end of the night"); time.sleep(1.5); c.key(b" ")
c.until("New night", 20, "the lobby")
if kept(c) is not None: c.fail("a dead night was kept")
c.hang_up()

print("one curse, two nodes")
a = call("Medium"); a.key(b"d"); time.sleep(1); a.key(b"3"); a.until("dead are listening", 20, "the first node asks")
b = call("Medium"); b.key(b"d"); time.sleep(1); b.key(b"3"); b.until("dead are listening", 20, "the second node, too")
for w in (b"zzzza", b"zzzzb", b"zzzzd"): b.key(w + b"\r"); time.sleep(1)
b.until("Z Z Z Z D", 10, "the second node learns something")
a.key(b"ghost\r"); a.until("THE SAME DREAM", 20, "the first one's board is gone")
b.key(b"zzzzf\r"); b.until("Z Z Z Z F", 10, "the second one's isn't"); a.hang_up(); b.hang_up()

print("one night, two nodes")
a = call("Twin"); a.night(); a.key(b"3"); a.until("Stamina", 40, "in a boss fight, thinking")
time.sleep(75)
b = call("Twin")
if kept(b) is not None: b.fail("a night that's being played was offered to a second node")
print("  ok: not offered to another node"); b.hang_up(); a.hang_up()

print("names")
c = Call(cmd, name="Other"); c.until("carve on the stone", 40, "a new player"); c.key(b"|12t w i N\r"); c.until("somebody else's stone", 10, "a name that's taken, in other colors")
c.hang_up()
print("PASS hangups")
