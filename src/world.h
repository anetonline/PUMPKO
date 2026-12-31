/* PUMPKO -- walking around in the dark.  Rules alone: no drawing, no terminal.
 *
 * A stage is up to nine rooms of 20 x 11 tiles.  It's stepped TICKS times a
 * second.  People and monsters go from tile to tile; `slide` counts down while
 * they're between two, for the drawing.  No pointers in World: it's what a
 * saved game is. */
#ifndef PK_WORLD_H
#define PK_WORLD_H
#include <stdint.h>
#define TICKS 30
#define RW 20
#define RH 11
#define ROOMS 9
#define MONSTERS 24
enum { CARVER, WARDEN, ALCHEMIST, SCOUT, MEDIUM_, CLASSES };
enum { DIR_UP, DIR_RIGHT, DIR_DOWN, DIR_LEFT };
enum { IN_UP = 1, IN_RIGHT = 2, IN_DOWN = 4, IN_LEFT = 8, IN_FIRE = 16, IN_THROW = 32, IN_FLARE = 64 };
/* The ground first (can be walked on), then what's in the way. */
enum { T_GROUND, T_GROUND2, T_PATH, T_TRAP, T_SPRUNG, T_CANDY, T_OIL, T_HEART, T_CLUE, T_EXIT,
       T_WALL, T_WALL2, T_TREE, T_PROP, T_PROP2, T_CHEST, T_OPENED, T_HIDE, T_SHRINE, T_BROKEN, T_TRUNK, T_GATE, T_CRACK, T_COUNT };
#define T_WALKABLE(t) ((t) < T_WALL)
enum { M_NONE, M_SKITTER, M_LURKER, M_SHAMBLER, M_KINDS };
typedef struct { uint8_t kind, room, x, y, dir, slide, slow, hp, stun, awake, hurt, pad; } Monster;
typedef struct { uint8_t live, x, y, dir, left, slide; } Missile;
/* Pumpko himself: can't be killed, only dazzled or hidden from. */
enum { PK_AWAY, PK_NEAR, PK_HUNTING, PK_LEAVING };
typedef struct { int32_t state, clock, x, y, dir, slide, stun, lost; } Stalker;
/* what happened in a tick */
enum { EV_STEP = 1, EV_SWING = 2, EV_HIT = 4, EV_KILL = 8, EV_HURT = 16, EV_GOT = 32, EV_CHEST = 64, EV_SECRET = 128, EV_TRAP = 256, EV_ROOM = 512, EV_THROW = 1024,
       EV_NEAR = 2048, EV_PUMPKO = 4096, EV_GRABBED = 8192, EV_HIDE = 16384, EV_GONE = 32768, EV_DARK = 65536, EV_FLARE = 131072, EV_LUNGE = 262144,
       EV_SHRINE = 1 << 20, EV_TRUNK = 1 << 21, EV_GATE = 1 << 22, EV_LOCKED = 1 << 23, EV_DEAD = 1 << 24, EV_EMPTY = 1 << 25, EV_WAVE = 1 << 26, EV_BITTEN = 1 << 27, EV_FAKE = 1 << 28, EV_ROBBED = 1 << 29 };
typedef struct {
    uint32_t rng, ev, tick;
    int32_t month, stage, hunt, cls;           /* hunt: the Daily Hunt, one stage without end */
    int32_t hp, hp_max, oil, candy, keys, clues, flares, blade, armor, tonics;
    int32_t score, kills, secrets, chests, solved, found;    /* found: what the last chest or secret held, FOUND_* */
    int32_t room, start, gate_room;
    int32_t x, y, dir, slide, swing, throwing, safe, hidden, fast;        /* hidden: ticks in the hay, 0 out of it */
    int32_t next_wave, wave, escapes, night;   /* night: NIGHT_*, holiday.h */
    uint8_t door[ROOMS], seen[ROOMS];          /* door: 1 << DIR_* */
    uint8_t tile[ROOMS][RH][RW];
    Monster m[MONSTERS];
    Missile shot;
    Stalker p;
} World;
enum { FOUND_NOTHING, FOUND_CANDY, FOUND_OIL, FOUND_HEART, FOUND_FLARE, FOUND_KEY, FOUND_CLUE, FOUND_BITE };
typedef struct { unsigned go, held; } Input;    /* go: pressed since the last tick; held: down now */

void world_hero(World *w, int cls, int month);              /* a new campaign: full health, empty pockets */
void world_stage(World *w, int stage, uint32_t seed);       /* builds it; what the hero carries stays */
void world_hunt(World *w, uint32_t seed);
void world_tick(World *w, const Input *in);
int  world_light(const World *w, int x, int y);             /* a tile of this room: 0 dark, 1 dim, 2 lit */
int  world_radius(const World *w);
void world_solved(World *w, int right);                     /* the shrine you bumped into, answered */
int  world_route(const World *w, int tx, int ty);           /* a mouse click there: the first step, DIR_*, or -1 */
int  world_reaches(const World *w);                         /* tests: 1, everything that matters can be walked to */
uint32_t pk_rand(uint32_t *s);
#endif
