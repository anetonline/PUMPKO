/* PUMPKO -- pages, the bottom line, waiting for a key. */
#ifndef PK_UI_H
#define PK_UI_H
#include "term.h"
#define MENU_IDLE_MS (5 * 60 * 1000)
extern void (*ui_meanwhile)(void);              /* called while a page waits */
extern int ui_hovers;                           /* wait_key() hands on KEY_HOVER */
int  wait_key(int ms);                          /* a click on something is its key; KEY_NONE: time's up */
void mouse(int mode);
void page(const char *title);
void footer(const char *text);                  /* "~Enter goes on   ~Q back" */
void no_footer(void);
void lit_word(int x, int y, const char *t, int len, unsigned keys, int on);
void bar(int x, int y, int w, int v, int max, int color);
int  menu(int x, int y, int w, const char *const *item, int n, int sel, int step);      /* arrows, number, mouse: its number; -1 for Q */
int  wrap(int x, int y, int w, const char *text, uint8_t attr);     /* how many rows it took */
#endif
