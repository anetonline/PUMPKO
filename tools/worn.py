"""PUMPKO -- what he wears in the lobbies.  He's round and so is what's on him:
a hat goes around his head and shades his forehead, what sticks in him has a
wound around it, what hangs, hangs.  (His walking self, 21 units wide, has the
simple versions in *_who.py.)"""
import contextlib
import october_art as oa
from october_art import *
PI = np.pi
cl = lambda c, k=1.: tuple(min(255., max(0., v * k)) for v in c)
def shift(m, dx, dy):
    dx, dy = int(round(dx * S)), int(round(dy * S)); q = np.zeros_like(m); h, w = m.shape
    q[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = m[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]; return q
class On:
    """where he is: X, Y in head sizes from the middle, and the parts of him"""
    def __init__(g, p, cx, cy, R, squash):
        g.cx, g.cy, g.R, g.H = cx, cy, R, R * squash; h = p.him; g.shell, g.holes, g.eyes, g.mouth, g.teeth, g.fire, g.skin = (h[k] for k in ('shell', 'holes', 'eyes', 'mouth', 'teeth', 'fire', 'skin')); g.on = g.shell.copy()
    X = lambda g, u: g.cx + u * g.R
    Y = lambda g, v: g.cy + v * g.H
    P = lambda g, pts: [(g.X(a), g.Y(b)) for a, b in pts]
    def ring(g, a, h, tilt=.17, out=1.): r = np.sqrt(max(0, 1 - h * h)) * out; return g.X(r * np.sin(a)), g.Y(-h) + tilt * g.R * r * np.cos(a)      # a point on a band around him; a: 0 in front
def cast(p, g, M, dx=.045, dy=.075, soft=.045, k=.62, on=None):
    """M's shadow on him, and the dark line where it touches"""
    R = g.R; on = g.on if on is None else on; a = np.maximum(blur(shift(M, dx * R, dy * R).astype(float), soft * R), .75 * blur(M.astype(float), .016 * R)) * k; a = np.where(M | ~on, 0, a); a[g.holes] *= .45; p.c *= (1 - a)[..., None]
@contextlib.contextmanager
def laid(p, g, on=None, warm=.5, **k):
    """whatever's drawn inside lies on him: it throws a shadow, and his fire shines on it"""
    c = p.c.copy(); yield; M = np.abs(p.c - c).sum(-1) > 30; cast(p, g, M, on=on, **k)
    if warm: q = blur(g.holes.astype(float), g.R * .13); p.c[M] += (q[..., None] * V(*g.fire) * warm)[M]
def tint(p, m, col, k):
    """paint: his ribs still show through it"""
    k = np.where(m, k, 0)[..., None]; s = (p.c.sum(-1) / 300.)[..., None]; p.c = p.c * (1 - k) + V(*col) * np.clip(s, .12, 1.3) * k
def ball(p, x, y, rx, ry, col, seed=0, rough=.10, amb=.30, edge=1.):
    """something round, quickly"""
    y0, y1, x0, x1 = max(0, int((y - ry) * S)), min(p.a.shape[0], int((y + ry) * S) + 2), max(0, int((x - rx) * S)), min(p.a.shape[1], int((x + rx) * S) + 2)
    if y1 <= y0 or x1 <= x0: return
    u = (p.x[y0:y1, x0:x1] - x) / rx; v = (p.y[y0:y1, x0:x1] - y) / ry; d = u * u + v * v; m = d < edge; z = np.sqrt(np.clip(1 - d, 0, 1)); f = amb + .95 * np.clip(-.42 * u - .52 * v + .74 * z, 0, 1) ** 1.15
    if rough: f = f * (1 + rough * noise(p.w, p.h, 2.2, abs(int(seed)) + 3, box=(y0, y1, x0, x1)))
    p.c[y0:y1, x0:x1][m] = (V(*col) * f[..., None])[m]; p.a[y0:y1, x0:x1][m] = 1
def gleam(p, x, y, r, k=.7): d = np.exp(-(((p.x - x) / r) ** 2 + ((p.y - y) / r) ** 2) * 2); p.c += (d * 255 * k)[..., None] * np.minimum(1, p.a)[..., None]
def fluff(p, pts, r, col=(238, 238, 244), seed=1, n=None):
    """fur along a line"""
    C = curve(pts, 12); R_ = np.random.default_rng(seed); L = sum(np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(C, C[1:])); n = int(26 + 9 * L / r); limb(p, pts, r * .86, r * .86, cl(col, .74), seed, .12)
    for k in range(5):
        for i in range(n):
            x, y = C[int(R_.random() * (len(C) - 1))]; a = R_.random() * 6.283; d = r * (.92 - .13 * k) * R_.random() ** .6; ux, uy = np.cos(a), np.sin(a); X, Y = x + d * ux, y + d * uy; f = np.clip(.80 - .20 * ux * d / r - .34 * uy * d / r + .05 * k + .16 * (R_.random() - .5), .3, 1.1); q = a + 1.2 * (R_.random() - .5); h = r * .30; limb(p, [(X, Y), (X + h * .5 * np.cos(q), Y + h * .5 * np.sin(q)), (X + h * np.cos(q + .5), Y + h * np.sin(q + .5) + h * .25)], r * .085, r * .03, cl(col, f), i, .05, .25)
def cloth(p, m, col, light, seed=1, amt=.08): p.put(m, V(*col), np.clip(light * (1 + amt * noise(p.w, p.h, 1.3, seed) + amt * .6 * noise(p.w, p.h, 5, seed + 1)), .05, 1.6))
def hat(p, g, col, seat=.60, lean=.07, dx=.02, brim=1.10, tilt=.18, rb=.76, rt=.72, tall=1.05, curl=-.06, waist=.05, thick=.045, band=None, bandh=.24, seed=3, dome=False, weave=None, amt=.08):
    """a hat with a brim, all the way around his head.  Gives back where its parts are"""
    R = g.R; ox, oy = g.X(dx), g.Y(-seat); c, s = np.cos(lean), np.sin(lean); a = ((p.x - ox) * c + (p.y - oy) * s) / R; b = (-(p.x - ox) * s + (p.y - oy) * c) / R
    lift = curl * np.clip(np.abs(a) / brim, 0, 1.2) ** 2.4; e = lambda r, d=0.: np.sqrt((a / r) ** 2 + ((b - d - lift) / (r * tilt)) ** 2); top = e(brim) < 1; low = e(brim, thick) < 1
    if weave: weave_ = 1 - .20 * (np.sin(e(brim) * 46) > .55) - .10 * (np.sin(np.arctan2(b, a * tilt) * 60) > .4)
    else: weave_ = 1.
    cloth(p, low, col, .30 + 0 * a, seed); f = (.80 - .20 * a - .55 * b) * (1 - .55 * smooth(1.32, 1., e(rb))) + .34 * smooth(.90, .975, e(brim)); cloth(p, top, col, f * weave_, seed, amt)
    t = np.clip(-b / tall, 0, 1); r = rb + (rt - rb) * t - waist * np.sin(PI * t); u = np.clip(a / r, -1, 1); z = np.sqrt(1 - u * u); q = rb * tilt * z - b                    # q: how far up the crown, along it
    if dome: side = (np.abs(a) < rb) & (q > 0) & ((a / rb) ** 2 + (np.clip(-b, 0, 9) / tall) ** 2 < 1); nz = np.sqrt(np.clip(1 - (a / rb) ** 2 - (np.clip(-b, 0, 9) / tall) ** 2, 0, 1)); f = .30 + .92 * np.clip(-.45 * a / rb + .35 * np.clip(-b, 0, 9) / tall + .72 * nz, 0, 1); lid = np.zeros_like(side)
    else: ry = rt * tilt * .62; side = (np.abs(a) < r) & (q > 0) & (b > -tall + ry * z); f = .26 + .98 * np.clip(-.50 * u + .70 * z, 0, 1) ** 1.1 + .16 * smooth(.90, 1., u); lid = (a / rt) ** 2 + ((b + tall) / ry) ** 2 < 1
    f = f * (.55 + .45 * smooth(0, .13, q)); wv = 1 - .20 * (np.sin(q * 42) > .55) - .10 * (np.sin(np.arcsin(u) * 40) > .4) if weave else 1.; cloth(p, side, col, f * wv, seed + 1, amt)
    if lid.any(): cloth(p, lid, col, .62 - .25 * a / rt + .2 * smooth(.8, 1, np.sqrt((a / rt) ** 2 + ((b + tall) / ry) ** 2)), seed + 2)
    phi = np.arcsin(u)
    if band: m = side & (q < bandh); cloth(p, m, band, f * 1.06, seed + 4, .05); p.c[side & (q >= bandh) & (q < bandh + .035)] *= .62; p.c[m & (q > bandh - .025)] *= 1.25
    def at(an, h): A, B = np.sin(an) * (rb + (rt - rb) * h / tall), rb * tilt * np.cos(an) - h; return ox + (A * c - B * s) * R, oy + (A * s + B * c) * R
    M = low | top | side | lid; h = dict(M=M, crown=side, brim=top & ~side, lid=lid, phi=phi, q=q, f=f, at=at, a=a, b=b); cast(p, g, M, 0, .15, .055, .74); w = blur(g.holes.astype(float), R * .16); p.c[M] += (w[..., None] * V(*g.fire) * .34)[M]; return h
def buckle(p, h, phi0, q0, w, hh, col=(226, 176, 60), t=.05):
    """on a hat's band, bent with it"""
    P, Q = np.abs(h['phi'] - phi0), np.abs(h['q'] - q0); m = h['crown'] & (P < w) & (Q < hh) & ~((P < w - t) & (Q < hh - t)); sh = h['crown'] & shift(m, 1.2, 1.6) & ~m; p.c[sh] *= .5; cloth(p, m, col, h['f'] * (1.15 + .3 * np.sign(h['phi'] - phi0) * -1. * (P > w - t) + .25 * (h['q'] > q0)), 5, .04)
def wound(p, g, u, v, r=.09, seed=1, ang=0., glowk=.9):
    """where something went in: the shell's cracked, and his fire shows"""
    x, y, R = g.X(u), g.Y(v), g.R; Rn = np.random.default_rng(seed); cr = np.zeros(p.a.shape, bool)
    for i in range(7):
        a = i * .9 + Rn.random() * .6; L = r * (1.5 + 1.5 * Rn.random()); q = [(x, y), (x + R * L * .55 * np.cos(a + .25), y + R * L * .55 * np.sin(a + .25)), (x + R * L * np.cos(a), y + R * L * np.sin(a))]
        for w, c in ((.017, (24, 8, 6)),): p.line(*q[0], *q[1], R * w, c); p.line(*q[1], *q[2], R * w * .6, c)
    pts = [(x + R * r * (.8 + .5 * Rn.random()) * np.cos(a), y + R * r * (.7 + .45 * Rn.random()) * np.sin(a)) for a in np.arange(9) * .698]; m = pmask(p, pts); p.put(blur(m.astype(float), R * .012) > .2, V(*cl(g.skin, .30))); p.put(m, V(*g.fire) * .8 + 30); glow(p, m, g.fire, R * .05, glowk); return m
def shaft(p, g, a, b, r, col, seed=1): limb(p, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - .3), b], r, r, col, seed, .04)
def torso(p, cx, col, top=196, w=108, sh=92, seed=3, amt=.10, light=1.):
    """shoulders, and what's under them.  Gives back the mask, and across and down it"""
    m = pmask(p, curve([(cx - 26, top - 8), (cx - sh * .72, top + 14), (cx - sh, top + 34), (cx - w, top + 76), (cx - w * 1.03, 330), (cx + w * 1.03, 330), (cx + w, top + 76), (cx + sh, top + 34), (cx + sh * .72, top + 14), (cx + 26, top - 8)], 8)); W = np.interp(p.y[:, 0], [top - 8, top + 14, top + 34, top + 76, 330], [26, sh * .72, sh, w, w * 1.03])[:, None]
    u = np.clip((p.x - cx) / W, -1, 1); z = np.sqrt(1 - u * u); f = (.24 + .92 * np.clip(-.42 * u + .72 * z, 0, 1)) * (1.12 - .0026 * (p.y - top)) * light; cloth(p, m, col, f, seed, amt); return m, u, f
