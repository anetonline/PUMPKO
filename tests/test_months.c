#include "../src/months.h"
#include "../src/world.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
static int bad;
static void fits(const char *s, size_t n, const char *what) { if (!s || !*s || strlen(s) > n) { printf("%s: %d > %d: %s\n", what, s ? (int)strlen(s) : -1, (int)n, s ? s : ""); bad++; } }
int main(void)
{
    static const Month *const ALL[] = { &g_january, &g_february, &g_march, &g_april, &g_may, &g_june, &g_july, &g_august, &g_september, &g_october, &g_november, &g_december };
    int m, i, k, j;
    for (m = 0; m < (int)(sizeof ALL / sizeof ALL[0]); m++) {
        const Month *M = ALL[m];
        fits(M->name, 10, "name"); fits(M->hint, 78, "hint"); fits(M->trap, 78, "trap"); fits(M->over, 40, "over"); fits(M->end, 420, "end"); fits(M->lost, 420, "lost");
        for (i = 0; i < 8; i++) fits(M->place[i], 24, "place");
        for (i = 0; i < 7; i++) { fits(M->opening[i], 78, "opening"); for (k = 0; k < 3; k++) fits(M->road[i][k], 78, "road"); }
        for (i = 0; i < 8; i++) {
            const Riddle *r = &M->riddle[i]; const Boss *b = &M->boss[i], *o = &g_october.boss[i];
            fits(r->ask, 78, "riddle"); assert(r->right >= 0 && r->right < 3); for (k = 0; k < 3; k++) fits(r->a[k], 34, "answer");
            fits(b->name, 24, "boss"); fits(b->title, 50, "title"); fits(b->hello, 74, "hello"); fits(b->beaten, 78, "beaten"); fits(b->wins, 78, "wins");
            for (k = 0; k < 4; k++) fits(b->taunt[k], 74, "taunt");
            /* every month is as hard as every other: the scores share a board */
            assert(b->hp == o->hp);
            { int has[MOVES] = { 0 }; for (k = 0; k < TELLS; k++) { fits(b->tell[k].tell, 72, "tell"); has[b->tell[k].move]++; for (j = 0; j < TELLS; j++) if (o->tell[j].move == b->tell[k].move && o->tell[j].power == b->tell[k].power) break; if (j == TELLS) { int d = 99; for (j = 0; j < TELLS; j++) if (o->tell[j].power - b->tell[k].power < d && o->tell[j].power >= b->tell[k].power) d = o->tell[j].power - b->tell[k].power; if (d > 3) { printf("%s: tell %d hits differently\n", b->name, k); bad++; } } } for (k = 0; k < MOVES; k++) assert(has[k]); }
            for (k = 0; k < 8; k++) assert(b->habit[k] < TELLS);
        }
    }
    assert(month_of(0) == &g_january && month_of(9) == &g_october && month_of(11) == &g_december && month_for(20261231) == 11 && month_for(20270701) == 6 && month_for(20270115) == 0 && month_for(20261031) == 9 && month_for(0) == 9 && month_of(-1) && month_of(12) == &g_january);
    for (i = 0; i < 12; i++) assert(month_of(i));
    fflush(stdout); assert(!bad); puts("PASS months"); return 0;
}
