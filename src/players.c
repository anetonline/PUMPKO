/* PUMPKO -- players and scores.  See players.h. */
#include "players.h"
#include "files.h"
#include "term.h"
#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#ifdef _WIN32
#include <process.h>
#include <windows.h>
#define getpid _getpid
#else
#include <dirent.h>
#include <unistd.h>
#endif
Me g_me;
char g_bbs[64] = "A BBS IN THE DARK";

void cfg_load(void)
{
    char b[8192], *p, *q;
    size_t n;
    FILE *f = fopen("pumpko.json", "rb");
    if (!f) return;
    n = fread(b, 1, sizeof b - 1, f); fclose(f); b[n] = 0;
    if (!(p = strstr(b, "\"bbs_name\"")) || !(p = strchr(p + 10, ':')) || !(p = strchr(p, '"')) || !(q = strchr(p + 1, '"'))) return;
    n = (size_t)(q - p - 1);
    if (n && n < sizeof g_bbs) { memcpy(g_bbs, p + 1, n); g_bbs[n] = 0; }
}

/* PUMPKO --setup: the BBS's name goes in pumpko.json, and the rest of that file stays */
int cfg_setup(void)
{
    char b[8192] = "", name[80], *p, *q;
    size_t n = 0;
    FILE *f = fopen("pumpko.json", "rb");
    if (f) { n = fread(b, 1, sizeof b - 1, f); fclose(f); b[n] = 0; }
    printf("PUMPKO's setup. Enter keeps what's in the brackets.\n\n");
    for (;;) {
        printf("Your BBS's name, 1 to 20 letters [%s]: ", g_bbs); fflush(stdout);
        if (!fgets(name, sizeof name, stdin)) return 1;
        for (n = strcspn(name, "\r\n"); n && name[n - 1] == ' '; n--) { }
        name[n] = 0;
        if (!n) { snprintf(name, sizeof name, "%.20s", g_bbs); n = strlen(name); }
        for (p = name; *p >= 32 && *p < 127 && *p != '"' && *p != '\\'; p++) { }
        if (n <= 20 && !*p) break;
        printf("Up to 20 plain letters, without \" and \\.\n");
    }
    if (!(f = fopen("pumpko.json.tmp", "wb"))) { printf("Can't write here. Run this as the account your BBS runs doors under.\n"); return 1; }
    if ((p = strstr(b, "\"bbs_name\"")) && (p = strchr(p + 10, ':')) && (p = strchr(p, '"')) && (q = strchr(p + 1, '"'))) fprintf(f, "%.*s%s%s", (int)(p + 1 - b), b, name, q);
    else fprintf(f, "{\n  \"bbs_name\": \"%s\"\n}\n", name);
    if (fclose(f) || !replace_file("pumpko.json.tmp", "pumpko.json")) { printf("Can't write pumpko.json.\n"); return 1; }
    snprintf(g_bbs, sizeof g_bbs, "%s", name);
    return 0;
}
static int pipe_at(const char *s) { return s[0] == '|' && isdigit((unsigned char)s[1]) && isdigit((unsigned char)s[2]) ? (s[1] - '0') * 10 + s[2] - '0' : -1; }
int pipe_len(const char *s) { int n = 0; while (*s) if (pipe_at(s) >= 0) s += 3; else { n++; s++; } return n; }
int pipe_put(int x, int y, const char *s, int bg)
{
    int c = WHITE, n = 0, k;
    while (*s) if ((k = pipe_at(s)) >= 0) { if (k < 16) c = k == bg ? DGRAY : k; s += 3; } else { scr_putc(x + n++, y, (unsigned char)*s++, ATTR(c, bg)); }
    return n;
}
void pipe_plain(char *out, unsigned n, const char *s)
{
    unsigned j = 0;
    while (*s && j + 1 < n) if (pipe_at(s) >= 0) s += 3; else { unsigned char c = (unsigned char)*s++; out[j++] = c >= 32 && c < 127 && c != '|' && c != '\\' ? (char)c : '_'; }
    out[j] = 0;
}

