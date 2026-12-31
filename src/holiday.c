/* PUMPKO -- nights that aren't like the others.  See holiday.h. */
#include "holiday.h"
#include <stdlib.h>
#include <time.h>
const Holiday g_holiday[NIGHTS] = {
    { 0 },
    { "HALLOWEEN", "Tonight he doesn't need an invitation.", "Twice the candy in every chest. He's back twice as soon.",
      { "\"It's MY birthday. Come closer and blow out the candle.\"", "\"They dress up as us, one night a year. I dress up as THEM.\"", "\"Trick. It was always going to be trick.\"" },
      { "The last house on the street. The porch light goes off as you walk up.", "Something small in a sheet holds up its bag. The sheet has no feet.", "\"Trick or treat,\" say the pumpkins, one by one, all the way down the street." } },
    { "FRIDAY THE 13TH", "He found something to wear. He doesn't run. He never runs.", "He hunts twice as long. Shake him off and you get your nerve back.",
      { "He doesn't say anything tonight. He just tilts his head.", "Something is dragging its feet upstairs. You don't have an upstairs.", "The phone line's dead. The car won't start. You know this one." },
      { "Camp Harvest Moon. Closed since the summer of 1958.", "Eight bunks, eight names in the wood. The ninth is fresh, and it's yours.", "A twig snaps. Then, closer, nothing at all snaps, and that's worse." } },
    { "KRAMPUS NIGHT", "Pumpko stayed home. He's afraid of who's out tonight.", "The Krampus is faster, and he takes your candy when he takes you.",
      { "Chains. On the roof. Going around the chimney.", "\"I have a list as well. It is shorter. You are on it.\"", "\"Into the basket. Head first. They fit better.\"" },
      { "December fifth. Hoof prints in the snow. Two hooves, not four.", "The children on this street were very good this year. The ones that are left.", "A bell, a chain, and somebody very big wiping his feet at your door." } },
    { "CHRISTMAS EVE", "Something came down the chimney. In pieces.", "Presents everywhere. Some of them are hungry.",
      { "\"I ate the cookies. Then I ate who baked them.\"", "\"You'd better watch out. No, really. Behind you.\"", "\"It's a head. Don't tell me you've got one already.\"" },
      { "The stockings are hung by the chimney. They're full, and they drip.", "There's a present with your name on it. The paper is breathing.", "\"Ho,\" says the chimney. It waits for a while. \"Ho.\"" } },
    { "NEW YEAR'S EVE", "Ten. Nine. Eight. Who's counting? You live alone.", "The lantern burns twice as fast. Every kill puts a little life back in you.",
      { "\"Any last words? For the year, I mean. For the year.\"", "\"My resolution? More fresh meat, less sugar.\"", "\"Should old acquaintance be forgot? I kept them. In jars.\"" },
      { "Eleven fifty-nine. It's been eleven fifty-nine for quite a while now.", "Down in the street they're counting backwards. They're long past zero.", "At midnight you kiss whoever is next to you. Somebody is next to you." } },
    { "VALENTINE'S DAY", "He brought you a heart. It's still going.", "Everything out there loves you, and comes running. Their hearts heal you.",
      { "\"I'd give you my heart. I've got a drawer full.\"", "\"Roses are red. So is the floor.\"", "\"Be mine. That isn't a question.\"" },
      { "A card under the door. \"I watch you sleep.\" Eleven different hands signed it.", "The box of chocolates is warm. One of them blinks.", "\"I just want to hold you,\" says the dark. \"I've got so many arms for it.\"" } },
    { "APRIL FOOLS'", "Nothing is wrong tonight. Everything is fine. Ha. Ha.", "Some of the candy isn't candy. The chests feel guilty, and give more.",
      { "\"Knock knock. No, don't get up. I'm in already.\"", "\"Pull my finger. Go on. It comes off.\"", "\"Your shoe's untied. Your door's unlocked. One of those was a joke.\"" },
      { "Somebody short-sheeted the graves.", "A clown stands under the street light. It flickers. Two clowns.", "\"Got your nose,\" he says. You laugh. You reach up. You stop laughing." } },
    { "WALPURGIS NIGHT", "The last of April. The witches fly, and brought friends.", "Twice as many little ones, and they all carry candy.",
      { "\"The girls are in town. They asked what you taste like.\"", "\"Don't look up. They hate that.\"", "\"Round and round the fire we go. You're the fire.\"" },
      { "Bonfires on every hill. Seven of them. There are six hills.", "Brooms lean against your house. Eleven of them. They're warm.", "Up on the roof they've started to sing, and it's your name." } } };
int holiday_on(long day)
{
    int y = (int)(day / 10000), m = (int)(day / 100 % 100), d = (int)(day % 100), k;
    static const int T[12] = { 0, 3, 2, 5, 0, 3, 5, 1, 4, 6, 2, 4 };
    if (m < 1 || m > 12) return NIGHT_NONE;
    if (m == 10 && d == 31) return NIGHT_HALLOWEEN;
    if (m == 12 && d == 5) return NIGHT_KRAMPUS;
    if (m == 12 && d == 24) return NIGHT_CHRISTMAS;
    if (m == 12 && d == 31) return NIGHT_NEWYEAR;
    if (m == 2 && d == 14) return NIGHT_VALENTINE;
    if (m == 4 && d == 1) return NIGHT_APRIL;
    if (m == 4 && d == 30) return NIGHT_WALPURGIS;
    k = y - (m < 3);
    return d == 13 && (k + k / 4 - k / 100 + k / 400 + T[m - 1] + d) % 7 == 5 ? NIGHT_FRIDAY : NIGHT_NONE;
}
long holiday_night(void)
{
    time_t t = time(NULL) - 6 * 3600;
    struct tm *l;
#if defined(PK_DEV) || defined(PK_DATE)          /* PK_DATE: only the date, to play another month early */
    { const char *e = getenv("PUMPKO_DAY"); if (e) return atol(e); }
#endif
    l = localtime(&t);
    return l ? (l->tm_year + 1900) * 10000L + (l->tm_mon + 1) * 100 + l->tm_mday : 0;
}
int holiday_tonight(void) { return holiday_on(holiday_night()); }
