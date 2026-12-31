/* PUMPKO -- robots walk thousands of stages: every one can be finished, nothing
 * leaves the map, the same seed gives the same game, nothing pays forever. */
#include "../src/world.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int find(const World *w, int room, int tile, int *x, int *y) { for (*y = 0; *y < RH; ++*y) for (*x = 0; *x < RW; ++*x) if (w->tile[room][*y][*x] == tile) return 1; return 0; }
static const int DX[4] = { 0, 1, 0, -1 }, DY[4] = { -1, 0, 1, 0 };
static int room_step(const World *w, int from, int to)
{
    int via[ROOMS], q[ROOMS], n = 0, i, d;
    for (i = 0; i < ROOMS; i++) via[i] = -1;
    q[n++] = to; via[to] = 9;
    for (i = 0; i < n; i++) for (d = 0; d < 4; d++) if (w->door[q[i]] >> d & 1) { int k = q[i] + DX[d] + 3 * DY[d]; if (via[k] < 0) { via[k] = d ^ 2; q[n++] = k; } }
    return via[from];
}
static void sane(const World *w)
{
    int i;
    assert(w->x >= 0 && w->x < RW && w->y >= 0 && w->y < RH && w->room >= 0 && w->room < ROOMS && w->door[w->room]);
    assert(T_WALKABLE(w->tile[w->room][w->y][w->x])); assert(w->hp >= 0 && w->hp <= w->hp_max && w->oil >= 0 && w->oil <= 100 && w->candy >= 0 && w->flares >= 0 && w->score >= 0);
    for (i = 0; i < MONSTERS; i++) if (w->m[i].kind) assert(w->m[i].x < RW && w->m[i].y < RH && w->m[i].room < ROOMS && T_WALKABLE(w->tile[w->m[i].room][w->m[i].y][w->m[i].x]));
}
/* knows the way: riddle, then gate.  1: got there.  godly: can't die */
static int robot(World *w, int godly, long *ticks)
{
    static const int EX[4] = { RW / 2, RW - 1, RW / 2, 0 }, EY[4] = { 0, RH / 2, RH - 1, RH / 2 };
    long t; int stuck = 0;
    for (t = 0; t < 30L * 60 * 20; t++) {
        Input in = { 0, 0 };
        int goal = -1, r, x, y, d, i;
        *ticks = t;
        if (godly) w->hp = w->hp_max;
        if (w->hp <= 0) return 0;
        for (r = 0; r < ROOMS && goal < 0; r++) if (w->door[r] && find(w, r, w->keys ? T_GATE : T_SHRINE, &x, &y)) goal = r;
        assert(goal >= 0);
        if (goal != w->room) { d = room_step(w, w->room, goal); assert(d >= 0 && d < 4); if (w->x == EX[d] && w->y == EY[d]) in.held = 1u << d; else { d = world_route(w, EX[d], EY[d]); assert(d >= 0); in.held = 1u << d; } }
        else { d = world_route(w, x, y); assert(d >= 0); in.held = 1u << d; }
        for (i = 0; i < MONSTERS; i++) if (w->m[i].kind && w->m[i].room == w->room && abs(w->m[i].x - w->x) + abs(w->m[i].y - w->y) == 1) { int k; for (k = 0; k < 4; k++) if (w->x + DX[k] == w->m[i].x && w->y + DY[k] == w->m[i].y) { if (w->dir == k) { in.held = 0; in.go = IN_FIRE; } else in.held = 1u << k; } }
        { int px = w->x, py = w->y; world_tick(w, &in); stuck = px == w->x && py == w->y ? stuck + 1 : 0; assert(stuck < 3000); }
        sane(w);
        if (w->ev & EV_SHRINE) world_solved(w, 1);
        if (w->ev & EV_GATE) return 1;
    }
    return 0;
}
int main(void)
{
    World *w = calloc(1, sizeof *w), *v = calloc(1, sizeof *v);
    int s, i, won[8] = { 0 }, hp[8] = { 0 }; long t, sum[8] = { 0 };
    for (i = 0; i < 4000; i++) { world_hero(w, i % CLASSES, 9); world_stage(w, i % 8, 77u + (unsigned)i * 7919u); assert(world_reaches(w)); assert(robot(w, 1, &t)); sum[i % 8] += t; }
    for (s = 0; s < 8; s++) for (i = 0; i < 300; i++) { world_hero(w, i % CLASSES, 9); w->blade += s / 3; w->armor = s / 3; world_stage(w, s, 5u + (unsigned)i * 104729u); if (robot(w, 0, &t)) { won[s]++; hp[s] += w->hp; } }
    for (s = 0; s < 8; s++) printf("stage %d: robot runs %3ld s, a rushing one lives %d of 300, %d health left\n", s + 1, sum[s] / 500 / TICKS, won[s], won[s] ? hp[s] / won[s] : 0);
    /* random keys: nothing breaks, and the same keys give the same game */
    for (i = 0; i < 300; i++) {
        uint32_t k = 99u + (unsigned)i; int n;
        world_hero(w, i % CLASSES, 9); if (i % 3 == 0) world_hunt(w, 1000u + (unsigned)i); else world_stage(w, i % 8, 1000u + (unsigned)i);
        memcpy(v, w, sizeof *w);
        for (n = 0; n < 6000 && w->hp > 0; n++) { Input in; in.held = 1u << (pk_rand(&k) >> 9) % 4; in.go = pk_rand(&k) % 9 ? 0 : 1u << (pk_rand(&k) >> 7) % 7; if (n % 40 > 25) in.held = 0; world_tick(w, &in); world_tick(v, &in); if (w->ev & EV_SHRINE) { world_solved(w, n & 1); world_solved(v, n & 1); } sane(w); assert(!memcmp(w, v, sizeof *w)); }
    }
    /* standing still in hiding, or bumping the same things for an hour, earns next to nothing */
    world_hero(w, 0, 9); world_stage(w, 0, 42); { Input in = { 0, 0 }; int was = w->score; for (t = 0; t < 30L * 3600; t++) { w->hp = w->hp_max; w->oil = 100; world_tick(w, &in); } printf("an hour doing nothing: %d points\n", w->score - was); assert(w->score - was < 400); }
    /* the same in the hay, and in the Hunt */
    for (i = 0; i < 2; i++) { int x, y, d, was; world_hero(w, 0, 9); if (i) world_hunt(w, 42); else world_stage(w, 0, 42); assert(find(w, w->room, T_HIDE, &x, &y)); was = w->score;
        for (t = 0; t < 30L * 3600; t++) { Input in = { 0, 0 }; w->hp = w->hp_max; w->oil = 100; if (!w->hidden && find(w, w->room, T_HIDE, &x, &y) && (d = world_route(w, x, y)) >= 0) in.go = in.held = 1u << d; world_tick(w, &in); sane(w); }
        printf("an hour in the hay%s: %d points\n", i ? " (Hunt, can't die)" : "", w->score - was); if (!i) assert(w->score - was < 400); }
    free(w); free(v); puts("PASS world");
    return 0;
}
