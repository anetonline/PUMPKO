"""PUMPKO -- December: ho."""
from kit import *
from december import *
import october_art as oa
JOLLY = dict(skin=(38, 132, 66), rot=(200, 36, 48), flesh=(110, 10, 20), stem=(90, 70, 50), fire=((255, 255, 236), (255, 222, 110), (255, 200, 80), (230, 90, 40)))
SUIT = (190, 28, 40)
def santa(p, cx, cy, R):
    X = lambda u: cx + u * R; Y = lambda v: cy + v * R * .84; m = p.O(cx, cy, R * .97, R * .82); hot = p.c[..., 0] > 190
    for v0, d in ((-.34, .20), (.78, -.10)):
        for i in range(9): u = -.84 + i * .21; y = v0 + d * (1 - (u / .9) ** 2) - (.10 if v0 < 0 else 0); q = p.O(X(u), Y(y), max(.9, R * .045), max(1.1, R * .06)); (hot[q & m].mean() if (q & m).any() else 1) < .3 and bulb(p, X(u), Y(y), max(.9, R * .042), LAMPS[i % 5])
    t = pmask(p, curve([(X(-.74), Y(-.70)), (X(-.60), Y(-1.24)), (X(-.10), Y(-1.66)), (X(.50), Y(-1.74)), (X(1.06), Y(-1.44)), (X(1.20), Y(-.92)), (X(1.04), Y(-.86)), (X(.82), Y(-1.22)), (X(.66), Y(-1.16)), (X(.74), Y(-.70)), (X(0), Y(-.92)), (X(-.74), Y(-.70))], 7)); form(p, t, RED, max(1.4, R * .16), 5, rough=.2)
    b = pmask(p, curve([(X(-.90), Y(-.58)), (X(-.5), Y(-.84)), (X(0), Y(-.92)), (X(.5), Y(-.84)), (X(.90), Y(-.58)), (X(.92), Y(-.80)), (X(.5), Y(-1.08)), (X(0), Y(-1.18)), (X(-.5), Y(-1.08)), (X(-.92), Y(-.80)), (X(-.90), Y(-.58))], 7)); form(p, b, (244, 244, 248), max(1.2, R * .10), 6, rough=.4 if R > 40 else .1); ball3(p, X(1.12), Y(-.82), R * .17, R * .16, (244, 244, 248), max(1, R * .07), 7, rough=.3 if R > 40 else .05)
def lobby():
    p = Pic(640, 304); night(p, 232, top=(8, 12, 36), low=(40, 58, 104), seed=5, moon=(96, 56, 34)); stars(p, 26, 5, 110); town(p, (20, 26, 46), (150, 166, 196), (255, 200, 100)); ground(p, 234, 11, a=(150, 166, 196), b=(222, 230, 244))
    k = (26, 20, 32); poly3(p, curve([(120, 84), (190, 84), (204, 60), (214, 62), (206, 100), (126, 102), (114, 90), (112, 74), (120, 84)], 5), k, 3, 4) if 0 else p.poly([(96, 62), (128, 62), (134, 48), (140, 49), (134, 74), (98, 74), (92, 64)], k); [p.line(*l, 1.2, k) for l in ((90, 79, 138, 79), (100, 74, 100, 79), (126, 74, 126, 79), (90, 79, 86, 74))]; ball3(p, 122, 54, 7, 9, k, 2); ball3(p, 107, 54, 10, 11, k, 3); [(p.oval(82 - i * 17, 74 + i * 3, 6, 2.6, k), [p.line(82 - i * 17 + a, 75 + i * 3, 82 - i * 17 + a - 2, 82 + i * 3, .6, k) for a in (-4, 4)], [p.line(76 - i * 17, 71 + i * 3, 72 - i * 17 + a, 63 + i * 3, .5, k) for a in (0, 5)]) for i in range(4)]
    [fir(p, x, 262, h, x in (44, 596), x) for x, h in ((44, 160), (128, 100), (520, 104), (596, 170))]; star_(p, 44, 98, 12); star_(p, 596, 88, 12)
    def bust(p, cx): ball3(p, cx, 270, 104, 84, SUIT, 30, 5, rough=.3); ball3(p, cx, 216, 66, 16, (244, 244, 248), 8, 6, rough=.4); p.rect(cx - 9, 216, 18, 90, (240, 240, 246)); rect3(p, cx - 100, 268, 200, 17, (30, 26, 32), 5, 7); rect3(p, cx - 20, 262, 40, 29, GOLD, 5, 8); p.rect(cx - 11, 270, 22, 13, (30, 26, 32))
    patch(p, JOLLY, santa, SUIT, bust, cy=146, R=90)
    [gift(p, x, 298, w, h, c, r, f) for x, w, h, c, r, f in ((36, 46, 34, RED, GOLD, True), (92, 34, 26, (60, 110, 210), SNOW, False), (152, 44, 34, GREEN, RED, True), (206, 30, 22, (130, 60, 170), GOLD, False), (438, 34, 26, (60, 110, 210), GOLD, False), (490, 46, 34, RED, SNOW, True), (548, 32, 26, GREEN, GOLD, False), (604, 46, 36, (130, 60, 170), GOLD, True))]; [cane(p, x, 300, 50, 4, d) for x, d in ((122, 1), (520, -1))]; snowfall(p, 170, 7); return vignette(p, .45)
def grabbed(): return gotcha(JOLLY, (30, 8, 14), SUIT, None, lambda p: ([(p.line(x, y, x + 40, y + 6 * np.sin(x), 1.6, (20, 50, 30)), bulb(p, x + 20, y + 9, 7, LAMPS[(x // 40) % 5])) for x in range(-20, 640, 40) for y in (8, 338)], snowfall(p, 120, 5, 4)))
def ornbug(p): ball_(p, 16, 18, 8, RED); grin(p, 16, 18.6, 7, (255, 236, 130))
def cracker_(p, x): p.rect(x - 6, 5, 12, 13, (236, 190, 150)); p.rect(x - 7, -2, 14, 7.6, (30, 28, 40)); p.rect(x - 7, 4, 14, 1.8, GOLD); [p.oval(x + s * 3, 9, 1.9, 2.1, (250, 250, 250)) for s in (-1, 1)]; [p.oval(x + s * 3, 9.3, .8, 1.1, (0, 0, 0)) for s in (-1, 1)]; p.rect(x - 4.6, 12, 9.2, 5.4, (40, 6, 10)); [p.rect(x - 4.2 + i * 2.2, y, 1.7, 1.9, (250, 250, 244)) for i in range(4) for y in (12, 15.4)]; [p.oval(x + s * 6.6, 12, 1.4, 5, (240, 240, 246)) for s in (-1, 1)]
def crook(p, k): cane(p, 28.6, 38, 32 - k, 1.3, -1)
def monsters(): return oa.crawlers(bug(ornbug, (190, 160, 80)), grasp((214, 226, 242), (60, 140, 80), (244, 244, 248), lambda p, x, y: gift(p, x, y + 3, 6, 5, RED), (190, 220, 246)), walker(RED, (244, 244, 248), cracker_, crook, (240, 240, 246), (150, 20, 34)), costumed(JOLLY, santa, SUIT, (170, 26, 38)), crewlo('R', 'Y', 'y', 'g', 'W', 'K', 'R', 'W', 'G', 'YR', 'r', 'R'))
