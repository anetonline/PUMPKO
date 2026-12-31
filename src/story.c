/* PUMPKO -- the campaign.  See story.h. */
#include "story.h"
#include "holiday.h"
#include "months.h"
#define M month_of(N.w.month)
#include "world.h"
#include "fight.h"
#include "view.h"
#include "stage.h"
#include "ui.h"
#include "hot.h"
#include "snd.h"
#include "caps.h"
#include "saves.h"
#include "prefs.h"
#include "players.h"
#include "scores.h"
#include <stdio.h>
#include <string.h>
#include <time.h>
enum { STORY, NIGHTMARE, HUNT };                 /* a save's slot, too; the Curse has 2 (daily.c), a hunt isn't saved */
#define PLAY_IDLE_MS (5 * 60 * 1000)
/* all of a night, no pointers in it: what a save is */
typedef struct { World w; Fight f; int32_t fighting; uint32_t seed; int32_t mode, day; } Night;
static Night N;
static int s_live;                              /* a night is under way and not yet put away */

static void keep(int backup) { if (s_live && N.mode != HUNT) save_put(N.mode, 0, N.w.score, &N, sizeof N, backup); }
static void now_and_then(void)
{
    static uint64_t last;
    if (!s_live || term_now() - last < 10000) return;
    last = term_now(); keep(1);
}
/* It's over: the score goes where it belongs, once.  Its place on this BBS. */
static int settle(void)
{
    char what[24];
    int board = N.mode == HUNT ? BOARD_HUNT : N.mode == NIGHTMARE ? BOARD_NIGHT : BOARD_STORY, place;
    long score = N.w.score;
    if (!s_live) return 0;
    s_live = 0;
    if (N.mode != HUNT) save_forget(N.mode);
    if (N.mode == HUNT) snprintf(what, sizeof what, "wave %d", (int)N.w.wave); else if (N.mode == NIGHTMARE) snprintf(what, sizeof what, "%s", N.f.over > 0 ? "woke up" : "still asleep"); else snprintf(what, sizeof what, "stage %d", (int)N.w.stage + 1);
    if (N.mode == NIGHTMARE) daily_done(ONE_NIGHT, N.day, score);
    place = hall_record(board, score, what, N.day);
    if (score > 0) { anet_scores_record(board, g_me.handle, score, 0); if (N.day) anet_scores_record(board, g_me.handle, score, N.day); }
    return place;
}
void story_hang_up(void)
{
    if (!s_live) return;
    if (N.mode == HUNT) { settle(); return; }
    keep(0); save_forget(N.mode); s_live = 0;
}
int story_saved(long *score) { int d; return save_look(STORY, sizeof N, score, &d) == SAVE_GOOD; }

/* ------------------------------------------------------------------ */
/*  The riddle                                                         */
/* ------------------------------------------------------------------ */
static void riddle(void)
{
    int q = N.mode == NIGHTMARE ? (int)(daily_seed(N.day, 8) % 8) : N.w.stage & 7, out = -1, sel, i;
    snd_music(MUS_WALK); snd_sfx(SFX_WHISPER);
    for (;;) {
        const char *item[3]; char line[3][60];
        page(" THE SEAL SPEAKS ");
        scr_center(4, "The stone face opens one eye.", ATTR(LMAGENTA, BLACK));
        scr_center(7, M->riddle[q].ask, ATTR(WHITE, BLACK));
        for (i = 0; i < 3; i++) { snprintf(line[i], sizeof line[i], "%s%s", M->riddle[q].a[i], i == out ? "   (your clue says no)" : ""); item[i] = line[i]; }
        scr_center(17, "A wrong answer costs you some sanity. The face enjoys that.", ATTR(DGRAY, BLACK));
        if (out < 0 && N.w.clues > 0) { char b[80]; snprintf(b, sizeof b, " H   Use a clue (you have %d) ", (int)N.w.clues); scr_center(19, b, ATTR(YELLOW, BLACK)); hot_area(20, 19, 42, 1, 'H'); }
        footer("Up/Down and Enter, or the number   ~Q walk away");
        for (sel = 0; ; ) {                                  /* menu() doesn't know H: watch for it here */
            int k;
            for (i = 0; i < 3; i++) { uint8_t a = i == sel ? ATTR(WHITE, RED) : ATTR(i == out ? DGRAY : GRAY, BLACK); scr_fill(20, 10 + i * 2, 42, 1, ' ', a); scr_printf(22, 10 + i * 2, a, "%d   %s", i + 1, item[i]); hot_area(20, 10 + i * 2, 42, 1, '1' + i); }
            scr_flush(); k = wait_key(MENU_IDLE_MS);
            if (k == KEY_NONE || k == 'Q' || k == KEY_ESC) return;
            if (k == KEY_UP) { sel = (sel + 2) % 3; snd_sfx(SFX_SELECT); }
            else if (k == KEY_DOWN) { sel = (sel + 1) % 3; snd_sfx(SFX_SELECT); }
            else if (k == 'H' && out < 0 && N.w.clues > 0) { N.w.clues--; out = (M->riddle[q].right + 1 + (int)(N.w.rng >> 3) % 2) % 3; snd_sfx(SFX_WHISPER); break; }
            else if ((k >= '1' && k <= '3') || k == KEY_ENTER || k == ' ') {
                if (k >= '1' && k <= '3') sel = k - '1';
                i = sel == M->riddle[q].right;
                world_solved(&N.w, i); snd_sfx(i ? SFX_SEAL : SFX_WRONG);
                scr_fill(3, 17, 76, 4, ' ', ATTR(GRAY, BLACK));
                scr_center(18, i ? "The face cracks down the middle. There's a KEY in its mouth. It's warm." : "\"No,\" says the face, and bites.", i ? ATTR(LGREEN, BLACK) : ATTR(LRED, BLACK));
                footer("Any key goes on"); hot_area(1, 1, 80, 24, ' '); scr_flush(); wait_key(20000);
                return;
            }
        }
    }
}

