/* PUMPKO -- the pumpkin you shouldn't have picked.  A door game for BBSes.
 * by StingRay - A-Net Online BBS
 *
 * Entry point: OpenDoors set-up and the lobby.  The campaign is story.c. */
#include "OpenDoor.h"
#include "door.h"
#include "term.h"
#include "caps.h"
#include "stage.h"
#include "ui.h"
#include "players.h"
#include "story.h"
#include "daily.h"
#include "holiday.h"
#include "months.h"
#include "prefs.h"
#include "files.h"
#include "snd.h"
#include "hot.h"
#include "version.h"
#include "chat.h"
#include "scores.h"
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* ------------------------------------------------------------------ */
/*  Who you are                                                        */
/* ------------------------------------------------------------------ */
static const struct { const char *name, *a, *b; } CLASS[5] = {
    { "Carver", "Swings wide: three tiles in front, not one. Starts with a sharper blade.", "Cuts deepest in a boss fight." },
    { "Warden", "120 sanity instead of 100, and an extra flare.", "Holds up better under a boss's curses." },
    { "Alchemist", "Finds twice the candy, throws it twice as hard, carries more cider.", "Candy is a weapon. A good one." },
    { "Scout", "Faster on foot than anyone. Faster than him, some nights.", "Six stamina in a boss fight, not five." },
    { "Medium", "Sees the traps and hollow walls that the dark hides from others.", "Starts with a clue, and turns curses back twice as hard." },
};
static void make_class(void)
{
    const char *item[5];
    char t[5][24];
    int i, sel = g_me.cls;
    page(" WHO WERE YOU, BEFORE TONIGHT? ");
    for (i = 0; i < 5; i++) {
        snprintf(t[i], sizeof t[i], "%s", CLASS[i].name); item[i] = t[i];
        { int n = wrap(23, 4 + i * 4, 54, CLASS[i].a, ATTR(GRAY, BLACK)); wrap(23, 4 + n + i * 4, 54, CLASS[i].b, ATTR(DGRAY, BLACK)); }
    }
    footer("Up/Down and Enter, or the number   ~Q leaves it as it is");
    if ((i = menu(4, 4, 17, item, 5, sel, 4)) >= 0) g_me.cls = i;
    if (term_online()) me_save();
}
static int make_name(void)
{
    char b[HANDLE_MAX + 1];
    int n, k, i, taken = 0;
    snprintf(b, sizeof b, "%s", g_me.handle);
    n = (int)strlen(b);
    for (;;) {
        page(" WHO GOES INTO THE DARK? ");
        scr_center(4, "What name should they carve on the stone?", ATTR(WHITE, BLACK));
        scr_put(8, 7, "Name", ATTR(GRAY, BLACK)); scr_fill(14, 7, 60, 1, ' ', ATTR(WHITE, RED)); scr_printf(15, 7, ATTR(WHITE, RED), "%.56s_", b);
        scr_put(8, 9, "Shows as", ATTR(GRAY, BLACK)); pipe_put(18, 9, b, BLACK);
        scr_put(8, 12, "Add color with a code before any letter:", ATTR(GRAY, BLACK));
        for (i = 1; i < 16; i++) scr_printf(8 + (i - 1) % 8 * 8, 14 + (i - 1) / 8 * 2, ATTR(i, BLACK), "|%02d", i);
        scr_put(8, 19, "1 to 24 letters; the codes don't count.", ATTR(DGRAY, BLACK));
        if (taken) scr_put(8, 20, "That name is on somebody else's stone already.", ATTR(LRED, BLACK));
        footer(g_me.handle[0] ? "~Enter saves it   ~Esc leaves it as it was" : "~Enter saves it");
        scr_flush();
        k = term_key_typed(1000);
        if (k == KEY_HOVER) continue;
        if (k == KEY_CLICK) k = hot_at(g_mouse_x, g_mouse_y);
        snd_poll();
        if (!term_online()) return 0;
        if (k == KEY_NONE) continue;
        if (k == KEY_ESC && g_me.handle[0]) return 1;
        if (k == KEY_ENTER && pipe_len(b) >= 1 && pipe_len(b) <= 24) {
            char plain[80];
            pipe_plain(plain, sizeof plain, b);
            if (strspn(plain, " ") == strlen(plain)) continue;
            if ((taken = name_taken(b)) != 0) continue;
            snprintf(g_me.handle, sizeof g_me.handle, "%s", b);
            if (g_me.known) me_save();
            return 1;
        }
        if (k == KEY_BKSP) { if (n) b[--n] = 0; }
        else if (k >= 32 && k < 127 && n < 56) { b[n++] = (char)k; b[n] = 0; if (pipe_len(b) > 24) b[--n] = 0; }
    }
}

