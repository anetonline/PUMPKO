/* PUMPKO -- a month: its places, its bosses, its story.  One month_MM.c each;
 * the pictures are in art/pumpko-MM.art (tools/january.py and so on). */
#ifndef PK_MONTHS_H
#define PK_MONTHS_H
#include "fight.h"
#include "term.h"
typedef struct { const char *ask, *a[3]; int right; } Riddle;
typedef struct {
    unsigned char ink; struct { unsigned char r, g, b; } bar;      /* the color of his words, and of what's lit in the menus */
    const char *name, *hint, *place[8], *opening[7], *road[7][3];
    const char *trap, *over, *end, *lost;          /* what a trap does; the last page's title and text; and if you don't get there */
    Riddle riddle[8];
    Boss boss[8];
} Month;
extern const Month g_january, g_february, g_march, g_april, g_may, g_june, g_july, g_august, g_september, g_october, g_november, g_december;
const Month *month_of(int m);                       /* 0 January - 11 December; one that isn't made yet: the last before it that is */
const Month *month_now(void);                       /* the one that's on the screen */
void month_show(int m);
int month_for(long day);                            /* yyyymmdd: the month that's played then, always one that's there */
#endif
