/* PUMPKO -- walking around in the dark.  See world.h. */
#include "world.h"
#include "holiday.h"
#include <stdlib.h>
#include <string.h>
#define STEP 5                          /* ticks from tile to tile */
#define NEVER 1000000
static const int DX[4] = { 0, 1, 0, -1 }, DY[4] = { -1, 0, 1, 0 };
#define DOOR_X (RW / 2)                 /* doorways are two tiles wide, in the middle */
#define DOOR_Y (RH / 2)

uint32_t pk_rand(uint32_t *s) { uint32_t x = *s ? *s : 2463534242u; x ^= x << 13; x ^= x >> 17; x ^= x << 5; return *s = x; }
static int roll(World *w, int n) { return (int)((pk_rand(&w->rng) >> 4) % (uint32_t)n); }
static int inside(int x, int y) { return x >= 0 && x < RW && y >= 0 && y < RH; }
static int doorway(int x, int y) { return ((y == 0 || y == RH - 1) && (x == DOOR_X || x == DOOR_X - 1)) || ((x == 0 || x == RW - 1) && (y == DOOR_Y || y == DOOR_Y - 1)); }
static int next_room(int r, int d) { int x = r % 3 + DX[d], y = r / 3 + DY[d]; return x < 0 || x > 2 || y < 0 || y > 2 ? -1 : y * 3 + x; }

