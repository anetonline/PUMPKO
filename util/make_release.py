#!/usr/bin/env python3
"""Packages the programs in build-*/ (util/build_all.sh makes four of them,
GitHub the FreeBSD and macOS ones) into releases/v<version>/:

    PUMPKO-<version>-<platform>.zip    an installer, a readme, FILE_ID.DIZ
    PUMPKO-<version>-source.zip
    release.txt, release.sig           what PUMPKO-UPDATE reads

    util/make_release.py                 packages what's built
    util/make_release.py --sign KEY.pem  and signs the list, for the updaters
    util/make_release.py --have DIR ...  takes the packages of platforms that
                                         aren't built here from an earlier run

A platform without a build is left out, and so is its line in the list."""
import hashlib, os, pathlib, re, shutil, subprocess, sys, tarfile, tempfile, io, zipfile
ROOT = pathlib.Path(__file__).resolve().parent.parent; os.chdir(ROOT)
GAME, REPO, PROGRAM = 'PUMPKO', 'anetonline/pumpko', 'pumpko'
VER = re.search(r'VERSION "([\d.]+)"', (ROOT / 'src/version.h').read_text()).group(1)
KEY = sys.argv[sys.argv.index('--sign') + 1] if '--sign' in sys.argv else None
HAVE = pathlib.Path(sys.argv[sys.argv.index('--have') + 1]).resolve() if '--have' in sys.argv else None
OUT = ROOT / 'releases' / ('v' + VER)
DOCS = ['docs/%s.txt' % d for d in 'INSTALL SYSOP-GUIDE PLAYING INTERBBS-SCORES SHARED-CHAT ONLINE-UPDATES RELEASE-NOTES OPENDOORS-LICENSE'.split()]
ART = ['art/pumpko.art'] + ['art/pumpko-%02d.art' % m for m in range(1, 13)]
UNIX = {'linux-x64': ('build-static', 'strip'), 'pi-arm64': ('build-pi', 'aarch64-linux-gnu-strip'), 'freebsd-x64': ('build-freebsd', None), 'macos': ('build-macos', None)}
WINDOWS = {'windows-x86': ('build-win32', 'i686-w64-mingw32-strip'), 'windows-x64': ('build-win', 'x86_64-w64-mingw32-strip')}
STUB = b'''#!/bin/sh
# PUMPKO's installer: everything is in this one file.
#   sh INSTALL.sh
set -eu
TMP=$(mktemp -d "${TMPDIR:-/tmp}/pumpko-setup.XXXXXXXX")
trap 'rm -r -- "$TMP"' EXIT
trap 'exit 1' HUP INT TERM
LINE=$(LC_ALL=C awk '/^__PUMPKO_PAYLOAD__$/ { print NR + 1; exit }' "$0")
tail -n +"$LINE" "$0" | tar -xzf - -C "$TMP"
sh "$TMP/installer/install.sh" "$@"
exit 0
__PUMPKO_PAYLOAD__
'''
crlf = lambda b: b.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
def files(windows):
    text = {'README.md': 'README.md', 'FILE_ID.DIZ': 'FILE_ID.DIZ', 'install-xtrn.ini': 'install-xtrn.ini', 'docs/LICENSE.txt': 'LICENSE', **{d: d for d in DOCS}}
    f = {a: (crlf if windows else bytes)((ROOT / b).read_bytes()) for a, b in text.items()}; f.update({a: (ROOT / a).read_bytes() for a in ART}); f['release.version'] = (VER + '\n').encode(); return f
def program(d, strip, exe, tmp):
    p = tmp / exe; shutil.copy(ROOT / d / exe, p)
    if strip: subprocess.run([strip, str(p)], check=True)
    return p.read_bytes()
def readme(windows):
    how = 'run PUMPKO-SETUP.exe' if windows else 'run:  sh INSTALL.sh'
    return ('PUMPKO %s\n\nExtract the zip, then %s\n\nIt asks where to install, and a new one asks for your BBS\'s name, and whether\nto share scores and chat with other BBSes. An upgrade keeps your settings,\nplayers and scores: choose the folder PUMPKO is in now.\n\nThen see docs/INSTALL.txt in that folder.\n' % (VER, how)).encode()
