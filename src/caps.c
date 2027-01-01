/* PUMPKO -- terminal capabilities and the color setting. See caps.h.
 * The query strings follow SyncTERM's docs/cterm.adoc (Device Attributes,
 * CTerm Device Attributes, APC SyncTERM:VER, Q;midi, Q;JXL, the cache, the
 * pixel APCs, XTWINOPS 16, DECSET 33/35/2026). */
#include "caps.h"
#include "term.h"
#include "hd.h"
#include "inflate.h"
#include "months.h"
#include <stdio.h>
static int s_no_art;                                       /* the month's art file isn't there, or is another version's */
#include <stdlib.h>
#include <string.h>

#define APC "\x1b_SyncTERM:"
#define ST  "\x1b\\"

static int s_ice = 0, s_sync = 0, s_cache = 0;
static int s_hd = 0, s_hd_failed = 0;

static void collect(int ms, const int *flag)
{
    uint64_t end = term_now() + (uint64_t)ms;
    while (term_now() < end && term_online() && !(flag && *flag)) term_key(50);   /* replies land in g_caps */
}

/* wait for the next cache listing: 1 got one, 0 none came */
static int list_wait(int ms)
{
    int before = g_caps.cache_replies;
    uint64_t end = term_now() + (uint64_t)ms;
    while (g_caps.cache_replies == before && term_now() < end && term_online()) term_key(50);
    return g_caps.cache_replies != before;
}
/* the same, but no longer than until *flag is set */
static int list_wait_or(int ms, const int *flag)
{
    int before = g_caps.cache_replies;
    uint64_t end = term_now() + (uint64_t)ms;
    while (g_caps.cache_replies == before && !*flag && term_now() < end && term_online()) term_key(50);
    return g_caps.cache_replies != before;
}

void caps_detect(void)
{
    term_ctl("\x1b[c");                               /* Device Attributes */
    collect(1500, &g_caps.answered);
    if (!g_caps.answered) return;
    if (!g_caps.cterm) {
        /* a modern terminal: its name, then Secondary DA (replies come in
         * order, so when DA2 is in, any XTVERSION reply is too) */
        term_ctl("\x1b[>0q\x1b[>c");
        collect(800, &g_caps.da2);
        return;
    }
    term_ctl("\x1b[<c");                              /* CTerm feature list */
    collect(1200, &g_caps.ctda);
    if (!g_caps.ctda) return;
    /* SyncTERM 1.1 and later ignore an APC they don't know.  Each of these
     * needs its cache working (SyncTERM drops every APC otherwise), so the
     * listing is the test. */
    term_ctl(APC "VER" ST APC "C;L;pumpko-*.mid" ST "\x1b[=3n\x1b[16t");
    /* two ways to ask for the cell size: SyncTERM 1.10 answers only the first */
    /* replies come in order, and the cell size is no APC: once it's here, a
     * listing that isn't never will be.  A slow line gets its time. */
    s_cache = list_wait_or(6000, &g_caps.cell_h);
    if (g_caps.rev_major >= 2 || (g_caps.rev_major == 1 && g_caps.rev_minor >= 333))
        term_ctl(APC "Q;midi" ST);                    /* can this session play MIDI? */
    if (g_caps.rev_major >= 2 || (g_caps.rev_major == 1 && g_caps.rev_minor >= 329))
        term_ctl(APC "Q;libsndfile" ST);              /* can it play sound files? */
    if (g_caps.pixels) term_ctl(APC "Q;JXL" ST);
    collect(400, NULL);
}

/* synchronized output: the background and the sprites over it show as one */
static int whole_frames(void) { return g_caps.rev_major >= 2 || strstr(g_caps.ident, "RGTERM") != NULL; }
void caps_start(void)
{
    if (g_caps.cterm) {
        /* 33: blink means bright background; 35: and the text doesn't
         * blink too (SyncTERM 2.0 treats the two separately) */
        term_ctl("\x1b[?33h\x1b[?35h");
        term_set_ice(1);
        s_ice = 1;
        if (whole_frames()) { term_set_sync(1); s_sync = 1; }   /* synchronized output: SyncTERM 2.0, RGTerm */
    }
}

void caps_stop(void)
{
    if (s_ice) term_ctl("\x1b[?35l\x1b[?33l");
    term_set_ice(0);
    term_set_sync(0);
    s_ice = s_sync = s_hd = 0;
}