/* ------------------------------------------------------------------ */
/*  Your car's trunk                                                   */
/* ------------------------------------------------------------------ */
static void trunk(void)
{
    static const struct { const char *name, *about; int cost; } G[] = {
        { "Lamp oil", "Fills the lantern.", 5 }, { "Hot cider", "+40 sanity, right now.", 7 }, { "Cider for the road", "A drink to take into a boss fight.", 8 }, { "Flare", "Blinds everything in the room. Even him.", 9 },
        { "Sharpen the blade", "Every cut goes deeper.", 15 }, { "Padded coat", "Everything hurts less.", 16 } };
    int sel = 0;
    char note[80] = "Your car. The trunk doesn't close any more. Something's been sleeping in it.";
    snd_sfx(SFX_CHEST);
    for (;;) {
        char t[6][74]; const char *item[6]; int i;
        page(" THE TRUNK ");
        scr_center(3, note, ATTR(YELLOW, BLACK));
        scr_printf(6, 5, ATTR(LMAGENTA, BLACK), "Candy %d", N.w.candy); scr_printf(20, 5, ATTR(LGREEN, BLACK), "Sanity %d/%d", N.w.hp, N.w.hp_max); scr_printf(38, 5, ATTR(YELLOW, BLACK), "Oil %d", N.w.oil); scr_printf(48, 5, ATTR(GRAY, BLACK), "Blade %d  Coat %d  Cider %d", N.w.blade, N.w.armor, N.w.tonics);
        for (i = 0; i < 6; i++) { snprintf(t[i], sizeof t[i], "%-20s %-42s %2d", G[i].name, G[i].about, G[i].cost); item[i] = t[i]; }
        scr_put(66, 7, "Candy", ATTR(DGRAY, BLACK));
        footer("Up/Down and Enter, or the number   ~Q back into the dark");
        if ((sel = menu(5, 8, 72, item, 6, sel, 2)) < 0) return;
        if (N.w.candy < G[sel].cost) { snprintf(note, sizeof note, "Not enough candy for that. There's more out there. In the dark."); snd_sfx(SFX_EMPTY); continue; }
        if ((sel == 4 && N.w.blade >= 6) || (sel == 5 && N.w.armor >= 4) || (sel == 0 && N.w.oil >= 100) || (sel == 1 && N.w.hp >= N.w.hp_max)) { snprintf(note, sizeof note, "You don't need that now."); snd_sfx(SFX_EMPTY); continue; }
        N.w.candy -= G[sel].cost;
        if (sel == 0) N.w.oil = 100; else if (sel == 1) { N.w.hp += 40; if (N.w.hp > N.w.hp_max) N.w.hp = N.w.hp_max; } else if (sel == 2) N.w.tonics++; else if (sel == 3) N.w.flares++; else if (sel == 4) N.w.blade++; else N.w.armor++;
        snprintf(note, sizeof note, "%s", sel == 1 ? "It burns all the way down. Good." : sel == 4 ? "The edge sings. Quietly. To you." : "Yours. Don't ask whose it was."); snd_sfx(sel == 1 ? SFX_GULP : SFX_GOT);
    }
}

