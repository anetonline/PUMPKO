"""PUMPKO -- January's bosses."""
from kit import *
from january import SNOW, ICE, cog, skull, man_in_ice, globe
def backdrop(seed, top=(4, 8, 24), low=(34, 50, 84), hor=190, ga=(60, 76, 104), gb=(150, 168, 196)): p = Pic(W, H); night(p, hor, top, low, seed); stars(p, 70, seed); ground(p, hor, seed + 5, ga, gb); return p
def rime():
    """a locomotive with a face where the smokebox door was"""
    p = backdrop(3, hor=196); R = np.random.default_rng(3); cx = 320; iron = (62, 74, 98)
    for x in (20, 90, 540, 610): p.rect(x, 70, 5, 140, (28, 36, 54)); p.rect(x - 14, 74, 34, 4, (28, 36, 54)); m = p.O(x + 2, 86, 6, 6); p.put(m, V(150, 190, 230)); glow(p, m, (90, 140, 210), 12, .7)
    p.poly([(290, 196), (350, 196), (470, 272), (170, 272)], (38, 44, 60)); [p.rect(320 - 40 - i * 17, 202 + i * 13, 80 + i * 34, 4.5, (74, 56, 50)) for i in range(6)]; [p.line(320 + s * 26, 196, 320 + s * 120, 272, 2.4, (150, 160, 178)) for s in (-1, 1)]
    for i in range(16): x, y, r = cx - 20 + R.normal() * 34 - i * 9, 34 - i * 2.6 + R.normal() * 6, 14 + i * 1.7; m = blur(p.O(x, y, r, r * .8).astype(float), 7); mix(p, m * .5, (120, 134, 160))     # the smoke goes the wrong way
    # tender and the coaches behind, going back into the dark
    for k, (s, d) in enumerate(((.38, 86), (.55, 60), (.75, 30))): form(p, p.R(cx - 96 * s + d * 1.9, 120 - 74 * s, 192 * s, 150 * s), tuple(c * (.4 + .3 * s) for c in iron), 6, k); [(p.put(q, V(255, 210, 120)), glow(p, q, (255, 180, 80), 4, .5), p.oval(q0 + 3, y0 + 7, 3.2 * s, 4.6 * s, (20, 14, 20))) for q0, y0 in ((cx + 74 * s + d * 1.9 - 20, 136 - 60 * s),) for q in (p.R(q0 - 4, y0, 16 * s, 16 * s),)]
    form(p, p.R(cx - 13, 6, 26, 44), iron, 6, 7); form(p, p.R(cx - 20, 2, 40, 10), (80, 92, 116), 4, 8); form(p, p.O(cx, 118, 92, 88), iron, 16, 5, rough=.2); form(p, p.O(cx, 118, 78, 75), (78, 92, 120), 12, 6, rough=.25); bolts(p, [(cx + 85 * np.cos(a), 118 + 81 * np.sin(a)) for a in np.arange(26) * np.pi / 13], 2.2, (120, 130, 150))
    f = smooth(.1, .8, noise(W, H, 20, 4) + .3 * noise(W, H, 5, 5)); m = p.O(cx, 118, 92, 88); p.c[m] = (p.c * (1 - .6 * f[..., None]) + V(150, 180, 214) * .6 * f[..., None])[m]
    maw(p, cx - 66, cx + 66, lambda u: 132 + 8 * u * u, lambda u: 172 - 24 * u * u, 11, (24, 18), (40, 10, 4), (206, 222, 236), 4, (255, 110, 20))
    for sx in (-1, 1): eye(p, cx + sx * 34, 98, 16, (150, 220, 255), (6, 10, 40), ry=13); brow(p, cx + sx * 34, 98, 16, sx, (44, 54, 76), 3 + sx)
    q = eye(p, cx, 58, 11, (255, 236, 170), (255, 250, 230), False); b = pmask(p, [(cx - 8, 58), (cx + 8, 58), (cx + 190, 272), (cx - 190, 272)]); p.c += (blur(b.astype(float), 9) * smooth(272, 60, p.y) * .16)[..., None] * V(255, 230, 170); form(p, p.O(cx, 58, 15, 15) & ~p.O(cx, 58, 11, 11), (110, 116, 130), 2, 2)
    # the cowcatcher: his lower jaw
    form(p, p.R(cx - 118, 198, 236, 12), (116, 44, 40), 5, 9, rough=.3); [form(p, pmask(p, [(cx + a * 15 - 5, 210), (cx + a * 15 + 5, 210), (cx + a * 21 + 4, 252 - abs(a) * 3), (cx + a * 21 - 3, 252 - abs(a) * 3)]), (128, 138, 156), 2, a + 20, rough=.2) for a in range(-7, 8)]; [p.oval(cx + s * 100, 204, 9, 9, (90, 96, 110)) for s in (-1, 1)]; [drip(p, cx + a, 250 - abs(a) * .1, 9, (130, 16, 20), int(a) + 99) for a in (-64, 22, 84)]
    for i, (x, y, sx) in enumerate(((cx - 92, 110, -1), (cx + 92, 104, 1), (cx - 86, 150, -1), (cx + 88, 152, 1))): limb(p, [(x, y), (x + sx * 40, y - 12 + i * 3), (x + sx * 74, y + 12)], 8, 5, (112, 140, 166), i + 40, .3); hand(p, x + sx * 74, y + 12, sx, 34, 6, (112, 140, 166), i * 7 + 50)          # the passengers would like to get off
    for i in range(15): x = cx - 84 + i * 12; y = 118 - 84 * np.sqrt(max(0, 1 - ((x - cx) / 90) ** 2)); y > 0 and p.poly([(x - 2.6, y + 8), (x + 2.6, y + 8), (x, y + 20 + (i * 7) % 9)], (190, 214, 234)) if abs(x - cx) > 50 else None
    snowfall(p, 150, 3); fog(p, 190, 290, 6, .5, (140, 160, 190)); return vignette(p, .6)
