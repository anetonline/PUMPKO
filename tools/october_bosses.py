"""PUMPKO -- October's bosses, stages 2 to 8 (Rancid Root is in october_art.py).
640 x 272, like his."""
from october_art import *
W, H = 640, 272
def form(p, m, col, r=10, seed=0, rough=.14, grain=3, amb=.42, light=(-.5, -.75), gain=5.):
    """a mask made solid: lit from the upper left, dark where it turns away"""
    h = np.sqrt(np.clip(blur(m.astype(float), r) * 2 - 1, 0, 1)) * r; gy, gx = np.gradient(h, 1 / S); f = amb + .5 + gain * .1 * (gx * -light[0] + gy * -light[1]) * -1 * -1
    e = blur(m.astype(float), r * .4); f = f * np.clip(.35 + .65 * (e * 2 - 1), .3, 1); return p.put(m, V(*col), np.clip(f * (1 + rough * noise(p.w, p.h, grain, seed)), .08, 1.9))
def blob(p, pts, col, r=10, seed=0, **k): m = pmask(p, curve(pts + [pts[0]], 8)); form(p, m, col, r, seed, **k); return m
def lamp(p, x, y, r, col, k=1.): m = p.O(x, y, r, r); glow(p, m, col, r * 2.2, .8 * k); glow(p, m, col, r * .7, .6 * k); p.put(m, V(*col) * .4 + V(255, 255, 255) * .6); return m
def bolts(p, pts, r=1.6, col=(120, 110, 100)):
    for x, y in pts: p.oval(x, y, r, r, col); p.oval(x - r * .3, y - r * .3, r * .4, r * .4, (220, 214, 200))
def drip(p, x, y, L, col, seed=0): limb(p, [(x, y), (x + .6, y + L * .5), (x, y + L)], 2.4, 1.1, col, seed, .2); p.oval(x, y + L, 2, 2.8, col)
def tooth(p, x, y, w, h, col=(214, 200, 150)): p.poly([(x - w, y), (x + w, y), (x + w * .2, y + h)], col); p.poly([(x + w * .25, y), (x + w, y), (x + w * .2, y + h)], tuple(c * .62 for c in col))
def crow(p, x, y, s=1., d=1):
    p.oval(x, y, 7 * s, 4.6 * s, (16, 16, 24)); p.oval(x + d * 6 * s, y - 4 * s, 3.6 * s, 3.4 * s, (18, 18, 28)); p.poly([(x + d * 9 * s, y - 5 * s), (x + d * 15 * s, y - 3 * s), (x + d * 9 * s, y - 2.4 * s)], (92, 80, 50)); p.poly([(x - d * 5 * s, y - 2 * s), (x - d * 15 * s, y + 5 * s), (x - d * 4 * s, y + 3 * s)], (12, 12, 18))
    p.line(x, y + 4 * s, x, y + 8 * s, .6 * s, (70, 60, 40)); m = p.O(x + d * 7 * s, y - 5 * s, 1.1 * s, 1.1 * s); p.put(m, V(255, 60, 30)); glow(p, m, (255, 40, 20), 1.6 * s, .8)

