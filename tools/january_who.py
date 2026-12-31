"""PUMPKO -- January: him, what walks around, and what it looks like when you call.  He's a snowman this month."""
from kit import *
import worn
from january import SNOW
FROST = dict(skin=(150, 190, 222), rot=(62, 92, 140), flesh=(40, 70, 120), stem=(96, 112, 132), fire=((244, 253, 255), (70, 160, 255), (50, 140, 255), (20, 90, 230)))
STICK, KNIT = (78, 58, 48), (176, 30, 44)
def ball(p, x, y, rx, ry, seed=1, amb=.5):
    u, v = (p.x - x) / rx, (p.y - y) / ry; d = u * u + v * v; n = noise(p.w, p.h, max(1.4, rx * .12), seed) + .6 * noise(p.w, p.h, max(3, rx * .4), seed + 1)
    p.put(d < 1, V(206, 218, 238), np.clip(1.02 + amb * .3 - .62 * d ** 1.5 - .26 * (u + v), .2, 1.3) * (1 + .07 * n)); k = smooth(.5, 1., d) * (d < 1) * .4; return mix(p, k, (44, 74, 130))
def twig(p, x, y, dx, L, r, seed):
    """an arm.  It was a branch, and it remembers how to grow"""
    limb(p, [(x, y), (x + dx * L * .5, y - L * .16), (x + dx * L, y + L * .1)], r, r * .7, STICK, seed, .3); claw(p, x + dx * L, y + L * .1, dx, L * .55, r * .9, STICK, seed + 3)
def tophat(p, X, Y, k, tilt=.12):
    """X, Y: the middle of the brim; k: half its width"""
    t = lambda pts: [(X + a * k - b * k * tilt, Y + b * k + a * k * tilt) for a, b in pts]
    form(p, pmask(p, t([(-.62, 0), (-.68, -1.05), (.66, -1.05), (.60, 0)])), (34, 32, 46), k * .3, 3, amb=.5); p.poly(t([(-.63, -.08), (-.65, -.32), (.62, -.32), (.61, -.08)]), KNIT); form(p, pmask(p, t([(-1, -.07), (1, -.07), (1.02, .07), (-1.02, .07)])), (40, 38, 54), k * .06, 4, amb=.6)
    form(p, pmask(p, t([(-.70, -1.05), (-.4, -1.17), (.1, -1.13), (.5, -1.18), (.68, -1.05), (.3, -.99), (-.3, -1.01)])), SNOW, k * .06, 5, amb=.7)
def icehead(p, cx, cy, R, mood=0, hot=1., seed=3, squash=.84, hat=True, stem=True):
    with oa.dressed(**FROST): m = head(p, cx, cy, R, mood, .8, hot, seed, squash, stem)
    H = R * squash; Rn = np.random.default_rng(seed)
    if mood != 2 and R > 14:                              # what ran out of the mouth, and froze
        for i in range(9): u = -.62 + i * .155; y = cy + H * (.66 - .5 * u * u); h = R * (.08 + .2 * Rn.random()); p.poly([(cx + u * R - R * .03, y), (cx + u * R + R * .03, y), (cx + u * R + R * .006, y + h)], (196, 228, 250))
    if hat: tophat(p, cx + R * .16, cy - H * .80, R * .62)
    return m
def scarf(p, cx, y, w, h):
    form(p, pmask(p, curve([(cx - w, y - h * .3), (cx, y + h * .4), (cx + w, y - h * .3), (cx + w * .96, y + h * .5), (cx, y + h * 1.2), (cx - w * .96, y + h * .5), (cx - w, y - h * .3)], 8)), KNIT, h * .4, 7, amb=.5)
    q = pmask(p, [(cx + w * .34, y + h * .4), (cx + w * .62, y + h * .3), (cx + w * .74, y + h * 3.2), (cx + w * .62, y + h * 2.9), (cx + w * .54, y + h * 3.5), (cx + w * .44, y + h * 3.)]); form(p, q, KNIT, h * .4, 8, amb=.5)
