#!/usr/bin/env python3
"""The installer and PUMPKO-UPDATE, as a sysop runs them, against a release
server on this computer.  tests/test_update.py [/bin/sh of your choice]"""
import hashlib, http.server, importlib.util, os, pathlib, shutil, subprocess, sys, tempfile, threading, zipfile
ROOT = pathlib.Path(__file__).resolve().parent.parent; SH = sys.argv[1:] or ['sh']
W = pathlib.Path(tempfile.mkdtemp(prefix='pumpko-test-')); web = W / 'web'; web.mkdir()
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a): super().__init__(*a, directory=str(web))
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Quiet); threading.Thread(target=srv.serve_forever, daemon=True).start(); URL = 'http://127.0.0.1:%d' % srv.server_port
spec = importlib.util.spec_from_file_location('mr', ROOT / 'util/make_release.py'); mr = importlib.util.module_from_spec(spec); spec.loader.exec_module(mr)
def key(n): subprocess.run(['openssl', 'genrsa', '-out', str(W / n), '3072'], check=True, capture_output=True); return W / n
good, bad = key('good.pem'), key('bad.pem'); pub = subprocess.run(['openssl', 'rsa', '-in', str(good), '-pubout'], check=True, capture_output=True, text=True).stdout.strip()
mr.ART = []; real = mr.files; UPD = (ROOT / 'updater/update.sh').read_text()
def upd(plat='linux-x64'):
    s = UPD
    for a, b in (('__GAME__', 'PUMPKO'), ('__REPO__', mr.REPO), ('__PLATFORM__', plat), ('__PUBLIC_KEY__', pub), ("--proto '=https'", "--proto '=http'"), ('https://github.com/$REPO/releases', URL)): assert a in s, a; s = s.replace(a, b)
    return s.encode()
