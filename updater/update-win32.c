/* NAME-UPDATE.exe: brings a door up to date from its GitHub releases.
 *     (no option)  asks before it installs anything
 *     --check      only says whether there's a newer one
 *     --auto       doesn't ask: for a nightly event
 * The same as update.sh does elsewhere: the release list must be signed by
 * A-Net, and the package must be the one in the list.  Windows 7 and up.
 * GAME, REPO, PLATFORM: from the compiler's command line. */
#define WIN32_LEAN_AND_MEAN
#ifndef _WIN32_WINNT
#define _WIN32_WINNT 0x0601
#endif
#include <windows.h>
#include <winhttp.h>
#include <wincrypt.h>
#include <tlhelp32.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "public-key.h"                    /* update_public_der[], made from release-public.pem */
#ifndef BASE
#define BASE "https://github.com/" REPO "/releases"
#endif
#ifndef WINHTTP_FLAG_SECURE_PROTOCOL_TLS1_2
#define WINHTTP_FLAG_SECURE_PROTOCOL_TLS1_2 0x800
#endif
static int s_auto;
static char s_root[MAX_PATH];

/* HTTPS only, certificates checked, TLS 1.2 (off by default in Windows 7).
 * GitHub sends downloads on to another server: from https to https only. */
static int fetch(const char *url, const char *path, unsigned long limit)
{
    wchar_t wide[2048], host[256], route[1536];
    URL_COMPONENTS u;
    HINTERNET s = 0, c = 0, r = 0;
    FILE *f = 0;
    DWORD code = 0, n = sizeof code, got, total = 0, v;
    static char buf[65536];
    int ok = 0;
    memset(&u, 0, sizeof u);
    if (!MultiByteToWideChar(CP_UTF8, 0, url, -1, wide, 2048)) return 0;
    u.dwStructSize = sizeof u; u.lpszHostName = host; u.dwHostNameLength = 255; u.lpszUrlPath = route; u.dwUrlPathLength = 1535;
    if (!WinHttpCrackUrl(wide, 0, 0, &u) || u.nScheme != INTERNET_SCHEME_HTTPS) return 0;
    host[u.dwHostNameLength] = 0; route[u.dwUrlPathLength] = 0;
    if (!(s = WinHttpOpen(L"A-Net Door Updater/2.0", WINHTTP_ACCESS_TYPE_DEFAULT_PROXY, WINHTTP_NO_PROXY_NAME, WINHTTP_NO_PROXY_BYPASS, 0))) goto done;
    v = WINHTTP_FLAG_SECURE_PROTOCOL_TLS1_2;
    if (!WinHttpSetOption(s, WINHTTP_OPTION_SECURE_PROTOCOLS, &v, sizeof v)) goto done;
    WinHttpSetTimeouts(s, 15000, 15000, 30000, 60000);
    if (!(c = WinHttpConnect(s, host, u.nPort, 0)) || !(r = WinHttpOpenRequest(c, L"GET", route, NULL, WINHTTP_NO_REFERER, WINHTTP_DEFAULT_ACCEPT_TYPES, WINHTTP_FLAG_SECURE))) goto done;
    v = WINHTTP_OPTION_REDIRECT_POLICY_DISALLOW_HTTPS_TO_HTTP;
    if (!WinHttpSetOption(r, WINHTTP_OPTION_REDIRECT_POLICY, &v, sizeof v)) goto done;
    if (!WinHttpSendRequest(r, WINHTTP_NO_ADDITIONAL_HEADERS, 0, WINHTTP_NO_REQUEST_DATA, 0, 0, 0) || !WinHttpReceiveResponse(r, NULL)
        || !WinHttpQueryHeaders(r, WINHTTP_QUERY_STATUS_CODE | WINHTTP_QUERY_FLAG_NUMBER, NULL, &code, &n, NULL) || code != 200) goto done;
    if (!(f = fopen(path, "wb"))) goto done;
    do {
        if (!WinHttpReadData(r, buf, sizeof buf, &got) || got > limit - total) goto done;
        if (got && fwrite(buf, 1, got, f) != got) goto done;
        total += got;
        if (!s_auto && limit > 1048576) printf("\r%lu of %lu MB ", (unsigned long)(total >> 20), limit >> 20), fflush(stdout);
    } while (got);
    if (!s_auto && limit > 1048576) puts("");
    ok = !fclose(f); f = 0;
done:
    if (!ok) printf("The download failed (HTTP %lu, Windows %lu).\n", (unsigned long)code, (unsigned long)GetLastError());
    if (f) fclose(f);
    if (r) WinHttpCloseHandle(r);
    if (c) WinHttpCloseHandle(c);
    if (s) WinHttpCloseHandle(s);
    if (!ok) DeleteFileA(path);
    return ok;
}
static DWORD slurp(const char *path, BYTE *b, DWORD cap)      /* 0: not there, or more than cap */
{
    FILE *f = fopen(path, "rb");
    size_t n;
    if (!f) return 0;
    n = fread(b, 1, cap + 1, f); fclose(f);
    return n > cap ? 0 : (DWORD)n;
}
static int is_signed(const BYTE *body, DWORD len, BYTE *sig, DWORD n)
{
    HCRYPTPROV prov = 0;
    HCRYPTKEY key = 0;
    HCRYPTHASH hash = 0;
    CERT_PUBLIC_KEY_INFO *info = 0;
    DWORD size = 0, i;
    int ok = 0;
    if (n != 384 || !CryptAcquireContextA(&prov, NULL, NULL, PROV_RSA_AES, CRYPT_VERIFYCONTEXT)) return 0;
    if (CryptDecodeObjectEx(X509_ASN_ENCODING, X509_PUBLIC_KEY_INFO, update_public_der, sizeof update_public_der, CRYPT_DECODE_ALLOC_FLAG, NULL, &info, &size)
        && CryptImportPublicKeyInfo(prov, X509_ASN_ENCODING, info, &key) && CryptCreateHash(prov, CALG_SHA_256, 0, 0, &hash) && CryptHashData(hash, body, len, 0)) {
        for (i = 0; i < n / 2; i++) { BYTE t = sig[i]; sig[i] = sig[n - i - 1]; sig[n - i - 1] = t; }   /* Windows has its signatures back to front */
        ok = CryptVerifySignatureA(hash, sig, n, key, NULL, 0) != 0;
    }
    if (info) LocalFree(info);
    if (hash) CryptDestroyHash(hash);
    if (key) CryptDestroyKey(key);
    CryptReleaseContext(prov, 0);
    return ok;
}
/* the package's size and SHA-256, as signed */
static int package_ok(const char *path, unsigned long size, const char *want)
{
    HCRYPTPROV prov = 0;
    HCRYPTHASH hash = 0;
    FILE *f = fopen(path, "rb");
    static BYTE b[65536];
    BYTE d[32];
    char hex[65];
    DWORD n = sizeof d, i;
    unsigned long total = 0;
    size_t got;
    int ok = 0;
    if (!f) return 0;
    if (CryptAcquireContextA(&prov, NULL, NULL, PROV_RSA_AES, CRYPT_VERIFYCONTEXT) && CryptCreateHash(prov, CALG_SHA_256, 0, 0, &hash)) {
        ok = 1;
        while (ok && (got = fread(b, 1, sizeof b, f)) > 0) { total += (unsigned long)got; ok = CryptHashData(hash, b, (DWORD)got, 0) != 0; }
        ok = ok && !ferror(f) && total == size && CryptGetHashParam(hash, HP_HASHVAL, d, &n, 0) && n == 32;
        if (ok) { for (i = 0; i < 32; i++) sprintf(hex + i * 2, "%02x", d[i]); ok = !strcmp(hex, want); }
    }
    fclose(f);
    if (hash) CryptDestroyHash(hash);
    if (prov) CryptReleaseContext(prov, 0);
    return ok;
}
/* the installer, by itself: it's in the package as it is */
static int cut(const char *from, const char *to, unsigned long at, unsigned long len)
{
    FILE *a = fopen(from, "rb"), *b = fopen(to, "wb");
    static char t[65536];
    int ok = a && b && !fseek(a, (long)at, SEEK_SET);
    while (ok && len) { size_t n = len < sizeof t ? len : sizeof t; ok = fread(t, 1, n, a) == n && fwrite(t, 1, n, b) == n; len -= (unsigned long)n; }
    if (a) fclose(a);
    if (b && fclose(b)) ok = 0;
    return ok;
}
static int busy(void)                                       /* somebody is playing */
{
    HANDLE s = CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0);
    PROCESSENTRY32 p;
    int yes = 0, more;
    if (s == INVALID_HANDLE_VALUE) return 1;
    p.dwSize = sizeof p;
    for (more = Process32First(s, &p); more && !yes; more = Process32Next(s, &p)) yes = !_stricmp(p.szExeFile, GAME ".exe");
    CloseHandle(s);
    return yes;
}
static int number(const char *s, unsigned *v) { int n = 0; return sscanf(s, "%4u.%4u.%4u%n", v, v + 1, v + 2, &n) == 3 && n == (int)strlen(s); }
static int newer(const char *a, const char *b)
{
    unsigned x[3], y[3];
    int i;
    if (!number(a, x)) return 0;
    if (!number(b, y)) y[0] = y[1] = y[2] = 0;
    for (i = 0; i < 3; i++) if (x[i] != y[i]) return x[i] > y[i];
    return 0;
}
static int field(const char *list, const char *name, char *out, size_t cap)
{
    size_t k = strlen(name), n;
    while (*list) {
        n = strcspn(list, "\r\n");
        if (n > k && !strncmp(list, name, k) && list[k] == '=') { if (n - k - 1 >= cap) return 0; memcpy(out, list + k + 1, n - k - 1); out[n - k - 1] = 0; return 1; }
        list += n; list += strspn(list, "\r\n");
    }
    return 0;
}
static int run(const char *exe)
{
    char cmd[2 * MAX_PATH + 32];
    STARTUPINFOA si;
    PROCESS_INFORMATION pi;
    DWORD code = 1;
    memset(&si, 0, sizeof si); si.cb = sizeof si;
    snprintf(cmd, sizeof cmd, "\"%s\" --%s \"%s\"", exe, s_auto ? "quiet" : "update", s_root);
    if (!CreateProcessA(NULL, cmd, NULL, NULL, FALSE, 0, NULL, s_root, &si, &pi)) return 0;
    WaitForSingleObject(pi.hProcess, INFINITE); GetExitCodeProcess(pi.hProcess, &code);
    CloseHandle(pi.hThread); CloseHandle(pi.hProcess);
    return !code;
}
/* 0: done, or nothing to do; 1: it didn't work */
static int update(int check, const char *dir)
{
    static char list[MAX_PATH + 16], sig[MAX_PATH + 16], pack[MAX_PATH + 16], exe[MAX_PATH + 16], gate[MAX_PATH + 80], url[1024], notes[1024];
    char low[64], now[64] = "0.0.0", ver[64], game[64], line[512], file[128], hash[80], c;
    static BYTE body[16386], s[1026];
    unsigned long size, at, len;
    DWORD n, m;
    HANDLE h;
    FILE *f;
    size_t i;
    int ok;
    for (i = 0; GAME[i]; i++) low[i] = (char)(GAME[i] >= 'A' && GAME[i] <= 'Z' ? GAME[i] + 32 : GAME[i]);
    low[i] = 0;
    if ((f = fopen("release.version", "r"))) { if (fgets(now, sizeof now, f)) now[strcspn(now, "\r\n")] = 0; fclose(f); }
    snprintf(list, sizeof list, "%s\\release.txt", dir); snprintf(sig, sizeof sig, "%s\\release.sig", dir);
    snprintf(pack, sizeof pack, "%s\\package.zip", dir); snprintf(exe, sizeof exe, "%s\\install.exe", dir);
    if (!s_auto) printf(GAME " %s - looking for a newer one...\n", now);
    if (!fetch(BASE "/latest/download/release.txt", list, 16384) || !fetch(BASE "/latest/download/release.sig", sig, 1024)) return 1;
    n = slurp(list, body, 16384); m = slurp(sig, s, 1024); body[n] = 0;
    if (!n || !is_signed(body, n, s, m)) { puts("The release isn't signed by A-Net."); return 1; }
    if (!field((char *)body, "game", game, sizeof game) || strcmp(game, low)) { puts("That release is of another game."); return 1; }
    if (!field((char *)body, "version", ver, sizeof ver)) { puts("The release list isn't right."); return 1; }
    if (!newer(ver, now)) { if (!s_auto) puts("You have the newest."); return 0; }
    printf(GAME " %s is out. You have %s.\n", ver, now);
    if (field((char *)body, "notes", notes, sizeof notes)) puts(notes);
    if (check) return 0;
    if (!field((char *)body, PLATFORM, line, sizeof line)) { puts("It isn't there for " PLATFORM " yet."); return 1; }
    if (sscanf(line, "%127s %lu %79s %lu %lu%c", file, &size, hash, &at, &len, &c) != 5 || strlen(hash) != 64 || strspn(hash, "0123456789abcdef") != 64
        || strspn(file, "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._-") != strlen(file) || size > 500000000ul || at > size || len > size - at) { puts("The release list isn't right."); return 1; }
    if (!s_auto) { char a[16]; printf("Install it now? Y/N [N]: "); fflush(stdout); if (!fgets(a, sizeof a, stdin) || (*a != 'Y' && *a != 'y')) { puts("Not now, then."); return 0; } }
    snprintf(url, sizeof url, BASE "/download/v%s/%s", ver, file);
    if (!fetch(url, pack, size)) return 1;
    if (!package_ok(pack, size, hash)) { puts("What came down isn't what was signed."); DeleteFileA(pack); return 1; }
    ok = cut(pack, exe, at, len); DeleteFileA(pack);
    if (!ok) { puts("Can't write the installer. Is the disk full?"); DeleteFileA(exe); return 1; }
    /* new callers are told to come back later; then nobody may be left inside */
    snprintf(gate, sizeof gate, "%s\\.%s-maintenance", s_root, low);
    if ((h = CreateFileA(gate, GENERIC_WRITE, 0, NULL, CREATE_NEW, FILE_ATTRIBUTE_NORMAL, NULL)) == INVALID_HANDLE_VALUE) {
        if (GetLastError() == ERROR_ACCESS_DENIED) puts("Windows doesn't let you change this folder: right-click " GAME "-UPDATE and choose\nRun as administrator.");
        else printf("Another update is running. If it isn't, delete %s\n", gate);
        DeleteFileA(exe); return 1; }
    CloseHandle(h);
    if (busy()) { puts("Somebody is playing. Try again when they're done."); ok = 1; }
    else if ((ok = run(exe))) printf(GAME " is now %s.\n", ver);
    else puts("The installer couldn't do it.");
    DeleteFileA(gate);
    for (i = 0; i < 20 && !DeleteFileA(exe); i++) Sleep(100);
    return !ok;
}
int main(int argc, char **argv)
{
    char temp[MAX_PATH], dir[MAX_PATH], f[MAX_PATH + 16], a[8];
    int check = argc == 2 && !strcmp(argv[1], "--check"), bad;
    DWORD n = GetModuleFileNameA(NULL, s_root, sizeof s_root);
    char *p = n && n < sizeof s_root ? strrchr(s_root, '\\') : NULL;
    s_auto = argc == 2 && !strcmp(argv[1], "--auto");
    if (argc > 1 && !check && !s_auto) { puts("Usage: " GAME "-UPDATE [--check | --auto]"); return 2; }
    if (!p) return 1;
    *p = 0; SetCurrentDirectoryA(s_root);
    if (strlen(s_root) > MAX_PATH - 60 || !GetTempPathA(sizeof temp, temp) || strlen(temp) > MAX_PATH - 40 || !GetTempFileNameA(temp, "anu", 0, dir)) { puts("The folder's name is too long."); return 1; }
    DeleteFileA(dir);
    if (!CreateDirectoryA(dir, NULL)) return 1;
    if ((bad = update(check, dir))) puts("Nothing was changed.");
    snprintf(f, sizeof f, "%s\\release.txt", dir); DeleteFileA(f); snprintf(f, sizeof f, "%s\\release.sig", dir); DeleteFileA(f);
    RemoveDirectoryA(dir);
    if (!check && !s_auto) { printf("Press Enter to close."); fflush(stdout); if (!fgets(a, sizeof a, stdin)) return bad; }
    return bad;
}