int caps_macros(void) { return !strncmp(g_caps.ident, "SyncTERM", 8); }
int caps_cache_ok(void) { return s_cache; }

/* SyncTERM: CTerm feature 6, which text-mode SyncTERM leaves out.  Other
 * terminals: answering Secondary DA or XTVERSION means a modern emulator,
 * and they all do 256 colors.  Classic BBS terminals answer neither. */
int caps_can_256(void)
{
    if (g_caps.cterm) return g_caps.ext_pal;
    return g_caps.da2 || g_caps.ident[0];
}

/* 24-bit: SyncTERM has done 38;2 since 1.1, alongside the extended palette.
 * Elsewhere only terminals known for it: a few modern ones (macOS Terminal)
 * stop at 256, so Auto stays at 256 for one it doesn't know. */
int caps_can_24bit(void)
{
    static const char *const KNOWN[] = { "kitty", "WezTerm", "iTerm2", "foot", "ghostty", "Ghostty", "Alacritty",
                                         "XTerm", "tmux", "mintty", "Konsole", "contour", "rio", "Windows Terminal" };
    size_t i;
    if (g_caps.cterm) return g_caps.ext_pal;
    for (i = 0; i < sizeof KNOWN / sizeof KNOWN[0]; i++) if (g_caps.ident[0] && strstr(g_caps.ident, KNOWN[i])) return 1;
    if (!g_caps.da2) return 0;
    if (g_caps.da2_kind == 0) return g_caps.da2_ver == 10 || g_caps.da2_ver == 95 || g_caps.da2_ver == 136;
    return g_caps.da2_kind == 41 || g_caps.da2_kind == 65 || g_caps.da2_kind == 77 || g_caps.da2_kind == 84;
}

/* HD: SyncTERM's pixel operations (CTerm feature 4) with the extended
 * palette, a cache that answers, a cell size the art can be scaled to, and
 * SyncTERM 2.0, whose synchronized output shows a moving picture as one. */
static const HdSheet *sheet(void)
{
    int i;
    for (i = 0; i < HD_SHEETS; i++) if (g_hd_sheets[i].cw == g_caps.cell_w && g_hd_sheets[i].ch == g_caps.cell_h) return &g_hd_sheets[i];
    return NULL;
}
static int cell_ok(void) { return sheet() != NULL; }
/* the image buffers, masks and pastes: CTerm 1.329, which is SyncTERM 1.10 (RGTerm says 1.333) */
static int hd_version(void) { return g_caps.rev_major >= 2 || (g_caps.rev_major == 1 && g_caps.rev_minor >= 329); }
int caps_can_hd(void)
{
    return g_caps.cterm && g_caps.ctda && g_caps.pixels && g_caps.ext_pal && s_cache && !s_hd_failed && hd_version() && cell_ok();
}

/* Why this SyncTERM can't show HD, and what to do about it: up to 58
 * characters.  NULL when it can, or when the terminal isn't SyncTERM. */
const char *caps_hd_why_not(void)
{
    if (!g_caps.cterm) return NULL;
    if (caps_can_hd()) return s_hd || whole_frames() ? NULL : "You can pick HD too, but SyncTERM 2.0 shows it smoother.";
    if (!g_caps.ctda || !hd_version()) return "HD needs a newer SyncTERM (1.10 or later).";
    if (!g_caps.pixels || !g_caps.ext_pal) return "HD needs SyncTERM running in a window, not text mode.";
    if (s_no_art) return "HD is off: the sysop needs to copy the door's art folder.";
    if (!s_cache || s_hd_failed) return "HD is off: SyncTERM couldn't save the art in its cache.";
    if (g_caps.cell_w <= 0 || g_caps.cell_h <= 0) return "HD is off: SyncTERM didn't give its character size.";
    return "For HD set SyncTERM's Screen Mode to 80x25.";
}
int caps_hd_on(void) { return s_hd; }