def snowman(p, x, y, r, seed=0):
    """a small one.  It's looking at you"""
    ball(p, x, y - r * .8, r, r * .9, seed); ball(p, x, y - r * 2.1, r * .72, r * .68, seed + 1); q = np.zeros(p.a.shape, bool)
    for s in (-1, 1): q |= p.O(x + s * r * .26, y - r * 2.22, r * .10, r * .13); p.line(x + s * r * .7, y - r * 1.3, x + s * r * 1.7, y - r * (1.7 + .3 * ((seed + s) % 2)), r * .07, STICK)
    p.put(q, V(20, 16, 24)); p.put(q & (p.x % 2 < 1), V(150, 210, 255)); glow(p, q, (60, 150, 255), r * .16, .7); p.poly([(x - r * .06, y - r * 2.1), (x - r * .02, y - r * 1.95), (x + r * .6, y - r * 1.98)], (240, 120, 30)); [p.oval(x + r * .3 * np.cos(a), y - r * 1.86 + r * .2 * np.sin(a), r * .05, r * .05, (20, 16, 24)) for a in np.linspace(.2, np.pi - .2, 6)]
def lobby():
    p = Pic(640, 304); night(p, 232, top=(5, 11, 30), low=(44, 70, 112), seed=5, moon=(100, 54, 26)); stars(p, 90, 7, 130); R = np.random.default_rng(4)
    a = smooth(.1, .8, noise(640, 304, 90, 12) + .4 * noise(640, 304, 30, 13)) * smooth(170, 40, p.y) * .5; p.c += a[..., None] * V(10, 60, 50)
    top = 196 + 22 * np.sin(p.x / 90. + .8) + 6 * np.sin(p.x / 23.); p.put(p.y > top, V(72, 92, 128), np.clip(1.25 - .016 * (p.y - top), .5, 1.3))
    for i in range(15):                                   # the town.  Nobody's put a light out for nine days
        x = 8 + i * 43 + R.random() * 14; w = 20 + R.random() * 16; h = 20 + R.random() * 26; y = 202 + 22 * np.sin(x / 90. + .8)
        if 196 < x < 430 or 484 < x < 560: continue
        p.poly([(x, y + 14), (x, y - h), (x + w / 2, y - h - 15), (x + w, y - h), (x + w, y + 14)], (22, 26, 44)); p.poly([(x - 3, y - h + 2), (x + w / 2, y - h - 19), (x + w + 3, y - h + 2), (x + w / 2, y - h - 11)], (186, 202, 226))
        for k in range(2):
            if R.random() < .6: X, Y = x + 4 + k * w * .45, y - h * .6; p.rect(X, Y, 5, 7, (150, 206, 246)); glow(p, p.R(X, Y, 5, 7), (40, 110, 200), 3, .5)
    x = 508; p.rect(x, 92, 34, 124, (26, 30, 50)); p.poly([(x - 7, 96), (x + 17, 36), (x + 41, 96)], (190, 206, 230)); p.poly([(x + 17, 36), (x + 41, 96), (x + 17, 96)], (138, 154, 186))      # the clock.  Guess
    m = p.O(x + 17, 114, 14, 14); p.oval(x + 17, 114, 16, 16, (12, 14, 26)); glow(p, m, (90, 170, 255), 3, .35); p.rect(x - 3, 127, 40, 4, (176, 192, 220)); p.put(m, V(214, 236, 255)); [p.line(x + 17 + 11 * np.sin(k * np.pi / 6), 114 - 11 * np.cos(k * np.pi / 6), x + 17 + 13 * np.sin(k * np.pi / 6), 114 - 13 * np.cos(k * np.pi / 6), .5, (20, 24, 50)) for k in range(12)]; p.line(x + 17, 114, x + 17, 103, .8, (14, 16, 40)); p.line(x + 17, 114, x + 16.2, 107, 1.2, (14, 16, 40))
    for i in range(7): h = 5 + R.random() * 16; X = x + 2 + i * 5; p.poly([(X - 1.6, 128), (X + 1.6, 128), (X + .2, 128 + h)], (180, 214, 242))
    ground(p, 234, 11, a=(108, 128, 162), b=(178, 194, 220)); dead_tree(p, 44, 292, 246, 7, (40, 42, 60), lean=-.08); dead_tree(p, 606, 296, 226, 22, (40, 42, 60), lean=.1); fog(p, 176, 262, 31, .4, (120, 150, 196))
    for x, y, h in ((196, 262, 40), (438, 258, 36), (470, 272, 46)):      # people, on their way home
        q = p.O(x, y - h * .84, h * .11, h * .13) | pmask(p, [(x - h * .2, y), (x - h * .17, y - h * .66), (x, y - h * .74), (x + h * .17, y - h * .66), (x + h * .2, y)]) | pmask(p, [(x + h * .1, y - h * .62), (x + h * .42, y - h * .82), (x + h * .44, y - h * .76), (x + h * .14, y - h * .48)]); form(p, q, (140, 190, 236), h * .07, int(x), amb=.6); p.oval(x, y + 1, h * .4, 3, (196, 210, 232)); p.oval(x, y - h * .81, h * .04, h * .05, (20, 30, 60))
    cx, cy = 322, 132; ball(p, cx, 304, 116, 66, 11, .42); ball(p, cx, 238, 80, 48, 12, .46)
    for s in (-1, 1): q = blur(p.O(cx + s * 58, 229, 14, 13).astype(float), 3) * .75 * (np.abs(p.x - cx) < 78); p.c *= (1 - q)[..., None]; twig(p, cx + s * 60, 226, s, 86, 8, 40 + s)
    [(ball(p, cx + 3 * (i % 2), 244 + i * 20, 7, 6.6, 9, .1), worn.ball(p, cx + 3 * (i % 2), 243.4 + i * 20, 5, 4.8, (46, 42, 56), i, .3)) for i in range(3)]; worn.jan_scarf(p, cx, 199, 74, 13); B = p.y > 180; icehead(p, cx, cy, 98, hat=False, squash=.90, stem=False); g = worn.On(p, cx, cy, 98, .90); near = blur(worn.shift(g.shell, 3, 13).astype(float), 8) * .62; near[g.shell | ~(B & (np.abs(p.x - cx) < 116))] = 0; p.c *= (1 - near)[..., None]; worn.jan_hat(p, g)
    for i, (x, r) in enumerate(((92, 13), (146, 9), (236, 8), (404, 8), (512, 12), (560, 10))): snowman(p, x, 294 - (i % 3) * 5, r, i + 1)
    snowfall(p, 230, 6, 1.9); fog(p, 246, 330, 52, .25, (150, 170, 206)); return vignette(p, .5)
