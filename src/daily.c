/* PUMPKO -- the dailies.  See daily.h.  The Nightmare and the Hunt are nights (story.c); the Curse is here. */
#include "daily.h"
#include "curse.h"
#include "holiday.h"
#include "story.h"
#include "stage.h"
#include "ui.h"
#include "hot.h"
#include "snd.h"
#include "saves.h"
#include "players.h"
#include "scores.h"
#include <stdio.h>
#include <string.h>
#define SLOT_CURSE 2
#define NAMES 5

/* ------------------------------------------------------------------ */
/*  The seance                                                         */
/* ------------------------------------------------------------------ */
static Curse C;

static void curse_settle(void)
{
    char what[24];
    long s = curse_score(&C);
    snprintf(what, sizeof what, C.over > 0 ? "%d candle%s" : "all dark", (int)C.n, C.n == 1 ? "" : "s");
    daily_done(ONE_CURSE, C.day, s); save_drop(SLOT_CURSE); save_forget(SLOT_CURSE);
    hall_record(BOARD_CURSE, s, what, C.day);
    if (s > 0) { anet_scores_record(BOARD_CURSE, g_me.handle, s, 0); anet_scores_record(BOARD_CURSE, g_me.handle, s, C.day); }
}
static const char ROWS[3][11] = { "QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM" };
static void letter(int x, int y, int ch, int mark, int lit)
{
    static const int BG[4] = { BLACK, BLACK, BROWN, GREEN };
    uint8_t a = lit ? ATTR(WHITE, RED) : ATTR(mark == LET_NO ? DGRAY : mark ? WHITE : GRAY, BG[mark]);
    scr_putc(x, y, mark == LET_HERE ? '[' : mark == LET_ELSEWHERE ? '(' : ' ', a); scr_putc(x + 1, y, (unsigned char)ch, a); scr_putc(x + 2, y, mark == LET_HERE ? ']' : mark == LET_ELSEWHERE ? ')' : ' ', a);      /* not by color alone */
}
static void curse_draw(const char *typed, int kr, int kc, const char *say, uint8_t attr)
{
    unsigned char know[26] = { 0 }, m[5];
    int i, k;
    hot_clear(); scr_fill(1, 10, 80, 15, ' ', ATTR(GRAY, BLACK));
    scr_center(10, say, attr);
    for (i = 0; i < CANDLES; i++) {
        if (i < C.n) {
            curse_mark(curse_word(C.day), C.guess[i], m);
            for (k = 0; k < 5; k++) { letter(8 + k * 4, 12 + i * 2 - i / 6, C.guess[i][k], m[k], 0); if (m[k] > know[C.guess[i][k] - 'A']) know[C.guess[i][k] - 'A'] = m[k]; }
        } else for (k = 0; k < 5; k++) letter(8 + k * 4, 12 + i * 2, i == C.n && k < (int)strlen(typed) ? typed[k] : '_', 0, 0);
        scr_putc(5, 12 + i * 2, i < C.n ? '.' : 0xB3, ATTR(i < C.n ? DGRAY : YELLOW, BLACK));      /* a candle for each */
    }
    for (i = 0; i < 3; i++) for (k = 0; ROWS[i][k]; k++) { int x = 36 + i * 2 + k * 4, c = ROWS[i][k]; letter(x, 12 + i * 2, c, know[c - 'A'], i == kr && k == kc); hot_area(x, 12 + i * 2, 3, 1, c); }
    scr_put(36, 18, "[A]", ATTR(WHITE, GREEN)); scr_put(40, 18, "right letter, right place", ATTR(GRAY, BLACK));
    scr_put(36, 19, "(A)", ATTR(WHITE, BROWN)); scr_put(40, 19, "in the word, somewhere else", ATTR(GRAY, BLACK));
    scr_put(37, 20, "A", ATTR(DGRAY, BLACK)); scr_put(40, 20, "not in it", ATTR(GRAY, BLACK));
    footer("Type five letters   ~Enter asks the board   ~Esc leaves it for later");
    scr_flush();
}
static void seance(void)
{
    static const char *const NEAR[CANDLES] = { "Five letters. The dead are listening.", "One candle goes out. Nobody blew.", "It's colder on your left side. Don't look left.", "Something is breathing on the back of your neck.", "Fingers on your shoulder. Too many of them.", "ONE candle. It's leaning in to watch." };
    char typed[6] = "", end[80];
    int n = 0, kr = -1, kc = 0, k, d;
    long day = utc_today(), sc;
    const char *say;
    uint8_t attr = ATTR(LCYAN, BLACK);
    if (save_look(SLOT_CURSE, sizeof C, &sc, &d) == SAVE_GOOD && save_take(SLOT_CURSE, &C, sizeof C)) {
        if (C.day != day) curse_settle();                    /* yesterday's, left lying: it counts for yesterday */
        else save_put(SLOT_CURSE, 0, curse_score(&C), &C, sizeof C, 0);
    } else C.day = 0;
    if (C.day != day) { if (!daily_begin(ONE_CURSE, day)) return; memset(&C, 0, sizeof C); C.day = (int32_t)day; save_put(SLOT_CURSE, 0, 0, &C, sizeof C, 0); }

    snd_music(MUS_WALK); st_still(PIC_SEANCE, 9); mouse(MOUSE_CLICKS); snd_sfx(SFX_WHISPER);
    say = NEAR[C.n];
    while (!C.over) {
        curse_draw(typed, kr, kc, say, attr);
        k = wait_key(MENU_IDLE_MS);
        if (k == KEY_NONE || k == KEY_ESC) return;
        if (k >= KEY_UP && k <= KEY_RIGHT) {                 /* a gamepad types with these */
            if (kr < 0) kr = kc = 0;
            else if (k == KEY_UP) kr = (kr + 2) % 3; else if (k == KEY_DOWN) kr = (kr + 1) % 3;
            else kc += k == KEY_LEFT ? -1 : 1;
            d = (int)strlen(ROWS[kr]); kc = kc < 0 ? d - 1 : kc >= d ? (k == KEY_RIGHT ? 0 : d - 1) : kc;
            snd_sfx(SFX_SELECT); continue;
        }
        if (k == KEY_BKSP) { if (n) typed[--n] = 0; continue; }
        if (((k == KEY_ENTER && n < 5) || k == ' ') && kr >= 0) k = ROWS[kr][kc];
        if (k >= 'A' && k <= 'Z') { if (n < 5) { typed[n++] = (char)k; typed[n] = 0; snd_sfx(SFX_SELECT); } continue; }
        if (k != KEY_ENTER) continue;
        /* the board on disk has to be this one still: on two nodes at once, one would learn the word for the other */
        { Curse now; if (!save_take(SLOT_CURSE, &now, sizeof now)) return; if (memcmp(&now, &C, sizeof C)) { save_put(SLOT_CURSE, 0, curse_score(&now), &now, sizeof now, 0); return; } }
        if (!curse_guess(&C, typed)) { save_put(SLOT_CURSE, 0, curse_score(&C), &C, sizeof C, 0); say = n < 5 ? "\"FIVE letters,\" it spells. It's losing its patience." : "You asked that already. It laughs at you."; attr = ATTR(YELLOW, BLACK); snd_sfx(SFX_WRONG); continue; }
        if (!C.over) save_put(SLOT_CURSE, 0, curse_score(&C), &C, sizeof C, 0); else curse_settle();       /* asked is asked, whatever the line does */
        n = 0; typed[0] = 0; attr = ATTR(LCYAN, BLACK);
        if (C.over) break;
        say = NEAR[C.n]; curse_draw(typed, kr, kc, say, attr);
        snd_sfx(C.n >= 4 ? SFX_HEART : SFX_WHISPER);
        for (k = 0; k < 4; k++) { st_jolt(k & 1 ? -C.n * 2 : C.n * 2, 0, -1, 0, 0); scr_flush(); term_sleep(50); }      /* not pause_ms(): somebody may be typing already */
        st_jolt(0, 0, -1, 0, 0);
    }

    if (C.over < 0) { curse_draw("", -1, 0, "The last candle goes out.", ATTR(LRED, BLACK)); pause_ms(1200); if (term_online()) scare(); st_still(PIC_SEANCE, 9); mouse(MOUSE_CLICKS); }
    snprintf(end, sizeof end, C.over > 0 ? "\"%s.\" The table drops. It lets go of you. Score %ld." : "It was \"%s\". It was standing behind you the whole time. Score %ld.", curse_word(C.day), curse_score(&C));
    curse_draw("", -1, 0, end, C.over > 0 ? ATTR(LGREEN, BLACK) : ATTR(LRED, BLACK));
    snd_sfx(C.over > 0 ? SFX_SEAL : SFX_DEAD);
    footer(""); hot_clear(); scr_flush(); pause_ms(700);
    footer("Any key goes on"); hot_area(1, 1, 80, 24, ' '); scr_flush(); wait_key(MENU_IDLE_MS);
}

