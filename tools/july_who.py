"""PUMPKO -- July: he's got a light."""
from kit import *
from july import *
import october_art as oa
CHAR = dict(skin=(74, 60, 64), rot=(200, 40, 44), flesh=(110, 24, 8), stem=(210, 190, 150), fire=((255, 255, 210), (255, 200, 70), (255, 170, 50), (230, 80, 20)))
SOOT = (64, 56, 62)
def tophat(p, cx, cy, R):
    X = lambda u: cx + u * R; Y = lambda v: cy + v * R * .84; m = p.O(cx, cy, R * .97, R * .82); hot = (p.c[..., 0] > 170)
    for s, c in ((-1, RED), (1, BLUE)): q = m & ~hot & (s * (p.x - cx) > R * .30) & (p.y < Y(-.1)); p.c[q] = p.c[q] * .75 + V(*c) * .42
    if R > 40: [star(p, X(u), Y(v), R * .085, (240, 236, 220)) for u, v in ((.62, -.52), (.80, -.26), (.44, -.66))]
    form(p, p.O(cx, Y(-.80), R * .92, R * .15), (230, 226, 216), max(1, R * .06), 3); t = pmask(p, [(X(-.62), Y(-.82)), (X(-.70), Y(-1.86)), (X(.70), Y(-1.86)), (X(.62), Y(-.82))]); form(p, t, WHITE, max(1.4, R * .12), 5, rough=.1); a = np.floor((p.x - cx) / R * 6.4); q = t & (a % 2 == 0); p.c[q] = p.c[q] / V(*WHITE) * V(*RED); q = t & (p.y > Y(-1.16)); p.c[q] = V(*BLUE) * (1.1 - .5 * np.abs(p.x - cx) / R)[..., None][q]; [star(p, X(u), Y(-1.0), max(1.1, R * .09), WHITE) for u in ((-.4, 0, .4) if R > 40 else (0,))]
    fuse(p, [(X(.1), Y(-1.86)), (X(.2), Y(-2.1)), (X(.44), Y(-2.12))], max(.6, R * .035), True, max(1.6, R * .10))
def lobby():
    p = Pic(640, 304); night(p, 232, top=(10, 12, 40), low=(60, 40, 90), seed=5); stars(p, 70, 5, 120)
    [spray(p, x, y, r, n, c, i) for i, (x, y, r, n, c) in enumerate(((86, 62, 70, 26, (255, 90, 90)), (206, 30, 46, 20, (120, 200, 255)), (556, 70, 78, 28, (255, 214, 90)), (456, 30, 50, 20, (130, 255, 150)), (616, 26, 40, 16, (255, 130, 240)), (22, 150, 36, 14, (160, 200, 255))))]; town(p, (24, 20, 40), (34, 44, 50), (255, 200, 110)); ground(p, 234, 11, a=(30, 52, 40), b=(60, 88, 54)); fog(p, 190, 262, 31, .35, (190, 160, 200))
    def bust(p, cx): c = (44, 60, 140); ball3(p, cx, 270, 100, 82, c, 30, 5, rough=.2); [p.poly([(cx + s * 6, 214), (cx + s * 34, 210), (cx + s * 20, 304), (cx + s * 4, 304)], WHITE) for s in (-1, 1)]; [ball3(p, cx + s * 78, 224, 30, 13, GOLD, 6, 6 + s) for s in (-1, 1)]; [ball3(p, cx + s * 40, 240 + i * 24, 5, 5, GOLD) for s in (-1, 1) for i in range(3)]; [star(p, cx - 66 + i * 14, 254, 6, GOLD) for i in range(2)]
    patch(p, CHAR, tophat, SOOT, bust, cy=156, R=80)
    for i in range(11): x = 26 + i * 58; (210 < x < 440) or (rocket(p, x, 274, 58, (RED, BLUE, (60, 150, 80), GOLD)[i % 4], WHITE, 9, True, False), [ball3(p, x + s * 6, 284, 6, 4, (40, 30, 30), 2) for s in (-1, 1)], spark(p, x, 217, 4))
    [rocket(p, x, 296, 36, c, WHITE, 6, True, False) for x, c in ((214, BLUE), (258, RED), (392, RED), (436, BLUE))]; return vignette(p, .45)
def grabbed(): return gotcha(CHAR, (60, 14, 6), (70, 60, 66), None, lambda p: ([spray(p, x, y, r, n, c, i) for i, (x, y, r, n, c) in enumerate(((60, 60, 70, 24, (255, 90, 90)), (580, 50, 80, 26, (120, 180, 255)), (590, 300, 60, 20, (255, 214, 90)), (40, 300, 60, 20, (130, 255, 150))))], poly3(p, curve([(120, 24), (320, 6), (520, 24), (560, 0), (320, -30), (80, 0), (120, 24)], 7), WHITE, 9, 4)))
def cherry(p): ball3(p, 16, 18, 8, 8, RED, 3); fuse(p, [(16, 10), (18, 5), (22, 4)], .7, True, 2); grin(p, 16, 18.6, 7, (255, 240, 140))
def parademan(p, x): [p.oval(x, 12, 7, 7, WHITE), p.oval(x - 4, 14, 1.8, 1.4, (250, 120, 120)), p.oval(x + 4, 14, 1.8, 1.4, (250, 120, 120))]; [p.oval(x + s * 2.6, 10.8, 1.5, 1.9, (20, 20, 40)) for s in (-1, 1)]; p.put(p.O(x, 13, 5, 4.4) & (p.y > 13.4), V(120, 10, 20)); [p.rect(x - 3.6 + i * 1.9, 13.4, 1.4, 1.5, (255, 255, 240)) for i in range(4)]; p.rect(x - 6, 3, 12, 4.4, BLUE); p.rect(x - 7.4, 6.6, 14.8, 1.6, (20, 26, 60)); p.line(x, 4, x, -1, 1.3, RED); star(p, x, 5, 1.6, GOLD)
def sticks(p, k): p.line(28, 38, 28, 8 + k, .8, (190, 190, 200)); ball3(p, 28, 7 + k, 2.6, 2.6, GOLD, 1); p.oval(28, 38, 1.6, 1.6, GOLD)
def monsters(): return oa.crawlers(bug(cherry, (50, 44, 50)), grasp((40, 36, 42), (76, 66, 70), WHITE, lambda p, x, y: spark(p, x, y - 1, 3), (120, 110, 120)), walker(RED, WHITE, parademan, sticks, (250, 246, 236), (160, 26, 36)), costumed(CHAR, tophat, SOOT, (56, 70, 150)), crewlo('R', 'Y', 'K', 'K', 'k', 'B', 'R', 'W', 'K', 'Yo', 'K', 'W'))