def dog(p, x, y, s, sx, seed, main=True):
    """a head that is all wrong for a dog; sx: which way it looks"""
    c = (30, 40, 62); X = lambda a: x + sx * a * s; Y = lambda b: y + b * s
    for a in (-16, 8): form(p, pmask(p, curve([(X(a - 9), Y(-22)), (X(a - 9), Y(-52)), (X(a + 7), Y(-24))], 6)), c, 4 * s, seed)
    form(p, pmask(p, curve([(X(-34), Y(6)), (X(-30), Y(-26)), (X(-4), Y(-36)), (X(22), Y(-26)), (X(62), Y(-12)), (X(74), Y(0)), (X(66), Y(10)), (X(20), Y(12)), (X(-14), Y(30)), (X(-34), Y(6))], 8)), (40, 54, 82), 11 * s, seed, rough=.25); form(p, pmask(p, curve([(X(-20), Y(18)), (X(20), Y(32)), (X(56), Y(38)), (X(62), Y(46)), (X(30), Y(52)), (X(-18), Y(42)), (X(-20), Y(18))], 6)), (32, 44, 68), 7 * s, seed + 1, rough=.2)
    m = pmask(p, [(X(-8), Y(16)), (X(18), Y(11)), (X(66), Y(9)), (X(58), Y(39)), (X(22), Y(34))]); p.put(m, V(60, 8, 16)); glow(p, m, (70, 120, 220), 6 * s, .3)
    R = np.random.default_rng(seed); [tooth(p, X(4 + i * 9.4), Y(10.6 - i * .2), 3.4 * s, (10 + R.random() * 12) * s, (186, 220, 244)) for i in range(7)]; [tooth(p, X(10 + i * 8.6), Y(33 + i * .8), 3 * s, -(8 + R.random() * 10) * s, (150, 190, 224)) for i in range(6)]
    p.oval(X(71), Y(-3), 6 * s, 4.6 * s, (10, 12, 20)); eye(p, X(16), Y(-15), 7.4 * s, (120, 200, 255), (4, 6, 30), ry=5.4 * s); limb(p, [(X(4), Y(-28)), (X(16), Y(-24)), (X(30), Y(-15))], 3.4 * s, 2 * s, c, seed + 3, .2); fur = np.random.default_rng(seed + 9)
    for i in range(16): a = -40 + fur.random() * 26; b = -26 + fur.random() * 66; p.poly([(X(a + 8), Y(b - 4)), (X(a + 8), Y(b + 4)), (X(a - 10), Y(b + 3))], (90, 130, 176) if i % 3 else (180, 214, 240))
def hound():
    p = backdrop(8, (3, 5, 16), (26, 34, 66), 176, (20, 26, 42), (40, 52, 78)); R = np.random.default_rng(4); cx = 320
    for i in range(20): x = i * 34; dead_tree(p, x, 182, 40 + R.random() * 60, 200 + i, (12, 16, 30)) if not 180 < x < 470 else 0
    road = pmask(p, [(270, 176), (370, 176), (640, 272), (0, 272)]); p.put(road, V(18, 24, 40), 1 + .3 * noise(W, H, 5, 2)); e = np.abs(noise(W, H, 60, 5) + .3 * noise(W, H, 18, 6)) < .02; p.c[e & road] = V(110, 150, 200); r = smooth(.2, .9, noise(W, H, 50, 9)); p.c[road] += (r[..., None] * V(20, 40, 80))[road]
    for x, y, s in ((100, 238, 1), (552, 232, .9)): m = pmask(p, curve([(x - 44 * s, y), (x - 24 * s, y - 24 * s), (x + 20 * s, y - 26 * s), (x + 46 * s, y - 2), (x, y + 10 * s), (x - 44 * s, y)], 6)); form(p, m, (92, 40, 48), 7, 3); p.poly([(x - 22 * s, y - 4), (x - 14 * s, y - 20 * s), (x + 14 * s, y - 21 * s), (x + 26 * s, y - 5)], (20, 28, 44)); p.oval(x, y - 10 * s, 6 * s, 7 * s, (120, 140, 156)); [p.oval(x + a * s, y - 11 * s, 1.3, 1.7, (6, 8, 16)) for a in (-2.4, 2.4)]; mix(p, blur(m.astype(float), 4) * .35, (70, 110, 160))      # they skidded
    # the body: ice with road in it
    c = (28, 38, 60); [limb(p, [(cx + s * 60, 160), (cx + s * 106, 196), (cx + s * 92, 226), (cx + s * 118, 254)], 24, 11, c, 30 + s, .3) for s in (-1, 1)]; blob(p, [(206, 150), (250, 96), (320, 84), (390, 96), (434, 150), (410, 214), (320, 232), (230, 214)], c, 26, 5, rough=.35, grain=5); [limb(p, [(cx + s * 34, 190), (cx + s * 46, 224), (cx + s * 40, 256)], 17, 12, c, 33 + s, .3) for s in (-1, 1)]
    [[p.poly([(cx + s * w + i * 8 - 12, 252), (cx + s * w + i * 8 - 5, 252), (cx + s * w + i * 8 - 9 + s * 3, 268)], (190, 222, 246)) for i in range(4)] for s, w in ((-1, 40), (1, 40), (-1, 118), (1, 118))]
    body = p.O(cx, 160, 116, 76) & (p.c.mean(-1) < 90); e = np.abs(noise(W, H, 34, 15) + .3 * noise(W, H, 9, 6)) < .035; p.c[e & body] = V(100, 180, 240); glow(p, e & body, (60, 130, 230), 3, .5)
    for i in range(34): a = -np.pi + np.pi * (i + .5) / 34; x, y = cx + 112 * np.cos(a), 156 + 74 * np.sin(a); L = 14 + R.random() * 22; p.poly([(x - 5, y + 4), (x + 5, y + 4), (x + 14 * np.cos(a), y - L)], (110, 160, 206) if i % 2 else (190, 222, 244))
    dog(p, 214, 108, 1.02, -1, 11); dog(p, 426, 108, 1.02, 1, 12)
    # the middle one looks at you
    form(p, pmask(p, curve([(268, 70), (262, 22), (296, 52)], 6)), c, 6, 3); form(p, pmask(p, curve([(372, 70), (378, 22), (344, 52)], 6)), c, 6, 4); blob(p, [(262, 92), (282, 58), (320, 48), (358, 58), (378, 92), (366, 126), (352, 176), (320, 190), (288, 176), (274, 126)], (44, 58, 88), 18, 6, rough=.25)
    maw(p, 278, 362, lambda u: 130 + 14 * u * u - 6 * (abs(u) < .3), lambda u: 178 - 26 * u * u, 9, (24, 17), (50, 6, 14), (196, 226, 246), 7, (60, 110, 220)); form(p, pmask(p, curve([(302, 114), (320, 108), (338, 114), (328, 126), (312, 126), (302, 114)], 6)), (12, 14, 24), 4, 2)
    for s in (-1, 1): eye(p, cx + s * 27, 92, 12, (130, 210, 255), (4, 6, 30), ry=9); brow(p, cx + s * 27, 92, 12, s, (24, 32, 52), 8 + s)
    limb(p, [(320, 162), (326, 186), (318, 206), (328, 220)], 8, 5, (90, 60, 130), 9, .1); p.line(262, 184, 378, 184, 0.1, c); limb(p, [(272, 168), (320, 200), (368, 168)], 4, 4, (120, 34, 40), 3, .05); p.oval(320, 206, 8, 8, (210, 190, 120)); p.rect(315, 203, 10, 1.4, (60, 40, 30)); p.rect(315, 206.4, 7, 1.4, (60, 40, 30))      # it had a name
    snowfall(p, 90, 5, 1.6); fog(p, 170, 280, 6, .4, (80, 110, 160)); return vignette(p, .6)