def pack(name, inner, data, windows):
    """the installer isn't packed again in the zip, so the updaters can take it out by where it is"""
    z = OUT / ('PUMPKO-%s-%s.zip' % (VER, name)); fix = crlf if windows else bytes
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as q:
        for n, b, how, mode in ((inner, data, zipfile.ZIP_STORED, 0o755), ('README.txt', fix(readme(windows)), zipfile.ZIP_DEFLATED, 0o644), ('FILE_ID.DIZ', crlf((ROOT / 'FILE_ID.DIZ').read_bytes()), zipfile.ZIP_DEFLATED, 0o644)):
            i = zipfile.ZipInfo(n, (2026, 12, 30, 0, 0, 0)); i.external_attr = (0o100000 | mode) << 16; i.compress_type = how; i.create_system = 3; q.writestr(i, b)
        h = q.getinfo(inner).header_offset
    b = z.read_bytes(); at = h + 30 + int.from_bytes(b[h + 26:h + 28], 'little') + int.from_bytes(b[h + 28:h + 30], 'little'); assert b[at:at + len(data)] == data
    print('packaged %s, %d MB' % (z.name, len(b) >> 20)); return '%s=%s %d %s %d %d' % (name, z.name, len(b), hashlib.sha256(b).hexdigest(), at, len(data))
def unix(name, d, strip, tmp):
    f = files(False); f['PUMPKO'] = program(d, strip, PROGRAM, tmp)
    if name in ('linux-x64', 'pi-arm64') and b'INTERP' in subprocess.run(['readelf', '-l', str(tmp / PROGRAM)], capture_output=True).stdout: sys.exit(name + ": the program isn't static")
    u = (ROOT / 'updater/update.sh').read_text()
    for a, b in (('__GAME__', GAME), ('__REPO__', REPO), ('__PLATFORM__', name), ('__PUBLIC_KEY__', (ROOT / 'updater/release-public.pem').read_text().strip())): u = u.replace(a, b)
    f['PUMPKO-UPDATE'] = u.encode(); f['installer/install.sh'] = (ROOT / 'installer/install.sh').read_bytes(); t = io.BytesIO()
    with tarfile.open(fileobj=t, mode='w:gz', format=tarfile.USTAR_FORMAT) as q:
        for n in sorted(f): i = tarfile.TarInfo(n); i.size = len(f[n]); i.mtime = 1798588800; i.mode = 0o755 if n in ('PUMPKO', 'PUMPKO-UPDATE', 'installer/install.sh') else 0o644; q.addfile(i, io.BytesIO(f[n]))
    return pack(name, 'INSTALL.sh', STUB + t.getvalue(), False)
