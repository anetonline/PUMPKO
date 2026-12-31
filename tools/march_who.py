"""PUMPKO -- March: green, bearded, and he's got a deal for you."""
from kit import *
from march import GOLD, COPPER, MOSS, CLOVER, SEVEN, clover, pot
LUCK = dict(skin=(56, 150, 58), rot=(96, 90, 20), flesh=(30, 70, 14), stem=(110, 84, 40), fire=((255, 250, 190), (250, 190, 40), (240, 190, 20), (220, 160, 0)))
ARM, COAT = (60, 104, 44), (24, 84, 44)
def tall(p, cx, cy, R):
    """a tall green hat, and a beard that's on fire a little"""
    X = lambda u: cx + u * R; Y = lambda v: cy + v * R * .84
    for i in range(15): a = -.84 + i * .12; limb(p, [(X(a), Y(.50 + .26 * (1 - a * a))), (X(a * 1.06 + .03 * (-1) ** i), Y(.86 + .3 * (1 - a * a))), (X(a * 1.0 - .05 * (-1) ** i), Y(1.06 + .46 * (1 - a * a)))], R * .085, R * .02, (214, 92, 30) if i % 2 else (180, 66, 20), 30 + i, .3)
    form(p, pmask(p, [(X(-.60), Y(-.80)), (X(-.70), Y(-1.86)), (X(.66), Y(-1.92)), (X(.62), Y(-.82))]), COAT, R * .2, 3); p.poly([(X(-.62), Y(-.92)), (X(-.645), Y(-1.16)), (X(.63), Y(-1.18)), (X(.62), Y(-.94))], (20, 20, 24)); form(p, pmask(p, [(X(-1.02), Y(-.72)), (X(-.96), Y(-.90)), (X(1.0), Y(-.94)), (X(1.04), Y(-.76)), (X(.5), Y(-.70)), (X(-.5), Y(-.66))]), COAT, R * .06, 4)
    b = pmask(p, [(X(-.18), Y(-.86)), (X(-.19), Y(-1.22)), (X(.17), Y(-1.24)), (X(.18), Y(-.88))]) & ~pmask(p, [(X(-.10), Y(-.95)), (X(-.11), Y(-1.13)), (X(.09), Y(-1.15)), (X(.10), Y(-.97))]); form(p, b, GOLD, max(.7, R * .03), 5); R > 40 and clover(p, X(.42), Y(-1.34), R * .15, 4, (80, 190, 80))
def lobby():
    p = Pic(640, 304); night(p, 232, top=(8, 18, 26), low=(40, 84, 74), seed=5, moon=(104, 58, 28)); d = np.hypot(p.x - 330, (p.y - 300) * 1.05)
    for i, c in enumerate(SEVEN): m = blur(((d > 286 - i * 9) & (d <= 295 - i * 9)).astype(float), 1.6); p.c = p.c * (1 - .55 * m[..., None]) + V(*c) * .75 * m[..., None]
    town(p, (14, 26, 26), (22, 44, 34), (250, 210, 90)); ground(p, 234, 11, a=(26, 52, 24), b=(54, 86, 36)); dead_tree(p, 40, 292, 236, 7, (24, 26, 20), lean=-.08); dead_tree(p, 612, 296, 220, 22, (24, 26, 20), lean=.1); fog(p, 176, 262, 31, .4, (120, 160, 120))
    def bust(p, cx): robe(p, cx, 190, 66, 118, COAT, 3, 304, 7); [p.oval(cx, 236 + i * 24, 6, 6, GOLD) for i in range(3)]; rect3(p, cx - 100, 262, 200, 14, (30, 24, 22), 4); rect3(p, cx - 16, 256, 32, 26, GOLD, 4, 2); p.rect(cx - 9, 262, 18, 13, (30, 24, 22))
    patch(p, LUCK, tall, ARM, bust, cy=138, R=94)
    for x, r in ((92, 26), (556, 28)): pot(p, x, 270, r)
    for i, x in enumerate((26, 146, 210, 244, 396, 440, 480, 620)): clover(p, x, 284 + (i * 7) % 12, 6 + i % 3, 4)
    [p.oval(x + s * 5, 262, 2, 2.6, (255, 60, 30)) for x in (92, 556) for s in (-1, 1)]; R = np.random.default_rng(3); [glim(p, p.O(R.random() * 640, R.random() * 250, 1, 1), (255, 240, 160), (240, 190, 40), 2.4) for i in range(26)]; return vignette(p, .5)
def grabbed(): return gotcha(LUCK, (4, 18, 6), ARM, None, lambda p: [coin(p, x, y, 9) for x, y in np.random.default_rng(2).random((18, 2)) * (640, 352)])
def potbug(p): pot(p, 16, 18, 8.4); q = p.O(12.8, 17.4, 1.7, 2) | p.O(19.2, 17.4, 1.7, 2); glow(p, q, (240, 180, 20), 1.6, .9); p.put(q, V(255, 240, 120)); [p.oval(x, 17.8, .6, 1.4, (40, 10, 0)) for x in (12.8, 19.2)]; [p.poly([(11 + i * 2, 21), (13 + i * 2, 21), (12 + i * 2, 23.4)], (250, 240, 200)) for i in range(5)]
def lep(p, x): [limb(p, [(x + i * 1.8, 17), (x + i * 2, 21), (x + i * 1.6, 25)], 1.4, .5, (210, 90, 30), i + 9, .2) for i in range(-3, 4)]; p.oval(x, 13, 6.6, 7, (150, 170, 100)); grin(p, x, 14, 6, (255, 220, 60)); p.rect(x - 5.4, .4, 10.8, 7, COAT); p.rect(x - 8, 6.6, 16, 1.8, COAT); p.rect(x - 5.4, 4.4, 10.8, 1.8, (16, 16, 20)); p.rect(x - 1.6, 4, 3.2, 2.6, GOLD)
def cane(p, k): limb(p, [(27.6, 42), (28, 28), (27.6, 14 + k), (24.6, 10 + k)], 1.2, 1.4, (120, 80, 44), 3, .3); ball3(p, 24.4, 10 + k, 2.6, 2.4, (120, 80, 44), 1)
def monsters(): return oa.crawlers(bug(potbug, (70, 60, 50)), grasp((66, 100, 46), (112, 150, 84), COAT, lambda p, x, y: clover(p, x, y - 4, 3.2), (90, 190, 90)), walker(COAT, (60, 44, 30), lep, cane, (150, 170, 100), (150, 116, 40)), costumed(LUCK, tall, ARM, COAT), crewlo('k', 'y', 'D', 'e', 'E', 'h', 'h', 'h', 'n', 'gY', 'H', 'k'))
