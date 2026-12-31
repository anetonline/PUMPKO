/* PUMPKO -- the Daily Curse.  See curse.h. */
#include "curse.h"
#include <string.h>
/* a prime number of them, so any step goes through them all (tests/test_curse.c) */
static const char *const WORD[] = {
    "GHOST","GRAVE","SKULL","WITCH","BLOOD","BONES","CRYPT","DEMON","DEVIL","FANGS","GHOUL","HAUNT","NIGHT","ABYSS","SPOOK","TOMBS","VAULT","BLACK","CANDY","CHILL",
    "CLOAK","CROWS","CURSE","DEATH","DREAD","EERIE","FLAME","FLESH","FROST","GLOOM","GOURD","GRUNT","HOUND","KNIFE","MANGY","MASKS","MOANS","MUMMY","NOOSE","OMENS",
    "PANIC","PYRES","QUAKE","RAVEN","RIPER","SCARE","SCARY","SHADE","SHOCK","SLIME","SNAKE","SPELL","SPINE","STAKE","STALK","STING","STORM","SWAMP","TALON","TEETH",
    "THORN","TOXIC","TREAT","TRICK","TROLL","VENOM","VIPER","WAILS","WEEDS","WIDOW","WRATH","WORMS","WOUND","WAXEN","CAIRN","BATTY","BEAST","BLADE","BLEAK","BROOM",
    "BURNT","CLAWS","COVEN","CREEP","CRONE","CRUEL","DECAY","DIRGE","DWELL","EVILS","FETID","FIEND","FREAK","GNARL","GRIMY","GRUEL","HATCH","HAZEL","HEARS","HEXED",
    "HOWLS","LURKS","MARSH","MOLDY","MOURN","MURKY","OGRES","PRANK","PROWL","RATTY","RISEN","ROAST","SATYR","SCALP","SERUM","SHACK","SHRUB","SINEW","SMOKE","SNARL",
    "SPAWN","SPIKE","STEEP","TAROT","VEINS","WAKEN","YELLS" };
#define WORDS ((int)(sizeof WORD / sizeof WORD[0]))
int curse_words(void) { return WORDS; }
static long day_number(long d)                                 /* days since some March 1, for stepping one at a time */
{
    long y = d / 10000, m = d / 100 % 100, k = d % 100;
    if (m < 3) { m += 12; y--; }
    return 365 * y + y / 4 - y / 100 + y / 400 + (153 * m - 457) / 5 + k;
}
const char *curse_word(long day) { return WORD[(day_number(day) * 53 + 11) % WORDS]; }
void curse_mark(const char *w, const char *g, unsigned char mark[5])
{
    int left[26] = { 0 }, i;
    for (i = 0; i < 5; i++) if (w[i] == g[i]) mark[i] = LET_HERE; else { mark[i] = LET_NO; left[w[i] - 'A']++; }
    for (i = 0; i < 5; i++) if (mark[i] == LET_NO && left[g[i] - 'A'] > 0) { left[g[i] - 'A']--; mark[i] = LET_ELSEWHERE; }
}
int curse_guess(Curse *c, const char *s)
{
    int i;
    if (c->over || c->n >= CANDLES || strlen(s) != 5) return 0;
    for (i = 0; i < 5; i++) if (s[i] < 'A' || s[i] > 'Z') return 0;
    for (i = 0; i < c->n; i++) if (!strcmp(c->guess[i], s)) return 0;
    strcpy(c->guess[c->n++], s);
    if (!strcmp(s, curse_word(c->day))) c->over = 1; else if (c->n == CANDLES) c->over = -1;
    return 1;
}
long curse_score(const Curse *c)
{
    static const int BROKEN[CANDLES] = { 2000, 1500, 1100, 800, 550, 350 };
    long s = 0;
    int i, k;
    unsigned char m[5];
    for (i = 0; i < c->n; i++) {
        if (c->over > 0 && i == c->n - 1) { s += BROKEN[i]; break; }
        curse_mark(curse_word(c->day), c->guess[i], m);
        for (k = 0; k < 5; k++) s += m[k] == LET_HERE ? 10 : m[k] == LET_ELSEWHERE ? 4 : 0;
    }
    return s;
}
