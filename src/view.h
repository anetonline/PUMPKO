/* PUMPKO -- the dark, as the lantern shows it. */
#ifndef PK_VIEW_H
#define PK_VIEW_H
#include "world.h"
extern const char *view_place;                  /* what the bottom line calls it; NULL: the stage's name */
extern int view_look;                           /* the place it looks like, 0-7; -1: the stage's own */
void view_open(int month, int stage);                           /* again after anything else was on the screen */
void view_draw(const World *w, int flash, const char *say, uint8_t say_attr);     /* flash: everything is lit */
#endif
