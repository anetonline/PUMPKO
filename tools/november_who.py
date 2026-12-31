"""PUMPKO -- November: he's leftovers."""
from kit import *
from november import *
import october_art as oa
LEFT = dict(skin=(156, 84, 40), rot=(110, 60, 30), flesh=(80, 24, 6), stem=(120, 110, 60), fire=((255, 250, 220), (255, 160, 60), (255, 120, 40), (190, 50, 14)))
TIE = (96, 28, 40)
def plume(p, cx, cy, R):
    """crust, gravy, and a carving set -- the feathers go behind (fan())"""
    X = lambda u: cx + u * R; Y = lambda v: cy + v * R * .84; m = p.O(cx, cy, R * .97, R * .82); hot = (p.c[..., 0] > 200); q = m & ~hot & (p.y < Y(-.62) + R * .08 * np.sin((p.x - cx) / R * 9)); p.c[q] = p.c[q] * .35 + V(120, 62, 24) * .6 + 14
    [drip(p, X(u), Y(-.62), R * L, (120, 62, 24), i + 3) for i, (u, L) in enumerate(((-.62, .20), (-.24, .14), (.30, .16), (.66, .26)))]
    if R > 40: fork(p, X(.40), Y(-.66), R * .9, .42); p.line(X(-.42), Y(-.66), X(-.60), Y(-1.10), R * .045, (90, 56, 40)); poly3(p, [(X(-.57), Y(-1.06)), (X(-.64), Y(-1.12)), (X(-.98), Y(-1.92)), (X(-.80), Y(-1.70))], SILVER, R * .03, 4)
    else: fork(p, X(.40), Y(-.6), R * .95, .4, r=.6)
def fanned(p, cx, cy, R, n=13): [feather(p, cx + np.cos(a) * R * .5, cy + np.sin(a) * R * .4, a, R * 1.3, R * .20, ((190, 84, 36), (226, 160, 66), (130, 60, 36))[i % 3], (246, 226, 170), i) for i, a in enumerate(np.linspace(-np.pi + .12, -.12, n))]
def lobby():
    p = Pic(640, 304); night(p, 232, top=(26, 16, 30), low=(150, 76, 50), seed=5, moon=(84, 48, 24)); town(p, (30, 20, 28), (60, 44, 36), (255, 190, 90)); ground(p, 234, 11, a=(70, 50, 34), b=(120, 90, 54)); [dead_tree(p, x, 240, h, x, (40, 28, 28)) for x, h in ((40, 150), (600, 160))]; fanned(p, 322, 134, 96)
    def bust(p, cx): ball3(p, cx, 270, 100, 82, (44, 38, 46), 30, 5, rough=.2); p.poly([(cx - 30, 206), (cx + 30, 206), (cx + 16, 304), (cx - 16, 304)], CREAM); poly3(p, [(cx - 40, 208), (cx, 200), (cx + 40, 208), (cx + 26, 262), (cx, 276), (cx - 26, 262)], CREAM, 7, 6); mix(p, blur(p.O(cx + 8, 244, 12, 10).astype(float), 3) * .8, (150, 20, 30)); mix(p, blur(p.O(cx - 12, 226, 6, 6).astype(float), 2) * .7, (110, 60, 24))
    patch(p, LEFT, plume, (116, 78, 54), bust, cy=134, R=90)
    m = p.y > 268; p.c[m] = (V(*CREAM) * (.95 - .2 * np.abs(np.sin(p.x * .05)) - .004 * (p.y - 268))[..., None])[m]; cloche(p, 70, 280, 34); cloche(p, 572, 280, 34); pie(p, 150, 284, 28, True); [gourd(p, x, 276, 13, c, q, True, x) for x, c, q in ((204, RUST, (240, 200, 120)), (444, SQUASH, (90, 120, 60)))]; pie(p, 498, 286, 26, True); [(p.rect(x - 4, 236, 8, 40, CREAM), glim(p, p.O(x, 226, 4, 9), (255, 246, 190), (255, 160, 50), 12)) for x in (112, 536)]; [fork(p, x, 300, 24, .05) for x in (244, 408)]; return vignette(p, .45)
def grabbed(): return gotcha(LEFT, (50, 20, 10), (130, 90, 60), None, lambda p: (fork(p, 60, 350, 260, .12), fork(p, 590, 340, 240, -.1), [drip(p, x, 0, h, (120, 62, 24), i) for i, (x, h) in enumerate(((200, 50), (250, 80), (330, 46), (400, 90), (450, 60)))]))
def bird(p): ball3(p, 16, 18, 8.6, 6.6, ROAST, 3, 3, rough=.2); [drum(p, 16 + s * 6, 13, 2.4, -1.57 + s * .7) for s in (-1, 1)]; grin(p, 16, 18.6, 7, (255, 190, 80))
def butler(p, x): p.oval(x, 12, 6, 7.6, (30, 26, 36)); p.oval(x, 12, 4.8, 6.2, (14, 12, 20)); [p.oval(x + s * 2, 11, 1, 1.3, (255, 120, 60)) for s in (-1, 1)]; p.poly([(x - 2.6, 14), (x + 2.6, 14), (x, 15.6)], (255, 110, 50)); ball3(p, x, 5.6, 6.6, 3.4, (60, 56, 66), 1.4); p.rect(x - .5, 4, 1, 4, (20, 18, 26)); p.poly([(x - 4, 19), (x + 4, 19), (x, 21)], CREAM)
def chop(p, k): cleaver(p, 28.6, 31 + k, 15, -1)
def monsters(): return oa.crawlers(bug(bird, (206, 170, 110)), grasp((90, 60, 40), (150, 110, 80), CREAM, lambda p, x, y: fork(p, x, y + 5, 14, .1), (190, 198, 210)), walker((40, 36, 48), (30, 28, 36), butler, chop, CREAM, (24, 22, 30)), costumed(LEFT, plume, (116, 78, 54), (54, 46, 54)), crewlo('n', 'Y', 'W', 'o', 'n', 'K', 'K', 'k', 'n', 'Yo', 'o', 'w'))
