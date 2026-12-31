"""PUMPKO -- October's eight places: the ground, the walls and the junk of each.
Look 0 is the pumpkin patch itself (october_art.py)."""
import october_art as oa
from october_art import *
from october_bosses import form, tooth
rough = lambda s, c=3: noise(32, 32, c, s)
def base(look, seed=1, plain=False):
    """the ground, seamless"""
    p = Pic(32, 32); p.a[:] = 1; n = .25 * rough(seed, 8) + .5 * rough(seed + 1) + .3 * rough(seed + 3, 1.4)
    if look == 1: p.c[:] = V(62, 62, 68) * (1 + .26 * n + .16 * oa.noise(32, 32, 1, seed + 4))[..., None]                                 # asphalt
    elif look == 2: p.c[:] = V(82, 80, 76) * (1 + .14 * n)[..., None]; s = smooth(.1, .7, rough(seed + 9, 12)); p.c *= (1 - .45 * s)[..., None]; j = (p.x < .7) | (p.y < .7); p.c[j] *= .55     # concrete, and what leaked
    elif look == 3: p.c[:] = V(92, 68, 34) * (1 + .28 * n)[..., None]; R = np.random.default_rng(seed); [p.line(x, y, x + dx, y + dy, .4, (150, 122, 62)) for x, y, dx, dy in zip(R.random(9) * 28, 2 + R.random(9) * 28, R.random(9) * 6 - 1, R.random(9) * 4 - 2)]
    elif look == 4: p.c[:] = V(74, 78, 90) * (1 + .2 * n)[..., None]; j = (np.abs(p.y % 16) < .8) | (np.abs((p.x + 8 * (p.y // 16 % 2)) % 16) < .8); p.c[j] *= .45                   # flagstones
    elif look == 5: b = p.y // 8; p.c[:] = V(98, 58, 32) * (1 + .12 * np.sin(p.x * .5 + 9 * rough(seed, 12) + b * 2) + .12 * n + .10 * np.sin(b * 2.4))[..., None]; j = (p.y % 8 < .7) | (np.abs(p.x - 4 - (b * 11) % 27) < .4); p.c[j] *= .45       # floorboards
    elif look == 6: g = smooth(-.3, .5, rough(seed, 7)); p.c[:] = V(58, 54, 28) * (1 - g[..., None]) + V(56, 80, 30) * g[..., None]; p.c *= (1 + .3 * n)[..., None]; w = rough(seed + 2, 5) > .55; p.c[w] = V(104, 120, 48)            # soft, and it moves
    else: p.c[:] = V(50, 40, 52) * (1 + .3 * n)[..., None]; e = np.abs(rough(seed + 5, 9)) < .035; p.c[e] = V(170, 62, 14); glow(p, e, (150, 40, 6), 1.2, .5)      # burnt, and still hot under it
    return p
def rail(p, col, y, h=5): form(p, p.R(-4, y, 40, h), col, 3, 5, rough=.2)
def walls(look):
    T = lambda: base(look)
    w = T(); shadow(w, 16, 25, 20, 9, .55)
    if look == 1:                                       # a guardrail that didn't
        for x in (5, 23): w.rect(x, 12, 4, 19, (92, 74, 56), 1.1)
        rail(w, (166, 168, 176), 9, 5); rail(w, (150, 152, 160), 15, 5); w.c *= (1 - .3 * smooth(.2, .6, rough(8, 5)))[..., None]; w.oval(7, 14, 1.7, 1.7, (230, 60, 30)); w.oval(25, 14, 1.7, 1.7, (240, 170, 40))
    elif look == 2:                                     # tin sheets
        w.rect(0, 1, 32, 30, (112, 116, 118)); w.c *= (1 + .28 * np.sin(w.x * np.pi / 2))[..., None]; r = smooth(.0, .6, rough(12, 7) + .02 * (w.y - 10)); w.c = w.c * (1 - .6 * r[..., None]) + V(120, 56, 28) * .6 * r[..., None]; w.rect(0, 1, 32, 1.4, (150, 154, 156)); w.rect(0, 29, 32, 2, (40, 36, 36)); [w.oval(x, 5, .8, .8, (40, 36, 36)) for x in (4, 12, 20, 28)]
    elif look == 3: w = corn(5)
    elif look == 4:                                     # cut stone, with a niche
        w.rect(0, 0, 32, 31, (104, 108, 122)); b = w.y // 8; j = (w.y % 8 < .9) | (np.abs((w.x + 8 * (b % 2)) % 16) < .8); w.c *= (1 + .25 * rough(6))[..., None]; w.c[j] *= .4; w.rect(0, 28, 32, 3, (40, 40, 50)); m = smooth(.3, .7, rough(14, 9)); w.c = w.c * (1 - .5 * m[..., None]) + V(50, 84, 60) * .5 * m[..., None]
    elif look == 5:                                     # paneling
        w.rect(0, 0, 32, 31, (112, 62, 34), 1.1); w.c *= (1 + .14 * rough(5) + .08 * np.sin(w.x * 2.2))[..., None]; w.rect(0, 0, 32, 3, (150, 92, 48)); w.rect(0, 27, 32, 4, (76, 40, 24)); [(w.rect(x, 6, 12, 18, (74, 40, 24)), w.rect(x + 1.2, 7.4, 9.6, 15.4, (126, 72, 40))) for x in (2, 18)]
    elif look == 6:                                     # a hedge.  It's all thorns, and it's wet
        for i in range(9): x = -2 + i * 4.4; limb(w, [(x, 31), (x + 5 * np.sin(i), 18), (x + 4 * np.cos(i * 2), 8), (x + 3, 0)], 2.6, 1.6, (68, 84, 36), i, .4)
        for i in range(12): x, y = (i * 11) % 31, 4 + (i * 7) % 24; w.poly([(x, y - 1.4), (x + 5, y - 3), (x, y + 1.4)], (176, 160, 110))
        for x, y in ((8, 9), (24, 17), (14, 24)): form(w, w.O(x, y, 2.6, 2.6), (170, 50, 60), 2, 3)
    else:                                               # his collection, stacked
        w.rect(0, 0, 32, 31, (24, 14, 14)); [head(w, x, y, 7.6, m, 1.2, 1., s) for x, y, m, s in ((8, 9, 0, 3), (24, 9, 1, 4), (8, 24, 1, 5), (24, 24, 0, 6))]
    c = w.copy(); c.line(9, 4, 14, 12, 1., (14, 10, 12)); c.line(14, 12, 11, 20, 1., (14, 10, 12)); c.line(11, 20, 18, 29, 1., (14, 10, 12)); c.line(14, 12, 23, 16, .7, (14, 10, 12)); return w, c
def corn(seed):
    k = base(3); shadow(k, 16, 24, 18, 9, .6); R = np.random.default_rng(seed)
    for i in range(8): x = 1 + i * 4.3; limb(k, [(x, 31), (x + R.random() * 2 - 1, 14), (x + R.random() * 5 - 2.5, 0)], 1.4, .8, (112, 118, 46), i + 60 + seed); limb(k, [(x, 20 - i % 3 * 4), (x + 4, 14 - i % 3 * 4), (x + 7, 19 - i % 3 * 4)], 1.5, .4, (146, 136, 60), i + 80 + seed)
    [k.oval(x, y, 2, 4, (224, 180, 70)) for x, y in ((7 + seed % 4, 13), (22, 9))]; return k
def big(look):
    t = base(look); shadow(t, 16, 27, 14, 5, .7)
    if look == 1:                                       # a pole, and what's left on the wires
        limb(t, [(16, 30), (16, 14), (17, 0)], 2.4, 1.8, (96, 74, 56), 3, .1); t.rect(4, 4, 25, 2.6, (84, 62, 46)); [t.rect(x, 1.6, 2, 3, (150, 160, 160)) for x in (5, 11, 21, 26)]; t.line(7, 6, 9, 16, .5, (20, 20, 24)); t.oval(9, 18, 2.4, 2.4, (190, 180, 150)); t.oval(8.2, 17.6, .7, .8, (20, 10, 10)); t.oval(10, 17.6, .7, .8, (20, 10, 10))
    elif look == 2:                                     # an engine hoist.  That isn't an engine
        t.rect(5, 26, 22, 3.4, (180, 60, 30)); t.rect(6, 4, 3.6, 24, (190, 66, 32), 1.1); t.rect(6, 3, 18, 3.6, (200, 74, 34)); t.line(22, 6, 22, 12, .6, (180, 180, 186)); form(t, t.O(22, 17, 4.6, 6.4), (150, 128, 104), 3, 4); t.oval(20.6, 15.6, 1, 1.2, (16, 10, 10)); t.oval(23.4, 15.6, 1, 1.2, (16, 10, 10)); t.oval(22, 20, 1.6, 1.8, (16, 10, 10))
    elif look == 3:                                     # a scarecrow.  An ordinary one
        t.rect(15, 6, 2.4, 25, (100, 72, 44)); t.rect(3, 12, 26, 2.2, (100, 72, 44)); form(t, pmask(t, [(7, 11), (25, 11), (22, 24), (10, 24)]), (120, 54, 44), 3, 5, rough=.3); form(t, t.O(16, 7, 4.6, 5), (184, 152, 96), 3, 6); t.poly([(9, 4.4), (23, 4.4), (18, -1), (14, -1)], (60, 44, 34)); t.line(13.6, 6, 15, 7.4, .5, (20, 10, 10)); t.line(17, 7.4, 18.6, 6, .5, (20, 10, 10)); t.line(13.6, 9.4, 18.6, 9.4, .5, (20, 10, 10)); [t.line(x, y, x + d, y + 4, .5, (214, 180, 96)) for x, y, d in ((3, 13, -1), (5, 13, 0), (27, 13, 0), (29, 13, 1), (12, 24, 0), (19, 24, 1))]
    elif look == 4:                                     # a pillar
        form(t, t.R(9, 2, 14, 27), (142, 144, 158), 6, 4); [t.line(x, 5, x, 26, .4, (84, 86, 98)) for x in (12, 16, 20)]; form(t, t.R(6, 0, 20, 4), (158, 160, 172), 2, 5); form(t, t.R(6, 26, 20, 4), (132, 134, 148), 2, 6)
    elif look == 5:                                     # the gallows
        t.rect(4, 26, 24, 4, (110, 70, 40)); t.rect(7, 2, 3, 26, (126, 82, 46)); t.rect(7, 1, 18, 3, (134, 88, 50)); t.line(10, 9, 15, 4, 1, (110, 70, 40)); t.line(22, 4, 22, 11, .8, (210, 180, 116)); m = t.O(22, 15, 3.6, 4.6) & ~t.O(22, 15, 2.2, 3.2); t.put(m, V(210, 180, 116))
    elif look == 6:                                     # a toadstool as tall as you
        form(t, pmask(t, [(13, 12), (19, 12), (21, 30), (11, 30)]), (196, 186, 150), 3, 3); form(t, t.O(16, 10, 13.6, 8.6) & (t.y < 14), (150, 44, 60), 5, 4); [t.oval(x, y, r, r * .8, (232, 214, 180)) for x, y, r in ((9, 9, 2.2), (17, 5, 2.4), (24, 9, 1.8), (15, 11, 1.4))]; [t.line(x, 14, x, 17, .5, (120, 130, 40)) for x in (6, 11, 22, 26)]
    else:                                               # a branch of candles
        limb(t, [(16, 30), (16, 16), (16, 8)], 2, 1.4, (120, 100, 70), 3, .1); [limb(t, [(16, 18), (16 + s * 7, 19), (16 + s * 10, 11)], 1.4, 1, (120, 100, 70), 4 + s, .1) for s in (-1, 1)]; t.rect(10, 28, 12, 2.6, (110, 90, 60))
        for x, y in ((6, 10), (16, 7), (26, 10)): t.rect(x - 1.5, y - 4, 3, 5, (214, 200, 170)); m = t.O(x, y - 6.4, 1.2, 2.4); glow(t, m, (255, 130, 20), 3, .8); t.put(m, V(255, 226, 120))
    return t
def junk(look):
    q = base(look); shadow(q, 16, 27, 12, 5, .7); r = base(look); shadow(r, 16, 27, 12, 5, .7)
    if look == 1:                                       # a sign; tires
        q.line(16, 30, 14, 14, 1, (140, 142, 150)); q.poly([(14, 0), (26, 11), (15, 22), (3, 11)], (224, 176, 40)); q.poly([(14, 2.4), (23.4, 11), (15, 19.6), (5.4, 11)], (40, 34, 20)); q.poly([(14, 3.4), (22.4, 11), (15, 18.6), (6.4, 11)], (232, 186, 48)); q.oval(14.4, 9, 2.8, 2.8, (30, 24, 16)); q.rect(13, 11, 3, 3, (30, 24, 16)); q.line(9, 15, 19, 7, .5, (30, 24, 16))
        for y in (24, 17, 10): form(r, r.O(16, y, 12, 6), (52, 52, 58), 4, y, rough=.2)
        r.oval(16, 9, 6, 2.8, (14, 14, 16))
    elif look == 2:                                     # a tool chest; a drum
        q.rect(5, 8, 22, 21, (170, 36, 32), 1.25 - .02 * (q.x - 5)); q.rect(5, 8, 22, 2.4, (210, 70, 56)); [(q.rect(7, y, 18, 3.6, (140, 26, 26)), q.rect(12, y + 1, 8, 1.2, (200, 200, 206))) for y in (12, 17, 22)]
        form(r, r.R(8, 5, 16, 24), (64, 92, 80), 6, 4); r.rect(8, 11, 16, 1.2, (40, 58, 50)); r.rect(8, 21, 16, 1.2, (40, 58, 50)); r.oval(16, 5.4, 8, 2.6, (84, 116, 100)); r.oval(16, 5.4, 6.4, 1.8, (14, 12, 16)); r.poly([(16, 13), (20, 19.4), (12, 19.4)], (226, 180, 40)); r.line(20, 6, 21, 14, .8, (14, 12, 16))
    elif look == 3:                                     # a sheaf; a pumpkin past it
        form(q, pmask(q, [(8, 2), (24, 2), (18.6, 17), (25, 30), (7, 30), (13.4, 17)]), (206, 166, 74), 4, 3, rough=.3); [q.line(9 + i * 2, 2, 14 + i * .6, 17, .3, (120, 90, 36)) for i in range(8)]; q.rect(12, 15.6, 8, 2.6, (130, 60, 40)); head(r, 16, 18, 12.5, 2, 1.2, .3, 22)
    elif look == 4:                                     # a coffin; skulls
        q.poly([(11, 1), (21, 1), (26, 10), (21, 30), (11, 30), (6, 10)], (78, 48, 30)); q.poly([(12, 3), (20, 3), (24, 10), (20, 28), (12, 28), (8, 10)], (112, 70, 42)); q.c *= (1 + .16 * rough(5))[..., None]; q.rect(15, 7, 2.4, 13, (200, 170, 90)); q.rect(11.6, 10, 9, 2.2, (200, 170, 90))
        for x, y in ((9, 24), (22, 24), (15.6, 14)): form(r, r.O(x, y, 6, 5.6) | r.R(x - 3, y + 2, 6, 6), (204, 194, 160), 4, int(x)); [r.oval(x + s * 2.3, y, 1.5, 1.8, (18, 12, 12)) for s in (-1, 1)]; r.poly([(x - .8, y + 3.4), (x + .8, y + 3.4), (x, y + 1.8)], (18, 12, 12))
    elif look == 5:                                     # a chair, facing you; law books
        q.rect(8, 1, 3, 29, (130, 80, 44)); q.rect(21, 1, 3, 29, (130, 80, 44)); q.rect(8, 3, 16, 9, (150, 96, 52)); q.rect(10, 5, 12, 5, (110, 30, 34)); q.rect(6, 16, 20, 5, (160, 104, 58)); q.rect(8, 16, 16, 2.6, (130, 36, 40)); [q.rect(x, 17.4, 2, 3, (196, 180, 130)) for x in (7, 23)]
        for i, (c, d) in enumerate((((120, 30, 34), 0), ((40, 66, 90), 2), ((60, 90, 50), -1), ((110, 80, 40), 1))): y = 24 - i * 6; r.rect(6 + d, y, 20, 5.4, c, 1.1); r.rect(6 + d, y + 1, 1.4, 3.4, (226, 214, 180)); r.rect(10 + d, y + 1.4, 1, 2.6, (220, 180, 80)); r.rect(21 + d, y + 1.4, 1, 2.6, (220, 180, 80))
    elif look == 6:                                     # a melon with teeth; a thing with a lid
        form(q, q.O(16, 19, 13, 11), (120, 132, 54), 8, 3, rough=.3); [q.line(16 + d, 9 + abs(d) * .3, 16 + d * 1.2, 28, .5, (66, 80, 30)) for d in (-9, -4, 4, 9)]; m = q.O(16, 21, 8, 4); q.put(m, V(60, 10, 20)); [tooth(q, 9.6 + i * 2.6, 17.6 + abs(i - 2.5) * .4, 1.2, 4) for i in range(6)]
        limb(r, [(16, 31), (13, 22), (16, 15)], 2, 1.6, (80, 110, 44), 4, .2); form(r, r.O(16, 10, 11, 9), (96, 136, 56), 6, 5); m = pmask(r, [(6, 9), (28, 5), (26, 15), (9, 16)]); r.put(m, V(140, 24, 50)); [tooth(r, 9 + i * 3, 8.4 - i * .6, 1.1, 4) for i in range(6)]; [tooth(r, 10.6 + i * 3, 16 - i * .3, 1.1, -3.6) for i in range(5)]
    else:                                               # one with the knife still in; candy nobody should eat
        head(q, 16, 20, 11.6, 1, 1.2, 1.1, 14); q.line(21, 0, 19, 6, 1.4, (90, 54, 30)); q.poly([(17.6, 6), (21, 7), (17, 15)], (200, 202, 210))
        form(r, r.O(16, 19, 12, 9) & (r.y > 17), (70, 40, 90), 5, 4); r.oval(16, 17, 12, 3.6, (40, 22, 54)); [r.oval(x, y, 2.4, 2, c) for x, y, c in ((9, 16, (230, 60, 60)), (14, 14, (240, 190, 50)), (19, 15, (120, 200, 90)), (23, 16.4, (240, 120, 30)), (16.6, 17, (190, 90, 220)))]; r.oval(12, 17, 2, 2, (236, 230, 220)); r.oval(12.3, 17.2, .9, .9, (40, 90, 60))
    return q, r
def den(look):
    """somewhere just your size"""
    y = base(look); shadow(y, 16, 27, 16, 6, .7)
    if look == 1: form(y, pmask(y, [(2, 10), (30, 10), (28, 29), (4, 29)]), (52, 84, 62), 5, 3, rough=.25); y.poly([(1, 10), (6, 2), (28, 0), (31, 10)], (70, 108, 80)); y.rect(4, 10, 24, 5, (8, 8, 10)); [y.rect(x, 16, 1.6, 11, (36, 60, 44)) for x in (9, 15, 21)]                    # a dumpster, lid up
    elif look == 2: form(y, y.R(6, 0, 20, 30), (92, 104, 118), 5, 4); y.rect(15.6, 1, .9, 28, (40, 46, 54)); y.rect(17, 2, 7.6, 26, (12, 12, 16)); [y.rect(8, 4 + i * 2, 6, .8, (44, 50, 60)) for i in range(4)]; y.rect(13, 15, 1.4, 4, (200, 200, 206))        # a locker, open a crack
    elif look == 3: return oa.haystack(base(3))
    elif look == 4: y.poly([(9, 0), (23, 0), (29, 10), (23, 31), (9, 31), (3, 10)], (92, 58, 36)); y.poly([(11, 2), (21, 2), (26.4, 10), (21, 29), (11, 29), (5.6, 10)], (12, 8, 12)); y.poly([(12, 4), (20, 4), (22, 9), (10, 9)], (120, 30, 44)); y.line(29, 6, 30, 30, 1.4, (112, 70, 42))      # an empty one.  Still warm
    elif look == 5: y.rect(4, 0, 24, 30, (104, 62, 36), 1.1); y.rect(7, 3, 18, 25, (12, 6, 10)); [form(y, y.R(7 + i * 3.4, 3, 3.4, 24 - (i % 2) * 2), (130, 24, 36), 1.8, i) for i in range(4)]; y.rect(4, 0, 24, 3, (140, 88, 48))          # a booth with a curtain
    elif look == 6: form(y, y.O(16, 18, 15, 13), (166, 96, 34), 8, 5, rough=.3); y.c *= (1 - .3 * smooth(.1, .6, rough(9, 7)))[..., None]; y.oval(16, 21, 7, 8, (16, 10, 8)); limb(y, [(16, 6), (17, 1), (21, 0)], 2, 1.2, (90, 96, 40), 3, .2)     # hollow
    else: form(y, y.O(16, 19, 13.6, 11), (58, 54, 66), 7, 5); y.oval(16, 10.6, 12, 4, (84, 80, 94)); y.oval(16, 11, 10.4, 3, (10, 12, 10)); [y.rect(x, 27, 3, 4, (44, 42, 50)) for x in (6, 23)]; [y.oval(x, 31, 2, 1, (240, 110, 20)) for x in (12, 16, 20)]     # a cauldron, empty for now
    return y
def scraps(look):
    """what lies about: ground variants 4 to 7"""
    out = []; R = np.random.default_rng(look * 9)
    a = base(look, 50); [limb(a, [(4 + R.random() * 24, 8 + R.random() * 20)] * 1 + [(5 + R.random() * 22, 5 + R.random() * 22), (5 + R.random() * 22, 5 + R.random() * 22)], .7, .3, {1: (30, 30, 34), 2: (30, 26, 28), 3: (150, 130, 60), 4: (40, 42, 50), 5: (50, 26, 16), 6: (120, 60, 90), 7: (200, 84, 20)}[look], i) for i in range(2 if look < 6 else 4)]; out.append(a)     # cracks, straw, worms
    b = base(look, 55)
    if look == 1: b.rect(12, 0, 7, 32, (176, 150, 50)); b.c *= (1 + .4 * rough(6, 2))[..., None]
    elif look == 2: m = b.O(16, 17, 11, 7) | b.O(22, 13, 5, 4); b.put(m, V(24, 22, 30)); m = b.O(13, 15, 4, 1.6); b.put(m, V(70, 60, 96))
    elif look == 3: [b.oval(8 + i * 3, 14 + (i * 5) % 7, 1.3, 1, (226, 180, 70)) for i in range(6)]
    elif look in (4, 5): m = (b.O(16, 16, 9, 6) | b.O(23, 20, 3, 2) | b.O(8, 21, 2, 2)); b.put(m, V(92, 14, 18), 1 + .2 * rough(4))
    elif look == 6: [form(b, b.O(x, y, r, r * .8), (150, 170, 70), r * .8, int(x)) for x, y, r in ((10, 12, 4), (20, 19, 5), (12, 23, 3))]
    else: [b.poly([(x - 2.4, y - 1.6), (x - 2.4, y + 1.6), (x, y)], (230, 120, 30)) or b.poly([(x + 2.4, y - 1.6), (x + 2.4, y + 1.6), (x, y)], (230, 120, 30)) for x, y in ((9, 11), (21, 18), (13, 24))]
    out.append(b); c = base(look, 60)                   # a small thing
    if look in (1, 2): c.oval(16, 16, 4, 4, (120, 120, 128)); c.oval(16, 16, 1.8, 1.8, (50, 50, 56)); c.line(7, 22, 12, 25, .8, (150, 150, 158))
    elif look == 3: limb(c, [(9, 20), (16, 17), (23, 19)], 2.6, 1.6, (224, 176, 66), 3); limb(c, [(9, 20), (5, 15), (8, 11)], 1.4, .5, (140, 140, 60), 4)
    elif look == 4: c.line(9, 20, 22, 15, 1.2, (206, 196, 164)); [c.oval(x, y, 1.8, 1.5, (212, 202, 170)) for x, y in ((9, 19), (9, 21.4), (22, 14), (22.6, 16))]
    elif look == 5: c.poly([(9, 12), (21, 9), (24, 21), (12, 24)], (216, 204, 168)); [c.line(12, 14 + i * 2.6, 20, 12 + i * 2.6, .4, (90, 60, 50)) for i in range(3)]
    elif look == 6: [c.rect(x - .8, y, 1.6, 4, (200, 190, 150)) or c.oval(x, y, 2.6, 1.9, (150, 60, 140)) for x, y in ((11, 16), (17, 20), (21, 13))]
    else: c.rect(14, 12, 4, 10, (206, 190, 160)); c.oval(16, 22, 5, 1.8, (206, 190, 160)); m = c.O(16, 9.6, 1.2, 2.4); glow(c, m, (240, 110, 20), 3, .7); c.put(m, V(255, 220, 110))
    out.append(c); d = base(look, 65); shadow(d, 16, 17, 8, 5, .5)      # something that was somebody's
    d.oval(16, 15, 4.6, 4.2, (190, 180, 152), 1.25 - .03 * d.x); d.rect(13.6, 17.4, 4.8, 3, (176, 166, 138)); [d.oval(16 + s * 1.9, 15.2, 1.2, 1.4, (26, 18, 16)) for s in (-1, 1)]; out.append(d); return out
def tiles(look):
    """(the 23 tiles, the 8 pieces of ground) of a place"""
    if not look: return oa.tiles(), oa.earth()
    keep = oa.soil; oa.soil = lambda seed=1, green=.35: base(look, seed)      # the things that are the same everywhere, on this ground
    try: t = oa.tiles()
    finally: oa.soil = keep
    t[10], t[22] = walls(look); t[12] = big(look); t[13], t[14] = junk(look); t[17] = den(look)
    if look == 3: t[11] = corn(9)
    return t, [base(look, 20 + k * 5) for k in range(4)] + scraps(look)
# the small ones, by hand: wall, big thing, two kinds of junk, den, cracked wall; then the ground's color
GROUND = ((82, 58, 34), (62, 62, 70), (84, 82, 78), (98, 74, 36), (72, 76, 92), (104, 60, 32), (62, 76, 32), (62, 42, 60))
SMALL = [None,
    [['SSSS', 'oSyS', 'SSSS', '-d-d'], ['nnnn', '-dT-', '-d--', '-d--'], ['-yy-', 'yKKy', '-yy-', '-t--'], ['-ss-', 'sKKs', 'ssss', '-ss-'], ['eeee', 'KKKK', 'EeEe', 'EEEE'], ['SSSS', 'oKyS', 'SSKS', '-d-d']],
    [['tntS', 'tntS', 'tStn', 'nStn'], ['rrrr', 'r--S', 'r--T', 'rr-T'], ['RRRR', 'RSSR', 'RRRR', 'RSSR'], ['-CC-', 'cKKc', 'cyyc', 'cccc'], ['uuKu', 'uSKu', 'uuKu', 'uuKu'], ['tnKS', 'tKtS', 'tKKn', 'nSKn']],
    [['y-ey', 'eyye', 'eeye', '-ee-'], ['-TT-', 'dRRd', '-RR-', '-d--'], ['yTTy', '-qq-', '-yy-', 'yTTy'], ['-h--', 'aooa', 'oKKo', 'aooa'], ['-yy-', 'yTTy', 'yKKy', 'TKKT'], ['yKey', 'eKye', 'eKKe', '-eK-']],
    [['uutu', 'tuuu', 'uuut', 'utuu'], ['SSSS', '-SS-', '-SS-', 'SSSS'], ['-nn-', 'nyyn', 'nyyn', '-nn-'], ['-TT-', '-KK-', 'TTTT', 'KTTK'], ['-nn-', 'nKKn', 'nKKn', '-nn-'], ['uKtu', 'tKuu', 'uKKt', 'utKu']],
    [['nnnn', 'nddn', 'nddn', 'dddd'], ['nnnn', 'n-T-', 'n-T-', 'nnnn'], ['n--n', 'nRRn', 'nnnn', 'n--n'], ['-RR-', 'BBBB', 'hhhh', 'nnnn'], ['nnnn', 'nRKn', 'nRKn', 'nRKn'], ['nKnn', 'nKdn', 'nKKn', 'ddKd']],
    [['heRh', 'hhee', 'eRhh', 'ehhe'], ['RWRR', 'RRRW', '-TT-', '-TT-'], ['-ee-', 'eWWe', 'eRRe', '-ee-'], ['gRRg', 'gWWg', '-h--', '-h--'], ['-ho-', 'oKKo', 'aKKa', '-aa-'], ['hKRh', 'hKee', 'eKKh', 'ehKe']],
    [['oYoY', 'ooaa', 'YoYo', 'aaoo'], ['y-y-', 'n-ny', 'nnnn', '-nn-'], ['--Sh', 'YooY', 'oYYo', '-oo-'], ['----', 'ryog', 'DDDD', '-DD-'], ['----', 'DKKD', 'DDDD', '-oo-'], ['oKoY', 'oKaa', 'YKKo', 'aaKo']]]
