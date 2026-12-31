/* PUMPKO -- pages, the bottom line, waiting for a key.  See ui.h. */
#include "ui.h"
#include "months.h"
#include "hot.h"
#include "prefs.h"
#include "snd.h"
#include <stdio.h>
#include <string.h>
void (*ui_meanwhile)(void);
int ui_hovers;
static int relight(void);
static char s_foot[100];                                    /* the bottom line's text, while there is one */
void no_footer(void) { s_foot[0] = 0; }
int wait_key(int ms)
{
    uint64_t end = term_now() + (uint64_t)ms;
    while (term_online() && term_now() < end) {
        int k;
        snd_poll(); snd_idle();
        if (ui_meanwhile) ui_meanwhile();
        if ((k = term_key(200)) == KEY_NONE) continue;
        if (k == KEY_HOVER && !ui_hovers) { relight(); continue; }
        if (k == KEY_CLICK && !(k = hot_at(g_mouse_x, g_mouse_y))) continue;      /* nothing there */
        return k;
    }
    return KEY_NONE;
}
void mouse(int mode) { term_mouse(g_prefs.mouse ? mode : MOUSE_OFF); }
void page(const char *title)
{
    scr_clear(ATTR(GRAY, BLACK)); hot_clear(); s_foot[0] = 0; mouse(MOUSE_HOVER);
    scr_box(1, 1, 80, 23, ATTR(month_now()->ink, BLACK), title);
}
/* a word on the lightbar: white on blue when it's lit, its key yellow */
void lit_word(int x, int y, const char *t, int len, unsigned keys, int on)
{
    const Month *m = month_now();
    int i;
    for (i = 0; i < len; i++) {
        int key = i < 32 && keys >> i & 1;
        if (on && term_24bit()) scr_putc2(x + i, y, (unsigned char)t[i], key ? TC_RGB(255, 236, 120) : TC_RGB(255, 255, 255), TC_RGB(m->bar.r, m->bar.g, m->bar.b));
        else scr_putc(x + i, y, (unsigned char)t[i], on ? ATTR(key ? YELLOW : WHITE, m->ink == BROWN ? RED : BLUE) : ATTR(key ? YELLOW : GRAY, BLACK));
    }
}
/* The bottom line: "~Left/~Right games   ~Q back".  What follows a ~ up to the
 * next space or / is a key; it and its words, up to three spaces, are one
 * thing to click, and light up under the mouse. */
static int s_foot_at;
void footer(const char *text)
{
    static const struct { const char *name; int key; } K[] = { { "Left", KEY_LEFT }, { "Right", KEY_RIGHT }, { "Up", KEY_UP }, { "Down", KEY_DOWN }, { "Enter", KEY_ENTER }, { "Esc", KEY_ESC } };
    int n = 0, x;
    const char *p;
    if (text != s_foot) snprintf(s_foot, sizeof s_foot, "%s", text);
    for (p = s_foot; *p; p++) n += *p != '~';
    scr_fill(1, 24, 80, 1, ' ', ATTR(GRAY, BLACK));
    s_foot_at = 0;
    for (p = s_foot, x = 41 - n / 2; *p; ) {
        char w[80];
        int len = 0, key = 0, naming = 0;
        unsigned keys = 0, i;
        while (*p == ' ') { p++; x++; }
        if (!*p) break;
        while (*p && len < 78 && strncmp(p, "   ", 3) && !(len && *p == '~')) {
            if (*p == '~') { naming = 1; p++; for (i = 0; i < sizeof K / sizeof K[0]; i++) if (!strncmp(p, K[i].name, strlen(K[i].name))) key = K[i].key; if (!key) key = (unsigned char)*p; continue; }
            if (*p == ' ' || *p == '/') naming = 0;
            if (naming) keys |= 1u << len;
            w[len++] = *p++;
        }
        if (key) { int on = g_mouse_y == 24 && g_mouse_x >= x && g_mouse_x < x + len && g_prefs.mouse && term_mouse_ok(); if (on) s_foot_at = x; hot_area(x, 24, len, 1, key); lit_word(x, 24, w, len, keys, on); }
        else { w[len] = 0; scr_put(x, 24, w, ATTR(DGRAY, BLACK)); }
        x += len;
    }
}
static int relight(void)                                    /* the mouse moved: 1, that's all it did */
{
    int was = s_foot_at;
    if (!s_foot[0]) return 0;
    footer(s_foot);
    if (was != s_foot_at) scr_flush();
    return 1;
}


void bar(int x, int y, int w, int v, int max, int color)
{
    int i, n = max > 0 ? (v * w + max - 1) / max : 0;
    for (i = 0; i < w; i++) scr_putc(x + i, y, i < n ? 0xDB : 0xB0, ATTR(i < n ? color : DGRAY, BLACK));
}
int menu(int x, int y, int w, const char *const *item, int n, int sel, int step)
{
    int i, k;
    for (;;) {
        for (i = 0; i < n; i++) {
            uint8_t a = i == sel ? ATTR(WHITE, RED) : ATTR(GRAY, BLACK);
            scr_fill(x, y + i * step, w, 1, ' ', a); scr_putc(x + 1, y + i * step, (unsigned char)('1' + i), i == sel ? ATTR(YELLOW, RED) : ATTR(YELLOW, BLACK)); scr_printf(x + 4, y + i * step, a, "%.*s", w - 5, item[i]);
            hot_area(x, y + i * step, w, 1, '1' + i);
        }
        scr_flush();
        ui_hovers = 1; k = wait_key(MENU_IDLE_MS); ui_hovers = 0;
        if (k == KEY_HOVER) { int h = hot_at(g_mouse_x, g_mouse_y); relight(); if (h >= '1' && h < '1' + n) sel = h - '1'; continue; }
        if (k == KEY_UP) { sel = (sel + n - 1) % n; snd_sfx(SFX_SELECT); }
        else if (k == KEY_DOWN) { sel = (sel + 1) % n; snd_sfx(SFX_SELECT); }
        else if (k == KEY_ENTER || k == ' ') return sel;
        else if (k >= '1' && k < '1' + n) return k - '1';
        else if (k == 'Q' || k == KEY_ESC || k == KEY_NONE) return -1;
    }
}
int wrap(int x, int y, int w, const char *t, uint8_t attr)
{
    int rows = 0;
    while (*t) {
        int n = (int)strlen(t), i;
        if (n > w) { for (i = w; i > 0 && t[i] != ' '; i--) { } n = i ? i : w; }
        scr_printf(x, y + rows++, attr, "%.*s", n, t);
        t += n; while (*t == ' ') t++;
    }
    return rows;
}
