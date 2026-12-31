"""PUMPKO -- March, the Stolen Spring: its eight places."""
from kit import *
GOLD, COPPER, MOSS, CLOVER, STONE = (236, 184, 50), (196, 104, 56), (84, 124, 48), (50, 140, 60), (112, 116, 112)
SEVEN = ((220, 40, 40), (240, 130, 30), (240, 210, 50), (50, 180, 70), (50, 110, 220), (80, 60, 180), (170, 70, 200))
def clover(p, x, y, r, n=4, col=CLOVER): p.line(x, y, x + r * .5, y + r * 2, r * .16, tuple(c * .6 for c in col)); [(p.oval(x + r * .62 * np.cos(a), y + r * .62 * np.sin(a), r * .58, r * .52, col), p.oval(x + r * .62 * np.cos(a), y + r * .62 * np.sin(a), r * .2, r * .2, tuple(min(255, c * 1.5) for c in col))) for a in np.arange(n) * 6.283 / n + .4]
leaves = lambda p: [clover(p, x, y, 3) for x, y in ((9, 10), (21, 15), (13, 22))]
coins = lambda p: [coin(p, x, y, 2.6) for x, y in ((10, 13), (20, 11), (15, 21))]
bones = lambda p: (bone(p, 8, 20, 18, 13), bone(p, 15, 23, 24, 20, 1.1))
def bitecoins(p, sprung): [(coin(p, x, y, 4.2), sprung or [p.poly([(x + 3.6 * np.cos(a) - 1, y + 3 * np.sin(a)), (x + 3.6 * np.cos(a) + 1, y + 3 * np.sin(a)), (x + 6 * np.cos(a), y + 5.4 * np.sin(a))], (250, 250, 230)) for a in np.arange(7) * .9], p.oval(x - 1.2, y - .6, .6, .8, (60, 20, 0)), p.oval(x + 1.2, y - .6, .6, .8, (60, 20, 0))) for x, y in ((9, 11), (22, 12), (15, 22))]
def rainbow_(p, k=1.): d = np.hypot(p.x - 16, p.y - 34); [p.put((d > 30 - i * 3.4) & (d <= 33.4 - i * 3.4) & (p.y < 31), V(*c) * k) for i, c in enumerate(SEVEN)]
def w0(p): p.rect(0, 0, 32, 31, (34, 40, 48)); [p.rect(i * 32 / 7, 2, 32 / 7 - .5, 29, c, 1.05 - .02 * p.y) for i, c in enumerate(SEVEN)]; mix(p, .35 * smooth(-.2, .5, rough(4, 6)), (30, 30, 34)); [p.poly([(i * 32 / 7, 4), (i * 32 / 7 + 2, -1), (i * 32 / 7 + 4.2, 4)], c) for i, c in enumerate(SEVEN)]
def b0(p): post(p, (92, 70, 50), 16, 3); [p.poly([(16, y), (16 + s * 11, y), (16 + s * 14, y + 2.4), (16 + s * 11, y + 4.8), (16, y + 4.8)], c) for y, s, c in ((4, 1, SEVEN[0]), (10, -1, SEVEN[3]), (16, 1, SEVEN[4]))]; [p.line(18 + i * 3, 6, 19 + i * 3, 7.6, .4, (20, 14, 14)) for i in range(3)]
def pot(p, x, y, r, fill=GOLD): ball3(p, x, y, r, r * .84, (44, 44, 52), r * .5, 3); p.oval(x, y - r * .66, r * .92, r * .28, (24, 24, 30)); [coin(p, x + (i - 2) * r * .34, y - r * .78 - (2 - abs(i - 2)) * r * .16, r * .26, fill) for i in range(5)]; [p.line(x + s * r * .6, y + r * .6, x + s * r * .75, y + r, r * .1, (30, 30, 36)) for s in (-1, 1)]
def q0(p): pot(p, 16, 20, 9)
def r0(p): clover(p, 16, 13, 7); [p.oval(16 + s * 1.6, 12.6, .9, 1.2, (250, 240, 120)) for s in (-1, 1)]
def d0(p): shed(p, (104, 74, 48), CLOVER)
def w1(p): p.rect(0, 0, 32, 31, (60, 30, 20)); [form(p, p.R(x + .4, y + .4, 9.8, 9.4), COPPER, 1.6, int(x + y)) for x in (0, 10.6, 21.2) for y in (0, 10.2, 20.4)]; mix(p, .6 * smooth(.2, .6, rough(4, 7)), (70, 160, 130)); bolts(p, [(x, y) for x in (2, 12.6, 23.2) for y in (2, 12, 22.4)], .7, (230, 160, 110))
def b1(p): post(p, COPPER, 16, 9); glim(p, p.O(16, 7, 4, 5), (150, 255, 210), (40, 200, 140), 4); p.poly([(10, 3), (22, 3), (16, -2)], COPPER); [p.oval(16 + s * 1.4, 7, .7, 1.1, (10, 40, 30)) for s in (-1, 1)]
def q1(p): [coin(p, 11 + (i % 2), 27 - i * 2.3, 5, COPPER) for i in range(6)]; [coin(p, 21 - (i % 2), 28 - i * 2.3, 4.6, GOLD) for i in range(4)]
def r1(p): box(p, (120, 80, 50), 5, 14, 22, 12); [ball3(p, x, 27, 4, 4, (60, 44, 34), 1.4) for x in (9, 23)]; [p.line(8 + i * 3, 14, 7 + i * 4, 6 + i % 2 * 3, .9, COPPER) for i in range(5)]
def d1(p): ball3(p, 16, 18, 13, 13, COPPER, 4); p.oval(16, 18, 9.6, 9.6, (10, 10, 10)); [p.oval(16 + s * 2.6, 17, 1, 1.4, (120, 250, 190)) for s in (-1, 1)]
def w2(p): cobb = cobble((132, 126, 112), (52, 60, 44), 7)(3); m = p.y < 31; p.c[m] = cobb.c[m]; [clover(p, x, y, 2.4) for x, y in ((5, 24), (15, 27), (27, 25), (22, 6))]
def b2(p): ball3(p, 16, 17, 12, 12, (150, 144, 132), 4, 3); p.oval(16, 17, 3, 3, (24, 20, 18)); [p.line(16 + 4 * np.cos(a), 17 + 4 * np.sin(a), 16 + 11 * np.cos(a + .4), 17 + 11 * np.sin(a + .4), .6, (90, 86, 78)) for a in np.arange(8) * np.pi / 4]; drip(p, 18, 20, 6, (140, 20, 20))
def q2(p): m = pmask(p, curve([(7, 28), (6, 18), (12, 11), (20, 11), (26, 18), (25, 28), (7, 28)], 6)); form(p, m, (206, 190, 156), 4, 2); p.line(11, 12, 21, 12, 1, (120, 80, 50)); clover(p, 16, 19, 3); p.oval(23, 28, 5, 1.6, (226, 216, 196))
def r2(p): [limb(p, [(6 + i * 4, 30), (7 + i * 4, 20), (5 + i * 4.4, 10 + i % 2 * 3)], .8, .5, (190, 160, 80), i, .05) for i in range(6)]; [p.oval(5 + i * 4.4, 9 + i % 2 * 3, 1.3, 3, (220, 186, 90)) for i in range(6)]; p.line(5, 22, 27, 21, 1.2, (150, 40, 40))
def d2(p): shed(p, (150, 130, 100), (110, 60, 40)); [p.line(16, 5, 16 + 12 * np.cos(a), 5 + 12 * np.sin(a), .7, (90, 66, 46)) for a in np.arange(4) * np.pi / 2 + .5]
def w3(p): [p.rect(x, 0, 8, 12, c) for x, c in ((0, (170, 30, 40)), (8, (230, 214, 180)), (16, (170, 30, 40)), (24, (230, 214, 180)))]; [p.oval(x + 4, 12, 4, 3, c) for x, c in ((0, (170, 30, 40)), (8, (230, 214, 180)), (16, (170, 30, 40)), (24, (230, 214, 180)))]; p.rect(0, 15, 32, 16, (74, 48, 34)); p.rect(0, 19, 32, 2.4, (130, 90, 56)); [coin(p, x, 17.4, 2) for x in (4, 9, 21, 28)]; skull(p, 15, 17, 2.6, GOLD)
def b3(p): post(p, GOLD, 16, 6); p.line(5, 8, 27, 6, .9, GOLD); [(p.line(x, y, x - 4, y + 8, .4, (190, 150, 60)), p.line(x, y, x + 4, y + 8, .4, (190, 150, 60)), p.oval(x, y + 9, 5, 1.8, GOLD)) for x, y in ((6, 8), (26, 6))]; ball3(p, 6, 14, 3, 3, (170, 130, 110)); coin(p, 26, 13, 2.6)
def q3(p): box(p, GOLD, 5, 15, 22, 13, (150, 100, 30)); ball3(p, 16, 15, 11, 5, GOLD); [tooth(p, 8 + i * 3, 17, 1.2, 3, (250, 246, 220)) for i in range(6)]; p.rect(6, 16, 20, 1.6, (30, 10, 6))
def r3(p): rect3(p, 6, 8, 20, 21, (74, 80, 92)); p.oval(16, 18, 5, 5, (120, 126, 140)); [p.line(16, 18, 16 + 5 * np.cos(a), 18 + 5 * np.sin(a), .6, (40, 44, 52)) for a in np.arange(3) * 2.1]; p.oval(16, 18, 1.4, 1.4, GOLD)
def d3(p): shed(p, (200, 170, 130), (170, 30, 40)); [p.rect(x, 12, 4, 18, (170, 30, 40)) for x in (4, 23)]
def dust(p): mix(p, .7 * smooth(.0, .6, rough(12, 8)), (190, 160, 110))
def cracked_(rgb): 
    def f(seed=1): p = new(rgb, .14, seed); e = np.abs(rough(seed + 5, 9) + .3 * rough(seed + 6, 4)) < .06; p.c[e] *= .35; return p
    return f