def golem():
    p = Pic(W, H); p.a[:] = 1; p.c[:] = V(52, 32, 26) * (1 + .2 * noise(W, H, 6, 1) + .2 * noise(W, H, 50, 2))[..., None]; cx = 320
    for y in (74, 146, 218): p.rect(0, y, 640, 7, (112, 70, 42)); p.c[p.R(0, y + 7, 640, 6)] *= .5
    for i, (x, y) in enumerate([(x, y) for y in (54, 126, 198) for x in list(range(26, 190, 46)) + list(range(470, 640, 46))]): globe(p, x, y, 17, i, .7)
    form(p, p.R(0, 240, 640, 32), (84, 50, 34), 5, 4, rough=.2); warm = blur(p.O(cx, 120, 200, 130).astype(float), 50); p.c += warm[..., None] * V(40, 60, 90) * .5; glass = (104, 150, 186)
    # arms of blown glass
    for s, k in ((-1, 1), (1, 2)): limb(p, [(cx + s * 84, 104), (cx + s * 150, 84), (cx + s * 176, 130), (cx + s * 196, 92 if s > 0 else 176)], 21, 14, glass, k, .1); hand(p, cx + s * 196, 92 if s > 0 else 176, s, 52, 12, glass, 20 + k)
    globe(p, 542, 66, 20, 3, 1.4); [limb(p, [(cx + s * 40, 214), (cx + s * 52, 240), (cx + s * 44, 262)], 22, 20, glass, 8 + s, .1) for s in (-1, 1)]
    # the belly is a snow globe, and that's your street in it
    bx, by, br = cx, 160, 84; m = p.O(bx, by, br, br * .88); p.put(blur(m.astype(float), 2.4) > .2, V(140, 190, 222)); d = np.hypot((p.x - bx) / br, (p.y - by) / br / .88); p.put(m, V(14, 24, 58), 1.6 - .8 * d); p.put(m & (p.y > by + 34 + 4 * np.sin(p.x / 9)), V(196, 210, 230), 1.1 - .4 * d)
    for i, (x, h, w) in enumerate(((258, 26, 20), (284, 36, 22), (312, 30, 20), (340, 44, 24), (370, 28, 20))): y = by + 40; p.rect(x - w / 2, y - h, w, h, (70, 44, 56)); p.poly([(x - w * .62, y - h), (x + w * .62, y - h), (x, y - h - 13)], (190, 204, 226)); q = p.R(x - 5, y - h + 7, 4, 5) | p.R(x + 2, y - h + 7, 4, 5); p.put(q, V(255, 206, 110)); glow(p, q, (255, 160, 50), 3, .7)
    for i, x in enumerate((268, 298, 326, 356, 384)): p.line(x, by + 52, x, by + 45, 1.6, (30, 20, 34)); p.oval(x, by + 42.6, 2.1, 2.1, (200, 170, 150)); [p.line(x, by + 47, x + s * 4, by + 41, .7, (30, 20, 34)) for s in (-1, 1)]          # they've seen you.  They're waving.  No: they're banging on the glass
    R = np.random.default_rng(3); [p.oval(x, y, r, r, (232, 240, 252)) for x, y, r in zip(bx + (R.random(90) - .5) * 150, by + (R.random(90) - .55) * 130, .7 + R.random(90)) if ((x - bx) / br) ** 2 + ((y - by) / br / .88) ** 2 < .92]
    p.c[m] += (smooth(.8, 1., d)[..., None] * V(60, 100, 130))[m]; mix(p, blur((p.O(bx - 38, by - 38, 22, 13)).astype(float), 5) * .5, (235, 245, 255)); [p.line(*l, .8, (210, 236, 250)) for l in ((366, 104, 348, 124), (348, 124, 356, 140), (348, 124, 330, 128))]
    form(p, pmask(p, [(236, 226), (404, 226), (418, 250), (222, 250)]), (150, 100, 50), 7, 5); [p.oval(250 + i * 20, 238, 3, 3, (220, 180, 90)) for i in range(8)]
    # head: a bell jar with a grin
    hm = blob(p, [(270, 78), (274, 34), (302, 10), (338, 10), (366, 34), (370, 78), (350, 98), (290, 98)], (112, 160, 194), 15, 7, rough=.06); mix(p, blur(p.O(296, 32, 10, 16).astype(float), 3) * .7, (240, 250, 255)); maw(p, 286, 354, lambda u: 66 + 5 * u * u, lambda u: 90 - 12 * u * u, 10, (12, 9), (10, 20, 50), (226, 244, 255), 5, (60, 130, 220))
    for s in (-1, 1): eye(p, cx + s * 20, 46, 9, (255, 190, 90), (60, 10, 0)); brow(p, cx + s * 20, 46, 9, s, (76, 116, 150), 4 + s)
    form(p, pmask(p, [(290, 14), (350, 14), (342, -8), (298, -8)]), (110, 34, 40), 5, 3); snowfall(p, 50, 6, 1.4); return vignette(p, .55)