/* ------------------------------------------------------------------ */
/*  Pages                                                              */
/* ------------------------------------------------------------------ */
/* The scores, this BBS beside all of them. */
static void show_scores(void)
{
    static const struct { const char *tab, *about; int key, board, today; } T[6] = {
        { " Story ", "Every night that ended, one way or another. Each player's best.", 'S', BOARD_STORY, -1 },
        { " Nightmare ", "The Daily Nightmare: one try a day, the same for everybody.", 'N', BOARD_NIGHT, TODAY_NIGHT },
        { " Hunt ", "The Daily Hunt: how long they lasted.", 'H', BOARD_HUNT, TODAY_HUNT },
        { " Curse ", "The Daily Curse: how many candles it took.", 'C', BOARD_CURSE, TODAY_CURSE },
        { " Classic story ", "From PUMPKO 1 and 2. Nobody can add to these any more.", '5', CLASSIC_STORY, -1 },
        { " Classic daily ", "The old Daily Nightmare. Nobody can add to these any more.", '6', CLASSIC_DAILY, -1 } };
    static int at, today;
    uint64_t idle = term_now();
    while (term_online() && term_now() - idle < MENU_IDLE_MS) {
        int n, i, k, x = 5, online = 0;
        Hall h[HALL];
        AnetScore a[12];
        page(" NAMES ON THE STONES ");
        for (i = 0; i < 6; i++) { int l = (int)strlen(T[i].tab); lit_word(x, 3, T[i].tab, l, i < 4 ? 2u : 0, i == at); hot_area(x, 3, l, 1, T[i].key); x += l + 2; }
        if (T[at].today >= 0) { lit_word(29, 4, " Best ever ", 11, 0, !today); lit_word(42, 4, " Today ", 7, 2u, today); hot_area(29, 4, 20, 1, 'T'); }
        scr_put(3, 5, "THIS BBS", ATTR(YELLOW, BLACK)); scr_put(38, 5, "ALL BBSES", ATTR(YELLOW, BLACK));
        for (i = 0; i < 33; i++) scr_putc(3 + i, 6, 0xC4, ATTR(DGRAY, BLACK));
        for (i = 0; i < 41; i++) scr_putc(38 + i, 6, 0xC4, ATTR(DGRAY, BLACK));
        n = at > 3 ? hall_classic(at == 5, h, HALL) : hall_load(T[at].board, today && T[at].today >= 0 ? utc_today() : 0, h, HALL);
        for (i = 0; i < n; i++) { scr_printf(3, 7 + i, ATTR(DGRAY, BLACK), "%2d", i + 1); scr_printf(6, 7 + i, ATTR(WHITE, BLACK), "%.14s", h[i].name); scr_printf(20, 7 + i, ATTR(LGREEN, BLACK), "%8ld", h[i].score); scr_printf(29, 7 + i, ATTR(GRAY, BLACK), "%.8s", h[i].what); }
        if (!n) { scr_put(3, 8, "No names here yet.", ATTR(GRAY, BLACK)); scr_put(3, 9, "The stone is waiting.", ATTR(DGRAY, BLACK)); }
        n = anet_scores_board(today && T[at].today >= 0 ? T[at].today : T[at].board, a, 12, &online);
        for (i = 0; i < n; i++) { scr_printf(38, 7 + i, ATTR(DGRAY, BLACK), "%2d", i + 1); scr_printf(41, 7 + i, ATTR(WHITE, BLACK), "%.13s", a[i].player); scr_printf(55, 7 + i, ATTR(LGREEN, BLACK), "%8ld", a[i].score); scr_printf(64, 7 + i, ATTR(GRAY, BLACK), "%.15s", a[i].bbs); }
        if (!anet_scores_enabled()) scr_put(38, 8, "Score sharing isn't set up on this BBS.", ATTR(GRAY, BLACK));
        else if (!n) scr_put(38, 8, online ? "Nobody has shared a score yet." : "Nothing from the hub yet.", ATTR(GRAY, BLACK));
        scr_center(21, T[at].about, ATTR(GRAY, BLACK));
        footer(T[at].today >= 0 ? "~Left   ~Right   ~T today or ever   ~Q back" : "~Left   ~Right   ~Q back");
        scr_flush();
        k = wait_key(3000);
        if (k == KEY_NONE) continue;                        /* the hub may have answered */
        idle = term_now();
        for (i = 0; i < 6 && k != T[i].key; i++) { }
        if (i < 6) at = i;
        else if (k == 'T') today = !today;
        else if (k == KEY_LEFT) at = (at + 5) % 6;
        else if (k == KEY_RIGHT) at = (at + 1) % 6;
        else return;
        snd_sfx(SFX_SELECT);
    }
}
static void show_help(void)
{
    static const char *const P[2][17] = { {
        "You picked a pumpkin. He came home with you. Now you're in his patch.", "",
        "Find a stone face and answer its riddle: it gives you a KEY.", "Bring the key to the gate. Something is standing behind it.", "",
        "Arrows or WASD    walk (or click where you want to go)", "Space             swing your blade; open a chest, a trunk or a wall", "C                 throw candy, straight ahead", "F                 light a flare: blinds everything, even him", "P  M  Q           pause, sound, quit (you can save the night)", "",
        "Gamepad: stick walks, A swings, B throws candy, X flare, Start pauses.", "",
        "Your lantern burns oil. When it's out, you see almost nothing, and they", "still see you. Two yellow eyes in the dark? Something is awake.", "", "Cracked walls are hollow. Hit one." }, {
        "PUMPKO can't be killed. When you hear breathing, he's close.", "",
        "Hide before he sees you, wherever you fit. Don't stay there: you aren't", "the only thing that hides. A flare sends him away for a while.", "",
        "BOSSES tell you what they're about to do. Each move has one answer:", "",
        "A big swing coming down      DODGE it, then hit it while it's open", "An arm reaching for you      CARVE the arm", "A curse, a chant, a stare    WARD it with the lantern", "A mouth wide open            THROW candy down it", "It's catching its breath     CARVE, with all you have", "",
        "Dodging and carving take stamina. Breathe to get it back.", "Candy buys things at the trunk of your car. Listen before you open it.", "", "" } };
    int p, i, k;
    for (p = 0; p < 2; p++) {
        page(" HOW TO STAY ALIVE ");
        for (i = 0; i < 17; i++) scr_put(5, 4 + i, P[p][i], ATTR(!i ? YELLOW : GRAY, BLACK));
        footer(p ? "Any key or a click goes back" : "Any key or a click for the rest   ~Q back"); hot_area(1, 1, 80, 23, ' ');
        scr_flush();
        k = wait_key(MENU_IDLE_MS);
        if (k == 'Q' || k == KEY_ESC || k == KEY_NONE) return;
    }
}
static void next_display(void)
{
    g_prefs.colors = caps_next_color(g_prefs.colors);
    caps_set_color(g_prefs.colors); scr_invalidate();
    prefs_save(g_me.id);
}
static void show_options(void)
{
    int sel = 0, k;
    for (;;) {
        static const char HOT[] = "DSMUNK";
        const char *why = caps_hd_why_not();
        char t[6][70];
        int i, go = 0;
        snprintf(t[0], sizeof t[0], "Display    %s", caps_color_name(g_prefs.colors));
        snprintf(t[1], sizeof t[1], "Sound      %s", !snd_kind() ? "none on this terminal" : g_prefs.sound ? "on" : "off");
        snprintf(t[2], sizeof t[2], "Music      %s", !snd_music_ok() ? "none on this terminal" : g_prefs.music ? "on" : "off");
        snprintf(t[3], sizeof t[3], "Mouse      %s", !term_mouse_ok() ? "none on this terminal" : g_prefs.mouse ? "on" : "off");
        snprintf(t[4], sizeof t[4], "Name       ");
        snprintf(t[5], sizeof t[5], "Who you are  %s", CLASS[g_me.cls].name);
        page(" OPTIONS ");
        for (i = 0; i < 6; i++) {
            hot_area(8, 6 + i * 2, 64, 1, HOT[i]);
            scr_fill(8, 6 + i * 2, 64, 1, ' ', i == sel ? ATTR(WHITE, RED) : ATTR(GRAY, BLACK));
            scr_putc(9, 6 + i * 2, (unsigned char)HOT[i], i == sel ? ATTR(YELLOW, RED) : ATTR(YELLOW, BLACK));
            scr_put(12, 6 + i * 2, t[i], i == sel ? ATTR(WHITE, RED) : ATTR(GRAY, BLACK));
        }
        pipe_put(23, 14, g_me.handle, sel == 4 ? RED : BLACK);
        scr_printf(8, 19, ATTR(DGRAY, BLACK), "Your terminal: %.56s", caps_describe());
        if (why) scr_put(8, 20, why, ATTR(YELLOW, BLACK));
        footer("Up/Down and Enter, or the letter   ~Q back");
        scr_flush();
        k = wait_key(MENU_IDLE_MS);
        if (k == KEY_UP) sel = (sel + 5) % 6;
        else if (k == KEY_DOWN) sel = (sel + 1) % 6;
        else if (k == KEY_ENTER || k == ' ' || k == KEY_LEFT || k == KEY_RIGHT) go = 1;
        else { for (i = 0; i < 6; i++) if (k == HOT[i]) { sel = i; go = 1; } if (!go) return; }
        if (!go) continue;
        if (sel == 0) next_display();
        else if (sel == 1) { g_snd.sound = g_prefs.sound = !g_prefs.sound; prefs_save(g_me.id); snd_apply(); }
        else if (sel == 2) { g_snd.music = g_prefs.music = !g_prefs.music; prefs_save(g_me.id); snd_apply(); snd_music(MUS_LOBBY); }
        else if (sel == 3) { g_prefs.mouse = !g_prefs.mouse; prefs_save(g_me.id); }
        else if (sel == 5) make_class();
        else if (!make_name()) return;
        snd_sfx(SFX_SELECT);
    }
}