def grabbed():
    p = Pic(640, 352); p.c[:] = V(4, 10, 26); p.a[:] = 1; icehead(p, 320, 160, 268, 1, 1.2, 3, .74, False)
    for x, y, s, n in ((84, 92, 1, 5), (560, 96, -1, 9)): claw(p, x, y, s, 120, 24, (92, 74, 66), n)
    d = np.hypot((p.x - 320) / 320, (p.y - 176) / 176); f = np.abs(noise(640, 352, 46, 3) + .4 * noise(640, 352, 14, 4)) < .05 + .10 * smooth(.6, 1.2, d); k = smooth(.55, 1.15, d + .2 * noise(640, 352, 60, 8)) * .55; k = np.maximum(k, f * .5 * smooth(.45, 1., d)); mix(p, k, (206, 228, 246)); snowfall(p, 120, 5, 3.); return vignette(p, .7)
# ------------------------------------------------------------------ what walks around
def skitter(step):                                        # a snowball.  Somebody threw it, and it came back
    p = Pic(32, 32)
    for i in range(4):
        for s in (-1, 1): h = (i + step) % 2 * 3; limb(p, [(16 + s * 5, 20), (16 + s * (9 + i * 1.6), 9 + i * 3 - h), (16 + s * (12 + i), 21 + i * 2.4 - h)], 1.2, .5, STICK, i, .1)
    ball(p, 16, 17.4, 9, 8.6, 3, .6); q = np.zeros(p.a.shape, bool)
    for s in (-1, 1): q |= p.O(16 + s * 3.8, 14.6, 2, 2.4)
    p.put(q, V(130, 220, 255)); glow(p, q, (40, 150, 255), 1.4, .8); [p.oval(16 + s * 3.8, 15, .7, 1.4, (8, 14, 40)) for s in (-1, 1)]; p.poly([(9.6, 18.6), (22.4, 18.6), (20, 23.6), (12, 23.6)], (16, 20, 44)); [p.poly([(9.8 + i * 2.1, 18.4), (11.9 + i * 2.1, 18.4), (10.8 + i * 2.1, 21.8)], (220, 240, 255)) for i in range(6)]; [p.poly([(11.6 + i * 2.1, 23.8), (13.4 + i * 2.1, 23.8), (12.5 + i * 2.1, 21.4)], (196, 222, 246)) for i in range(4)]; return p.outline(.55)