def harvester():
    """something between a pickup, a combine and a mouth"""
    p = Pic(W, H); night(p, 170, (5, 6, 16), (54, 22, 30), 3); R = np.random.default_rng(5)
    for i in range(26): x = i * 26 - 6; h = 30 + R.random() * 34; dead_tree(p, x, 176, h, 100 + i, (14, 10, 16)) if i % 5 == 0 and not 180 < x < 460 else p.poly([(x, 176), (x + 3, 176 - h * .5), (x + 7, 176)], (16, 14, 14))
    ground(p, 170, 6, (22, 20, 16), (40, 30, 20)); road = pmask(p, [(236, 170), (404, 170), (700, 272), (-60, 272)]); p.put(road, V(30, 28, 32), 1 + .25 * noise(W, H, 3, 7) - .3 * noise(W, H, 40, 8))
    for a, b in ((180, 196), (206, 232), (246, 272)): p.poly([(320 - (a - 160) * .06, a), (320 + (a - 160) * .06, a), (320 + (b - 160) * .06, b), (320 - (b - 160) * .06, b)], (150, 128, 40))
    fog(p, 120, 210, 9, .5, (92, 60, 60)); rust = (112, 44, 26); cx = 320
    # the cab, and who isn't in it
    blob(p, [(226, 96), (240, 34), (272, 16), (368, 16), (400, 34), (414, 96), (400, 112), (240, 112)], rust, 12, 1, rough=.3); w = pmask(p, curve([(246, 88), (256, 42), (284, 28), (356, 28), (384, 42), (394, 88), (246, 88)], 6)); p.put(w, V(18, 26, 30), 1.4 - .010 * p.y); 
    for sx, a in ((-1, .9), (1, 1.1)): limb(p, [(cx + sx * 30, 90), (cx + sx * 34, 70), (cx + sx * 26, 58)], 5, 3, (70, 80, 78), 3 + sx, .2); [p.line(cx + sx * 26, 60, cx + sx * (18 + k * 6), 46 + abs(k - 1) * 3, 1.5, (92, 104, 100)) for k in range(3)]      # hands on the inside of the glass
    q = p.O(cx + 4, 74, 28, 15); p.put(q & w, V(12, 14, 14)); 
    for a in ((258, 40, 300, 78), (300, 78, 288, 92), (300, 78, 340, 70), (300, 78, 316, 34), (300, 78, 262, 82)): p.line(*a, .5, (150, 170, 170))
    p.rect(300, 6, 40, 8, (60, 30, 20)); [lamp(p, 306 + i * 9.4, 10, 2.6, (255, 120, 30), .5) for i in range(4)]
    # hood and fenders
    blob(p, [(160, 188), (166, 128), (196, 104), (320, 94), (444, 104), (474, 128), (480, 188), (440, 206), (200, 206)], rust, 18, 2, rough=.34, grain=5); f = smooth(.15, .7, noise(W, H, 16, 12)); body = p.R(160, 94, 320, 112) & (p.c[..., 0] > 40) & (p.c[..., 0] > p.c[..., 2] * 2.6); p.c[body] *= (1 - .45 * f)[body][:, None]; p.line(320, 98, 320, 126, 1.2, (50, 18, 12)); [p.line(320 + s * 60, 102, 320 + s * 48, 128, 1., (50, 18, 12)) for s in (-1, 1)]
    # the grille is a mouth
    mo = pmask(p, curve([(214, 146), (250, 136), (320, 142), (390, 136), (426, 146), (418, 186), (370, 204), (320, 208), (270, 204), (222, 186), (214, 146)], 8)); p.put(mo, V(20, 4, 4)); g = blur(mo.astype(float), 8); p.c[mo] += (V(120, 20, 6) * (g[..., None] ** 3) * .7)[mo]; keep = p.c.copy()
    for i in range(13): x = 224 + i * 16; tooth(p, x, 138 + 4 * np.sin(i * 2.), 7.6, 22 + R.random() * 16, (176, 176, 176)); tooth(p, x + 8, 206 - abs(x + 8 - 320) * .16, 7, -(16 + R.random() * 18), (150, 148, 150))
    p.c[~mo] = keep[~mo]; limb(p, [(222, 144), (260, 133), (320, 139), (380, 133), (418, 144)], 4.4, 4.4, (150, 146, 150), 8, .1); limb(p, [(300, 190), (322, 214), (306, 236), (330, 246)], 9, 4, (150, 36, 48), 9, .15)
    # his eyes
    for sx, r in ((-1, 27), (1, 24)):
        x, y = cx + sx * 126, 146; form(p, p.O(x, y, r + 7, r + 7), (120, 116, 118), 7, 4); p.oval(x, y, r, r, (60, 40, 20)); m = p.O(x, y, r - 3, r - 3); p.put(m, V(255, 240, 170), 1.15 - .4 * np.hypot(p.x - x, p.y - y) / r); [p.line(x + k * 7, y - r + 4, x + k * 7, y + r - 4, .5, (220, 180, 90)) for k in (-2, -1, 1, 2)]; p.put(p.O(x - sx * 3, y + 2, 3.6, 13), V(60, 8, 0)); glow(p, m, (255, 210, 110), 24, .75); glow(p, m, (255, 190, 80), 7, .4)
        p.poly([(x - r - 6, y - r - (6 if sx > 0 else -8)), (x + r + 6, y - r - (6 if sx < 0 else -8)), (x + r + 4, y - r + (3 if sx < 0 else 17)), (x - r - 4, y - r + (3 if sx > 0 else 17))], (70, 26, 16))      # lids of rust: angry
    # beams, blades, belts
    for sx in (-1, 1): b = pmask(p, [(cx + sx * 126, 130), (cx + sx * 126, 162), (cx + sx * 330, 262), (cx + sx * 330, 96)]); p.c += (blur(b.astype(float), 9) * smooth(330, 126, np.abs(p.x - cx)) * .34)[..., None] * V(255, 210, 120)
    form(p, p.R(96, 214, 448, 14), (96, 40, 26), 6, 6, rough=.3); 
    for i in range(16): x = 104 + i * 28.6; a = (i % 3 - 1) * 5; p.poly([(x - 6, 226), (x + 8, 226), (x + 18 + a, 258), (x + 4 + a, 252)], (168, 164, 166)); p.poly([(x + 1, 226), (x + 8, 226), (x + 18 + a, 258)], (96, 90, 94)); (i % 3 == 1) and p.poly([(x + 6 + a, 244), (x + 13 + a, 243), (x + 18 + a, 258), (x + 5 + a, 252)], (130, 14, 14))
    bolts(p, [(110 + i * 32, 220) for i in range(14)], 1.8); 
    for sx, s in ((-1, 31), (1, 32)): limb(p, [(cx + sx * 88, 84), (cx + sx * 160, 54), (cx + sx * 214, 92), (cx + sx * 250, 70)], 4.6, 3.4, (72, 72, 82), s, .06); x = cx + sx * 252; p.rect(x - 7, 60, 14, 16, (170, 168, 172)); p.rect(x - 3, 64, 6, 6, (170, 20, 20))
    for x in (238, 266, 350, 402): drip(p, x, 200, 14 + x % 11, (120, 10, 12), x)
    return vignette(p, .6)

