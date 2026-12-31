"""PUMPKO -- February: he's cut himself into the shape of a heart, and he's brought flowers."""
from kit import *
from february import RED, ROSE, BRASS, CREAM, WINE
LOVE = dict(skin=(206, 40, 74), rot=(96, 12, 50), flesh=(92, 4, 30), stem=(70, 96, 50), fire=((255, 226, 230), (255, 70, 130), (255, 40, 100), (240, 10, 70)))
SKINC = (120, 40, 60)
def rose(p, x, y, r, seed=1):
    ball3(p, x, y, r, r * .94, (214, 20, 48), r * .5, seed); [p.oval(x + r * .35 * np.cos(a), y + r * .3 * np.sin(a), r * (.62 - k * .16), r * (.52 - k * .14), c) for k, (a, c) in enumerate(((2.4, (150, 8, 30)), (5.5, (226, 40, 70)), (1.2, (130, 4, 26))))]
def dress(p, cx, cy, R):
    """a lace collar, an arrow right through, a rose in his teeth"""
    X = lambda u: cx + u * R; Y = lambda v: cy + v * R * .84
    for s in (-1, 1): p.line(X(s * .86), Y(-.42 + s * .10), X(s * 1.34), Y(-.62 + s * .22), R * .028, (150, 110, 60))
    p.poly([(X(1.34), Y(-.56)), (X(1.62), Y(-.40)), (X(1.30), Y(-.20))], (200, 200, 210)); [p.poly([(X(-1.34 + i * .09), Y(-.72 + i * .03)), (X(-1.44 + i * .09), Y(-.98 + i * .03)), (X(-1.28 + i * .09), Y(-.74 + i * .03))], ROSE) for i in range(3)]; [p.poly([(X(-1.34 + i * .09), Y(-.70 + i * .03)), (X(-1.44 + i * .09), Y(-.46 + i * .03)), (X(-1.28 + i * .09), Y(-.68 + i * .03))], ROSE) for i in range(3)]
    limb(p, [(X(-.46), Y(.62)), (X(.1), Y(.50)), (X(.62), Y(.30))], R * .03, R * .024, (50, 100, 50), 5, .1); rose(p, X(.70), Y(.24), R * .17); p.poly([(X(.2), Y(.46)), (X(.36), Y(.30)), (X(.42), Y(.44))], (60, 120, 60))
    for s in (-1, 1): m = pmask(p, curve([(X(s * .06), Y(-1.10)), (X(s * .34), Y(-1.36)), (X(s * .62), Y(-1.24)), (X(s * .58), Y(-.92)), (X(s * .06), Y(-1.0))], 6)); form(p, m, (240, 80, 120), R * .08, 4 + s)
    ball3(p, X(0), Y(-1.06), R * .11, R * .10, (200, 30, 70), R * .06)
    if R > 40: limb(p, [(X(.80), Y(-.16)), (X(.82), Y(.06)), (X(.79), Y(.2))], R * .035, R * .016, (110, 4, 20), 4, .1)
