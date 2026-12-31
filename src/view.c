/* PUMPKO -- drawing the dark.  See view.h.
 *
 * What the lantern shows is stamped into the still picture, only the tiles
 * that changed; what moves goes over it.  In the dark a thing is two eyes. */
#include "view.h"
#include "months.h"
#include "stage.h"
#include "caps.h"
#include "ui.h"
#include "hot.h"
#include "players.h"
#include <stdio.h>
#include <string.h>
const char *view_place;
int view_look = -1;
static short s_shown[RH][RW];
static const int DX[4] = { 0, 1, 0, -1 }, DY[4] = { -1, 0, 1, 0 };
void view_open(int month, int stage) { caps_month(month); caps_look(view_look >= 0 ? view_look : stage & 7); st_open(PIC_ROOM); memset(s_shown, 0, sizeof s_shown); mouse(MOUSE_CLICKS); no_footer(); }
/* HD_TILE's six lights, 0 the dark - 5 beside the lantern; the rules only know dark, dim and lit */
static int light_of(const World *w, int x, int y)
{
    static const unsigned char FAR[4][5] = { { 1, 1, 2, 4, 5 }, { 1, 3, 5, 8, 11 }, { 2, 5, 9, 14, 19 }, { 3, 8, 14, 21, 29 } };       /* by how bright it burns: the square of how far each reaches */
    int dx = x - w->x, dy = y - w->y, d = dx * dx + dy * dy, l;
    if (!st_hd() && !term_24bit() && !term_256()) return world_light(w, x, y) * 5 / 2;       /* 16 colors have no room for more */
    for (l = 5; l > 0 && d > FAR[world_radius(w) - 1][5 - l]; l--) { }
    return l;
}
static int tile_id(const World *w, int x, int y, int flash)
{
    int t = w->tile[w->room][y][x], l = flash ? 5 : light_of(w, x, y);
    unsigned h = (unsigned)(x * 73 + y * 151 + w->room * 37) * 2654435761u >> 16;
    if (!world_light(w, x, y) && !flash && w->cls != MEDIUM_ && (t <= T_CLUE || t == T_CRACK)) t = t == T_CRACK ? T_WALL : T_GROUND;        /* the dark doesn't give them away */
    if (t == T_GROUND) return HD_EARTH + (int)(h % 4) * 6 + l;
    if (t == T_GROUND2) return HD_EARTH + (4 + (int)(h % 9 < 4 ? 0 : h % 9 < 7 ? 1 : h % 9 == 7 ? 2 : 3)) * 6 + l;
    return HD_TILE + t * 6 + l;
}
static void stamps(const World *w, int flash)
{
    int x, y, any = 0;
    for (y = 0; y < RH; y++) for (x = 0; x < RW; x++) {
        int id = tile_id(w, x, y, flash);
        if (id == s_shown[y][x]) continue;
        st_stamp(id, x * 32, y * 32); s_shown[y][x] = (short)id; any = 1;
    }
    if (any) st_stamped();
}
/* over: 0 what the light shows, 1 the eyes, over the dark */
static void monsters(const World *w, int flash, int over)
{
    static const int LONG[M_KINDS] = { 1, 6, 5, 10 };
    int i, y;
    for (y = 0; y < RH; y++) for (i = 0; i < MONSTERS; i++) {
        const Monster *m = &w->m[i];
        int X, Y, l, id, d, f = (w->tick / 5 + (unsigned)i) & 1;
        if (!m->kind || m->room != w->room || m->y != y) continue;
        X = m->x * 32 - DX[m->dir] * 32 * m->slide / LONG[m->kind]; Y = m->y * 32 - DY[m->dir] * 32 * m->slide / LONG[m->kind];
        d = (m->x - w->x) * (m->x - w->x) + (m->y - w->y) * (m->y - w->y);
        l = flash ? 2 : world_light(w, m->x, m->y);
        if (!flash && l && d > world_radius(w) * world_radius(w)) l = 0;
        if (over) { if (!l && (m->kind != M_LURKER || m->awake) && (m->awake || w->tick / 20 % 4)) st_sprite(HD_EYES + m->kind - 1, X, Y - (m->kind == M_SHAMBLER ? 12 : 0)); continue; }
        if (!l) continue;
        if (m->kind == M_LURKER && !m->awake) { st_sprite(HD_LURKER, X, Y); continue; }
        if (m->kind == M_SKITTER) id = HD_SKITTER + (m->hurt || m->stun ? 2 : f), l = 0;
        else if (m->kind == M_LURKER) id = HD_LURKER + (m->hurt || m->stun ? 3 : 1 + f), l = 0;
        else id = HD_SHAMBLER + (m->hurt || m->stun ? 2 : f), l = 16;
        st_sprite(id, X, Y - l);
    }
}
static void hud(const World *w, const char *say, uint8_t attr)
{
    int low = w->hp * 4 < w->hp_max;
    scr_fill(1, 1, 80, 1, ' ', ATTR(GRAY, BLACK)); scr_fill(1, 24, 80, 1, ' ', ATTR(GRAY, BLACK));
    scr_put(2, 1, "Sanity", ATTR(low && w->tick / 8 % 2 ? LRED : GRAY, BLACK)); bar(9, 1, 12, w->hp, w->hp_max, low ? LRED : LGREEN);
    scr_put(23, 1, "Oil", ATTR(GRAY, BLACK)); bar(27, 1, 8, w->oil, 100, w->oil > 15 ? YELLOW : LRED);
    scr_printf(37, 1, ATTR(LMAGENTA, BLACK), "Candy %d", w->candy); scr_printf(47, 1, ATTR(LCYAN, BLACK), "Flares %d", w->flares);
    if (w->keys) scr_put(57, 1, "KEY", ATTR(YELLOW, BLACK));
    scr_printf(62, 1, ATTR(WHITE, BLACK), "%7ld", (long)w->score);
    if (w->hunt) scr_printf(71, 1, ATTR(LRED, BLACK), "Wave %d", w->wave); else if (!view_place) scr_printf(71, 1, ATTR(GRAY, BLACK), "Stage %d", w->stage + 1);
    if (say && *say) { scr_center(24, say, attr); return; }
    scr_put(2, 24, view_place ? view_place : month_of(w->month)->place[w->stage & 7], ATTR(month_now()->ink, BLACK));
    hot(27, 24, "Space swing", ' ', ATTR(GRAY, BLACK)); hot(41, 24, "C candy", 'C', ATTR(GRAY, BLACK)); hot(51, 24, "F flare", 'F', ATTR(GRAY, BLACK)); hot(61, 24, "P pause", 'P', ATTR(GRAY, BLACK)); hot(71, 24, "Q quit", 'Q', ATTR(GRAY, BLACK));
}
void view_draw(const World *w, int flash, const char *say, uint8_t attr)
{
    int X, Y, step = w->cls == SCOUT ? 4 : 5;
    hot_clear();
    st_begin();
    stamps(w, flash);
    X = w->x * 32 - DX[w->dir] * 32 * w->slide / step; Y = w->y * 32 - DY[w->dir] * 32 * w->slide / step;
    if (w->hidden && w->tick % 90 > 6) { int hx = w->x + DX[w->dir], hy = w->y + DY[w->dir]; st_sprite(HD_EYES, hx * 32, hy * 32 + 6); }
    if (w->shot.live) st_sprite(HD_CANDY, w->shot.x * 32 + 8, w->shot.y * 32 + 4);
    monsters(w, flash, 0);
    if (!w->hidden && !(w->safe > 0 && w->tick % 4 < 2 && w->tick > TICKS)) st_sprite(HD_HERO + w->cls * 8 + w->dir * 2 + (w->slide > 2), X, Y - 16);
    if (w->swing > 2) st_sprite(HD_SLASH + w->dir, X + DX[w->dir] * 24, Y + DY[w->dir] * 24 - 6);
    monsters(w, flash, 1);
    if (w->p.state == PK_HUNTING) st_sprite(HD_PUMPKO + (w->p.stun > 5 ? 2 : (int)(w->tick / 6 % 2)), w->p.x * 32 - DX[w->p.dir] * 4 * w->p.slide - 16, w->p.y * 32 - DY[w->p.dir] * 4 * w->p.slide - 48);
    if (w->p.state == PK_HUNTING && w->night) st_sprite(HD_WEAR + w->night - 1, w->p.x * 32 - DX[w->p.dir] * 4 * w->p.slide - 16, w->p.y * 32 - DY[w->p.dir] * 4 * w->p.slide - 64);
    st_end();
    hud(w, say, attr);
}