def wraith():
    p = Pic(W, H); p.a[:] = 1; p.c[:] = V(34, 30, 30) * (1 + .16 * noise(W, H, 5, 1) + .2 * noise(W, H, 60, 2))[..., None]
    for y in range(8, 190, 9):                          # the pegboard
        for x in range(8, 640, 9): p.put(p.R(x, y, 1.6, 1.6), V(16, 13, 13))
    R = np.random.default_rng(3); steel = (112, 114, 122)
    def wrench(x, y, L, a, w=5, col=steel, seed=0):
        dx, dy = np.cos(a), np.sin(a); X, Y = x + dx * L, y + dy * L; limb(p, [(x, y), (x + dx * L / 2, y + dy * L / 2), (X, Y)], w * .62, w * .7, col, seed, .05)
        for ex, ey, r, o in ((x, y, w * 1.5, a + np.pi), (X, Y, w * 2.1, a)): m = p.O(ex, ey, r, r) & ~p.O(ex + np.cos(o) * r * .75, ey + np.sin(o) * r * .75, r * .62, r * .62); form(p, m, col, r * .8, seed)
    for x, y, L, a in ((60, 40, 54, 1.57), (88, 38, 70, 1.57), (118, 42, 44, 1.6), (560, 36, 66, 1.57), (592, 40, 48, 1.55)): p.c *= (1 - .5 * blur(p.R(x - 4, y, 14, L).astype(float), 5))[..., None]; wrench(x, y, L, a, 4.4, (84, 84, 92), int(x))
    p.line(150, 36, 150, 60, 1.6, (90, 90, 96)); limb(p, [(150, 58), (152, 76), (148, 92)], 8, 7, (128, 104, 84), 9, .15); [limb(p, [(146 + k * 4, 90), (142 + k * 5, 106), (144 + k * 5, 118)], 2.6, 1.4, (128, 104, 84), 20 + k, .2) for k in range(4)]; p.oval(150, 57, 8, 3, (110, 16, 16)); drip(p, 146, 118, 12, (110, 12, 12), 5)      # somebody's hand, between the pliers
    p.line(516, 34, 516, 52, 1.4, (90, 90, 96)); face(p, 516, 72, 15, 31, (190, 190, 170), .3)
    m = p.R(24, 196, 592, 12); form(p, m, (92, 58, 34), 5, 4, rough=.3); p.rect(0, 208, 640, 64, (20, 16, 16)); [p.rect(30 + i * 118, 214, 104, 40, (74, 20, 18), 1.1 - .012 * (p.y - 200)) for i in range(5)]; [p.rect(66 + i * 118, 228, 32, 4, (150, 146, 140)) for i in range(5)]
    for x, y, a in ((40, 180, 22), (600, 184, 18)): form(p, p.R(x - 14, y - a, 28, 34), (60, 66, 60), 6, 3); p.rect(x - 14, y - 6, 28, 5, (120, 92, 30))
    # the lamp that swings
    p.line(320, 0, 336, 26, 1, (30, 26, 26)); p.poly([(316, 40), (326, 24), (346, 24), (356, 40)], (52, 74, 58)); lamp(p, 336, 42, 8, (255, 214, 140), 1.2); b = pmask(p, [(320, 40), (352, 40), (540, 272), (130, 272)]); p.c *= (.62 + .95 * blur(b.astype(float), 26) * smooth(300, 20, p.y))[..., None]
    # him: overalls with nobody's legs in them
    cx = 322; blue = (54, 70, 104)
    for i in range(7): limb(p, [(cx - 42 + i * 14, 214), (cx - 50 + i * 17, 240), (cx - 40 + i * 12 + (i % 2) * 12, 268)], 9, 1.5, (44, 56, 82), 40 + i, .4)
    blob(p, [(262, 128), (290, 112), (356, 112), (386, 128), (384, 180), (392, 226), (322, 240), (254, 226), (262, 180)], blue, 16, 5, rough=.2); st = smooth(.2, .6, noise(W, H, 14, 44)); m = p.R(254, 112, 140, 130) & (p.c[..., 2] > p.c[..., 0] * 1.15); p.c[m] *= (1 - .6 * st)[m][:, None]
    form(p, pmask(p, [(292, 134), (354, 134), (360, 184), (286, 184)]), (64, 82, 122), 5, 6); p.rect(302, 146, 42, 16, (190, 180, 160)); [p.line(306 + k * 7, 158 - (k * 5) % 7, 309 + k * 7, 150 + (k * 3) % 6, .8, (130, 20, 20)) for k in range(5)]; [p.line(cx + s * 30, 134, cx + s * 40, 110, 5, (44, 58, 90)) for s in (-1, 1)]; bolts(p, [(294, 138), (352, 138)], 3, (170, 150, 70))
    skin = (134, 140, 120)
    limb(p, [(272, 128), (214, 118), (186, 74), (196, 34)], 12, 7, skin, 51, .3); limb(p, [(374, 130), (430, 150), (462, 126), (486, 146)], 12, 7, skin, 52, .3); [limb(p, [(486, 146), (504, 138 + k * 9), (522, 146 + k * 9), (520, 160 + k * 8)], 4.4, 1.2, skin, 60 + k, .3) for k in range(4)]
    wrench(118, 44, 168, -.22, 11, (136, 136, 144), 77); [limb(p, [(188 + k * 6, 34), (186 + k * 6, 22), (194 + k * 6, 16)], 4, 2.4, skin, 70 + k, .2) for k in range(4)]; m = p.O(120, 44, 24, 20) & (p.c.sum(-1) > 200) & (p.x < 124); p.put(m, V(140, 18, 18), .6 + .5 * noise(W, H, 4, 9)); drip(p, 110, 56, 20, (130, 12, 12), 6)
    # the head: a skull that kept its skin out of spite
    limb(p, [(322, 118), (320, 104), (320, 92)], 13, 11, skin, 5, .2); hm = blob(p, [(276, 56), (290, 26), (322, 14), (354, 26), (366, 56), (356, 82), (344, 104), (322, 112), (300, 104), (286, 82)], skin, 14, 7, rough=.22); 
    for sx in (-1, 1): p.c *= (1 - .7 * blur(p.O(cx + sx * 36, 82, 7, 14).astype(float), 3))[..., None]
    blob(p, [(270, 38), (286, 16), (322, 6), (358, 16), (376, 38), (340, 32), (304, 32)], (60, 34, 30), 7, 8, rough=.3); p.poly([(262, 42), (300, 31), (344, 31), (330, 40)], (44, 24, 22))        # a greasy cap
    hot = np.zeros(p.a.shape, bool)
    for sx, r in ((-1, 17), (1, 14)): x = cx + sx * 21; form(p, p.O(x, 59, r + 3, r + 3), (104, 86, 60), 4, 3); p.oval(x, 59, r, r, (14, 10, 10)); q = p.O(x + 2, 60, r * .3, r * .3); p.put(q, V(255, 210, 150)); hot |= q; p.line(x - r * .5, 59 - r * .5, x + r * .3, 59 - r * .8, .9, (120, 120, 130))
    p.line(cx - 6, 58, cx + 7, 58, 2, (104, 86, 60)); glow(p, hot, (255, 90, 20), 8, 1.1); glow(p, hot, (255, 110, 30), 3, .6); p.poly([(318, 74), (326, 74), (322, 82)], (20, 14, 12))
    mo = pmask(p, curve([(296, 88), (322, 84), (350, 86), (346, 100), (322, 108), (302, 102), (296, 88)], 6)); p.put(mo, V(20, 6, 6)); keep = p.c.copy(); [p.rect(297 + i * 6, 84 + (i % 3), 4.6, 9 + (i * 5) % 4, (170, 150, 90), 1.1 - .03 * (i % 4)) for i in range(9)]; [p.rect(299 + i * 6, 99 - (i * 3) % 4, 4.4, 10, (150, 130, 76)) for i in range(8) if i != 3]; p.c[~mo] = keep[~mo]
    for x, y, a in ((276, 150, 2.6), (372, 168, .4)): wrench(x, y, 34, a, 3, (130, 130, 140), 8); p.oval(x, y, 5, 5, (120, 14, 14))
    fog(p, 200, 330, 7, .5, (60, 70, 84)); return vignette(p, .7)

