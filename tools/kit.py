"""PUMPKO -- what the months' art files share: putting a place's tiles together."""
import october_art as oa
from october_art import *
from october_bosses import form, blob, lamp, bolts, drip, tooth, crow
rough = lambda s, c=3: noise(32, 32, c, s)
def new(rgb, amp=.2, seed=1): p = Pic(32, 32); p.a[:] = 1; p.c[:] = V(*rgb) * (1 + amp * (.25 * rough(seed, 8) + .5 * rough(seed + 1) + .3 * rough(seed + 3, 1.4)))[..., None]; return p
def mix(p, k, col): k = np.clip(k, 0, 1)[..., None]; p.c = p.c * (1 - k) + V(*col) * k; return p
def crack(w, col=(8, 8, 14)):
    c = w.copy(); [c.line(*l, col) for l in ((9, 4, 14, 12, 1.), (14, 12, 11, 20, 1.), (11, 20, 18, 29, 1.), (14, 12, 23, 16, .7))]; return c
def flame2(p, x, y, col=(255, 130, 20), hot=(255, 226, 120), k=1.): m = p.O(x, y, 1.2 * k, 2.4 * k); glow(p, m, col, 3 * k, .8); p.put(m, V(*hot))
def skull(p, x, y, r=5., col=(196, 200, 200)): form(p, p.O(x, y, r, r * .95) | p.R(x - r * .5, y + r * .4, r, r), col, r * .7, int(x)); [p.oval(x + s * r * .4, y, r * .26, r * .32, (14, 12, 16)) for s in (-1, 1)]; p.poly([(x - r * .14, y + r * .6), (x + r * .14, y + r * .6), (x, y + r * .28)], (14, 12, 16))
def place(base, wall, big, junk1, junk2, den, scraps, trap=None):
    """(the 23 tiles, the 8 pieces of ground).  base(seed): the ground; the others draw on a copy of it; scraps: four of them, or three and a skull"""
    keep = oa.soil; oa.soil = lambda seed=1, green=.35: base(seed)
    try: t = oa.tiles()
    finally: oa.soil = keep
    def on(f, *sh): p = base(1); shadow(p, *(sh or (16, 27, 13, 5, .7))); f(p); return p
    t[10] = on(wall, 16, 24, 20, 9, .5); t[11] = t[10]; t[22] = crack(t[10]); t[12] = on(big, 16, 27, 14, 5, .7); t[13] = on(junk1); t[14] = on(junk2); t[17] = on(den, 16, 27, 16, 6, .7)
    if trap: t[3] = base(1); trap(t[3], 0); t[4] = base(1); trap(t[4], 1)
    e = [base(20 + k * 5) for k in range(4)]
    for i, f in enumerate(scraps): p = base(50 + i * 5); f(p); e.append(p)
    if len(e) < 8: d = base(65); shadow(d, 16, 17, 8, 5, .5); skull(d, 16, 15); e.append(d)
    return t, e
def month_tiles(places, small=None, grounds=None):
    """tile_sprites(look) for a month: every tile in every light"""
    made = {}
    def f(look):
        if look in made: return made[look]
        T, E = place(*places[look]); lo = list(oa.TILE_LO); out = []
        if small: lo[10], lo[12], lo[13], lo[14], lo[17], lo[22] = small[look]; lo[11] = lo[10]; g = grounds[look]
        else:                                             # nobody drew them by hand: taken from the big ones
            base = places[look][0](1); g = tuple(int(v) for v in base.c.reshape(-1, 3).mean(0) * 1.1)
            for i in (3, 10, 11, 12, 13, 14, 17, 22): lo[i] = ('auto', T[i].c, base.c)
        for i, t in enumerate(T):
            for j in range(6): out.append(('TILE' if i + j == 0 else '', lit(t, j), small_tile(lo[i] or ['----'] * 4, j, g)))
        for i, t in enumerate(E):
            for j in range(6): out.append(('EARTH' if i + j == 0 else '', lit(t, j), small_tile((oa.EARTH_LO[i] if small else i > 3 and ('auto', t.c, places[look][0](50 + (i - 4) * 5).c)) or ['----'] * 4, j, g)))
        for n, p, l in out: p.a[:] = 1
        made[look] = out; return out
    return f
