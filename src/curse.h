/* PUMPKO -- the Daily Curse: the dead have a word, five letters, and you have
 * six candles.  Rules alone.  The same word for everybody, every UTC day. */
#ifndef PK_CURSE_H
#define PK_CURSE_H
#include <stdint.h>
#define CANDLES 6
enum { LET_UNKNOWN, LET_NO, LET_ELSEWHERE, LET_HERE };
typedef struct { int32_t day, n, over; char guess[CANDLES][6]; } Curse;       /* over: 1 broken, -1 the candles are out */
const char *curse_word(long day);                              /* yyyymmdd */
int  curse_words(void);                                        /* how many days until one comes back */
void curse_mark(const char *word, const char *guess, unsigned char mark[5]);
int  curse_guess(Curse *c, const char *five);                  /* 0: not five letters, or asked before */
long curse_score(const Curse *c);
#endif