def lurker(k):                                            # a drift; and then a hand, a cold one
    p = Pic(32, 32); ball(p, 16, 26.4, 12.4, 5, 4, .6)
    if k == 0: [p.oval(11 + i * 5, 23 - i % 2 * 1.4, 1.5, 2.2, (96, 140, 190)) for i in range(3)]; return p
    y = 13 if k == 1 else 9; col = (104, 150, 200); limb(p, [(16, 27), (15, 20), (16, y + 5)], 3.6, 3, col, 3, .2)
    for i in range(5): a = -1.1 + i * .55; limb(p, [(16, y + 6), (16 + np.sin(a) * 8, y + 2 - np.cos(a) * 3), (16 + np.sin(a) * (12 if k == 1 else 8), y - np.cos(a) * (9 if k == 1 else 3))], 1.7, .8, (124, 172, 218), i + 7, .2)
    p.rect(11.6, 21, 9, 3, KNIT); return p
def shambler(step):                                       # a snowman with a carrot, an icicle and a plan
    p = Pic(32, 48); k = step * 2 - 1; limb(p, [(9, 27), (4, 30 - k * 2), (3, 36 - k * 2)], 1, .6, STICK, 3, .1); ball(p, 16 + k * .6, 38.4, 10.4, 8, 1, .55); ball(p, 16, 26.6, 8, 7, 2, .6); ball(p, 16 - k * .6, 14, 7.4, 7, 3, .65); x = 16 - k * .6
    p.rect(x - 5, 2.6, 10, 6, (34, 32, 46)); p.rect(x - 7.6, 7.6, 15.2, 1.7, (44, 42, 58)); p.rect(x - 5, 6, 10, 1.7, KNIT); q = p.O(x - 2.8, 13, 1.5, 1.8) | p.O(x + 2.8, 13, 1.5, 1.8); p.put(q, V(120, 214, 255)); glow(p, q, (40, 150, 255), 1.3, .8); [p.oval(x + s * 2.8, 13.3, .6, 1, (8, 12, 36)) for s in (-1, 1)]
    p.poly([(x - 5, 16.6), (x + 5, 16.6), (x + 3.4, 19.8), (x - 3.4, 19.8)], (16, 16, 34)); [p.poly([(x - 4.8 + i * 1.9, 16.4), (x - 2.9 + i * 1.9, 16.4), (x - 3.8 + i * 1.9, 18.8)], (226, 240, 255)) for i in range(5)]; p.poly([(x - 1, 14), (x - .6, 16.2), (x + 6.6, 16)], (244, 120, 28)); p.rect(9, 20, 14, 2.6, KNIT); p.rect(18.6, 21, 3, 8, KNIT); [p.oval(16, 27 + i * 5.6, .9, .9, (24, 20, 30)) for i in range(3)]
    limb(p, [(23, 27), (27, 24 + k), (28, 20 + k)], 1, .8, STICK, 4, .1); p.poly([(26.2, 24 + k), (30, 24 + k), (28.6, 3 + k)], (150, 206, 246)); p.poly([(28.2, 24 + k), (30, 24 + k), (28.6, 3 + k)], (90, 150, 210)); return p.outline(.5)
def pumpko(step, mood=0):
    with oa.dressed(**FROST): p = oa.stalker(step, mood, (92, 74, 66), (190, 204, 226))
    p.rect(22, 38, 20, 4, KNIT); p.poly([(36, 41), (41, 41), (43, 56), (40, 54), (37, 57)], KNIT); p.rect(24, 0, 17, 6, (34, 32, 46)); p.rect(24, 4, 17, 2, KNIT); p.rect(19, 6, 27, 2.4, (48, 46, 64)); return p
LO = ([['d..d', 'cWWc', 'WKKW', 'd.d.'], ['.dd.', 'cWWc', 'WKKW', '.d.d']], [['....', '....', '.u.u', 'CWWC'], ['V.VV', 'VVVV', '.rr.', 'CWWC'], ['....', 'VVVV', '.rr.', 'CWWC']],
    [['.KK.', 'KrrK', 'cWcV', 'WrrV', 'WWWd', 'WWWW'], ['.KK.', 'KrrK', 'cWcV', 'WrrV', 'dWW.', '.WWW']], ['..KKKK..', '..rrrr..', '.VCCCCV.', 'VYVCCVYV', 'VyYVVYyV', 'VVVVVVVV', 'VYVYVYVV', '.rrrrrr.', 'd.CCCC.d', 'd.d..d.d'])
def monsters(): return oa.crawlers(skitter, lurker, shambler, pumpko, LO)