def lobby():
    p = Pic(640, 304); night(p, 232, top=(26, 6, 26), low=(116, 26, 60), seed=5, moon=(112, 56, 30)); town(p, (30, 10, 24), (44, 14, 32), (255, 130, 150)); ground(p, 234, 11, a=(54, 22, 34), b=(92, 40, 54)); fog(p, 176, 262, 31, .4, (180, 90, 120))
    for s in (-1, 1): drape_ = pmask(p, curve([(320 + s * 330, -4), (320 + s * 200, -4), (320 + s * 236, 70), (320 + s * 282, 130), (320 + s * 268, 190), (320 + s * 296, 310), (320 + s * 330, 310), (320 + s * 330, -4)], 8)); form(p, drape_, (150, 16, 44), 10, 3 + s, rough=.1); p.c[drape_] *= (.8 + .3 * np.sin(p.x * .32 + .02 * p.y))[..., None][drape_]; rose(p, 320 + s * 280, 132, 12)
    for x, y, r, k in ((150, 40, 7, 1), (214, 74, 5, 2), (452, 40, 8, 3), (486, 96, 5, 4), (180, 120, 4, 5), (420, 20, 4, 6)): glim(p, heart_(p, x, y, r), (240, 60, 100), (255, 30, 90), r * .8, .7); p.line(x, y + r * 1.4, x + 3, y + r * 5, .3, (190, 150, 160))
    def bust(p, cx): robe(p, cx, 196, 60, 112, (40, 16, 34), 3, 304); p.poly([(cx - 26, 200), (cx + 26, 200), (cx, 270)], CREAM); [p.oval(cx + a * 9 + (i % 2) * 5 - 2, 206 + i * 12, 12 - i * 1.6, 7, CREAM, 1.1 - .05 * i) for i in range(5) for a in (-1, 1)]; glim(p, heart_(p, cx, 270, 7), (255, 70, 110), (255, 20, 80), 6)
    patch(p, LOVE, dress, SKINC, bust, cy=126, R=106)
    for i, (x, y) in enumerate(((96, 284), (132, 292), (226, 290), (430, 292), (516, 286), (556, 292), (470, 280))): sheet_(p, x, y, i * .9); 
    for i, x in enumerate((70, 160, 250, 398, 494, 586)): limb(p, [(x, 304), (x + 2, 292), (x - 1, 282)], 1.3, .9, (50, 96, 48), i); rose(p, x - 1, 279, 6 + i % 3)
    R = np.random.default_rng(3); [p.oval(R.random() * 640, R.random() * 304, 2 + R.random() * 1.6, 1.2 + R.random(), (214, 40, 70)) for i in range(60)]; return vignette(p, .5)
def grabbed(): return gotcha(LOVE, (30, 2, 12), SKINC, None, lambda p: [p.oval(x, y, 7, 4, (230, 50, 90)) for x, y in np.random.default_rng(2).random((26, 2)) * (640, 352)])
def heartbeat(p): p.put(blur(heart_(p, 16, 17, 9).astype(float), .5) > .3, V(80, 4, 20)); form(p, heart_(p, 16, 17, 8.4), (206, 24, 50), 4, 2); [limb(p, [(13 + i * 5, 11), (12 + i * 6, 6), (14 + i * 6, 4)], 1.7, 1.3, (130, 30, 60), i) for i in range(2)]; grin(p, 16, 17, 7)
def suit(p, x): p.oval(x, 13, 7, 8, (226, 214, 196)); p.oval(x, 14, 5.6, 6.6, (244, 234, 220)); [p.oval(x + s * 2.7, 12.4, 1.7, 2, (16, 4, 10)) for s in (-1, 1)]; [p.oval(x + s * 2.7, 12.8, .7, .9, (255, 60, 110)) for s in (-1, 1)]; p.line(x - 3.4, 17.6, x + 3.4, 17.6, .7, (150, 10, 40)); p.rect(x - 5.4, .6, 10.8, 5.6, (34, 20, 34)); p.rect(x - 8, 5.6, 16, 1.7, (44, 26, 42)); p.rect(x - 5.4, 4, 10.8, 1.6, RED)
def knife(p, k): p.poly([(26.6, 28 + k), (29.6, 28 + k), (29.4, 12 + k), (27.4, 15 + k)], (206, 210, 222)); p.poly([(28.4, 28 + k), (29.6, 28 + k), (29.4, 12 + k)], (150, 30, 50))
def monsters(): return oa.crawlers(bug(heartbeat, (96, 20, 40)), grasp((150, 126, 120), (232, 226, 220), RED, lambda p, x, y: rose(p, x, y - 3, 3.4), ROSE), walker((44, 22, 40), (30, 18, 30), suit, knife, CREAM, CREAM), costumed(LOVE, dress, SKINC, (44, 18, 36)), crewlo('r', 'Y', 'R', 'W', 'P', 'K', 'w', 'D', 'P', 'rP', 'R', 'r'))
