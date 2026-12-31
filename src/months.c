/* PUMPKO -- which month it is.  See months.h. */
#include "months.h"
static const Month *const MONTH[12] = { &g_january, &g_february, &g_march, &g_april, &g_may, &g_june, &g_july, &g_august, &g_september, &g_october, &g_november, &g_december };
static int there(int m) { m = ((m % 12) + 12) % 12; while (!MONTH[m]) m = (m + 11) % 12; return m; }
const Month *month_of(int m) { return MONTH[there(m)]; }
int month_for(long day) { int m = (int)(day / 100 % 100); return there(m >= 1 && m <= 12 ? m - 1 : 9); }
static const Month *s_now;
const Month *month_now(void) { return s_now ? s_now : month_of(9); }
void month_show(int m) { s_now = month_of(m); }