def mauler():
    p = Pic(W, H); night(p, 200, (16, 8, 20), (112, 44, 20), 9, (500, 60, 40)); R = np.random.default_rng(8)
    def stalk(x, y, h, seed, col):
        r = np.random.default_rng(seed); limb(p, [(x, y), (x + r.random() * 8 - 4, y - h / 2), (x + r.random() * 14 - 7, y - h)], 3, 1.4, col, seed, .1)
        for k in range(6): b = y - h * (.2 + .13 * k); s = -1 if k % 2 else 1; L = 20 + r.random() * 18; limb(p, [(x, b), (x + s * L * .5, b - 12), (x + s * L, b - 2 + r.random() * 12)], 3, .5, tuple(c * (.8 + .4 * r.random()) for c in col), seed + k, .1)
    for i in range(34): stalk(i * 20 - 6 + R.random() * 8, 222, 100 + R.random() * 44, 200 + i, (40, 38, 22))
    fog(p, 100, 220, 5, .55, (130, 62, 30)); ground(p, 226, 6, (30, 22, 14), (56, 40, 20))
    cx = 318; husk = (112, 116, 48); dry = (150, 124, 62)
    for sx, s in ((-1, 41), (1, 42)):                   # arms of twisted stalks, scythes for hands
        for k in range(3): limb(p, [(cx + sx * 46, 176 + k * 6), (cx + sx * 120, 170 - k * 8), (cx + sx * 176, 118 + k * 8), (cx + sx * 206, 96 + k * 3)], 8, 5, (96, 92, 42), s + k * 7, .4)
        x0, y0 = cx + sx * 206, 96; bl = curve([(x0, y0 - 6), (x0 + sx * 40, y0 - 62), (x0 - sx * 10, y0 - 84), (x0 - sx * 64, y0 - 66)], 10); b2 = curve([(x0 - sx * 64, y0 - 66), (x0 - sx * 12, y0 - 72), (x0 + sx * 20, y0 - 54), (x0 - sx * 8, y0 + 4)], 10); form(p, pmask(p, bl + b2), (164, 166, 172), 4, s, rough=.2); m = pmask(p, bl + b2) & (np.abs(p.x - (x0 - sx * 52)) < 26); p.put(m, V(140, 20, 16), .7 + .5 * noise(W, H, 5, 3)); drip(p, x0 - sx * 46, y0 - 70, 15, (140, 14, 12), s)
    for i in range(9): a = -1.25 + i * .31; limb(p, [(cx + np.sin(a) * 20, 220), (cx + np.sin(a) * 60, 236), (cx + np.sin(a) * 120, 262)], 9, 2, (78, 62, 34), 90 + i, .4)
    for i, (a, L) in enumerate(((-1.25, 118), (1.2, 122), (-.95, 142), (.9, 138), (-.62, 120), (.58, 116))):      # the husk, torn open
        bx, by = cx, 226; tx, ty = cx + np.sin(a) * L, 226 - np.cos(a) * L * 1.12; n = V(np.cos(a), np.sin(a)) * 27; mid = V((bx + tx) / 2, (by + ty) / 2); m = pmask(p, curve([(bx - n[0] * .7, by - n[1] * .7), tuple(mid - n * 1.1), (tx + np.sin(a) * 16, ty + 12), tuple(mid + n * 1.1), (bx + n[0] * .7, by + n[1] * .7)], 8)); form(p, m, husk if i > 1 else dry, 9, 60 + i, rough=.12); q = np.sin(((p.x - bx) * np.cos(a) + (p.y - by) * np.sin(a)) * 1.3) > .75; p.c[m & q] *= .74
    cob = pmask(p, curve([(262, 214), (252, 150), (258, 88), (284, 34), (318, 12), (352, 34), (378, 88), (384, 150), (374, 214), (318, 232), (262, 214)], 8)); p.put(cob, V(60, 34, 8)); u = np.arcsin(np.clip((p.x - cx) / 68, -1, 1)) * 5.4; keep = p.c.copy()
    v = p.y / 11.; ku = np.abs((u + .5 * (np.floor(v) % 2)) % 1 - .5); kv = np.abs(v % 1 - .5); kern = np.hypot(ku * 1.15, kv) < .5; cell = np.floor(u + .5 * (np.floor(v) % 2)) * 7.1 + np.floor(v) * 13.7; hh = np.abs(np.sin(cell * 12.9898) * 43758.5) % 1; col = V(232, 172, 46) * (1 - (hh > .86)[..., None]) + V(98, 40, 24) * (hh > .86)[..., None]; col = col * (.82 + .36 * (hh * 7 % 1))[..., None]; f = (1.35 - 1.5 * np.hypot(ku - .1, kv + .06)) * np.clip(1.15 - .85 * np.abs((p.x - cx + 14) / 72) ** 2, .2, 1.2); p.c[cob & kern] = (col * f[..., None])[cob & kern]
    hot = np.zeros(p.a.shape, bool)
    for sx, k in ((-1, 1.1), (1, .92)):
        e = pmask(p, curve([(cx + sx * 9, 98), (cx + sx * 26 * k, 74), (cx + sx * 54 * k, 60), (cx + sx * 52 * k, 86), (cx + sx * 30, 102), (cx + sx * 9, 98)], 8)); p.put(e, V(16, 6, 4)); q = p.O(cx + sx * 33 * k, 84, 7, 7.5); p.put(q, V(255, 90, 30)); p.oval(cx + sx * 33 * k, 84, 1.8, 6, (30, 0, 0)); hot |= q
    mo = pmask(p, curve([(262, 128), (290, 120), (318, 128), (348, 118), (378, 126), (370, 172), (342, 200), (316, 206), (288, 198), (268, 168), (262, 128)], 8)); p.put(mo, V(26, 4, 6)); keep = p.c.copy()
    for k in range(2):                                  # two rows of teeth.  Kernels, once
        for i in range(12): x = 262 + i * 10.6 + k * 5; tooth(p, x, 118 + k * 9 + 4 * np.sin(i), 5.4, 18 + R.random() * 12 - k * 3, (236, 206, 130) if not k else (190, 150, 80)); tooth(p, x, 210 - k * 9 - abs(x - 318) * .3, 5.2, -(15 + R.random() * 13 - k * 3), (222, 188, 110) if not k else (176, 136, 70))
    p.c[~mo] = keep[~mo]; p.oval(318, 170, 13, 8, (60, 10, 14)); p.put(p.O(318, 170, 5, 3), V(210, 200, 170)); glow(p, hot, (255, 60, 10), 9, 1.); glow(p, hot, (255, 80, 20), 3, .5)
    for i in range(13): x = 318 + (i - 6) * 3; limb(p, [(x, 22), (x + (i - 6) * 4, 0 + abs(i - 6) * 2), (x + (i - 6) * 9, 14 + abs(i - 6) * 5)], 1.8, .7, (120, 60, 30), 300 + i, .3)      # silk
    for i in range(15): stalk(i * 48 - 14, 290, 74 + R.random() * 20, 400 + i, (28, 26, 14)) if not 190 < i * 48 < 440 else None
    crow(p, 92, 128, 1.2); crow(p, 566, 142, 1.1, -1); return vignette(p, .6)