/* ------------------------------------------------------------------ */
/*  The page                                                           */
/* ------------------------------------------------------------------ */
void dailies(void)
{
    static const struct { const char *name, *about; int board, today; } D[3] = {
        { "Daily Nightmare", "Everybody has the same dream tonight. One try.", BOARD_NIGHT, TODAY_NIGHT },
        { "Daily Hunt", "Just run. As often as you like; your best one counts.", BOARD_HUNT, TODAY_HUNT },
        { "Daily Curse", "The dead have a word for you. Six candles. One try.", BOARD_CURSE, TODAY_CURSE } };
    static int sel;
    const char *note = NULL;
    uint64_t idle = term_now();
    while (term_online() && term_now() - idle < MENU_IDLE_MS) {
        long day = utc_today(), sc[3] = { 0, 0, 0 };
        int st[3] = { 0, 0, 0 }, i, n, k, online = 0;
        char b[80], t[24];
        Hall h[HALL];
        AnetScore a[NAMES];
        st[0] = daily_state(ONE_NIGHT, day, &sc[0]); st[2] = daily_state(ONE_CURSE, day, &sc[2]);
        snd_music(MUS_LOBBY); page(" THE SAME DREAM FOR EVERYBODY, ON EVERY BBS ");
        for (i = 0; i < 3; i++) {
            int y = 3 + i * 3, on = i == sel;
            uint8_t c = on ? ATTR(WHITE, RED) : ATTR(GRAY, BLACK);
            scr_fill(4, y, 74, 1, ' ', c); scr_putc(5, y, (unsigned char)('1' + i), on ? ATTR(YELLOW, RED) : ATTR(YELLOW, BLACK)); scr_put(8, y, D[i].name, c);
            if (st[i] == DAILY_DONE) snprintf(b, sizeof b, "done: %ld", sc[i]); else snprintf(b, sizeof b, "%s", st[i] == DAILY_BEGUN ? "begun: go on" : i == 1 ? "any time" : "waiting for you");
            scr_put(77 - (int)strlen(b), y, b, st[i] == DAILY_DONE ? on ? c : ATTR(DGRAY, BLACK) : on ? ATTR(YELLOW, RED) : ATTR(LGREEN, BLACK));
            scr_put(8, y + 1, D[i].about, ATTR(DGRAY, BLACK)); hot_area(4, y, 74, 2, '1' + i);
        }
        scr_put(4, 13, "TODAY, THIS BBS", ATTR(YELLOW, BLACK)); scr_put(41, 13, "TODAY, ALL BBSES", ATTR(YELLOW, BLACK));
        for (i = 0; i < 34; i++) scr_putc(4 + i, 14, 0xC4, ATTR(DGRAY, BLACK));
        for (i = 0; i < 37; i++) scr_putc(41 + i, 14, 0xC4, ATTR(DGRAY, BLACK));
        n = hall_load(D[sel].board, day, h, NAMES);
        for (i = 0; i < n; i++) { scr_printf(4, 15 + i, ATTR(DGRAY, BLACK), "%d", i + 1); scr_printf(6, 15 + i, ATTR(WHITE, BLACK), "%.13s", h[i].name); scr_printf(19, 15 + i, ATTR(LGREEN, BLACK), "%6ld", h[i].score); scr_printf(26, 15 + i, ATTR(GRAY, BLACK), "%.12s", h[i].what); }
        if (!n) scr_put(4, 16, "Nobody yet today.", ATTR(GRAY, BLACK));
        n = anet_scores_board(D[sel].today, a, NAMES, &online);
        for (i = 0; i < n; i++) { scr_printf(41, 15 + i, ATTR(DGRAY, BLACK), "%d", i + 1); scr_printf(43, 15 + i, ATTR(WHITE, BLACK), "%.13s", a[i].player); scr_printf(56, 15 + i, ATTR(LGREEN, BLACK), "%6ld", a[i].score); scr_printf(63, 15 + i, ATTR(GRAY, BLACK), "%.15s", a[i].bbs); }
        if (!anet_scores_enabled()) scr_put(41, 16, "Score sharing isn't set up here.", ATTR(GRAY, BLACK)); else if (!n) scr_put(41, 16, online ? "Nobody yet today." : "Nothing from the hub yet.", ATTR(GRAY, BLACK));
        if ((i = holiday_on(day)) != 0) { snprintf(b, sizeof b, "Tonight: %s", g_holiday[i].name); scr_center(12, b, ATTR(LRED, BLACK)); }
        daily_next(t, sizeof t); snprintf(b, sizeof b, "New ones in %s (midnight UTC)", t); scr_center(note ? 21 : 22, b, ATTR(GRAY, BLACK));
        if (note) scr_center(22, note, ATTR(YELLOW, BLACK));
        footer("Up/Down and Enter, or the number   ~Q back"); scr_flush();
        ui_hovers = 1; k = wait_key(3000); ui_hovers = 0;
        if (k == KEY_NONE) continue;
        idle = term_now();
        if (k == KEY_HOVER) { i = hot_at(g_mouse_x, g_mouse_y); if (i >= '1' && i <= '3' && i - '1' != sel) sel = i - '1'; continue; }
        note = NULL;
        if (k == KEY_UP) { sel = (sel + 2) % 3; snd_sfx(SFX_SELECT); continue; }
        if (k == KEY_DOWN) { sel = (sel + 1) % 3; snd_sfx(SFX_SELECT); continue; }
        if (k == 'Q' || k == KEY_ESC) return;
        if (k >= '1' && k <= '3') sel = k - '1'; else if (k != KEY_ENTER && k != ' ') continue;
        if (st[sel] == DAILY_DONE) { note = sel ? "The board won't talk to you again today." : "You've had tonight's nightmare. You can't have it twice."; snd_sfx(SFX_WRONG); continue; }
        if (sel == 0 && st[0] == DAILY_BEGUN && (i = night_waiting()) != 1) {
            if (i == 2) note = "The dream hasn't let go of you yet. Come back in a minute."; else { daily_done(ONE_NIGHT, day, 0); note = "You don't remember how it ended. Nobody does."; }
            continue;
        }
        if (sel == 0) night_play(); else if (sel == 1) hunt_play(); else seance();
        idle = term_now();
    }
}