def release(ver, prog, k=good, game='pumpko', breakit=None, extra=None):
    """a package made the way a release's are, but small"""
    import io, tarfile
    mr.VER = ver; mr.OUT = web / 'download' / ('v' + ver); mr.OUT.mkdir(parents=True, exist_ok=True)
    f = {a: b for a, b in real(False).items() if not a.startswith('art/')}; f.update({'art/pumpko.art': b'art of ' + ver.encode(), 'release.version': ver.encode() + b'\n', 'PUMPKO': prog, 'PUMPKO-UPDATE': upd() + b'# ' + ver.encode() + b'\n', 'installer/install.sh': (ROOT / 'installer/install.sh').read_bytes()}); f.update(extra or {}); t = io.BytesIO()
    with tarfile.open(fileobj=t, mode='w:gz', format=tarfile.USTAR_FORMAT) as q:
        for n in sorted(f): i = tarfile.TarInfo(n); i.size = len(f[n]); i.mode = 0o755 if n[:6] == 'PUMPKO' else 0o644; q.addfile(i, io.BytesIO(f[n]))
    line = mr.pack('linux-x64', 'INSTALL.sh', mr.STUB + t.getvalue(), False); z = mr.OUT / ('PUMPKO-%s-linux-x64.zip' % ver)
    if breakit: b = bytearray(z.read_bytes()); b[len(b) // 2] ^= 1; z.write_bytes(b)
    d = web / 'latest/download'; d.mkdir(parents=True, exist_ok=True); (d / 'release.txt').write_text('game=%s\nversion=%s\nnotes=It is louder; $(touch %s/pwned) `id`\n%s\n' % (game, ver, W, line)); subprocess.run(['openssl', 'dgst', '-sha256', '-sign', str(k), '-out', str(d / 'release.sig'), str(d / 'release.txt')], check=True); return z
FAKE = b'''#!/bin/sh
[ "$1" = --setup ] && { printf '{ "bbs_name": "Test" }\\n' > pumpko.json; exit 0; }
echo VERSION
'''
def sh(*a, stdin='', **k): r = subprocess.run([str(x) for x in a], input=stdin, capture_output=True, text=True, **k); return r.returncode, r.stdout + r.stderr
def tree(d): return {str(p.relative_to(d)): p.read_bytes() for p in sorted(d.rglob('*')) if p.is_file() and 'update-backup' not in str(p)}
def check(ok, what, out=''):
    if not ok: print('FAILED:', what, '\n' + out); sys.exit(1)
    print('ok  ', what)
z = release('3.0.0', FAKE.replace(b'VERSION', b'3.0.0')); box = W / 'unzipped'
with zipfile.ZipFile(z) as q: q.extractall(box)
D = W / 'sbbs dir' / 'PUMPKO'                                    # a space in the path
c, o = sh(*SH, box / 'INSTALL.sh', stdin=str(D) + '\n'); check(c == 0 and (D / 'pumpko.json').exists() and (D / 'data').is_dir() and os.access(D / 'PUMPKO', os.X_OK) and not list(D.glob('update-backup*')), 'a fresh install', o)
run = lambda *a, **k: sh(*SH, D / 'PUMPKO-UPDATE', *a, **k)
c, o = run('--check'); check(c == 0 and 'newest' in o, 'nothing newer', o)
c, o = run('--auto'); check(c == 0 and o == '', '--auto says nothing when there is nothing', o)
(D / 'data/profile-1.tsv').write_text('Me\t1\t2\n'); (D / 'scores.json').write_text('{"secret":"x"}'); (D / 'pumpko.json').write_text('{ "bbs_name": "Mine" }')
release('3.0.1', FAKE.replace(b'VERSION', b'3.0.1')); was = tree(D)
c, o = run('--check'); check(c == 0 and '3.0.1 is out' in o and tree(D) == was, '--check only looks', o)
c, o = run(stdin='n\n'); check(c == 0 and 'Not now' in o and tree(D) == was, 'N installs nothing', o)
c, o = run(stdin=''); check(c == 0 and tree(D) == was, 'no answer installs nothing', o)
exe = W / 'PUMPKO'; shutil.copy(shutil.which('sleep'), exe); p = subprocess.Popen([str(exe), '60'])
c, o = run('--auto'); p.kill(); p.wait(); check(c == 0 and 'Somebody is playing' in o and tree(D) == was, 'nobody is thrown out', o)
(D / '.pumpko-maintenance').write_text('x'); c, o = run('--auto'); check(c == 1 and (D / '.pumpko-maintenance').exists(), 'two updates at once', o); (D / '.pumpko-maintenance').unlink()
release('3.0.1', FAKE.replace(b'VERSION', b'3.0.1'), k=bad); c, o = run('--auto'); check(c == 1 and "isn't signed" in o and tree(D) == was, "somebody else's signature", o)
release('3.0.1', FAKE.replace(b'VERSION', b'3.0.1'), game='anetrace'); c, o = run('--auto'); check(c == 1 and 'another game' in o and tree(D) == was, "another game's release", o)
release('3.0.1', FAKE.replace(b'VERSION', b'3.0.1'), breakit=1); c, o = run('--auto'); check(c == 1 and "isn't what was signed" in o and tree(D) == was, 'a package with one bit changed', o)
# it goes wrong in the middle: docs can't be written
release('3.0.1', FAKE.replace(b'VERSION', b'3.0.1'))
if os.getuid():
    (D / 'release.version').unlink(); (D / 'release.version').mkdir(); (D / 'release.version/x').write_text(''); was2 = tree(D)
    c, o = run('--auto'); check(c == 1 and tree(D) == was2 and not (D / '.pumpko-maintenance').exists(), 'it goes wrong halfway: everything is put back', o)
    (D / 'release.version/x').unlink(); (D / 'release.version').rmdir(); (D / 'release.version').write_text('3.0.0\n')
c, o = run(stdin='y\n'); now = tree(D); check(c == 0 and 'now 3.0.1' in o and b'3.0.1' in now['PUMPKO'] and now['release.version'] == b'3.0.1\n' and b'# 3.0.1' in now['PUMPKO-UPDATE'] and all(now[k] == was[k] for k in ('scores.json', 'pumpko.json', 'data/profile-1.tsv')), 'an update', o)
b = [d for d in D.glob('update-backup*') if (d / 'art/pumpko.art').exists()]; check(b and (b[-1] / 'PUMPKO').read_bytes() == was['PUMPKO'], 'the old files are kept'); check(not (D / '.pumpko-maintenance').exists() and not (W / 'pwned').exists() and not list(D.rglob('*.new.*')), 'nothing left lying around')
(web / 'latest/download/release.txt').unlink(); c, o = run('--auto'); check(c == 1 and "Can't get" in o, 'GitHub is away', o)
srv.shutdown(); shutil.rmtree(W); print('PASS update')
