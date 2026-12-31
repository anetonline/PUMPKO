"""PUMPKO -- April: an egg with ears."""
from kit import *
from april import PASTEL, GRASS, SHELL, egg, umbrella, tulip, boot
import october_art as oa
EASTER = dict(skin=(176, 138, 220), rot=(230, 120, 170), flesh=(60, 40, 110), stem=(96, 140, 90), fire=((255, 255, 220), (255, 220, 70), (250, 220, 90), (230, 180, 40)))
FUR = (150, 138, 160)
def ears(p, cx, cy, R):
    """long ears, one of them bent; stripes; whiskers; two teeth in front of the others"""
    X = lambda u: cx + u * R; Y = lambda v: cy + v * R * .84; m = p.O(cx, cy, R * .97, R * .82); hot = (p.c[..., 0] > 200) & (p.c[..., 1] > 170) & (p.c[..., 2] < 235)
    for v, c in ((-.62, (250, 220, 90)), (.80, (110, 200, 230))): q = m & ~hot & (np.abs(p.y - Y(v) + R * .05 * np.sin((p.x - cx) / R * 14)) < R * .075); p.c[q] = p.c[q] * .35 + V(*c) * .5
    for s, pts in ((-1, [(-.34, -.86), (-.50, -1.5), (-.44, -2.0), (-.24, -1.94), (-.14, -1.4), (-.10, -.92)]), (1, [(.16, -.92), (.24, -1.46), (.52, -1.72), (.98, -1.50), (.90, -1.32), (.58, -1.38), (.46, -1.1), (.42, -.84)])):
        P = [(X(a), Y(b)) for a, b in pts]; e = pmask(p, curve(P + [P[0]], 8)); form(p, e, FUR, max(1, R * .12), 4 + s); c0 = np.mean([q[0] for q in P]), np.mean([q[1] for q in P]); e = pmask(p, curve([(c0[0] + (a - c0[0]) * .55, c0[1] + (b - c0[1]) * .72) for a, b in P + [P[0]]], 8)); p.put(e, V(220, 120, 150), 1.1 - .3 * (p.y - Y(-2)) / R)
    [p.line(X(s * .20), Y(.10 + k * .05), X(s * 1.06), Y(-.06 + k * .14), max(.35, R * .010), (240, 236, 244)) for s in (-1, 1) for k in range(3)]; [p.poly([(X(-.13 + i * .13), Y(.40)), (X(-.02 + i * .13), Y(.40)), (X(-.03 + i * .13), Y(.70)), (X(-.12 + i * .13), Y(.70))], (252, 250, 236)) for i in range(2)]; ball3(p, X(-.01), Y(.07), R * .10, R * .08, (240, 110, 140), max(.6, R * .05))