def seam(p, T, x0, bend=0., w=1., k=.5): q = T[0] & (np.abs(T[1] - x0 - bend * (p.y - 230) / 200) < w / 100.); p.c[q] *= k
def belt(p, T, y, h, col, cx, sag=12): z = np.sqrt(1 - T[1] ** 2); Y = y + sag * z; m = T[0] & (p.y > Y) & (p.y < Y + h); sh = T[0] & (p.y >= Y + h) & (p.y < Y + h + 5); p.c[sh] *= .55; cloth(p, m, col, T[2] * (1.15 - .5 * np.abs((p.y - Y) / h - .5)), 7, .05); return m
def plate(p, x, y, w, h, col=(226, 176, 60), t=5):
    """a big buckle"""
    p.c[p.R(x - w / 2 + 1, y + 3, w + 2, h + 2)] *= .5; m = p.R(x - w / 2, y, w, h) & ~p.R(x - w / 2 + t, y + t, w - 2 * t, h - 2 * t); oa_form(p, m, col, 3)
def oa_form(p, m, col, r, seed=1, **k):
    from october_bosses import form
    form(p, m, col, r, seed, **k)
def button(p, x, y, r, col): p.c[p.O(x + 1.2, y + 1.8, r * 1.1, r)] *= .5; ball(p, x, y, r, r, col, 1, .03); p.c[p.O(x, y, r * .62, r * .62) & ~p.O(x, y, r * .5, r * .5)] *= .6; gleam(p, x - r * .35, y - r * .4, r * .4, .5)
def arms(p, cx, col, sleeve=None, cuff=None, fur=False):
    """from the shoulders, in front of him"""
    for s in (-1, 1):
        q = [(cx + s * 78, 228), (cx + s * 112, 212 + s * 2), (cx + s * 148, 238 + s), (cx + s * 168, 260)]; limb(p, q, 17, 8, col, 41 + s, .2)
        if sleeve:
            limb(p, [(cx + s * 74, 230), (cx + s * 108, 213), (cx + s * 138, 232)], 21, 17, sleeve, 44 + s, .10); [limb(p, [(cx + s * (100 + i * 11), 199 + i * 5), (cx + s * (104 + i * 10), 212 + i * 5), (cx + s * (98 + i * 10), 226 + i * 5)], 1.2, .6, cl(sleeve, .55), i, .1) for i in range(3)]
            if fur: fluff(p, [(cx + s * 146, 222), (cx + s * 139, 236), (cx + s * 128, 250)], 8.5, cuff, 5 + s)
            elif cuff: limb(p, [(cx + s * 147, 221), (cx + s * 140, 235), (cx + s * 129, 249)], 5.5, 5.5, cuff, 6, .04)
def dress_him(p, colors, cx, cy, R, body, wear=None, behind=None, arm=(60, 50, 40), sleeve=None, cuff=None, fur=False, claws=None, squash=.95, rot=.8, hot=1., stem=True, draw=None):
    """him, in the middle of a lobby, dressed: the body, the arms, what's behind his head, his head, what's on it"""
    c0 = p.c.copy(); body(p, cx); B = np.abs(p.c - c0).sum(-1) > 1; c1 = p.c.copy(); arms(p, cx, arm, sleeve, cuff, fur); A = np.abs(p.c - c1).sum(-1) > 1; far = smooth(60, 100, np.abs(p.x - cx) + .35 * (p.y - 222)); far[~B] = 1; a = blur(shift(A, 1, 6).astype(float), 5) * .6 * far; a[A | ~B] = 0; c1 *= (1 - a)[..., None]; p.c = np.where(A[..., None], c1 * (1 - far[..., None]) + p.c * far[..., None], c1); B |= A
    G = lambda: None; back = np.zeros_like(B)
    if behind: c1 = p.c.copy(); behind(p, cx, cy, R, R * squash); back = np.abs(p.c - c1).sum(-1) > 1
    if draw: draw(p, cx, cy, R)
    else:
        with oa.dressed(**colors): head(p, cx, cy, R, 0, rot, hot, 3, squash, stem)
    g = On(p, cx, cy, R, squash); near = blur(shift(g.shell, 3, 15).astype(float), 9) * .80; near[g.shell | ~(B | back)] = 0; near[back & ~B] *= .6; p.c *= (1 - near)[..., None]; q = blur(g.mouth.astype(float), 16) * .5; q[~B | g.shell] = 0; p.c += q[..., None] * V(*g.fire) * .5; g.on = g.shell | B
    wear and wear(p, g); cl_ = claws or arm; claw(p, cx - 166, 256, -1, 50, 9, cl_, 70); claw(p, cx + 168, 252, 1, 50, 9, cl_, 80); return g

# ================================================================== what he wears, month by month
WHITE_, GOLD_, INK = (240, 240, 246), (226, 176, 60), (30, 26, 32)
def stitched(p, g, pts, r, col, n=9, seed=1): limb(p, pts, r, r * .8, col, seed, .06)
# ------------------------------------------------------------------ January: hat, scarf, icicles
def jan_hat(p, g):
    h = hat(p, g, (44, 42, 58), .66, .10, .03, 1.04, .17, .72, .74, .66, -.07, .04, band=(176, 30, 44), bandh=.24); R = g.R
    snow = h['lid'] | (h['crown'] & (h['q'] > .62 + .03 * np.sin(h['a'] * 17) + .02 * np.sin(h['a'] * 31))) | (h['brim'] & (noise(p.w, p.h, R * .22, 5) + .4 * noise(p.w, p.h, R * .07, 6) > .10 + 1.1 * h['b'])); cloth(p, snow, (214, 226, 246), .95 - .25 * h['a'], 9, .05); p.c[shift(snow, 0, 1.2) & h['M'] & ~snow] *= .7
def jan_scarf(p, cx, y, w, h, col=(176, 30, 44)):
    """twice around, under his chin, and knotted"""
    for k, (dy, ww, hh) in enumerate(((h * .9, .98, 1.), (0, 1., 1.05))):
        q = pmask(p, curve([(cx - w * ww, y + dy - h * .5), (cx, y + dy + h * .5), (cx + w * ww, y + dy - h * .5), (cx + w * ww * .98, y + dy + h * .5), (cx, y + dy + h * 1.55), (cx - w * ww * .98, y + dy + h * .5), (cx - w * ww, y + dy - h * .5)], 9)); u = (p.x - cx) / w; mid = y + dy + h * (.5 + .5 * (1 - u * u)); f = 1.05 - .55 * np.abs((p.y - mid) / h) ** 1.6 - .28 * u; f = f * (1 - .16 * (np.sin(p.x * .9 + (p.y - mid) * .5) > .3)); stripe = np.abs(((p.x - cx) / w * 6 + 12) % 2 - 1) < .22; cloth(p, q, col, f, 3 + k, .10); p.c[q & stripe] = (p.c[q & stripe] * .3 + V(236, 228, 220) * .62 * np.clip(f, .2, 1.2)[q & stripe][:, None]); s = shift(q, 0, 4) & ~q; p.c[s] *= .72
    x, y0 = cx + w * .46, y + h * 1.6; [limb(p, [(x + d, y0), (x + d * 1.6 + 2, y0 + 24), (x + d * 1.9 - 1, y0 + L)], 9, 10, cl(col, .92 + .1 * i), 11 + i, .10) for i, (d, L) in enumerate(((9, 44), (-2, 58)))]
    for d, L in ((9, 44), (-2, 58)):
        for k in (.55, .8): p.line(x + d * 1.7 - 9, y0 + L * k, x + d * 1.7 + 9, y0 + L * k + 1, 2, (226, 216, 208))
        [p.line(x + d * 1.9 - 8 + j * 3.4, y0 + L + 6, x + d * 1.9 - 8 + j * 3.4 + (j % 2), y0 + L + 15, .9, cl(col, .8 + .15 * (j % 2))) for j in range(6)]
    ball(p, x, y0 - 2, 12, 11, col, 5, .12)
# ------------------------------------------------------------------ February: shot through the head, a rose in his teeth
def petal_rose(p, x, y, r, col=(206, 20, 46)):
    for k, (n, d, s) in enumerate(((6, .62, .60), (5, .40, .48), (4, .20, .36))):
        for i in range(n): a = i * 6.283 / n + k * .7; ball(p, x + r * d * np.cos(a), y + r * d * .9 * np.sin(a), r * s, r * s * .86, cl(col, .62 + .20 * k + .10 * np.cos(a + 2.4)), i + k, .04, .34)
        p.c[p.O(x, y, r * (d + .02), r * (d - .04))] *= .80
    ball(p, x, y, r * .20, r * .17, cl(col, .6), 2, 0)
def teeth_over(p, g, keep, every=(0, 2)): m = g.teeth & (p.y < g.Y(.62)); p.c[m] = keep[m]
def arrow(p, g):
    R = g.R; X, Y = g.X, g.Y; wood = (150, 108, 62)
    a, b = (X(-.80), Y(-.42)), (X(.84), Y(-.26))                                         # through: in on the left, out on the right, and you can see it inside
    q = np.zeros(p.a.shape, bool); d = np.abs((p.x - a[0]) * (b[1] - a[1]) - (p.y - a[1]) * (b[0] - a[0])) / np.hypot(b[0] - a[0], b[1] - a[1]); q = g.eyes & (d < R * .03); p.c[q] = p.c[q] * .25 + V(60, 8, 24) * .75
    wound(p, g, -.80, -.42, .085, 3); wound(p, g, .84, -.26, .085, 5)
    with laid(p, g, dx=.03, dy=.10):
        shaft(p, g, a, (X(-1.36), Y(-.60 + .04)), R * .026, wood)
        shaft(p, g, b, (X(1.36), Y(-.10)), R * .026, wood, 2)
    ux, uy = -.56 * R, -.14 * g.H; L = np.hypot(ux, uy); ux, uy = ux / L, uy / L; nx, ny = -uy, ux
    for i in range(9):                                    # feathers, on both sides of the shaft
        for s in (-1, 1): x, y = X(-1.10) + ux * i * R * .028, Y(-.495) + uy * i * R * .028; limb(p, [(x, y), (x + ux * R * .06 + nx * s * R * .07, y + uy * R * .06 + ny * s * R * .07), (x + ux * R * .16 + nx * s * R * .12, y + uy * R * .16 + ny * s * R * .12)], R * .022, R * .012, cl((236, 90, 130), .75 + .3 * (i % 2)), i, .05)
    x, y = X(1.36), Y(-.10); vx, vy = .52 * R, .16 * g.H; L = np.hypot(vx, vy); vx, vy = vx / L, vy / L; q = lambda t, s: (x + vx * t * R - vy * s * R, y + vy * t * R + vx * s * R); p.poly([q(.24, 0), q(-.10, -.11), q(-.03, 0)], (226, 228, 236)); p.poly([q(.24, 0), q(-.10, .11), q(-.03, 0)], (120, 124, 140)); limb(p, [q(-.04, .02), q(-.05, .07), q(-.03, .15)], R * .02, R * .012, (130, 6, 26), 4, .1)
    limb(p, [(X(.86), Y(-.21)), (X(.885), Y(-.06)), (X(.875), Y(.10))], R * .026, R * .012, (112, 4, 22), 4, .15)
