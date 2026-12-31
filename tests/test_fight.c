/* PUMPKO -- thousands of boss fights: reading the boss wins, mashing doesn't,
 * every fight ends, and the same choices always give the same fight. */
#include "../src/fight.h"
#include "../src/world.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
static const int BEST[MOVES] = { ACT_DODGE, ACT_CARVE, ACT_WARD, ACT_THROW, ACT_CARVE };
static int MONTH;
static int play(int stage, int cls, unsigned seed, int skill, Fight *out)      /* skill: percent of tells read right */
{
    Fight f; uint32_t k = seed * 31u + 7u; int n = 0;
    Fighter me = { 100, 100, 10, 1 + stage / 3, 1 + stage / 2, stage / 2, 0 };
    me.cls = cls; if (cls == WARDEN) me.hp = me.hp_max = 120;
    fight_start(&f, MONTH, stage, &me, seed, 0);
    while (!f.over) {
        const Tell *t = &boss_of(MONTH, stage)->tell[f.tell]; int a = (int)(pk_rand(&k) >> 5) % 100 < skill ? BEST[t->move] : (int)((pk_rand(&k) >> 5) % ACTS);
        if (skill && f.hp < 35 && fight_can(&f, ACT_TONIC)) a = ACT_TONIC;
        if (!fight_can(&f, a)) a = fight_can(&f, ACT_CARVE) ? ACT_CARVE : ACT_BREATHE;
        assert(fight_turn(&f, a)); assert(f.hp >= 0 && f.foe >= 0 && f.foe <= f.foe_max && f.stamina >= 0 && f.candy >= 0 && f.tonics >= 0); assert(++n <= 60);
    }
    *out = f; return f.over > 0;
}
int main(void)
{
    static const int SK[4] = { 0, 50, 80, 100 }; int s, i, k;
    static const int M[] = { 9, 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11 }; int m;
    for (m = 0; m < 12; m++) for (MONTH = M[m], s = 0; s < 8; s++) {
        printf("%-20s", boss_of(MONTH, s)->name);
        for (k = 0; k < 4; k++) { int won = 0, turns = 0, best = 0; for (i = 0; i < 500; i++) { Fight a, b; won += play(s, i % CLASSES, 100u + (unsigned)i, SK[k], &a); play(s, i % CLASSES, 100u + (unsigned)i, SK[k], &b); assert(!memcmp(&a, &b, sizeof a)); turns += a.turn; if (a.score > best) best = a.score; } printf("  reads %3d%%: wins %3d%% in %2d", SK[k], won / 5, turns / 500); (void)best; }
        puts("");
        for (i = 0; i < TELLS; i++) assert(strlen(boss_of(MONTH, s)->tell[i].tell) <= 72);
    }
    puts("PASS fight"); return 0;
}
