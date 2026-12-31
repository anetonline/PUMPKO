#ifndef ANET_SCORES_H
#define ANET_SCORES_H
int anet_scores_config(const char*);
int anet_scores_enabled(void);
void anet_scores_start(void);
void anet_scores_stop(void);
typedef struct {char player[80],bbs[80];long score;} AnetScore;
enum {BOARD_STORY,BOARD_NIGHT,BOARD_HUNT,BOARD_CURSE,TODAY_NIGHT,TODAY_HUNT,TODAY_CURSE,CLASSIC_STORY,CLASSIC_DAILY};
void anet_scores_record(int game,const char*handle,long score,long day); /* BOARD_*; day 0: best ever; yyyymmdd: that day's */
int anet_scores_board(int board,AnetScore*row,int max,int*online);
#endif
