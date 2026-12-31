#!/usr/bin/env python3
"""PUMPKO -- all the art.

  python3 tools/make_art.py [common] [01 ... 12] [--png DIR]     (nothing named: everything; --png: also save it, to look at)

common: the people, the monsters and the lobbies: src/hd.h, src/hd_data.c, art/pumpko.art
MM: a month's places and bosses: src/art_MM.c, art/pumpko-MM.art.  A month's
sheets have the common sprites in them: when those change, make everything.

Needs numpy, Pillow, DejaVu fonts and cjxl (libjxl-tools).  *_art.py draw the
pictures for each game, draw.py is the brush.

HD: one sheet of sprites and a few whole pictures, for each size of character
cell SyncTERM's screen modes have, as JPEG XL (for SyncTERMs that decode it)
and PPM (for the rest), and a PBM mask: SyncTERM ignores a JXL's alpha.  PPM
samples are BT.709-encoded (SyncTERM decodes them so), the JXL is sRGB.
Half blocks: the same pictures, an eighth the size; sprites have a small
version drawn by hand where one is given."""
import functools, hashlib, pathlib, subprocess, sys, tempfile, zlib
from multiprocessing import Pool
import numpy as np
from PIL import Image
import importlib, kit, october_art, october_bosses
ROOT = pathlib.Path(__file__).resolve().parent.parent
CELLS = [(8, 16), (9, 16), (8, 14), (8, 8)]; SHEET_W = 1024; NAME = 'pumpko10'
JXL_CELLS = CELLS[:2]                                 # the screen modes people use; the others get the PPM
PICS = [('SEANCE', october_art.seance), ('KRAMPUS', october_art.krampus)] + [('NIGHT%d' % n, functools.partial(october_art.lobby, n)) for n in range(1, 9)]
MPICS = ['LOBBY', 'GRABBED', 'ROOM'] + ['BOSS%d' % n for n in range(1, 9)]
class October: tile_sprites = staticmethod(october_art.tile_sprites); monsters = staticmethod(october_art.monsters); PICS = [october_art.lobby, october_art.grabbed, october_art.room, october_art.boss_root] + [f for n, f in october_bosses.BOSSES]
class Month:
    def __init__(s, name): s.tile_sprites = importlib.import_module(name).tile_sprites; w = importlib.import_module(name + '_who'); s.monsters = w.monsters; s.PICS = [w.lobby, w.grabbed, kit.dark(s.tile_sprites)] + importlib.import_module(name + '_bosses').PICS
MONTHS = {}
for mm, name in enumerate('january february march april may june july august september october november december'.split(), 1):
    if name == 'october': MONTHS['10'] = October
    elif (ROOT / ('tools/%s_bosses.py' % name)).exists(): MONTHS['%02d' % mm] = Month(name)
LOOKS = 8
# letter: (rgb, xterm color, DOS color); the small sprites and the flat pictures are drawn in these
PALETTE = dict(K=((5, 5, 16), 16, 0), k=((20, 20, 26), 234, 0), W=((246, 248, 250), 231, 15), g=((74, 206, 64), 40, 10), L=((190, 246, 110), 155, 14), p=((236, 90, 170), 205, 13), P=((255, 200, 230), 218, 15), r=((226, 48, 56), 160, 12), C=((200, 236, 255), 195, 15), c=((56, 190, 206), 44, 11),
    b=((40, 70, 120), 24, 1), y=((252, 200, 40), 220, 14), Y=((255, 246, 170), 229, 15), o=((248, 120, 32), 208, 6), B=((48, 110, 214), 27, 9), R=((210, 50, 50), 161, 4), n=((156, 100, 52), 130, 6), N=((120, 72, 36), 94, 6), d=((110, 68, 34), 94, 6), T=((226, 182, 118), 179, 14),
    a=((206, 84, 56), 166, 4), u=((96, 110, 170), 61, 8), e=((92, 146, 66), 64, 2), E=((60, 104, 46), 22, 2), v=((28, 88, 168), 25, 1), V=((44, 112, 196), 26, 1), h=((42, 116, 44), 28, 2), H=((62, 138, 52), 34, 2), s=((52, 53, 60), 236, 0), S=((200, 200, 206), 250, 7), t=((150, 146, 140), 245, 8), m=((130, 80, 220), 98, 5), D=((58, 50, 84), 238, 8), q=((150, 60, 20), 130, 6), w=((120, 40, 150), 90, 5), G=((82, 58, 34), 237, 8))      # G: the ground in the light, not for pictures