def lobby():
    p = Pic(640, 304); night(p, 232, top=(14, 18, 44), low=(70, 76, 130), seed=5); c = smooth(-.3, .8, noise(640, 304, 110, 3) + .5 * noise(640, 304, 40, 4) + .25 * noise(640, 304, 14, 5)) * smooth(170, 30, p.y); mix(p, c * .75, (96, 100, 140)); town(p, (22, 26, 48), (40, 60, 60), (255, 226, 130)); bolt(p, [(92, 0), (112, 40), (100, 62), (130, 104), (118, 126), (134, 168)], r=1.6); bolt(p, [(112, 40), (140, 58), (150, 84)], r=.9); bolt(p, [(560, 0), (546, 36), (570, 60), (552, 100)], r=1.4)
    x, y = 210, 150; p.put((np.abs(np.hypot(p.x - 560, p.y - 176) - 46) < 1.6), V(120, 100, 150)); [(p.line(560, 176, 560 + 46 * np.cos(a), 176 + 46 * np.sin(a), .7, (100, 84, 130)), ball3(p, 560 + 46 * np.cos(a), 176 + 46 * np.sin(a) + 5, 5, 5, PASTEL[i % 5], 2)) for i, a in enumerate(np.arange(10) * .628)]; [p.line(560, 176, 560 + s * 26, 240, 1.6, (90, 76, 120)) for s in (-1, 1)]
    for k, X0 in enumerate((40, 92)): m = pmask(p, [(X0 - 34, 236), (X0 - 30, 204), (X0, 172), (X0 + 30, 204), (X0 + 34, 236)]); p.put(m, V(*PASTEL[k]), 1. - .3 * (np.floor((p.x - X0 + 60) / 9) % 2)); 
    ground(p, 234, 11, a=(40, 84, 44), b=(74, 124, 60)); fog(p, 190, 262, 31, .3, (150, 160, 210))
    def bust(p, cx): ball3(p, cx, 270, 104, 84, FUR, 30, 5, rough=.3); ball3(p, cx, 280, 62, 66, (206, 196, 210), 20, 6, rough=.3); [ball3(p, cx + s * 26, 206, 26, 14, (240, 90, 120), 6, 8 + s) for s in (-1, 1)]; ball3(p, cx, 206, 9, 9, (250, 220, 90))
    patch(p, EASTER, ears, FUR, bust, cy=136, R=88)
    for i, (x, r) in enumerate(((24, 13), (70, 17), (126, 12), (206, 11), (240, 14), (404, 12), (440, 15), (500, 17), (556, 12), (606, 18))): egg(p, x, 286 - (i % 3) * 4, r, i, crackd=i % 3 == 1); (i % 3 == 1) and [glim(p, p.O(x + s * r * .32, 288 - (i % 3) * 4, r * .14, r * .17), (255, 250, 170), (255, 220, 60), 2.4) for s in (-1, 1)]
    [tulip(p, x, 282 + x % 9, 4, PASTEL[(x // 7) % 5]) for x in (46, 98, 152, 178, 266, 380, 470, 530, 580)]; R = np.random.default_rng(3); [p.line(a, b, a - 3, b + 11, .4, (170, 186, 226)) for a, b in R.random((150, 2)) * (650, 300)]; return vignette(p, .45)
def grabbed(): return gotcha(EASTER, (10, 10, 30), FUR, None, lambda p: ([p.poly([(272 + i * 48, 262), (312 + i * 48, 262), (308 + i * 48, 330), (276 + i * 48, 330)], (252, 250, 236)) for i in range(2)], bolt(p, [(40, 0), (70, 60), (52, 100), (90, 170)], r=2), [p.line(a, b, a - 5, b + 22, .6, (170, 186, 226)) for a, b in np.random.default_rng(2).random((60, 2)) * (650, 350)]))
def eggbug(p): egg(p, 16, 18.4, 8.6, 1, crackd=True); grin(p, 16, 19.4, 7, (255, 250, 130))
def coat_(p, x): p.poly([(x - 8, 20), (x - 7.4, 8), (x, 3), (x + 7.4, 8), (x + 8, 20)], (250, 204, 40)); p.oval(x, 14, 5.4, 6, (12, 14, 26)); q = p.O(x - 2.2, 13, 1.1, 1.4) | p.O(x + 2.2, 13, 1.1, 1.4); glow(p, q, (120, 200, 255), 1.4, .8); p.put(q, V(210, 240, 255))
def brolly(p, k): p.line(28, 40, 28, 14, .8, (70, 60, 60)); p.poly([(28, 6 + k), (25, 20 + k), (31, 20 + k)], (220, 50, 80)); p.line(28, 2 + k, 28, 7 + k, .7, (210, 210, 220))
def monsters(): return oa.crawlers(bug(eggbug, (110, 90, 130)), grasp((60, 84, 130), (120, 160, 170), (250, 204, 40), lambda p, x, y: umbrella(p, x, y + 1, 5, (220, 60, 90), (250, 230, 230), 4), (170, 200, 230)), walker((250, 204, 40), (230, 60, 70), coat_, brolly, (150, 170, 180), (230, 180, 20), True), costumed(EASTER, ears, FUR, (200, 190, 206)), crewlo('P', 'Y', 'm', 'c', 'V', 'y', 'y', 'r', 'K', 'mY', 'S', 'y'))