def freeze():
    """everybody who went through, and they brought the lake"""
    p = backdrop(12, (4, 10, 22), (30, 60, 86), 118, (50, 84, 112), (96, 140, 172)); cx = 320; stars(p, 50, 4, 90); mo = p.O(530, 42, 20, 20); glow(p, mo, (120, 150, 180), 26, .6); p.put(mo, V(206, 222, 230), 1 + .1 * noise(W, H, 9, 3))
    for i in range(24): x = i * 28; h = 14 + (i * 37) % 20; p.poly([(x - 12, 122), (x, 122 - h * 1.7), (x + 12, 122)], (10, 22, 34))
    ic = p.y > 120; e = np.abs(noise(W, H, 90, 5) + .3 * noise(W, H, 24, 6)) < .018; p.c[e & ic] = V(200, 226, 240)
    for i, (x, y, r) in enumerate(((60, 236, 17), (118, 176, 10), (566, 230, 18), (520, 170, 11), (604, 172, 9), (30, 172, 9))): mix(p, blur(p.O(x, y, r, r * 1.1).astype(float), 2) * .6, (140, 176, 180)); [mix(p, blur(p.O(x + s * r * .4, y - r * .2, r * .22, r * .3).astype(float), .8) * .9, (4, 14, 24)) for s in (-1, 1)]; mix(p, blur(p.O(x, y + r * .55, r * .3, r * .4).astype(float), .8) * .9, (4, 14, 24))
    m = pmask(p, curve([(138, 226), (190, 192), (320, 180), (452, 192), (506, 228), (440, 262), (320, 272), (196, 262), (138, 226)], 8)); p.put(blur(m.astype(float), 3) > .15, V(196, 218, 232)); p.put(m, V(4, 12, 24), 1 + .4 * noise(W, H, 30, 4)); glow(p, m, (20, 60, 80), 8, .25)
    for i, (x, y, a, w) in enumerate(((150, 214, -22, 40), (206, 188, -10, 34), (440, 188, 12, 36), (496, 216, 24, 40))): form(p, pmask(p, [(x - w / 2, y + 10), (x - w / 3 + a, y - 32), (x + w / 3 + a, y - 24), (x + w / 2, y + 8)]), (120, 164, 192), 5, i, rough=.12)
    skin = (92, 124, 136)
    # the mass: one body, made of a lot of them
    blob(p, [(214, 248), (204, 176), (232, 104), (276, 58), (320, 42), (366, 58), (408, 104), (436, 176), (426, 248), (320, 262)], skin, 28, 4, rough=.3, grain=5); g = smooth(0, .6, noise(W, H, 26, 14)); b = p.O(cx, 160, 118, 118) & (p.c.mean(-1) > 40); mix(p, .45 * g * b, (40, 70, 84))
    for i, (x, y, r) in enumerate(((246, 128, 17), (394, 132, 18), (262, 196, 19), (380, 204, 18), (320, 226, 19), (226, 226, 14), (416, 230, 13), (290, 158, 12), (352, 160, 12))): face(p, x, y, r, 30 + i, (150, 240, 255), .7); mix(p, blur(p.O(x, y, r * 1.1, r * 1.4).astype(float), 3) * .35, (70, 120, 140))
    for i, (x0, y0, x1, y1, x2, y2) in enumerate(((232, 120, 168, 84, 128, 46), (410, 120, 470, 80, 506, 36), (214, 172, 152, 150, 96, 158), (428, 172, 490, 146, 552, 146), (228, 218, 176, 214, 134, 240), (416, 220, 468, 214, 512, 242))): s = -1 if x2 < cx else 1; limb(p, [(x0, y0), (x1, y1), (x2, y2)], 13, 7, skin, 60 + i, .3); hand(p, x2, y2, s, 40, 8, skin, 70 + i * 5)
    # the top one was the first, and he's the hungriest
    blob(p, [(276, 66), (282, 28), (320, 10), (358, 28), (364, 66), (350, 98), (320, 116), (290, 98)], (120, 152, 158), 16, 9, rough=.2); maw(p, 290, 350, lambda u: 72 + 6 * u * u, lambda u: 108 - 20 * u * u, 8, (12, 10), (4, 10, 20), (190, 200, 180), 3, (20, 70, 90)); [eye(p, cx + s * 17, 48, 10, (190, 250, 255), (210, 250, 255), False) for s in (-1, 1)]
    for i in range(13): x = 284 + i * 6; limb(p, [(x, 26 - 10 * np.sin((i + .5) / 13 * np.pi)), (x + (i - 6) * 1.6, 40), (x + (i - 6) * 3.4, 66 + (i * 7) % 22)], 2.4, .8, (30, 48, 54), i + 90, .3)
    [drip(p, x, y, 12 + x % 8, (130, 180, 200), x) for x, y in ((140, 60), (494, 52), (108, 170), (300, 116), (338, 114), (546, 158))]; snowfall(p, 110, 8, 1.6); fog(p, 130, 250, 6, .35, (110, 150, 176)); return vignette(p, .6)