def dark(tiles):
    """the picture a stage starts from: its ground, unlit"""
    def f(): p = Pic(640, 352); c = tiles(0)[0][1].c; p.c = np.tile(c, (11, 20, 1)); p.a[:] = 1; return p
    return f
# ------------------------------------------------------------------ for the bosses, 640 x 272
W, H = 640, 272
def maw(p, x0, x1, top, bot, n=11, th=(18, 14), inner=(26, 4, 8), col=(214, 204, 170), seed=1, lit=(130, 20, 14)):
    """a mouth from x0 to x1: top(u), bot(u) give y for u = -1..1; teeth, and something going on inside"""
    R = np.random.default_rng(abs(int(seed))); u = np.linspace(-1, 1, 40); X = (x0 + x1) / 2 + u * (x1 - x0) / 2; m = pmask(p, [(x, top(a)) for x, a in zip(X, u)] + [(x, bot(a)) for x, a in zip(X[::-1], u[::-1])]); p.put(blur(m.astype(float), 1.6) > .2, V(12, 6, 8)); p.put(m, V(*inner)); g = blur(m.astype(float), 7); p.c[m] += (V(*lit) * (g[..., None] ** 3) * .7)[m]; keep = p.c.copy(); w = (x1 - x0) / n * .56
    for i in range(n):
        a = -1 + (i + .5) * 2 / n; x = (x0 + x1) / 2 + a * (x1 - x0) / 2; tooth(p, x, top(a) - 1.5, w, th[0] * (.6 + .6 * R.random()), col)
        a += 1 / n
        if i < n - 1: x = (x0 + x1) / 2 + a * (x1 - x0) / 2; tooth(p, x, bot(a) + 1.5, w * .9, -th[1] * (.6 + .6 * R.random()), tuple(c * .86 for c in col))
    p.c[~m] = keep[~m]; return m
def eye(p, x, y, r, col=(255, 210, 90), pupil=(30, 0, 0), slit=True, ry=None, k=1.):
    """an eye that's lit from inside"""
    ry = ry or r; p.put(blur(p.O(x, y, r * 1.25, ry * 1.25).astype(float), 1.) > .3, V(10, 6, 10)); m = p.O(x, y, r, ry); p.put(m, V(*col), 1.25 - .5 * np.hypot((p.x - x) / r, (p.y - y) / ry)); p.put(p.O(x, y, r * (.17 if slit else .32), ry * (.74 if slit else .32)), V(*pupil)); p.oval(x - r * .35, y - ry * .4, r * .16, r * .16, (255, 255, 250)); glow(p, m, col, r * 1.1, .8 * k); glow(p, m, col, r * .35, .4 * k); return m
def brow(p, x, y, r, sx, col, seed=0): limb(p, [(x + sx * r * 1.7, y - r * 1.5), (x + sx * r * .3, y - r * 1.25), (x - sx * r * 1.3, y - r * .5)], r * .42, r * .2, col, seed, .2)
def hand(p, x, y, dx, L, r, col, seed, down=0.):
    """fingers from the wrist at (x, y)"""
    claw(p, x, y, dx, L, r, col, seed)
def snowfall(p, n, seed, top=2.): R = np.random.default_rng(abs(int(seed))); [p.oval(R.random() * p.w, R.random() * p.h, r, r, (214, 224, 240)) for r in .5 + R.random(n) * (top - .5)]
def spikes(p, y, n, seed, L=(10, 30), col=(150, 190, 220), up=False):
    R = np.random.default_rng(abs(int(seed)))
    for i in range(n): x = (i + R.random()) * p.w / n; h = (L[0] + R.random() * (L[1] - L[0])) * (-1 if up else 1); w = 2 + abs(h) * .12; p.poly([(x - w, y), (x + w, y), (x + w * .2, y + h)], col); p.poly([(x + w * .2, y), (x + w, y), (x + w * .2, y + h)], tuple(c * .6 for c in col))
