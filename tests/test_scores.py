#!/usr/bin/env python3
"""The scores, against a hub on this computer: its code isn't in this repository.
    tests/test_scores.py PUMPKO DRIVER path/to/scorehub.py
PUMPKO is the program, DRIVER tests/score_driver.c compiled with -Isrc
-Ishared-chat, the OpenDoors headers and -lpthread."""
import importlib.util, json, os, shutil, sqlite3, subprocess, sys, tempfile, threading, time
from pathlib import Path
program, driver, hub_py = (str(Path(a).resolve()) for a in sys.argv[1:4]); sys.path.insert(0, str(Path(hub_py).parent))
spec = importlib.util.spec_from_file_location('hub', hub_py); hub = importlib.util.module_from_spec(spec); spec.loader.exec_module(hub)
with tempfile.TemporaryDirectory() as td:
    d = Path(td); key = 'a' * 64; (d / 'peers.json').write_text(json.dumps({'Test BBS': {'secret': key, 'games': ['pumpko']}}))
    server = hub.make_server({'database': str(d / 's.sqlite'), 'enrollment_database': str(d / 'peers.json'), 'listen': '127.0.0.1', 'port': 0, 'auto_games': True, 'open_games': True, 'auto_enroll': True}); threading.Thread(target=server.serve_forever, daemon=True).start()
    with sqlite3.connect(d / 's.sqlite') as db: [db.execute('insert into scores values(?,?,?,?,?,?)', ('pumpko', 'Test BBS', 'OldPlayer', m, s, int(time.time()))) for m, s in (('story', 907), ('daily', 908))]
    try: urllib = __import__('urllib.request').request; urllib.urlopen('http://127.0.0.1:%d/v1/leaderboard?game=pumpko' % server.server_port).read()
    except Exception as e: print('hub:', e)
    fake = d / 'bin'; fake.mkdir(); curl = shutil.which('curl')
    (fake / 'curl').write_text('#!/usr/bin/env python3\nimport os,sys\na=sys.argv[1:];a[a.index("--proto")+1]="=http"\na=[s.replace("https://scores.a-net.online","http://127.0.0.1:%d") for s in a]\nos.execv(%r,[%r]+a)\n' % (server.server_port, curl, curl)); (fake / 'curl').chmod(0o755)
    def run(cmd, cwd, stdin=''): r = subprocess.run(cmd, cwd=cwd, env={**os.environ, 'PATH': str(fake) + ':' + os.environ['PATH']}, input=stdin, text=True, capture_output=True, timeout=60); return r.returncode, r.stdout + r.stderr
    def box(n): b = d / n; b.mkdir(); shutil.copy(program, b / 'PUMPKO'); return b
    try:
        # 2.0 with sharing on: nothing to set up
        old = box('old'); (old / 'pumpko.json').write_text('{\n "bbs_name": "Test BBS",\n "score_sharing": {\n  "enabled": true,\n  "domain": "x", "bbs_name": "Test BBS"\n }\n}\n'); (old / 'hub').mkdir(); (old / 'hub/sync.json').write_text(json.dumps({'url': 'https://scores.a-net.online', 'game': 'pumpko', 'bbs': 'Test BBS', 'secret': key}))
        c, o = run([driver], old); assert c == 0, (c, o); print(o.strip())
        with sqlite3.connect(d / 's.sqlite') as db: rows = db.execute("select game,score from scores where mode='story' and player='TestPlayer' order by game").fetchall(); assert rows == [('pumpko3', 100), ('pumpko3-curse', 103), ('pumpko3-hunt', 102), ('pumpko3-night', 101)], rows; rows = db.execute('select game,score from daily_scores order by game').fetchall(); assert rows == [('pumpko3-curse', 73), ('pumpko3-hunt', 72), ('pumpko3-night', 71)], rows
        # its setup offers what's there, and keeps the rest of the file
        c, o = run(['./PUMPKO', '--setup'], old, '\n\nN\n'); assert c == 0 and json.loads((old / 'scores.json').read_text())['enabled'] is True and json.loads((old / 'scores.json').read_text())['secret'] == key and json.loads((old / 'pumpko.json').read_text())['score_sharing']['domain'] == 'x', o
        c, o = run(['./PUMPKO', '--setup'], old, 'Night Owl\nN\nN\n'); assert c == 0 and json.loads((old / 'pumpko.json').read_text())['bbs_name'] == 'Night Owl' and json.loads((old / 'scores.json').read_text())['enabled'] is False, o; print('ok: --setup on a 2.0 folder')
        # a new BBS is enrolled; the same name twice isn't
        new = box('new'); c, o = run(['./PUMPKO', '--setup'], new, 'Dark Tower\nY\nNONE\nDark Tower\nY\n'); assert c == 0, o; k = json.loads((new / 'scores.json').read_text()); assert k['bbs'] == 'Dark Tower' and len(k['secret']) >= 32 and json.loads((new / 'chat.json').read_text())['secret'] == k['secret'] and (new / 'scores.json').stat().st_mode & 0o77 == 0, o
        c, o = run([driver], new); assert c == 8, (c, o)                 # sent; two players on the boards now
        twin = box('twin'); c, o = run(['./PUMPKO', '--setup'], twin, 'Dark Tower\nY\nNONE\nDark Tower\n'); assert c != 0 and not (twin / 'scores.json').exists(), o; print('ok: a new BBS is enrolled, its name only once')
        # the hub is away: nothing is lost
        (fake / 'curl').write_text('#!/bin/sh\nexit 7\n'); away = box('away'); shutil.copy(new / 'scores.json', away); (away / 'scores.json').chmod(0o600)
        c, o = run([driver], away); assert c == 3 and len(list((away / 'data/interbbs-queue').glob('*.json'))) >= 8, (c, o); print('ok: scores wait for a hub that is away\nPASS scores')
    finally: server.shutdown(); server.server_close()
