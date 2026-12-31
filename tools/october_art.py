"""PUMPKO -- October.  Everything creepy is drawn here, by code: Pumpko, the
farm, what crawls on it, and the bosses.  Units: a text cell is 8 x 16."""
import contextlib
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont
from draw import Pic, S, noise
def V(*c): return np.array(c, float)
def blur(m, r): return np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r * S))) / 255.
def glow(p, m, col, r, k=1.):
    """light spilling out of a mask, onto whatever is there"""
    g = blur(m.astype(float), r); p.c += g[..., None] * V(*col) * k; return p
def smooth(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def pmask(p, pts):
    im = Image.new('L', (p.a.shape[1], p.a.shape[0])); ImageDraw.Draw(im).polygon([(x * S, y * S) for x, y in pts], fill=255); return np.asarray(im) > 127
def curve(pts, n=24):
    """a smooth line through the points"""
    P = np.array(pts, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.arange(n) / n: out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(v) for v in out] + [tuple(P[-1])]
def limb(p, pts, r0, r1, col, seed=0, knots=.25, dark=.45):
    """a root, a vine, an arm: thick at the start, thin at the end, round, rough"""
    C = curve(pts, 14); n = len(C); seed = abs(int(seed)); R = np.random.default_rng(seed)
    wob = 1 + knots * np.interp(np.arange(n), np.linspace(0, n, 9), R.random(9) * 2 - 1); x0 = max(0, int((min(c[0] for c in C) - r0 * 2) * S)); x1 = int((max(c[0] for c in C) + r0 * 2) * S) + 1; y0 = max(0, int((min(c[1] for c in C) - r0 * 2) * S)); y1 = int((max(c[1] for c in C) + r0 * 2) * S) + 1
    y1 = min(y1, p.a.shape[0]); x1 = min(x1, p.a.shape[1])
    if y1 <= y0 or x1 <= x0: return p
    X, Y = p.x[y0:y1, x0:x1], p.y[y0:y1, x0:x1]; b = np.full(X.shape, 1e9); s = np.zeros(X.shape)
    for i in range(n - 1):
        (ax, ay), (bx, by) = C[i], C[i + 1]; dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy + 1e-9; t = np.clip(((X - ax) * dx + (Y - ay) * dy) / L, 0, 1); r = (r0 + (r1 - r0) * (i + t) / n) * wob[i]
        px, py = X - ax - t * dx, Y - ay - t * dy; d = np.hypot(px, py) / np.maximum(r, .05); k = d < b; b[k] = d[k]; s[k] = ((-px - py * 1.3) / np.maximum(r, .05))[k]
    m = b < 1; f = np.clip(1 - dark * b ** 2 + .38 * s, .15, 1.7) * (1 + .16 * noise(p.w, p.h, 2.2, seed + 5, box=(y0, y1, x0, x1))); p.c[y0:y1, x0:x1][m] = (V(*col) * f[..., None])[m]; p.a[y0:y1, x0:x1][m] = 1; return p

# ------------------------------------------------------------------ Pumpko
SKIN = V(214, 96, 18); ROT, FLESH, STEM = (66, 74, 22), (120, 44, 6), (84, 92, 34); FIRE = ((255, 236, 130), (250, 120, 12), (255, 120, 20), (255, 90, 10))      # inside: the top, the bottom, and what spills out
@contextlib.contextmanager
def dressed(skin, rot, flesh, stem, fire):
    """Pumpko in a month's colors, as long as it's on"""
    global SKIN, ROT, FLESH, STEM, FIRE
    keep = SKIN, ROT, FLESH, STEM, FIRE; SKIN, ROT, FLESH, STEM, FIRE = V(*skin), rot, flesh, stem, fire
    try: yield
    finally: SKIN, ROT, FLESH, STEM, FIRE = keep
def carve(p, m, hot=1., rim=2.2):
    """a hole cut in the shell: thick flesh at the edge, candlelight inside"""
    edge = blur(m, rim) ; inner = m & (blur(m, rim * .8) > .72)
    p.put(m, V(*FLESH)); g = smooth(0, 1, np.clip((p.y - p.y[m].min()) / (np.ptp(p.y[m]) + 1e-6), 0, 1)); fire = V(*FIRE[0]) * (g[..., None]) + V(*FIRE[1]) * (1 - g[..., None]); p.put(inner, fire * hot); return m
def head(p, cx, cy, R, mood=0, rot=1., hot=1., seed=3, squash=.84, stem=True):
    """his head: ribbed, rotten, lit from inside.  mood 0 grin, 1 gaping, 2 out cold"""
    u = (p.x - cx) / R; v = (p.y - cy) / (R * squash); d = np.sqrt(u * u + v * v); lob = np.arctan2(v, u); shell = d < 1 + .035 * np.cos(lob * 9 + .6) + .012 * noise(p.w, p.h, R * .3, seed)
    w = np.clip(u / np.sqrt(np.clip(1 - v * v * .82, .06, 1)), -1, 1); rib = np.abs(np.cos(np.arcsin(w) * 4.5)); f = (.34 + .66 * rib ** .55) * np.clip(1.06 - .62 * d ** 2.4 - .30 * (u * .5 + v * .75), .1, 1.4) * (1 + .10 * noise(p.w, p.h, 3, seed + 1))
    sick = smooth(.12, .5, noise(p.w, p.h, R * .55, seed + 2) + .35 * v) * min(.92, .75 * rot); col = SKIN * (1 - sick[..., None]) + V(*ROT) * sick[..., None]; p.put(shell, col, f)
    # the stem, a dead twist
    if stem: limb(p, [(cx - R * .02, cy - R * squash * .86), (cx + R * .05, cy - R * squash * 1.12), (cx + R * .24, cy - R * squash * 1.3), (cx + R * .33, cy - R * squash * 1.22)], R * .13, R * .06, STEM, seed, .3)
    X = lambda x: cx + x * R; Y = lambda y: cy + y * R * squash; holes = np.zeros(p.a.shape, bool); eyes = holes
    if mood == 2:
        for sx in (-1, 1):
            for a, b in (((.2, -.36), (.56, -.06)), ((.56, -.36), (.2, -.06))): p.line(X(sx * a[0]), Y(a[1]), X(sx * b[0]), Y(b[1]), R * .035, (30, 12, 4))
    else:
        for sx in (-1, 1):                              # slanted, too far apart, one bigger than the other
            k = 1.12 if sx < 0 else .94; pts = [(X(sx * .13 * k), Y(-.10)), (X(sx * .30 * k), Y(-.30)), (X(sx * .66 * k), Y(-.52 * k)), (X(sx * .60 * k), Y(-.18)), (X(sx * .38 * k), Y(-.03))]; m = pmask(p, pts); carve(p, m, hot, R * .026); holes |= m
            q = p.O(X(sx * .40 * k), Y(-.22), R * .035, R * .085); p.put(q & m, V(20, 4, 0))
        m = pmask(p, [(X(-.02), Y(-.02)), (X(.09), Y(.15)), (X(.01), Y(.11)), (X(-.09), Y(.16))]); carve(p, m, hot * .9, R * .02); holes |= m
    eyes = holes.copy()
    # the mouth: a grin wider than it ought to be, then teeth
    drop = {0: .0, 1: .34, 2: -.1}[mood]; n = 60; t = np.linspace(-1, 1, n); up = .30 + .20 * (1 - np.abs(t) ** 1.6) - .36 * np.abs(t) ** 3 + 0 * t; lo = up + (.10 + .24 * (1 - t * t) ** .7) + drop * (1 - t * t) ** .8; lo[0] = up[0]; lo[-1] = up[-1]; R0 = np.random.default_rng(seed + 9)
    top = [(X(.80 * a), Y(b)) for a, b in zip(t, up)]; bot = [(X(.80 * a), Y(b)) for a, b in zip(t, lo)]; m = pmask(p, top + bot[::-1]); teeth = np.zeros_like(m)
    for k in range(9):
        a = -.76 + k * .19 + R0.random() * .04; w = .055 + R0.random() * .035; i = int((a + 1) / 2 * (n - 1)); h = (lo[i] - up[i]) * (.42 + .3 * R0.random()); teeth |= pmask(p, [(X(.8 * (a - w)), Y(up[i] - .05)), (X(.8 * (a + w)), Y(up[i] - .05)), (X(.8 * (a + w * .1)), Y(up[i] + h))])
        a += .095; i = min(n - 1, int((a + 1) / 2 * (n - 1))); h = (lo[i] - up[i]) * (.35 + .3 * R0.random()); teeth |= pmask(p, [(X(.8 * (a - w)), Y(lo[i] + .05)), (X(.8 * (a + w)), Y(lo[i] + .05)), (X(.8 * a), Y(lo[i] - h))])
    m2 = m & ~teeth; carve(p, m2, hot * (1.05 if mood != 2 else .25), R * .022); holes |= m2
    # stitches and cracks
    for a, b, c2, d2 in ((-.92, .02, -.70, .30), (.70, -.70, .88, -.40)):
        p.line(X(a), Y(b), X(c2), Y(d2), R * .014, (40, 14, 6))
        for k in range(4): s = (k + .5) / 4; x, y = a + (c2 - a) * s, b + (d2 - b) * s; p.line(X(x - .06), Y(y + .05), X(x + .06), Y(y - .05), R * .012, (24, 10, 8))
    if mood != 2: glow(p, holes, FIRE[2], R * .11, .55 * hot); glow(p, holes, FIRE[3], R * .035, .4 * hot)
    p.him = dict(shell=shell, holes=holes, eyes=eyes, mouth=m, teeth=m & teeth, fire=FIRE[2], skin=SKIN); return holes      # for what he wears: worn.py
def night(p, horizon, top=(6, 8, 22), low=(40, 22, 44), seed=1, moon=None):
    t = np.clip(p.y / horizon, 0, 1)[..., None]; p.c[:] = V(*top) * (1 - t) + V(*low) * t; p.a[:] = 1
    if moon:
        x, y, r = moon; m = p.O(x, y, r, r); glow(p, m, (150, 140, 90), r * 1.3, .55); p.put(m, V(226, 214, 160), 1 + .10 * noise(p.w, p.h, r * .5, seed + 3) - .35 * smooth(.3, 1.1, np.hypot(p.x - x - r * .3, p.y - y - r * .3) / r))
    c = noise(p.w, p.h, 90, seed) + .5 * noise(p.w, p.h, 36, seed + 1) + .25 * noise(p.w, p.h, 14, seed + 2); c = smooth(.05, 1.1, c) * (1 - t[..., 0] * .5); p.c = p.c * (1 - .6 * c[..., None]) + V(34, 28, 52) * .6 * c[..., None]; return p
def dead_tree(p, x, y, h, seed, col=(20, 16, 22), lean=0.):
    R = np.random.default_rng(seed)
    def branch(x, y, a, L, r, depth):
        x2, y2 = x + np.cos(a) * L, y - np.sin(a) * L; mid = (x + (x2 - x) * .5 + (R.random() - .5) * L * .3, y + (y2 - y) * .5 + (R.random() - .5) * L * .2); limb(p, [(x, y), mid, (x2, y2)], r, r * .55, col, int(R.integers(9999)), .2)
        if depth:
            for k in range(2 + (depth > 2)): branch(x2, y2, a + (R.random() - .5) * 2.1, L * (.55 + .25 * R.random()), r * .55, depth - 1)
    branch(x, y, np.pi / 2 + lean, h * .4, h * .055, 4); return p
def grave(p, x, y, w, h, seed, col=(74, 76, 92)):
    m = p.R(x, y - h + w / 2, w, h - w / 2) | p.O(x + w / 2, y - h + w / 2, w / 2, w / 2); p.put(m, V(*col), (1.1 - .5 * (p.x - x) / w) * (1 + .18 * noise(p.w, p.h, 4, seed))); p.rect(x + w * .25, y - h * .62, w * .5, h * .05, (34, 34, 44)); p.rect(x + w * .25, y - h * .48, w * .38, h * .05, (34, 34, 44)); return p
def ground(p, y, seed, a=(26, 26, 18), b=(44, 34, 20)):
    m = p.y > y + 3 * noise(p.w, p.h, 60, seed); n = smooth(-.6, .7, noise(p.w, p.h, 12, seed + 1) + .5 * noise(p.w, p.h, 4, seed + 2)); p.put(m, V(*a) * (1 - n[..., None]) + V(*b) * n[..., None], np.clip(.6 + .9 * (p.y - y) / (p.h - y + 1), .4, 1.5)); return p
def fog(p, y0, y1, seed, k=.35, col=(90, 88, 120)):
    f = smooth(-.3, .9, noise(p.w, p.h, 120, seed) + .5 * noise(p.w, p.h, 44, seed + 1)) * smooth(y0, (y0 + y1) / 2, p.y) * (1 - smooth((y0 + y1) / 2, y1, p.y)) * k; p.c = p.c * (1 - f[..., None]) + V(*col) * f[..., None]; return p
def vignette(p, k=.7): d = np.hypot((p.x - p.w / 2) / p.w, (p.y - p.h / 2) / p.h); p.c *= (1 - k * smooth(.36, .78, d))[..., None]; return p
def claw(p, x, y, dx, L, r, col, seed):
    """a long hand: four fingers too many joints long"""
    for i in range(4):
        a = -.5 + i * .42; X = x + dx * L * np.cos(a) * .55; Y = y + L * np.sin(a) * .55 + 1; limb(p, [(x, y), (X, Y - L * .12), (X + dx * L * .32, Y + L * (.12 + .1 * i)), (X + dx * L * .26, Y + L * (.42 + .06 * i))], r * .62, r * .10, col, seed + i, .3)
def flame(p, x, y, h, w=5):
    m = pmask(p, curve([(x - w, y), (x - w * .7, y - h * .5), (x + w * .3, y - h), (x + w * .9, y - h * .4), (x + w, y)], 6)); glow(p, m, (255, 100, 10), w * 1.6, .6); p.put(m, V(255, 120, 16)); m = pmask(p, curve([(x - w * .5, y), (x - w * .3, y - h * .3), (x + w * .2, y - h * .6), (x + w * .5, y - h * .25), (x + w * .5, y)], 6)); p.put(m, V(255, 230, 120))
def round3(p, m, col, r, seed=0): h = blur(m.astype(float), r); p.put(m, V(*col), np.clip(.35 + .95 * np.clip(h * 2 - 1, 0, 1) ** .6 - .25 * ((p.x - p.x[m].mean()) + (p.y - p.y[m].mean())) / (np.ptp(p.x[m]) + 1), .15, 1.5) * (1 + .14 * noise(p.w, p.h, max(1.5, r * .4), seed))); return m
def wear(p, cx, cy, R, night, squash=.84):
    """what he puts on for the occasion, over a head that's drawn already"""
    X = lambda x: cx + x * R; Y = lambda y: cy + y * R * squash; P = lambda pts, n=8: pmask(p, curve([(X(a), Y(b)) for a, b in pts], n))
    if night == 1:                                      # a crown of candles
        round3(p, P([(-.62, -.72), (0, -.98), (.62, -.72), (.60, -.58), (0, -.82), (-.60, -.58), (-.62, -.72)]), (120, 92, 40), R * .05, 1)
        for i in range(5): x = -.5 + i * .25; y = -.98 + abs(i - 2) * .10; p.rect(X(x) - R * .045, Y(y - .24), R * .09, R * .28, (220, 206, 176)); flame(p, X(x), Y(y - .24), R * .24, R * .05)
    elif night == 2:                                    # a mask, with the holes in the right places.  Mostly
        m = P([(-.62, -.62), (0, -.86), (.62, -.62), (.70, 0), (.46, .62), (0, .92), (-.46, .62), (-.70, 0), (-.62, -.62)]); round3(p, m, (214, 206, 184), R * .3, 2); hot = np.zeros(p.a.shape, bool)
        for sx in (-1, 1): e = p.O(X(sx * .30), Y(-.18), R * .17, R * .13); p.put(e, V(14, 6, 6)); q = p.O(X(sx * .29), Y(-.16), R * .06, R * .06); p.put(q, V(255, 150, 30)); hot |= q
        for x, y in [(x * .16, .30 + abs(x) * -.03) for x in (-2, -1, 0, 1, 2)] + [(x * .16 + .08, .50) for x in (-2, -1, 0, 1)] + [(x * .2, -.52) for x in (-1, 0, 1)] + [(-.5, .1), (.5, .1), (-.46, .26), (.46, .26)]: p.oval(X(x), Y(y), R * .035, R * .035, (30, 22, 20))
        [limb(p, [(X(-.40 + i * .09), Y(-.66 + abs(i - 1.5) * .05)), (X(-.38 + i * .08), Y(-.44)), (X(-.34 + i * .06), Y(-.30))], R * .035, R * .02, (150, 18, 22), 60 + i, .2) for i in range(4)]; p.line(X(.2), Y(-.75), X(.42), Y(.05), R * .014, (60, 40, 36)); [p.line(X(sx * .64), Y(-.2), X(sx * .97), Y(-.26), R * .03, (50, 34, 26)) for sx in (-1, 1)]; glow(p, hot, (255, 110, 20), R * .07, .9)
        limb(p, [(X(.52), Y(.2)), (X(.53), Y(.4)), (X(.5), Y(.58))], R * .03, R * .012, (150, 16, 18), 3, .1)
    elif night == 3:                                    # not him at all
        for sx in (-1, 1): limb(p, [(X(sx * .42), Y(-.68)), (X(sx * .86), Y(-1.10)), (X(sx * 1.10), Y(-.74)), (X(sx * .92), Y(-.36)), (X(sx * 1.14), Y(-.18))], R * .16, R * .03, (120, 104, 78), 5 + sx, .3); limb(p, [(X(sx * .80), Y(-.04)), (X(sx * 1.08), Y(-.06)), (X(sx * 1.30), Y(.10))], R * .10, R * .02, (84, 58, 44), 7 + sx, .2)
        for i in range(17): a = -.72 + i * .09; limb(p, [(X(a), Y(.62 - abs(a) * .5)), (X(a * 1.05), Y(.95 - abs(a) * .3)), (X(a * 1.1 + .02 * (i % 3 - 1)), Y(1.28 - abs(a) * .5 + .1 * (i % 2)))], R * .05, R * .01, (62, 54, 50) if i % 2 else (96, 86, 78), 40 + i, .3)
        [limb(p, [(X(sx * .10), Y(-.26)), (X(sx * .36), Y(-.50)), (X(sx * .74), Y(-.62))], R * .07, R * .03, (40, 32, 30), 9 + sx, .5) for sx in (-1, 1)]
        limb(p, [(X(.02), Y(.42)), (X(.10), Y(.74)), (X(-.06), Y(1.02)), (X(.10), Y(1.26)), (X(.24), Y(1.18))], R * .10, R * .03, (178, 30, 48), 11, .1)
    elif night == 4:                                    # it was somebody's hat
        round3(p, P([(-.66, -.62), (-.40, -1.10), (.16, -1.42), (.70, -1.14), (1.06, -.62), (.94, -.52), (.66, -.84), (.62, -.60), (0, -.86), (-.66, -.62)]), (170, 22, 28), R * .14, 3)
        for i in range(9): x = -.66 + i * .165; round3(p, p.O(X(x), Y(-.62 - .24 * (1 - (x / .7) ** 2)), R * .13, R * .11), (226, 222, 212), R * .05, 10 + i)
        round3(p, p.O(X(1.02), Y(-.50), R * .14, R * .14), (226, 222, 212), R * .06, 4); [limb(p, [(X(x), Y(-.6)), (X(x), Y(-.6 + L / 2)), (X(x), Y(-.6 + L))], R * .025, R * .012, (130, 10, 14), i, .1) for i, (x, L) in enumerate(((-.44, .34), (.1, .16), (.5, .28)))]
    elif night == 5:                                    # a party hat, and midnight
        big = R > 45                              # the lobby: there's room for a proper hat, and a proper clock
        m = P([(-.58, -.68), (-.24, -1.2), (.10, -1.70), (.48, -1.2), (.72, -.70), (.06, -.78), (-.58, -.68)] if big else [(-.40, -.74), (-.16, -1.2), (.10, -1.66), (.24, -1.2), (.38, -.76), (0, -.92), (-.40, -.74)], 3); round3(p, m, (70, 50, 150), R * .12, 5); q = np.sin((p.x * .7 + p.y) / R * 14) > .55; p.c[m & q] = p.c[m & q] * .3 + V(240, 200, 60) * .7
        for i in range(9): a = i * .7; limb(p, [(X(.10), Y(-1.64)), (X(.10 + .10 * np.cos(a)), Y(-1.72 + .1 * np.sin(a))), (X(.10 + .24 * np.cos(a)), Y(-1.66 + .2 * np.sin(a)))], R * .03, R * .01, ((240, 200, 60), (220, 60, 90), (90, 200, 220))[i % 3], i, .1)
        p.oval(X(-.92), Y(.52), R * .22, R * .22, (150, 116, 50)); p.oval(X(-.92), Y(.52), R * .18, R * .18, (230, 224, 204)); 
        for i in range(12 if big else 0): a = i * np.pi / 6; p.line(X(-.92 + .125 * np.sin(a)), Y(.52 - .125 * np.cos(a)), X(-.92 + .152 * np.sin(a)), Y(.52 - .152 * np.cos(a)), R * (.018 if i % 3 else .03), (60, 40, 30))
        for dx, dy, w in ((-.008, .125, .018), (-.012, .075, .028)) if big else ((0, .52 - .36, .02), (-.945 + .92, .52 - .40, .03)): p.line(X(-.92), Y(.52), X(-.92 + dx), Y(.52 - dy), R * w, (20, 10, 10))
    elif night == 6:                                    # hearts in his eyes.  They aren't his
        hot = np.zeros(p.a.shape, bool)
        for sx, k in ((-1, 1.1), (1, .95)):
            x, y, r = X(sx * .37), Y(-.26), R * .20 * k; m = p.O(x - r * .5, y - r * .3, r * .62, r * .58) | p.O(x + r * .5, y - r * .3, r * .62, r * .58) | pmask(p, [(x - r * 1.07, y - r * .1), (x + r * 1.07, y - r * .1), (x, y + r * 1.25)]); p.put(blur(m.astype(float), R * .02) > .15, V(50, 6, 16)); round3(p, m, (250, 50, 90), R * .06, 6); hot |= m; limb(p, [(x, y + r), (x + 1, y + r * 1.9), (x, y + r * 2.6)], R * .03, R * .014, (190, 14, 40), 6, .1)
        glow(p, hot, (255, 40, 90), R * .10, .8)
        if R > 45: return p
        p.line(X(-1.24), Y(-.80), X(-.80), Y(-.62), R * .025, (150, 110, 60)); p.line(X(.84), Y(-.1), X(1.24), Y(.08), R * .025, (150, 110, 60)); p.poly([(X(1.24), Y(-.06)), (X(1.44), Y(.16)), (X(1.16), Y(.18))], (190, 192, 200)); [p.line(X(-1.24 + i * .07), Y(-.80 + i * .03), X(-1.32 + i * .07), Y(-.98 + i * .03), R * .02, (200, 40, 50)) for i in range(3)]
    elif night == 7:                                    # a clown.  Of course it's a clown
        for sx in (-1, 1):
            for i, (x, y, r) in enumerate(((.86, -.52, .26), (1.06, -.24, .24), (.70, -.84, .24), (1.02, .04, .18))): round3(p, p.O(X(sx * x), Y(y), R * r, R * r), (210, 40, 60) if sx < 0 else (60, 170, 80), R * .10, 20 + i)
            p.poly([(X(sx * .30), Y(-.80)), (X(sx * .42), Y(-.56)), (X(sx * .24), Y(-.56))], (240, 240, 230)); p.poly([(X(sx * .28), Y(.02)), (X(sx * .44), Y(.02)), (X(sx * .36), Y(.36))], (60, 90, 200))
        m = p.O(X(0), Y(.08), R * .16, R * .15); round3(p, m, (230, 30, 40), R * .08, 8); glow(p, m, (220, 20, 20), R * .05, .4); p.oval(X(-.05), Y(.01), R * .035, R * .03, (255, 200, 200))
    elif night == 8:                                    # borrowed.  She won't need it
        round3(p, P([(-1.20, -.60), (-.50, -.92), (.50, -.92), (1.20, -.60), (.52, -.60), (0, -.70), (-.52, -.60), (-1.20, -.60)]), (40, 34, 56), R * .10, 9); round3(p, P([(-.52, -.84), (-.26, -1.36), (-.06, -1.76), (.34, -1.90), (.22, -1.60), (.36, -1.30), (.52, -.84), (0, -.94), (-.52, -.84)], 5), (46, 38, 64), R * .14, 10)
        round3(p, P([(-.50, -.92), (0, -1.04), (.50, -.92), (.46, -1.06), (0, -1.18), (-.46, -1.06), (-.50, -.92)]), (120, 40, 130), R * .04, 11); p.rect(X(-.10), Y(-1.18), R * .20, R * .15, (220, 180, 60)); p.rect(X(-.05), Y(-1.13), R * .10, R * .07, (46, 38, 64))
    return p
def overlay(night):
    """what's worn, over his walking self: 64 x 56, sixteen higher than he is"""
    global SKIN
    p = Pic(64, 56); keep = SKIN
    if night == 3: SKIN = V(92, 58, 40); head(p, 32, 39, 21, 0, 0, 1.15, 5); SKIN = keep
    wear(p, 32, 39, 21, night); return p
def lobby(who=0):
    global SKIN
    p = Pic(640, 304); night(p, 230, moon=(118, 62, 34), seed=5); R = np.random.default_rng(4)
    # the town on the hill, a few windows still lit
    hill = p.y > 196 + 22 * np.sin(p.x / 90. + .8) + 6 * np.sin(p.x / 23.); p.put(hill, V(14, 13, 22))
    for i in range(15):
        x = 8 + i * 43 + R.random() * 14; w = 20 + R.random() * 16; h = 20 + R.random() * 26; y = 200 + 22 * np.sin(x / 90. + .8)
        if 200 < x < 430: continue
        p.poly([(x, y + 14), (x, y - h), (x + w / 2, y - h - 15), (x + w, y - h), (x + w, y + 14)], (12, 11, 19)); 
        for k in range(2):
            if R.random() < .55: X, Y = x + 4 + k * w * .45, y - h * .6; p.rect(X, Y, 5, 7, (226, 150, 40)); glow(p, p.R(X, Y, 5, 7), (200, 110, 20), 3, .5)
    x = 520; p.poly([(x, 206), (x, 130), (x + 14, 92), (x + 28, 130), (x + 28, 206)], (10, 9, 17)); p.oval(x + 14, 140, 6, 6, (190, 170, 110)); p.line(x + 14, 140, x + 14, 135, .7, (20, 10, 10)); p.line(x + 14, 140, x + 18, 142, .7, (20, 10, 10)); p.line(x + 14, 92, x + 14, 80, 1, (10, 9, 17)); p.line(x + 10, 85, x + 18, 85, 1, (10, 9, 17))
    ground(p, 232, 11); dead_tree(p, 48, 292, 250, 7, lean=-.08); dead_tree(p, 602, 296, 230, 22, lean=.1); fog(p, 176, 262, 31, .55)
    # him
    cx, cy = 322, 128; col = (58, 66, 26); bare = p.c.copy()
    limb(p, [(cx - 34, 214), (cx - 96, 206), (cx - 146, 240), (cx - 168, 262)], 16, 8, col, 41); limb(p, [(cx + 34, 214), (cx + 98, 202), (cx + 150, 236), (cx + 170, 258)], 16, 8, col, 42); limb(p, [(cx, 196), (cx + 4, 240), (cx - 6, 304)], 34, 40, (40, 30, 22), 43)
    for i in range(9): a = -40 + i * 10; limb(p, [(cx + a * .5, 204), (cx + a * 1.2, 236 + (i % 3) * 8), (cx + a * 1.5, 270 + (i % 4) * 8)], 5, 1.6, (70, 58, 34), 60 + i)
    import worn
    y, r = (146, 94) if who else (cy, 116); worn.night_behind(p, who, cx, y, r, r * .84); him = np.abs(p.c - bare).sum(-1) > 1
    keep = SKIN; SKIN = V(92, 58, 40) if who == 3 else keep; head(p, cx, y, r, 0, .0 if who == 3 else 1., 1.05, stem=who not in (3, 4, 5, 8)); g = worn.On(p, cx, y, r, .84); SKIN = keep
    near = blur(worn.shift(g.shell, 3, 15).astype(float), 9) * .75; near[g.shell | ~him] = 0; p.c *= (1 - near)[..., None]
    if who:
        worn.night_wear(p, g, who)
        R2 = np.random.default_rng(who)
        if who in (3, 4, 5): [p.oval(R2.random() * 640, R2.random() * 304, r, r, (214, 220, 236)) for r in .5 + R2.random(170) * 1.3]
        if who == 3:                                      # a chain, from hand to hand
            L = [(cx - 166 + i * 8.3, 290 - 34 * (i / 20. - 1) ** 2 + (i % 2) * 1.6) for i in range(41)]; m = np.zeros(p.a.shape, bool)
            for x, y in L: m |= p.O(x + 1, y + 6, 6, 3.6)
            p.c *= (1 - .55 * blur(m.astype(float), 2))[..., None]; [form_link(p, x, y, i) for i, (x, y) in enumerate(L)]
        if who == 6: [glow(p, m, (200, 20, 60), 5, .5) or p.put(m, V(220, 40, 80)) for m in (heart(p, 20 + R2.random() * 600, 10 + R2.random() * 170, 3 + R2.random() * 5) for i in range(16))]
        if who == 8: [witch(p, x, y, s) for x, y, s in ((88, 50, 1.), (520, 40, 1.2), (580, 92, .8), (190, 96, .7))]
        if who == 1: [head(p, 24 + i * 66, 190 + 8 * (i % 2), 9, i % 2, .5, 1., 200 + i) for i in range(10) if not 3 < i < 6]
    claw(p, cx - 166, 256, -1, 50, 9, col, 70); claw(p, cx + 168, 252, 1, 50, 9, col, 80)
    for i, (x, r) in enumerate(((96, 17), (150, 12), (214, 15), (446, 13), (500, 18), (556, 12))):
        y = 282 - (i % 3) * 5; head(p, x, y, r, 0, .6, .9, 90 + i)
    for i, (x, w, h) in enumerate(((20, 26, 40), (258, 20, 26), (398, 18, 22), (590, 28, 44))): grave(p, x, 300, w, h, i)
    fog(p, 236, 330, 52, .4, (60, 54, 84)); return vignette(p, .55)
def form_link(p, x, y, i): m = (p.O(x, y, 6, 3.4) & ~p.O(x, y, 3.8, 1.6)) if i % 2 else p.O(x, y, 5.4, 1.8); p.put(m, V(150, 150, 160), np.clip(1.2 - .12 * (p.y - y), .4, 1.5))
def heart(p, x, y, r): return p.O(x - r * .5, y, r * .6, r * .56) | p.O(x + r * .5, y, r * .6, r * .56) | pmask(p, [(x - r * 1.05, y + r * .2), (x + r * 1.05, y + r * .2), (x, y + r * 1.4)])
def witch(p, x, y, s):
    c = (8, 7, 14); p.line(x - 24 * s, y + 5 * s, x + 20 * s, y - 2 * s, 1. * s, c); p.poly([(x - 24 * s, y + 5 * s), (x - 36 * s, y + 1 * s), (x - 37 * s, y + 11 * s)], c); p.poly([(x - 9 * s, y + 4 * s), (x + 3 * s, y - 13 * s), (x + 9 * s, y + 1 * s)], c); p.oval(x + 5 * s, y - 14 * s, 4 * s, 4 * s, c); p.poly([(x - 3 * s, y - 16 * s), (x + 12 * s, y - 18 * s), (x + 1 * s, y - 30 * s)], c); p.poly([(x - 6 * s, y - 2 * s), (x - 26 * s, y - 8 * s), (x + 2 * s, y - 11 * s)], c)
def krampus():
    """when it's the other one who gets you"""
    global SKIN
    p = Pic(640, 352); p.c[:] = V(6, 6, 12); p.a[:] = 1; keep = SKIN; SKIN = V(96, 60, 42); head(p, 320, 168, 176, 1, 0, 1.12, 5, .8); SKIN = keep; wear(p, 320, 168, 176, 3, .8); claw(p, 70, 120, 1, 110, 20, (70, 52, 44), 5); claw(p, 570, 124, -1, 110, 20, (70, 52, 44), 9); R = np.random.default_rng(3); [p.oval(R.random() * 640, R.random() * 352, r, r, (220, 226, 240)) for r in .6 + R.random(150) * 2.2]; return vignette(p, .8)
def grabbed():
    """what you see when he gets you"""
    p = Pic(640, 352); p.c[:] = V(10, 2, 2); p.a[:] = 1; head(p, 320, 160, 268, 1, 1.25, 1.12, 3, .74); claw(p, 84, 92, 1, 120, 24, (52, 60, 24), 5); claw(p, 560, 96, -1, 120, 24, (52, 60, 24), 9); n = noise(640, 352, 40, 8); p.c *= (1 - .25 * smooth(0, 1, n))[..., None]; return vignette(p, .9)

# ------------------------------------------------------------------ the ground and what stands on it
def soil(seed=1, green=.35):
    p = Pic(32, 32); n = .25 * noise(32, 32, 8, seed) + .55 * noise(32, 32, 3, seed + 1) + .3 * noise(32, 32, 1.4, seed + 3); g = np.full(n.shape, .3 * green); p.c[:] = (V(74, 54, 36) * (1 - g[..., None]) + V(66, 78, 34) * g[..., None]) * (1 + .24 * n)[..., None]; p.a[:] = 1; return p
def shadow(p, cx, cy, rx, ry, k=.5): p.c *= (1 - k * smooth(1, .5, np.hypot((p.x - cx) / rx, (p.y - cy) / ry)))[..., None]; return p
def haystack(y):
    R = np.random.default_rng(8)
    shadow(y, 16, 27, 16, 6, .7); m = y.O(16, 20, 14.5, 13); y.put(m, V(190, 150, 66), (1.15 - .5 * smooth(.2, 1, np.hypot((y.x - 12) / 15, (y.y - 14) / 14))) * (1 + .4 * noise(32, 32, 1.6, 5))); y.oval(16, 25, 5, 6, (22, 14, 10))                    # the haystack, with a hole just your size
    for i in range(14): x = 4 + R.random() * 24; yy = 10 + R.random() * 16; y.line(x, yy, x + R.random() * 6 - 3, yy - 4, .4, (226, 190, 100))
    return y
def tiles():
    out = []; R = np.random.default_rng(3); T = lambda s=1, g=.35: soil(1, .35) if s == 1 else soil(s, g)
    a = T(); out.append(a)
    b = T()                                             # weeds and a bone
    for i in range(7): x, y = 4 + R.random() * 24, 10 + R.random() * 20; limb(b, [(x, y), (x + (R.random() - .5) * 4, y - 5), (x + (R.random() - .5) * 8, y - 8)], .9, .4, (96, 112, 44), i)
    b.line(19, 24, 26, 21, 1.1, (196, 186, 156)); b.oval(19, 24, 1.8, 1.5, (206, 196, 166)); b.oval(26, 21, 1.8, 1.5, (206, 196, 166)); out.append(b)
    c = soil(7, 0); c.c = c.c * 1.06 + V(5, 4, 3); [c.oval(3 + R.random() * 26, 3 + R.random() * 26, 1.4, 1., (120, 108, 92)) for i in range(6)]; out.append(c)          # the path
    t = T()                                             # a trap: vines with thorns, half hidden
    for i in range(5): x = 4 + i * 6; limb(t, [(x, 28), (x + 3, 17 + i % 2 * 4), (x - 2, 10), (x + 4, 5)], 1.5, .6, (92, 34, 44), i + 20); t.poly([(x + 3, 17), (x + 7, 15), (x + 3, 14)], (190, 170, 140))
    out.append(t)
    t2 = T(); shadow(t2, 16, 17, 14, 12, .6)
    for i in range(6): x = 3 + i * 5; limb(t2, [(x, 29), (x + 2, 25), (x + 6, 26 - i % 3)], 1.4, .7, (70, 30, 38), i + 40)
    out.append(t2)
    q = T(); shadow(q, 16, 20, 9, 5)                    # candy
    for x, y, col in ((12, 18, (236, 60, 70)), (20, 21, (250, 190, 50)), (15, 24, (120, 210, 90))): q.poly([(x - 6, y - 3), (x - 6, y + 3), (x, y)], V(*col) * .8); q.poly([(x + 6, y - 3), (x + 6, y + 3), (x, y)], V(*col) * .8); q.oval(x, y, 3.4, 3, col); q.oval(x - 1, y - 1, 1, .8, (255, 240, 230))
    out.append(q)
    q = T(); shadow(q, 16, 25, 9, 5); q.rect(11, 11, 10, 15, (150, 60, 40), 1.2 - .05 * (q.x - 11)); q.rect(13, 7, 6, 4, (110, 100, 96)); q.rect(12, 15, 8, 7, (236, 200, 110)); q.oval(16, 18.5, 2, 2.6, (200, 90, 20)); out.append(q)        # lamp oil
    q = T(); shadow(q, 16, 25, 10, 5); q.oval(16, 20, 7, 7, (120, 34, 40), 1.3 - .05 * (q.x - 9)); q.rect(13.5, 8, 5, 7, (150, 120, 90)); q.rect(13, 6, 6, 3, (90, 64, 40)); q.oval(13.5, 18, 1.6, 2.4, (240, 130, 120)); out.append(q)   # cider
    q = T(); shadow(q, 16, 20, 10, 6); q.poly([(7, 12), (24, 9), (27, 23), (9, 26)], (214, 200, 160)); [q.line(11, 14 + i * 3, 22, 12 + i * 3, .5, (110, 30, 30)) for i in range(4)]; out.append(q)   # a page
    q = T(); shadow(q, 16, 16, 12, 12, .9); out.append(q)                                                                    # a way down
    w = T(); shadow(w, 16, 24, 20, 9, .5)               # the fence: boards nobody straightens
    for i in range(4): x = 1 + i * 8; h = 3 + R.random() * 5; w.poly([(x, 30), (x + .6, h + 2), (x + 3, h - 1), (x + 6, h + 2.4), (x + 6.4, 30)], (104, 84, 66)); w.c *= 1
    w.rect(0, 12, 32, 3, (84, 66, 52)); w.rect(0, 22, 32, 3, (78, 60, 46)); [w.oval(4 + i * 8, 13.5, .8, .8, (30, 24, 22)) for i in range(4)]; w.c *= (1 + .22 * noise(32, 32, 3, 9))[..., None]; out.append(w)
    k = T(); shadow(k, 16, 24, 18, 9, .6)               # corn
    for i in range(7): x = 2 + i * 4.6; limb(k, [(x, 31), (x + R.random() * 2 - 1, 14), (x + R.random() * 5 - 2.5, 1)], 1.3, .8, (120, 116, 50), i + 60); limb(k, [(x, 20 - i % 3 * 4), (x + 4, 14 - i % 3 * 4), (x + 7, 19 - i % 3 * 4)], 1.5, .4, (142, 130, 58), i + 80)
    for x, y in ((9, 13), (22, 10)): k.oval(x, y, 2, 4, (220, 176, 70))
    out.append(k)
    t = T(); shadow(t, 16, 26, 14, 6, .7); dead_tree(t, 16, 31, 44, 5, (72, 58, 54)); out.append(t)
    g = T(); shadow(g, 17, 27, 12, 5, .7); grave(g, 7, 28, 18, 24, 2, (122, 124, 138)); g.line(12, 8, 16, 15, .6, (60, 62, 72)); out.append(g)
    h = T(); shadow(h, 16, 26, 14, 5, .7); head(h, 16, 18, 12.5, 2, 1.3, .3, 12); out.append(h)                               # a dead pumpkin
    for opened in (0, 1):
        c = T(); shadow(c, 16, 26, 15, 6, .7); c.rect(4, 14, 24, 13, (112, 70, 38), 1.2 - .02 * (c.x - 4)); c.rect(4, 12 if not opened else 5, 24, 5 if not opened else 4, (136, 88, 48)); [c.rect(x, 12 if not opened else 14, 2, 15 if not opened else 13, (70, 68, 76)) for x in (7, 23)]
        if opened: c.rect(6, 10, 20, 6, (16, 8, 10))
        else: c.rect(14, 16, 4, 5, (222, 180, 70)); c.oval(16, 18, .9, 1.2, (30, 16, 8))
        out.append(c)
    y = haystack(T())
    out.append(y)
    for broken in (0, 1):                               # the seal: a stone face with a burning mark
        q = T(); shadow(q, 16, 27, 14, 6, .7); q.poly([(6, 29), (8, 6), (16, 1), (24, 6), (26, 29)], (96, 92, 116)); q.c *= (1 + .16 * noise(32, 32, 3, 31))[..., None]; m = q.O(12, 12, 2, 2.6) | q.O(20, 12, 2, 2.6) | q.O(16, 21, 4, 3.4 if not broken else 1); q.put(m, V(180, 90, 255) if not broken else V(20, 18, 26))
        if not broken: glow(q, m, (120, 40, 220), 2.4, .8)
        else: q.line(9, 5, 17, 16, .7, (24, 22, 30)); q.line(17, 16, 14, 28, .7, (24, 22, 30))
        out.append(q)
    q = T(); shadow(q, 16, 26, 17, 6, .8); q.poly([(1, 24), (2, 12), (7, 4), (25, 4), (30, 12), (31, 24)], (60, 84, 104)); q.rect(6, 6, 20, 7, (20, 26, 34)); q.rect(3, 14, 26, 9, (20, 12, 12)); q.rect(5, 16, 9, 6, (170, 120, 60)); q.rect(16, 17, 6, 5, (180, 50, 50)); q.rect(23, 15, 3, 7, (120, 170, 90)); q.oval(3.5, 20, 1.6, 2, (230, 40, 30)); q.oval(28.5, 20, 1.6, 2, (230, 40, 30)); q.oval(7, 26, 3.4, 3.4, (16, 16, 18)); q.oval(25, 26, 3.4, 3.4, (16, 16, 18)); out.append(q)       # your car, trunk open
    q = T(); shadow(q, 16, 26, 17, 6, .8); q.poly([(1, 31), (1, 9), (8, 2), (24, 2), (31, 9), (31, 31)], (54, 50, 62)); q.poly([(5, 31), (5, 11), (10, 6), (22, 6), (27, 11), (27, 31)], (18, 6, 10)); m = q.O(11, 15, 2.2, 1.6) | q.O(21, 15, 2.2, 1.6) | q.poly.__self__.R(9, 21, 14, 2.4); q.put(m, V(255, 60, 30)); glow(q, m, (220, 30, 10), 2.6, .9); [q.line(6 + i * 4, 8, 6 + i * 4, 31, .5, (92, 88, 100)) for i in range(6)]; out.append(q)       # the boss's gate
    q = T(); shadow(q, 16, 24, 20, 9, .5); q.c = w.c.copy(); [q.line(*l, .7, (24, 18, 16)) for l in ((8, 6, 15, 14), (15, 14, 11, 22), (15, 14, 24, 19), (24, 19, 22, 28))]; q.oval(15, 15, 2, 2, (10, 6, 8)); out.append(q)   # a rotten board: hit it
    return out
def earth():
    """more of the ground, so no two steps look alike"""
    out = []; R = np.random.default_rng(77)
    for k in range(4):                                  # bare, each a little different
        a = soil(20 + k * 5); [a.oval(3 + R.random() * 26, 3 + R.random() * 26, .7 + R.random(), .6 + R.random() * .5, (104, 88, 70)) for i in range(k)]; out.append(a)
    b = soil(50)                                        # weeds
    for i in range(8): x, y = 4 + R.random() * 24, 12 + R.random() * 18; limb(b, [(x, y), (x + (R.random() - .5) * 4, y - 5), (x + (R.random() - .5) * 8, y - 8)], .9, .4, (90, 100, 44), i)
    out.append(b); b = soil(55)                         # leaves
    for i in range(6): x, y = 5 + R.random() * 22, 5 + R.random() * 22; b.poly([(x - 3, y), (x, y - 1.8), (x + 3, y + .6), (x, y + 1.6)], [(150, 70, 24), (130, 44, 22), (156, 104, 34)][i % 3]); b.line(x - 3, y, x + 3, y + .5, .3, (70, 34, 16))
    out.append(b); b = soil(60)                         # toadstools
    for x, y, r in ((11, 19, 3.4), (18, 23, 2.4), (21, 14, 2.8)): b.rect(x - .9, y, 1.8, r * 1.5, (190, 176, 150)); b.oval(x, y, r, r * .72, (128, 40, 52)); b.oval(x - r * .3, y - r * .2, r * .22, r * .16, (230, 210, 190))
    out.append(b); b = soil(65); shadow(b, 16, 17, 8, 5, .5)      # something that was somebody's
    b.oval(16, 15, 4.6, 4.2, (190, 180, 152), 1.25 - .03 * b.x); b.rect(13.6, 17.4, 4.8, 3, (176, 166, 138)); [b.oval(16 + s * 1.9, 15.2, 1.2, 1.4, (26, 18, 16)) for s in (-1, 1)]; b.line(16, 17.4, 16, 20, .3, (40, 30, 26)); out.append(b); return out
def small_tile(rows, light, ground):
    """a tile by hand, for half blocks: rows of palette letters, in one of the six lights ('-': the ground itself)"""
    return (rows, LIGHT[light][0], ground)
TILE_LO = [None, None, None, ['-r-r', 'r-r-', '-rWr', 'r-r-'], ['----', '-KK-', '-KK-', '----'], ['----', '-rp-', '-yr-', '----'], ['-tt-', '-oo-', '-Yo-', '-oo-'], ['-nn-', 'rrrr', 'rPrr', '-rr-'], ['----', 'YYY-', '-YYY', '----'], ['-KK-', 'KKKK', 'KKKK', '-KK-'],
    ['d-d-', 'nnnn', 'NdNd', 'nnnn'], ['y-ey', 'eyye', 'eeye', '-ee-'], ['N-dN', '-NN-', '-NN-', '-NN-'], ['-SS-', 'SSSS', 'SDDS', 'SSSS'], ['-h--', 'aooa', 'oKKo', 'aooa'], ['nnnn', 'NyyN', 'nyyn', 'NNNN'], ['nnnn', 'KKKK', 'NNNN', 'nNNn'], ['-yy-', 'yTTy', 'yKKy', 'TKKT'],
    ['-uu-', 'mumu', 'uuuu', 'ummu'], ['-DD-', 'KDKD', 'DDDD', 'DKKD'], ['-bb-', 'bCCb', 'rnnr', 'KbbK'], ['sssS', 'rKKr', 'KKKK', 'srrs'], ['d-d-', 'nKnn', 'NdKd', 'nKnn']]
EARTH_LO = [None, None, None, None, ['----', '-e--', '--e-', '----'], ['----', '-q--', '---q', '----'], ['----', '--R-', '----', '----'], ['----', '-tt-', '----', '----']]
LIGHT = ((.13, (6, 8, 20, .35)), (.28, (9, 11, 28, .26)), (.46, (12, 14, 34, .16)), (.66, (22, 18, 30, .10)), (.88, (40, 24, 14, .05)), (1.10, (120, 70, 20, .05)))        # from the dark to the lantern
CLASS = (((150, 40, 36), (60, 34, 24)), ((58, 74, 150), (150, 150, 160)), ((60, 120, 62), (120, 70, 150)), ((150, 110, 50), (90, 66, 40)), ((104, 54, 130), (30, 26, 40)))      # coat, hat or hair
def hero(cls, face, step):
    """face: 0 up 1 right 2 down 3 left"""
    if face == 3: return hero(cls, 1, step).flip()
    p = Pic(32, 48); coat, hat = [V(*c) for c in CLASS[cls]]; sk = V(236, 190, 150); k = step * 2 - 1
    for sx in (-1, 1): p.rect(16 + sx * 4 - 2.4, 36 + (sx * k > 0) * -2, 4.8, 9, (44, 40, 60)); p.rect(16 + sx * 4 - 3, 43 + (sx * k > 0) * -2, 6, 3, (28, 20, 20))
    p.poly([(9, 40), (11, 22), (21, 22), (23, 40)], coat); p.rect(15.4, 24, 1.2, 15, coat * .6) if face == 2 else None
    lx = 26 if face != 0 else 6; p.line(21 if face else 11, 26, lx, 30, 2, coat * .85); p.line(11 if face else 21, 26, 7 if face else 25, 33, 2, coat * .8); p.oval(16, 15, 8, 8, sk)
    if cls == 0: p.rect(8, 6, 16, 5, hat); p.rect(6, 10, 20, 2.4, hat * 1.3)                      # flat cap
    elif cls == 1: p.poly([(8, 13), (8, 7), (16, 3), (24, 7), (24, 13), (16, 10)], hat); p.rect(15, 2, 2, 9, hat * 1.2)      # a helmet
    elif cls == 2: p.poly([(6, 11), (26, 11), (18, 0), (15, -2)], hat); p.rect(5, 10, 22, 2.4, hat * .7)                    # witch's hat
    elif cls == 3: p.oval(16, 9, 8.4, 5, hat); p.poly([(20, 8), (27, 1), (23, 9)], (210, 60, 50))                              # a cap with a feather
    else: p.oval(16, 10, 9.4, 7.4, hat); p.rect(6.6, 10, 4, 14, hat); p.rect(21.4, 10, 4, 14, hat)                            # long black hair
    if face == 0: p.oval(16, 14, 7.8, 7.6, hat * (.9 if cls != 1 else .8))
    elif face == 2: [(p.oval(16 + sx * 3.2, 16, 2.1, 2.5, (250, 246, 236)), p.oval(16 + sx * 3.2 + .4, 16.5, .9, 1.2, (20, 14, 20))) for sx in (-1, 1)]; p.oval(16, 20.6, 1.3, 1.3, (90, 24, 30))
    else: p.oval(20.2, 16, 2.1, 2.5, (250, 246, 236)); p.oval(21, 16.4, .9, 1.2, (20, 14, 20)); p.oval(21, 20.6, 1.2, 1., (90, 24, 30))
    p.round(.3, .35); d = np.hypot(p.x - lx, p.y - 33); p.c = p.c * (.62 + .62 * np.exp(-(d / 15) ** 2))[..., None] * (1 + .12 * noise(32, 48, 1.6, cls + 3))[..., None] + V(46, 26, 4) * np.exp(-(d / 13) ** 2)[..., None]; m = p.R(lx - 2.6, 30, 5.2, 7); p.rect(lx - 3.2, 29, 6.4, 1.6, (90, 80, 70)); p.put(m, (255, 226, 120)); p.rect(lx - 3.2, 36.4, 6.4, 1.8, (90, 80, 70)); return p.outline(.45)
def hero_lo(cls, face, step):
    H, C = 'nSmdk'[cls], 'RBhnw'[cls]; F = H if face == 0 else 'T'; a = 'y' + C + C + '.' if face in (0, 3) else '.' + C + C + 'y'; L = '.K.K' if step else 'K.K.'; return ['.' + H * 2 + '.', '.' + ('T' + F if face == 3 else F + 'T' if face == 1 else F * 2) + '.', '.' + ('KT' if face == 3 else 'TK' if face == 1 else 'KK' if face == 2 else F * 2) + '.', a, '.' + C * 2 + '.', '.' + ('kk' if step else 'KK') + '.']
def white(p, col=(255, 240, 220)): q = p.copy(); q.c = q.c * .25 + V(*col) * .75; return q
def gourdling(step):                                    # a pumpkin that learned to walk like a spider
    p = Pic(32, 32)
    for i in range(4):
        for sx in (-1, 1): h = (i + step) % 2 * 3; limb(p, [(16 + sx * 5, 20), (16 + sx * (9 + i * 1.6), 9 + i * 3 - h), (16 + sx * (12 + i), 21 + i * 2.4 - h)], 1.5, .6, (50, 40, 26), i, .1)
    head(p, 16, 18, 9, 1, .7, 1.2, 31); return p
def hand(k):                                            # 0: a mound; 1, 2: it isn't a mound
    p = Pic(32, 32); m = p.O(16, 26, 12, 5); p.put(m, V(84, 62, 44), 1 + .5 * noise(32, 32, 3, 4))
    if k == 0:
        for i in range(3): p.oval(11 + i * 5, 22 - i % 2 * 2, 1.6, 2.4, (128, 136, 104)); p.oval(11 + i * 5, 20.6 - i % 2 * 2, 1, .9, (60, 40, 40))
        return p
    y = 13 if k == 1 else 9; limb(p, [(16, 27), (15, 20), (16, y + 5)], 3.6, 3, (128, 140, 104), 3, .2)
    for i in range(5): a = -1.1 + i * .55; limb(p, [(16, y + 6), (16 + np.sin(a) * 8, y + 2 - np.cos(a) * 3), (16 + np.sin(a) * (12 if k == 1 else 8), y - np.cos(a) * (9 if k == 1 else 3))], 1.7, .8, (132, 146, 108), i + 7, .2)
    return p
def strawman(step):                                     # a sack for a face, and it was somebody's sack
    p = Pic(32, 48); k = step * 2 - 1; p.poly([(8, 42), (10, 20), (22, 20), (25, 42)], (96, 70, 44)); [p.rect(16 + sx * 4 - 2, 40 - (sx * k > 0) * 2, 4, 7, (60, 44, 34)) for sx in (-1, 1)]; p.line(10, 23, 3, 34, 2.2, (110, 82, 50)); p.line(22, 23, 28, 28, 2.2, (110, 82, 50))
    for i in range(6): p.line(16 + (i - 2.5) * 3, 40, 16 + (i - 2.5) * 4, 46, .5, (206, 170, 80))
    p.oval(16, 13, 7.6, 8.4, (176, 146, 100)); p.poly([(5, 8), (27, 8), (20, 6), (17, -1), (11, 1), (11, 6)], (58, 42, 36)); [p.line(16 + sx * 3 + a, 11 + b, 16 + sx * 3 - a, 14 - b, .6, (24, 10, 10)) for sx in (-1, 1) for a, b in ((1.6, 0), (1.6, 3))]; p.line(10.5, 17, 21.5, 17, .6, (60, 10, 14)); [p.line(11.5 + i * 2.2, 15.6, 11.5 + i * 2.2, 18.6, .4, (60, 10, 14)) for i in range(5)]; p.round(.3, .4)
    limb(p, [(28, 30), (29, 18), (24, 9), (17, 8)], 1, .5, (200, 206, 216), 1, 0, .2); p.line(28, 25, 28, 40, 1, (90, 60, 36)); return p.outline(.5)
def stalker(step, mood=0, col=(62, 60, 34), body=(48, 34, 28)):      # Pumpko on the hunt: all arms and grin
    p = Pic(64, 80); k = step * 2 - 1
    limb(p, [(30, 44), (24 - k * 3, 60), (22 - k * 7, 78)], 4, 2.6, col, 1); limb(p, [(36, 44), (42 + k * 3, 60), (42 + k * 7, 78)], 4, 2.6, col, 2); limb(p, [(33, 36), (32, 46), (33, 54)], 8, 5, body, 3)
    limb(p, [(28, 38), (12, 44 - k * 4), (6, 60 - k * 5)], 3.2, 2, col, 4); limb(p, [(38, 38), (52, 42 + k * 4), (58, 58 + k * 5)], 3.2, 2, col, 5)
    for sx, X, Y in ((-1, 6, 60 - k * 5), (1, 58, 58 + k * 5)): [limb(p, [(X, Y), (X + (i - 1) * 3.4, Y + 6), (X + (i - 1) * 4 + sx, Y + 12)], 1.4, .5, col, 9 + i) for i in range(3)]
    head(p, 32, 23, 21, mood, .9, 1.15, 3); return p
def slash(d):
    p = Pic(32, 32); m = (np.hypot(p.x - 16, p.y - 30) < 24) & (np.hypot(p.x - 16, p.y - 34) > 23) & (p.y < 24); p.put(m, V(240, 246, 255)); m = m & (np.hypot(p.x - 16, p.y - 30) > 21.6); p.put(m, V(170, 200, 250))
    for i in range(d): p.c = np.rot90(p.c, -1).copy(); p.a = np.rot90(p.a, -1).copy()
    return p
def eyes(kind):
    p = Pic(32, 32); col = ((255, 170, 40), (150, 220, 130), (230, 60, 40))[kind]; 
    for sx in (-1, 1):                                  # slanted, a slit in each
        a = sx * (3 + kind); y = 14; p.poly([(16 + a, y + 2.4), (16 + a + sx * 1.6, y - 1.8), (16 + a + sx * 7, y - 4 - kind), (16 + a + sx * 6, y + 1.4)], col); p.line(16 + a + sx * 3.8, y - 2.4, 16 + a + sx * 3.6, y + 1.2, .75, (30, 6, 4))
    return p
def claws():
    p = Pic(160, 128)
    for i in range(4): x = 26 + i * 32; p.poly([(x + 14, 4 + i * 3), (x + 4, 60), (x - 20, 122), (x - 6, 62)], (170, 8, 14)); p.poly([(x + 13, 10 + i * 3), (x + 1, 60), (x - 16, 112), (x - 4, 62)], (250, 60, 50))
    return p
def burst(col, col2, seed):
    p = Pic(128, 128); R = np.random.default_rng(seed); pts = []
    for i in range(28): a = i / 28 * 2 * np.pi; r = (58 if i % 2 else 26) * (.7 + .4 * R.random()); pts.append((64 + np.cos(a) * r, 64 + np.sin(a) * r))
    p.poly(pts, col); p.poly([(64 + (x - 64) * .55, 64 + (y - 64) * .55) for x, y in pts], col2); return p
def candy():
    p = Pic(16, 16); p.poly([(1, 4), (1, 12), (8, 8)], (200, 30, 50)); p.poly([(15, 4), (15, 12), (8, 8)], (200, 30, 50)); p.oval(8, 8, 4.4, 4, (246, 70, 80)); p.oval(6.6, 6.6, 1.4, 1, (255, 230, 220)); return p
_T = []
def lit(p, j): k, tint = LIGHT[j]; q = p.copy(); q.c = q.c * k; q.c = q.c * (1 - tint[3]) + V(*tint[:3]) * tint[3]; return q
def tile_sprites(look):
    """every tile of a place in every light: the same number and sizes for all places, so they share one map and mask"""
    import october_looks as ol
    T, E = ol.tiles(look); lo = list(TILE_LO); out = []
    if look: lo[10], lo[12], lo[13], lo[14], lo[17], lo[22] = ol.SMALL[look]
    for i, t in enumerate(T):
        for j in range(6): out.append(('TILE' if i + j == 0 else '', lit(t, j), small_tile(lo[i] or ['----'] * 4, j, ol.GROUND[look])))
    for i, t in enumerate(E):
        for j in range(6): out.append(('EARTH' if i + j == 0 else '', lit(t, j), small_tile(EARTH_LO[i] or ['----'] * 4, j, ol.GROUND[look])))
    for n, p, l in out: p.a[:] = 1
    return out
def crawlers(skitter, lurker, shambler, pumpko, lo):
    """what walks around in a month, in the order of hd.h; skitter(step) 32 x 32, lurker(k) 32 x 32 (0: asleep), shambler(step) 32 x 48, pumpko(step, mood) 64 x 80; lo: their small versions, 2 3 2 1"""
    out = []; sp = lambda n, p, l: out.append((n, p, l)); W = lambda r: [''.join('.' if c == '.' else 'W' for c in q) for q in r]
    for s in (0, 1): sp('' if s else 'SKITTER', skitter(s), lo[0][s])
    sp('', white(skitter(0)), W(lo[0][0]))
    for s in (0, 1, 2): sp('' if s else 'LURKER', lurker(s), lo[1][s])
    sp('', white(lurker(1)), W(lo[1][1]))
    for s in (0, 1): sp('' if s else 'SHAMBLER', shambler(s), lo[2][s])
    sp('', white(shambler(0)), W(lo[2][0]))
    P = lo[3]; sp('PUMPKO', pumpko(0, 0), P); sp('', pumpko(1, 0), P[:8] + ['.' + P[8][0] + P[8][2:6] + P[8][0] + '.', '.' + P[9][0] + '.' + P[9][2] * 2 + '.' + P[9][0] + '.']); sp('', pumpko(0, 2), [r.replace('Y', 'K').replace('y', 'K') for r in P]); return out
def monsters():
    P = ['....h...', '..qooq..', 'q.oooq..', 'oYooYooq', 'oyYooYyo', 'oooooooo', 'oYoYoYoo', '.oYYYYo.', 'h.dddd.h', 'h.h..h.h']
    return crawlers(gourdling, hand, strawman, stalker, ([['d..d', 'yooy', 'oYYo', 'd.d.'], ['.dd.', 'yooy', 'oYYo', '.d.d']], [['....', '....', '.e.e', 'dddd'], ['e.ee', 'eeee', '.ee.', 'dddd'], ['....', 'eeee', '.ee.', 'dddd']],
        [['.dd.', 'SdTd', 'S.RR', 'nnnn', '.nn.', 'y..y'], ['.dd.', 'SdTd', 'S.RR', 'nnnn', '.nn.', '.yy.']], P))
def sprites():
    """(name of a group's first, the picture, its small version); the tiles come first, then the monsters: those are the month's own"""
    out = tile_sprites(0) + monsters(); sp = lambda n, p, lo=None: out.append((n, p, lo))
    for c in range(5):
        for f in range(4):
            for s in (0, 1): sp('HERO' if c + f + s == 0 else '', hero(c, f, s), hero_lo(c, f, s))
    for d in range(4): sp('' if d else 'SLASH', slash(d), [['.WW.', 'W..W', '....', '....'], ['..W.', '...W', '...W', '..W.'], ['....', '....', 'W..W', '.WW.'], ['.W..', 'W...', 'W...', '.W..']][d])
    for k in range(3): sp('' if k else 'EYES', eyes(k), [['....', 'y..y', '....', '....'], ['....', 'L..L', '....', '....'], ['....', 'r..r', '....', '....']][k])
    sp('CANDY', candy(), ['rr', 'rr']); [sp('WEAR' if n == 1 else '', overlay(n)) for n in range(1, 9)]; sp('CLAWS', claws()); sp('BURST', burst((250, 170, 30), (255, 250, 200), 1)); sp('', burst((110, 40, 200), (220, 170, 255), 2)); sp('', burst((60, 150, 40), (200, 250, 120), 3)); return out
def room():
    p = Pic(640, 352); t = tiles()[0]; k, tint = LIGHT[0]; c = t.c * k * (1 - tint[3]) + V(*tint[:3]) * tint[3]; p.c = np.tile(c, (11, 20, 1)); p.a[:] = 1; return p

def seance():
    """a table, a board, two candles, and who came"""
    p = Pic(640, 144); p.a[:] = 1; p.c[:] = V(9, 6, 14) * (1 + .3 * noise(640, 144, 30, 4))[..., None]
    f = smooth(.0, 1., noise(640, 144, 60, 9)) * smooth(130, 40, p.y); p.c += f[..., None] * V(16, 26, 24)
    # who came: a face made of nothing, over the board
    d = np.hypot((p.x - 320) / 70, (p.y - 52) / 62); a = smooth(1., .35, d) * (.7 + .3 * noise(640, 144, 9, 3)); p.c = p.c * (1 - .8 * a[..., None]) + V(92, 122, 116) * .8 * a[..., None]
    for sx in (-1, 1): m = p.O(320 + sx * 24, 46, 13, 17); p.c *= (1 - .93 * blur(m, 2))[..., None]; q = p.O(320 + sx * 24, 49, 2.2, 2.2); p.put(q, V(230, 250, 220)); glow(p, q, (120, 200, 160), 3, .8)
    m = p.O(320, 88, 15, 24); p.c *= (1 - .95 * blur(m, 2.4))[..., None]
    for sx in (-1, 1): claw(p, 320 + sx * 118, 92, sx, 44, 6, (92, 112, 106), 12 + sx); limb(p, [(320 + sx * 58, 78), (320 + sx * 92, 70), (320 + sx * 118, 92)], 7, 5, (80, 100, 96), 20 + sx)
    # the table and the board
    p.poly([(60, 144), (150, 104), (490, 104), (580, 144)], (46, 24, 16)); t = p.y > 104; p.c[t] *= (1 + .25 * noise(640, 144, 5, 8))[t][:, None]
    p.poly([(196, 142), (228, 108), (412, 108), (444, 142)], (150, 112, 62)); p.poly([(204, 140), (232, 110), (408, 110), (436, 140)], (176, 136, 80))
    for r, n in ((117, 13), (125, 13)):
        for i in range(n): x = 320 + (i - 6) * (12 + (r - 110) * .22); p.line(x - 1.6, r + 2.4, x, r - 2.4, .6, (50, 26, 14)); p.line(x, r - 2.4, x + 1.6, r + 2.4, .6, (50, 26, 14))
    p.oval(214, 136, 3, 2, (60, 30, 16)); p.oval(426, 136, 3, 2, (60, 30, 16)); p.poly([(332, 122), (318, 138), (346, 138)], (214, 196, 150)); p.oval(332, 132, 3.4, 2.4, (70, 40, 24))
    for x, h in ((112, 44), (150, 30), (492, 34), (530, 48)):     # candles
        p.rect(x - 6, 132 - h, 12, h, (214, 204, 176), 1.15 - .06 * (p.x - x + 6)); p.oval(x, 132, 11, 3.6, (120, 96, 50)); limb(p, [(x - 4, 132 - h), (x - 5, 132 - h + 14)], 2, 1.2, (226, 216, 190), int(x)); m = p.O(x, 132 - h - 9, 3.2, 8); glow(p, m, (255, 140, 40), 14, .9); glow(p, m, (255, 170, 60), 4, .7); p.put(m, V(255, 226, 130)); p.put(p.O(x, 132 - h - 5, 1.6, 3.4), V(255, 250, 220))
    return vignette(p, .6)

# ------------------------------------------------------------------ the bosses (640 x 272)
def bark(p, m, col, seed): p.put(m, V(*col), np.clip(1 + .55 * noise(p.w, p.h, 5, seed) * .6 + .5 * np.kron(np.random.default_rng(seed).random((1, p.a.shape[1] // 10 + 1)) - .5, np.ones((p.a.shape[0], 10)))[:, :p.a.shape[1]] + .3 * noise(p.w, p.h, 17, seed + 1), .25, 1.8)); return p
def face(p, x, y, r, seed, lit=(150, 255, 90), k=1.):
    """a face that grew there and would rather not have: hollow eyes, a long mouth"""
    R = np.random.default_rng(seed); m = np.zeros(p.a.shape, bool)
    p.put(p.O(x, y, r * 1.05, r * 1.4) , V(86, 78, 50), np.clip(1.15 - .55 * np.hypot((p.x - x + r * .3) / r, (p.y - y + r * .5) / r / 1.4), .3, 1.2) * (1 + .3 * noise(p.w, p.h, 4, seed)))
    for sx in (-1, 1): e = p.O(x + sx * r * .42, y - r * .32, r * .27, r * (.30 + .12 * R.random())); p.put(e, V(12, 8, 6)); q = p.O(x + sx * r * .42, y - r * .24, r * .085, r * .085); p.put(q, V(*lit)); m |= q
    e = p.O(x, y + r * .62, r * (.34 + .1 * R.random()), r * .55); p.put(e, V(12, 6, 6)); glow(p, m, lit, r * .16, k)
    for i in range(5): X = x - r * .28 + i * r * .14; p.poly([(X - r * .05, y + r * .18), (X + r * .05, y + r * .18), (X, y + r * .4)], (170, 160, 110))
    return p
def boss_root():
    p = Pic(640, 272); night(p, 190, (4, 8, 12), (24, 40, 34), 14, (92, 48, 24)); dead_tree(p, 36, 230, 200, 71); dead_tree(p, 604, 236, 220, 72); ground(p, 200, 15, (24, 28, 16), (52, 40, 22)); fog(p, 130, 230, 16, .5, (70, 96, 74))
    for i, (x, r) in enumerate(((70, 18), (128, 13), (560, 19), (508, 12))): head(p, x, 228 + i % 2 * 12, r, 2 if i % 2 else 0, 1.3, .8, 40 + i)
    cx = 330; col = (84, 62, 40)
    for i, (x, y, r) in enumerate(((150, 262, 15), (206, 268, 17), (268, 270, 19), (392, 270, 19), (462, 266, 17), (520, 258, 15))): limb(p, [(cx + (x - cx) * .22, 196), (cx + (x - cx) * .62, 214 + i % 2 * 14), (x, y)], r, 3, col, 20 + i, .35)
    m = pmask(p, curve([(258, 250), (268, 190), (250, 130), (262, 84), (252, 50), (276, 66), (284, 22), (304, 60), (322, 12), (338, 56), (364, 18), (372, 62), (404, 40), (396, 88), (408, 134), (392, 192), (404, 250)], 6)); bark(p, m, col, 33); p.c[m] *= np.clip(1.25 - .75 * np.abs((p.x[m] - cx + 14) / 82.) ** 1.6, .3, 1.3)[:, None]
    limb(p, [(262, 120), (196, 88), (150, 110), (118, 70)], 15, 6, col, 51, .35); limb(p, [(396, 116), (462, 76), (512, 102), (546, 60)], 15, 6, col, 52, .35); claw(p, 118, 72, -1, 56, 8, col, 53); claw(p, 546, 62, 1, 56, 8, col, 57)
    for x, y, r, s in ((278, 214, 15, 5), (380, 206, 16, 6), (376, 80, 13, 7), (286, 74, 12, 8), (196, 92, 9, 9), (470, 82, 10, 10)): face(p, x, y, r, s)
    # the big one
    lit = V(190, 255, 80); hot = np.zeros(p.a.shape, bool)
    for sx, k in ((-1, 1.15), (1, .9)):
        e = pmask(p, curve([(cx + sx * 12, 116), (cx + sx * 26 * k, 98), (cx + sx * 54 * k, 92 - 6 * k), (cx + sx * 46 * k, 118), (cx + sx * 26, 126), (cx + sx * 12, 116)], 8)); p.put(e, V(10, 8, 4)); q = p.O(cx + sx * 31 * k, 108, 7 * k, 8 * k); p.put(q, lit); hot |= q; p.oval(cx + sx * 31 * k, 108, 2, 6, (10, 20, 0))
    mo = pmask(p, curve([(274, 142), (300, 152), (330, 146), (362, 154), (390, 138), (382, 178), (350, 200), (318, 204), (288, 184), (274, 142)], 8)); p.put(mo, V(18, 6, 8)); R = np.random.default_rng(2); keep = p.c.copy()
    for i in range(11): x = 280 + i * 10.4; h = 14 + R.random() * 18; p.poly([(x - 5, 141 + 6 * np.sin(i)), (x + 5, 141 + 6 * np.sin(i)), (x + R.random() * 4 - 2, 150 + h)], (206, 190, 130)); x += 5; h = 8 + R.random() * 16; b = 200 - abs(x - 332) * .34; p.poly([(x - 5, b + 4), (x + 5, b + 4), (x, b - h)], (186, 168, 110))
    p.c[~mo] = keep[~mo]                                # teeth only inside the mouth
    limb(p, [(326, 184), (338, 208), (322, 232), (346, 252)], 9, 4, (150, 40, 60), 61, .15); glow(p, hot, (150, 255, 60), 9, .9); glow(p, hot, (150, 255, 60), 3, .5)
    for x, y in ((300, 206), (356, 204), (276, 160), (384, 168)): limb(p, [(x, y), (x + 1, y + 14), (x - 1, y + 26)], 2, 1.2, (24, 10, 8), int(x), .1)
    fog(p, 220, 300, 17, .45, (60, 84, 60)); return vignette(p, .6)