def archivist():
    p = Pic(W, H); p.a[:] = 1; p.c[:] = V(38, 48, 66) * (1 + .2 * noise(W, H, 7, 1))[..., None]; cx = 320; R = np.random.default_rng(5)
    for x in range(-10, 640, 54):
        for y in range(-6, 230, 38): p.rect(x + 1.5, y + 1.5, 51, 35, (74, 90, 114), 1.2 - .012 * (p.y - y)); p.rect(x + 18, y + 7, 18, 7, (190, 186, 164)); p.rect(x + 20, y + 21, 14, 3, (30, 36, 48))
    p.c *= (.45 + .7 * blur(p.O(cx, 110, 230, 140).astype(float), 60))[..., None]; form(p, p.R(0, 228, 640, 44), (50, 60, 80), 6, 3, rough=.2); spikes(p, 0, 36, 3, (8, 34))
    for x, y, k in ((98, 146, 1), (508, 70, 2), (560, 184, 3), (44, 70, 4)): p.rect(x, y, 60, 34, (104, 124, 150)); p.rect(x + 3, y - 5, 54, 8, (8, 10, 18)); [p.rect(x + 6 + i * 9, y - 14 + (i * 5) % 7, 8, 14, ((206, 200, 178), (170, 60, 54), (150, 170, 190))[(i + k) % 3]) for i in range(5)]; k == 2 and hand(p, x + 30, y - 16, 1, 22, 4, (120, 150, 168), 3)      # they're filed by regret
    for i in range(26): a = R.random() * 6.3; d = 120 + R.random() * 170; x, y = cx + np.cos(a) * d, 120 + np.sin(a) * d * .6; t = R.random() * 3; u, v = np.cos(t) * 9, np.sin(t) * 9; p.poly([(x - u - v * .6, y - v + u * .6), (x + u - v * .6, y + v + u * .6), (x + u + v * .6, y + v - u * .6), (x - u + v * .6, y - v - u * .6)], (196, 194, 180) if i % 3 else (150, 160, 180)); p.line(x - u * .6, y - v * .6, x + u * .6, y + v * .6, .6, (70, 60, 80))
    gown = (44, 40, 72); blob(p, [(262, 126), (320, 108), (378, 126), (420, 200), (452, 272), (188, 272), (220, 200)], gown, 20, 3, rough=.2); [limb(p, [(cx - 56 + i * 16, 170), (cx - 80 + i * 22, 220), (cx - 104 + i * 30, 270)], 5, 6, (34, 30, 58), i, .2) for i in range(8)]
    # six arms: it's a big archive
    skin = (128, 154, 176)
    for i, (s, pts) in enumerate(((-1, ((276, 134), (206, 116), (180, 60))), (1, ((364, 134), (434, 120), (462, 62))), (-1, ((262, 156), (180, 168), (124, 140))), (1, ((378, 156), (460, 172), (520, 142))), (-1, ((256, 186), (196, 220), (142, 214))), (1, ((384, 186), (444, 222), (498, 214))))): limb(p, list(pts), 10, 5.4, skin, 40 + i, .25); hand(p, *pts[-1], s, 42, 7, skin, 50 + i * 5)
    form(p, pmask(p, [(150, 26), (206, 14), (212, 48), (156, 58)]), (120, 30, 36), 4, 2); p.poly([(154, 52), (210, 42), (212, 48), (156, 58)], (214, 206, 180)); p.line(480, 26, 462, 74, 1.6, (30, 30, 40)); form(p, p.R(452, 14, 34, 14), (150, 40, 40), 4, 3); 
    # the ruff is index cards; the face isn't
    for i in range(19): a = np.pi * (i / 18.); x, y = cx - 62 * np.cos(a), 112 + 26 * np.sin(a); p.poly([(cx - 22 * np.cos(a) - 4, 106 + 8 * np.sin(a)), (cx - 22 * np.cos(a) + 4, 106 + 8 * np.sin(a)), (x + 7, y), (x - 7, y)], (216, 212, 196) if i % 2 else (170, 176, 190))
    blob(p, [(276, 60), (286, 24), (320, 10), (354, 24), (364, 60), (350, 94), (320, 118), (290, 94)], (146, 170, 188), 15, 6, rough=.12); hr = p.O(cx, 26, 48, 30) & (p.y < 40 - 14 * np.cos((p.x - cx) / 24.)); form(p, hr, (196, 208, 222), 6, 8, rough=.35); form(p, p.O(cx, -2, 22, 17), (196, 208, 222), 7, 9, rough=.35); p.line(302, -4, 340, 8, 1.2, (150, 60, 50))
    maw(p, 292, 348, lambda u: 84 + 3 * u * u, lambda u: 103 - 14 * u * u, 13, (9, 7), (20, 10, 30), (226, 236, 240), 5, (60, 60, 130)); p.poly([(316, 62), (324, 62), (326, 78), (314, 78)], (120, 146, 168))
    for s in (-1, 1): form(p, p.O(cx + s * 19, 54, 16, 14), (180, 150, 80), 2, 3); p.oval(cx + s * 19, 54, 13.4, 11.4, (10, 16, 34)); eye(p, cx + s * 19, 54, 6, (150, 230, 255), (0, 0, 30), k=1.2); limb(p, [(cx + s * 34, 34), (cx + s * 18, 37), (cx + s * 5, 45)], 2.6, 1.4, (196, 208, 222), 5 + s, .1); [p.poly([(cx + s * 19 - 9 + i * 6, 66), (cx + s * 19 - 6 + i * 6, 66), (cx + s * 19 - 7.5 + i * 6, 76 + i * 3)], (190, 220, 240)) for i in range(3)]
    p.line(314, 54, 326, 54, 1.4, (180, 150, 80)); limb(p, [(336, 118), (344, 104), (346, 88)], 3, 2, skin, 77, .1) if 0 else None; snowfall(p, 60, 9, 1.4); return vignette(p, .6)