/* ------------------------------------------------------------------ */
/*  Building a stage                                                   */
/* ------------------------------------------------------------------ */
/* how far every tile of a room is from (x, y) on foot; -1: can't get there */
static void flood(uint8_t t[RH][RW], int x, int y, short far[RH][RW])
{
    int q[RW * RH], n = 0, i, d;
    memset(far, -1, sizeof(short) * RH * RW);
    far[y][x] = 0; q[n++] = y * RW + x;
    for (i = 0; i < n; i++) for (d = 0; d < 4; d++) {
        int X = q[i] % RW + DX[d], Y = q[i] / RW + DY[d];
        if (inside(X, Y) && far[Y][X] < 0 && T_WALKABLE(t[Y][X])) { far[Y][X] = (short)(far[q[i] / RW][q[i] % RW] + 1); q[n++] = Y * RW + X; }
    }
}
static int beside(short far[RH][RW], int x, int y) { int d; for (d = 0; d < 4; d++) if (inside(x + DX[d], y + DY[d]) && far[y + DY[d]][x + DX[d]] >= 0) return 1; return 0; }
static int whole(uint8_t t[RH][RW], unsigned doors)
{
    static const int EX[4] = { DOOR_X, RW - 1, DOOR_X, 0 }, EY[4] = { 0, DOOR_Y, RH - 1, DOOR_Y };
    short far[RH][RW];
    int d, x, y, first = -1;
    for (d = 0; d < 4 && first < 0; d++) if (doors >> d & 1) first = d;
    if (first < 0) return 0;
    flood(t, EX[first], EY[first], far);
    for (d = 0; d < 4; d++) if (doors >> d & 1 && far[EY[d]][EX[d]] < 0) return 0;
    for (y = 1; y < RH - 1; y++) for (x = 1; x < RW - 1; x++) {
        if (T_WALKABLE(t[y][x])) { if (far[y][x] < 0) return 0; }
        else if (t[y][x] >= T_CHEST && !beside(far, x, y)) return 0;
    }
    return 1;
}
static void put_things(World *w, int r, int tile, int n)
{
    int tries;
    for (tries = 0; n > 0 && tries < 400; tries++) {
        int x = 1 + roll(w, RW - 2), y = 1 + roll(w, RH - 2), was = w->tile[r][y][x], dx = abs(x * 2 + 1 - DOOR_X * 2), dy = abs(y * 2 + 1 - DOOR_Y * 2);
        if (was != T_GROUND && was != T_GROUND2) continue;
        if (!T_WALKABLE(tile) && (dx < 3 || dy < 3) && (x < 3 || y < 3 || x > RW - 4 || y > RH - 4)) continue;       /* not in front of a door */
        w->tile[r][y][x] = (uint8_t)tile;
        if (!T_WALKABLE(tile) && !whole(w->tile[r], w->door[r])) { w->tile[r][y][x] = (uint8_t)was; continue; }
        n--;
    }
}
static void maze(World *w, int r)
{
    /* rows of corn with gaps: a comb of walls, then the room is made whole */
    int x, y, tries;
    for (x = 3; x < RW - 3; x += 3) { int gap = 1 + roll(w, RH - 2), gap2 = 1 + roll(w, RH - 2); for (y = 1; y < RH - 1; y++) if (y != gap && y != gap2 && abs(y * 2 + 1 - RH) > 1) w->tile[r][y][x] = T_WALL2; }
    for (tries = 0; tries < 300 && !whole(w->tile[r], w->door[r]); tries++) { x = 1 + roll(w, RW - 2); y = 1 + roll(w, RH - 2); if (w->tile[r][y][x] == T_WALL2) w->tile[r][y][x] = T_GROUND; }
}
static void bare_room(World *w, int r)
{
    int x, y;
    for (y = 0; y < RH; y++) for (x = 0; x < RW; x++) {
        int edge = x == 0 || y == 0 || x == RW - 1 || y == RH - 1, d = y == 0 ? DIR_UP : y == RH - 1 ? DIR_DOWN : x == 0 ? DIR_LEFT : DIR_RIGHT;
        w->tile[r][y][x] = !edge ? (roll(w, 5) ? T_GROUND : T_GROUND2) : doorway(x, y) && w->door[r] >> d & 1 ? T_PATH : T_WALL;
    }
}
static void add_monster(World *w, int room, int kind, int near_hero_ok)
{
    int i, tries;
    for (i = 0; i < MONSTERS && w->m[i].kind; i++) { }
    if (i == MONSTERS) return;
    for (tries = 0; tries < 200; tries++) {
        int x = 1 + roll(w, RW - 2), y = 1 + roll(w, RH - 2), k, taken = 0;
        if (w->tile[room][y][x] > T_TRAP) continue;
        if (!near_hero_ok && room == w->room && abs(x - w->x) + abs(y - w->y) < 6) continue;
        for (k = 0; k < MONSTERS; k++) if (w->m[k].kind && w->m[k].room == room && w->m[k].x == x && w->m[k].y == y) taken = 1;
        if (taken) continue;
        memset(&w->m[i], 0, sizeof w->m[i]);
        w->m[i].kind = (uint8_t)kind; w->m[i].room = (uint8_t)room; w->m[i].x = (uint8_t)x; w->m[i].y = (uint8_t)y; w->m[i].dir = (uint8_t)roll(w, 4);
        w->m[i].hp = (uint8_t)(kind == M_SKITTER ? 1 : kind == M_LURKER ? 2 : 3 + w->stage / 3); w->m[i].slow = (uint8_t)(10 + roll(w, 20)); w->m[i].awake = w->night == NIGHT_VALENTINE;      /* love at first sight */
        return;
    }
}
static int pick_monster(World *w) { int n = roll(w, 10), s = w->stage; return n < 6 - s / 3 ? M_SKITTER : n < 8 ? M_LURKER : M_SHAMBLER; }
static int far_room(World *w, int from)
{
    int far[ROOMS], q[ROOMS], n = 0, i, d;
    for (i = 0; i < ROOMS; i++) far[i] = -1;
    far[from] = 0; q[n++] = from;
    for (i = 0; i < n; i++) for (d = 0; d < 4; d++) if (w->door[q[i]] >> d & 1) { int k = next_room(q[i], d); if (far[k] < 0) { far[k] = far[q[i]] + 1; q[n++] = k; } }
    return q[n - 1];
}
static void lay_out(World *w, int rooms)
{
    int r = roll(w, ROOMS), n = 1, tries;
    memset(w->door, 0, sizeof w->door); memset(w->seen, 0, sizeof w->seen);
    w->start = r;
    { uint8_t in[ROOMS] = { 0 };
      in[r] = 1;
      while (n < rooms) {
          int a = roll(w, ROOMS), d = roll(w, 4), b = next_room(a, d);
          if (!in[a] || b < 0 || in[b]) continue;
          w->door[a] |= (uint8_t)(1 << d); w->door[b] |= (uint8_t)(1 << (d ^ 2)); in[b] = 1; n++;
      }
      for (tries = 0; tries < 6; tries++) {                /* a loop or two: ways to run */
          int a = roll(w, ROOMS), d = roll(w, 4), b = next_room(a, d);
          if (b >= 0 && in[a] && in[b]) { w->door[a] |= (uint8_t)(1 << d); w->door[b] |= (uint8_t)(1 << (d ^ 2)); }
      } }
}
static void clear_stage(World *w)
{
    memset(w->m, 0, sizeof w->m); memset(&w->shot, 0, sizeof w->shot); memset(&w->p, 0, sizeof w->p); memset(w->tile, T_WALL, sizeof w->tile);
    w->ev = 0; w->tick = 0; w->dir = DIR_DOWN; w->slide = w->swing = w->throwing = w->hidden = 0; w->safe = TICKS; w->keys = 0; w->next_wave = NEVER; w->wave = 0; w->escapes = 0;
    w->p.clock = TICKS * (75 - w->stage * 3 + roll(w, 25));
    if (w->night == NIGHT_HALLOWEEN) w->p.clock /= 2;
}
/* where nobody walked yet and everything still has to be reachable */
static void one_of(World *w, int room, int tile) { put_things(w, room, tile, 1); }
static void furnish(World *w, int r, int theme)
{
    if (theme == 3 && r != w->start && roll(w, 3)) maze(w, r);
    put_things(w, r, T_TREE, 3 + roll(w, 4)); put_things(w, r, T_PROP, 2 + roll(w, 4)); put_things(w, r, T_PROP2, 1 + roll(w, 3));
    put_things(w, r, T_TRAP, roll(w, 3) + w->stage / 3); put_things(w, r, T_CANDY, 1 + roll(w, 3));
    if (roll(w, 3)) one_of(w, r, T_HIDE);
    if (!roll(w, 3) || (w->night == NIGHT_NEWYEAR && roll(w, 3))) one_of(w, r, T_OIL);
}
static int has(const World *w, int room, int tile) { int x, y; for (y = 0; y < RH; y++) for (x = 0; x < RW; x++) if (w->tile[room][y][x] == tile) return 1; return 0; }
void world_stage(World *w, int stage, uint32_t seed)
{
    int rooms = 5 + (stage > 1) + (stage > 3) + (stage > 5), r, i, others[ROOMS], n;
    do {
        w->rng = seed ? seed : 1; seed = seed * 1664525u + 1013904223u;
        w->stage = stage; w->hunt = 0;
        clear_stage(w);
        lay_out(w, rooms);
        w->room = w->start; w->x = DOOR_X; w->y = DOOR_Y; w->seen[w->start] = 1;
        w->gate_room = far_room(w, w->start);
        for (r = n = 0; r < ROOMS; r++) if (w->door[r]) { bare_room(w, r); if (r != w->start && r != w->gate_room) others[n++] = r; }
        w->tile[w->start][DOOR_Y][DOOR_X] = T_PATH;
        for (r = 0; r < ROOMS; r++) if (w->door[r]) furnish(w, r, stage);
        w->tile[w->start][DOOR_Y][DOOR_X] = T_PATH;
        one_of(w, w->start, T_TRUNK); one_of(w, w->start, T_HIDE); one_of(w, w->gate_room, T_GATE); one_of(w, w->gate_room, T_HIDE);
        /* the seal's key is behind the riddle; the rest is worth the walk */
        for (i = n - 1; i > 0; i--) { int k = roll(w, i + 1), t = others[i]; others[i] = others[k]; others[k] = t; }
        one_of(w, others[0], T_SHRINE);
        for (i = 0; i < 3 + stage / 3 + (w->night == NIGHT_CHRISTMAS ? 4 : 0); i++) one_of(w, others[i % n], T_CHEST);
        for (i = 0; i < 2; i++) one_of(w, others[(i + 1) % n], T_CRACK);
        one_of(w, others[n - 1], T_CLUE); one_of(w, others[n / 2], T_HEART);
    } while (!world_reaches(w) || !has(w, w->start, T_TRUNK) || !has(w, w->gate_room, T_GATE) || !has(w, others[0], T_SHRINE));
    for (r = 0; r < ROOMS; r++) if (w->door[r] && r != w->start) for (i = 1 + roll(w, 2) + (stage + 1) / 3; i > 0; i--) add_monster(w, r, pick_monster(w), 0);
    if (w->night == NIGHT_WALPURGIS) for (r = 0; r < ROOMS; r++) if (w->door[r] && r != w->start) add_monster(w, r, M_SKITTER, 0);
}
void world_hunt(World *w, uint32_t seed)
{
    int r;
    do {
        w->rng = seed ? seed : 1; seed = seed * 1664525u + 1013904223u;
        w->stage = 2; w->hunt = 1;
        clear_stage(w); lay_out(w, 4);
        w->room = w->start; w->x = DOOR_X; w->y = DOOR_Y; w->seen[w->start] = 1; w->gate_room = -1;
        for (r = 0; r < ROOMS; r++) if (w->door[r]) { bare_room(w, r); if (r == w->start) w->tile[r][DOOR_Y][DOOR_X] = T_PATH; furnish(w, r, 2); one_of(w, r, T_HIDE); }
    } while (!world_reaches(w));
    w->next_wave = TICKS * 3; w->p.clock = TICKS * 40;
}
int world_reaches(const World *w)
{
    int r; uint8_t t[RH][RW];
    for (r = 0; r < ROOMS; r++) if (w->door[r]) { memcpy(t, w->tile[r], sizeof t); if (!whole(t, w->door[r])) return 0; }
    return T_WALKABLE(w->tile[w->start][DOOR_Y][DOOR_X]);
}
void world_hero(World *w, int cls, int month)
{
    memset(w, 0, sizeof *w);
    w->cls = cls; w->month = month;
    w->hp = w->hp_max = cls == WARDEN ? 120 : 100;
    w->oil = 100; w->candy = cls == ALCHEMIST ? 14 : 6; w->flares = cls == WARDEN ? 2 : 1; w->clues = cls == MEDIUM_; w->blade = 1 + (cls == CARVER); w->tonics = 1 + (cls == ALCHEMIST);
}