def gourd():
    p = Pic(W, H); p.a[:] = 1; b = np.floor(p.y / 22); mort = (p.y % 22 < 1.6) | ((p.x + 19 * (b % 2)) % 46 < 1.6); hh = np.abs(np.sin((np.floor((p.x + 19 * (b % 2)) / 46) * 7.7 + b * 31.1) * 12.98) * 43758.5) % 1; p.c[:] = V(48, 52, 62) * ((.75 + .4 * hh) * (1 + .22 * noise(W, H, 4, 1)))[..., None]; p.c[mort] = V(18, 18, 24); p.c *= smooth(-40, 150, p.y)[..., None]
    p.put(p.y > 214, V(40, 38, 42), (.6 + (p.y - 214) / 70) * (1 + .25 * noise(W, H, 6, 2))); R = np.random.default_rng(4); bone = (206, 194, 158)
    for x, open_ in ((60, 0), (150, 1), (490, 1), (580, 0)):          # the wall is full of boxes, and some of them aren't shut
        m = pmask(p, [(x - 22, 40), (x + 22, 40), (x + 36, 84), (x + 22, 204), (x - 22, 204), (x - 36, 84)]); form(p, m, (74, 46, 30), 6, x, rough=.3); 
        if open_: q = pmask(p, [(x - 17, 47), (x + 17, 47), (x + 29, 85), (x + 17, 197), (x - 17, 197), (x - 29, 85)]); p.put(q, V(10, 7, 8)); s = -1 if x < 320 else 1; m2 = np.zeros_like(q); [m2.__ior__(p.O(x + d, 82, 2.2, 2.2)) for d in (-6, 6)]; p.put(m2, V(255, 220, 120)); glow(p, m2, (255, 150, 40), 4, .9); [limb(p, [(x - s * 24, 112 + k * 7), (x - s * 34, 110 + k * 7), (x - s * 38, 118 + k * 7)], 3, 1.6, bone, x + k, .2) for k in range(4)]
        else: p.rect(x - 2, 66, 4, 40, (130, 110, 60)); p.rect(x - 12, 78, 24, 4, (130, 110, 60))
    for x in (106, 536): form(p, p.R(x - 4, 100, 8, 36), (190, 180, 150), 3, 3); f = p.O(x, 91, 4, 10); glow(p, f, (90, 255, 170), 22, .9); p.put(f, V(200, 255, 220))
    fog(p, 170, 280, 8, .6, (50, 90, 84)); cx = 320
    # a spine, a rib cage, and what's glowing in it
    for i in range(9): y = 112 + i * 14; form(p, p.R(cx - 9, y, 18, 11) | p.O(cx - 11, y + 5, 7, 4) | p.O(cx + 11, y + 5, 7, 4), bone, 4, i)
    blob(p, [(262, 236), (276, 216), (320, 226), (364, 216), (378, 236), (356, 258), (320, 248), (284, 258)], bone, 8, 9); head(p, cx, 176, 33, 1, 1.1, 1.3, 14)
    for i in range(6):
        y = 126 + i * 15; w = 62 - abs(i - 2) * 6
        for sx in (-1, 1): limb(p, [(cx + sx * 8, y), (cx + sx * w, y - 7), (cx + sx * (w + 5), y + 12), (cx + sx * (20 + (i > 3) * 12), y + 22)], 5.6, 3, bone, 20 + i, .15)
    limb(p, [(cx, 128), (cx, 168)], 4.5, 3, bone, 33, .1)
    for sx, s in ((-1, 1), (1, 2)): limb(p, [(cx + sx * 12, 116), (cx + sx * 44, 106), (cx + sx * 74, 116)], 6, 7, bone, s, .15)
    limb(p, [(246, 118), (214, 146), (196, 178)], 7, 6, bone, 3, .2); limb(p, [(196, 178), (170, 146), (176, 104)], 6, 5, bone, 4, .2); limb(p, [(396, 118), (438, 124), (468, 104)], 7, 6, bone, 5, .2); limb(p, [(468, 104), (494, 126), (500, 156)], 6, 5, bone, 6, .2); claw(p, 500, 156, 1, 54, 6, bone, 40)
    limb(p, [(188, 128), (168, 70), (146, 14)], 7, 8, (222, 210, 172), 7, .1); [form(p, p.O(x, y, 10, 9), (222, 210, 172), 6, 5) for x, y in ((138, 14), (152, 7), (182, 132), (196, 126))]; [limb(p, [(166 + k * 3, 104 - k * 5), (182 + k * 2, 98 - k * 5), (184, 106 - k * 5)], 3, 2, bone, 50 + k, .1) for k in range(4)]
    # the head: half skull, half rind
    sk = blob(p, [(262, 62), (270, 26), (300, 6), (340, 6), (370, 26), (378, 62), (364, 86), (356, 104), (320, 112), (284, 104), (276, 86)], bone, 16, 11, rough=.12); rind = sk & (p.x > cx + 6 + 7 * np.sin(p.y / 5.) + 3 * noise(W, H, 6, 5)); u = np.abs(np.cos((p.x - cx) / 11.)); keepf = p.c.mean(-1) / 180; p.c[rind] = (V(210, 92, 18) * (keepf * (.5 + .7 * u))[..., None])[rind]; e = rind & ~(blur(rind.astype(float), 1.6) > .8) & (p.x < cx + 24); p.c[e] = V(60, 24, 8)
    limb(p, [(338, 8), (346, -6), (360, -8)], 7, 4, (84, 92, 34), 3, .3); hot = np.zeros(p.a.shape, bool); p.oval(293, 56, 17, 19, (12, 8, 8)); q = p.O(295, 58, 4, 4); p.put(q, V(190, 255, 220)); hot |= q; glow(p, q, (60, 255, 160), 8, 1.); m = pmask(p, [(330, 60), (342, 44), (368, 34), (364, 58), (346, 68)]); carve(p, m, 1.1, 1.2); glow(p, m, (255, 130, 20), 6, .6); p.poly([(312, 80), (319, 66), (324, 80), (318, 77)], (14, 8, 8))
    for a in ((288, 8, 294, 24), (294, 24, 286, 34), (276, 30, 284, 40)): p.line(*a, .8, (70, 60, 44))
    jaw = pmask(p, curve([(282, 88), (320, 94), (360, 86), (352, 118), (320, 132), (288, 118), (282, 88)], 6)); p.put(jaw, V(16, 6, 6)); keep = p.c.copy()
    for i in range(9): x = 286 + i * 8.6; p.rect(x, 86, 7, 12 + (i * 5) % 4, (222, 206, 156), 1.15 - .05 * ((p.x - x))); (i != 5) and p.rect(x + 1, 114 - (i * 3) % 4 + abs(i - 4) * -1.4, 6.6, 22, (200, 182, 130), 1.1 - .05 * (p.x - x))
    p.c[~jaw] = keep[~jaw]; limb(p, [(280, 90), (288, 122), (320, 134), (352, 122), (362, 88)], 5, 5, bone, 8, .1)
    for i in range(12): x = 30 + i * 54 + R.random() * 16; y = 252 + R.random() * 14; (abs(x - 320) > 70) and (limb(p, [(x, y), (x + 14, y - 3), (x + 26, y + 2)], 2.8, 2.8, bone, i, .1) if i % 3 else (form(p, p.O(x, y - 4, 11, 10), bone, 6, i), p.oval(x - 4, y - 5, 2.6, 3, (16, 10, 10)), p.oval(x + 4, y - 5, 2.6, 3, (16, 10, 10)), p.rect(x - 4, y + 3, 8, 3, (30, 20, 16))))
    return vignette(p, .65)