/* ------------------------------------------------------------------ */
/*  The boss                                                           */
/* ------------------------------------------------------------------ */
void pause_ms(int ms) { uint64_t end = term_now() + (uint64_t)ms; while (term_online() && term_now() < end) { snd_poll(); term_key(20); } }
static void quake(int size, int id, int x, int y, int times)
{
    int i;
    for (i = 0; i < times && term_online(); i++) { st_jolt((i & 1 ? -size : size), (i & 2 ? size / 2 : 0), id, x, y); scr_flush(); pause_ms(60); }
    st_jolt(0, 0, -1, 0, 0); scr_flush();
}
#define TEXT_ROW 18
static void fight_text(const Boss *b, int sel, const char *l1, uint8_t a1, const char *l2, uint8_t a2)
{
    static const char *const ACT[ACTS] = { "Carve", "Throw candy", "Dodge", "Ward", "Cider", "Breathe" };
    static const char *const HINT[ACTS] = { "Cut it. Best when it grabs for you, or when it rests. (1 stamina)", "2 candy. If its mouth is open, it chokes.", "Get out of the way of something big; then hit it while it's open. (1 stamina)",
                                            "Hold up the lantern. Curses go back where they came from.", "+35 sanity, if you have any left.", "Catch your breath: +3 stamina." };
    int i, x = 3;
    hot_clear(); no_footer();
    scr_fill(1, TEXT_ROW, 80, 7, ' ', ATTR(GRAY, BLACK));
    scr_put(2, 18, b->name, ATTR(LRED, BLACK)); bar(24, 18, 20, N.f.foe, N.f.foe_max, N.f.rage ? LRED : RED); scr_printf(45, 18, ATTR(GRAY, BLACK), "%d", (int)N.f.foe);
    scr_put(50, 18, "You", ATTR(LGREEN, BLACK)); bar(54, 18, 20, N.f.hp, N.f.hp_max, N.f.hp * 4 < N.f.hp_max ? LRED : LGREEN); scr_printf(75, 18, ATTR(GRAY, BLACK), "%d", (int)N.f.hp);
    if (l1) scr_put(2, 19, l1, a1);
    if (l2) scr_put(2, 20, l2, a2);
    if (sel < 0) return;
    for (i = 0; i < ACTS; i++) {
        char t[24]; int n = snprintf(t, sizeof t, " %d %s ", i + 1, ACT[i]), ok = fight_can(&N.f, i);
        if (ok || i == sel) lit_word(x, 22, t, n, 2u, i == sel); else scr_put(x, 22, t, ATTR(DGRAY, BLACK));
        hot_area(x, 22, n, 1, '1' + i); x += n + 1;
    }
    scr_put(3, 23, HINT[sel], ATTR(DGRAY, BLACK));
    scr_put(2, 24, "Stamina", ATTR(GRAY, BLACK)); for (i = 0; i < 6; i++) scr_putc(10 + i * 2, 24, i < N.f.stamina ? 0xFE : 0xFA, ATTR(i < N.f.stamina ? LCYAN : DGRAY, BLACK));
    scr_printf(25, 24, ATTR(LMAGENTA, BLACK), "Candy %d", (int)N.f.candy); scr_printf(36, 24, ATTR(YELLOW, BLACK), "Cider %d", (int)N.f.tonics); if (N.f.open) scr_put(47, 24, "IT'S OPEN: hit it now!", ATTR(WHITE, RED)); hot(72, 24, "Q quit", 'Q', ATTR(GRAY, BLACK));
}
static void tell_turn(char *l, size_t n, const Boss *b)
{
    static const char *const GOOD[MOVES] = { "It hits the ground where you were. It's wide open.", "You cut the arm off at the wrist. It keeps crawling.", "The curse goes back where it came from.", "It bites down on hard candy, and chokes.", "You cut deep while it catches its breath." };
    static const char *const BAD[MOVES] = { "It connects. Something in you goes crunch.", "It has you, and it squeezes.", "The curse goes in through your ears.", "It eats, and closes its wounds.", "" };
    (void)b;
    if (N.f.over > 0) snprintf(l, n, "That did it. It comes apart.");
    else if (N.f.act == ACT_TONIC) snprintf(l, n, "You drink: +%d sanity. %s", (int)N.f.healed, N.f.took ? BAD[N.f.move] : "");
    else snprintf(l, n, "%s", N.f.good ? GOOD[N.f.move] : N.f.move == MV_REST ? "It watches you, breathing." : BAD[N.f.move]);
}
/* 1 won, 0 lost, -1 left or hung up */
/* the dream's is one of the first five: you go in with what the dream gives you */
static int boss_now(void) { return N.mode == NIGHTMARE ? (int)(daily_seed(N.day, 6) % 5) : N.w.stage; }
static int boss_fight(void)
{
    const Boss *b = boss_of(N.w.month, boss_now());
    int sel = 0, k, pic = boss_now() ? PIC_BOSS2 + boss_now() - 1 : PIC_BOSS1;
    char l1[90], l2[90];
    snd_music(MUS_NONE);
    st_still(pic, 17); mouse(MOUSE_CLICKS); snd_sfx(SFX_ROAR);
    if (!N.fighting) {
        Fighter me; memset(&me, 0, sizeof me);
        me.hp = N.w.hp; me.hp_max = N.w.hp_max; me.candy = N.w.candy; me.tonics = N.w.tonics; me.blade = N.w.blade; me.armor = N.w.armor; me.cls = N.w.cls;
        fight_start(&N.f, N.w.month, boss_now(), &me, N.mode == NIGHTMARE ? daily_seed(N.day, 77) : pk_rand(&N.w.rng), N.mode == NIGHTMARE); N.fighting = 1; keep(1);
    }
    snprintf(l1, sizeof l1, "\"%s\"", b->hello);
    fight_text(b, -1, l1, ATTR(LRED, BLACK), b->title, ATTR(DGRAY, BLACK)); scr_flush(); quake(8, -1, 0, 0, 6); pause_ms(1800);
    snd_music(MUS_BOSS);
    l2[0] = 0;
    while (!N.f.over) {
        const Tell *t = &b->tell[N.f.tell];
        snprintf(l1, sizeof l1, "%s", t->tell);
        fight_text(b, sel, l1, ATTR(YELLOW, BLACK), l2, ATTR(GRAY, BLACK)); scr_flush();
        k = wait_key(PLAY_IDLE_MS);
        if (!term_online() || k == KEY_NONE) return -1;
#ifdef PK_DEV
        if (k == '0') { N.f.foe = 1; continue; }
#endif
        if (k == KEY_LEFT || k == KEY_UP) { sel = (sel + ACTS - 1) % ACTS; snd_sfx(SFX_SELECT); continue; }
        if (k == KEY_RIGHT || k == KEY_DOWN) { sel = (sel + 1) % ACTS; snd_sfx(SFX_SELECT); continue; }
        if (k == 'Q' || k == KEY_ESC) {
            fight_text(b, -1, "Leave? It will be here when you come back.", ATTR(WHITE, BLACK), "Y yes, put the night aside     N no, fight on", ATTR(YELLOW, BLACK)); hot_area(2, 20, 28, 1, 'Y'); hot_area(32, 20, 15, 1, 'N'); term_pad_ask(1); scr_flush();
            do { k = wait_key(PLAY_IDLE_MS); } while (k != 'Y' && k != 'N' && k != KEY_ESC && k != KEY_NONE);
            term_pad_ask(0);
            if (k == 'Y' || k == KEY_NONE) return -1;
            continue;
        }
        if (k >= '1' && k < '1' + ACTS) sel = k - '1'; else if (k != KEY_ENTER && k != ' ') continue;
        if (!fight_turn(&N.f, sel)) { snd_sfx(SFX_EMPTY); snprintf(l2, sizeof l2, "%s", sel == ACT_THROW ? "Your pockets are empty." : sel == ACT_TONIC ? "No cider, or no need." : "Too tired. Breathe first."); continue; }
        keep(1);                                             /* every choice is final: pulling the plug doesn't take it back */
        tell_turn(l2, sizeof l2, b);
        { char h[90]; int n = 0; h[0] = 0; if (N.f.dealt) n = snprintf(h, sizeof h, "You hit it for %d. ", (int)N.f.dealt); if (N.f.took) n += snprintf(h + n, sizeof h - (size_t)n, "You lose %d. ", (int)N.f.took); if (N.f.good && N.f.combo > 1) snprintf(h + n, sizeof h - (size_t)n, "%d in a row!", (int)N.f.combo);
          fight_text(b, -1, l2, N.f.good ? ATTR(LGREEN, BLACK) : N.f.took ? ATTR(LRED, BLACK) : ATTR(GRAY, BLACK), h, ATTR(WHITE, BLACK)); scr_flush(); }
        if (N.f.dealt) { snd_sfx(N.f.act == ACT_WARD ? SFX_FLARE : SFX_HIT); quake(N.f.good ? 12 : 6, HD_BURST + (N.f.act == ACT_WARD ? 1 : N.f.act == ACT_THROW ? 2 : 0), 256, 70, N.f.good ? 6 : 4); }
        else snd_sfx(N.f.act == ACT_TONIC ? SFX_GULP : SFX_SWING);
        if (N.f.took && !N.f.over) { snd_sfx(SFX_HURT); quake(16, HD_CLAWS, 240, 80, 6); }
        else if (N.f.over < 0) { snd_sfx(SFX_DEAD); quake(20, HD_CLAWS, 240, 80, 10); }
        pause_ms(900);
        if (!N.f.over && N.f.turn % 4 == 0) { snprintf(l1, sizeof l1, "\"%s\"", b->taunt[N.f.turn / 4 % 4]); fight_text(b, -1, l1, ATTR(LRED, BLACK), NULL, 0); scr_flush(); snd_sfx(SFX_ROAR); pause_ms(1500); }
    }
    if (N.f.over > 0) { snd_music(MUS_NONE); snd_sfx(SFX_WIN); quake(24, HD_BURST, 256, 70, 12); }
    { char w[90]; snprintf(w, sizeof w, "%s", N.f.over > 0 ? "It's dead. Deader. +12 candy, and the way on is open." : "The night keeps what it takes."); fight_text(b, -1, N.f.over > 0 ? b->beaten : b->wins, N.f.over > 0 ? ATTR(LGREEN, BLACK) : ATTR(LRED, BLACK), w, ATTR(WHITE, BLACK)); }
    scr_flush(); pause_ms(700);
    hot_area(1, 1, 80, 24, ' '); scr_center(23, "Any key goes on", ATTR(DGRAY, BLACK)); scr_flush(); wait_key(30000);
    /* only now, with nothing left to wait for: a line dropped before this comes back to a fight that's over, not to a boss who pays again */
    N.fighting = 0; N.w.score += N.f.score; N.w.hp = N.f.hp; N.w.candy = N.f.candy + (N.f.over > 0 ? 12 : 0); N.w.tonics = N.f.tonics;
    return N.f.over > 0;
}