/* ------------------------------------------------------------------ */
/*  Light                                                              */
/* ------------------------------------------------------------------ */
int world_radius(const World *w) { return w->hidden ? 1 : w->oil > 50 ? 4 : w->oil > 15 ? 3 : 2; }
int world_light(const World *w, int x, int y)
{
    int dx = abs(x - w->x), dy = abs(y - w->y), d = dx * dx + dy * dy, r = world_radius(w);
    if (d <= r * r - r + 1) return 2;
    return d <= (r + 1) * (r + 1) + 1;
}

/* ------------------------------------------------------------------ */
/*  Things that happen                                                 */
/* ------------------------------------------------------------------ */
/* A special night never pays more POINTS: it's the BBS's clock that says which
 * night it is, and story scores go to everybody.  It pays in candy, oil, health. */
static void points(World *w, int n) { w->score += n; }
static void heal(World *w, int n) { w->hp += n; if (w->hp > w->hp_max) w->hp = w->hp_max; }
/* getting away from him pays twice a stage (or wave): hiding all night doesn't */
static void escaped(World *w, int n) { if (w->escapes < 2) { w->escapes++; points(w, n); if (w->night == NIGHT_FRIDAY) heal(w, 20); } }
static void hurt(World *w, int n)
{
    if (w->safe > 0) return;
    n -= w->armor * 2;
    w->hp -= n < 2 ? 2 : n; w->safe = TICKS; w->ev |= EV_HURT;
    if (w->hp <= 0) { w->hp = 0; w->ev |= EV_DEAD; }
}
static void get(World *w, int what)
{
    w->found = what;
    switch (what) {
    case FOUND_CANDY: { int c = 4 + roll(w, 5); w->candy += w->night == NIGHT_HALLOWEEN || w->night == NIGHT_APRIL ? c * 2 : c; } break;
    case FOUND_OIL: w->oil += 45; if (w->oil > 100) w->oil = 100; break;
    case FOUND_HEART: heal(w, 30); break;
    case FOUND_FLARE: w->flares++; break;
    case FOUND_KEY: w->keys++; break;
    case FOUND_CLUE: w->clues++; break;
    }
}
static void open_chest(World *w, int x, int y)
{
    int n = roll(w, 10);
    w->tile[w->room][y][x] = T_OPENED; w->chests++; points(w, w->night == NIGHT_CHRISTMAS ? 20 : 40); w->ev |= EV_CHEST;
    if (n == 9 || (n >= 7 && w->night == NIGHT_CHRISTMAS)) { w->found = FOUND_BITE; hurt(w, 8 + w->stage); }           /* it had teeth */
    else get(w, n < 4 ? FOUND_CANDY : n < 6 ? FOUND_OIL : n < 8 ? FOUND_HEART : FOUND_FLARE);
}
static int monster_at(const World *w, int x, int y) { int i; for (i = 0; i < MONSTERS; i++) if (w->m[i].kind && w->m[i].room == w->room && w->m[i].x == x && w->m[i].y == y) return i; return -1; }
static void strike(World *w, int i, int n)
{
    Monster *m = &w->m[i];
    m->awake = 1; m->hurt = 6; w->ev |= EV_HIT;
    if (m->hp > n) { m->hp = (uint8_t)(m->hp - n); m->stun = 14; return; }
    points(w, m->kind == M_SHAMBLER ? 60 : m->kind == M_LURKER ? 45 : w->night == NIGHT_WALPURGIS ? 12 : 25); w->kills++;
    if (w->night == NIGHT_NEWYEAR) heal(w, 3);
    if (w->night == NIGHT_WALPURGIS && m->kind == M_SKITTER) w->candy++;
    w->ev |= EV_KILL;
    if (!roll(w, 3) && w->tile[m->room][m->y][m->x] <= T_GROUND2) w->tile[m->room][m->y][m->x] = (uint8_t)(roll(w, 4) ? w->night == NIGHT_VALENTINE && !roll(w, 3) ? T_HEART : T_CANDY : T_OIL);
    m->kind = M_NONE;
}
static int use(World *w, int x, int y)                      /* walked into, or Space in front of it */
{
    int t = w->tile[w->room][y][x];
    if (t == T_CHEST) open_chest(w, x, y);
    else if (t == T_HIDE) { w->hidden = 1; w->ev |= EV_HIDE; w->slide = STEP; }
    else if (t == T_SHRINE) w->ev |= EV_SHRINE;
    else if (t == T_TRUNK) w->ev |= EV_TRUNK;
    else if (t == T_GATE) w->ev |= w->keys ? EV_GATE : EV_LOCKED;
    else return 0;
    return 1;
}
static void swing(World *w)
{
    int x = w->x + DX[w->dir], y = w->y + DY[w->dir], i, side;
    if (inside(x, y) && use(w, x, y)) return;
    w->swing = 7; w->ev |= EV_SWING;
    if (inside(x, y) && w->tile[w->room][y][x] == T_CRACK) {
        w->tile[w->room][y][x] = T_GROUND; w->secrets++; points(w, 150); w->ev |= EV_SECRET;
        get(w, roll(w, 2) ? FOUND_FLARE : FOUND_CANDY);
        return;
    }
    for (side = -1; side <= 1; side++) {                  /* the Carver's wide cut */
        if (side && w->cls != CARVER) continue;
        i = monster_at(w, x + (DX[w->dir] ? 0 : side), y + (DY[w->dir] ? 0 : side));
        if (i >= 0) strike(w, i, w->blade);
    }
}
static void enter(World *w, int d)
{
    int r = next_room(w->room, d);
    w->room = r;
    if (d == DIR_UP) w->y = RH - 1; else if (d == DIR_DOWN) w->y = 0; else if (d == DIR_LEFT) w->x = RW - 1; else w->x = 0;
    w->slide = 0; w->shot.live = 0; w->ev |= EV_ROOM; w->safe = w->safe > TICKS / 2 ? w->safe : TICKS / 2;
    if (!w->seen[r]) { w->seen[r] = 1; points(w, 20); }
    if (w->p.state == PK_HUNTING) { w->p.x = w->x; w->p.y = w->y; w->p.lost = 0; w->p.slide = 0; w->p.stun = TICKS * 3 / 2; }      /* he comes in after you */
}
static void pick_up(World *w)
{
    uint8_t *t = &w->tile[w->room][w->y][w->x];
    switch (*t) {
    case T_CANDY: if (w->night == NIGHT_APRIL && !roll(w, 4)) { *t = T_GROUND; w->ev |= EV_FAKE; w->safe = 0; hurt(w, 4); break; }
        w->candy += 1 + (w->cls == ALCHEMIST); points(w, 5); w->ev |= EV_GOT; w->found = FOUND_CANDY; *t = T_GROUND; break;
    case T_OIL: get(w, FOUND_OIL); w->ev |= EV_GOT; *t = T_GROUND; break;
    case T_HEART: get(w, FOUND_HEART); w->ev |= EV_GOT; *t = T_GROUND; break;
    case T_CLUE: get(w, FOUND_CLUE); points(w, 50); w->ev |= EV_GOT; *t = T_GROUND; break;
    case T_TRAP: *t = T_SPRUNG; w->ev |= EV_TRAP; w->safe = 0; hurt(w, 7 + w->stage); break;
    }
}
static void walk(World *w, int d)
{
    int x = w->x + DX[d], y = w->y + DY[d], t;
    w->dir = d;
    if (w->hidden) { w->hidden = 0; w->slide = STEP; return; }          /* out of the hay: back where you stood */
    if (!inside(x, y)) { if (w->door[w->room] >> d & 1) enter(w, d); return; }
    t = w->tile[w->room][y][x];
    if (T_WALKABLE(t)) {
        int i = monster_at(w, x, y);
        if (i >= 0) { hurt(w, 6 + w->stage); w->m[i].awake = 1; return; }
        w->x = x; w->y = y; w->slide = w->cls == SCOUT ? STEP - 1 : STEP; w->ev |= EV_STEP;
        pick_up(w);
    } else use(w, x, y);
}
void world_solved(World *w, int right)
{
    int x = w->x + DX[w->dir], y = w->y + DY[w->dir];
    if (!inside(x, y) || w->tile[w->room][y][x] != T_SHRINE) return;
    if (right) { w->tile[w->room][y][x] = T_BROKEN; w->solved++; points(w, 125); get(w, FOUND_KEY); }
    else { w->safe = 0; hurt(w, 12); }                                   /* the seal stays: think again */
}