def judge():
    p = Pic(W, H); p.a[:] = 1; p.c[:] = V(46, 26, 18) * (1 + .2 * noise(W, H, 3, 1) + .15 * np.sin(p.x / 3. + 2 * noise(W, H, 40, 2)))[..., None]; [p.rect(x, 0, 3, 200, (22, 12, 10)) for x in range(20, 640, 60)]; wood = (96, 52, 28)
    for x in (86, 554):                                 # tall windows, a red sky, a pole outside
        m = p.R(x - 34, 34, 68, 122) | p.O(x, 34, 34, 28); p.put(m, V(120, 26, 22), .5 + p.y / 170. + .3 * noise(W, H, 30, 4)); glow(p, m, (140, 30, 20), 16, .4); [p.line(x + d, 8, x + d, 156, 1.4, (18, 10, 10)) for d in (-12, 12)]; [p.line(x - 34, y, x + 34, y, 1.4, (18, 10, 10)) for y in (44, 80, 118)]
        p.line(x + 2, 100, x + 2, 156, 1.6, (18, 8, 8)); p.line(x - 10, 112, x + 14, 112, 1.2, (18, 8, 8)); p.oval(x + 2, 103, 4, 5, (18, 8, 8))
    cx = 320; rope = (166, 136, 82)
    for x, L in ((190, 74), (450, 92)): limb(p, [(x, -4), (x + 1, L / 2), (x, L)], 2.6, 2.6, rope, x, .05); m = p.O(x, L + 20, 15, 20) & ~p.O(x, L + 20, 11, 16); form(p, m, rope, 3, x); form(p, p.R(x - 4, L - 8, 8, 14), rope, 3, x + 1); [p.line(x - 4, L - 6 + k * 3, x + 4, L - 5 + k * 3, .5, (90, 66, 36)) for k in range(4)]
    # robe
    blob(p, [(196, 226), (214, 156), (260, 122), (320, 112), (380, 122), (426, 156), (444, 226), (440, 250), (200, 250)], (38, 32, 44), 22, 3, rough=.12, amb=.55); [limb(p, [(cx + d, 134), (cx + d * 1.6, 180), (cx + d * 2., 240)], 3, 5, (22, 18, 28), 10 + int(d), .1) for d in (-52, -30, 30, 52)]
    for sx in (-1, 1): m = pmask(p, [(cx, 122), (cx + sx * 22, 118), (cx + sx * 16, 168), (cx + sx * 3, 172)]); form(p, m, (206, 198, 178), 4, 5); drip(p, cx + sx * 11, 168, 9, (130, 14, 14), 4 + sx)
    # the head: a sack over something, a wig over the sack
    sack = blob(p, [(268, 64), (284, 26), (320, 14), (356, 26), (372, 64), (364, 100), (342, 124), (320, 128), (298, 124), (276, 100)], (170, 136, 86), 16, 6, rough=.18, grain=2); wv = (np.sin(p.x * 2.6) + np.sin(p.y * 2.6)) * .05; p.c[sack] *= (1 + wv)[sack][:, None]; p.c[sack] *= (1 - .45 * smooth(.2, .7, noise(W, H, 18, 9)))[sack][:, None]
    limb(p, [(276, 118), (320, 130), (364, 118)], 4, 4, rope, 7, .1); hot = np.zeros(p.a.shape, bool)
    e = pmask(p, curve([(280, 74), (294, 58), (312, 74), (298, 84), (280, 74)], 6)); p.put(e, V(12, 6, 4)); q = p.O(297, 72, 4.4, 4.4); p.put(q, V(255, 60, 30)); hot |= q; p.oval(344, 70, 13, 13, (28, 18, 14)); form(p, p.O(344, 70, 11.5, 11.5), (44, 40, 52), 5, 3); bolts(p, [(341, 67), (347, 67), (341, 73), (347, 73)], 1.3, (10, 8, 10)); p.line(341, 67, 347, 73, .7, (190, 170, 120)); p.line(347, 67, 341, 73, .7, (190, 170, 120))
    mo = pmask(p, curve([(278, 96), (300, 104), (322, 100), (346, 106), (366, 94), (348, 116), (320, 118), (294, 114), (278, 96)], 8)); p.put(mo, V(18, 4, 4)); [(p.line(284 + i * 8, 95 + (i % 2) * 3, 286 + i * 8, 119 - abs(i - 4.5) * 2, .9, (40, 24, 16))) for i in range(10)]; glow(p, hot, (255, 40, 10), 8, 1.2)
    for sx in (-1, 1):
        for k in range(6): form(p, p.O(cx + sx * (50 + 3 * np.sin(k * 1.7)), 36 + k * 18, 14, 10), (196, 186, 156), 7, 20 + k, rough=.3, grain=1.5); p.oval(cx + sx * (50 + 3 * np.sin(k * 1.7)), 38 + k * 18, 4, 2.6, (84, 74, 56))
    blob(p, [(262, 40), (276, 10), (320, -4), (364, 10), (378, 40), (346, 26), (320, 30), (294, 26)], (200, 190, 160), 9, 31, rough=.32, grain=1.5); [limb(p, [(290 + i * 7, 26), (288 + i * 7 + (i % 3) * 3, 40 + (i * 7) % 9)], 1.2, .5, (190, 160, 90), 60 + i, .2) for i in range(10)]
    # the gavel is a sledgehammer
    limb(p, [(410, 156), (456, 142), (482, 108)], 19, 13, (38, 32, 44), 41, .2); limb(p, [(470, 158), (500, 60), (512, 22)], 5, 5, wood, 42, .05); a = -.25; hm = pmask(p, [(478, 2), (548, 20), (540, 54), (470, 36)]); form(p, hm, (118, 114, 118), 7, 43, rough=.2); m = pmask(p, [(478, 2), (496, 7), (488, 41), (470, 36)]); p.put(m, V(140, 18, 16), .8 + .4 * noise(W, H, 4, 6)); drip(p, 474, 36, 18, (140, 12, 12), 3); [limb(p, [(480 + k, 104 + k * 6), (492, 98 + k * 6), (498 - k, 104 + k * 6)], 3.6, 1.8, (176, 146, 80), 70 + k, .3) for k in range(4)]
    limb(p, [(230, 160), (186, 176), (160, 206)], 19, 12, (38, 32, 44), 44, .2); claw(p, 160, 200, -1, 46, 6, (176, 146, 80), 45)
    # the bench, and the jury
    form(p, p.R(120, 224, 400, 10), (140, 80, 42), 4, 8, rough=.2); p.rect(130, 234, 380, 38, wood, 1.1 - .02 * (p.y - 234) + .15 * noise(W, H, 3, 9)); [p.rect(146 + i * 72, 240, 60, 26, (64, 34, 20)) for i in range(5)]; p.poly([(258, 224), (270, 214), (326, 214), (332, 224)], (190, 180, 150)); [p.line(274, 217 + k * 2.4, 318, 217 + k * 2.4, .4, (70, 50, 40)) for k in range(3)]
    for i, x in enumerate((26, 70, 112, 528, 572, 616)): y = 240 - (i % 2) * 8; p.poly([(x - 20, 272), (x - 13, y + 8), (x + 13, y + 8), (x + 20, 272)], (26, 20, 26)); head(p, x, y, 17, 1 if i % 3 == 1 else 0, 1.4, .8, 60 + i)
    crow(p, 218, 128, 1.1); crow(p, 402, 112, 1., -1); crow(p, 250, 216, .9); return vignette(p, .65)

