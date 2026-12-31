"""PUMPKO -- May: he's in bloom."""
from kit import *
from may import *
import october_art as oa
MOSSY = dict(skin=(96, 150, 66), rot=(60, 104, 44), flesh=(60, 6, 34), stem=(70, 120, 50), fire=((255, 226, 250), (255, 90, 190), (240, 50, 160), (170, 20, 110)))
BARK = (92, 104, 60)
def crown(p, cx, cy, R):
    X = lambda u: cx + u * R; Y = lambda v: cy + v * R * .84
    vine(p, [(X(-.98), Y(.72)), (X(-1.02), Y(.1)), (X(-.80), Y(-.52))], max(.7, R * .035), VINE, 3, 7); vine(p, [(X(.98), Y(.5)), (X(1.0), Y(-.1)), (X(.76), Y(-.56))], max(.7, R * .035), VINE, 5, 6); [leaf(p, X(u), Y(v), a, R * .34, R * .10, LEAF, i) for i, (u, v, a) in enumerate(((-.86, -.62, -2.6), (-.5, -.86, -1.9), (.0, -.94, -1.7), (.46, -.88, -1.2), (.84, -.62, -.5), (1.0, .2, .3), (-1.02, .3, 2.8)))]
    [bloom(p, X(u), Y(v), R * r, c, seed=i, face=R > 40) for i, (u, v, r, c) in enumerate(((-.74, -.70, .20, PINK), (-.38, -.90, .22, YEL), (.02, -.98, .26, ROSE), (.42, -.90, .22, LILAC), (.76, -.68, .20, (244, 244, 250))))]
def lobby():
    p = Pic(640, 304); night(p, 232, top=(20, 12, 40), low=(150, 70, 110), seed=5, moon=(540, 54, 28)); stars(p, 60, 5, 110); town(p, (32, 22, 42), (40, 62, 44), (255, 200, 130)); ground(p, 234, 11, a=(34, 66, 34), b=(66, 116, 50))
    for i, (x, h, c) in enumerate(((44, 150, PINK), (112, 100, YEL), (170, 172, LILAC), (470, 160, ROSE), (540, 116, (244, 244, 250)), (600, 170, PINK))): vine(p, [(x, 250), (x + 14 * np.sin(i), 250 - h * .5), (x + 4, 250 - h)], 4.4, VINE, i, 8); [leaf(p, x + 6, 250 - h * k, a, 34, 9, LEAF, i) for k, a in ((.3, -.5), (.5, 3.6))]; bloom(p, x + 4, 250 - h, 26 + i % 3 * 5, c, seed=i, face=True)
    fog(p, 190, 262, 31, .3, (220, 150, 190))
    def bust(p, cx): ball3(p, cx, 270, 100, 82, BARK, 30, 5, rough=.35); [vine(p, [(cx - 90, 238 + i * 18), (cx, 222 + i * 20), (cx + 92, 244 + i * 18)], 4, VINE, i, 12) for i in range(3)]; [bloom(p, cx + a, 238 + b, 13, c, seed=a) for a, b, c in ((-52, 14, PINK), (46, 6, YEL), (4, 24, ROSE))]
    patch(p, MOSSY, crown, BARK, bust, cy=128, R=98)
    for i in range(24): x = 14 + i * 27; (180 < x < 460 and i % 2) or bloom(p, x, 284 + i * 7 % 13, 9 + i % 4, (PINK, YEL, LILAC, (240, 240, 250), ROSE)[i % 5], seed=i, face=i % 3 == 0)
    R = np.random.default_rng(4); [p.oval(a, b, 1.2, 1.2, (255, 226, 130)) for a, b in R.random((70, 2)) * (640, 280)]; return vignette(p, .45)
def grabbed(): return gotcha(MOSSY, (30, 4, 26), (96, 110, 60), None, lambda p: ([vine(p, q, 9, VINE, i, 9) for i, q in enumerate(([(-10, 340), (60, 220), (20, 110), (90, -10)], [(650, 330), (590, 230), (626, 120), (560, -10)]))], [bloom(p, x, y, r, c, seed=i, face=True) for i, (x, y, r, c) in enumerate(((40, 300, 44, PINK), (596, 300, 46, YEL), (30, 130, 32, ROSE), (610, 130, 34, LILAC)))]))
def flytrap(p): [ball3(p, 16, y, 8.6, 4.8, (86, 170, 70), 2, i) for i, y in enumerate((13.4, 22))]; p.put(p.O(16, 17.8, 8, 4.4), V(200, 36, 80)); [p.poly([(8.4 + i * 2.3, y), (10.4 + i * 2.3, y), (9.4 + i * 2.3, y + d)], (226, 246, 180)) for i in range(7) for y, d in ((13.6, 3.6), (22, -3.6))]; [(p.oval(16 + s * 3.4, 10.4, 1.9, 1.9, (255, 220, 90)), p.oval(16 + s * 3.4, 10.4, .8, 1.3, (20, 0, 0))) for s in (-1, 1)]
def rosehead(p, x): bloom(p, x, 11, 9.4, PINK, (250, 220, 90), 9); [p.oval(x + s * 1.8, 10, 1, 1.4, (40, 0, 16)) for s in (-1, 1)]; p.poly([(x - 3, 12.4), (x + 3, 12.4), (x, 15.6)], (70, 0, 20)); [p.poly([(x - 2.6 + i * 1.8, 12.4), (x - 1.2 + i * 1.8, 12.4), (x - 1.9 + i * 1.8, 14)], (250, 250, 230)) for i in range(3)]
def shears(p, k): [p.line(28 - s * 2.6, 26, 28 + s * 3.4, 8 + k, 1.1, (200, 210, 222)) for s in (-1, 1)]; [p.put(p.O(28 + s * 3, 29, 2.8, 3) & ~p.O(28 + s * 3, 29, 1.5, 1.7), V(210, 50, 60)) for s in (-1, 1)]
def monsters(): return oa.crawlers(bug(flytrap, (70, 110, 50)), grasp((96, 70, 46), (130, 104, 68), (76, 156, 62), lambda p, x, y: bloom(p, x, y - 1, 3.4, YEL), PINK), walker((70, 104, 170), (120, 86, 60), rosehead, shears, (110, 150, 80), (50, 80, 140)), costumed(MOSSY, crown, BARK, (110, 124, 70)), crewlo('G', 'Y', 'g', 'g', 'e', 'P', 'b', 'e', 'G', 'pm', 'g', 'P'))