def serpent():
    p = backdrop(21, (2, 4, 16), (10, 26, 48), 232, (30, 40, 62), (70, 88, 118)); cx = 320; stars(p, 160, 7, 220)
    for k, (c, y0, s) in enumerate((((30, 220, 120), 70, 5), ((40, 170, 220), 104, 6), ((170, 50, 200), 52, 7))): d = p.y - (y0 + 26 * np.sin(p.x / 70. + k * 2) + 20 * noise(W, H, 90, s)); a = np.where(d < 0, np.exp(d / 42.), np.exp(-d / 7.)) * (.6 + .5 * noise(W, H, 9, s + 9) * .5 + .4 * np.sin(p.x / 7. + 4 * noise(W, H, 60, s))); p.c += np.clip(a, 0, 1)[..., None] * V(*c) * .42
    for i in range(12): x = i * 58; h = 20 + (i * 31) % 34; form(p, pmask(p, [(x - 44, 240), (x - 6, 238 - h), (x + 40, 240)]), (40, 54, 82), 8, i); p.poly([(x - 14, 238 - h * .72), (x - 6, 238 - h), (x + 8, 238 - h * .66)], (170, 190, 214))
    p.rect(0, 246, 640, 5, (90, 70, 62)); p.rect(0, 262, 640, 10, (70, 54, 50)); [p.rect(x, 226, 6, 46, (90, 70, 62)) for x in range(20, 640, 60)]; limb(p, [(0, 226), (320, 234), (640, 226)], 1.6, 1.6, (150, 120, 84), 1, .02)
    # the body: loops of light, with bones in it
    pts = [(40, 210), (-10, 120), (90, 40), (190, 92), (150, 190), (260, 218), (420, 214), (520, 196), (470, 96), (560, 36), (650, 110), (590, 200)]; C = [tuple(map(float, q)) for q in curve(pts, 30)]; n = len(C); hue = lambda t: V(40, 210, 130) * (1 - t) + V(150, 60, 220) * t
    for i in range(0, n, 3): x, y = C[i]; t = .5 + .5 * np.sin(i * .07); r = 25 * min(1., .25 + i / 60., .25 + (n - i) / 60.); m = p.O(x, y, r, r); d = np.hypot(p.x - x, p.y - y) / r; c = hue(t) * .8; p.c[m] = (c * (np.clip(1.15 - .8 * d ** 2, .2, 1.2)[..., None]) * .8 + p.c * .2)[m]
    for i in range(6, n, 9): x, y = C[i]; x2, y2 = C[max(0, i - 3)]; a = np.arctan2(y - y2, x - x2); u, v = -np.sin(a), np.cos(a); limb(p, [(x + u * 17, y + v * 17), (x + np.cos(a) * 5, y + np.sin(a) * 5), (x - u * 17, y - v * 17)], 1.5, 1.5, (214, 250, 236), i, .1); p.poly([(x - np.cos(a) * 6 - u * 20, y - np.sin(a) * 6 - v * 20), (x + np.cos(a) * 6 - u * 20, y + np.sin(a) * 6 - v * 20), (x - u * 36, y - v * 36)], (170, 250, 220))
    ey = np.zeros(p.a.shape, bool)
    for i in range(20, n, 27): x, y = C[i]; ey |= p.O(x, y, 4.4, 4.4)
    p.put(ey, V(255, 236, 130)); glow(p, ey, (255, 190, 60), 4, .8); [p.oval(C[i][0], C[i][1], 1, 3.4, (40, 0, 10)) for i in range(20, n, 27)]
    # the head, right over the bridge
    limb(p, [(330, 216), (372, 180), (346, 140), (320, 118)], 24, 30, (60, 190, 150), 3, .15)
    for s in (-1, 1): [limb(p, [(cx + s * 40, 70 + k * 16), (cx + s * (84 + k * 10), 40 + k * 26), (cx + s * (118 + k * 8), 30 + k * 40)], 5, 1, (hue(k / 3.) + 40).tolist(), 9 * k + s, .1) for k in range(4)]; limb(p, [(cx + s * 26, 46), (cx + s * 44, 14), (cx + s * 34, -14)], 7, 2, (214, 244, 232), 40 + s, .2)
    blob(p, [(262, 84), (278, 46), (320, 34), (362, 46), (378, 84), (372, 130), (350, 168), (320, 178), (290, 168), (268, 130)], (56, 170, 140), 18, 6, rough=.22, grain=5); sc = np.sin(p.x * .9) * np.sin(p.y * .9 + (np.floor(p.x * .9 / np.pi) % 2) * np.pi / 2) > .5; h = p.O(cx, 106, 54, 66) & sc; p.c[h] = p.c[h] * .7 + V(120, 60, 190) * .3
    maw(p, 270, 370, lambda u: 112 + 14 * u * u, lambda u: 166 - 36 * u * u, 10, (26, 17), (30, 6, 50), (230, 255, 244), 8, (160, 60, 240)); skull(p, 318, 146, 9, (220, 224, 210))
    for s in (-1, 1): eye(p, cx + s * 30, 80, 14, (255, 230, 110), (50, 0, 40), ry=11); brow(p, cx + s * 30, 80, 14, s, (30, 110, 96), 14 + s); p.oval(cx + s * 8, 102, 2, 3, (10, 30, 40))
    [skull(p, x, y, 7) for x, y in ((186, 262), (214, 256), (446, 260), (476, 256))]; return vignette(p, .5)
