/* What a night leaves for the hub, sent to a stand-in for it (test_scores.py). */
#include "../shared-chat/scores.c"
static int waiting(void) { char p[512]; int n = 0; while (queue_file(p, sizeof p, n)) n++; return n; }
int main(int argc, char **argv)
{
    char path[512], replay[4096];
    int i, nth = 0, sent = 0;
    FILE *f;
    (void)argc; (void)argv;
    mkdir("data", 0755); mkdir("data/interbbs-queue", 0755);
    if (!load_settings()) return 2;
    f = fopen("data/interbbs-queue/00000000000000000000000000000000.json", "wb");
    fprintf(f, "{\"game\":\"NOT A GAME!\",\"player\":\"x\",\"score\":5,\"event_id\":\"zz\"}"); fclose(f);
    for (i = 0; i < 4; i++) anet_scores_record(i, "|04Test`Player", 100 + i, 0);
    for (i = 1; i < 4; i++) anet_scores_record(i, "TestPlayer", 70 + i, today());
    anet_scores_record(3, "TestPlayer", 78, 20200101);                    /* one from long ago is dropped */
    if (waiting() != 9) return 5;
    for (i = 0; i < 20; i++) { int r = upload_one(nth); if (r == 0) nth++; else if (r < 0) nth = 0; else sent++; }     /* as worker() does */
    printf("sent %d, waiting %d\n", sent, waiting());
    if (sent != 8 || waiting() != 1) return 3;
    anet_scores_record(0, "TestPlayer", 100, 0); remove("data/interbbs-queue/00000000000000000000000000000000.json");
    if (!queue_file(path, sizeof path, 0) || !read_file(path, replay, sizeof replay) || upload_one(0) != 1) return 6;
    f = fopen(path, "wb"); fputs(replay, f); fclose(f);                  /* the same event again */
    if (upload_one(0) != 1 || waiting()) return 7;
    for (i = 0; i < BOARDS; i++) {
        AnetScore r[5]; int on = 0, n;
        fetch_board(i); n = anet_scores_board(i, r, 5, &on);
        if (!connected[i] || !on || n != 1 || strcmp(r[0].player, i > 6 ? "OldPlayer" : "TestPlayer") || r[0].score != (i < 4 ? 100 + i : i < 7 ? 67 + i : 900 + i)) { printf("board %d: %d rows, %ld\n", i, n, n > 0 ? r[0].score : -1); return 8; }
    }
    puts("ok: nine boards, signed uploads, a refused score doesn't hold up the rest");
    return 0;
}
