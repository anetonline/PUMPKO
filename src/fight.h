/* PUMPKO -- boss fights.  Rules alone.
 *
 * Bosses give away what they're about to do (`tell`); each kind of attack has
 * its right answer, so a fight is read, not mashed.  Everything comes from the
 * seed: the same moves meet the same luck, on every BBS. */
#ifndef PK_FIGHT_H
#define PK_FIGHT_H
#include <stdint.h>
/*   what's coming        the right answer
 *   SMASH  a big swing   DODGE it; it stumbles and your next blow lands double
 *   GRAB   to hold you   CARVE the arm: no harm done, extra damage
 *   HEX    a curse       WARD it with the lantern: it goes back where it came from
 *   FEAST  it heals      THROW candy into its mouth: it chokes, no healing
 *   REST   catching its breath: hit it with all you have */
enum { MV_SMASH, MV_GRAB, MV_HEX, MV_FEAST, MV_REST, MOVES };
enum { ACT_CARVE, ACT_THROW, ACT_DODGE, ACT_WARD, ACT_TONIC, ACT_BREATHE, ACTS };
typedef struct { const char *tell; uint8_t move, power; } Tell;
#define TELLS 6
typedef struct { const char *name, *title, *hello, *taunt[4], *beaten, *wins; Tell tell[TELLS]; int hp; uint8_t habit[8]; } Boss;     /* habit: the order it favors, tell numbers */
const Boss *boss_of(int month, int stage);
typedef struct {
    uint32_t rng;
    int32_t month, boss, cls, turn, tell, rage;     /* rage: under half health, once */
    int32_t foe, foe_max, hp, hp_max, stamina, candy, tonics, blade, armor, open, combo, score;    /* open: the next blow counts double */
    /* the last turn, for telling it */
    int32_t act, move, good, dealt, took, healed, paid, over;     /* paid: right answers that earned points; over: 1 won, -1 lost */
} Fight;
typedef struct { int hp, hp_max, candy, tonics, blade, armor, cls; } Fighter;
void fight_start(Fight *f, int month, int stage, const Fighter *me, uint32_t seed, int hard);
int  fight_can(const Fight *f, int act);
int  fight_turn(Fight *f, int act);                 /* 0: can't do that now */
#endif
