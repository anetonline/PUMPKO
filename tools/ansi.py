"""Half-block versions of the whole pictures, fitted a character at a time.

A character has two colors and one of a few shapes: split across, split down,
or one of the shades.  For each cell the 8 by 16 pixels under it are looked at
and what loses the least is kept.  A half has the color of most of it, not the
mean of all of it, so edges stay edges.  Before that the paint's texture is
taken off and the contrast raised at the size of a character: what's left is
the drawing.  Colors are compared the way they're seen (Oklab)."""
import functools
import numpy as np
from PIL import Image, ImageFilter
UP, LEFT, LOW, RIGHT, SHADES = 0xDF, 0xDD, 0xDC, 0xDE, ((0xB0, .25), (0xB1, .5), (0xB2, .75))
EGA = np.array([(0, 0, 0), (0, 0, 168), (0, 168, 0), (0, 168, 168), (168, 0, 0), (168, 0, 168), (168, 84, 0), (168, 168, 168), (84, 84, 84), (84, 84, 255), (84, 255, 84), (84, 255, 255), (255, 84, 84), (255, 84, 255), (255, 255, 84), (255, 255, 255)], float)
_l = (0, 95, 135, 175, 215, 255); X256 = np.array([(_l[r], _l[g], _l[b]) for r in range(6) for g in range(6) for b in range(6)] + [(8 + i * 10,) * 3 for i in range(24)], float)
LUM = np.array([.3, .59, .11])
# what goes over what in 16 colors: a color and its own dark or bright, or its neighbor in the fire
RAMPS = [(8, 0), (7, 0), (7, 8), (15, 7), (1, 0), (9, 1), (9, 0), (2, 0), (10, 2), (3, 0), (11, 3), (15, 3), (4, 0), (12, 4), (5, 0), (13, 5), (6, 0), (14, 6), (4, 6), (12, 6), (15, 6), (6, 4), (14, 4), (10, 0), (12, 0), (14, 0), (11, 0), (13, 0), (15, 0), (8, 1), (8, 5), (8, 2), (8, 6), (8, 4), (13, 4), (12, 5), (9, 5), (1, 5), (9, 3), (3, 1), (10, 3), (14, 2), (10, 6), (2, 6), (15, 2), (15, 5), (7, 6), (7, 3), (7, 5), (3, 2), (11, 2)]
def lab(c):
    c = np.asarray(c, float) / 255; c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    m = np.cbrt(c @ np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]]).T); return m @ np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]]).T * 100
def blur(im, r): return np.asarray(Image.fromarray(im).filter(ImageFilter.GaussianBlur(r))).astype(float)
def crisp(im, much, sat, floor=0, lift=1.):
    """the drawing without the paint's grain: small lights and dark lines kept, colors clean"""
    pil = Image.fromarray(im); soft = np.asarray(pil.filter(ImageFilter.MedianFilter(5))).astype(float); a = im.astype(float); near = blur(im, 1.2); d = (near - soft) @ LUM
    keep = np.clip((np.abs(d) - 10) / 14, 0, 1)[..., None]; near = soft * (1 - keep) + near * keep                    # sparks, wires, stitches
    N = near @ LUM; W = blur(im, 10) @ LUM; top = min(max(130., np.percentile(N, 99.6)), 235); D = (N - W) * much; D = np.where(D < 0, -np.minimum(-D, N * .38 + 4), D + np.maximum(D - 6, 0) * .5)
    L = np.clip((N + D - floor) / (top - floor), 0, 1) ** lift * 250; b = near * ((L + 2) / (N + 2))[..., None]
    g = (b @ LUM)[..., None]; b = g + (b - g) * sat; b = np.maximum(b, 0); over = np.maximum(b.max(-1, keepdims=True), 255); return np.clip(b * 255 / over, 0, 255)
