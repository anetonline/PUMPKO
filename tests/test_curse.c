#include "../src/curse.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
int main(void)
{
    static const int DAYS[12] = { 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31 };
    const char *seen[400]; int n = 0, m, d, i, k, y;
    unsigned char mk[5]; Curse c;
    for (y = 2026; y < 2028; y++) for (m = 0; m < 12; m++) for (d = 1; d <= DAYS[m] && n < curse_words(); d++) {      /* over a new year, too */
        const char *w = curse_word(y * 10000L + (m + 1) * 100 + d);
        assert(strlen(w) == 5); for (k = 0; k < 5; k++) assert(w[k] >= 'A' && w[k] <= 'Z');
        for (i = 0; i < n; i++) assert(strcmp(seen[i], w));                     /* none comes back before all have been */
        seen[n++] = w;
    }
    assert(n == curse_words());
    assert(strcmp(curse_word(20261231), curse_word(20270101)) && strcmp(curse_word(20280228), curse_word(20280229)) && strcmp(curse_word(20280229), curse_word(20280301)));
    curse_mark("CREEP", "EERIE", mk); assert(mk[0] == LET_ELSEWHERE && mk[1] == LET_ELSEWHERE && mk[2] == LET_ELSEWHERE && mk[3] == LET_NO && mk[4] == LET_NO);
    curse_mark("GHOST", "GHOST", mk); for (i = 0; i < 5; i++) assert(mk[i] == LET_HERE);
    memset(&c, 0, sizeof c); c.day = 20261031;
    assert(!curse_guess(&c, "ABC") && !curse_guess(&c, "AB1DE") && curse_guess(&c, "QQQQQ") && !curse_guess(&c, "QQQQQ") && curse_score(&c) < 60);
    assert(curse_guess(&c, curse_word(c.day)) && c.over == 1 && curse_score(&c) >= 1500 && !curse_guess(&c, "ZZZZZ"));
    memset(&c, 0, sizeof c); c.day = 20261031;
    for (i = 0; i < 6; i++) { char g[6] = "QQQQA"; g[4] = (char)('A' + i); assert(curse_guess(&c, g)); }
    assert(c.over == -1 && curse_score(&c) < 350);                                /* never as good as breaking it */
    printf("%d words\nPASS curse\n", curse_words()); return 0;
}
