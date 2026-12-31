/* PUMPKO -- who is playing, the sysop's settings and this BBS's scores.
 *
 * 1.x and 2.0 files stay what they were: data/profile-<id>.tsv (name, m/f,
 * class) is read and written in the same form, data/story.tsv and daily.tsv
 * are only read, for the Classic page.  3.0's own scores: data/scores3.tsv. */
#ifndef PK_PLAYERS_H
#define PK_PLAYERS_H
#define HANDLE_MAX 120
#define HALL 10
typedef struct { char id[80], file[64], handle[HANDLE_MAX + 1]; int gender, cls, known; } Me;
typedef struct { long score; char name[32], what[24]; } Hall;
extern Me g_me;
extern char g_bbs[64];
void cfg_load(void);
int  cfg_setup(void);                                /* asks the sysop; 0 if it's saved */
int  me_load(const char *caller_id);                       /* 0: the drop file names nobody */
int  me_save(void);
int  name_taken(const char *handle);                /* by another player here; colors and capitals don't make it a new one */
long utc_today(void);                                      /* yyyymmdd */
int  hall_record(int board, long score, const char *what, long day);      /* its place, 1-HALL, or 0; day 0: best ever */
int  hall_load(int board, long day, Hall *h, int max);     /* each player's best */
enum { DAILY_FREE, DAILY_BEGUN, DAILY_DONE };
enum { ONE_NIGHT, ONE_CURSE };                             /* the dailies with one try a day */
int  daily_state(int which, long day, long *score);
int  daily_begin(int which, long day);                     /* 1: today's try is yours; 0: used already, on another node perhaps */
void daily_done(int which, long day, long score);
int  hall_classic(int daily, Hall *h, int max);
int  pipe_len(const char *s);                              /* |00-|15 colors don't count */
int  pipe_put(int x, int y, const char *s, int bg);        /* on the screen; how wide it was */
void pipe_plain(char *out, unsigned n, const char *s);
#endif