def yeti():
    p = Pic(W, H); p.a[:] = 1; p.c[:] = V(28, 22, 26) * (1 + .3 * noise(W, H, 40, 1))[..., None]; cx = 320; R = np.random.default_rng(8)
    for x, y, r, c, n, t in ((70, 70, 84, (96, 72, 40), 16, 0), (190, 196, 58, (74, 78, 90), 12, .2), (566, 84, 92, (100, 76, 42), 18, .1), (440, 212, 54, (82, 56, 38), 12, .3), (616, 226, 56, (74, 78, 90), 12, 0), (20, 236, 62, (90, 66, 38), 13, .1), (330, -20, 80, (74, 78, 90), 16, 0)): cog(p, x, y, r, c, int(r), n, t); form(p, p.O(x, y, r * .2, r * .2), (50, 46, 54), 5, 2)
    p.c *= (.5 + .6 * blur(p.O(cx, 130, 170, 130).astype(float), 50))[..., None]; form(p, p.R(0, 250, 640, 22), (90, 66, 40), 5, 3)
    fur = (186, 198, 214)
    def shag(m, col, L, n, seed):
        ys, xs = np.nonzero(m[::4, ::4]); R = np.random.default_rng(seed)
        for k in R.integers(0, len(xs), n): x, y = xs[k] * 4 / S, ys[k] * 4 / S; l = L * (.6 + .7 * R.random()); q = V(*col) * (.55 + .55 * R.random()) * (1.2 - .5 * (y / H)); p.poly([(x - 2.6, y), (x + 2.6, y), (x + (x - cx) * .05 + R.normal(), y + l)], q)
    def tuft(pts, r0, r1, seed): b = p.c.copy(); limb(p, pts, r0, r1, fur, seed, .1); m = (np.abs(p.c - b).sum(-1) > 0); shag(m, fur, 14, 260, seed); return m
    for s, k in ((-1, 1), (1, 2)): tuft([(cx + s * 40, 214), (cx + s * 62, 236), (cx + s * 58, 258)], 28, 24, 10 + k); form(p, p.O(cx + s * 62, 262, 34, 12), (120, 126, 140), 6, k); [p.poly([(cx + s * 62 - 26 + i * 13, 262), (cx + s * 62 - 17 + i * 13, 262), (cx + s * 62 - 22 + i * 13, 274)], (60, 60, 72)) for i in range(5)]
    m = blob(p, [(214, 226), (206, 150), (236, 88), (320, 66), (404, 88), (434, 150), (426, 226), (320, 250)], fur, 30, 4, rough=.2); shag(m, fur, 17, 900, 3)
    for s, k in ((-1, 1), (1, 2)): tuft([(cx + s * 88, 112), (cx + s * 156, 112), (cx + s * 180, 62), (cx + s * 160, 26)], 28, 19, 20 + k); form(p, p.R(cx + s * 160 - 26, 30, 52, 14), (180, 134, 60), 5, k); bolts(p, [(cx + s * 160 + i * 14, 37) for i in (-1, 0, 1)], 2.4, (110, 80, 40)); [limb(p, [(cx + s * 160 + (i - 1.5) * 11, 28), (cx + s * 160 + (i - 1.5) * 15, 12), (cx + s * 160 + (i - 1.5) * 12, -2)], 5, 3, (130, 136, 150), k * 9 + i, .1) for i in range(4)]
    # the hatch, and what makes him go
    form(p, p.R(cx - 54, 132, 108, 96), (170, 126, 58), 6, 5, rough=.15); q = p.R(cx - 45, 141, 90, 78); p.put(q, V(20, 10, 14)); keep = p.c.copy(); cog(p, 296, 164, 25, (196, 146, 66), 1, 11); cog(p, 342, 176, 25, (140, 144, 158), 2, 11, .15); cog(p, 306, 208, 20, (160, 100, 56), 3, 9, .1); h = pmask(p, curve([(322, 196), (306, 180), (308, 164), (322, 170), (336, 160), (344, 176), (322, 196)], 6)); form(p, h, (170, 26, 40), 6, 4); glow(p, h, (230, 40, 40), 7, .6); [p.line(322, 176, *e, 1.4, (120, 20, 34)) for e in ((292, 146), (358, 150), (300, 214), (352, 212))]; p.c[~q] = keep[~q]; bolts(p, [(cx + a, b) for a in (-49.5, 49.5) for b in (137, 180, 223)], 2.6, (110, 80, 40)); [drip(p, x, 222, 14 + x % 7, (90, 12, 18), x) for x in (290, 314, 350)]
    # the key in his back
    form(p, p.R(cx + 112, 116, 30, 8), (190, 150, 70), 3, 2) if 0 else None
    # face: half beast, half clock
    hm = blob(p, [(262, 80), (272, 32), (320, 10), (368, 32), (378, 80), (356, 122), (320, 134), (284, 122)], (84, 96, 120), 18, 7, rough=.2); ring = p.O(cx, 72, 66, 70) & ~p.O(cx, 80, 47, 50); form(p, ring, fur, 7, 5); shag(ring, fur, 15, 420, 9); maw(p, 280, 360, lambda u: 94 + 8 * u * u, lambda u: 126 - 20 * u * u, 9, (17, 13), (30, 8, 8), (206, 196, 160), 4, (200, 80, 20)); p.oval(320, 82, 9, 6, (30, 34, 48))
    eye(p, 298, 62, 11, (255, 90, 60), (40, 0, 0)); form(p, p.O(344, 62, 18, 18), (190, 146, 66), 4, 3); p.oval(344, 62, 14, 14, (236, 230, 206)); [p.oval(344 + 11 * np.cos(a), 62 + 11 * np.sin(a), .9, .9, (40, 30, 30)) for a in np.arange(12) * np.pi / 6]; p.line(344, 62, 344, 51, 1., (20, 14, 20)); p.line(344, 62, 343, 54.6, 1.6, (20, 14, 20)); glow(p, p.O(344, 62, 14, 14), (255, 230, 160), 7, .4); limb(p, [(280, 40), (298, 45), (312, 55)], 4.4, 2.4, (70, 80, 104), 5, .2)
    for s in (-1, 1): limb(p, [(cx + s * 52, 36), (cx + s * 84, 22), (cx + s * 88, -10)], 10, 3, (150, 140, 120), 30 + s, .3)
    snowfall(p, 60, 4, 1.5); return vignette(p, .55)