/* ------------------------------------------------------------------ */
/*  The lobby.  He's in it.                                            */
/* ------------------------------------------------------------------ */
typedef struct { const char *word; int key; const char *hint; } BarItem;
static const BarItem BAR[] = {
    { "Go on", 'G', "The night you put aside. He kept your place." },
    { "New night", 'N', "" },
    { "Dailies", 'D', "A nightmare, a hunt and a curse. New ones every day." },
    { "Scores", 'S', "The names on the stones, here and on every BBS" },
    { "How to play", 'H', "How to stay alive. For a while." },
    { "Options", 'O', "Display, sound, music, mouse, your name, who you are" },
    { "Chat", 'C', "Talk with callers on other BBSes" },
    { "Quit", 'Q', "Back to the BBS. He knows where you live." },
};
#define BARS 8
static int s_bar, s_kept;                                   /* what's lit; there's a night put aside */
static long s_kept_score;
static int shown(int i) { return i == 0 ? s_kept : i == 6 ? anet_chat_enabled() : 1; }
static int bar_step(int i, int d) { do i = (i + BARS + d) % BARS; while (!shown(i)); return i; }
static const char *const TAUNT[] = {
    "\"You came back. They ALWAYS come back.\"", "\"I kept your seat warm. It's wet now.\"", "\"Somebody looked at your door last night. It was me.\"", "\"Don't turn around. Kidding. ...Do it.\"",
    "\"Every tooth in here used to be somebody's.\"", "\"Your mother called. I answered.\"", "\"I can smell the candy in your pockets. And the other thing. The fear.\"", "\"Want to see what's under the lid?\"",
    "\"I've been in your trunk since Tuesday.\"", "\"You have such CARVABLE cheeks.\"" };