/* ------------------------------------------------------------------ */
/*  Walking                                                            */
/* ------------------------------------------------------------------ */
static const char *s_say; static uint8_t s_say_attr; static uint64_t s_say_until;
static void say(const char *t, uint8_t attr, int ms) { s_say = t; s_say_attr = attr; s_say_until = term_now() + (uint64_t)ms; }
void scare(void)
{
    static const char *const LINE[] = { "FOUND YOU.", "PEEKABOO.", "YOU SMELL LIKE MY BACK SEAT.", "HOLD STILL. I'M CARVING.", "WHY DID YOU PICK ME?" };
    static int turn;
    term_hold_stop();
    snd_sfx(SFX_SCREAM);
    st_still(N.w.night == NIGHT_KRAMPUS && s_live ? PIC_KRAMPUS : PIC_GRABBED, 22); scr_flush(); quake(16, -1, 0, 0, 10);
    scr_center(24, N.w.night == NIGHT_KRAMPUS && s_live ? "INTO THE BASKET." : LINE[turn++ % 5], ATTR(LRED, BLACK)); scr_flush(); pause_ms(1100); snd_at(SFX_LAUGH, 100); pause_ms(700);
}
static void sounds(const World *w)
{
    static const struct { uint32_t ev; int sfx; } S[] = { { EV_DEAD, SFX_DEAD }, { EV_FLARE, SFX_FLARE }, { EV_PUMPKO, SFX_LAUGH }, { EV_NEAR, SFX_HEART }, { EV_TRAP, SFX_TRAP }, { EV_HURT, SFX_HURT }, { EV_SECRET, SFX_SECRET }, { EV_CHEST, SFX_CHEST }, { EV_KILL, SFX_KILL },
        { EV_HIT, SFX_HIT }, { EV_LUNGE, SFX_LUNGE }, { EV_GOT, SFX_GOT }, { EV_HIDE, SFX_HIDE }, { EV_BITTEN, SFX_LUNGE }, { EV_ROOM, SFX_DOOR }, { EV_THROW, SFX_THROW }, { EV_EMPTY, SFX_EMPTY }, { EV_LOCKED, SFX_GATE }, { EV_DARK, SFX_WHISPER }, { EV_SWING, SFX_SWING } };
    static const char *const FOUND[] = { "Nothing. Just a smell.", "Candy! Only a little hair on it.", "Lamp oil.", "Cider. You feel a bit more like yourself.", "A flare. Save it for him.", "A key.", "A page from somebody's diary. The last page. (+1 clue)", "It had TEETH." };
    unsigned i;
    for (i = 0; i < sizeof S / sizeof S[0]; i++) if (w->ev & S[i].ev) { snd_sfx(S[i].sfx); break; }
    if (w->p.state == PK_NEAR && w->tick % 45 == 0) snd_sfx(SFX_HEART);
    if (w->p.state == PK_AWAY && w->tick % (TICKS * 19) == TICKS * 11) snd_at(w->tick / 7 % 2 ? SFX_CROW : SFX_WHISPER, 55);
    if (w->ev & EV_WAVE) { static char b[60]; snprintf(b, sizeof b, "Wave %d. The ground is moving.", (int)w->wave); say(b, ATTR(YELLOW, BLACK), 2500); snd_sfx(SFX_BELL); }
    if (w->ev & EV_NEAR) say("Something is breathing. It isn't you. HIDE, or RUN.", ATTR(LRED, BLACK), 4000);
    else if (w->ev & EV_PUMPKO) say(w->night == NIGHT_KRAMPUS ? "Hooves. Chains. RUN, hide, or throw a flare!" : w->night == NIGHT_FRIDAY ? "He just stands there. Then he doesn't. Hide, or run!" : "\"THERE you are.\"   Hide, throw a flare, or run!", ATTR(WHITE, RED), 3500);
    else if (w->ev & EV_GONE) say("He's gone. For now.", ATTR(LGREEN, BLACK), 2500);
    else if (w->ev & EV_ROBBED) say("He took your candy. All of it.", ATTR(LRED, BLACK), 3500);
    else if (w->ev & EV_FAKE) say("That wasn't candy. It bit first.", ATTR(LRED, BLACK), 2500);
    else if (w->ev & EV_BITTEN) say("You weren't alone in there.", ATTR(LRED, BLACK), 2500);
    else if (w->ev & EV_HIDE) say("You hold your breath. Any arrow gets you out.", ATTR(LCYAN, BLACK), 3000);
    else if (w->ev & EV_LOCKED) say("The gate wants a KEY. Somewhere out here a stone face has one.", ATTR(YELLOW, BLACK), 3500);
    else if (w->ev & EV_TRAP) say(M->trap, ATTR(LRED, BLACK), 2000);
    else if (w->ev & EV_DARK) say("The lantern is almost out.", ATTR(YELLOW, BLACK), 3000);
    else if (w->ev & EV_EMPTY) say("You've got none left.", ATTR(GRAY, BLACK), 1500);
    else if (w->ev & (EV_CHEST | EV_SECRET | EV_GOT) && w->found != FOUND_CANDY) say(FOUND[w->found], w->found == FOUND_BITE ? ATTR(LRED, BLACK) : ATTR(YELLOW, BLACK), 2500);
}
static unsigned held_now(void)
{
    float s = term_stick();
    return (term_held(HOLD_UP) ? IN_UP : 0) | (term_held(HOLD_DOWN) ? IN_DOWN : 0) | (term_held(HOLD_LEFT) || s < -.5f ? IN_LEFT : 0) | (term_held(HOLD_RIGHT) || s > .5f ? IN_RIGHT : 0) | (term_held(HOLD_FIRE) ? IN_FIRE : 0);
}
static unsigned key_does(int k)
{
    switch (k) {
    case KEY_UP: case 'W': case '8': return IN_UP;     case KEY_DOWN: case 'S': case '2': return IN_DOWN;
    case KEY_LEFT: case 'A': case '4': return IN_LEFT; case KEY_RIGHT: case 'D': case '6': return IN_RIGHT;
    case ' ': case '5': case KEY_ENTER: return IN_FIRE; case 'C': case 'X': return IN_THROW; case 'F': case 'Y': return IN_FLARE;
    }
    return 0;
}
static const int PAD[][2] = { { 304, ' ' }, { 305, 'C' }, { 307, 'F' }, { 308, 'F' }, { 311, 'C' }, { 315, 'P' }, { 314, 'Q' }, { 0, 0 } };
/* 1: at the gate, 0: dead, -1: put aside, -2: given up */
static int walk(void)
{
    int hold, flash = 0, path_x = -1, path_y = -1, resumed = 1, i;
    unsigned go = 0, glide = 0, before = 0;
    uint64_t next, idle;
    s_say = NULL;
    view_open(N.w.month, N.w.stage); snd_music(MUS_WALK);
    term_pad_map(PAD); hold = term_hold_start(); term_pace_reset();
    next = idle = term_now(); (void)resumed;
    while (term_online()) {
        uint64_t now = term_now();
        int k = term_key(next > now ? (int)(next - now) : 0), stop = 0;
        unsigned d;
        if (k == KEY_CLICK && !(k = hot_at(g_mouse_x, g_mouse_y)) && g_mouse_y > 1 && g_mouse_y < 24) { path_x = (g_mouse_x - 1) / 4; path_y = (g_mouse_y - 2) / 2; idle = now; glide = 0; }
        if (k != KEY_NONE && k != KEY_HOVER) idle = term_now();
        d = key_does(k);
#ifdef PK_DEV                                               /* never in a release: straight to what's being tested */
        if (k == '1') { N.w.p.state = PK_NEAR; N.w.p.clock = 1; N.w.oil = 100; }
        if (k == '3') { N.w.keys = 1; return 1; }
        if (k == '5' || k == '6') {                         /* beside the stone face, beside the gate */
            static const int X[4] = { 0, 1, 0, -1 }, Y[4] = { -1, 0, 1, 0 };
            int r, x, y, e;
            for (r = 0; r < ROOMS; r++) for (y = 1; y < RH - 1; y++) for (x = 1; x < RW - 1; x++) for (e = 0; e < 4; e++)
                if (N.w.tile[r][y + Y[e]][x + X[e]] == (k == '5' ? T_SHRINE : T_GATE) && T_WALKABLE(N.w.tile[r][y][x])) { N.w.room = r; N.w.x = x; N.w.y = y; N.w.dir = e; N.w.slide = 0; }
            continue;
        }
        if (k == '7' || k == '9') { term_hold_stop(); if (k == '7') riddle(); else trunk(); view_open(N.w.month, N.w.stage); term_hold_start(); next = term_now(); }
#endif
        if (d) { go |= d; if (d & 15) { go = (go & ~15u) | d; path_x = -1; glide = hold ? 0 : glide == d ? 0 : d; } }
        else if (k == 'M') { g_snd.sound = g_prefs.sound = !g_prefs.sound; prefs_save(g_me.id); snd_apply(); }
        else if (k == 'P' || k == 'Q' || k == KEY_ESC) stop = k == 'P' ? 1 : 2;
        if (term_now() - idle > PLAY_IDLE_MS) stop = 1;
        if (stop) {
            term_hold_stop(); path_x = -1; glide = go = before = 0;
            view_draw(&N.w, 0, NULL, 0); hot_clear();
            if (stop == 1) { st_banner(12, "PAUSED   Any key goes on. He waits too.", ATTR(WHITE, RED)); hot_area(1, 1, 80, 24, ' '); }
            else if (N.mode == HUNT) { static const char *const Q = "Stop running?   Y it ends here   N keep running"; int x = 41 - (int)strlen(Q) / 2; st_banner(12, Q, ATTR(WHITE, RED)); hot_area(x + 16, 12, 14, 1, 'Y'); hot_area(x + 33, 12, 14, 1, 'N'); }
            else { static const char *const Q = "Leave?   S save the night   Y end it here   N stay"; int x = 41 - (int)strlen(Q) / 2; st_banner(12, Q, ATTR(WHITE, RED)); hot_area(x + 9, 12, 16, 1, 'S'); hot_area(x + 28, 12, 13, 1, 'Y'); hot_area(x + 44, 12, 6, 1, 'N'); }
            scr_flush();
            do { k = wait_key(PLAY_IDLE_MS); } while (stop == 2 && k != 'S' && k != 'Y' && k != 'N' && k != KEY_ESC && k != KEY_ENTER && k != KEY_NONE);
            if (stop == 2 && N.mode == HUNT && (k == 'S' || k == KEY_ENTER)) k = 'N';
            if (k == KEY_NONE || (stop == 2 && (k == 'S' || k == KEY_ENTER))) return -1;
            if (stop == 2 && k == 'Y') return -2;
            hold = term_hold_start(); next = idle = term_now(); term_pace_reset();
            continue;
        }
        snd_poll(); now_and_then();
        now = term_now();
        if (now < next) continue;
        if (now - next > 1000) next = now;                  /* the machine or the line stood still: don't race to catch up */
        while (next <= now) {
            Input in;
            in.held = hold ? held_now() : 0; if (in.held & 15) path_x = -1;
            if (!hold && glide) in.held |= glide;
            if (path_x >= 0) { int r = world_route(&N.w, path_x, path_y); if (r >= 0 && (N.w.x != path_x || N.w.y != path_y || r >= 0)) in.held |= 1u << r; if (N.w.x == path_x && N.w.y == path_y && r < 0) path_x = -1; }
            in.go = go | (hold ? in.held & ~before & 15 : 0); before = in.held; go = 0;
            { int x = N.w.x, y = N.w.y, room = N.w.room;
              world_tick(&N.w, &in);
              if (in.held & 15 && !N.w.slide && x == N.w.x && y == N.w.y && room == N.w.room) { glide = 0; if (path_x >= 0 && N.w.tick % 6 == 0) path_x = -1; }       /* bumped into something */
              if (N.w.ev & (EV_ROOM | EV_HURT | EV_HIDE | EV_CHEST)) { glide = 0; path_x = -1; } }
            next += 1000 / TICKS;
            sounds(&N.w);
            if (N.w.ev & EV_FLARE) flash = 12;
            if (flash > 0) flash--;
            if (N.w.ev & EV_PUMPKO) snd_music(MUS_HUNT);
            if (N.w.ev & EV_GONE) snd_music(MUS_WALK);
            i = N.w.ev & (EV_GRABBED | EV_SHRINE | EV_TRUNK | EV_GATE | EV_DEAD) ? 1 : 0;
            if (i) {
                uint32_t ev = N.w.ev;
                term_hold_stop(); term_pad_map(NULL); path_x = -1; glide = 0;
                if (ev & EV_GRABBED) scare();
                if (ev & EV_DEAD) return 0;
                if (ev & EV_GATE) { snd_sfx(SFX_GATE); return 1; }
                if (ev & EV_SHRINE) riddle(); else if (ev & EV_TRUNK) trunk();
                if (N.w.hp <= 0) return 0;
                if (!term_online()) return -1;
                view_open(N.w.month, N.w.stage); snd_music(N.w.p.state == PK_HUNTING ? MUS_HUNT : MUS_WALK); term_pad_map(PAD); hold = term_hold_start(); term_pace_reset(); before = go = 0;
                next = now = idle = term_now(); break;
            }
        }
        if (term_pace_ready(1000 / TICKS)) { view_draw(&N.w, flash, s_say && term_now() < s_say_until ? s_say : NULL, s_say_attr); scr_flush(); term_pace_sent(); }
    }
    return -1;
}

