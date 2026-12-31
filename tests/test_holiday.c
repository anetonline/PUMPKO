#include "../src/holiday.h"
#include "../src/world.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
static World w;
static int count(int tile) { int r, x, y, n = 0; for (r = 0; r < ROOMS; r++) for (y = 0; y < RH; y++) for (x = 0; x < RW; x++) n += w.tile[r][y][x] == tile; return n; }
static int alive(void) { int i, n = 0; for (i = 0; i < MONSTERS; i++) n += w.m[i].kind != M_NONE; return n; }
int main(void)
{
    static const int ONCE[NIGHTS] = { 0, 1031, 0, 1205, 1224, 1231, 214, 401, 430 };
    int i, n, s, y, chests[2] = { 0, 0 }, little[2] = { 0, 0 };
    long d;
    /* the calendar, against the C library's, for thirty years */
    struct tm t; time_t at;
    int thirteen = 0;
    for (memset(&t, 0, sizeof t), t.tm_year = 126, t.tm_mday = 1, t.tm_hour = 12, i = 0; i < 366 * 30; i++, t.tm_mday++) {
        at = mktime(&t); (void)at;
        y = t.tm_year + 1900; d = y * 10000L + (t.tm_mon + 1) * 100 + t.tm_mday; n = holiday_on(d);
        assert(n >= 0 && n < NIGHTS);
        assert((n == NIGHT_FRIDAY) == (t.tm_mday == 13 && t.tm_wday == 5));
        if (n == NIGHT_FRIDAY) thirteen++; else if (n) assert(d % 10000 == ONCE[n]); else for (s = 1; s < NIGHTS; s++) assert(ONCE[s] == 0 || d % 10000 != ONCE[s]);
    }
    assert(thirteen > 45 && holiday_on(20260213) == NIGHT_FRIDAY && holiday_on(20261113) == NIGHT_FRIDAY && !holiday_on(0) && !holiday_on(20261301));
    for (i = 1; i < NIGHTS; i++) {                                           /* every line fits on the screen */
        const Holiday *h = &g_holiday[i];
        assert(strlen(h->name) + 3 + strlen(h->hello) < 79 && strlen(h->rule) < 79);
        for (n = 0; n < 3; n++) { if (strlen(h->taunt[n]) > 78 || strlen(h->open[n]) > 78) printf("too long: %s / %s\n", h->taunt[n], h->open[n]); assert(strlen(h->taunt[n]) <= 78 && strlen(h->open[n]) <= 78); }
    }
    for (n = 0; n < NIGHTS; n++) for (i = 0; i < 400; i++) {                 /* every night can be walked, and played by a hero who never stands still */
        Input in = { 0, 0 }; uint32_t r = (uint32_t)i * 77 + 1;
        world_hero(&w, i % CLASSES, 9); w.night = n; if (i % 5 == 4) world_hunt(&w, (uint32_t)i + 1); else world_stage(&w, i % 8, (uint32_t)i + 1);
        assert(world_reaches(&w));
        if (!n || n == NIGHT_CHRISTMAS) if (i % 5 != 4) chests[n != 0] += count(T_CHEST);
        if (!n || n == NIGHT_WALPURGIS) little[n != 0] += alive();
        if (n == NIGHT_VALENTINE) for (s = 0; s < MONSTERS; s++) assert(!w.m[s].kind || w.m[s].awake);
        for (s = 0; s < TICKS * 60 && w.hp > 0; s++) {
            if (s % 9 == 0) { in.held = 1u << (pk_rand(&r) >> 7) % 4; in.go = in.held | (pk_rand(&r) % 3 ? 16u : 32u); } else in.go = 0;
            { int candy = w.candy; world_tick(&w, &in); if (w.ev & EV_GRABBED && n == NIGHT_KRAMPUS) assert(w.candy == 0 && (candy == 0 || w.ev & EV_ROBBED)); }
            assert(w.candy >= 0 && w.oil >= 0 && w.hp <= w.hp_max && w.x >= 0 && w.x < RW && w.y >= 0 && w.y < RH);
        }
    }
    assert(chests[1] > chests[0] * 3 / 2 && little[1] > little[0]);
    printf("PASS holiday\n"); return 0;
}
