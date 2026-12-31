#!/usr/bin/env python3
"""PUMPKO sound effects: writes src/sound_data.c and src/sound_ids.h.
Every sound is built here from noise, ringing modes and moving
filters -- no recordings.  Needs numpy, and ffmpeg to pack them.

  python3 tools/make_sounds.py [--wav DIR]     (--wav: also save them, to listen)

They are 32 kHz mono IMA ADPCM .wav files, which every libsndfile reads.
SyncTERM keeps them in its cache, so each is sent once per BBS."""
import sys, subprocess, hashlib, pathlib, tempfile
import numpy as np
SR = 32000; ROOT = pathlib.Path(__file__).resolve().parent.parent
rng = np.random.RandomState(1)
def T(d): return np.arange(int(d * SR)) / SR
def noise(d): return rng.randn(int(d * SR))
def curve(d, *pts):
    """straight lines through (second, value)"""
    return np.interp(T(d), [p[0] for p in pts], [p[1] for p in pts])
def decay(d, t, a=.002): x = T(d); return np.minimum(1, x / a) * np.exp(-x / t)
def shape(x, gain):
    """filter that changes with time: gain(freqs, seconds) -> amplitude"""
    n, h = 1024, 256; w = np.hanning(n + 1)[:n]; p = np.concatenate([np.zeros(n), x, np.zeros(2 * n)]); out = np.zeros(len(p)); f = np.fft.rfftfreq(n, 1 / SR)
    for i in range(0, len(p) - n, h): out[i:i + n] += np.fft.irfft(np.fft.rfft(p[i:i + n] * w) * gain(f, max(0, (i - n / 2) / SR)), n) * w
    return out[n:n + len(x)] / 1.5
def band(x, c, octs=.6):
    """keep around c Hz (a number, or (second, Hz) points)"""
    c = [(0, c), (9, c)] if np.isscalar(c) else c; a, b = [p[0] for p in c], np.log2([p[1] for p in c]); return shape(x, lambda f, t: np.exp(-((np.log2(np.maximum(f, 10)) - np.interp(t, a, b)) / octs) ** 2))
def low(x, c): return shape(x, lambda f, t: 1 / (1 + (f / c) ** 4))
def high(x, c): return shape(x, lambda f, t: 1 - 1 / (1 + (f / c) ** 4))
def ring(d, modes, a=.0008):
    """struck metal, wood, glass: (Hz, seconds to die, loudness)"""
    x = T(d); return sum(g * np.sin(2 * np.pi * f * x + i) * np.exp(-x / t) for i, (f, t, g) in enumerate(modes)) * np.minimum(1, x / a)
def thump(d, f0, f1, t): x = T(d); f = f1 + (f0 - f1) * np.exp(-x / .025); return np.sin(2 * np.pi * np.cumsum(f) / SR) * decay(d, t)
def mix(d, *parts):
    """(second, loudness, sound)"""
    o = np.zeros(int(d * SR))
    for at, g, s in parts: i = int(at * SR); n = min(len(s), len(o) - i); o[i:i + n] += s[:n] * g
    return o