/* the same number 1.x and 2.0 made of the caller, so everybody is still who they were */
int me_load(const char *caller_id)
{
    unsigned long long h = 14695981039346656037ULL;
    const unsigned char *p;
    char line[256];
    FILE *f;
    memset(&g_me, 0, sizeof g_me);
    if (!caller_id || !*caller_id) return 0;
    for (p = (const unsigned char *)caller_id; *p; p++) { h ^= *p; h *= 1099511628211ULL; }
    snprintf(g_me.id, sizeof g_me.id, "%s", caller_id);
    snprintf(g_me.file, sizeof g_me.file, "data/profile-%08lx%08lx.tsv", (unsigned long)(h >> 32), (unsigned long)(h & 0xffffffffUL));
    if (!(f = fopen(g_me.file, "r"))) return 1;
    if (fgets(line, sizeof line, f) && sscanf(line, "%120[^\t]\t%d\t%d", g_me.handle, &g_me.gender, &g_me.cls) == 3 && g_me.cls >= 0 && g_me.cls < 5 && pipe_len(g_me.handle) > 0) g_me.known = 1;
    else g_me.cls = g_me.gender = 0;
    fclose(f);
    return 1;
}
int me_save(void)
{
    char tmp[100];
    FILE *f;
    if (!g_me.file[0]) return 0;
    snprintf(tmp, sizeof tmp, "%s.%d.tmp", g_me.file, (int)getpid());
    if (!(f = fopen(tmp, "w"))) return 0;
    fprintf(f, "%s\t%d\t%d\n", g_me.handle, g_me.gender, g_me.cls);
    if (fclose(f)) { remove(tmp); return 0; }
    g_me.known = 1;
    return replace_file(tmp, g_me.file);
}

static int same_name(const char *a, const char *b)
{
    char x[128], y[128];
    const char *p = x, *q = y;
    pipe_plain(x, sizeof x, a); pipe_plain(y, sizeof y, b);
    for (;;) {                                               /* spaces don't either */
        while (*p == ' ') p++;
        while (*q == ' ') q++;
        if (tolower((unsigned char)*p) != tolower((unsigned char)*q)) return 0;
        if (!*p) return 1;
        p++; q++;
    }
}
static int his(const char *file, const char *handle)
{
    char path[300], line[256], name[128];
    FILE *f;
    size_t n = strlen(file);
    int yes = 0;
    if (strncmp(file, "profile-", 8) || n < 4 || strcmp(file + n - 4, ".tsv") || !strcmp(file, g_me.file + 5)) return 0;
    snprintf(path, sizeof path, "data/%.280s", file);
    if (!(f = fopen(path, "r"))) return 0;
    if (fgets(line, sizeof line, f) && sscanf(line, "%120[^\t]", name) == 1) yes = same_name(name, handle);
    fclose(f);
    return yes;
}
int name_taken(const char *handle)
{
    int yes = 0;
#ifdef _WIN32
    WIN32_FIND_DATAA e;
    HANDLE d = FindFirstFileA("data\\profile-*.tsv", &e);
    if (d == INVALID_HANDLE_VALUE) return 0;
    do yes = his(e.cFileName, handle); while (!yes && FindNextFileA(d, &e));
    FindClose(d);
#else
    DIR *d = opendir("data");
    struct dirent *e;
    if (!d) return 0;
    while (!yes && (e = readdir(d))) yes = his(e->d_name, handle);
    closedir(d);
#endif
    return yes;
}

long utc_today(void)
{
    time_t t = time(NULL);
    struct tm *tm = gmtime(&t);
#if defined(PK_DEV) || defined(PK_DATE)          /* test programs only, like holiday_night() */
    { const char *e = getenv("PUMPKO_DAY"); if (e) return atol(e); }
#endif
    return tm ? (tm->tm_year + 1900) * 10000L + (tm->tm_mon + 1) * 100L + tm->tm_mday : 0;
}