def stars(p, n, seed, y1=150): R = np.random.default_rng(abs(int(seed))); [p.oval(R.random() * p.w, R.random() * y1, r, r, (210, 220, 255)) for r in .4 + R.random(n) * .7]
def scene(seed, top, low, hor=196, ga=(40, 40, 40), gb=(70, 66, 60), moon=None, st=60): p = Pic(W, H); night(p, hor, top, low, seed, moon); st and stars(p, st, seed, hor * .7); ground(p, hor, seed + 5, ga, gb); return p
def inside(col, seed=1, floor=None, fy=232, light=(255, 220, 170), k=.5):
    """a room: a wall, a floor, and light in the middle"""
    p = Pic(W, H); p.a[:] = 1; p.c[:] = V(*col) * (1 + .16 * noise(W, H, 6, seed) + .2 * noise(W, H, 60, seed + 1))[..., None]; floor and p.put(p.y > fy, V(*floor), (.8 + .012 * (p.y - fy)) * (1 + .2 * noise(W, H, 5, seed + 2))); return lamplit(p, k, light)
def lamplit(p, k=.5, light=(255, 220, 170), cx=320, cy=120): g = blur(p.O(cx, cy, 210, 130).astype(float), 60); p.c *= (1 - k + k * 1.7 * g)[..., None]; p.c += (g * 14)[..., None] * V(*light) / 255; return p
def visage(p, cx, cy, s, eyes=(255, 210, 90), pupil=(30, 0, 0), lit=(130, 20, 14), skin=(60, 50, 50), th=(214, 204, 170), n=10, w=1., gape=1., ex=.36, er=.18, ry=None, slit=True, my=.36, inner=(26, 4, 8), seed=3, brows=True, smile=.18):
    """eyes, brows and a mouth on something that's drawn already; s: half its width"""
    maw(p, cx - s * .66 * w, cx + s * .66 * w, lambda u: cy + s * (my - smile * u * u), lambda u: cy + s * (my + .44 * gape - (smile + .38 * gape) * u * u), n, (s * .24 * gape + 2, s * .18 * gape + 2), inner, th, seed, lit)
    for q in (-1, 1): eye(p, cx + q * ex * s, cy - .12 * s, er * s, eyes, pupil, slit, ry and ry * s); brows and brow(p, cx + q * ex * s, cy - .12 * s, er * s, q, skin, seed + q)
def arms(p, specs, r0, r1, col, L, seed=40, hr=None, skin=None):
    for i, pts in enumerate(specs): x, y = pts[-1]; limb(p, list(pts), r0, r1, col, seed + i, .22); hand(p, x, y, 1 if x > pts[0][0] else -1, L, hr or r1, skin or col, seed + 20 + i * 5)
def robe(p, cx, y, w0, w1, col, seed=3, h=272, folds=9, fold=None):
    fold = fold or tuple(c * .7 for c in col); m = blob(p, [(cx - w0, y + 12), (cx, y), (cx + w0, y + 12), (cx + (w0 + w1) / 2, (y + h) / 2), (cx + w1, h + 6), (cx - w1, h + 6), (cx - (w0 + w1) / 2, (y + h) / 2)], col, 18, seed, rough=.2)
    for i in range(folds): a = (i + .5) / folds * 2 - 1; limb(p, [(cx + a * w0 * .8, y + (h - y) * .35), (cx + a * (w0 + w1) * .46, y + (h - y) * .65), (cx + a * w1 * .92, h)], w1 * .03, w1 * .045, fold, seed + i, .2)
    return m
