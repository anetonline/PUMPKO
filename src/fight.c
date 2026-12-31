/* PUMPKO -- boss fights.  See fight.h. */
#include "fight.h"
#include "world.h"
#include "months.h"
#include <string.h>
static const uint8_t ANSWER[MOVES] = { ACT_DODGE, ACT_CARVE, ACT_WARD, ACT_THROW, ACT_CARVE };
const Boss *boss_of(int month, int stage) { return &month_of(month)->boss[stage & 7]; }
static int roll(Fight *f, int n) { return (int)((pk_rand(&f->rng) >> 4) % (uint32_t)n); }
static void next_tell(Fight *f)
{
    const Boss *b = boss_of(f->month, f->boss);
    /* mostly its habits, which can be learned; sometimes anything */
    f->tell = roll(f, 100) < 65 ? b->habit[f->turn % 8] : roll(f, TELLS);
}
void fight_start(Fight *f, int month, int stage, const Fighter *me, uint32_t seed, int hard)
{
    const Boss *b = boss_of(month, stage);
    memset(f, 0, sizeof *f);
    f->rng = seed ? seed : 1; f->month = month; f->boss = stage; f->cls = me->cls;
    f->hp = me->hp; f->hp_max = me->hp_max; f->candy = me->candy; f->tonics = me->tonics; f->blade = me->blade; f->armor = me->armor;
    f->stamina = me->cls == SCOUT ? 6 : 5;
    f->foe = f->foe_max = b->hp * (hard ? 21 : 17) / 10;
    next_tell(f);
}
int fight_can(const Fight *f, int act)
{
    if (f->over) return 0;
    switch (act) {
    case ACT_CARVE: return f->stamina >= 1;
    case ACT_DODGE: return f->stamina >= 1;
    case ACT_THROW: return f->candy >= 2;
    case ACT_TONIC: return f->tonics > 0 && f->hp < f->hp_max;
    case ACT_WARD: case ACT_BREATHE: return 1;
    }
    return 0;
}
int fight_turn(Fight *f, int act)
{
    const Boss *b = boss_of(f->month, f->boss);
    const Tell *t = &b->tell[f->tell];
    int hit = 0, hurt = 0, move = t->move, good = act == ANSWER[move], most = f->cls == SCOUT ? 6 : 5, was = f->foe;
    if (!fight_can(f, act)) return 0;
    f->act = act; f->move = move; f->good = good; f->healed = f->took = f->dealt = 0;
    switch (act) {
    case ACT_CARVE: f->stamina--; hit = 7 + f->blade * 2 + roll(f, 5) + (f->cls == CARVER ? 3 : 0); if (move == MV_REST) hit += hit / 2; break;
    case ACT_THROW: f->candy -= 2; hit = 6 + roll(f, 5) + (f->cls == ALCHEMIST ? 6 : 0); break;
    case ACT_DODGE: f->stamina--; break;
    case ACT_WARD: hit = good ? 9 + roll(f, 4) + (f->cls == MEDIUM_ ? 7 : 0) : 0; break;
    case ACT_TONIC: f->tonics--; f->healed = f->hp_max - f->hp < 35 ? f->hp_max - f->hp : 35; f->hp += f->healed; break;
    case ACT_BREATHE: f->stamina += 3; break;
    }
    if (hit && f->open) { hit *= 2; f->open = 0; }
    /* what it does to you */
    if (move != MV_REST && !(move == MV_FEAST)) {
        hurt = t->power * 5 / 4 + roll(f, 5) + (f->rage ? 4 : 0);
        if (good) hurt = 0;
        else if (act == ACT_DODGE) hurt = hurt * 2 / 3;                 /* the wrong way, but moving */
        else if (act == ACT_WARD) hurt = hurt * (f->cls == WARDEN ? 1 : 2) / (f->cls == WARDEN ? 2 : 3);
        if (hurt) { hurt -= f->armor * 2; if (hurt < 2) hurt = 2; }
    }
    if (move == MV_FEAST && !good) { int h = t->power * 3 / 2; if (h > f->foe_max - f->foe) h = f->foe_max - f->foe; f->foe += h; hurt = 4; }
    if (good) { f->combo++; if (move == MV_SMASH) f->open = 1; if (move == MV_GRAB) hit += 6; if (move == MV_FEAST) hit += 5; if (f->paid < 16) { f->paid++; f->score += 20 + (f->combo > 5 ? 5 : f->combo) * 10; } if (f->stamina < most) f->stamina++; }
    else if (move != MV_REST) f->combo = 0;
    if (f->stamina > most) f->stamina = most;
    f->foe -= hit; f->dealt = hit;
    if (f->foe <= 0) { f->dealt = hit + f->foe; f->foe = 0; f->over = 1; f->score += 250 + f->boss * 100 + (f->hp > 0 ? f->hp * 2 : 0) + (f->turn < 12 ? (12 - f->turn) * 15 : 0); (void)was; return 1; }
    f->hp -= hurt; f->took = hurt;
    if (f->hp <= 0) { f->hp = 0; f->over = -1; return 1; }
    if (!f->rage && f->foe * 2 < f->foe_max) f->rage = 1;
    if (++f->turn >= 60) { f->over = -1; f->hp = 0; return 1; }         /* dawn never comes for the slow */
    next_tell(f);
    return 1;
}