def cells(a): h, w = a.shape[0] // 16, a.shape[1] // 8; return a[:h * 16, :w * 8].reshape(h, 16, w, 8, 3).transpose(0, 2, 1, 3, 4).reshape(h * w, 16, 8, 3)
def most(q):
    n, m = len(q), q.shape[1] * q.shape[2]; px = q.reshape(n, m, 3); o = np.argsort(px @ LUM, 1); return np.take_along_axis(px, o[:, m // 4:m - m // 4, None], 1).mean(1) * .75 + px.mean(1) * .25
def halves(c): return c[:, :8], c[:, 8:], c[:, :, :4], c[:, :, 4:]
def lost(c, cols):
    """how much of the drawing each way of splitting loses: across, down, none"""
    f = lambda q, k: np.sqrt(((lab(q.reshape(len(q), -1, 3)) - lab(k)[:, None]) ** 2).sum(-1)).mean(1); t, b, l, r = halves(c); return (f(t, cols[0]) + f(b, cols[1])) / 2, (f(l, cols[2]) + f(r, cols[3])) / 2, f(c, cols[4])
def fit24(im):
    """(character, color, color behind) for each cell"""
    c = cells(crisp(im, .9, 1.15)); k = [most(q) for q in halves(c)] + [most(c)]; H, V, _ = lost(c, k); v = V < H * .94; return [(LEFT, k[2][i], k[3][i]) if v[i] else (UP, k[0][i], k[1][i]) for i in range(len(c))]
@functools.lru_cache(None)
def mixes(n):
    """the colors to choose from for a whole cell: (character, color, behind), what it looks like, how rough it is"""
    if n == 16: P, pairs = EGA, [(f, b) for f, b in RAMPS]
    else:
        P = X256; Q = lab(P); d = np.sqrt(((Q[:, None] - Q[None]) ** 2).sum(-1)); pairs = [(f, b) for f in range(240) for b in range(240) if f != b and d[f, b] < 24 and Q[f, 0] < 62 and Q[b, 0] < 45]
    out = [((UP, f, f), P[f], 0.) for f in range(8 if n == 16 else 240)] + ([((0xDB, f, 0), P[f], 0.) for f in range(8, 16)] if n == 16 else []); L = lab(P)
    for f, b in pairs:
        gap = np.sqrt(((L[f] - L[b]) ** 2).sum())
        for ch, k in SHADES: out.append(((ch, f, b), P[f] * k + P[b] * (1 - k), gap))
    return [o[0] for o in out], lab(np.array([o[1] for o in out])), np.array([o[2] for o in out])
def far(T, P, n):
    """how unlike each color of T is each of P: a dull dark blue is nearer to a loud one than to gray"""
    dl = T[:, None, 0] - P[None, :, 0]; black = P[None, :, 0] < 3
    if n == 256:
        v = lambda q: q[:, 1:] / (q[:, :1] + 10) * 60; t, p = v(T), v(P); w = np.clip(np.minimum(T[:, None, 0], P[None, :, 0]) / 45, .35, 1)
        ang = lambda q: np.arctan2(q[:, 1], q[:, 0]); mt, mp = np.sqrt((t ** 2).sum(-1))[:, None], np.sqrt((p ** 2).sum(-1))[None]; off = np.abs(np.angle(np.exp(1j * (ang(t)[:, None] - ang(p)[None])))); wrong = np.clip((off - .5) * 1.4, 0, 1) * (mp > 6) * (20. + 6 * np.clip(mp - mt, 0, 10))          # no purple bands in a blue sky
        return wrong + np.sqrt(dl ** 2 * np.where(black, .75, .55) + 1.69 * ((t[:, None] - p[None]) ** 2).sum(-1) * np.where(black, 0, w) + black * np.sqrt((t ** 2).sum(-1))[:, None] * np.clip(T[:, None, 0] - 18, 0, 30) * .6)
    def tint(q, up, cap): v = q[:, 1:] / (q[:, :1] + 10) * 60; m = np.sqrt((v ** 2).sum(-1)) + 1e-9; return v * (np.minimum(np.maximum(m - 1, 0) * up, cap) / m)[:, None]
    t, p = tint(T, 2.4 * np.clip((T[:, :1] - 8) / 18, .1, 1)[:, 0], 13.), tint(P, 1.25, 13.); m = np.sqrt((t ** 2).sum(-1))[:, None]; turn = lambda v: np.degrees(np.arctan2(v[:, 1], v[:, 0])); a, b = turn(t)[:, None], turn(p)[None]
    red = (a > 38) & (a < 100) & (m > 6) & (b < 36) & (b > -10) & (np.sqrt((p ** 2).sum(-1))[None] > 5)                    # orange isn't pink
    return np.sqrt(dl ** 2 * np.where(black, .75, .42) + 2.25 * ((t[:, None] - p[None]) ** 2).sum(-1) * np.clip(T[:, None, 0] / 30, .15, 1) * np.where(black, 0, 1) + black * m ** 2 * np.clip(T[:, None, 0] - 20, 0, 30) / 30 + 14. * red)
def fitP(im, n):
    P = EGA if n == 16 else X256; c = cells(crisp(im, .9, 1.35, 13, .86) if n == 16 else crisp(im, .8, 1.25, 4, .93)); k = [most(q) for q in halves(c)] + [most(c)]; H, V, M = lost(c, k); L = lab(P); K = [lab(q) for q in k]
    d = [far(q, L, n) for q in K[:4]]; what, ML, rough = mixes(n); dm = far(K[4], ML, n) + rough * (.07 if n == 16 else .16); out = []; keep = 1.3
    for i in range(len(c)):
        j = int(dm[i].argmin()); best = (dm[i, j] + M[i] * keep, what[j])
        for (a, b), lost_, (one, two) in (((0, 1), H[i], (UP, LOW)), ((2, 3), V[i] * 1.03 + .1, (LEFT, RIGHT))):
            f, g = int(d[a][i].argmin()), int((d[b][i, :8] if n == 16 else d[b][i]).argmin()); e = (d[a][i, f] + d[b][i, g]) / 2; w = (one, f, g)
            if n == 16:                                # behind can't be bright
                f2, g2 = int(d[b][i].argmin()), int(d[a][i, :8].argmin()); e2 = (d[b][i, f2] + d[a][i, g2]) / 2
                if e2 < e: e, w = e2, (two, f2, g2)
            if e + lost_ * keep < best[0]: best = (e + lost_ * keep, w)
        out.append(best[1])
    return out if n == 16 else [(ch, f + 16, b + 16) for ch, f, b in out]
def fit256(im): return fitP(im, 256)
def fit16(im): return fitP(im, 16)
@functools.lru_cache(None)
def best(c, n, whole):
    """the nearest to one color: a mix for a whole cell, a plain color for a half of one"""
    if whole: what, ML, rough = mixes(n); return what[int((far(lab([c]), ML, n)[0] + rough * (.07 if n == 16 else .16)).argmin())]
    return int(far(lab([c]), lab(EGA if n == 16 else X256), n)[0].argmin())
@functools.lru_cache(None)
def ground_of(c, n, light):
    """a floor, in one of the six lights: a little louder than it is, or it would all be gray"""
    a = np.array(c, float); m = a @ LUM; a = np.clip(m + (a - m) * 1.7, 0, 255)
    if n == 256:
        gray = 216 + int(np.clip(round((m * (.72 if light > 2 else 1.) - 8) / 10), 0, 23)); hues = [i - 16 for i in (17, 22, 23, 52, 53, 58, 60, 66, 94, 95)]
        return (0xB0, hues[int(far(lab([np.clip(a * 110 / max(a.max(), 1), 0, 255)]), lab(X256[hues]), 16)[0].argmin())], gray) if light > 2 else (UP, gray, gray)
    if light < 5: return 0xB0, 0, 0                         # only the lantern's own light shows the floor
    a = np.clip(a * 120 / max(a.max(), 1), 0, 255); k = 1 + int(far(lab([a]), lab(EGA[1:8]), 16)[0].argmin()); return 0xB0, k if k in (6, 7) else k + 8, 0
def tile(rows, ground, n, dim):
    """a tile four by four, colors or None for the ground, as four by two characters.  Beside a thing the ground is dark, so it stands out"""
    out = []; add = 16 if n == 256 else 0; floor = ground_of(tuple(ground), n, dim); low = best(tuple(v * .55 for v in ground), 256, False) if n == 256 else 0
    for y in (0, 2):
        for t, b in zip(rows[y], rows[y + 1]):
            if t == b: ch, f, g = floor if t is None else best(t, n, True)
            else:
                f, g = (low if v is None else best(v, n, False) for v in (t, b)); ch = UP
                if n == 16 and g > 7: ch, f, g = (LOW, g, f) if f < 8 else (UP, f, g - 8)
            out.append(ch << 16 | f + add << 8 | g + add)
    return out
def tables(im):
    """for the program.  24-bit: two rows of colors to a row of characters, 0x2000000 on a left half; the others: character << 16 | color << 8 | behind"""
    rgb = lambda c: 0x1000000 | int(round(c[0])) << 16 | int(round(c[1])) << 8 | int(round(c[2])); f = fit24(im); w = im.shape[1] // 8; px = []
    for r in range(0, len(f), w): px += [rgb(c[1]) | (0x2000000 if c[0] == LEFT else 0) for c in f[r:r + w]] + [rgb(c[2]) for c in f[r:r + w]]
    return px, *([ch << 16 | a << 8 | b for ch, a, b in g(im)] for g in (fit256, fit16))
def draw(cs, w=80, rgb=None):
    """to look at: 8 by 16 pixels a character"""
    h = len(cs) // w; o = np.zeros((h * 16, w * 8, 3)); yy, xx = np.mgrid[:16, :8]; q = (yy % 2 == 0) & (xx % 4 == 1) | (yy % 2 == 1) & (xx % 4 == 3); M = {UP: yy < 8, LOW: yy >= 8, LEFT: xx < 4, RIGHT: xx >= 4, 0xDB: yy >= 0, 0xB0: q, 0xB1: (xx + yy) % 2 == 0, 0xB2: ~q}
    for i, (ch, f, b) in enumerate(cs): y, x = i // w * 16, i % w * 8; f, b = (rgb[f], rgb[b]) if rgb is not None else (f, b); o[y:y + 16, x:x + 8] = np.where(M[ch][..., None], f, b)
    return np.clip(o, 0, 255).astype(np.uint8)