def rect3(p, x, y, w, h, col, r=4, seed=1, **k): m = p.R(x, y, w, h); form(p, m, col, r, seed, **k); return m
def poly3(p, pts, col, r=4, seed=1, **k): m = pmask(p, pts); form(p, m, col, r, seed, **k); return m
def ball3(p, x, y, rx, ry, col, r=None, seed=1, **k): m = p.O(x, y, rx, ry); form(p, m, col, r or min(rx, ry) * .55, seed, **k); return m
def glim(p, m, col, halo, r=5, k=.7): glow(p, m, halo, r, k); p.put(m, V(*col)); return m
def heart_(p, x, y, r): return oa.heart(p, x, y, r)
def bone(p, x, y, x2, y2, r=1.4, col=(206, 198, 176)): p.line(x, y, x2, y2, r, col); a = np.arctan2(y2 - y, x2 - x); [p.oval(X + s * r * 1.1 * -np.sin(a), Y + s * r * 1.1 * np.cos(a), r * 1.35, r * 1.35, col) for X, Y in ((x, y), (x2, y2)) for s in (-1, 1)]
def coin(p, x, y, r, col=(230, 180, 60)): ball3(p, x, y, r, r * .86, col, r * .3, int(x)); q = p.O(x, y, r * .74, r * .62) & ~p.O(x, y, r * .62, r * .5); p.c[q] *= .62
def bulb(p, x, y, r, col, seed=0): m = p.O(x, y, r, r * 1.2); glow(p, m, col, r * 2, .7); p.put(m, V(*col) * .6 + V(255, 255, 255) * .4)
def bolt(p, pts, col=(230, 240, 255), halo=(110, 130, 255), r=1.6):
    m = np.zeros(p.a.shape, bool)
    for (a, b), (c, d) in zip(pts, pts[1:]):
        dx, dy = c - a, d - b; t = np.clip(((p.x - a) * dx + (p.y - b) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1); m |= np.hypot(p.x - a - t * dx, p.y - b - t * dy) < r
    glow(p, m, halo, r * 5, .9); p.put(m, V(*col))
def rays(p, x, y, n, L, col, k=.3, r0=10, turn=0.): a = np.arctan2(p.y - y, p.x - x) + turn; d = np.hypot(p.x - x, p.y - y); p.c += (np.clip(np.cos(a * n), 0, 1) ** 3 * np.exp(-d / L) * (d > r0) * k)[..., None] * V(*col)
def spray(p, x, y, r, n, col, seed=1, tail=.3):
    """a firework"""
    R = np.random.default_rng(abs(int(seed))); q = np.zeros(p.a.shape, bool)
    for i in range(n): a = i / n * 2 * np.pi + R.random() * .1; k = r * (.75 + .35 * R.random()); p.line(x + np.cos(a) * k * (1 - tail), y + np.sin(a) * k * (1 - tail), x + np.cos(a) * k, y + np.sin(a) * k + r * .05, max(.5, r * .012), tuple(c * .8 for c in col)); q |= p.O(x + np.cos(a) * k, y + np.sin(a) * k + r * .05, max(.9, r * .03), max(.9, r * .03))
    glim(p, q, tuple(min(255, c + 60) for c in col), col, r * .08, .9)
def tentacle(p, pts, r0, r1, col, seed=1, cups=(230, 180, 170)):
    limb(p, pts, r0, r1, col, seed, .08); C = curve(pts, 10); n = len(C)
    for i in range(3, n - 3, 3): (x, y), (x2, y2) = C[i], C[i + 1]; a = np.arctan2(y2 - y, x2 - x); r = r0 + (r1 - r0) * i / n; p.oval(x - np.sin(a) * r * .5, y + np.cos(a) * r * .5, r * .26, r * .26, cups); p.oval(x - np.sin(a) * r * .5, y + np.cos(a) * r * .5, r * .12, r * .12, tuple(c * .5 for c in cups))
def feather(p, x, y, a, L, w, col, col2, seed=0): dx, dy = np.cos(a), np.sin(a); P = lambda t, s: (x + dx * L * t - dy * w * s, y + dy * L * t + dx * w * s); poly3(p, curve([P(0, -.3), P(.5, -1), P(.9, -.8), P(1.02, 0), P(.9, .8), P(.5, 1), P(0, .3), P(0, -.3)], 5), col, w * .5, seed); poly3(p, curve([P(.66, -.7), P(.88, -.55), P(.98, 0), P(.88, .55), P(.66, .7), P(.74, 0), P(.66, -.7)], 5), col2, w * .3, seed + 1); p.line(*P(0, 0), *P(.9, 0), w * .06, (40, 30, 24))
# ------------------------------------------------------------------ for the places: grounds, walls and things, in a month's colors
def dirt(rgb, spots=None, amt=.3, amp=.2, k=.8): return lambda seed=1: mix(new(rgb, amp, seed), k * smooth(amt, amt + .35, rough(seed + 9, 9) + .4 * rough(seed + 2, 4)), spots) if spots else new(rgb, amp, seed)
def checker(a, b, n=16, amp=.12):
    def f(seed=1): p = new(a, amp, seed); m = ((p.x // n + p.y // n) % 2) < 1; q = new(b, amp, seed + 4); p.c[m] = q.c[m]; j = (p.x % n < .7) | (p.y % n < .7); p.c[j] *= .7; return p
    return f
def planks(rgb, n=8, amp=.18, up=False):
    def f(seed=1): p = new(rgb, amp, seed); u, v = (p.y, p.x) if up else (p.x, p.y); b = v // n; p.c *= (1 + .10 * np.sin(u * .6 + b * 2) + .12 * np.sin(b * 2.2 + seed))[..., None]; p.c[v % n < 1] *= .45; return p
    return f
def cobble(rgb, joint=(20, 18, 22), n=9, amp=.16):
    def f(seed=1):
        p = new(rgb, amp, seed); R = np.random.default_rng(5); gx = 4; pts = [((i + .5 + (R.random() - .5) * .6) * 32 / gx, (j + .5 + (R.random() - .5) * .6) * 32 / gx, .82 + .36 * R.random()) for i in range(gx) for j in range(gx)]; d = np.full(p.x.shape, 99.); d2 = d.copy(); s = np.ones(p.x.shape)
        for x, y, k in pts:
            for ox in (-32, 0, 32):
                for oy in (-32, 0, 32): e = np.hypot(p.x - x - ox, p.y - y - oy); c = e < d; d2 = np.where(c, d, np.minimum(d2, e)); s = np.where(c, k, s); d = np.where(c, e, d)
        p.c *= s[..., None]; g = d2 - d; p.c *= (.7 + .3 * smooth(.6, 3, g))[..., None]; mix(p, 1 - smooth(.5, 1.3, g), joint); return p
    return f
def bricks(rgb, mortar=(40, 36, 40), h=6, w=12, amp=.2):
    def f(p): b = p.y // h; x = (p.x + (b % 2) * w / 2); q = new(rgb, amp, 5); k = 1 + .14 * np.sin((x // w) * 5.1 + b * 3.3); m = p.y < 31; p.c[m] = (q.c * k[..., None])[m]; j = ((p.y % h < .9) | (x % w < .9)) & m; p.c[j] = V(*mortar)
    return f
def boards(rgb, n=6, top=3, nails=True, rail=None):
    def f(p):
        for i in range(-(-32 // n)): x = i * n; h = top + (i * 37 % 5) * .5; q = new(rgb, .2, 7 + i); m = p.R(x, h, n - .6, 31 - h); p.c[m] = (q.c * (1.15 - .06 * (p.x - x) + .06 * np.sin(p.y * 1.3 + i * 2))[..., None])[m]; p.rect(x + n - .6, h, .6, 31 - h, tuple(c * .3 for c in rgb)); nails and [p.oval(x + n * .45, y, .5, .5, (30, 26, 26)) for y in (8, 25)]
        rail and [p.rect(0, y, 32, 2.6, rail) for y in (9, 22)]
    return f
def hedge(rgb, dots=(), n=70, seed=3):
    def f(p):
        R = np.random.default_rng(abs(int(seed))); p.rect(0, 2, 32, 29, tuple(c * .4 for c in rgb))
        for i in range(n): x, y, r = R.random() * 34 - 1, 2 + R.random() * 27, 1.6 + R.random() * 2; k = .55 + .7 * R.random() - .012 * y; p.oval(x, y, r, r * .8, tuple(min(255, c * k) for c in rgb)); p.oval(x - r * .3, y - r * .3, r * .4, r * .25, tuple(min(255, c * k * 1.35) for c in rgb))
        for i, c in enumerate(dots): x, y = 4 + R.random() * 24, 4 + R.random() * 22; ball3(p, x, y, 2.2, 2.2, c, 1.2, i)
    return f
def drape(rgb, trim=None, seed=2):
    def f(p): q = new(rgb, .1, seed); m = p.y < 31; p.c[m] = (q.c * (.72 + .45 * np.sin(p.x * np.pi / 4 + .5 * np.sin(p.y * .3)))[..., None])[m]; trim and (p.rect(0, 0, 32, 3, trim), [p.oval(x, 3, 4, 3, trim) for x in (0, 8, 16, 24, 32)])
    return f
def shelf(rgb, things, back=None):
    """three boards of things; things(p, x, y, i): one that stands at (x, y)"""
    def f(p): p.rect(0, 0, 32, 31, back or tuple(c * .4 for c in rgb)); [things(p, x + 4, y, i + 4 * j) for j, y in enumerate((10, 20.4, 30)) for i, x in enumerate((0, 8, 16, 24))]; [p.rect(0, y, 32, 1.6, rgb) for y in (10, 20.4, 29.6)]
    return f
def shed(p, col, roof, hole=(8, 8, 14), x=4, w=24, y=11): rect3(p, x, y, w, 30 - y, col, 2.4, 2); [p.rect(x + i * 4, y, .6, 30 - y, tuple(c * .55 for c in col)) for i in range(1, int(w // 4))]; poly3(p, [(x - 3, y + 1.6), (x + w / 2, y - 9), (x + w + 3, y + 1.6)], roof, 2.4, 3); p.rect(x + w / 2 - 5, y + 5, 10, 25 - y, hole)
def box(p, col, x=6, y=14, w=20, h=15, band=None, seed=1): rect3(p, x, y, w, h, col, 2.4, seed); band and [p.rect(a, y, 1.8, h, band) for a in (x + w * .18, x + w * .74)]; p.rect(x, y + h * .32, w, .8, tuple(c * .5 for c in col))
def barrel(p, col, hoop=(80, 80, 90), top=None, x=16, y=20): m = pmask(p, curve([(x - 7, y - 9), (x - 9, y), (x - 7, y + 9), (x + 7, y + 9), (x + 9, y), (x + 7, y - 9), (x - 7, y - 9)], 5)); form(p, m, col, 3, 4); [p.line(x - 8.4, y + d, x + 8.4, y + d, .8, hoop) for d in (-5, 5)]; p.oval(x, y - 9, 7, 2.6, tuple(c * .5 for c in col)); top and p.oval(x, y - 9, 5.8, 1.9, top)
def post(p, col, x=16, y=6, r=1.6, foot=True): limb(p, [(x, 30), (x, (30 + y) / 2), (x, y)], r, r * .85, col, 1, .08); foot and p.rect(x - 4, 28, 8, 2.2, tuple(c * .7 for c in col))
def sheet_(p, x=16, y=16, a=.2, col=(222, 212, 184), ink=(110, 30, 40)): c, s = np.cos(a), np.sin(a); q = lambda u, v: (x + u * c - v * s, y + u * s + v * c); p.poly([q(-6, -4), (q(6, -4)), q(6, 4), q(-6, 4)], col); [p.line(*q(-4.6, v), *q(4, v), .35, ink) for v in (-2.2, 0, 2.2)]
def bits(col, n=6, r=1.4, seed=2, flat=.6): return lambda p: [p.oval(5 + x * 22, 5 + y * 22, r * (.7 + .6 * z), r * flat * (.7 + .6 * z), tuple(c * (.7 + .5 * z) for c in col)) for x, y, z in np.random.default_rng(seed).random((n, 3))]
def splash(col=(110, 14, 20), seed=12): return lambda p: mix(p, smooth(.1, .3, 1 - np.hypot(p.x - 16, p.y - 17) / 11 + .5 * rough(seed, 5)) * .85, col)
def hidden(col, tip=(230, 230, 236), n=6, h=9):
    """a trap: points in the ground, and once it's gone off"""
    def f(p, sprung):
        shadow(p, 16, 18, 13, 10, .5)
        for i in range(n): x, y = 7 + (i % 3) * 9, 14 + (i // 3) * 11; k = 3 if sprung else h + (i * 5) % 4; p.poly([(x - 2.3, y), (x + 2.3, y), (x + .5, y - k)], col); p.poly([(x + .5, y), (x + 2.3, y), (x + .5, y - k)], tuple(c * .6 for c in col)); sprung or p.oval(x + .5, y - k + .8, .5, .8, tip)
    return f
# ------------------------------------------------------------------ who walks around, put together
def bug(draw, leg=(50, 40, 34), lift=True):
    def f(step):
        p = Pic(32, 32)
        for i in range(4):
            for s in (-1, 1): h = (i + step) % 2 * 3; limb(p, [(16 + s * 5, 20), (16 + s * (9 + i * 1.6), 9 + i * 3 - h), (16 + s * (12 + i), 21 + i * 2.4 - h)], 1.3, .55, leg, i, .1)
        draw(p); return p.outline(.55)
    return f
def grin(p, x, y, r, eyes=(255, 220, 90), th=(240, 236, 220), dark=(20, 12, 20), gl=None, er=.24, n=6, my=.12):
    """a small face, for something small; r: half its width"""
    q = p.O(x - r * .42, y - r * .28, r * er, r * er * 1.15) | p.O(x + r * .42, y - r * .28, r * er, r * er * 1.15); glow(p, q, gl or eyes, r * .18, .7); p.put(q, V(*eyes)); [p.oval(x + s * r * .42, y - r * .25, r * er * .34, r * er * .75, dark) for s in (-1, 1)]
    p.poly([(x - r * .7, y + r * my), (x + r * .7, y + r * my), (x + r * .45, y + r * (my + .54)), (x - r * .45, y + r * (my + .54))], dark); w = r * 1.4 / n; [p.poly([(x - r * .7 + i * w, y + r * my - .1), (x - r * .7 + (i + 1) * w, y + r * my - .1), (x - r * .7 + (i + .5) * w, y + r * (my + .34))], th) for i in range(n)]
def grasp(mound, col, cuff=None, held=None, bumps=None):
    def f(k):
        p = Pic(32, 32); m = p.O(16, 26, 12.4, 5); p.put(m, V(*mound), 1 + .5 * noise(32, 32, 3, 4))
        if k == 0: [p.oval(11 + i * 5, 22.6 - i % 2 * 1.6, 1.6, 2.4, bumps or col) for i in range(3)]; return p
        y = 13 if k == 1 else 9; limb(p, [(16, 27), (15, 20), (16, y + 5)], 3.6, 3, col, 3, .2); held and held(p, 16, y - 1)
        for i in range(5): a = -1.1 + i * .55; limb(p, [(16, y + 6), (16 + np.sin(a) * 8, y + 2 - np.cos(a) * 3), (16 + np.sin(a) * (12 if k == 1 else 8), y - np.cos(a) * (9 if k == 1 else 3))], 1.7, .8, tuple(min(255, c * 1.06) for c in col), i + 7, .2)
        cuff and p.rect(11.4, 20.6, 9.2, 3.2, cuff); return p
    return f
def walker(coat, legs, head_, held=None, skin=(150, 140, 120), coat2=None, skirt=False):
    """somebody, 32 x 48; head_(p, x): around (x, 13); held(p, k): in the right hand, at (28, 28)"""
    def f(step):
        p = Pic(32, 48); k = step * 2 - 1; [p.rect(16 + s * 4 - 2.2, 37 - (s * k > 0) * 2, 4.4, 9, legs) for s in (-1, 1)]
        p.poly([(5 if skirt else 8, 44 if skirt else 39), (10, 20), (22, 20), (27 if skirt else 24, 44 if skirt else 39)], coat); coat2 and p.poly([(13, 20), (19, 20), (17.4, 33), (14.6, 33)], coat2)
        p.line(10.4, 23, 5, 33 - k, 2.1, tuple(c * .85 for c in coat)); p.line(21.6, 23, 27.4, 28 + k, 2.1, tuple(c * .85 for c in coat)); p.oval(5, 34.6 - k, 2, 2.2, skin); p.round(.3, .4); head_(p, 16 - k * .5); held and held(p, k); p.oval(27.8, 29 + k, 2.1, 2.1, skin); return p.outline(.5)
    return f
def costumed(colors, wear_, limbs_, body):
    """Pumpko on the hunt, in a month's clothes; wear_(p, cx, cy, R): what's on his head, the same as in the lobby"""
    def f(step, mood=0):
        with oa.dressed(**colors): p = oa.stalker(step, mood, limbs_, body)
        wear_(p, 32, 23, 21); return p
    return f
def crewlo(body, eye_, leg, hand_, mound, hat, coat, legs, skin, fire, limb_, brim=None):
    """their half-block versions, in the palette's letters"""
    b = brim or hat; tr = lambda rows, m: [''.join(m.get(c, c) for c in r) for r in rows]
    return ([tr(r, dict(d=leg, y=eye_, o=body, Y='K')) for r in (['d..d', 'yooy', 'oYYo', 'd.d.'], ['.dd.', 'yooy', 'oYYo', '.d.d'])], [tr(r, dict(e=hand_, d=mound)) for r in (['....', '....', '.e.e', 'dddd'], ['e.ee', 'eeee', '.ee.', 'dddd'], ['....', 'eeee', '.ee.', 'dddd'])],
        [tr(r, dict(d=hat, T=skin, R=coat, n=coat, y=legs)) for r in (['.dd.', 'KTTK', 'TRRT', 'nnnn', '.nn.', 'y..y'], ['.dd.', 'KTTK', 'TRRT', 'nnnn', '.nn.', '.yy.'])], tr(['..HHHH..', '.bbbbbb.', '.oooooo.', 'oYooYooq', 'oYYooYYo', 'oooooooo', 'oYoYoYoo', '.oYYYYo.', 'h.dddd.h', 'h.h..h.h'], dict(H=hat, b=b, o=body if 0 else fire[0], q=fire[0], Y=fire[1], h=limb_, d=coat)))
def patch(p, colors, wear_, arm, body=None, cx=322, cy=128, R=112, hot=1., claws=None, roots=None):
    """him, in the middle of a lobby: the arms, whatever holds him up, the head and what's on it"""
    limb(p, [(cx - 34, 214), (cx - 96, 206), (cx - 146, 240), (cx - 168, 262)], 16, 8, arm, 41); limb(p, [(cx + 34, 214), (cx + 98, 202), (cx + 150, 236), (cx + 170, 258)], 16, 8, arm, 42); body(p, cx) if callable(body) else limb(p, [(cx, 196), (cx + 4, 240), (cx - 6, 304)], 34, 40, body or arm, 43)
    with oa.dressed(**colors): head(p, cx, cy, R, 0, .8, hot, 3, .95)
    wear_(p, cx, cy, R); claw(p, cx - 166, 256, -1, 50, 9, claws or arm, 70); claw(p, cx + 168, 252, 1, 50, 9, claws or arm, 80)
def gotcha(colors, back, claws, wear_=None, extra=None):
    """what you see when he gets you"""
    p = Pic(640, 352); p.c[:] = V(*back); p.a[:] = 1
    with oa.dressed(**colors): head(p, 320, 160, 268, 1, 1., 1.15, 3, .74)
    wear_ and wear_(p, 320, 160, 268); claw(p, 84, 92, 1, 120, 24, claws, 5); claw(p, 560, 96, -1, 120, 24, claws, 9); extra and extra(p); return vignette(p, .85)
def town(p, col=(14, 13, 22), hill=(18, 17, 28), win=(226, 150, 40), y0=202, gap=(196, 430), seed=4, tower=True, roof=None):
    """the town on its hill"""
    R = np.random.default_rng(abs(int(seed))); top = y0 - 6 + 22 * np.sin(p.x / 90. + .8) + 6 * np.sin(p.x / 23.); p.put(p.y > top, V(*hill))
    for i in range(15):
        x = 8 + i * 43 + R.random() * 14; w = 20 + R.random() * 16; h = 20 + R.random() * 26; y = y0 + 22 * np.sin(x / 90. + .8)
        if gap[0] < x < gap[1] or tower and 488 < x < 552: continue
        p.poly([(x, y + 14), (x, y - h), (x + w / 2, y - h - 15), (x + w, y - h), (x + w, y + 14)], col); roof and p.poly([(x - 3, y - h + 2), (x + w / 2, y - h - 18), (x + w + 3, y - h + 2)], roof)
        for k in range(2):
            if R.random() < .6: X, Y = x + 4 + k * w * .45, y - h * .6; glim(p, p.R(X, Y, 5, 7), win, win, 3, .5)
    if tower: x = 508; p.poly([(x, 216), (x, 112), (x + 15, 70), (x + 30, 112), (x + 30, 216)], tuple(c * .85 for c in col)); m = p.O(x + 15, 124, 8, 8); glim(p, m, (220, 206, 150), win, 5, .4); p.line(x + 15, 124, x + 15, 117.4, .8, (20, 10, 10)); p.line(x + 15, 124, x + 19, 126, .8, (20, 10, 10))