static int s_taunt, s_night;
static const char *taunt(void) { return s_night ? g_holiday[s_night].taunt[s_taunt % 3] : TAUNT[s_taunt]; }
static void lobby_draw(int fresh)
{
    int i, p, b, c, x, n = 0;
    if (fresh) { caps_month(month_for(holiday_night())); st_still(lobby_picture(s_night), 19); }
    hot_clear(); no_footer();
    scr_fill(1, 20, 80, 5, ' ', ATTR(GRAY, BLACK));
    scr_center(20, taunt(), ATTR(month_now()->ink, BLACK));
    if (s_night) { char b[80]; snprintf(b, sizeof b, "%s   %s", g_holiday[s_night].name, g_holiday[s_night].hello); scr_center(21, b, ATTR(LRED, BLACK)); }
    for (i = 0; i < BARS; i++) if (shown(i)) n += (int)strlen(BAR[i].word) + 3;
    for (i = 0, x = 41 - n / 2; i < BARS; i++) if (shown(i)) {
        char w[24];
        int len = snprintf(w, sizeof w, " %s ", BAR[i].word);
        lit_word(x, 22, w, len, 2u, i == s_bar); hot_area(x, 22, len, 1, BAR[i].key); x += len + 1;
    }
    scr_center(23, BAR[s_bar].key == 'N' ? month_of(month_for(holiday_night()))->hint : BAR[s_bar].hint, ATTR(GRAY, BLACK));
    i = pipe_put(3, 24, g_me.handle, BLACK); scr_printf(4 + i, 24, ATTR(DGRAY, BLACK), "the %s", CLASS[g_me.cls].name);
    if (anet_chat_enabled() && anet_chat_counts(&p, &b, &c)) scr_printf(36, 24, ATTR(DGRAY, BLACK), "%d playing on %d BBSes, %d in chat", p, b, c);
    else if (s_kept) scr_printf(36, 24, ATTR(DGRAY, BLACK), "Night put aside at %ld", s_kept_score);
    scr_printf(68, 24, ATTR(DGRAY, BLACK), "PUMPKO %.5s", PUMPKO_VERSION);
    scr_flush();
}
/* before anything that reads the keys without term_key(): no more reports, and none on their way */
static void no_mouse(void) { if (g_prefs.mouse && term_mouse_ok()) { term_mouse(MOUSE_OFF); term_drain(1000, 0); } }
static int ask_new(void)                                    /* a night is put aside: it would be gone */
{
    int k;
    scr_fill(1, 20, 80, 5, ' ', ATTR(GRAY, BLACK)); hot_clear();
    scr_center(21, "A new night? The one you put aside is gone, then.", ATTR(WHITE, BLACK)); scr_center(23, "Y yes      N no", ATTR(YELLOW, BLACK));
    hot_area(33, 23, 6, 1, 'Y'); hot_area(43, 23, 5, 1, 'N'); term_pad_ask(1); scr_flush();
    do { k = wait_key(MENU_IDLE_MS); } while (k != 'Y' && k != 'N' && k != KEY_ESC && k != KEY_NONE);
    term_pad_ask(0);
    return k == 'Y';
}
static void lobby(void)
{
    uint64_t idle = term_now(), said = term_now();
    int fresh = 1;
    s_taunt = (int)(term_now() / 7 % (sizeof TAUNT / sizeof TAUNT[0]));
    while (term_online() && term_now() - idle < MENU_IDLE_MS) {
        int k, i;
        if (fresh) { s_night = holiday_tonight(); s_kept = story_saved(&s_kept_score); if (!shown(s_bar) || fresh == 1) s_bar = s_kept ? 0 : 1; }
        snd_music(MUS_LOBBY);
        if (!fresh && term_now() - said > 14000) {          /* he gets bored */
            said = term_now(); s_taunt = (s_taunt + 1) % (int)(sizeof TAUNT / sizeof TAUNT[0]);
            snd_at(SFX_LAUGH, 70);
            if (g_prefs.sound || caps_hd_on()) for (i = 0; i < 4; i++) { st_jolt(i & 1 ? -4 : 4, 0, -1, 0, 0); scr_flush(); term_sleep(50); }
            st_jolt(0, 0, -1, 0, 0);
        }
        lobby_draw(fresh); fresh = 0; mouse(MOUSE_HOVER);
        ui_hovers = 1; k = wait_key(3000); ui_hovers = 0;
        if (k == KEY_NONE) {                                /* a night cut short by a crash turns up a minute later */
            if (!s_kept && (s_kept = story_saved(&s_kept_score)) != 0) s_bar = 0;
            continue;
        }
        idle = term_now();
        if (k == KEY_HOVER) { int at = hot_at(g_mouse_x, g_mouse_y); for (i = 0; i < BARS; i++) if (shown(i) && BAR[i].key == at) s_bar = i; continue; }
        if (k == KEY_LEFT || k == KEY_UP) { s_bar = bar_step(s_bar, -1); snd_sfx(SFX_SELECT); continue; }
        if (k == KEY_RIGHT || k == KEY_DOWN) { s_bar = bar_step(s_bar, 1); snd_sfx(SFX_SELECT); continue; }
        if (k == KEY_ENTER || k == ' ') k = BAR[s_bar].key;
        if (k == 'G' && s_kept) { story_play(1); fresh = 1; }
        else if (k == 'N') { if (!s_kept || ask_new()) story_play(0); fresh = 1; }
        else if (k == 'D') { dailies(); fresh = 2; }
        else if (k == 'S') { show_scores(); fresh = 2; }
        else if (k == 'H' || k == '?') { show_help(); fresh = 2; }
        else if (k == 'O') { show_options(); fresh = 2; }
        else if (k == 'C' && anet_chat_enabled()) { scr_clear(ATTR(GRAY, BLACK)); scr_flush(); no_mouse(); anet_chat_room(); scr_invalidate(); fresh = 2; }
        else if (k == 'Q' || k == KEY_ESC) return;
        idle = said = term_now();
    }
}
static void goodbye(void)
{
    page(" LEAVING SO SOON? ");
    scr_center(8, "\"Drive safe,\" says somebody. From the back seat.", ATTR(month_now()->ink, BLACK));
    scr_center(11, "Back to", ATTR(GRAY, BLACK)); scr_center(12, g_bbs, ATTR(YELLOW, BLACK));
    scr_flush(); snd_music(MUS_NONE); snd_sfx(SFX_LAUGH); no_mouse(); term_sleep(1500);
    scr_clear(ATTR(GRAY, BLACK)); scr_flush();
}

