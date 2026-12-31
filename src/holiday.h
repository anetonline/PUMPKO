/* PUMPKO -- nights that aren't like the others.  The rules are in world.c
 * (World.night), what he wears in tools/october_art.py. */
#ifndef PK_HOLIDAY_H
#define PK_HOLIDAY_H
enum { NIGHT_NONE, NIGHT_HALLOWEEN, NIGHT_FRIDAY, NIGHT_KRAMPUS, NIGHT_CHRISTMAS, NIGHT_NEWYEAR, NIGHT_VALENTINE, NIGHT_APRIL, NIGHT_WALPURGIS, NIGHTS };
typedef struct { const char *name, *hello, *rule, *taunt[3], *open[3]; } Holiday;
extern const Holiday g_holiday[NIGHTS];
int  holiday_on(long day);           /* yyyymmdd */
long holiday_night(void);            /* the BBS's own date; a night lasts until six in the morning */
int  holiday_tonight(void);
#endif