PAL = {k: v[0] for k, v in PALETTE.items()}
_sprites = []
def sprites():
    if _sprites: return _sprites
    out = _sprites
    out.extend(october_art.sprites()); return out
def flat(im):
    """a picture for 256 and 16 colors: 80 across, in the palette's colors, brighter than life"""
    a = np.asarray(Image.fromarray(im).resize((80, im.shape[0] // 8), Image.BOX)).astype(float).reshape(-1, 3); lum = a.max(1, keepdims=True); a = a * np.where(lum > 20, 1.25 + 18 / (lum + 12), 1.); keys = [k for k in PALETTE if k != 'G']; P = np.array([PAL[k] for k in keys], float)
    d = a[:, None] - P[None]; hue = lambda v: np.stack([v[..., 0] - v[..., 1], v[..., 1] - v[..., 2]], -1); e = (d @ np.array([.3, .59, .11])) ** 2 * 1.2 + .5 * ((hue(a)[:, None] - hue(P)[None]) ** 2).sum(-1)
    return [keys[i] for i in e.argmin(1)]
def bt709(a):
    v = np.arange(256) / 255.; l = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4); t = np.where(l < .018, 4.5 * l, 1.099 * l ** .45 - .099); return np.clip(np.round(t * 255), 0, 255).astype(np.uint8)[a]
def cjxl(rgb, d):
    with tempfile.TemporaryDirectory() as td:
        p = pathlib.Path(td); Image.fromarray(rgb).save(p / 'a.png'); subprocess.run(['cjxl', str(p / 'a.png'), str(p / 'a.jxl'), '-d', str(d), '-e', '8', '--quiet'], check=True, capture_output=True); return (p / 'a.jxl').read_bytes()
def deflate(b): c = zlib.compressobj(9, zlib.DEFLATED, -15, 9); return c.compress(b) + c.flush()
def paeth(a):
    """a PNG's Paeth filter, on the whole picture: what's left over packs far smaller"""
    a = a.astype(np.int16); z = np.pad(a, ((1, 0), (1, 0), (0, 0))); l, u, c = z[1:, :-1], z[:-1, 1:], z[:-1, :-1]; p = l + u - c; dl, du, dc = abs(p - l), abs(p - u), abs(p - c)
    return ((a - np.where((dl <= du) & (dl <= dc), l, np.where(du <= dc, u, c))) & 255).astype(np.uint8).tobytes()
def ppm(rgb): return b'P6\n%d %d\n255\n' % (rgb.shape[1], rgb.shape[0]) + bt709(rgb).tobytes()
def layout(cell):
    """where each sprite goes, by the sizes alone: the same in every sheet"""
    z = [p.done(cell[0] / 8, cell[1] / 16)[0].shape[:2] for n, p, lo in sprites()]; order = sorted(range(len(z)), key=lambda i: (-z[i][0], -z[i][1])); pos = {}; sky = np.zeros(SHEET_W, int)
    for i in order:                                    # each as low as it will go, over the skyline so far
        h, w = z[i]; top = np.lib.stride_tricks.sliding_window_view(sky, w).max(1); x = int(np.argmin(top)); y = int(top[x]); pos[i] = (x, y); sky[x:x + w] = y + h
    return [(*pos[i], z[i][1], z[i][0]) for i in range(len(z))], int(sky.max())
def sheet(job):
    """look None: the common sprites, none of the months' own"""
    cell, mm, look = job; S_ = sprites(); nt = ntiles(); rect, H = layout(cell); T_ = MONTHS[mm].tile_sprites(look) + MONTHS[mm].monsters() if mm else S_[:nt]; assert len(T_) == nt
    rgb = np.zeros((H, SHEET_W, 3), np.uint8); mask = np.zeros((H, SHEET_W), bool); tiles = np.zeros((H, SHEET_W), bool)
    for i, (n, p, lo) in enumerate(T_ + S_[nt:]):
        a, m = p.done(cell[0] / 8, cell[1] / 16); x, y, w, h = rect[i]; assert a.shape[:2] == (h, w); mask[y:y + h, x:x + w] = True if m is None else m
        if i >= nt or mm: rgb[y:y + h, x:x + w] = a
        tiles[y:y + h, x:x + w] |= i < nt
    raw = bt709((rgb // 4 * 4 + 2) * mask[..., None].astype(np.uint8)); raw[tiles != bool(mm)] = 0
    return dict(cell=cell, rect=rect, H=H, raw=raw, jxl=cjxl(rgb, .8) if mm and cell in JXL_CELLS else b'', rgb=rgb, mask=mask)
def pbm(job):
    """a month's mask: which pixels of its sheets are sprite"""
    cell, mm = job; rect, H = layout(cell); mask = np.zeros((H, SHEET_W), bool)
    for (x, y, w, h), (n, p, lo) in zip(rect, MONTHS[mm].tile_sprites(0) + MONTHS[mm].monsters() + sprites()[ntiles():]): m = p.done(cell[0] / 8, cell[1] / 16)[1]; assert w and (m is None or m.shape == (h, w)), n; mask[y:y + h, x:x + w] = True if m is None else m
    return b'P4\n%d %d\n' % (SHEET_W, H) + np.packbits(mask, 1).tobytes()
def ntiles(): return next(i for i, n in enumerate(sprites()) if n[0] == 'HERO')
def picture(job): mm, i = job; return (MONTHS[mm].PICS[i] if mm else PICS[i][1])().done(1, 1)[0]
_auto = {}
def auto(c, base):
    """four by four letters for a tile: what's most unlike the ground in each corner of it"""
    if id(c) not in _auto:
        K = [k for k in PALETTE if k not in 'G']; P = np.array([PAL[k] for k in K], float); out = []
        for y in range(4):
            r = ''
            for x in range(4):
                a = c[y * 32:y * 32 + 32, x * 32:x * 32 + 32].reshape(-1, 3); b = base[y * 32:y * 32 + 32, x * 32:x * 32 + 32].reshape(-1, 3); d = np.abs(a - b).sum(-1); far = d > 60
                if far.mean() < .3: r += '-'; continue
                q = a[far]; m = q.mean(0) * .5 + q[np.argsort(q.sum(-1))[-max(1, len(q) // 4):]].mean(0) * .5; e = m - P; r += K[int((e ** 2 * (.3, .5, .2)).sum(-1).argmin())]
            out.append(r)
        _auto[id(c)] = (out, c)                         # keeps c, so its id stays its own
    return _auto[id(c)][0]
def small(p, lo):
    """an eighth the size: rows of 24-bit colors, 0 for nothing"""
    if isinstance(lo, tuple):                          # a tile: the ground is plain, and the light shades it all
        if lo[0][0] == 'auto': lo = (auto(*lo[0][1:]), *lo[1:])
        k = min(1., lo[1] * 1.1); f = lambda c: 0x1000000 | int(c[0] * k) << 16 | int(c[1] * k) << 8 | int(c[2] * k)
        return 4, 4, [f(lo[2] if ch == '-' else PAL[ch]) for r in lo[0] for ch in r]
    if lo:
        w, h = round(p.w / 8), round(p.h / 8); assert len(lo) == h and all(len(r) == w for r in lo), (lo, w, h)
        return w, h, [0 if ch == '.' else 0x1000000 | PAL[ch][0] << 16 | PAL[ch][1] << 8 | PAL[ch][2] for r in lo for ch in r]
    a, m = p.done(1 / 8, 1 / 8); m = np.ones(a.shape[:2], bool) if m is None else m
    return a.shape[1], a.shape[0], [0x1000000 | int(c[0]) << 16 | int(c[1]) << 8 | int(c[2]) if k else 0 for c, k in zip(a.reshape(-1, 3), m.reshape(-1))]
tag = lambda b: hashlib.sha256(b).hexdigest()[:10]; rgb1 = lambda c: 0x1000000 | int(c[0]) << 16 | int(c[1]) << 8 | int(c[2]); rows = lambda v: ',\n'.join('    ' + x for x in v)
nums = lambda name, v: ['static const unsigned %s[] = {' % name] + [','.join(map(str, v[i:i + 16])) + ',' for i in range(0, len(v), 16)] + ['};']
class Pack:
    def __init__(s): s.b = bytearray()
    def add(s, b): at = 32 + len(s.b); s.b.extend(b); return '{ %d, %d }' % (at, len(b))
    def save(s, name): key = tag(bytes(s.b)); (ROOT / 'art').mkdir(exist_ok=True); (ROOT / 'art' / name).write_bytes(b'PUMPKOART1\r\n%s\n' % key.encode() + b'\0' * 9 + s.b); print('art/%s: %d KB' % (name, len(s.b) // 1024)); return '{ "art/%s", "%s" }' % (name, key)
def pictures(pk, names, IM, out):
    """their half-block versions, one master of each, and a table for each cell"""
    masters = [bt709(im) for im in IM]; mz = [pk.add(deflate(paeth(m))) for m in masters]; table = []
    for n, im in zip(names, IM): out += nums('LO_' + n, [rgb1(c) for c in np.asarray(Image.fromarray(im).resize((80, im.shape[0] // 8), Image.BOX)).reshape(-1, 3)]) + nums('FLAT_' + n, [rgb1(PAL[k]) for k in flat(im)])
    for cell in CELLS:
        row = []
        for im, m in zip(IM, masters): w, h = im.shape[1] * cell[0] // 8, im.shape[0] * cell[1] // 16; j = cjxl(np.asarray(Image.fromarray(im).resize((w, h), Image.LANCZOS)), 1.2) if cell in JXL_CELLS else b''; row.append('{ "%s-%s-%dx%d.ppm", "%s-%s.jxl", %s, %d, %d }' % (NAME, tag(m.tobytes()), *cell, NAME, tag(j), pk.add(j) if j else '{ 0, 0 }', w, h))
        table.append('{ ' + ',\n      '.join(row) + ' }')
    return ['{ %s, %d, %d }' % (z, im.shape[1], im.shape[0]) for z, im in zip(mz, IM)], table, ['{ 80, %d, LO_%s, FLAT_%s }' % (im.shape[0] // 8, n, n) for n, im in zip(names, IM)]
def show(png, name, im, mask=None):
    if png: v = im.copy(); mask is None or v.__setitem__(~mask, (90, 0, 90)); Image.fromarray(v).save(png / (name + '.png'))
def common(pool, png):
    pk = Pack(); out = ['/* PUMPKO -- the common art.  Generated by tools/make_art.py: do not edit. */', '#include "hd.h"', '#include <stddef.h>', '']; IM = pool.map(picture, [(None, i) for i in range(len(PICS))]); SH = pool.map(sheet, [(c, None, None) for c in CELLS], 1); names = sprites()
    [show(png, n.lower(), im) for (n, f), im in zip(PICS, IM)]; ms, table, lp = pictures(pk, [n for n, f in PICS], IM, out); sheets = []; lo = []; idx = []
    for g in SH: k = '%dX%d' % g['cell']; out.append('static const HdRect RECT%s[HD_COUNT] = {\n%s\n};' % (k, rows('{ %d, %d, %d, %d }' % x for x in g['rect']))); sheets.append('{ %d, %d, %d, %d, RECT%s }' % (*g['cell'], SHEET_W, g['H'], k)); print('%s: %d sprites, sheet %dx%d' % (k, len(names), SHEET_W, g['H']))
    for n, p, l in names[ntiles():]: w, h, d = small(p, l); idx.append('{ %d, %d, LO + %d, 0 }' % (w, h, len(lo))); lo += d
    sz = pk.add(deflate(paeth(SH[0]['raw']))); out += nums('LO', lo)
    for t, v in (('LoArt g_lo[HD_COUNT - HD_TILES]', idx), ('LoArt g_lo_picture[PIC_COMMON]', lp), ('Twin g_twin[TWINS]', ['{ %d, %d, %d }' % (rgb1(c), x, d) for c, x, d in PALETTE.values()]), ('HdSheet g_hd_sheets[HD_SHEETS]', sheets), ('HdMaster g_hd_master[PIC_COMMON]', ms), ('HdPicture g_hd_picture[HD_SHEETS][PIC_COMMON]', table)): out += ['const %s = {' % t, rows(v), '};']
    out += ['const HdMaster g_hd_sprites = { %s, %d, %d };' % (sz, SHEET_W, SH[0]['H']), 'const HdFile g_art = %s;' % pk.save('pumpko.art'), 'const HdSheet *g_hds = &g_hd_sheets[0];', '']; (ROOT / 'src/hd_data.c').write_text('\n'.join(out))
    (ROOT / 'src/hd.h').write_text(HEAD % (',\n'.join('    HD_%s = %d' % (n[0], i) for i, n in enumerate(names) if n[0]) + ',\n    HD_TILES = %d,\n    HD_COUNT = %d' % (ntiles(), len(names)), ', '.join('PIC_' + n for n, f in PICS), ', '.join('PIC_' + n + (' = PIC_COMMON' if not i else '') for i, n in enumerate(MPICS)), LOOKS, len(PALETTE), len(CELLS)))
def month(pool, png, mm):
    pk = Pack(); out = ["/* PUMPKO -- month %s's art.  Generated by tools/make_art.py: do not edit. */" % mm, '#include "hd.h"', '']; IM = pool.map(picture, [(mm, i) for i in range(len(MPICS))]); SH = pool.map(sheet, [(c, mm, k) for c in JXL_CELLS for k in range(LOOKS)], 1); lk = []; lo = []
    [show(png, '%s-%s' % (mm, n.lower()), im) for n, im in zip(MPICS, IM)]; [show(png, '%s-sheet%d' % (mm, q), g['rgb'], g['mask']) for q, g in enumerate(SH[:LOOKS])]; ms, table, lp = pictures(pk, MPICS, IM, out)
    for q in range(LOOKS):
        row = []
        for n, p, l in MONTHS[mm].tile_sprites(q) + MONTHS[mm].monsters(): w, h, d = small(p, l); row.append('{ %d, %d, LO + %d, 0 }' % (w, h, len(lo))); lo += d
        lk.append('{ ' + ', '.join(row) + ' }')
    out += nums('LO', lo); mz = ['{ %s, %d, %d }' % (pk.add(deflate(paeth(g['raw']))), SHEET_W, g['H']) for g in SH[:LOOKS]]; looks = []
    masks = ['{ "%s-%s.pbm", %s, %d }' % (NAME, tag(b), pk.add(deflate(b)), len(b)) for b in pool.map(pbm, [(c, mm) for c in CELLS])]
    for cell in CELLS:
        have = {g['cell']: SH[i:i + LOOKS] for i, g in enumerate(SH) if i % LOOKS == 0}.get(cell); looks.append('{ ' + ',\n      '.join('{ "%s-%s-%dx%d.ppm", "%s-%s.jxl", %s }' % (NAME, tag(SH[q]['raw'].tobytes() + COMMON_TAG()), *cell, NAME, tag(have[q]['jxl']) if have else '', pk.add(have[q]['jxl']) if have else '{ 0, 0 }') for q in range(LOOKS)) + ' }')
    out += ['const MonthArt g_art_%s = {' % mm, '  %s,' % pk.save('pumpko-%s.art' % mm)] + ['  {\n' + rows(v) + '\n  },' for v in (masks, looks, mz, table, ms, lk, lp)] + ['};', '']; (ROOT / ('src/art_%s.c' % mm)).write_text('\n'.join(out))
_ct = []
def COMMON_TAG():
    if not _ct: _ct.append(tag(sheet((CELLS[0], None, None))['raw'].tobytes()).encode())
    return _ct[0]
def main():
    av = sys.argv[1:]; png = None
    if '--png' in av: i = av.index('--png'); png = pathlib.Path(av[i + 1]); del av[i:i + 2]; png.mkdir(parents=True, exist_ok=True)
    sprites()                                          # before the pool, so each worker has them
    with Pool(2) as p:
        if not av or 'common' in av: common(p, png)
        for mm in MONTHS:
            if not av or mm in av: month(p, png, mm)
    made = [m for m in ('%02d' % i for i in range(1, 13)) if (ROOT / ('src/art_%s.c' % m)).exists()]
    (ROOT / 'src/hd_months.c').write_text('/* PUMPKO -- the months that are drawn.  Generated by tools/make_art.py: do not edit. */\n#include "hd.h"\n#include <stddef.h>\n' + ''.join('extern const MonthArt g_art_%s;\n' % m for m in made) + 'const MonthArt *const g_month_art[12] = { ' + ', '.join('&g_art_%s' % m if m in made else 'NULL' for m in ('%02d' % i for i in range(1, 13))) + ' };\n')
HEAD = """/* PUMPKO -- the art.  Generated by tools/make_art.py: do not edit.
 * The half-block art is in the program (hd_data.c, art_MM.c); the HD art is in
 * art/pumpko.art and a file for each month, art/pumpko-MM.art, and only what's
 * needed is read from them. */
#ifndef PK_HD_H
#define PK_HD_H
typedef struct { short x, y, w, h; } HdRect;
typedef struct { unsigned at, size; } HdBlob;          /* in the art file */
/* where each group of sprites starts; those below HD_TILES are the month's own */
enum {
%s
};
typedef struct { const char *file, *key; } HdFile;
/* the whole pictures: the common ones, then each month's own */
enum { %s, PIC_COMMON };
enum { %s, PIC_COUNT };
#define PIC_MONTHS (PIC_COUNT - PIC_COMMON)
#define LOOKS %d
/* one sheet for each size of SyncTERM character cell */
typedef struct { const char *ppm_file, *jxl_file; HdBlob jxl; } HdLook;       /* the names in the terminal's cache; jxl of size 0: none for this cell */
typedef struct {
    int cw, ch, w, h;                              /* the cell in pixels, and the sheet */
    const HdRect *rect;                            /* [HD_COUNT] */
} HdSheet;
typedef struct { const char *file; HdBlob z; unsigned size; } HdMask;        /* a PBM, deflated: the same for every look of a month */
typedef struct { const char *ppm_file, *jxl_file; HdBlob jxl; int w, h; } HdPicture;
typedef struct { HdBlob z; int w, h; } HdMaster;       /* RGB for the 8x16 cell, Paeth-filtered and deflated: the program scales it for the others */
typedef struct { int w, h; const unsigned *px, *flat; } LoArt;       /* half-block pixels: a Color, 0 for nothing; flat: for 256 and 16 colors */
typedef struct { unsigned rgb; unsigned char x256, dos; } Twin;       /* hand-picked colors */
#define TWINS %d
extern const Twin g_twin[TWINS];
#define HD_SHEETS %d
typedef struct {
    HdFile file;
    HdMask mask[HD_SHEETS];
    HdLook look[HD_SHEETS][LOOKS];                 /* the month's own sprites, with the tiles of each stage's place, and the common ones */
    HdMaster tiles[LOOKS];                         /* only the month's own; the rest is g_hd_sprites */
    HdPicture picture[HD_SHEETS][PIC_MONTHS];
    HdMaster master[PIC_MONTHS];
    LoArt lo[LOOKS][HD_TILES], lo_picture[PIC_MONTHS];
} MonthArt;
extern const MonthArt *const g_month_art[12];      /* NULL: not drawn yet */
extern const HdFile g_art;
extern const HdSheet g_hd_sheets[HD_SHEETS];
extern const HdPicture g_hd_picture[HD_SHEETS][PIC_COMMON];
extern const HdMaster g_hd_master[PIC_COMMON], g_hd_sprites;
extern const LoArt g_lo[HD_COUNT - HD_TILES], g_lo_picture[PIC_COMMON];
extern const HdSheet *g_hds;                       /* the one in use, and the month's (caps.c) */
extern const MonthArt *g_ma;
#endif
"""
if __name__ == '__main__': main()