static void b64(const unsigned char *in, size_t n, char *out)
{
    static const char T[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    size_t i, o = 0;
    for (i = 0; i + 2 < n; i += 3) {
        out[o++] = T[in[i] >> 2]; out[o++] = T[((in[i] & 3) << 4) | (in[i + 1] >> 4)];
        out[o++] = T[((in[i + 1] & 15) << 2) | (in[i + 2] >> 6)]; out[o++] = T[in[i + 2] & 63];
    }
    if (n - i == 1) { out[o++] = T[in[i] >> 2]; out[o++] = T[(in[i] & 3) << 4]; out[o++] = '='; out[o++] = '='; }
    else if (n - i == 2) { out[o++] = T[in[i] >> 2]; out[o++] = T[((in[i] & 3) << 4) | (in[i + 1] >> 4)]; out[o++] = T[(in[i + 1] & 15) << 2]; out[o++] = '='; }
    out[o] = 0;
}

/* APC SyncTERM:<verb><base64 of data> ST */
static int apc_b64(const char *verb, const unsigned char *data, unsigned size)
{
    size_t n = strlen(APC) + strlen(verb) + (size + 2) / 3 * 4 + strlen(ST) + 1;
    char *s = malloc(n);
    if (!s) return 0;
    snprintf(s, n, APC "%s", verb);
    b64(data, size, s + strlen(s));
    strcat(s, ST);
    term_ctl(s);
    free(s);
    return 1;
}

/* is `name` in this BBS's cache?  1 yes, 0 no, -1 no answer */
static int s_list_ms = 2500;
int caps_cached(const char *name)
{
    char q[96];
    snprintf(q, sizeof q, APC "C;L;%s" ST, name);
    term_ctl(q);
    if (!list_wait(s_list_ms)) return -1;
    {
        const char *p = g_caps.cache;
        size_t n = strlen(name);
        while (*p) {
            if (!strncmp(p, name, n) && (p[n] == '\n' || p[n] == 0)) return 1;
            p = strchr(p, '\n');
            if (!p) break;
            p++;
        }
    }
    return 0;
}

int caps_store(const char *name, const unsigned char *data, unsigned size)
{
    char verb[96];
    int ok;
    snprintf(verb, sizeof verb, "C;S;%s;", name);
    if (!apc_b64(verb, data, size)) return 0;
    s_list_ms = 60000;                                /* the answer comes after the picture: a slow line takes a while */
    ok = caps_cached(name) == 1;
    s_list_ms = 2500;
    return ok;
}

/* The art goes into this BBS's SyncTERM cache once (the name carries a hash
 * of it, and SyncTERM keeps the file between calls), then into image buffer 1
 * each session: the JPEG XL where SyncTERM decodes it, else the PPM.  The PBM
 * mask cuts the sprites out of either: SyncTERM ignores a JPEG XL's alpha. */
/* a piece of art/pumpko-MM.art; NULL: no such file, or not the one this program was built with */
static unsigned char *art(const HdFile *from, HdBlob b)
{
    char head[33];
    unsigned char *p = NULL;
    FILE *f = fopen(from->file, "rb");
    if (!f) return NULL;
    if (fread(head, 32, 1, f) == 1 && !memcmp(head, "PUMPKOART1\r\n", 12) && !memcmp(head + 12, from->key, 10) && !fseek(f, (long)b.at, SEEK_SET)
        && (p = malloc(b.size)) && fread(p, b.size, 1, f) != 1) { free(p); p = NULL; }
    fclose(f);
    return p;
}
static int art_ok(void) { unsigned char *p = art(&g_art, g_hd_sprites.z), *q = art(&g_ma->file, g_ma->tiles[0].z); s_no_art = !p || !q; free(p); free(q); return !s_no_art; }
static int store_art(const char *name, const HdFile *from, HdBlob b) { unsigned char *p = art(from, b); int ok = p && caps_store(name, p, b.size); free(p); return ok; }
#define LOOK(k) (&g_ma->look[g_hds - g_hd_sheets][k])
#define MASK (&g_ma->mask[g_hds - g_hd_sheets])
static unsigned char *the_mask(const HdMask *m)
{
    unsigned char *z = art(&g_ma->file, m->z), *p = malloc(m->size);
    if (!z || !p || !inflate_raw(z, m->z.size, p, m->size)) { free(p); p = NULL; }
    free(z);
    return p;
}
static int store_mask(const char *name) { unsigned char *p = the_mask(MASK); int ok = p && caps_store(name, p, MASK->size); free(p); return ok; }
/* The PPMs are made here from one master of each picture, drawn for the 8x16
 * cell, instead of being kept in every size. */
static unsigned char *master(const HdFile *from, const HdMaster *m)
{
    size_t n = (size_t)m->w * m->h * 3, row = (size_t)m->w * 3, i;
    unsigned char *z = art(from, m->z), *p = malloc(n);
    if (!z || !p || !inflate_raw(z, m->z.size, p, n)) { free(z); free(p); return NULL; }
    free(z);
    for (i = 0; i < n; i++) {                                                /* undo the Paeth filter */
        int l = i % row >= 3 ? p[i - 3] : 0, u = i >= row ? p[i - row] : 0, c = i >= row && i % row >= 3 ? p[i - row - 3] : 0;
        int e = l + u - c, dl = abs(e - l), du = abs(e - u), dc = abs(e - c);
        p[i] = (unsigned char)(p[i] + (dl <= du && dl <= dc ? l : du <= dc ? u : c));
    }
    return p;
}
static unsigned char *new_ppm(int w, int h, unsigned char **px, unsigned *size)
{
    char head[32];
    int n = snprintf(head, sizeof head, "P6\n%d %d\n255\n", w, h);
    unsigned char *p = calloc(1, (size_t)n + (size_t)w * h * 3);
    if (!p) return NULL;
    memcpy(p, head, (size_t)n); *px = p + n; *size = (unsigned)n + (unsigned)w * h * 3;
    return p;
}
/* box-scales rectangle a of `in` into rectangle b of `out`; bits: only the
 * pixels set there count, so a sprite's edge doesn't mix with what's outside */
static void box(const unsigned char *in, int stride, HdRect a, const unsigned char *bits, unsigned char *out, int ostride, HdRect b)
{
    int x, y, i, j, c;
    for (y = 0; y < b.h; y++) for (x = 0; x < b.w; x++) {
        double x0 = (double)x * a.w / b.w, x1 = (double)(x + 1) * a.w / b.w, y0 = (double)y * a.h / b.h, y1 = (double)(y + 1) * a.h / b.h, sum[3] = { 0, 0, 0 }, all = 0;
        unsigned char *o = out + ((size_t)(b.y + y) * ostride + b.x + x) * 3;
        for (j = (int)y0; j < a.h && j < y1; j++) for (i = (int)x0; i < a.w && i < x1; i++) {
            double k = ((i + 1 < x1 ? i + 1 : x1) - (i > x0 ? i : x0)) * ((j + 1 < y1 ? j + 1 : y1) - (j > y0 ? j : y0));
            size_t at = (size_t)(a.y + j) * stride + a.x + i;
            if (bits && !(bits[at >> 3] >> (7 - (at & 7)) & 1)) continue;
            for (c = 0; c < 3; c++) sum[c] += k * in[at * 3 + c];
            all += k;
        }
        if (all > 0) for (c = 0; c < 3; c++) o[c] = (unsigned char)(sum[c] / all + .5);
    }
}
static int store_picture(int id, const HdPicture *t)
{
    const HdMaster *m = id < PIC_COMMON ? &g_hd_master[id] : &g_ma->master[id - PIC_COMMON];
    HdRect a = { 0, 0, (short)m->w, (short)m->h }, b = { 0, 0, (short)t->w, (short)t->h };
    unsigned char *in = master(id < PIC_COMMON ? &g_art : &g_ma->file, m), *px, *p;
    unsigned size;
    int ok = 0;
    if (in && (p = new_ppm(t->w, t->h, &px, &size))) { box(in, m->w, a, NULL, px, t->w, b); ok = caps_store(t->ppm_file, p, size); free(p); }
    free(in);
    return ok;
}
static int store_sheet(int look)
{
    const HdSheet *from = &g_hd_sheets[0];
    unsigned char *in = master(&g_art, &g_hd_sprites), *tiles = master(&g_ma->file, &g_ma->tiles[look]), *mask = the_mask(&g_ma->mask[0]), *px, *p = NULL;
    unsigned size, i, bits = (unsigned)from->w * from->h / 8;
    int ok = in && mask && tiles && g_ma->mask[0].size > bits && (p = new_ppm(g_hds->w, g_hds->h, &px, &size)) != NULL;
    if (ok) {
        for (i = 0; i < HD_COUNT; i++) box(i < HD_TILES ? tiles : in, from->w, from->rect[i], mask + g_ma->mask[0].size - bits, px, g_hds->w, g_hds->rect[i]);
        ok = caps_store(LOOK(look)->ppm_file, p, size);
    }
    free(p); free(mask); free(tiles); free(in);
    return ok;
}
/* a JPEG XL: where SyncTERM decodes it, and there is one for its character cell */
static int use_jxl(void) { return g_caps.jxl == 1 && LOOK(0)->jxl.size > 0; }
static const HdPicture *pict(int id) { return id < PIC_COMMON ? &g_hd_picture[g_hds - g_hd_sheets][id] : &g_ma->picture[g_hds - g_hd_sheets][id - PIC_COMMON]; }
static void sending(unsigned kb)
{
    char line[80];
    scr_clear(ATTR(GRAY, BLACK));
    scr_center(11, "Sending the HD graphics to your terminal...", ATTR(WHITE, BLACK));
    snprintf(line, sizeof line, "about %u KB, once: SyncTERM keeps them for this BBS", kb);
    scr_center(13, line, ATTR(DGRAY, BLACK));
    scr_flush();
}
static int s_hd_ready = 0;
int g_look = 0;
const MonthArt *g_ma;
static unsigned char s_ready[PIC_COUNT];               /* these pictures are in the terminal's cache */
static int have(const char *name, int kind, int id)     /* kind: 0 mask, 1 sheet in look id, 2 picture id */
{
    int jxl = use_jxl(), ok;
    const HdPicture *t = pict(kind == 2 ? id : 0);
    const HdLook *k = LOOK(kind == 1 ? id : 0);
    unsigned size = kind == 0 ? MASK->size : kind == 1 ? (jxl ? k->jxl.size : (unsigned)(g_hds->w * g_hds->h * 3)) : (jxl ? t->jxl.size : (unsigned)(t->w * t->h * 3));
    if (caps_cached(name) == 1) return 1;
    if (size > 30000) sending(size / 3 * 4 / 1024);
    ok = kind == 0 ? store_mask(name)
       : kind == 1 ? (jxl ? store_art(name, &g_ma->file, k->jxl) : store_sheet(id))
       : (jxl ? store_art(name, id < PIC_COMMON ? &g_art : &g_ma->file, t->jxl) : store_picture(id, t));
    scr_invalidate();
    if (!ok) s_hd_failed = 1;                      /* a full cache, or a read-only one: stay in 24-bit */
    return ok;
}
/* SyncTERM draws from image buffer 1: this place's sheet goes in there */
static int s_loaded = -1;
static const MonthArt *s_mask;                         /* whose mask is loaded */
static int load_look(int look)
{
    int jxl = use_jxl();
    const HdLook *k = LOOK(look);
    char b[160];
    if (s_loaded == look) return 1;
    if (s_mask != g_ma) {                                    /* its monsters have their own shapes */
        if (!have(MASK->file, 0, 0)) return 0;
        snprintf(b, sizeof b, APC "C;LoadPBM;%s" ST, MASK->file); term_ctl(b); s_mask = g_ma;
    }
    if (!have(jxl ? k->jxl_file : k->ppm_file, 1, look)) return 0;
    snprintf(b, sizeof b, APC "C;%s;B=1;%s" ST, jxl ? "LoadJXL" : "LoadPPM", jxl ? k->jxl_file : k->ppm_file);
    term_ctl(b);
    s_loaded = look;
    return 1;
}
/* another month's places and bosses */
void caps_month(int month)
{
    const MonthArt *a;
    month_show(month);
    for (month = (month % 12 + 12) % 12; !(a = g_month_art[month]); month = (month + 11) % 12) { }
    if (a == g_ma) return;
    g_ma = a; s_loaded = -1; memset(s_ready + PIC_COMMON, 0, PIC_MONTHS);
}
int caps_look(int look)
{
    g_look = look >= 0 && look < LOOKS ? look : 0;
    if (!s_hd) return 0;
    if (!load_look(g_look)) { s_hd = 0; term_set_depth(DEPTH_24BIT); return 0; }
    return 1;
}
static int hd_prepare(void)
{
    if (s_hd_ready) return 1;
    if (s_hd_failed || !sheet()) return 0;
    if (!art_ok()) { s_hd_failed = 1; return 0; }
    g_hds = sheet();
    if (!load_look(g_look)) return 0;
    s_hd_ready = 1;
    return 1;
}

/* A whole picture, sent the first time it's needed.  0: HD has just gone off. */
int caps_picture_ready(int id)
{
    const HdPicture *t = pict(id);
    if (!s_hd) return 0;
    if (!s_ready[id]) {
        if (!have(use_jxl() ? t->jxl_file : t->ppm_file, 2, id)) { s_hd = 0; term_set_depth(DEPTH_24BIT); return 0; }
        s_ready[id] = 1;
    }
    return 1;
}
void caps_draw_picture(int id, int row, int rows)
{
    const HdPicture *t = pict(id);
    char b[160];
    snprintf(b, sizeof b, APC "C;%s;SW=%d;SH=%d;DX=0;DY=%d;%s" ST, use_jxl() ? "DrawJXL" : "DrawPPM", 80 * g_hds->cw, rows * g_hds->ch, (row - 1) * g_hds->ch, use_jxl() ? t->jxl_file : t->ppm_file);
    scr_pre(b);
}

void caps_set_color(int pref)
{
    int d = DEPTH_16;
    /* without whole frames (SyncTERM 1.10) moving sprites flicker: HD is there for who picks it, Auto is not */
    s_hd = (pref == COLOR_HD || (pref == COLOR_AUTO && whole_frames())) && caps_can_hd() && hd_prepare();
    if (s_hd || pref == COLOR_HD || pref == COLOR_24BIT || (pref == COLOR_AUTO && caps_can_24bit())) d = DEPTH_24BIT;
    else if (pref == COLOR_256 || (pref == COLOR_AUTO && caps_can_256())) d = DEPTH_256;
    if (pref == COLOR_HD && !s_hd && !caps_can_24bit()) d = caps_can_256() ? DEPTH_256 : DEPTH_16;
    term_set_depth(d);
}

/* the next one of them this terminal can show */
int caps_next_color(int pref)
{
    int i;
    for (i = 1; i <= NCOLOR_PREFS; i++) {
        int p = (pref + i) % NCOLOR_PREFS;
        if (p == COLOR_AUTO || p == COLOR_16 || (p == COLOR_256 && caps_can_256()) || (p == COLOR_24BIT && caps_can_24bit()) || (p == COLOR_HD && caps_can_hd())) return p;
    }
    return COLOR_AUTO;
}

/* what the screen is showing right now, for the Options screen */
const char *caps_display_name(void)
{
    return s_hd ? "HD" : term_24bit() ? "24-bit" : term_256() ? "256 colors" : "16 colors";
}

const char *caps_color_name(int pref)
{
    if (pref == COLOR_16) return "16 colors";
    if (pref == COLOR_256) return "256 colors";
    if (pref == COLOR_24BIT) return "24-bit color";
    if (pref == COLOR_HD) return s_hd ? "HD pixel graphics" : "HD (not on this terminal)";
    return s_hd ? "Auto (HD pixel graphics)" : caps_can_24bit() ? "Auto (24-bit color)" : caps_can_256() ? "Auto (256 colors)" : "Auto (16 colors)";
}

static const char *da2_name(void)
{
    switch (g_caps.da2_kind) {
        case 0:
            if (g_caps.da2_ver == 10) return "Windows Terminal";
            if (g_caps.da2_ver == 95) return "iTerm2";
            if (g_caps.da2_ver == 136) return "PuTTY";
            return "VT100-class terminal";
        case 1: return "VT220-class terminal";
        case 41: return "xterm";
        case 65: return "VTE terminal";
        case 77: return "mintty";
        case 83: return "GNU screen";
        case 84: return "tmux";
        case 85: return "rxvt-unicode";
    }
    return "ANSI terminal";
}

const char *caps_describe(void)
{
    static char buf[120];
    const char *c = caps_can_hd() ? ", HD" : caps_can_24bit() ? ", 24-bit color" : caps_can_256() ? ", 256 colors" : "";
    if (g_caps.cterm)
        snprintf(buf, sizeof buf, "%s (CTerm %d.%d)%s%s", g_caps.ident[0] ? g_caps.ident : g_caps.ctda ? "SyncTERM" : "CTerm terminal",
                 g_caps.rev_major, g_caps.rev_minor, *c ? c : s_ice ? ", iCE color" : "", g_caps.midi == 1 ? ", MIDI" : "");
    else if (g_caps.ident[0]) snprintf(buf, sizeof buf, "%s%s", g_caps.ident, c);
    else if (g_caps.da2) snprintf(buf, sizeof buf, "%s%s", da2_name(), c);
    else if (g_caps.answered) snprintf(buf, sizeof buf, "ANSI terminal");
    else snprintf(buf, sizeof buf, "ANSI terminal (no replies)");
    return buf;
}