def n1(x): return x / (np.abs(x).max() + 1e-9)
def drive(x, k): return np.tanh(n1(x) * k) / np.tanh(k)
def room(x, t=.25, wet=.2, bright=4000):
    n = int(t * 3 * SR); ir = low(noise(t * 3) * np.exp(-np.arange(n) / SR / t), bright); ir[:int(.008 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum()); m = len(x) + n; f = np.fft.rfft(x, 2 ** int(np.ceil(np.log2(m)))) * np.fft.rfft(ir, 2 ** int(np.ceil(np.log2(m)))); return x + np.fft.irfft(f)[:len(x)] * wet
def sweep(d, *pts): return 2 * np.pi * np.cumsum(curve(d, *pts)) / SR
def saw(ph): return 2 * ((ph / (2 * np.pi)) % 1) - 1
def steel(d, f, t): return ring(d, [(f * r, t * q, g) for r, q, g in ((1, 1, .6), (1.483, .8, .9), (2.09, .75, .8), (2.756, .6, .9), (3.41, .5, .6), (4.27, .42, .6), (5.404, .3, .5), (6.61, .25, .35), (7.9, .18, .3))])

# ---- the sounds ----
def tone(d, f, t, a=.004): return ring(d, [(f, t, 1), (f * 2, t * .6, .4), (f * 3, t * .4, .22), (f * 1.004, t, .5)], a)
def notes(d, *n): return mix(d, *[(t, g, tone(min(d - t, .9), f, .18)) for t, g, f in n])
def square(d, *pts): ph = sweep(d, *pts); return sum(np.sin(k * ph) / k for k in (1, 3, 5, 7, 9))
def beep(d, *pts): return square(d, *pts) * curve(d, (0, 0), (.004, 1), (d * .7, .8), (d, 0))
def tune(d, step, *n): return room(mix(d, *[(i * step, .8, beep(step * 1.5, (0, f), (1, f))) for i, f in enumerate(n) if f], *[(i * step, .5, tone(.6, f, .16)) for i, f in enumerate(n) if f]), .25, .22)
def vox(d, pitch, formants, breath=.15, rough=.0):
    """a throat: buzz through moving resonances"""
    ph = sweep(d, *pitch); b = saw(ph * (1 + 0 * ph)); b = b * (1 + rough * np.sign(np.sin(ph * .5))) + breath * noise(d); return sum(g * n1(band(b, f, w)) for f, w, g in formants)
def swing(v): return n1(band(noise(.22), [(0, 700 + 90 * v), (.09, 2300 + 200 * v), (.22, 600)], .5)) * curve(.22, (0, 0), (.08, 1), (.22, 0))
def hit(v): return drive(mix(.3, (0, 1, thump(.3, 190 - 20 * v, 60, .05)), (0, .7, n1(band(noise(.2), 900 + 200 * v, .9)) * decay(.2, .03)), (.03, .4, n1(band(noise(.2), 2600, .4)) * decay(.2, .02))), 1.4)
def kill(v): return drive(mix(.8, (0, 1, thump(.5, 150, 45, .09)), (0, .8, n1(band(noise(.6), [(0, 1700 - 200 * v), (.5, 220)], .7)) * decay(.6, .12)), *[(.1 + i * .06 + rng.rand() * .03, .35, ring(.1, [(300 + 260 * rng.rand(), .02, 1)])) for i in range(7)]), 1.5)
def hurt(): return drive(mix(.5, (0, 1, thump(.4, 220, 50, .08)), (.01, .8, vox(.34, ((0, 250), (.08, 310), (.34, 150)), ((700, .35, 1), (1200, .3, .6))) * curve(.34, (0, 0), (.03, 1), (.34, 0)))), 1.3)
def got(): return mix(.35, (0, .8, ring(.3, [(1180, .06, 1), (2360, .03, .3)])), (.07, 1, ring(.28, [(1770, .08, 1), (3540, .03, .3)])))
def creak(d, a, b): x = T(d); f = np.interp(x, [0, d * .3, d * .6, d], [a, b, a * .9, b * 1.2]); g = np.cumsum(f) / SR; tick = (np.diff(np.floor(g), prepend=0) > 0).astype(float); return n1(sum(k * band(np.convolve(tick, np.hanning(24))[:len(x)], c, .22) for c, k in ((620, 1), (1240, .7), (2300, .4))))
def chest(): return room(mix(1., (0, 1, creak(.6, 38, 90) * curve(.6, (0, 0), (.05, 1), (.6, .5))), (.62, .8, thump(.3, 140, 70, .05))), .3, .25, 2500)
def secret(): return room(mix(1.7, *[(i * .13, .8, ring(.9, [(f, .3, 1), (f * 2.76, .12, .4), (f * 5.4, .05, .2)])) for i, f in enumerate((587, 698, 830, 1175))]), .5, .35)
def trap(): return drive(mix(.5, (0, 1.2, n1(high(noise(.08), 1800)) * decay(.08, .008)), (0, 1, thump(.3, 260, 70, .05)), (.02, .6, n1(band(noise(.4), 1500, .5)) * decay(.4, .06))), 1.6)
def door(): return room(mix(.6, (0, .8, n1(low(noise(.4), 700)) * curve(.4, (0, 0), (.1, 1), (.4, 0))), (.05, .5, creak(.3, 30, 60))), .3, .3, 1800)
def throw(): return n1(band(noise(.18), [(0, 900), (.18, 2600)], .4)) * curve(.18, (0, 0), (.05, 1), (.18, 0))
def heart(): return mix(1.7, *[(t, g, drive(low(thump(.3, 128, 58, .07), 420), 2)) for t, g in ((0, 1), (.24, .75), (.85, 1), (1.09, .75))])
def laugh(v):
    """hollow, from inside a pumpkin"""
    p = [(i * (.21 - .006 * i), 1 - .05 * i, vox(.19, ((0, (200 - 7 * i) * (1 - .1 * v)), (.05, (235 - 9 * i) * (1 - .1 * v)), (.19, (118 - 4 * i) * (1 - .1 * v))), ((560 - 14 * i, .3, 1), (980, .25, .55), (2500, .3, .25)), .35, .5) * curve(.19, (0, 0), (.025, 1), (.1, .8), (.19, 0))) for i in range(8)]; return drive(room(mix(2.3, *p), .7, .55, 1800), 1.7)
def scream():
    d = 1.6; x = T(d); s = sum(np.sin(sweep(d, (0, f * .7), (.05, f * 1.5), (.5, f * 1.32), (d, f * .8)) + 5 * np.sin(2 * np.pi * (31 + k * 7) * x)) for k, f in enumerate((880, 932, 1245, 1318, 1760))); return drive(room(mix(d, (0, .9, n1(s) * decay(d, .5)), (0, 1., n1(band(noise(d), [(0, 1800), (d, 700)], .8)) * decay(d, .35)), (0, 1.4, thump(1.2, 160, 30, .3))), .5, .35, 5000), 2.2)
def hide(): return mix(.7, *[(i * .07 + rng.rand() * .04, .5 + .4 * rng.rand(), n1(high(noise(.12), 2200)) * decay(.12, .025, .01)) for i in range(8)])
def lunge(): return drive(mix(.7, (0, .8, n1(band(noise(.5), [(0, 250), (.15, 1600), (.5, 500)], .6)) * curve(.5, (0, 0), (.05, 1), (.5, 0))), (.02, 1, vox(.5, ((0, 90), (.1, 170), (.5, 80)), ((420, .4, 1), (1500, .4, .5)), .6, .8) * curve(.5, (0, 0), (.04, 1), (.5, 0)))), 1.8)
def flare(): return drive(mix(1.2, (0, 1, n1(high(noise(1.2), 1200)) * decay(1.2, .28)), (0, 1.2, thump(.6, 210, 45, .12)), (0, .4, ring(1., [(2093, .3, 1), (3136, .2, .5)]))), 1.5)
def select(): return ring(.12, [(310, .018, 1), (740, .012, .7), (1530, .006, .4)]) + .2 * n1(low(noise(.12), 1500)) * decay(.12, .006)
def whisper(v):
    d = 1.5; w = np.zeros(int(d * SR))
    for i in range(7): t = .06 + i * .19 + rng.rand() * .05; k = .1 + rng.rand() * .09; s = n1(band(noise(k), [(0, 1500 + 1800 * rng.rand()), (k, 1500 + 2600 * rng.rand())], .35)) * curve(k, (0, 0), (k * .3, 1), (k, 0)); a = int(t * SR); s = s[:max(0, len(w) - a)]; w[a:a + len(s)] += s
    return room(w, .6, .6, 5000)
def seal(): return room(mix(2.2, (0, 1, drive(mix(.8, (0, 1, thump(.7, 120, 36, .16)), (0, .8, n1(low(noise(.7), 1400)) * decay(.7, .1))), 1.6)), *[(.25 + i * .11, .55, ring(1.2, [(f, .4, 1), (f * 2.4, .15, .4)])) for i, f in enumerate((440, 523, 659, 880))]), .6, .35)
def wrong(): return drive(room(mix(1.2, *[(0, .6, beep(.9, (0, f), (.9, f * .8))) for f in (98, 104, 147)]), .4, .3, 1600), 1.8)
def gate(): return drive(room(mix(2., (0, 1, creak(1.3, 16, 34)), (1.3, 1.6, thump(.7, 95, 34, .2)), (1.3, .7, steel(.7, 170, .2))), .6, .45, 1800), 1.4)
def dead(): return room(mix(3.2, *[(i * .42, 1 - i * .08, ring(1.8, [(f, .7, 1), (f * 1.19, .6, .5), (f * 2.02, .4, .5), (f * 2.9, .2, .3)])) for i, f in enumerate((196, 185, 156, 131, 98))]), .8, .5, 2500)
def win(): return room(mix(3., *[(t, .8, ring(1.6, [(f, .5, 1), (f * 2, .3, .5), (f * 3.01, .16, .25)])) for t, f in ((0, 220), (.16, 262), (.32, 330), (.48, 440), (.8, 415), (.96, 494), (1.12, 659), (1.12, 880))]), .7, .4)
def roar(v): d = 1.5; return drive(room(vox(d, ((0, 70), (.25, 120 - 12 * v), (.8, 95), (d, 48)), ((300, .5, 1), (700 - 60 * v, .4, .8), (1700, .5, .35)), .9, .9) * curve(d, (0, 0), (.12, 1), (.9, .8), (d, 0)), .5, .4, 2000), 2.4)
def crow(): return room(mix(1.1, *[(i * .36, 1 - .2 * i, vox(.27, ((0, 480), (.06, 590), (.27, 400)), ((1150, .3, 1), (1900, .3, .8)), .5, .6) * curve(.27, (0, 0), (.02, 1), (.18, .7), (.27, 0))) for i in range(3)]), .5, .35, 3000)
def bell(): return room(ring(3.4, [(131, 1.6, .8), (262, 1.2, 1), (312, .9, .7), (393, .7, .5), (524, .5, .5), (786, .25, .3)]), .8, .4, 2500)
def gulp(): return mix(.6, *[(i * .17, 1, ring(.14, [(230 + 70 * i, .035, 1), (520 + 90 * i, .015, .4)])) for i in range(3)])
def empty(): return mix(.16, (0, 1, ring(.1, [(210, .015, 1), (460, .01, .5)])), (.06, .7, ring(.1, [(190, .015, 1)])))
two_ = lambda f: [lambda: f(0), lambda: f(1)]
three = lambda f: [lambda: f(0), lambda: f(1), lambda: f(2)]
# id: (loudness, [the versions of it])
S = {'SWING': (-27, three(swing)), 'HIT': (-20, two_(hit)), 'KILL': (-19, two_(kill)), 'HURT': (-17, [hurt]), 'GOT': (-24, [got]), 'CHEST': (-20, [chest]), 'SECRET': (-20, [secret]), 'TRAP': (-17, [trap]), 'DOOR': (-25, [door]), 'THROW': (-26, [throw]),
     'HEART': (-15, [heart]), 'LAUGH': (-15, two_(laugh)), 'SCREAM': (-12, [scream]), 'HIDE': (-23, [hide]), 'LUNGE': (-17, [lunge]), 'FLARE': (-17, [flare]), 'SELECT': (-26, [select]), 'WHISPER': (-23, two_(whisper)), 'SEAL': (-17, [seal]), 'WRONG': (-19, [wrong]),
     'GATE': (-17, [gate]), 'DEAD': (-17, [dead]), 'WIN': (-18, [win]), 'ROAR': (-14, two_(roar)), 'CROW': (-24, [crow]), 'BELL': (-20, [bell]), 'GULP': (-21, [gulp]), 'EMPTY': (-24, [empty])}
def finish(x, db):
    """trim the silence, set how loud the loudest quarter second is, and round off the peaks"""
    x = x - x.mean(); k = np.nonzero(np.abs(x) > np.abs(x).max() * .003)[0]; x = x[max(0, k[0] - 16):k[-1] + 1].copy(); n = min(len(x), 320); x[-n:] *= np.linspace(1, 0, n); w = SR // 4; p = np.convolve(high(x, 60) ** 2, np.ones(w) / w); x = x * 10 ** (db / 20) / np.sqrt(p.max()); a = np.abs(x); return np.where(a > .6, np.sign(x) * (.6 + .36 * np.tanh((a - .6) / .36)), x)
def pack(x):
    with tempfile.TemporaryDirectory() as t:
        p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'adpcm_ima_wav', '-block_size', '512', '-bitexact', '-map_metadata', '-1', '-y', t + '/a.wav'], input=(np.clip(x, -1, 1) * 32767).astype('<i2').tobytes(), check=True); return open(t + '/a.wav', 'rb').read()
