/* PUMPKO -- the campaign: walking, riddles, the trunk and the bosses. */
#ifndef PK_STORY_H
#define PK_STORY_H
#include <stdint.h>
#define STAGES_READY 8                          /* the test build ends after this many */
int  story_saved(long *score);      /* a night put aside */
void story_play(int resume);
void night_play(void);                          /* the Daily Nightmare: one try, or what's left of it */
void hunt_play(void);                           /* the Daily Hunt */
int  night_waiting(void);                       /* today's nightmare: 1 can be taken up, 2 in a minute, 0 it's lost */
void daily_next(char *out, unsigned n);         /* "5h 12m", until midnight UTC */
uint32_t daily_seed(long day, unsigned salt);
int  lobby_picture(int night);
void scare(void);                               /* he gets you */
void pause_ms(int ms);
void story_hang_up(void);                       /* the line dropped: keep it */
#endif