static void before_exit(void)                               /* a dropped line and an expired time limit come here too */
{
    story_hang_up();
    anet_scores_stop();
    anet_chat_stop();
    term_pads_stop();
    snd_stop();
    term_hold_stop();
    caps_stop();
    term_shutdown();
}
int main(int argc, char *argv[])
{
    if (argc == 2 && (!strcmp(argv[1], "--version") || !strcmp(argv[1], "--pumpko-version"))) { printf("PUMPKO %s\nBuild marker: PUMPKO-%s\n", PUMPKO_VERSION, PUMPKO_VERSION); return 0; }
    go_home(argc, argv);
#ifndef _WIN32
    signal(SIGPIPE, SIG_IGN);                               /* a hang-up reads as lost carrier, it doesn't kill the door */
#endif
    make_dir("data"); make_dir("data/saves"); make_dir("data/players");
    cfg_load();
    if (argc == 2 && !strcmp(argv[1], "--setup")) return cfg_setup() || anet_scores_config(g_bbs) || anet_chat_config(g_bbs, "pumpko", -1);
    if (argc == 2 && !strcmp(argv[1], "--scores-config")) return anet_scores_config(g_bbs);
    if (argc == 2 && !strcmp(argv[1], "--chat-config")) return anet_chat_config(g_bbs, "pumpko", -1);
    fix_drop_file(argc, argv);
    od_parse_cmd_line(argc, argv);
    od_control.od_disable |= DIS_NAME_PROMPT | DIS_BPS_SETTING;
    snprintf(od_control.od_prog_name, sizeof od_control.od_prog_name, "PUMPKO");
    snprintf(od_control.od_prog_version, sizeof od_control.od_prog_version, "%s", PUMPKO_VERSION);
    od_init();
    drop_cleanup();
    { FILE *f = fopen(".pumpko-maintenance", "r"); if (f) { fclose(f); od_printf("PUMPKO is being updated. Please try again shortly.\n\r"); od_exit(0, FALSE); return 0; } }
    od_control.od_page_pausing = FALSE;
    od_control.od_inactivity = 0;                           /* our own idle timers */
    od_set_statusline(STATUS_NONE);
    { const char *id = od_get_user_id(); if (!me_load(id)) me_load(od_control.user_name[0] ? od_control.user_name : "unknown"); }
    od_control.od_before_exit = before_exit;
    prefs_load(g_me.id);
    term_init();
    caps_month(month_for(holiday_night()));
    caps_detect();
    caps_start(); term_pads_start();
    caps_set_color(g_prefs.colors);
    g_snd.sound = g_prefs.sound; g_snd.music = g_prefs.music;
    snd_start();
    if (g_me.known || make_name()) {
        if (!g_me.known) make_class();
        anet_scores_start();
        anet_chat_start(g_me.handle, g_me.id, "pumpko");
        if (term_online()) lobby();
        if (term_online()) goodbye();
    }
    od_exit(0, FALSE);
    return 0;
}