def feb_wear(p, g):
    arrow(p, g); R = g.R; X, Y = g.X, g.Y; keep = p.c.copy()                                    # the rose: the stem's between his teeth
    with laid(p, g, dx=.02, dy=.05, warm=.7):
        limb(p, [(X(-.34), Y(.60)), (X(-.05), Y(.645)), (X(.28), Y(.60)), (X(.58), Y(.46)), (X(.80), Y(.36))], R * .022, R * .024, (58, 116, 52), 5, .12)
        for u, v, a in ((-.2, .63, -1.9), (.12, .63, 1.2), (.42, .52, -1.8)): p.poly([(X(u) - R * .02, Y(v)), (X(u) + R * .02, Y(v)), (X(u) + R * .06 * np.cos(a), Y(v) + R * .07 * np.sin(a))], (120, 150, 70))
    teeth_over(p, g, keep)
    with laid(p, g, dx=.03, dy=.08):
        for a in (.5, 2.2, 3.6): limb(p, [(X(.82), Y(.36)), (X(.82) + R * .15 * np.cos(a), Y(.36) + R * .15 * np.sin(a)), (X(.82) + R * .26 * np.cos(a), Y(.36) + R * .24 * np.sin(a))], R * .035, R * .010, (62, 120, 54), 3, .05)
        petal_rose(p, X(.84), Y(.34), R * .20)
    with laid(p, g, dx=.03, dy=.08):                     # a ribbon, tied around his stem
        c = (226, 62, 106)
        for s in (-1, 1):
            t = pmask(p, curve(g.P([(.02, -.98), (.02 + s * .20, -.92), (.02 + s * .34, -.76), (.02 + s * .40, -.56)]), 8) + g.P([(.02 + s * .30, -.62), (.02 + s * .24, -.52)]) + curve(g.P([(.02 + s * .21, -.66), (.02 + s * .14, -.80), (.02, -.88)]), 8)); w = (p.y - Y(-.95)) / (g.H * .45); cloth(p, t, c, .62 + .34 * np.sin(w * 5 + s) - .12 * s, 8 + s, .04)
            m = pmask(p, curve([(X(.02), Y(-.98)), (X(.02 + s * .22), Y(-1.20)), (X(.02 + s * .50), Y(-1.14)), (X(.02 + s * .54), Y(-.94)), (X(.02 + s * .30), Y(-.84)), (X(.02), Y(-.92))], 8)); w = ((p.x - X(.02)) * s / (R * .54)); f = .55 + .55 * np.sin(np.clip(w, 0, 1) * 2.6 + .3) - .22 * s * .6 + .10 * np.sin((p.y - Y(-1.)) / R * 34 * (1.2 - np.clip(w, 0, 1))); cloth(p, m, c, f, 4 + s, .04)
            m2 = pmask(p, curve([(X(.02 + s * .28), Y(-1.06)), (X(.02 + s * .46), Y(-1.05)), (X(.02 + s * .47), Y(-.96)), (X(.02 + s * .28), Y(-.94)), (X(.02 + s * .28), Y(-1.06))], 6)); p.c[m2 & m] *= .45
        ball(p, X(.02), Y(-.95), R * .085, R * .10, c, 3, .05); [p.line(X(.02 + d), Y(-1.02), X(.02 + d * .6), Y(-.89), R * .006, cl(c, .55)) for d in (-.03, .02)]