def main():
    out = ['/* PUMPKO -- the sound effects.  Generated by tools/make_sounds.py: do not edit. */', '#include "sound_ids.h"', '']; tab = []; first = []; total = 0
    for name, (db, vs) in S.items():
        first.append((len(tab), len(vs)))
        for i, f in enumerate(vs):
            rng.seed(sum(name.encode()) * 7 + i); x = finish(f(), db); z = pack(x); total += len(z); ident = '%s%d' % (name.lower(), i)
            if '--wav' in sys.argv: d = pathlib.Path(sys.argv[sys.argv.index('--wav') + 1]); d.mkdir(parents=True, exist_ok=True); (d / (ident + '.wav')).write_bytes(z)
            sp = np.abs(np.fft.rfft(x)) ** 2; fr = np.fft.rfftfreq(len(x), 1 / SR); print('%-9s %.2fs peak %.2f center %5d Hz %6d bytes' % (ident, len(x) / SR, np.abs(x).max(), (sp * fr).sum() / sp.sum(), len(z)))
            out.append('static const unsigned char %s[] = {' % ident); out += [','.join(map(str, z[j:j + 32])) + ',' for j in range(0, len(z), 32)]; out.append('};'); tab.append('    { "pumpko-%s-%s.wav", %s, %d },' % (ident, hashlib.sha256(z).hexdigest()[:8], ident, len(z)))
    out += ['const SoundFile g_sound_files[SOUND_FILES] = {'] + tab + ['};', '/* first file, how many versions */', 'const unsigned char g_sound_of[SFX_COUNT][2] = { %s };' % ', '.join('{ %d, %d }' % f for f in first), '']; (ROOT / 'src/sound_data.c').write_text('\n'.join(out))
    (ROOT / 'src/sound_ids.h').write_text('\n'.join(['/* PUMPKO -- the sound effects.  Generated by tools/make_sounds.py: do not edit. */', '#ifndef AC_SOUND_IDS_H', '#define AC_SOUND_IDS_H', 'enum {'] + ['    SFX_%s,' % n for n in S] + ['    SFX_COUNT', '};', '#define SOUND_FILES %d' % len(tab), 'typedef struct { const char *file; const unsigned char *data; unsigned size; } SoundFile;', 'extern const SoundFile g_sound_files[SOUND_FILES];', 'extern const unsigned char g_sound_of[SFX_COUNT][2];', '#endif', '']))
    print('%d sounds, %d files, %d KB' % (len(S), len(tab), total // 1024))
if __name__ == '__main__': main()