/* a row into its place, one for each name */
static int seat(Hall *h, int n, int max, long score, const char *name, const char *what)
{
    int i;
    for (i = 0; i < n && strcmp(h[i].name, name); i++) { }
    if (i < n) { if (h[i].score >= score) return n; memmove(h + i, h + i + 1, (size_t)(n - i - 1) * sizeof *h); n--; }
    for (i = 0; i < n && h[i].score >= score; i++) { }
    if (i >= max) return n;
    memmove(h + i + 1, h + i, (size_t)((n < max ? n : max - 1) - i) * sizeof *h);
    h[i].score = score; snprintf(h[i].name, sizeof h[i].name, "%s", name); snprintf(h[i].what, sizeof h[i].what, "%s", what);
    return n < max ? n + 1 : n;
}
/* scores3.tsv: board, day, score, name, what.  However many lines there are, all are read. */
int hall_load(int board, long day, Hall *h, int max)
{
    FILE *f = fopen("data/scores3.tsv", "r");
    char line[256], name[32], what[24];
    int n = 0, b;
    long d, s;
    if (!f) return 0;
    while (fgets(line, sizeof line, f)) {
        what[0] = 0;
        if (sscanf(line, "%d\t%ld\t%ld\t%31[^\t\n]\t%23[^\t\n]", &b, &d, &s, name, what) >= 4 && b == board && (!day || d == day)) n = seat(h, n, max, s, name, what);
    }
    fclose(f);
    return n;
}
int hall_record(int board, long score, const char *what, long day)
{
    char name[32];
    Hall h[HALL];
    void *lock;
    FILE *f;
    int n, i;
    if (score <= 0) return 0;
    pipe_plain(name, sizeof name, g_me.handle);
    make_dir("data");
    lock = lock_file("data/scores3.lock");                  /* the system lets go of it if the door dies: none is ever left behind */
    if ((f = fopen("data/scores3.tsv", "a"))) { fprintf(f, "%d\t%ld\t%ld\t%s\t%s\n", board, day ? day : utc_today(), score, name, what); fclose(f); }
    n = hall_load(board, day, h, HALL);
    if (lock) unlock_file(lock);
    for (i = 0; i < n; i++) if (h[i].score == score && !strcmp(h[i].name, name)) return i + 1;
    return 0;
}
int hall_classic(int daily, Hall *h, int max)
{
    FILE *f = fopen(daily ? "data/daily.tsv" : "data/story.tsv", "r");
    char line[256], date[32], name[64], what[24];
    int n = 0, points, stage;
    if (!f) return 0;
    while (fgets(line, sizeof line, f)) if (sscanf(line, "%31[^\t]\t%63[^\t]\t%d\t%d", date, name, &points, &stage) == 4) { name[31] = 0; snprintf(what, sizeof what, "stage %d", stage); n = seat(h, n, max, points, name, what); }
    fclose(f);
    return n;
}

/* ------------------------------------------------------------------ */
/*  One try a day: data/players/<id>-daily.txt, "which day state score" */
/* ------------------------------------------------------------------ */
typedef struct { long day; int state; long score; } Try;
static void tries_path(char *out, size_t n)
{
    unsigned h = 2166136261u;
    const char *s;
    for (s = g_me.id; *s; s++) h = (h ^ (unsigned char)*s) * 16777619u;
    snprintf(out, n, "data/players/%08x-daily.txt", h);
}
static void tries_read(Try t[2])
{
    char path[64], line[80];
    FILE *f;
    int w, st;
    long d, s;
    memset(t, 0, 2 * sizeof *t);
    tries_path(path, sizeof path);
    if (!(f = fopen(path, "r"))) return;
    while (fgets(line, sizeof line, f)) if (sscanf(line, "%d %ld %d %ld", &w, &d, &st, &s) == 4 && w >= 0 && w < 2) { t[w].day = d; t[w].state = st; t[w].score = s; }
    fclose(f);
}
static int tries_write(const Try t[2])
{
    char path[64], tmp[100];
    FILE *f;
    int i;
    make_dir("data"); make_dir("data/players");
    tries_path(path, sizeof path); snprintf(tmp, sizeof tmp, "%s.%d.tmp", path, (int)getpid());
    if (!(f = fopen(tmp, "w"))) return 0;
    for (i = 0; i < 2; i++) fprintf(f, "%d %ld %d %ld\n", i, t[i].day, t[i].state, t[i].score);
    if (fclose(f)) { remove(tmp); return 0; }
    return replace_file(tmp, path);
}
int daily_state(int which, long day, long *score)
{
    Try t[2];
    tries_read(t);
    if (score) *score = t[which].day == day ? t[which].score : 0;
    return t[which].day == day ? t[which].state : DAILY_FREE;
}
int daily_begin(int which, long day)
{
    Try t[2];
    void *lock;
    int ok;
    make_dir("data");
    lock = lock_file("data/daily3.lock");
    tries_read(t);
    ok = t[which].day != day;
    if (ok) { t[which].day = day; t[which].state = DAILY_BEGUN; t[which].score = 0; ok = tries_write(t); }
    if (lock) unlock_file(lock);
    return ok;
}
void daily_done(int which, long day, long score)
{
    Try t[2];
    void *lock = lock_file("data/daily3.lock");
    tries_read(t);
    if (t[which].day <= day) { t[which].day = day; t[which].state = DAILY_DONE; t[which].score = score; tries_write(t); }
    if (lock) unlock_file(lock);
}