# ------------------------------------------------------------------ March: a tall hat, and a beard that grew there
def beard(p, g, col=(206, 92, 30), n=520, long=.62):
    R = g.R; Rn = np.random.default_rng(4); A = np.linspace(PI * .03, PI * .97, 40); out = [(g.X(.93 * np.cos(a)), g.Y(.93 * np.sin(a))) for a in A]; o2 = [(g.X((.98 + .10 * np.sin(a) ** 2) * np.cos(a)), g.Y((1.0 + long * .72 * np.clip(np.sin(a), 0, 1) ** 1.5) * np.sin(a))) for a in A[::-1]]
    m = pmask(p, out + o2) & ~g.mouth; cloth(p, m, cl(col, .42), 1. + 0 * p.x, 3)
    order = sorted(range(n), key=lambda i: -Rn.random())
    for lay in range(3):
        for i in range(n // 3):
            a = PI * (.0 + 1.0 * (i + Rn.random()) / (n // 3)); si = max(0, np.sin(a)); r0 = (.80 if .25 < a / PI < .75 else .90) + .05 * lay * 0 + .10 * (2 - lay) * .5; vlow = .30 + .20 * (1 - abs(np.cos(a)) ** 1.6) + .30
            u0, v0 = r0 * np.cos(a), max(r0 * np.sin(a), 0 if abs(np.cos(a)) > .8 else .86 + .06 * Rn.random()); L = (long * (.35 + .65 * si ** 1.5) + .12) * (.70 + .22 * (2 - lay) * .7 + .25 * Rn.random()); w = .05 * np.sin(i * 1.7 + lay)
            pts = [(g.X(u0), g.Y(v0)), (g.X(u0 * 1.02 + w), g.Y(v0 + L * .40)), (g.X(u0 * .92 - w * 1.2), g.Y(v0 + L * .75)), (g.X(u0 * .78 + w * .8), g.Y(v0 + L))]; limb(p, pts, R * (.017 + .008 * Rn.random()), R * .004, cl(col, (.50 + .24 * lay) * (.85 + .35 * Rn.random()) * (1.08 - .2 * u0)), i + lay * 97, .15)
def mar_wear(p, g):
    with laid(p, g, dx=.03, dy=.10, warm=.9): beard(p, g)
    h = hat(p, g, (30, 104, 54), .64, -.06, -.01, 1.14, .18, .745, .72, .92, -.10, .05, band=(24, 22, 26), bandh=.27)
    m = h['crown']; X, Y = h['at'](.62, .30)
    with laid(p, g, on=m, dx=.03, dy=.03, warm=0):          # a clover, stuck behind the band
        limb(p, [h['at'](.60, .10), h['at'](.62, .26), h['at'](.64, .40)], g.R * .018, g.R * .014, (70, 130, 50), 3, .1); x, y = h['at'](.64, .52)
        for i in range(4):
            a = i * 1.5708 + .55
            for d in (-.42, .42): ball(p, x + g.R * .10 * np.cos(a + d * .9), y + g.R * .10 * np.sin(a + d * .9), g.R * .060, g.R * .056, (96, 200, 84), i, .05, .45)
            p.oval(x, y, g.R * .05, g.R * .05, (84, 180, 76)); p.line(x, y, x + g.R * .10 * np.cos(a), y + g.R * .10 * np.sin(a), g.R * .006, (40, 110, 44))
    b = m & (h['q'] < .27) & (np.abs(h['phi'] - .62) < .06); p.c[b] = V(24, 22, 26) * h['f'][b][:, None]; buckle(p, h, -.12, .135, .26, .165)
# ------------------------------------------------------------------ April: ears that are his, whiskers that are his
def ear(p, P, col, inner, R):
    """a long ear: fur outside, a hollow inside.  P: up the middle of it, (x, y, half its width)"""
    C = curve([(x, y) for x, y, w in P], 10); W = np.interp(np.linspace(0, 1, len(C)), np.linspace(0, 1, len(P)), [w for x, y, w in P]); L, L2, I, I2 = [], [], [], []
    for i, (x, y) in enumerate(C):
        a, b = C[max(0, i - 1)], C[min(len(C) - 1, i + 1)]; d = np.hypot(b[0] - a[0], b[1] - a[1]) + 1e-6; nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d; L.append((x + nx * W[i], y + ny * W[i])); L2.append((x - nx * W[i], y - ny * W[i])); k = .56 * np.sin(PI * min(1, .12 + .86 * i / len(C))) ** .5; I.append((x + nx * W[i] * k, y + ny * W[i] * k)); I2.append((x - nx * W[i] * k, y - ny * W[i] * k))
    m = pmask(p, L + L2[::-1]); oa_form(p, m, col, R * .07, 4, rough=.10); q = pmask(p, I + I2[::-1]) & m; e = blur(q.astype(float), R * .03); cloth(p, q, inner, .35 + .75 * np.clip(e * 2 - 1, 0, 1) - .15 * (p.x - np.mean([c[0] for c in C])) / R, 6, .06)
    Rn = np.random.default_rng(7); 
    for i in np.arange(3, len(C) - 2, .34):
        i = int(i)
        for (x, y), s in ((L[i], 1), (L2[i], -1), (I[i], -.6), (I2[i], .6)): (cx_, cy_) = C[i]; d = np.hypot(x - cx_, y - cy_) + 1e-6; k = R * .016 * (.5 + 1. * Rn.random()); sg = 1 if abs(s) == 1 else -1; limb(p, [(x, y), (x + sg * (x - cx_) / d * k * .5, y - k * .7), (x + sg * (x - cx_) / d * k, y - k * 1.0)], R * .010, R * .003, cl(col, .65 + .5 * Rn.random()), i, .05)
def apr_ears(p, cx, cy, R, H, fur=(150, 138, 160)):
    X = lambda u: cx + u * R; Y = lambda v: cy + v * H
    ear(p, [(X(-.26), Y(-.70), R * .13), (X(-.34), Y(-1.10), R * .17), (X(-.42), Y(-1.50), R * .17), (X(-.36), Y(-1.86), R * .02)], fur, (206, 112, 142), R)
    ear(p, [(X(.36), Y(-.68), R * .13), (X(.42), Y(-1.08), R * .16), (X(.56), Y(-1.36), R * .16), (X(.86), Y(-1.34), R * .15), (X(1.08), Y(-1.08), R * .02)], fur, (206, 112, 142), R)
def apr_wear(p, g, fur=(150, 138, 160)):
    R = g.R; X, Y = g.X, g.Y; Rn = np.random.default_rng(3); clean = g.shell & ~(blur(g.holes.astype(float), R * .02) > .12); u = (p.x - g.cx) / R; w = u / np.sqrt(np.clip(1 - ((p.y - g.cy) / g.H) ** 2 * .82, .06, 1)); th = np.arcsin(np.clip(w, -1, 1))
    lat = lambda v0: (p.y - Y(v0)) / R - .16 * np.cos(th) + .16                               # painted like an egg: the lines go around him
    worn_ = .80 + .25 * noise(p.w, p.h, 5, 8); z = .045 * (np.abs(((th * 3.6) % 2) - 1) - .5) * 2
    for v0, c, hh in ((-.64, (250, 220, 90), .045), (.96, (110, 200, 230), .055)): tint(p, clean & (np.abs(lat(v0) - z) < hh), c, .80 * worn_)
    for v0, c in ((-.80, (240, 120, 160)), (-.49, (120, 220, 190))): tint(p, clean & (((th * 3.6 + .5) % 1 - .5) ** 2 / .055 + (lat(v0) / .032) ** 2 < 1), c, .85 * worn_)
    with laid(p, g, dx=.02, dy=.05, warm=.2):             # fur where the ears come out
        for x0 in (-.27, .37):
            for i in range(34): d = (i / 33. * 2 - 1); x = X(x0 + d * .17); y = Y(-np.sqrt(max(0, 1 - (x0 + d * .17) ** 2)) + .05 - .03 * (1 - d * d)); limb(p, [(x, y - R * .05), (x + R * .03 * d, y + R * .03), (x + R * .07 * d + R * .02 * (Rn.random() - .5), y + R * (.07 + .06 * Rn.random()))], R * .018, R * .004, cl(fur, .75 + .5 * Rn.random()), i, .05)
    top = p.c.copy(); lip = g.mouth                       # two teeth, from under his lip
    with laid(p, g, dx=.02, dy=.04, warm=.35):
        for s in (-1, 1):
            m = pmask(p, curve([(X(s * .075 - .062), Y(.40)), (X(s * .075 + .062), Y(.40)), (X(s * .075 + .066), Y(.70)), (X(s * .075 + .03), Y(.80)), (X(s * .075 - .03), Y(.80)), (X(s * .075 - .066), Y(.70)), (X(s * .075 - .062), Y(.40))], 6)); a = (p.x - X(s * .075)) / (R * .066); cloth(p, m, (246, 238, 208), (1.02 - .34 * a * a - .12 * a) * (.62 + .38 * smooth(Y(.46), Y(.58), p.y)), 4, .03)
            limb(p, [(X(s * .075 + .02), Y(.60)), (X(s * .075), Y(.68)), (X(s * .075 + .012), Y(.76))], R * .004, R * .003, (150, 130, 90), 3, .1)
    gum = g.shell & ~lip & (p.y < Y(.52)) & (np.abs(p.x - g.cx) < R * .17) & (p.y > Y(.36)); p.c[gum] = top[gum]; edge = shift(gum, 0, 3) & ~gum & (np.abs(p.x - g.cx) < R * .15); p.c[edge] *= .55
    for s in (-1, 1):                                     # whiskers: they start somewhere, and they droop
        for k in range(4):
            x, y = X(s * (.20 + .055 * (k % 2))), Y(.13 + .055 * k); p.oval(x, y, R * .017, R * .015, cl(g.skin, .35)); q = [(x, y), (X(s * .62), Y(-.02 + .09 * k)), (X(s * (1.04 + .05 * (k % 2))), Y(.02 + .15 * k))]
            with laid(p, g, dx=.015, dy=.045, k=.42, warm=.25): limb(p, q, R * .0125, R * .003, (236, 232, 242), k, .02)
    with laid(p, g, dx=.01, dy=.05, warm=.3): m = pmask(p, curve([(X(-.12), Y(.02)), (X(0), Y(-.03)), (X(.12), Y(.02)), (X(.05), Y(.12)), (X(0), Y(.15)), (X(-.05), Y(.12)), (X(-.12), Y(.02))], 7)); oa_form(p, m, (236, 112, 142), R * .05, 3, rough=.05)
    gleam(p, X(-.035), Y(.02), R * .03, .6); limb(p, [(X(0), Y(.14)), (X(.004), Y(.24)), (X(0), Y(.33))], R * .008, R * .006, cl(g.skin, .3), 3, .1)
# ------------------------------------------------------------------ May: a wreath, and it's growing on him
def flower(p, x, y, r, col, face=False, squeeze=1., seed=0, mid=(246, 200, 76)):
    for k, (d, s, b) in enumerate(((.70, .40, .72), (.58, .36, 1.))):
        for i in range(7): a = i * .8976 + seed + k * .45; ball(p, x + r * d * np.cos(a) * squeeze, y + r * d * np.sin(a) * .94, r * s * (.55 + .45 * squeeze), r * s * .92, cl(col, b), i, .05, .36)
    p.c[p.O(x, y, r * .46 * squeeze, r * .44)] *= .55; ball(p, x, y, r * .38 * squeeze, r * .36, mid, 3, .12, .42)
    if face: [p.oval(x + s * r * .14 * squeeze, y - r * .08, r * .06, r * .09, (30, 4, 10)) for s in (-1, 1)]; p.poly([(x - r * .20 * squeeze, y + r * .08), (x + r * .20 * squeeze, y + r * .08), (x, y + r * .26)], (60, 0, 10))
def foil(p, x, y, a, L, w, col, seed=0):
    dx, dy = np.cos(a), np.sin(a); q = lambda t, s: (x + dx * L * t - dy * w * s, y + dy * L * t + dx * w * s); m = pmask(p, curve([q(0, 0), q(.35, .9), q(.7, .7), q(1, 0), q(.7, -.7), q(.35, -.9), q(0, 0)], 6)); v = (-(p.x - x) * dy + (p.y - y) * dx) / w; t = ((p.x - x) * dx + (p.y - y) * dy) / L; cloth(p, m, col, .78 + .30 * np.sign(v) * -np.sign(dx + .01) * 1. * (np.abs(v) > .05) - .25 * v * v + .10 * np.sin((t * 9 - np.abs(v) * 2) * 6.283 * .5), seed, .06); p.line(*q(0, 0), *q(.95, 0), max(.4, w * .06), cl(col, .5))
def may_wear(p, g):
    R = g.R; X, Y = g.X, g.Y; vine_, leaf_ = (74, 116, 48), (70, 150, 62); Rn = np.random.default_rng(5)
    with laid(p, g, dx=.03, dy=.07, warm=.4):             # down his cheeks: close to him, in and out of the cracks
        for s, L in ((-1, ((.90, -.42), (.965, -.10), (.93, .22), (.80, .50), (.70, .62))), (1, ((.90, -.42), (.97, -.12), (.95, .16), (.86, .34)))):
            limb(p, g.P([(s * a, b) for a, b in L]), R * .035, R * .010, vine_, 5 + s, .22); C = curve(g.P([(s * a, b) for a, b in L]), 5)
            for i in range(3, len(C) - 1, 4): foil(p, *C[i], (PI if s < 0 else 0) + (.9 if (i // 4) % 2 else -.7) * s + PI * ((i // 4) % 2), R * .15, R * .055, cl(leaf_, .8 + .3 * Rn.random()), i)
    ringp = lambda a, k=0: g.ring(a, .62 + k, .20, 1.06)
    with laid(p, g, dx=.03, dy=.11, k=.72, warm=.5):
        for j, ph in enumerate((0, 2.1, 4.2)): limb(p, [ringp(a, .05 * np.sin(a * 7 + ph)) for a in np.linspace(-1.5, 1.5, 22)], R * .036, R * .036, cl(vine_, .75 + .2 * j), j, .15)
        for i in range(26): a = -1.4 + i * .112; x, y = ringp(a, .05 * (-1) ** i); foil(p, x, y, -PI / 2 + a * .8 + (.9 if i % 2 else -.9) + (PI * .75 if i % 3 == 0 else 0), R * .20, R * .070, cl(leaf_, .65 + .45 * Rn.random()), i)
    F = ((-1.22, .15, (232, 110, 160)), (1.20, .15, (238, 238, 246)), (-.80, .20, (244, 206, 70)), (.78, .19, (160, 116, 226)), (-.40, .15, (238, 238, 246)), (.40, .16, (240, 140, 80)), (0, .235, (214, 32, 62)))
    for i, (a, r, c) in enumerate(F):
        with laid(p, g, on=np.ones_like(g.on) & (p.a > 0), dx=.02, dy=.05, k=.55, warm=.35): x, y = ringp(a, .02 + .04 * (i % 2)); flower(p, x, y, R * r, c, i in (2, 3, 6), .62 + .38 * np.cos(a), i * .7)
# ------------------------------------------------------------------ June: a straw hat, and he's peeling
def jun_wear(p, g):
    R = g.R; X, Y = g.X, g.Y
    for u, v, r, sd in ((-.70, .36, .17, 3), (.74, .30, .13, 5), (-.36, .86, .10, 7), (.02, -.30, .09, 9)):       # it comes off in sheets
        d = np.hypot((p.x - X(u)) / (R * r), (p.y - Y(v)) / (R * r * .8)) + .55 * noise(p.w, p.h, R * .09, sd); m = (d < .85) & g.shell & ~g.mouth; e = m & ~shift(m, -1.6, -2.2); lipm = shift(m, 1.8, 2.4) & ~m & g.shell & ~g.holes; tint(p, m, (255, 186, 160), .72); p.c[lipm] = p.c[lipm] * .35 + V(250, 214, 190) * .62; q = shift(lipm, 1.2, 1.8) & ~lipm & ~m & g.shell; p.c[q] *= .55
    h = hat(p, g, (226, 184, 104), .66, .08, .02, 1.42, .17, .74, .60, .82, .11, 0, band=(206, 40, 52), bandh=.22, dome=True, weave=True); Rn = np.random.default_rng(4)
    for i in range(46):                                   # frayed
        a = Rn.random() * 6.283; r = 1.41; A, B = r * np.cos(a), r * .17 * np.sin(a) + .11 * abs(np.cos(a)) ** 2.4; c, s = np.cos(.08), np.sin(.08); x, y = X(.02) + (A * c - B * s) * R, Y(-.66) + (A * s + B * c) * R; p.line(x, y, x + R * (.05 + .06 * Rn.random()) * np.cos(a) * 1.2, y + R * .05 * (Rn.random() - .2), R * .007, (214, 172, 96))
    x, y = h['at'](.95, .12)
    with laid(p, g, on=h['M'], dx=.03, dy=.03, warm=0): [foil(p, x, y, a, R * L, R * .05, c, 3) for a, L, c in ((-1.0, .34, (236, 236, 226)), (-.55, .30, (90, 170, 200)))]; ball(p, x, y, R * .05, R * .05, (206, 40, 52))
# ------------------------------------------------------------------ July: stars, stripes and a short fuse
def jul_wear(p, g):
    R = g.R; u = (p.x - g.cx) / R; v = (p.y - g.cy) / g.H; w = np.clip(u / np.sqrt(np.clip(1 - v * v * .82, .06, 1)), -1, 1); th = np.arcsin(w); clean = g.shell & ~(blur(g.holes.astype(float), R * .03) > .10); wear_ = np.clip(1.02 + .8 * noise(p.w, p.h, R * .12, 8) + .4 * noise(p.w, p.h, R * .04, 9), 0, 1) * smooth(.34, -.06, v + .16 * noise(p.w, p.h, R * .10, 11))      # paint, and it's flaking; along his ribs
    left = clean & (th < -.10) & (v > -.75); s = np.floor((th + 1.6) * 4.5 / 1.0) % 2; tint(p, left & (s == 0), (206, 30, 44), .72 * wear_); tint(p, left & (s == 1), (232, 226, 214), .52 * wear_); tint(p, clean & (th > .10), (44, 72, 180), .74 * wear_)
    from july import star
    for a, b, r in ((.98, -.36, .085), (1.16, -.10, .07), (.30, -.36, .06)):
        x, y = g.X(np.sin(a) * np.sqrt(1 - b * b)), g.Y(b); q = p.copy(); star(q, x, y, R * r, (240, 236, 220)); m = (np.abs(q.c - p.c).sum(-1) > 1) & clean; tint(p, m, (244, 240, 226), .9 * np.clip(wear_ + .15, 0, 1))
    h = hat(p, g, (226, 222, 212), .66, -.05, 0, 1.08, .18, .75, .80, .86, -.08, .04); m = h['crown']; st = (np.floor((h['phi'] + 1.5708) / (PI / 9)) % 2 == 0) & m & (h['q'] > .36); p.c[st] *= V(.92, .16, .20); b = m & (h['q'] <= .36); cloth(p, b, (40, 62, 160), h['f'] * 1.05, 4, .05); p.c[m & (np.abs(h['q'] - .37) < .016)] *= .55
    for a in (-1.0, -.52, 0, .52, 1.0):
        x, y = h['at'](a, .19); q = p.copy(); star(q, 0 + x, y, R * .10, (244, 240, 226)); mm = (np.abs(q.c - p.c).sum(-1) > 1); X0 = (p.x - x) / np.cos(a) + x; sel = b & (np.abs(X0 - x) < R * .11) & (np.abs(p.y - y) < R * .11)
        X1, Y1 = X0 - x, p.y - y; an = np.arctan2(Y1, X1) + PI / 2; k = np.abs(((an / (PI * .4)) + .5) % 1 - .5) * 2; rr = R * .10 * (1 - .60 * k); mm = sel & (np.hypot(X1, Y1) < rr); cloth(p, mm, (244, 240, 226), h['f'] * 1.1, 3, .03)
    x, y = h['at'](.1, .90); from july import spark                                             # the fuse comes out of the top
    p.oval(x, y - R * .02, R * .06, R * .025, (40, 30, 30)); limb(p, [(x, y), (x + R * .04, y - R * .14), (x + R * .16, y - R * .20), (x + R * .26, y - R * .16)], R * .034, R * .026, (206, 190, 150), 3, .16); spark(p, x + R * .26, y - R * .16, R * .10); q = blur((np.hypot(p.x - x - R * .26, p.y - y + R * .16) < R * .1).astype(float), R * .14); p.c += (q * h['M'])[..., None] * V(255, 190, 80) * .8
# ------------------------------------------------------------------ August: it grew on him, down there
def aug_fins(p, cx, cy, R, H):
    X = lambda u: cx + u * R; Y = lambda v: cy + v * H
    for s in (-1, 1):
        tips = [(1.30, -.66), (1.48, -.36), (1.50, -.02), (1.36, .28), (1.14, .46)]; e = []
        for i, (a, b) in enumerate(tips):
            e.append((a, b)); 
            if i < 4: a2, b2 = tips[i + 1]; e.append(((a + a2) / 2 - .11, (b + b2) / 2))
        m = pmask(p, [(X(s * .80), Y(-.40))] + [(X(s * a), Y(b)) for a, b in e] + [(X(s * .80), Y(.34))]); d = np.hypot((p.x - X(s * .8)) / R, (p.y - Y(-.02)) / H); cloth(p, m, (130, 92, 180), .42 + .85 * np.clip(d, 0, .8) - .12 * s, 5, .10); p.c[m] = p.c[m] * .9 + (np.clip(d - .25, 0, 1)[..., None] * V(40, 90, 90))[m]
        for a, b in tips: limb(p, [(X(s * .82), Y(-.04 + b * .35)), (X(s * (a + .82) / 2), Y(b * .72 - .03)), (X(s * a), Y(b))], R * .036, R * .010, (92, 74, 150), int(a * 9), .1)
def barnacle(p, x, y, r, seed=1):
    ball(p, x, y, r, r * .84, (190, 186, 170), seed, .16, .34); [p.line(x + r * .45 * np.cos(a), y + r * .36 * np.sin(a), x + r * .95 * np.cos(a), y + r * .78 * np.sin(a), r * .05, (120, 116, 104)) for a in np.arange(8) * .785 + seed]; p.oval(x, y - r * .06, r * .46, r * .38, (226, 220, 200)); p.oval(x, y - r * .03, r * .36, r * .29, (30, 34, 40)); p.line(x - r * .18, y - r * .1, x + r * .1, y + r * .1, r * .06, (150, 170, 160))
def kelp(p, pts, w, col, seed=1):
    limb(p, pts, w * .5, w * .22, cl(col, .8), seed, .1); C = curve(pts, 7); Rn = np.random.default_rng(seed)
    for i in range(2, len(C) - 1, 3): a = np.arctan2(C[i + 1][1] - C[i][1], C[i + 1][0] - C[i][0]); foil(p, *C[i], a + (.55 if (i // 3) % 2 else -.55), w * 3.6, w * .85, cl(col, .7 + .5 * Rn.random()), i)
def aug_wear(p, g):
    R = g.R; X, Y = g.X, g.Y; skin = g.skin
    for s in (-1, 1):                                     # gills
        for i in range(3): limb(p, g.P([(s * (.90 - i * .055), -.16 + i * .05), (s * (.93 - i * .055), .02 + i * .02), (s * (.88 - i * .055), .18)]), R * .016, R * .006, cl(skin, .28), i, .1)
    with laid(p, g, dx=.03, dy=.06, warm=.3):             # the lure: his stem, once
        limb(p, g.P([(.0, -.80), (.02, -1.06), (.12, -1.34), (.40, -1.56), (.72, -1.50), (.92, -1.22)]), R * .13, R * .022, cl(skin, .92), 5, .16); [limb(p, g.P([(.0 + d * .04, -.98), (.0 + d * .13, -.90), (.0 + d * .24, -.80 + abs(d) * .02)]), R * .075, R * .02, cl(skin, .95), 7 + d, .2) for d in (-2, -1, 1, 2)]
    x, y = X(.94), Y(-1.10); m = p.O(x, y, R * .11, R * .14); glow(p, m, (120, 255, 230), R * .26, .8); glow(p, m, (120, 255, 230), R * .08, .6); ball(p, x, y, R * .11, R * .14, (190, 255, 240), 3, .04, .75); gleam(p, x - R * .03, y - R * .05, R * .04, .8); q = np.exp(-((p.x - x) ** 2 + (p.y - y) ** 2) / (R * .75) ** 2) * g.shell; p.c += q[..., None] * V(60, 150, 130) * .55
    with laid(p, g, dx=.035, dy=.07, k=.68, warm=.4):     # over his head, and down it, along the ribs
        for i, L in enumerate((((-.10, -.98), (-.38, -.86), (-.62, -.62), (-.84, -.26), (-.90, .04)), ((-.02, -.97), (-.10, -.80), (-.10, -.55), (-.06, -.34)), ((.14, -.97), (.44, -.84), (.72, -.62), (.86, -.42)))): kelp(p, g.P(L), R * .055, (58, 128, 62), i + 3)
    for cl_, sd in ((((-.80, .40, .10), (-.70, .55, .075), (-.88, .24, .06), (-.60, .68, .05), (-.76, .66, .04)), 1), (((.78, .46, .11), (.87, .28, .07), (.66, .62, .07), (.90, .10, .045), (.80, .64, .045)), 4), (((.54, -.72, .08), (.66, -.62, .055), (.44, -.80, .045)), 8)):
        for i, (u, v, r) in enumerate(cl_):
            with laid(p, g, dx=.02, dy=.035, k=.7, warm=.2): barnacle(p, X(u), Y(v), R * r, sd + i)
# ------------------------------------------------------------------ September: the teacher's hat, and somebody lives in him
def sep_wear(p, g):
    R = g.R; X, Y = g.X, g.Y; from october_bosses import form
    q = np.exp(-((p.x - X(-.40)) / (R * .20)) ** 2 - ((p.y - Y(-.66)) / (R * .10)) ** 2) * g.shell; p.c += q[..., None] * 90                  # he's been polished
    bite = np.zeros(p.a.shape, bool)
    for u, v, r in ((1.00, .30, .17), (.97, .52, .19), (.86, .74, .16)): bite |= p.O(X(u), Y(v), R * r, R * r)
    bite &= g.shell & ~g.mouth; e = blur(bite.astype(float), R * .03); p.put(bite, V(238, 222, 176), .55 + .55 * np.clip(e * 2 - 1, 0, 1) + .10 * noise(p.w, p.h, 3, 5)); rim = shift(bite, -1.8, -1.6) & ~bite & g.shell; p.c[rim] = p.c[rim] * .5 + V(255, 170, 150) * .45; ins = bite & ~shift(bite, 2.6, 2.); p.c[ins] *= .62
    tilt, ln = .17, -.06; h = hat(p, g, (40, 40, 58), .60, ln, 0, .775, .20, .765, .74, .42, 0, 0); at = lambda a, b: (X(0) + (a * np.cos(ln) - b * np.sin(ln)) * R, Y(-.60) + (a * np.sin(ln) + b * np.cos(ln)) * R)      # a cap that fits, and a board on it
    top = [at(-1.24, -.52), at(.10, -.86), at(1.24, -.50), at(-.10, -.12)]; edge = [at(-1.24, -.52), at(-.10, -.12), at(1.24, -.50), at(1.24, -.445), at(-.10, -.06), at(-1.24, -.465)]; mt, me = pmask(p, top), pmask(p, edge); sh = blur(shift(mt | me, 1, R * .13).astype(float), R * .04) * .72; sh[mt | me] = 0; on = h['M'] | g.shell; p.c[on] *= (1 - sh)[..., None][on]; cloth(p, me, (40, 40, 58), .42 + 0 * p.x, 3); cloth(p, mt, (44, 44, 64), 1.02 - .28 * (p.x - X(0)) / R + .35 * (Y(-1.2) - p.y) / R, 4, .09)
    bx, by = at(0, -.49); ball(p, bx, by, R * .055, R * .038, (60, 60, 84), 3, .05)
    with laid(p, g, on=mt | g.on, dx=.02, dy=.05, k=.6, warm=.3):          # over the edge, and it hangs
        ex, ey = at(.72, -.30); limb(p, [(bx, by), ((bx + ex) / 2, (by + ey) / 2 - 2), (ex, ey), (ex + R * .03, ey + R * .20), (ex + R * .02, ey + R * .42)], R * .018, R * .018, GOLD_, 3, .08); tx, ty = ex + R * .02, ey + R * .42; [limb(p, [(tx, ty), (tx + d * R * .035, ty + R * .12), (tx + d * R * .045, ty + R * .27)], R * .014, R * .010, cl(GOLD_, .7 + .15 * ((d + 9) % 3)), d + 9, .1) for d in (-2, -1.3, -.6, 0, .6, 1.3, 2)]; ball(p, tx, ty, R * .042, R * .05, GOLD_, 2)
    hx, hy = X(-.80), Y(.44); m = p.O(hx, hy, R * .115, R * .10); r_ = blur(m.astype(float), R * .02); p.put((r_ > .12) & g.shell, V(226, 190, 130), .8); p.put(m, V(46, 14, 10)); keep = p.c.copy()       # a hole; out of it, somebody
    with laid(p, g, dx=.05, dy=.08, k=.65, warm=.2):
        W = [(hx + R * .02, hy + R * .02), (X(-.92), Y(.36)), (X(-1.10), Y(.34)), (X(-1.20), Y(.14)), (X(-1.12), Y(-.06)), (X(-1.00), Y(-.10))]; limb(p, W, R * .068, R * .066, (150, 198, 84), 6, .05); C = curve(W, 14)
        for i in range(8, len(C) - 6, 6): (a, b), (c, d) = C[i], C[i + 1]; L = np.hypot(c - a, d - b) + 1e-6; nx, ny = -(d - b) / L, (c - a) / L; limb(p, [(a - nx * R * .058, b - ny * R * .058), (a + (c - a) / L * R * .014, b + (d - b) / L * R * .014), (a + nx * R * .058, b + ny * R * .058)], R * .008, R * .008, (96, 140, 50), i, .05)
        ball(p, X(-.98), Y(-.12), R * .088, R * .082, (166, 212, 96), 4, .05); [(ball(p, X(-.95) + s * R * .036, Y(-.15), R * .030, R * .034, (250, 250, 240), 2, 0, .6), p.oval(X(-.94) + s * R * .036, Y(-.145), R * .013, R * .018, (10, 10, 10))) for s in (-1, 1)]; p.line(X(-.985), Y(-.075), X(-.915), Y(-.085), R * .008, (60, 40, 20))
    low = m & (p.y > hy + R * .045); p.c[low] = keep[low]; dk = m & ~low; p.c[dk] *= .45
# ------------------------------------------------------------------ November: he's been carved
def nov_fan(p, cx, cy, R, H, n=15):
    for row, (k, L, w, d) in enumerate(((1.0, 1.42, .20, .30), (.86, 1.10, .17, .25))):
        for i in range(n - row * 2):
            a = np.linspace(-PI + .02, -.02, n - row * 2)[i]; dx, dy = np.cos(a), np.sin(a); x, y = cx + dx * R * .45, cy + R * .10 + dy * R * .42; q = lambda t, s: (x + dx * R * L * t - dy * R * w * s, y + dy * R * L * t + dx * R * w * s); c = ((168, 74, 34), (206, 138, 58), (112, 52, 36))[(i + row) % 3]
            m = pmask(p, curve([q(0, -.25), q(.55, -.85), q(.88, -.8), q(1.0, 0), q(.88, .8), q(.55, .85), q(0, .25), q(0, -.25)], 6)); sh = blur(shift(m, 1.5, 4).astype(float), 4) * .5; sh[m] = 0; p.c *= (1 - sh)[..., None]; t = ((p.x - x) * dx + (p.y - y) * dy) / (R * L); s = (-(p.x - x) * dy + (p.y - y) * dx) / (R * w); f = .95 - .28 * s * s - .25 * s * np.sign(dx) + .16 * np.sin((t * 26 - np.abs(s) * 4.5) * 2.2); cloth(p, m, c, f, i, .06)
            bar = m & (np.abs(t - .80 + .06 * s * s) < .035); p.c[bar] = V(50, 30, 28) * np.clip(f, .3, 1.2)[bar][:, None]; tip = m & (t > .835 - .06 * s * s); p.c[tip] = V(238, 218, 168) * np.clip(f, .3, 1.15)[tip][:, None]; p.line(*q(.1, 0), *q(.95, 0), R * .012, (60, 40, 30))
def nov_wear(p, g):
    R = g.R; X, Y = g.X, g.Y; from october_bosses import form; steel = (186, 192, 206)
    u = (p.x - g.cx) / R; run = -.60 + .10 * np.sin(u * 7) + .16 * np.exp(-((u + .56) / .07) ** 2) + .34 * np.exp(-((u + .88) / .05) ** 2) + .24 * np.exp(-((u - .02) / .055) ** 2) + .20 * np.exp(-((u - .80) / .06) ** 2); clean = ~(blur(g.holes.astype(float), R * .02) > .1); m = g.shell & clean & (p.y < Y(run)); base = p.c.copy(); sh = blur(shift(m, .6, 2.6).astype(float), 1.6) * .55; sh[m | ~g.shell] = 0; p.c *= (1 - sh)[..., None]
    e = blur(m.astype(float), R * .035); th = np.clip(e * 2 - 1, 0, 1); s = (base.sum(-1) / 300.); p.put(m, V(108, 52, 18), np.clip(.42 + .8 * s + .25 * (1 - th), .2, 1.5)); wet = m & (th > .12) & (th < .42) & (shift(m, 0, -5)); p.c[wet] += 34; [gleam(p, X(a), Y(b), R * r, .42) for a, b, r in ((-.34, -.80, .05), (.30, -.84, .045), (-.86, -.36, .03), (.02, -.44, .03), (-.56, -.52, .025))]       # gravy: thick, wet, and it runs
    for (a, b), (c, d), sd in (((.40, -.70), (.74, -1.62), 3), ((-.36, -.74), (-.74, -1.52), 6)):
        wound(p, g, a, b, .075, sd, glowk=.6); hx, hy, tx, ty = X(a), Y(b), X(c), Y(d); L = np.hypot(tx - hx, ty - hy); dx, dy = (tx - hx) / L, (ty - hy) / L; q = lambda t, s: (hx + dx * R * t - dy * R * s, hy + dy * R * t + dx * R * s)
        with laid(p, g, on=g.on | (p.a > 0) & g.shell, dx=.05, dy=.10, warm=.3):
            if a > 0:                                     # the fork, in up to the neck of it
                [limb(p, [q(-.02, s * .085), q(.12, s * .095), q(.24, s * .07)], R * .021, R * .023, steel, 3, .03) for s in (-1, -.33, .33, 1)]; form(p, pmask(p, curve([q(.20, -.105), q(.30, -.085), q(.38, -.03), q(.38, .03), q(.30, .085), q(.20, .105), q(.20, -.105)], 5)), steel, R * .03, 3, rough=.04); limb(p, [q(.36, 0), q(.46, 0), q(.54, 0)], R * .024, R * .028, steel, 3, .02); limb(p, [q(.54, 0), q(.76, 0), q(1.02, 0)], R * .050, R * .058, (96, 56, 38), 4, .08); [ball(p, *q(t, 0), R * .015, R * .015, steel, 1, 0) for t in (.64, .90)]
            else:                                         # the knife, in up to the handle, nearly
                bl = pmask(p, [q(-.02, -.075), q(.42, -.095), q(.42, .03), q(-.02, .05)]); v = ((p.x - hx) * -dy + (p.y - hy) * dx) / R; cloth(p, bl, steel, .75 + .35 * (v > -.03) - 2.2 * (v + .02) * (v < -.03), 3, .03); limb(p, [q(.42, -.10), q(.43, -.03), q(.42, .05)], R * .030, R * .030, (150, 150, 160), 3, .02); limb(p, [q(.44, -.03), q(.68, -.03), q(.94, -.05)], R * .056, R * .066, (72, 42, 32), 4, .08); [ball(p, *q(t, -.035), R * .016, R * .016, steel, 1, 0) for t in (.56, .69, .82)]
        for i in range(6): t = i * 1.05 + sd; ball(p, hx + R * .085 * np.cos(t), hy + R * .055 * np.sin(t), R * .026, R * .020, (116, 58, 22), i, .1)
# ------------------------------------------------------------------ December: the hat fits, the lights are real
def santa_hat(p, g, lamps=None, red=(196, 26, 40)):
    R = g.R; X, Y = g.X, g.Y; from october_bosses import form; c0 = p.c.copy(); rp = lambda a, k=0.: g.ring(a, .64 + k, .19, 1.06)
    L = [rp(a, .04) for a in np.linspace(-1.5, 1.5, 15)]; m = pmask(p, L + curve([(X(.86), Y(-.70)), (X(.90), Y(-1.10)), (X(.72), Y(-1.42)), (X(.30), Y(-1.62)), (X(-.12), Y(-1.52)), (X(-.52), Y(-1.20)), (X(-.80), Y(-.72))], 9)); form(p, m, red, R * .20, 5, rough=.10, grain=1.6)
    arm = pmask(p, curve([(X(.34), Y(-1.62)), (X(.76), Y(-1.54)), (X(1.08), Y(-1.22)), (X(1.20), Y(-.72)), (X(1.18), Y(-.36)), (X(1.02), Y(-.36)), (X(.96), Y(-.72)), (X(.82), Y(-1.02)), (X(.56), Y(-1.18)), (X(.30), Y(-1.24)), (X(.34), Y(-1.62))], 9)); s = blur(shift(arm, -3, 5).astype(float), R * .05) * .6; s[arm | ~m] = 0; p.c *= (1 - s)[..., None]; form(p, arm, red, R * .12, 6, rough=.10, grain=1.6)       # it folds over, and hangs
    for q in ([(.30, -1.58), (.44, -1.38), (.40, -1.16)], [(.02, -1.50), (.26, -1.28), (.50, -1.02)], [(-.36, -1.22), (-.10, -1.10), (.18, -.90)], [(.86, -1.36), (.90, -1.18), (.84, -1.04)], [(1.10, -.94), (1.06, -.84), (.98, -.78)]): limb(p, g.P(q), R * .022, R * .006, cl(red, .60), 3, .1)
    fluff(p, [rp(a) for a in np.linspace(-1.52, 1.52, 13)], R * .15, seed=3); fluff(p, [(X(1.08), Y(-.26)), (X(1.10), Y(-.22)), (X(1.12), Y(-.26))], R * .24, seed=5); M = np.abs(p.c - c0).sum(-1) > 12; cast(p, g, M, .02, .14, .055, .74); w = blur(g.holes.astype(float), R * .16); p.c[M] += (w[..., None] * V(*g.fire) * .34)[M]
    if lamps: wire(p, g, [(X(-.66), Y(-.86)), (X(-.30), Y(-.98)), (X(.14), Y(-1.02)), (X(.52), Y(-.98)), (X(.80), Y(-.92))], lamps, M); wire(p, g, [(X(-.40), Y(-1.30)), (X(-.12), Y(-1.32)), (X(.22), Y(-1.40)), (X(.44), Y(-1.58))], lamps, M, 2)
    return M
def wire(p, g, pts, lamps, on, k=0, n=5, r=.042):
    R = g.R; C = curve(pts, 16)
    with laid(p, g, on=on, dx=.01, dy=.03, k=.6, warm=0): limb(p, pts, R * .011, R * .011, (24, 60, 36), 3, .1)
    for i in range(n if len(pts) > 4 else n - 1): x, y = C[int((i + .5) / (n if len(pts) > 4 else n - 1) * (len(C) - 1))]; c = lamps[(i + k) % len(lamps)]; m = p.O(x, y + R * .055, R * r, R * r * 1.35); glow(p, m, c, R * .10, .75); p.rect(x - R * .020, y - R * .005, R * .040, R * .035, (40, 80, 50)); ball(p, x, y + R * .06, R * r, R * r * 1.35, cl(c, 1.1), 1, 0, .72); gleam(p, x - R * .012, y + R * .035, R * .018, .7)
def dec_wear(p, g):
    from december import LAMPS
    santa_hat(p, g, LAMPS)
# ------------------------------------------------------------------ his clothes
def body_feb(p, cx):
    T = torso(p, cx, (52, 22, 42), seed=3); [seam(p, T, x, x * .3, 1.4, .62) for x in (-.62, -.40, .40, .62)]; m = T[0] & (np.abs(p.x - cx) < 34 - .30 * (p.y - 196)) & (p.y < 304); cloth(p, m, (236, 222, 206), T[2] * 1.05, 4)
    for i in range(4):                                    # a lace front, in folds
        y = 206 + i * 19; w = 30 - i * 5; n = 5; q = pmask(p, [(cx - w, y - 6)] + [(cx + w, y - 6)] + [(cx + w * (1 - 2 * k / (n * 4)), y + 24 - 5 * np.abs(np.sin(k / 4 * PI + .4)) - 7 * abs(1 - 2 * k / (n * 4)) ** 2) for k in range(n * 4 + 1)]); e = blur(shift(q, 1, 4).astype(float), 2) * .6; e[q] = 0; p.c *= (1 - e)[..., None]; a = (p.x - cx) / w; cloth(p, q, (240, 228, 214), .78 + .22 * np.cos(a * 12 + i) - .18 * a + .012 * (p.y - y), 5 + i, .04); ed = q & ~shift(q, 0, -2.2); p.c[ed] *= 1.12
    for s in (-1, 1): q = pmask(p, [(cx + s * 24, 200), (cx + s * 58, 206), (cx + s * 46, 250), (cx + s * 10, 292)]) & T[0]; e = shift(q, 2 * -s, 4) & ~q & T[0]; p.c[e] *= .5; cloth(p, q, (96, 20, 46), T[2] * 1.1, 6 + s, .05)
    from kit import heart_, glim; glim(p, heart_(p, cx, 284, 8), (255, 70, 110), (255, 20, 80), 6)
def body_mar(p, cx, coat=(28, 96, 50)):
    T = torso(p, cx, coat, seed=3); seam(p, T, 0, 0, 1.6, .5)
    for s in (-1, 1): q = pmask(p, [(cx + s * 4, 214), (cx + s * 40, 198), (cx + s * 62, 216), (cx + s * 40, 244), (cx + s * 6, 262)]) & T[0]; e = shift(q, 1.5 * -s, 4) & ~q & T[0]; p.c[e] *= .5; cloth(p, q, cl(coat, .72), T[2] * 1.15, 6 + s, .05)
    belt(p, T, 266, 15, (30, 26, 24), cx); plate(p, cx, 274, 34, 24); [button(p, cx + 14, y, 5, GOLD_) for y in (240, 256)]
def body_apr(p, cx, fur=(150, 138, 160)):
    T = torso(p, cx, fur, seed=5, amt=.05); Rn = np.random.default_rng(3); belly = p.O(cx, 296, 62, 66) & T[0]; e = blur(belly.astype(float), 6)[..., None]; p.c = p.c * (1 - e) + V(214, 204, 216) * np.clip(T[2], .2, 1.2)[..., None] * e
    for i in range(1500): x, y = cx + (Rn.random() * 2 - 1) * 106, 200 + Rn.random() * 104; yi, xi = min(p.a.shape[0] - 1, int(y * S)), int(x * S); T[0][yi, xi] and limb(p, [(x, y), (x + (x - cx) * .02, y + 3.5), (x + (x - cx) * .05, y + 7.5)], .7, .2, tuple(p.c[yi, xi] * (.95 + .5 * Rn.random()) + 4), i, .05)
    for s in (-1, 1):                                     # a bow tie, tied
        m = pmask(p, curve([(cx, 238), (cx + s * 20, 224), (cx + s * 44, 226), (cx + s * 46, 254), (cx + s * 20, 253), (cx, 243)], 7)); q = blur(shift(m, 1, 6).astype(float), 4) * .6; q[m | ~T[0]] = 0; p.c *= (1 - q)[..., None]; w = np.abs(p.x - cx) / 46; cloth(p, m, (226, 74, 110), .52 + .55 * np.sin(np.clip(w, 0, 1) * 2.4 + .35) + .10 * np.sin((p.y - 240) * .9 * (1.3 - w)), 8 + s, .04)
    ball(p, cx, 240, 9, 10, (244, 212, 84), 3, .05)
def body_may(p, cx, bark=(92, 104, 60)):
    T = torso(p, cx, bark, seed=5, amt=.18); vine_ = (74, 116, 48); Rn = np.random.default_rng(8)
    for i in range(3):
        q = [(cx - 104 + i * 4, 232 + i * 24), (cx - 50, 246 + i * 22), (cx, 252 + i * 21), (cx + 50, 243 + i * 23), (cx + 104 - i * 4, 226 + i * 25)]; c = p.c.copy(); limb(p, q, 4.6, 4.2, cl(vine_, .85 + .12 * i), i, .2); M = np.abs(p.c - c).sum(-1) > 1; s = blur(shift(M, 1, 4).astype(float), 2.4) * .6; s[M | ~T[0]] = 0; p.c *= (1 - s)[..., None]; C = curve(q, 5)
        for j in range(2, len(C) - 1, 2): foil(p, *C[j], (1 if j % 4 else -1) * 1.1 + PI * (j % 3 == 0), 15 + 5 * Rn.random(), 5, cl((70, 150, 62), .7 + .4 * Rn.random()), j)
    for x, y, r, c, f in ((-56, 256, 15, (232, 110, 160), 0), (48, 250, 14, (244, 206, 70), 0), (6, 280, 16, (214, 32, 62), 1)): q = blur(shift(p.O(cx + x, y, r, r), 1.5, 5).astype(float), 3) * .55; p.c *= (1 - q)[..., None]; flower(p, cx + x, y, r, c, bool(f), 1., x)
def body_jun(p, cx, skin=(206, 96, 62)):
    T = torso(p, cx, skin, seed=5, amt=.10); [limb(p, [(cx - 30, 226 + i * 0), (cx, 236), (cx + 30, 226)], 1.2, 1.2, cl(skin, .5), 3, .1) for i in range(1)]; Rn = np.random.default_rng(4); c = (40, 120, 160)
    for s in (-1, 1):                                     # a shirt with no manners, open
        q = pmask(p, curve([(cx + s * 24, 190), (cx + s * 34, 214), (cx + s * 26, 250), (cx + s * 40, 312), (cx + s * 130, 312), (cx + s * 122, 230), (cx + s * 78, 200), (cx + s * 24, 190)], 7)) & T[0]; e = blur(shift(q, -s * 5, 4).astype(float), 3) * .65; e[q | ~T[0]] = 0; p.c *= (1 - e)[..., None]; cloth(p, q, c, T[2] * 1.1, 6, .06)
        for i in range(9):
            x, y = cx + s * (46 + Rn.random() * 58), 214 + i * 10.5; k = np.cos(np.clip((x - cx) / 112, -1, 1) * 1.3)
            for a in range(5): m = p.O(x + 5 * k * np.cos(a * 1.257), y + 5 * np.sin(a * 1.257), 4.2 * k, 4.2) & q; p.c[m] = V(250, 206, 90) * np.clip(T[2] * 1.1, .2, 1.2)[m][:, None]
            m = p.O(x, y, 2.6 * k, 2.6) & q; p.c[m] = V(226, 80, 60) * np.clip(T[2] * 1.1, .2, 1.2)[m][:, None]
        lp = pmask(p, [(cx + s * 24, 192), (cx + s * 58, 200), (cx + s * 50, 236), (cx + s * 30, 222)]) & T[0]; e = shift(lp, 0, 4) & ~lp & T[0]; p.c[e] *= .55; cloth(p, lp, cl(c, 1.2), T[2] * 1.1, 7, .05)
    for i in range(9): a = -1.2 + i * .3; ball(p, cx + 40 * np.sin(a), 212 + 26 * np.cos(a), 3.6, 3.4, (240, 236, 222) if i != 4 else (226, 206, 160), i, .05)
    from kit import skull; skull(p, cx, 246, 7)
def body_jul(p, cx, c=(44, 60, 140)):
    T = torso(p, cx, c, seed=5); v = pmask(p, [(cx - 30, 192), (cx + 30, 192), (cx + 14, 312), (cx - 14, 312)]) & T[0]; cloth(p, v, (232, 228, 218), T[2], 3); m = pmask(p, [(cx - 7, 206), (cx + 7, 206), (cx + 11, 290), (cx, 304), (cx - 11, 290)]) & T[0]; e = shift(m, 2, 2) & ~m; p.c[e & v] *= .6; cloth(p, m, (196, 34, 44), T[2] * 1.05, 4)
    for s in (-1, 1):
        q = pmask(p, [(cx + s * 24, 192), (cx + s * 62, 202), (cx + s * 52, 250), (cx + s * 16, 312), (cx + s * 12, 300)]) & T[0]; e = blur(shift(q, -s * 3, 4).astype(float), 2) * .55; e[q | ~T[0]] = 0; p.c *= (1 - e)[..., None]; cloth(p, q, cl(c, .72), T[2] * 1.15, 6, .05); ed = q & ~shift(q, s * 2.4, 0) & ~shift(q, 0, 0) if 0 else q & ~shift(q, s * 2., -1.); p.c[ed] = V(210, 170, 66) * np.clip(T[2], .3, 1.1)[ed][:, None]
        [button(p, cx + s * 60, 256 + i * 20, 5, GOLD_) for i in range(3)]
def epaulettes(p, cx):
    for s in (-1, 1):
        [limb(p, [(cx + s * (66 + i * 4.2), 214 + i * .7), (cx + s * (67 + i * 4.4), 226 + i * .9), (cx + s * (67 + i * 4.5), 238 + i * 1.1)], 2.3, 1.7, cl(GOLD_, .62 + .3 * (i % 2)), i, .1) for i in range(12)]
        ball(p, cx + s * 88, 213, 29, 10, GOLD_, 6, .06); limb(p, [(cx + s * 60, 215), (cx + s * 90, 223), (cx + s * 116, 219)], 2.6, 2.6, cl(GOLD_, .8), 3, .15)
def body_aug(p, cx, c=(60, 116, 124)):
    T = torso(p, cx, c, seed=5, amt=.16); hole = pmask(p, curve([(cx - 44, 214), (cx, 206), (cx + 44, 214), (cx + 50, 254), (cx + 34, 312), (cx - 34, 312), (cx - 50, 254), (cx - 44, 214)], 7)) & T[0]; e = blur(hole.astype(float), 6); p.c = p.c * (1 - .72 * e[..., None]) + V(4, 22, 30) * .72 * e[..., None]       # worn through: you can see his ribs, and there's room behind them
    limb(p, [(cx, 208), (cx + 1, 256), (cx - 1, 310)], 6, 6, (150, 176, 164), 4, .25)
    for i in range(5):
        for s in (-1, 1): q = [(cx + s * 3, 218 + i * 19), (cx + s * 30, 211 + i * 19), (cx + s * 52, 222 + i * 19), (cx + s * 56, 236 + i * 18)]; limb(p, [(x + 1, y + 4) for x, y in q], 4.6, 3, (10, 30, 38), i, .1); limb(p, q, 4.4, 2.6, (186, 212, 198), i + s + 8, .12)
    [barnacle(p, cx + a, b, r, a + 90) for a, b, r in ((-78, 246, 9), (-88, 262, 7), (-70, 260, 6), (82, 250, 9), (74, 266, 7), (90, 268, 6), (-80, 284, 8), (84, 290, 8))]; kelp(p, [(cx + 66, 214), (cx + 60, 240), (cx + 68, 268), (cx + 60, 300)], 5, (58, 128, 62), 4)
def body_sep(p, cx, c=(120, 90, 62)):
    T = torso(p, cx, c, seed=5, amt=.06); w = np.arcsin(T[1]) * 60; k = 1 - .16 * ((np.floor(w / 6) + np.floor(p.y / 6)) % 2) - .10 * (np.abs(w % 24 - 12) < 1) - .10 * (np.abs(p.y % 24 - 12) < 1); p.c[T[0]] *= k[T[0]][:, None]; v = pmask(p, [(cx - 30, 192), (cx + 30, 192), (cx + 8, 312), (cx - 8, 312)]) & T[0]; cloth(p, v, (232, 228, 216), T[2], 3, .03); seam(p, T, 0, 0, .8, .7)
    for s in (-1, 1):
        q = pmask(p, [(cx + s * 24, 190), (cx + s * 60, 200), (cx + s * 64, 224), (cx + s * 50, 228), (cx + s * 52, 240), (cx + s * 8, 308)]) & T[0]; e = blur(shift(q, -s * 3, 4).astype(float), 2) * .55; e[q | ~T[0]] = 0; p.c *= (1 - e)[..., None]; cloth(p, q, cl(c, .66), T[2] * 1.2, 6, .08)
    pk = pmask(p, [(cx + 52, 262), (cx + 88, 256), (cx + 90, 292), (cx + 56, 300)]) & T[0]; from september import pencil
    [pencil(p, cx + 66 + i * 11, 290, cx + 62 + i * 12, 236 + i * 6, 3.2) for i in range(2)]; e = shift(pk, 0, 3) & ~pk & T[0]; p.c[e] *= .5; cloth(p, pk, cl(c, .86), T[2] * 1.1, 9, .08); hem = pk & (p.y < 264 - (p.x - cx - 52) * .16); p.c[hem] *= .75
    for s in (-1, 1): m = pmask(p, curve([(cx, 238), (cx + s * 18, 226), (cx + s * 37, 225), (cx + s * 38, 252), (cx + s * 18, 251), (cx, 241)], 7)); q = blur(shift(m, 1, 5).astype(float), 3) * .55; q[m | ~T[0]] = 0; p.c *= (1 - q)[..., None]; w = np.abs(p.x - cx) / 34; cloth(p, m, (60, 126, 76), .5 + .55 * np.sin(np.clip(w, 0, 1) * 2.4 + .35), 8 + s, .05)
    ball(p, cx, 239, 7.5, 8.5, (60, 126, 76), 3, .05)
def body_nov(p, cx, c=(48, 42, 52)):
    T = torso(p, cx, c, seed=5, amt=.06); v = pmask(p, [(cx - 34, 192), (cx + 34, 192), (cx + 14, 312), (cx - 14, 312)]) & T[0]; cloth(p, v, (232, 226, 212), T[2], 3, .03)
    for s in (-1, 1): q = pmask(p, [(cx + s * 26, 190), (cx + s * 64, 202), (cx + s * 48, 256), (cx + s * 14, 310)]) & T[0]; e = blur(shift(q, -s * 3, 4).astype(float), 2) * .55; e[q | ~T[0]] = 0; p.c *= (1 - e)[..., None]; cloth(p, q, cl(c, .6), T[2] * 1.4, 6, .04)
    nap = pmask(p, curve([(cx - 52, 196), (cx, 200), (cx + 52, 196), (cx + 44, 236), (cx + 26, 262), (cx + 4, 282), (cx - 22, 264), (cx - 42, 238), (cx - 52, 196)], 7)) & (T[0] | (p.y < 210)); e = blur(shift(nap, 2, 6).astype(float), 4) * .65; e[nap] = 0; p.c *= (1 - e)[..., None]; a = np.arctan2(p.x - cx, p.y - 150); cloth(p, nap, (240, 234, 220), .92 + .20 * np.sin(a * 22 + .8 * np.sin(p.y * .06)) * smooth(196, 250, p.y) - .16 * (p.x - cx) / 50, 6, .04)      # tucked in, in folds
    for x, y, r, cc, k in ((8, 246, 13, (130, 14, 24), .85), (16, 262, 5, (130, 14, 24), .8), (-14, 232, 8, (104, 56, 20), .7), (-24, 246, 4, (104, 56, 20), .7)): m = blur((np.hypot(p.x - cx - x, (p.y - y) * 1.1) + 4 * noise(p.w, p.h, 6, abs(x)) < r).astype(float), 1.4) * k * nap; p.c = p.c * (1 - m[..., None]) + V(*cc) * m[..., None]
def body_dec(p, cx, c=(190, 28, 40)):
    T = torso(p, cx, c, seed=5, w=112, sh=96, amt=.07); belt(p, T, 268, 17, (34, 30, 36), cx, 9); fluff(p, [(cx, 222), (cx + 1, 250), (cx, 312)], 13, seed=4); belt(p, T, 268, 17, (34, 30, 36), cx, 9); e = p.R(cx - 24, 292, 50, 5); p.c[e] *= .6; plate(p, cx, 270, 44, 28); fluff(p, [(cx - 72, 208), (cx - 38, 221), (cx, 226), (cx + 38, 221), (cx + 72, 208)], 16, seed=7)
# ------------------------------------------------------------------ October's lobby, and the eight nights
def night_behind(p, who, cx, cy, R, H):
    X = lambda u: cx + u * R; Y = lambda v: cy + v * H; Rn = np.random.default_rng(4)
    if who == 7:                                          # his hair, and a ruff
        for s, c in ((-1, (210, 40, 60)), (1, (60, 170, 80))):
            for u, v, r in ((.80, -.72, .26), (1.02, -.50, .28), (1.14, -.16, .27), (1.06, .16, .22)):
                ball(p, X(s * u), Y(v), R * r * .9, R * r * .85, cl(c, .55), 3, .2)
                for i in range(150): a, d = Rn.random() * 6.283, Rn.random() ** .6; x, y = X(s * u) + R * r * d * .95 * np.cos(a), Y(v) + R * r * d * .95 * np.sin(a); q = Rn.random() * 6.283; k = R * .055; limb(p, [(x + k * np.cos(q + j * 1.5) * (1 + j * .08), y + k * np.sin(q + j * 1.5) * (1 + j * .08)) for j in range(4)], R * .016, R * .008, cl(c, .62 + .55 * Rn.random() - .22 * d * np.sin(a) - .12 * d * np.cos(a)), i, .05)
        for k in (1, 0):
            w, y0 = 84 + k * 14, 206 + k * 8; A = np.linspace(-1.45, 1.45, 120); m = pmask(p, [(cx + (w - 26) * np.sin(a), y0 + 10 * np.cos(a)) for a in A] + [(cx + (w + 3 * np.cos(a * 22)) * np.sin(a), y0 + (30 + 4 * np.cos(a * 22)) * np.cos(a) + 6) for a in A[::-1]]); q = blur(shift(m, 1, 5).astype(float), 3) * .6; q[m] = 0; p.c *= (1 - q)[..., None]; th = np.arcsin(np.clip((p.x - cx) / w, -1, 1)); d = ((p.y - y0) / np.maximum(4, 36 * np.cos(th))); f = .66 + .34 * np.cos(th * 22) - .16 * np.sin(th); cloth(p, m, (234, 230, 222), f, 4, .04); e = m & (d > .80 + .06 * np.cos(th * 22)); cloth(p, e, ((206, 50, 70), (70, 110, 200))[k], f, 5, .04)
def night_wear(p, g, who):
    """what he puts on for the occasion"""
    R = g.R; X, Y = g.X, g.Y; Rn = np.random.default_rng(6); from october_bosses import form
    if who == 1:                                          # a crown of candles; it drips
        up, lo = [g.ring(a, .70, .18, 1.10) for a in np.linspace(-1.57, 1.57, 30)], [g.ring(a, .53, .18, 1.10) for a in np.linspace(-1.57, 1.57, 30)]
        with laid(p, g, dx=.02, dy=.10, k=.7, warm=.5):
            m = pmask(p, up + lo[::-1]); u = np.clip((p.x - g.cx) / (R * .86), -1, 1); cloth(p, m, (126, 98, 46), .30 + .85 * np.clip(-.45 * u + .72 * np.sqrt(1 - u * u), 0, 1), 3, .2); e = m & ~shift(m, 0, -2); p.c[e] *= .5; e = m & ~shift(m, 0, 2); p.c[e] *= 1.5; [ball(p, *g.ring(a, .615, .18, 1.10), R * .026 * max(.4, np.cos(a)), R * .026, (170, 140, 70), 1) for a in np.linspace(-1.3, 1.3, 11)]
            for i, a in enumerate((-1.18, -.78, -.39, 0, .39, .78, 1.18)):
                x, y = g.ring(a, .69, .18, 1.10); h = R * (.26 + .10 * ((i * 5) % 3)); w = R * .062 * (.55 + .45 * np.cos(a)); limb(p, [(x, y + 1), (x + .4, y - h * .5), (x, y - h)], w, w * .92, (226, 212, 180), i, .10); p.oval(x, y - h, w * .95, w * .4, (250, 226, 170)); [limb(p, [(x + d * w * .6, y - h), (x + d * w * .8, y - h * .4), (x + d * w * .7, y + L * R)], w * .30, w * .36, (236, 224, 196), i + d + 3, .1) for d, L in ((-1, .10 + .05 * (i % 3)), (1, .02 + .06 * (i % 2)))]
        for i, a in enumerate((-1.18, -.78, -.39, 0, .39, .78, 1.18)): x, y = g.ring(a, .69, .18, 1.10); h = R * (.26 + .10 * ((i * 5) % 3)); p.line(x, y - h, x, y - h - 3, .4, (30, 20, 16)); flame(p, x, y - h - 1.5, R * .20, R * .042)
        q = np.exp(-((p.y - Y(-.62)) / (R * .20)) ** 2) * g.shell; p.c += q[..., None] * V(70, 34, 6)
    elif who == 2:
        with laid(p, g, dx=.05, dy=.08, k=.72, warm=0): wear_old(p, g, 2)
    elif who == 3:
        for s in (-1, 1):                                 # where the horns come out, it's sore
            with laid(p, g, dx=.03, dy=.08, k=.6): limb(p, g.P([(s * .40, -.62), (s * .62, -1.02), (s * 1.02, -1.12), (s * 1.22, -.78), (s * 1.06, -.44), (s * 1.20, -.22)]), R * .19, R * .02, (120, 104, 78), 5 + s, .10)
            C = curve(g.P([(s * .40, -.62), (s * .62, -1.02), (s * 1.02, -1.12), (s * 1.22, -.78), (s * 1.06, -.44), (s * 1.20, -.22)]), 9); n = len(C)
            for i in range(3, n - 4, 3): (a, b), (c, d) = C[i], C[i + 1]; L = np.hypot(c - a, d - b) + 1e-6; nx, ny = -(d - b) / L, (c - a) / L; w = (R * .19 + (R * .02 - R * .19) * i / n) * .92; limb(p, [(a - nx * w, b - ny * w), (a + (c - a) / L * w * .5, b + (d - b) / L * w * .5), (a + nx * w, b + ny * w)], R * .012, R * .012, (62, 50, 38), i, .1)
            for i in range(40): t = i / 39. * 2 - 1; x, y = X(s * .40 + t * .22), Y(-.62 - .10 * (1 - t * t) + .13); limb(p, [(x, y - R * .08), (x + t * R * .03, y), (x + t * R * .06, y + R * (.06 + .06 * Rn.random()))], R * .016, R * .004, cl((62, 50, 42), .7 + .7 * Rn.random()), i, .1)
            with laid(p, g, dx=.03, dy=.06, k=.6): form(p, pmask(p, curve(g.P([(s * .86, -.20), (s * 1.12, -.26), (s * 1.42, -.02), (s * 1.16, .10), (s * .90, .12), (s * .86, -.20)]), 7)), (96, 62, 44), R * .06, 7 + s); limb(p, g.P([(s * .96, -.06), (s * 1.12, -.10), (s * 1.30, -.02)]), R * .03, R * .01, (50, 28, 24), 3, .1)
        with laid(p, g, dx=.03, dy=.09, warm=.8): beard(p, g, (92, 82, 74), 420, .56)
        with laid(p, g, dx=.03, dy=.07, k=.7):
            for s in (-1, 1): [limb(p, g.P([(s * (.08 + i * .024), -.28 - i * .017 + .06 * Rn.random()), (s * (.18 + i * .024), -.42 - i * .012), (s * (.32 + i * .022), -.52 - i * .008 - .05 * Rn.random())]), R * .022, R * .005, cl((58, 48, 44), .6 + .6 * Rn.random()), i, .1) for i in range(20)]
        keep = p.c.copy(); T = g.P([(.02, .52), (.10, .76), (.02, 1.00), (.06, 1.26), (.22, 1.34)])
        with laid(p, g, dx=.03, dy=.08, k=.7, warm=.8): limb(p, T, R * .115, R * .03, (178, 30, 48), 11, .08); limb(p, [(x - 1, y) for x, y in T], R * .014, R * .008, (110, 12, 26), 3, .1); q = (p.y < g.Y(.66)) & ~g.mouth; p.c[q] = keep[q]; [gleam(p, x - R * .04, y, R * .03, .3) for x, y in T[1:4]]
        teeth_over(p, g, keep)
    elif who == 4: santa_hat(p, g, None, (170, 22, 28)); [limb(p, g.P([(u, -.46), (u + .005, -.46 + L / 2), (u, -.46 + L)]), R * .022, R * .012, (130, 10, 14), i, .15) for i, (u, L) in enumerate(((-.50, .30), (-.44, .18), (.12, .16), (.56, .26)))]      # it was somebody's hat
    elif who == 5:                                        # a party hat with a string, and it's nearly midnight
        for s in (-1, 1): limb(p, g.P([(s * .54, -.70), (s * .90, -.30), (s * .97, .10), (s * .82, .56), (s * .52, .86)]), R * .009, R * .009, (226, 226, 232), 3, .05)
        ln = .10; ox, oy = X(.06), Y(-.62); a = ((p.x - ox) * np.cos(ln) + (p.y - oy) * np.sin(ln)) / R; b = (-(p.x - ox) * np.sin(ln) + (p.y - oy) * np.cos(ln)) / R; tall = 1.06; r = np.clip(.62 * (1 + b / tall), 1e-3, 1); u = np.clip(a / r, -1, 1); z = np.sqrt(1 - u * u); m = (np.abs(a) < r) & (b < .62 * .20 * z) & (b > -tall); f = .28 + .98 * np.clip(-.5 * u + .7 * z, 0, 1); cast(p, g, m, .03, .13, .05, .72); th = np.arcsin(u)
        cloth(p, m, (74, 54, 168), f, 5, .04); st = m & (((th * .9 - b * 3.4) % 1) < .30); cloth(p, st, (240, 196, 60), f, 6, .04); dots = m & ~st & (((th * 2.2 + .5) % 1 - .5) ** 2 + ((b * 5 + th * 1.2) % 1 - .5) ** 2 < .05); cloth(p, dots, (232, 80, 120), f, 7, .04); rim = m & (b > .62 * .20 * z - .05); p.c[rim] = p.c[rim] * .5 + V(120, 120, 130) * f[rim][:, None] * .7
        q = blur(g.holes.astype(float), R * .16); p.c[m] += (q[..., None] * V(*g.fire) * .4)[m]; tx, ty = ox + tall * R * np.sin(ln), oy - tall * R * np.cos(ln)
        for i in range(90): t = Rn.random() * 6.283; L = R * (.12 + .12 * Rn.random()); limb(p, [(tx, ty), (tx + L * .6 * np.cos(t), ty + L * .6 * np.sin(t) - 1), (tx + L * np.cos(t), ty + L * np.sin(t) + 1.5)], R * .014, R * .008, cl(((240, 200, 60), (220, 60, 90), (90, 200, 220))[i % 3], .7 + .4 * Rn.random()), i, .05)
        cx, wy = g.cx, 272                                # a watch, on a chain around his neck
        for s in (-1, 1): C = curve([(cx + s * 40, 214), (cx + s * 26, 238), (cx + s * 8, 252)], 9); [(p.oval(x + .8, y + 1.6, 3., 2.6, (20, 14, 10)), ball(p, x, y, 2.9 if i % 2 else 2.1, 2.5, (206, 164, 74), i, .05)) for i, (x, y) in enumerate(C[::2])]
        q = blur(p.O(cx + 2, wy + 6, 27, 27).astype(float), 4) * .6; p.c *= (1 - q)[..., None]; ball(p, cx, wy - 27, 5, 5, (206, 164, 74), 2, .05); ball(p, cx, wy, 26, 25.5, (196, 150, 64), 3, .05); p.oval(cx, wy, 21.6, 21.2, (96, 70, 30)); m = p.O(cx, wy, 20.6, 20.2); cloth(p, m, (238, 230, 208), 1.02 - .16 * np.hypot((p.x - cx + 5) / 20, (p.y - wy + 6) / 20), 4, .03)
        for i in range(12): a = i * PI / 6; p.line(cx + 15.4 * np.sin(a), wy - 15.2 * np.cos(a), cx + 18.6 * np.sin(a), wy - 18.4 * np.cos(a), .6 if i % 3 else 1.1, (50, 36, 26))
        for a, L, w in ((-.03, 10, 1.5), (-.13, 15.5, 1.)): p.line(cx - 2 * np.sin(a) + 1, wy + 3, cx + L * np.sin(a) + 1, wy - L * np.cos(a) + 1.4, w, (170, 156, 130)); p.line(cx - 2 * np.sin(a), wy + 2, cx + L * np.sin(a), wy - L * np.cos(a), w, (24, 16, 16))
        ball(p, cx, wy, 1.8, 1.8, (60, 44, 30), 1); gleam(p, cx - 9, wy - 10, 7, .28)
    elif who == 6: arrow(p, g); wear_old(p, g, 6)
    elif who == 7:                                        # greasepaint: it's on him, not over him
        clean = g.shell & ~(blur(g.holes.astype(float), R * .02) > .12); n = .10 * noise(p.w, p.h, R * .10, 5); ww = np.clip(.95 + .7 * noise(p.w, p.h, R * .12, 8), 0, 1); d = blur(g.mouth.astype(float), R * .10); tint(p, clean & (d + n * .5 > .10), (232, 226, 218), .85 * ww); tint(p, clean & (d + n * .4 > .34), (206, 24, 40), .85 * ww)
        for s in (-1, 1): e = ((np.abs(p.x - X(s * .38)) / (R * .15) + np.abs(p.y - Y(-.28)) / (g.H * .56)) + n < 1); tint(p, clean & e, (60, 90, 206), .85 * ww); ball(p, X(s * .37), Y(.25), R * .025, R * .05, (90, 130, 230), 3, .05)
        with laid(p, g, dx=.04, dy=.09, k=.7, warm=.2): ball(p, X(0), Y(.09), R * .155, R * .15, (226, 28, 40), 8, .04)
        gleam(p, X(-.05), Y(.01), R * .045, .75)
    elif who == 8:                                        # a hat with a bend in it
        c = (52, 44, 72); h = hat(p, g, c, .66, .05, 0, 1.36, .17, .73, .60, .36, .07, .02, band=(124, 44, 136), bandh=.20); at = h['at']; x, y = at(0, .36); M = p.c.copy(); limb(p, [(x, y + R * .06), (x + R * .02, y - R * .20), (x + R * .14, y - R * .46), (x + R * .44, y - R * .56), (x + R * .72, y - R * .40)], R * .595, R * .015, c, 9, .10); low = h['b'] > -.34 + .60 * .17 * np.sqrt(np.clip(1 - (h['a'] / .60) ** 2, 0, 1)); p.c[low] = M[low]; buckle(p, h, -.08, .10, .22, .12)
        [limb(p, [(x + R * a, y - R * b), (x + R * (a + .16), y - R * (b - .05)), (x + R * (a + .34), y - R * (b + .02))], R * .018, R * .006, cl(c, .5), 3, .1) for a, b in ((-.34, .10), (-.10, .28), (.08, .42))]
    return p
def wear_old(p, g, n): oa.wear(p, g.cx, g.cy, g.R, n, g.H / g.R)