def king():
    p = Pic(W, H); night(p, 240, (2, 6, 20), (22, 44, 86), 4); p.a[:] = 1; cx = 320
    # the back of the clock, the moon behind it
    d = np.hypot(p.x - cx, p.y - 104); m = d < 150; p.put(m, V(110, 156, 196), 1.15 - .5 * d / 150 + .06 * noise(W, H, 20, 3)); glow(p, m, (60, 120, 200), 30, .5); form(p, (d < 156) & (d > 142), (52, 66, 96), 6, 3)
    for i in range(12): a = i * np.pi / 6; x, y = cx + 126 * np.sin(a), 104 - 126 * np.cos(a); p.line(cx + 114 * np.sin(a), 104 - 114 * np.cos(a), cx + 138 * np.sin(a), 104 - 138 * np.cos(a), 3.6 if i % 3 == 0 else 2, (20, 28, 50))
    [p.line(x, 0, x, 272, 5, (30, 42, 66)) for x in (60, 580)]; p.rect(0, 246, 640, 26, (60, 90, 134), 1.2 - .02 * (p.y - 246))
    # the guests
    for i, (x, w, h) in enumerate(((26, 60, 150), (96, 56, 130), (160, 50, 108), (480, 50, 108), (546, 56, 132), (616, 60, 152))):
        q = pmask(p, [(x - w / 2, 262), (x - w * .46, 262 - h), (x - w * .1, 248 - h), (x + w * .4, 258 - h), (x + w / 2, 262)]); form(p, q, (84, 130, 176), 8, i, rough=.1); who = p.O(x, 262 - h * .72, w * .17, w * .2) | pmask(p, [(x - w * .28, 262), (x - w * .26, 262 - h * .52), (x, 262 - h * .58), (x + w * .26, 262 - h * .52), (x + w * .28, 262)]) | pmask(p, [(x - w * .3, 262 - h * .5), (x - w * .22, 262 - h * .5), (x - w * .12, 262 - h * .86), (x - w * .2, 262 - h * .86)]); mix(p, blur(who.astype(float), 2) * .8, (26, 34, 62)); [p.oval(x + s * w * .07, 262 - h * .73, 1.8, 2.2, (214, 236, 250)) for s in (-1, 1)]; p.oval(x, 262 - h * .64, 2.6, 4, (10, 12, 28)); p.line(x - w * .3, 262 - h * .9, x - w * .36, 262 - h * .2, 1, (220, 240, 252))
    # the throne
    for i, (x, h) in enumerate(((210, 120), (232, 190), (256, 224), (384, 224), (408, 190), (430, 120))): form(p, pmask(p, [(x - 14, 264), (x - 9, 262 - h * .8), (x + (cx - x) * .06, 262 - h * 1.12), (x + 10, 262 - h * .75), (x + 14, 264)]), (120, 172, 214), 6, i, rough=.1); p.line(x - 8, 262 - h * .76, x - 11, 250, .9, (230, 246, 255))
    robe = (30, 34, 74); blob(p, [(250, 132), (320, 108), (390, 132), (424, 206), (444, 272), (196, 272), (216, 206)], robe, 20, 3, rough=.18); [limb(p, [(cx - 50 + i * 14, 176), (cx - 70 + i * 20, 222), (cx - 90 + i * 26, 270)], 5, 6, (22, 24, 56), i, .2) for i in range(8)]
    for s in (-1, 1): [form(p, p.O(cx + s * (18 + k * 13), 122 + k * 7.5, 11, 9), (206, 216, 230), 5, k + 3, rough=.3) for k in range(6)]
    # ribs, and the clock he keeps where the rest was
    q = p.O(cx, 176, 36, 42); p.put(q, V(8, 10, 28)); [limb(p, [(cx + s * 4, 150 + k * 12), (cx + s * 26, 146 + k * 12), (cx + s * 33, 162 + k * 12)], 3, 2, (184, 204, 218), k * 3 + s, .15) for k in range(5) for s in (-1, 1)]; cl = p.O(cx, 176, 17, 17); form(p, p.O(cx, 176, 20, 20), (170, 140, 70), 4, 3); p.put(cl, V(226, 236, 236)); glow(p, cl, (90, 170, 255), 8, .5); p.line(cx, 176, cx, 162, 1., (16, 20, 40)); p.line(cx, 176, cx - 1.6, 166, 1.8, (16, 20, 40)); [p.oval(cx + 14 * np.cos(a), 176 + 14 * np.sin(a), .8, .8, (16, 20, 40)) for a in np.arange(12) * np.pi / 6]
    skin = (130, 162, 186)
    limb(p, [(258, 138), (190, 150), (158, 116), (150, 90)], 15, 8, robe, 5, .2); hand(p, 150, 92, -1, 40, 8, skin, 60); limb(p, [(382, 138), (446, 164), (480, 130), (486, 104)], 15, 8, robe, 6, .2)
    # the minute hand
    limb(p, [(452, 214), (492, 96), (518, 20)], 4, 4, (54, 60, 84), 7, .02); form(p, pmask(p, [(520, -30), (546, 34), (522, 44), (494, 26)]), (150, 160, 186), 5, 4); form(p, p.O(499, 76, 11, 11) & ~p.O(499, 76, 6, 6), (150, 160, 186), 3, 5); [limb(p, [(484, 112 + i * 7), (494, 108 + i * 7), (500, 113 + i * 7)], 3.6, 2.6, skin, 80 + i, .15) for i in range(4)]; p.poly([(528, 0), (546, 34), (534, 39)], (130, 20, 30)); drip(p, 538, 38, 14, (130, 20, 30), 4)
    # his face
    blob(p, [(272, 74), (280, 36), (320, 22), (360, 36), (368, 74), (356, 106), (320, 136), (284, 106)], skin, 16, 8, rough=.15); [p.put(blur(p.O(cx + s * 20, 70, 13, 13).astype(float), 3) > .5, V(24, 34, 60)) for s in (-1, 1)]; [eye(p, cx + s * 20, 70, 8, (150, 230, 255), (240, 255, 255), False, k=1.3) for s in (-1, 1)]; [brow(p, cx + s * 20, 71, 9, s, (206, 220, 234), 3 + s) for s in (-1, 1)]; p.poly([(316, 78), (324, 78), (328, 94), (312, 94)], (90, 120, 150))
    maw(p, 290, 350, lambda u: 100 + 2 * u * u - 5 * abs(u), lambda u: 113 - 13 * u * u, 11, (8, 7), (12, 10, 34), (230, 240, 244), 4, (40, 90, 200))
    for i in range(15): x = 288 + i * 4.6; a = (i - 7) / 7.; limb(p, [(x, 112 + 10 * (1 - a * a)), (x + a * 5, 134 + 10 * (1 - a * a)), (x + a * 2, 152 + 22 * (1 - a * a))], 3.2, .8, (214, 226, 240), i + 30, .2)
    for i in range(7): x = cx - 45 + i * 15; h = 30 + (i % 2) * 18 - abs(i - 3) * 2; form(p, pmask(p, [(x - 8, 44 + abs(i - 3) * 1.6), (x + 8, 44 + abs(i - 3) * 1.6), (x + 1, 40 - h)]), (150, 206, 240), 4, i, rough=.1); i % 2 or skull(p, x, 40 + abs(i - 3) * 1.4, 4.4)
    snowfall(p, 130, 12, 1.9); fog(p, 210, 290, 6, .5, (120, 160, 210)); return vignette(p, .6)
PICS = [rime, hound, golem, freeze, archivist, serpent, yeti, king]