def w4(p): bricks((140, 120, 92), (70, 56, 40), 8, 14)(p); [limb(p, [(x, 0), (x + 2, 9), (x - 1, 17)], .7, .3, (110, 86, 50), x, .1) for x in (6, 21)]; [p.oval(x, y, 2, 2.6, (30, 22, 16)) for x, y in ((12, 21), (26, 13))]; [p.oval(x, y, .6, .9, (250, 230, 150)) for x, y in ((12, 21), (26, 13))]
def b4(p): form(p, p.R(5, 19, 22, 10) | p.O(16, 19, 11, 4), (130, 118, 100), 3, 4); p.oval(16, 19, 8.6, 2.8, (6, 6, 10)); [p.rect(x, 4, 2, 15, (96, 66, 42)) for x in (6, 24)]; poly3(p, [(2, 7), (16, -3), (30, 7)], (120, 70, 44)); p.line(16, 5, 16, 14, .4, (190, 170, 120)); [p.oval(16 + s * 2, 18.6, .8, .8, (250, 240, 130)) for s in (-1, 1)]
def q4(p): [limb(p, [(16, 30), (16 + s * 4, 20), (16 + s * 10, 13 + a)], 1.3, .5, (120, 96, 60), a + s, .3) for s, a in ((-1, 0), (1, 3), (-1, 7), (1, -4))]
def r4(p): barrel(p, (130, 100, 64), (80, 70, 60), (40, 26, 16)); [p.line(16, 11, 13 + i * 3, 9, .5, (30, 20, 14)) for i in range(3)]
def d4(p): rect3(p, 5, 4, 22, 26, (120, 96, 70)); p.rect(9, 9, 14, 21, (8, 8, 10)); p.put(p.O(16, 6, 4, 2.6), V(200, 60, 50)); [p.line(9, y, 23, y + 2, 1.4, (150, 120, 86)) for y in (12, 20)]
def w5(p): hedge((76, 120, 44), (), 60, 4)(p); [(p.rect(x, 7, 8, 22, (106, 112, 104)), p.oval(x + 4, 8, 4, 4, (106, 112, 104)), p.rect(x + 1.6, 11, 5, .8, (50, 56, 50)), p.rect(x + 1.6, 14, 4, .8, (50, 56, 50)), p.oval(x + 2, 26, 3, 2, MOSS)) for x in (3, 19)]
def b5(p): p.poly([(8, 30), (10, 18), (22, 18), (24, 30)], (96, 102, 96)); ball3(p, 16, 11, 6, 7, (120, 126, 116)); [p.oval(16 + s * 2.4, 10, 1.1, 1.4, (10, 16, 8)) for s in (-1, 1)]; [p.oval(x, y, r, r * .7, MOSS) for x, y, r in ((12, 5, 4), (20, 6, 3), (10, 19, 4), (21, 22, 3), (15, 15, 1.6))]
def q5(p): [rect3(p, 4, y, 24, 3.4, (110, 86, 60)) for y in (10, 18)]; [p.rect(x, 12, 2, 17, (76, 58, 40)) for x in (6, 24)]; [p.oval(x, 18, 3, 1.4, MOSS) for x in (9, 17, 24)]
def r5(p): [(p.rect(8, 24 - i * 4, 17, 3.6, c), p.rect(8, 27 - i * 4, 17, .5, (30, 30, 20))) for i, c in enumerate(((90, 60, 40), (60, 90, 50), (130, 110, 70)))]; limb(p, [(20, 14), (13, 9)], 1.6, 1.6, (120, 80, 50), 2, 0); rect3(p, 8, 5, 7, 7, (100, 66, 42), 1.6)
def d5(p): form(p, p.O(16, 14, 11, 12) | p.R(5, 14, 22, 16), (92, 98, 90), 4, 3); p.put(p.O(16, 17, 6.6, 8) | p.R(9.4, 17, 13.2, 13), V(6, 10, 6)); [p.oval(x, y, 3, 2, MOSS) for x, y in ((8, 6), (23, 5), (5, 20), (27, 24))]
def w6(p): p.rect(0, 0, 32, 31, (50, 52, 60)); [rect3(p, x + 1, 1, 14, 29, SEVEN[i * 2 + 1], 3, i) for i, x in enumerate((0, 16))]; [(p.oval(x + 8, 14, 3, 3, (20, 16, 18)), p.poly([(x + 8, 14), (x + 5.6, 22), (x + 10.4, 22)], (20, 16, 18)), p.oval(x + 8, 14, .9, .9, (255, 240, 150))) for x in (0, 16)]
def b6(p): ball3(p, 16, 9, 6, 6, GOLD, 2.4); p.oval(16, 9, 3, 3, (90, 60, 20)); p.rect(14.6, 14, 3, 15, GOLD); [p.rect(17, y, 5, 2.4, GOLD) for y in (20, 25)]; [p.oval(16 + s * 1.2, 8.6, .6, .8, (255, 80, 40)) for s in (-1, 1)]
def q6(p): [limb(p, [(5 + i * 4, 27 - i % 2 * 3), (10 + i * 4, 21), (14 + i * 3, 27)], 1.5, 1.5, SEVEN[i], i, .5) for i in range(5)]
def r6(p): rect3(p, 7, 12, 18, 16, SEVEN[4], 3); p.put(p.O(16, 12, 7, 8) & ~p.O(16, 12, 4.4, 5.4) & (p.y < 13), V(170, 174, 186)); p.oval(16, 19, 2, 2, (14, 10, 14)); p.rect(15.2, 19, 1.6, 5, (14, 10, 14))
def d6(p): rect3(p, 5, 1, 22, 29, (70, 72, 84)); p.rect(8, 5, 16, 25, (6, 6, 12)); [p.rect(8 + i * 16 / 7, 2, 16 / 7, 2.4, c) for i, c in enumerate(SEVEN)]
def w7(p): p.rect(0, 0, 32, 31, (150, 104, 24)); R = np.random.default_rng(5); [coin(p, R.random() * 32, 2 + i * .75, 2.6, tuple(c * (.7 + .4 * R.random()) for c in (236, 184, 50))) for i in range(38)]; p.c[p.y >= 31] = 0; skull(p, 22, 15, 3.6, GOLD)
def b7(p): pot(p, 16, 19, 10); [clover(p, x, 6, 2.6) for x in (12, 20)]
def q7(p): R = np.random.default_rng(3); [coin(p, 16 + (R.random() - .5) * (6 + i * .8), 12 + i * .6, 2.8) for i in range(26)]; poly3(p, [(12, 10), (11, 4), (14, 7), (16, 3), (18, 7), (21, 4), (20, 10)], GOLD, 1.4)
def r7(p): p.put(p.O(16, 18, 11, 12), V(80, 100, 110)); p.oval(16, 18, 10, 11, (120, 190, 160), 1.2 - .03 * p.y); clover(p, 16, 20, 4, 5, (250, 160, 200)); p.oval(12, 12, 2, 4, (230, 255, 240)); p.rect(6, 28, 20, 2.4, GOLD)          # one spring flower, under glass
def d7(p): ball3(p, 16, 17, 14, 14, (150, 154, 166), 4); p.oval(16, 17, 10, 10, (8, 10, 8)); [p.oval(16 + 12 * np.cos(a), 17 + 12 * np.sin(a), 1.2, 1.2, GOLD) for a in np.arange(10) * .628]
PLACES = [(cobble((116, 112, 104), (50, 70, 40)), w0, b0, q0, r0, d0, [leaves, coins, bones], bitecoins), (checker((156, 88, 52), (128, 68, 40), 16), w1, b1, q1, r1, d1, [coins, splash((40, 120, 90)), bones], bitecoins), (dirt((60, 96, 46), (110, 96, 60), .5), w2, b2, q2, r2, d2, [leaves, leaves, bones], bitecoins),
    (planks((130, 94, 58)), w3, b3, q3, r3, d3, [coins, coins, splash()], bitecoins), (cracked_((160, 128, 84)), w4, b4, q4, r4, d4, [bones, dust, coins], bitecoins), (dirt((92, 96, 82), MOSS, .1), w5, b5, q5, r5, d5, [leaves, bones, splash((60, 100, 30))], bitecoins),
    (cobble((96, 96, 112), (40, 40, 52), 8), w6, b6, q6, r6, d6, [bits(SEVEN[0], 5), bits(SEVEN[4], 5, 1.4, 6), bones], bitecoins), (checker((176, 130, 40), (120, 82, 26), 16), w7, b7, q7, r7, d7, [coins, leaves, coins], bitecoins)]
tile_sprites = month_tiles(PLACES)