/* ------------------------------------------------------------------ */
/*  The night, from one end to the other                               */
/* ------------------------------------------------------------------ */
static int lines(int picture, const char *const *t, int n)
{
    int i, k;
    st_still(picture, 19); hot_clear(); no_footer(); mouse(MOUSE_CLICKS);
    for (i = 0; i < n && term_online(); i++) {
        scr_fill(1, 20, 80, 5, ' ', ATTR(GRAY, BLACK)); scr_center(21, t[i], ATTR(i == n - 1 ? LRED : WHITE, BLACK)); scr_center(24, "Enter goes on   Q skips", ATTR(DGRAY, BLACK)); hot_area(1, 1, 80, 24, KEY_ENTER); scr_flush();
        k = wait_key(7000);
        if (k == 'Q' || k == KEY_ESC) return 0;
    }
    return 1;
}
static void the_end(const char *title, const char *text)
{
    char b[80], t[24];
    int place = settle(), d;
    snd_music(MUS_LOBBY);
    page(title);
    if ((d = wrap(8, 5, 64, text, ATTR(WHITE, BLACK)) - 5) < 0) d = 0;                       /* a long goodbye */
    snprintf(b, sizeof b, "Score %ld", (long)N.w.score); scr_center(11 + d, b, ATTR(YELLOW, BLACK));
    if (N.mode == HUNT) snprintf(b, sizeof b, "Wave %d, %d things put back in the ground", (int)N.w.wave, (int)N.w.kills);
    else snprintf(b, sizeof b, "%d things put back in the ground, %d chests, %d secrets, %d seals", (int)N.w.kills, (int)N.w.chests, (int)N.w.secrets, (int)N.w.solved);
    scr_center(13 + d, b, ATTR(GRAY, BLACK));
    if (place) { snprintf(b, sizeof b, N.day ? "Number %d on this BBS today!" : "Number %d on this BBS!", place); scr_center(16 + d, b, ATTR(LGREEN, BLACK)); }
    if (N.day) { daily_next(t, sizeof t); snprintf(b, sizeof b, N.mode == HUNT ? "Again, if you like: your best one counts. A new hunt in %s." : "That was today's. The next nightmare comes in %s.", t); scr_center(18 + d, b, ATTR(GRAY, BLACK)); }
    scr_flush(); pause_ms(800);                      /* whoever is still swinging shouldn't miss it */
    footer("Any key goes on"); hot_area(1, 1, 80, 24, ' '); scr_flush(); wait_key(MENU_IDLE_MS);
}
int lobby_picture(int night) { return night ? PIC_NIGHT1 + night - 1 : PIC_LOBBY; }
/* a night that isn't like the others, and what's different about it */
static void tonight(void)
{
    const Holiday *h = &g_holiday[N.w.night];
    const char *l[5];
    l[0] = h->name; l[1] = h->open[0]; l[2] = h->open[1]; l[3] = h->open[2]; l[4] = h->rule;
    lines(lobby_picture(N.w.night), l, 5);
}
/* what's in N, to its end or until it's put aside */
static void go_on(void)
{
    int r;
    view_place = NULL; view_look = N.mode == HUNT ? (int)(daily_seed(N.day, 5) % 8) : N.mode == NIGHTMARE ? boss_now() : -1;      /* a different place every night */
    if (N.mode == HUNT) view_place = "THE DAILY HUNT"; else if (N.mode == NIGHTMARE) view_place = "THE DAILY NIGHTMARE";
    s_live = 1; caps_month(N.w.month); keep(1);
    ui_meanwhile = now_and_then;                             /* on every page: another node must never take this for a night cut short */
    for (;;) {
        r = N.fighting ? 1 : N.w.hp <= 0 ? 0 : walk();         /* died as the line dropped: still dead */
        term_hold_stop(); term_pad_map(NULL);
        if (r == 1) { r = boss_fight(); if (r == 1) {
            if (N.mode == NIGHTMARE) { N.w.score += 500 + N.w.hp * 5; the_end(" YOU WAKE UP ", "Your own bed. Your own hands. There's dirt under the nails, and a pumpkin seed on the pillow. It's still wet."); return; }
            if (N.w.stage + 1 >= STAGES_READY) { the_end(M->over, M->end); return; }
            N.w.keys = 0; N.w.hp += 25; if (N.w.hp > N.w.hp_max) N.w.hp = N.w.hp_max;
            world_stage(&N.w, N.w.stage + 1, pk_rand(&N.seed)); N.fighting = 0; keep(1); lines(PIC_LOBBY, M->road[N.w.stage - 1], 3); if (!term_online()) return; continue;
        } }
        if (r == -1 && !term_online()) return;               /* before_exit() sees to it */
        if (r == -1 && N.mode != HUNT) { keep(0); save_forget(N.mode); s_live = 0; return; }
        if (N.mode == HUNT) { the_end(r == 0 ? " HE GOT YOU " : " YOU STOPPED RUNNING ", r == 0 ? "They find your lantern in the morning, still warm. They don't find you. He's got a new face to wear, though." : "You sit down on the ground and close your eyes. That's how he likes them best."); return; }
        if (N.mode == NIGHTMARE) { the_end(r == 0 ? " YOU DIDN'T WAKE UP " : " YOU PINCH YOURSELF ", r == 0 ? "In the dream you die. In the morning somebody gets up, puts on your clothes and goes to work. Nobody notices." : "You pinch yourself awake. It worked. So why can you still hear breathing?"); return; }
        if (r == -2) { the_end(" YOU RAN ", "You leave the lantern in the mud and run. Behind you, somebody picks it up."); return; }
        the_end(" HE KEPT YOU ", M->lost); return;
    }
}
void story_play(int resume)
{
    if (resume) { if (!save_take(STORY, &N, sizeof N)) return; }
    else {
        save_drop(STORY);
        memset(&N, 0, sizeof N);
        N.seed = (uint32_t)time(NULL) * 2654435761u ^ (uint32_t)term_now();
        world_hero(&N.w, g_me.cls, month_for(holiday_night())); N.w.night = holiday_tonight(); world_stage(&N.w, 0, N.seed);
        caps_month(N.w.month); if (caps_hd_on()) { caps_picture_ready(PIC_ROOM); caps_picture_ready(N.w.night == NIGHT_KRAMPUS ? PIC_KRAMPUS : PIC_GRABBED); }        /* a scare that has to load first isn't one */
        snd_sfx(SFX_BELL); if (!N.w.night) lines(PIC_LOBBY, M->opening, 7); else tonight();
        if (!term_online()) return;
    }
    go_on();
}