def windows(name, d, strip, tmp):
    f = files(True); f['PUMPKO.exe'] = program(d, strip, PROGRAM + '.exe', tmp); cc = ['i686-w64-mingw32-gcc', '-O2', '-Wall', '-Wextra', '-s', '-static', '-DAPP_VERSION="%s"' % VER, '-I' + str(tmp)]
    der = subprocess.run(['openssl', 'pkey', '-pubin', '-in', 'updater/release-public.pem', '-outform', 'DER'], check=True, capture_output=True).stdout
    (tmp / 'public-key.h').write_text('static const unsigned char update_public_der[] = {%s};\n' % ','.join(map(str, der)))
    # without a manifest Windows takes any 32-bit program called setup or update for one that needs an administrator
    manifest = '1 24 "%s"\n' % (ROOT / 'updater/windows.manifest'); (tmp / 'u.rc').write_text(manifest); subprocess.run(['i686-w64-mingw32-windres', str(tmp / 'u.rc'), '-O', 'coff', '-o', str(tmp / 'u.o')], check=True)
    subprocess.run(cc + ['-DGAME="%s"' % GAME, '-DREPO="%s"' % REPO, '-DPLATFORM="%s"' % name, '-o', str(tmp / 'u.exe'), 'updater/update-win32.c', str(tmp / 'u.o'), '-lwinhttp', '-ladvapi32', '-lcrypt32'], check=True); f['PUMPKO-UPDATE.exe'] = (tmp / 'u.exe').read_bytes()
    n = sorted(f, key=lambda p: (p.startswith('art/'), p)); assert len(n) <= 64
    for i, p in enumerate(n): (tmp / ('r%d' % i)).write_bytes(f[p])
    (tmp / 'payload.rc').write_text(manifest + ''.join('%d RCDATA "%s"\n' % (2000 + i, tmp / ('r%d' % i)) for i in range(len(n)))); (tmp / 'payload.h').write_text('static const char *const paths[] = { %s };\n' % ', '.join('"%s"' % p.replace('/', '\\\\') for p in n))
    subprocess.run(['i686-w64-mingw32-windres', str(tmp / 'payload.rc'), '-O', 'coff', '-o', str(tmp / 'payload.o')], check=True)
    subprocess.run(cc + ['-mwindows', '-o', str(tmp / 'setup.exe'), 'installer/setup-windows.c', str(tmp / 'payload.o'), '-luser32', '-lgdi32'], check=True)
    assert all(b'level="asInvoker"' in (tmp / e).read_bytes() for e in ('u.exe', 'setup.exe'))
    return pack(name, 'PUMPKO-SETUP.exe', (tmp / 'setup.exe').read_bytes(), True)
def had(name):
    """a package made on another computer, with its line in the list, if it's this version and whole"""
    t = (HAVE / 'release.txt').read_text().split('\n'); line = next((x for x in t if x.startswith(name + '=')), None)
    if not line: return None
    f, size, sha = line.split('=', 1)[1].split()[:3]; b = (HAVE / f).read_bytes()
    if 'version=' + VER not in t or len(b) != int(size) or hashlib.sha256(b).hexdigest() != sha: sys.exit('%s: not the package it says it is' % f)
    shutil.copy(HAVE / f, OUT / f); print('took %s' % f); return line
def source():
    skip = re.compile(r'(^|/)(build[^/]*|releases|old|\.git|__pycache__|data|from-pc|hub)(/|$)|\.json|\.pem\.|\.zip$'); z = OUT / ('PUMPKO-%s-source.zip' % VER)
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as q:
        for p in sorted(ROOT.rglob('*')):
            r = p.relative_to(ROOT).as_posix()
            if p.is_file() and not skip.search(r): q.write(p, 'pumpko/' + r)
    print('packaged', z.name)
def main():
    if OUT.exists(): shutil.rmtree(OUT)
    OUT.mkdir(parents=True); notes = (ROOT / 'updater/notes.txt').read_text().strip(); assert '\n' not in notes; lines = ['game=' + GAME.lower(), 'version=' + VER, 'notes=' + notes]
    for table, make, exe in ((UNIX, unix, PROGRAM), (WINDOWS, windows, PROGRAM + '.exe')):
        for name, (d, strip) in table.items():
            if not (ROOT / d / exe).exists() and HAVE and (line := had(name)): lines.append(line); continue
            if not (ROOT / d / exe).exists(): print('skip %s (no %s/%s)' % (name, d, exe)); continue
            with tempfile.TemporaryDirectory() as t: lines.append(make(name, d, strip, pathlib.Path(t)))
    source(); (OUT / 'release.txt').write_text('\n'.join(lines) + '\n')
    if KEY:
        subprocess.run(['openssl', 'dgst', '-sha256', '-sign', KEY, '-out', str(OUT / 'release.sig'), str(OUT / 'release.txt')], check=True)
        subprocess.run(['openssl', 'dgst', '-sha256', '-verify', 'updater/release-public.pem', '-signature', str(OUT / 'release.sig'), str(OUT / 'release.txt')], check=True)
if __name__ == '__main__': main()