def rotking():
    p = Pic(W, H); p.a[:] = 1; p.c[:] = V(26, 34, 18) * (1 + .5 * noise(W, H, 34, 1) + .2 * noise(W, H, 6, 2))[..., None]; R = np.random.default_rng(6); cx = 320
    for i in range(18): x = i * 38 + R.random() * 12; limb(p, [(x, -5), (x + 5, 24), (x - 2, 40 + R.random() * 50)], 5, 1.5, (40, 48, 22), i, .4)
    for x in range(8, 640, 46): form(p, p.O(x, 216 - 14 * np.cos(x / 60.), 32, 24), tuple(V(92, 64, 24) * (.5 + .5 * R.random())), 12, x, rough=.3)
    ground(p, 226, 5, (30, 30, 14), (60, 50, 22)); g = p.O(cx, 110, 190, 130); p.c += (blur(g.astype(float), 40) * .25)[..., None] * V(120, 130, 30)
    # the throne: made of what he had left over
    for sx in (-1, 1):
        limb(p, [(cx + sx * 150, 262), (cx + sx * 160, 140), (cx + sx * 146, 40), (cx + sx * 158, 8)], 13, 5, (150, 138, 104), 11 + sx, .25); [limb(p, [(cx + sx * 152, 60 + k * 30), (cx + sx * 182, 48 + k * 30), (cx + sx * 190, 26 + k * 30)], 6, 1.6, (150, 138, 104), 14 + k + sx, .2) for k in range(4)]
    # belly
    rot = (150, 88, 26); by = 186; bm = blob(p, [(178, 206), (188, 150), (240, 112), (320, 102), (400, 112), (452, 150), (462, 206), (430, 252), (320, 266), (210, 252)], rot, 30, 3, rough=.2, grain=5, amb=.5); rib = np.abs(np.cos(np.arcsin(np.clip((p.x - cx) / 145, -1, 1)) * 5)); p.c[bm] *= (.5 + .55 * rib ** .5)[bm][:, None]; sick = smooth(-.05, .5, noise(W, H, 40, 8) + .4 * noise(W, H, 12, 9)); p.c[bm] = (p.c * (1 - .7 * sick[..., None]) + V(74, 84, 40) * .7 * sick[..., None] * (p.c.mean(-1) / 90)[..., None])[bm]
    for i in range(26): x, y, r = cx + (R.random() - .5) * 230, 130 + R.random() * 110, 2 + R.random() * 5; bm[int(y * S), int(x * S)] and (p.oval(x, y, r + 1.6, r + 1.2, (60, 44, 20)), form(p, p.O(x, y, r, r), (170, 170, 90), r * .8, i))
    gut = pmask(p, curve([(240, 194), (276, 180), (322, 190), (368, 178), (404, 192), (380, 234), (322, 248), (262, 236), (240, 194)], 8)); p.put(gut, V(34, 6, 10)); keep = p.c.copy()
    for i in range(9): limb(p, [(246 + i * 18, 206 + (i % 3) * 9), (262 + i * 18, 214 + ((i + 1) % 3) * 8), (276 + i * 16, 208 + (i % 2) * 14)], 6.5, 5.5, (170, 84, 74), 80 + i, .2)
    for i in range(13): x = 240 + i * 13.6; tooth(p, x, 178 + 6 * np.cos((x - 322) / 26.), 6, 13 + R.random() * 13, (186, 178, 120)); tooth(p, x + 6, 246 - abs(x - 316) * .16, 5.4, -(8 + R.random() * 12), (160, 150, 96))
    p.c[~gut] = keep[~gut]; [drip(p, x, 236, 16 + x % 9, (110, 120, 30), x) for x in (270, 300, 344, 372)]
    for sx, s in ((-1, 21), (1, 22)): limb(p, [(cx + sx * 104, 140), (cx + sx * 172, 148), (cx + sx * 200, 196), (cx + sx * 176, 226)], 23, 13, (128, 86, 34), s, .3); claw(p, cx + sx * 182, 214, sx, 54, 10, (128, 86, 34), s + 5); [drip(p, cx + sx * (150 + k * 20), 166 + k * 14, 16, (100, 110, 34), k + s) for k in range(3)]
    # head
    hot = head(p, cx, 74, 58, 0, 2.1, .0001, 23, .8); hm = p.O(cx, 74, 62, 52); p.c[hot] = V(16, 14, 6); lit = np.zeros_like(hot); [lit.__ior__(p.O(cx + sx * 24, 62, 5.4, 5.4)) for sx in (-1, 1)]; p.put(lit, V(230, 255, 110)); [p.oval(cx + sx * 24, 62, 1.4, 4.6, (20, 26, 0)) for sx in (-1, 1)]; glow(p, lit, (180, 230, 40), 7, 1.); d = smooth(.0, .5, noise(W, H, 16, 12)); q = hm & ~hot & ~lit; g = p.c.mean(-1); p.c[q] = (p.c * .45 + (V(150, 112, 40) * (1 - d[..., None]) + V(96, 104, 48) * d[..., None]) * .55 * (g / 70)[..., None])[q]
    m = p.O(352, 92, 13, 10); p.put(m, V(24, 10, 10)); [limb(p, [(345 + k * 5, 92), (350 + k * 5, 100 + k * 2), (347 + k * 6, 110 + k * 3)], 2.2, 1.4, (226, 216, 176), 90 + k, .1) for k in range(4)]      # maggots
    # crown
    for i in range(7): x = cx - 45 + i * 15; h = 26 + (i % 2) * 14 - abs(i - 3) * 2; m = pmask(p, [(x - 9, 40 + abs(i - 3) * 2.4), (x + 9, 40 + abs(i - 3) * 2.4), (x + 1, 36 - h)]); form(p, m, (176, 136, 44), 4, i, rough=.35)
    form(p, pmask(p, curve([(266, 46), (320, 34), (374, 46), (372, 56), (320, 45), (268, 56), (266, 46)], 6)), (186, 146, 50), 4, 5, rough=.35); [p.oval(cx - 36 + i * 24, 45 + abs(i - 1.5) * 1.6, 4, 4, c) for i, c in enumerate(((150, 20, 20), (60, 120, 50), (150, 20, 20), (60, 120, 50)))]
    for i in range(60): x, y = cx + R.normal() * 150, 70 + R.normal() * 54; p.oval(x, y, 1.5, 1.1, (8, 8, 8)); p.line(x - 2.4, y - 1.6, x + 2.4, y - 1.6, .4, (110, 116, 100))
    fog(p, 180, 300, 15, .5, (84, 96, 30)); return vignette(p, .65)

