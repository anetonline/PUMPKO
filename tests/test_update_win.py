#!/usr/bin/env python3
"""PUMPKO-SETUP.exe and PUMPKO-UPDATE.exe under Wine, against a release server
on this computer.  Uses its own Wine folder."""
import http.server, importlib.util, os, pathlib, shutil, subprocess, sys, tempfile, threading
ROOT = pathlib.Path(__file__).resolve().parent.parent; W = pathlib.Path(tempfile.mkdtemp(prefix='pumpko-win-')); web = W / 'web'; web.mkdir()
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a): super().__init__(*a, directory=str(web))
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Quiet); threading.Thread(target=srv.serve_forever, daemon=True).start(); URL = 'http://127.0.0.1:%d' % srv.server_port
spec = importlib.util.spec_from_file_location('mr', ROOT / 'util/make_release.py'); mr = importlib.util.module_from_spec(spec); spec.loader.exec_module(mr)
def key(n): subprocess.run(['openssl', 'genrsa', '-out', str(W / n), '3072'], check=True, capture_output=True); return W / n
good, bad = key('good.pem'), key('bad.pem')
# the updater as it is, but for its key and where it looks: plain http, here
src = W / 'src'; shutil.copytree(ROOT / 'updater', src / 'updater'); shutil.copytree(ROOT / 'installer', src / 'installer')
subprocess.run(['openssl', 'rsa', '-in', str(good), '-pubout', '-out', str(src / 'updater/release-public.pem')], check=True, capture_output=True)
c = (src / 'updater/update-win32.c').read_text()
for a, b in (('INTERNET_SCHEME_HTTPS', 'INTERNET_SCHEME_HTTP'), ('WINHTTP_DEFAULT_ACCEPT_TYPES, WINHTTP_FLAG_SECURE)', 'WINHTTP_DEFAULT_ACCEPT_TYPES, 0)'), ('"https://github.com/" REPO "/releases"', '"%s"' % URL)): assert a in c, a; c = c.replace(a, b)
(src / 'updater/update-win32.c').write_text(c)
for n in ('README.md', 'FILE_ID.DIZ', 'install-xtrn.ini', 'LICENSE', 'docs'): (src / n).symlink_to(ROOT / n)
(src / 'art').mkdir(); (src / 'fake').mkdir()
mr.ROOT = src; mr.ART = ['art/pumpko.art']; os.chdir(src)
(W / 'fake.c').write_text('#include <stdio.h>\n#include <string.h>\n#include <windows.h>\nint main(int c,char**v){if(c==2&&!strcmp(v[1],"--setup")){FILE*f=fopen("pumpko.json","w");fputs("{ \\"bbs_name\\": \\"Test\\" }",f);fclose(f);return 0;}if(c==2)Sleep(30000);puts(V);return 0;}\n')
def release(ver, k=good, game='pumpko', breakit=False):
    mr.VER = ver; mr.OUT = web / 'download' / ('v' + ver); mr.OUT.mkdir(parents=True, exist_ok=True); (src / 'art/pumpko.art').write_bytes(b'art of ' + ver.encode())
    subprocess.run(['i686-w64-mingw32-gcc', '-DV="%s"' % ver, '-o', 'fake/pumpko.exe', str(W / 'fake.c')], check=True)
    with tempfile.TemporaryDirectory() as t: line = mr.windows('windows-x86', 'fake', None, pathlib.Path(t))
    z = mr.OUT / ('PUMPKO-%s-windows-x86.zip' % ver)
    if breakit: b = bytearray(z.read_bytes()); b[len(b) // 2] ^= 1; z.write_bytes(b)
    d = web / 'latest/download'; d.mkdir(parents=True, exist_ok=True); (d / 'release.txt').write_text('game=%s\nversion=%s\nnotes=It is louder.\n%s\n' % (game, ver, line)); subprocess.run(['openssl', 'dgst', '-sha256', '-sign', str(k), '-out', str(d / 'release.sig'), str(d / 'release.txt')], check=True)
    import zipfile; e = W / ('setup-%s.exe' % ver); e.write_bytes(zipfile.ZipFile(z).read('PUMPKO-SETUP.exe')) if not breakit else None; return e
env = {**os.environ, 'WINEPREFIX': os.environ.get('WINEPREFIX', str(W / 'wine')), 'WINEDEBUG': '-all'}
def wine(*a, stdin=''): r = subprocess.run(['wine', *map(str, a)], input=stdin, capture_output=True, text=True, env=env, timeout=180, errors='replace'); return r.returncode, r.stdout.replace('\r', '') + '\n--\n' + r.stderr[-400:]
win = lambda p: 'Z:' + str(p).replace('/', '\\')
def tree(d): return {str(p.relative_to(d)): p.read_bytes() for p in sorted(d.rglob('*')) if p.is_file() and 'update-backup' not in str(p)}
def check(ok, what, out=''):
    if not ok: print('FAILED:', what, '\n' + out); sys.exit(1)
    print('ok  ', what, flush=True)
D = W / 'bbs doors' / 'PUMPKO'; D.mkdir(parents=True); e = release('3.0.0')
c, o = wine(e, '--quiet', win(D)); check(c == 1 and not tree(D), "a folder that isn't PUMPKO's is left alone", o)
(D / 'pumpko.json').write_text('{ "bbs_name": "Mine" }'); (D / 'PUMPKO.exe').write_bytes(b'2.0'); (D / 'data').mkdir(); (D / 'data/profile-1.tsv').write_text('Me\t1\t2\n'); (D / 'PUMPKO-UPDATE.exe').write_bytes(b'2.0 updater')
c, o = wine(e, '--quiet', win(D)); check(c == 0 and (D / 'release.version').read_bytes() == b'3.0.0\n' and (D / 'art/pumpko.art').exists() and len((D / 'PUMPKO.exe').read_bytes()) > 1000 and any((b / 'PUMPKO.exe').read_bytes() == b'2.0' for b in D.glob('update-backup*')), 'over a 2.0', o)
n = len(list(D.glob('update-backup*'))); c, o = wine(e, '--quiet', win(D)); check(c == 0 and len(list(D.glob('update-backup*'))) == n, 'the same again changes nothing', o)
run = lambda *a, **k: wine(D / 'PUMPKO-UPDATE.exe', *a, **k)
c, o = run('--check'); check(c == 0 and 'newest' in o, 'nothing newer', o)
c, o = run('--auto'); check(c == 0 and o.startswith('\n--'), '--auto says nothing then', o)
release('3.0.1'); was = tree(D)
c, o = run('--check'); check(c == 0 and '3.0.1 is out' in o and tree(D) == was, '--check only looks', o)
c, o = run(stdin='n\n\n'); check(c == 0 and 'Not now' in o and tree(D) == was, 'N installs nothing', o)
p = subprocess.Popen(['wine', str(D / 'PUMPKO.exe'), 'play'], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); import time; time.sleep(4)
c, o = run('--auto'); check(c == 0 and 'Somebody is playing' in o and tree(D) == was, 'nobody is thrown out', o); p.wait(60)
(D / '.pumpko-maintenance').write_text('x'); c, o = run('--auto'); check(c == 1 and (D / '.pumpko-maintenance').exists(), 'two updates at once', o); (D / '.pumpko-maintenance').unlink()
release('3.0.1', k=bad); c, o = run('--auto'); check(c == 1 and "isn't signed" in o and tree(D) == was, "somebody else's signature", o)
release('3.0.1', game='anetrace'); c, o = run('--auto'); check(c == 1 and 'another game' in o and tree(D) == was, "another game's release", o)
release('3.0.1', breakit=True); c, o = run('--auto'); check(c == 1 and "isn't what was signed" in o and tree(D) == was, 'a package with one bit changed', o)
release('3.0.1'); (D / 'art/pumpko.art').unlink(); (D / 'art/pumpko.art').mkdir(); (D / 'art/pumpko.art/x').write_text(''); was2 = tree(D)
c, o = run('--auto'); now = tree(D); now = {k: v for k, v in now.items() if '.old' not in k}; check(c == 1 and now == was2 and not (D / '.pumpko-maintenance').exists(), 'it goes wrong halfway: everything is put back', o + str([k for k in set(now) | set(was2) if now.get(k) != was2.get(k)])); (D / 'art/pumpko.art/x').unlink(); (D / 'art/pumpko.art').rmdir()
c, o = run(stdin='y\n\n'); now = tree(D); check(c == 0 and 'now 3.0.1' in o and now['release.version'] == b'3.0.1\n' and b'3.0.1' in now['PUMPKO.exe'] and all(now[k] == was[k] for k in ('pumpko.json', 'data/profile-1.tsv')) and not (D / '.pumpko-maintenance').exists(), 'an update, by the updater that was running', o)
c, o = run('--check'); check(c == 0 and 'newest' in o, 'and the new updater works', o)
srv.shutdown(); subprocess.run(['wineserver', '-k'], env=env); os.chdir('/'); shutil.rmtree(W, ignore_errors=True); print('PASS update for Windows')