/* ------------------------------------------------------------------ */
/*  Monsters                                                           */
/* ------------------------------------------------------------------ */
static int monster_go(World *w, Monster *m, int d)
{
    int x = m->x + DX[d], y = m->y + DY[d], t;
    m->dir = (uint8_t)d;
    if (x < 1 || y < 1 || x > RW - 2 || y > RH - 2) return 0;
    t = w->tile[m->room][y][x];
    if (!T_WALKABLE(t) || monster_at(w, x, y) >= 0) return 0;
    if (x == w->x && y == w->y) { if (!w->hidden) hurt(w, (m->kind == M_SHAMBLER ? 12 : m->kind == M_LURKER ? 10 : 6) + w->stage); return 0; }
    m->x = (uint8_t)x; m->y = (uint8_t)y;
    return 1;
}
/* the way from (x, y) toward the hero, round what's in the way */
static int toward(World *w, int x, int y, int ghost)
{
    short far[RH][RW];
    int d, best = -1, least = NEVER;
    if (ghost) memset(far, 0, sizeof far); else flood(w->tile[w->room], w->x, w->y, far);
    for (d = 0; d < 4; d++) {
        int X = x + DX[d], Y = y + DY[d], n;
        if (!inside(X, Y) || far[Y][X] < 0) continue;
        n = ghost ? abs(X - w->x) + abs(Y - w->y) : far[Y][X];
        if (n < least) { least = n; best = d; }
    }
    return best;
}
static void monsters(World *w)
{
    int i;
    for (i = 0; i < MONSTERS; i++) {
        Monster *m = &w->m[i];
        int away, d;
        if (!m->kind || m->room != w->room) continue;
        if (m->hurt) m->hurt--;
        if (m->slide) m->slide--;
        if (m->stun) { m->stun--; continue; }
        if (m->slow) { m->slow--; continue; }
        away = abs(m->x - w->x) + abs(m->y - w->y);
        if (m->kind == M_LURKER && !m->awake) { if (away <= 3 && !w->hidden) { m->awake = 1; m->slow = 12; w->ev |= EV_LUNGE; } continue; }
        if (away <= (m->kind == M_SHAMBLER ? 9 : 6) && !w->hidden) m->awake = 1;
        if (w->hidden && !roll(w, 3)) m->awake = 0;
        d = m->awake && !w->hidden && (m->kind != M_SKITTER || roll(w, 4)) ? toward(w, m->x, m->y, 0) : roll(w, 4);
        if (d < 0) d = roll(w, 4);
        if (monster_go(w, m, d)) m->slide = (uint8_t)(m->kind == M_SKITTER ? 6 : m->kind == M_LURKER ? 5 : 10);
        m->slow = (uint8_t)(m->kind == M_SKITTER ? (m->awake ? 9 : 22) + roll(w, 5) : m->kind == M_LURKER ? 11 : m->awake ? 16 : 34);
    }
}
static void pumpko(World *w)
{
    Stalker *p = &w->p;
    int d;
    if (p->slide > 0) p->slide--;
    switch (p->state) {
    case PK_AWAY:
        if (--p->clock > 0) return;
        p->state = PK_NEAR; p->clock = TICKS * 4; w->ev |= EV_NEAR;       /* the heartbeat: you have a moment */
        return;
    case PK_NEAR:
        if (--p->clock > 0) return;
        if (w->hidden) { p->state = PK_LEAVING; p->clock = TICKS * 3; escaped(w, 60); return; }        /* he looks around, and goes */
        { static const int EX[4] = { DOOR_X, RW - 1, DOOR_X, 0 }, EY[4] = { 0, DOOR_Y, RH - 1, DOOR_Y };
          int best = -1, most = -1;
          for (d = 0; d < 4; d++) if (w->door[w->room] >> d & 1) { int n = abs(EX[d] - w->x) + abs(EY[d] - w->y); if (n > most) { most = n; best = d; } }
          p->x = EX[best]; p->y = EY[best]; p->dir = best ^ 2; }
        p->state = PK_HUNTING; p->clock = TICKS * (16 + w->stage * 2) * (w->night == NIGHT_FRIDAY ? 2 : 1); p->lost = 0; p->slide = 0; p->stun = 10; w->ev |= EV_PUMPKO;
        return;
    case PK_LEAVING:
        if (--p->clock > 0) return;
        p->state = PK_AWAY; p->clock = TICKS * ((w->hunt ? 25 : 60) - w->stage * 2 + roll(w, 30)) / (w->night == NIGHT_HALLOWEEN ? 2 : 1); w->ev |= EV_GONE;
        return;
    }
    if (--p->clock <= 0) { p->state = PK_LEAVING; p->clock = TICKS * 2; escaped(w, 100); return; }
    if (w->hidden && ++p->lost > TICKS * 3) { p->state = PK_LEAVING; p->clock = TICKS; escaped(w, 100); return; }
    if (p->stun > 0) { p->stun--; return; }
    if (p->slide > 0) return;
    if (p->x == w->x && p->y == w->y && !w->hidden) {
        w->safe = 0; hurt(w, 22 + w->stage); w->ev |= EV_GRABBED;
        if (w->night == NIGHT_KRAMPUS && w->candy) { w->candy = 0; w->ev |= EV_ROBBED; }
        p->state = PK_LEAVING; p->clock = TICKS * 2;
        return;
    }
    d = w->hidden ? roll(w, 4) : toward(w, (int)p->x, (int)p->y, 1);      /* he walks through anything */
    if (d >= 0 && inside((int)p->x + DX[d], (int)p->y + DY[d])) { p->x += DX[d]; p->y += DY[d]; p->dir = d; p->slide = 8 - (w->stage > 3) - (w->hunt && w->wave > 5) - (w->night == NIGHT_KRAMPUS); }
}
static void missile(World *w)
{
    Missile *s = &w->shot;
    int i, k;
    if (!s->live) return;
    if (s->slide) { s->slide--; return; }
    for (k = 0; k < 2; k++) {
        if (!T_WALKABLE(w->tile[w->room][s->y][s->x]) || !s->left) { s->live = 0; return; }
        if ((i = monster_at(w, s->x, s->y)) >= 0) { strike(w, i, w->cls == ALCHEMIST ? 4 : 2); s->live = 0; return; }
        if (w->p.state == PK_HUNTING && w->p.x == s->x && w->p.y == s->y) { w->p.stun = TICKS; s->live = 0; w->ev |= EV_HIT; return; }
        if (k) return;
        s->x = (uint8_t)(s->x + DX[s->dir]); s->y = (uint8_t)(s->y + DY[s->dir]); s->left--; s->slide = 1;
        if (!inside(s->x, s->y)) { s->live = 0; return; }
    }
}
static void hunting(World *w)
{
    int i, r, n;
    if (w->tick % TICKS == 0 && !w->hidden) points(w, 5 + w->wave);
    if (w->next_wave-- > 0) return;
    w->wave++; w->escapes = 0; w->ev |= EV_WAVE; w->next_wave = TICKS * 22;
    for (i = n = 0; i < MONSTERS; i++) n += w->m[i].kind != M_NONE;
    for (i = 0; i < 2 + w->wave / 2 && n < MONSTERS; i++, n++) {
        do { r = roll(w, ROOMS); } while (!w->door[r]);
        w->stage = 2 + w->wave / 2 > 7 ? 7 : 2 + w->wave / 2;
        add_monster(w, i < 2 ? w->room : r, pick_monster(w), 0);
    }
    do { r = roll(w, ROOMS); } while (!w->door[r]);
    one_of(w, r, w->wave % 3 ? T_OIL : T_HEART); one_of(w, w->room, T_CANDY);
}
void world_tick(World *w, const Input *in)
{
    unsigned want = in->go | in->held;
    int d;
    w->ev = 0;
    if (w->hp <= 0) return;
    w->tick++;
    if (w->safe > 0) w->safe--;
    if (w->swing > 0) w->swing--;
    if (w->throwing > 0) w->throwing--;
    if (w->tick % (w->night == NIGHT_NEWYEAR ? TICKS * 3 / 2 : TICKS * 3) == 0 && w->oil > 0 && !w->hidden) { if (--w->oil == 15) w->ev |= EV_DARK; }
    if (w->oil == 0 && w->tick % (TICKS * 4) == 0) { w->safe = 0; hurt(w, 3); }       /* the dark itself */
    if (in->go & IN_FLARE) {
        if (w->flares > 0) {
            w->flares--; w->ev |= EV_FLARE;
            for (d = 0; d < MONSTERS; d++) if (w->m[d].kind && w->m[d].room == w->room) w->m[d].stun = TICKS * 4;
            if (w->p.state == PK_HUNTING) { w->p.state = PK_LEAVING; w->p.clock = TICKS * 2; escaped(w, 80); }
        } else w->ev |= EV_EMPTY;
    } else if (in->go & IN_THROW && !w->shot.live && !w->throwing && !w->hidden) {
        if (w->candy > 0) { w->candy--; w->throwing = 8; w->shot.live = 1; w->shot.x = (uint8_t)w->x; w->shot.y = (uint8_t)w->y; w->shot.dir = (uint8_t)w->dir; w->shot.left = 7; w->shot.slide = 0; w->ev |= EV_THROW; }
        else w->ev |= EV_EMPTY;
    } else if (want & IN_FIRE && !w->swing && !w->hidden && (in->go & IN_FIRE || w->tick % 12 == 0)) swing(w);
    if (w->hidden && ++w->hidden > TICKS * 12) { w->hidden = 0; w->safe = 0; hurt(w, 6); w->ev |= EV_BITTEN; }      /* something else lives in there */
    if (w->slide > 0) w->slide--;
    else if (want & 15) {
        unsigned from = in->go & 15 ? in->go : want;
        for (d = 0; d < 4 && !(from >> d & 1); d++) { }
        if (w->hidden && !(in->go >> d & 1)) { }                          /* a held key doesn't drag you out of hiding */
        else walk(w, d);
    }
    monsters(w); missile(w); pumpko(w);
    if (w->hunt) hunting(w);
}
int world_route(const World *w, int tx, int ty)
{
    short far[RH][RW];
    uint8_t t[RH][RW];
    int d, best = -1, least = NEVER;
    if (!inside(tx, ty)) return -1;
    if (tx == w->x && ty == w->y) { for (d = 0; d < 4; d++) if (!inside(tx + DX[d], ty + DY[d]) && w->door[w->room] >> d & 1) return d; return -1; }
    memcpy(t, w->tile[w->room], sizeof t); t[ty][tx] = T_GROUND;
    for (d = 0; d < RW * RH; d++) if (t[d / RW][d % RW] == T_SPRUNG) continue;
    flood(t, tx, ty, far);
    for (d = 0; d < 4; d++) { int x = w->x + DX[d], y = w->y + DY[d]; if (inside(x, y) && far[y][x] >= 0 && far[y][x] < least) { least = far[y][x]; best = d; } }
    return best;
}