def undead():
    """home at last: he's on your porch"""
    p = Pic(W, H); p.a[:] = 1; night(p, 220, (8, 4, 14), (50, 14, 16), 21); R = np.random.default_rng(9); cx = 320
    b = np.floor(p.y / 13); p.c[:] = V(58, 54, 62) * ((.55 + .45 * ((p.y % 13) / 13)) * (1 + .12 * noise(W, H, 5, 2)))[..., None]; form(p, p.R(222, 0, 196, 240), (30, 22, 24), 6, 3); p.rect(234, 0, 172, 240, (12, 6, 8))
    for x in (92, 548): p.rect(x - 46, 34, 92, 104, (30, 24, 28)); m = p.R(x - 40, 40, 80, 92); p.put(m, V(120, 60, 16), .8 + .3 * noise(W, H, 20, 5)); [p.rect(a, b_, w, h, (30, 24, 28)) for a, b_, w, h in ((x - 2, 40, 4, 92), (x - 40, 84, 80, 4))]; glow(p, m, (150, 70, 10), 14, .35)
    p.oval(92, 104, 12, 14, (16, 8, 8)); p.poly([(68, 132), (76, 114), (108, 114), (116, 132)], (16, 8, 8)); p.line(548, 40, 548, 66, 1.2, (16, 8, 8)); p.oval(548, 76, 9, 11, (16, 8, 8)); p.poly([(538, 86), (558, 86), (562, 132), (534, 132)], (16, 8, 8))      # they're home.  They aren't moving
    p.rect(0, 232, 640, 40, (52, 38, 30), 1.1 - .02 * (p.y - 232)); [p.rect(0, y, 640, 1.6, (22, 14, 12)) for y in (240, 252, 264)]
    fire = blur(p.O(cx, 150, 110, 130).astype(float), 30); p.c += fire[..., None] * V(200, 60, 6) * .55
    col = (58, 66, 26); 
    for sx, s in ((-1, 1), (1, 2)):
        limb(p, [(cx + sx * 24, 200), (cx + sx * 104, 186), (cx + sx * 168, 124), (cx + sx * 208, 128)], 17, 9, col, s, .4); [limb(p, [(cx + sx * 40, 206 + k * 8), (cx + sx * (100 + k * 24), 226 + k * 4), (cx + sx * (170 + k * 30), 262 - k * 14), (cx + sx * (230 + k * 24), 268 - k * 18)], 8, 2, (52, 60, 24), s * 9 + k, .4) for k in range(3)]
    blob(p, [(262, 206), (288, 184), (352, 184), (378, 206), (392, 272), (248, 272)], (36, 24, 22), 14, 3, rough=.3); [limb(p, [(cx - 44 + i * 11, 190), (cx - 52 + i * 13, 222), (cx - 56 + i * 14, 252 + (i % 3) * 7)], 5, 1.5, (90, 72, 40), 60 + i) for i in range(9)]
    hot = head(p, cx, 120, 96, 1, 1.5, 1.3, 3, .84)
    for sx, s in ((-1, 5), (1, 6)):                     # vines out of his eyes, for you
        for k in range(3): x, y = cx + sx * (38 + k * 7), 92 + k * 5; limb(p, [(x, y), (cx + sx * (80 + k * 12), 72 - k * 20), (cx + sx * (128 + k * 16), 84 - k * 30), (cx + sx * (150 + k * 8), 60 - k * 18)], 5, 1.4, (74, 96, 30), s * 7 + k, .4)
    for i in range(16):                                 # his head is on fire, and he likes it
        x = cx - 74 + i * 10; h = 24 + R.random() * 34; y0 = 50 + abs(x - cx) * .26; m = pmask(p, curve([(x - 7, y0), (x - 5, y0 - h * .5), (x + 3, y0 - h), (x + 6, y0 - h * .4), (x + 8, y0)], 6)); p.put(m, V(255, 110, 14)); m2 = pmask(p, curve([(x - 3, y0), (x - 2, y0 - h * .3), (x + 2, y0 - h * .62), (x + 3, y0 - h * .25), (x + 4, y0)], 6)); p.put(m2, V(255, 226, 110)); glow(p, m, (255, 90, 10), 7, .35)
    limb(p, [(316, 46), (322, 26), (338, 16)], 12, 7, (60, 60, 26), 8, .3)
    claw(p, 112, 126, -1, 58, 9, col, 71); claw(p, 528, 126, 1, 58, 9, col, 76)
    kn = pmask(p, curve([(536, 118), (560, 60), (558, 10), (546, 60), (526, 112)], 6)); form(p, kn, (176, 178, 186), 4, 4); p.put(kn & (p.y < 60), V(150, 20, 16), .9 + .4 * noise(W, H, 5, 2)); limb(p, [(530, 114), (524, 136), (520, 152)], 5, 5, (80, 46, 26), 9, .05)
    for i, x in enumerate((40, 196, 444, 600)): p.rect(x - 14, 232, 28, 26, (150, 96, 30) if i % 2 else (120, 40, 110)); head(p, x, 236, 15, 0, .8, 1.1, 80 + i)
    for i in range(50): x, y = cx + R.normal() * 130, 40 + R.random() * 190; m = p.O(x, y, 1.1, 1.1); p.put(m, V(255, 180, 70))
    return vignette(p, .6)
BOSSES = [('BOSS2', harvester), ('BOSS3', wraith), ('BOSS4', mauler), ('BOSS5', gourd), ('BOSS6', judge), ('BOSS7', rotking), ('BOSS8', undead)]