/* ------------------------------------------------------------------ */
/*  The Daily Nightmare and the Daily Hunt                             */
/* ------------------------------------------------------------------ */
uint32_t daily_seed(long day, unsigned salt) { uint32_t s = ((uint32_t)day * 2654435761u) ^ (salt * 40503u + 0x5EED0u); pk_rand(&s); pk_rand(&s); return s ? s : 1; }
void daily_next(char *out, unsigned n) { long left = 86400L - (long)(time(NULL) % 86400L); snprintf(out, n, "%ldh %02ldm", left / 3600, left / 60 % 60); }
int night_waiting(void) { long sc; int d; return save_look(NIGHTMARE, sizeof N, &sc, &d) == SAVE_GOOD ? 1 : save_soon(NIGHTMARE) ? 2 : 0; }
void night_play(void)
{
    static const char *const WHO[5] = { "a carver, sixty years dead", "a night watchman who never went home", "a woman they burned for her recipes", "a paperboy, missing since 1974", "a girl who talks to the walls" };
    static char l2[80];
    static const char *DREAM[3] = { "You close your eyes for one second.", l2, "\"Tonight,\" he says, \"we use somebody ELSE'S face.\"" };
    static Night old;
    long day = utc_today(), sc = 0;
    int d;
    /* one from an earlier day is over; its score counts for its own day */
    if (save_look(NIGHTMARE, sizeof N, &sc, &d) == SAVE_GOOD && save_take(NIGHTMARE, &old, sizeof old)) {
        if (old.day == day) { N = old; go_on(); return; }
        N = old; s_live = 1; settle();
    }
    if (!daily_begin(ONE_NIGHT, day)) return;
    memset(&N, 0, sizeof N);
    N.mode = NIGHTMARE; N.day = (int32_t)day; N.seed = daily_seed(day, 1);
    world_hero(&N.w, (int)(daily_seed(day, 2) % 5), month_for(day));
    N.w.candy += 6; N.w.tonics++; N.w.night = holiday_on(day);      /* the same night everywhere, whatever the clock on the wall says */
    world_stage(&N.w, 3, N.seed);
    s_live = 1; keep(1);
    caps_month(N.w.month); if (caps_hd_on()) { caps_picture_ready(PIC_ROOM); caps_picture_ready(N.w.night == NIGHT_KRAMPUS ? PIC_KRAMPUS : PIC_GRABBED); }
    snprintf(l2, sizeof l2, "When you open them, you're %s.", WHO[N.w.cls]);
    snd_sfx(SFX_WHISPER); if (N.w.night) tonight(); if (term_online()) lines(PIC_LOBBY, DREAM, 3);
    if (term_online()) go_on();
}
void hunt_play(void)
{
    static const char *const RUN[2] = { "No gate tonight. No key. No way out.", "\"I'll count to ten,\" he says. He counts to three." };
    memset(&N, 0, sizeof N);
    N.mode = HUNT; N.day = (int32_t)utc_today(); N.seed = daily_seed(N.day, 3);
    world_hero(&N.w, g_me.cls, month_for(N.day)); N.w.night = holiday_on(N.day); world_hunt(&N.w, N.seed);
    caps_month(N.w.month); if (caps_hd_on()) { caps_picture_ready(PIC_ROOM); caps_picture_ready(N.w.night == NIGHT_KRAMPUS ? PIC_KRAMPUS : PIC_GRABBED); }
    snd_sfx(SFX_BELL); if (N.w.night) tonight(); if (term_online()) lines(PIC_LOBBY, RUN, 2);
    if (term_online()) go_on();
}
