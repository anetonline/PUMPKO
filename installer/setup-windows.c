/* PUMPKO-SETUP.exe: installs the door, or brings an older one up to date.
 *     (no option)    a window that asks where
 *     --update DIR   what the updater runs: no questions
 *     --quiet DIR    the same, and no message boxes either
 * Settings, players, scores and credentials that are there stay as they are;
 * what's replaced is kept in update-backup-*, and put back if it goes wrong. */
#define WIN32_LEAN_AND_MEAN
#ifndef _WIN32_WINNT
#define _WIN32_WINNT 0x0601
#endif
#include <windows.h>
#include <tlhelp32.h>
#include <stdio.h>
#include <string.h>
#include "payload.h"                       /* paths[]: from payload-files.txt, by util/make_release.sh; they're the resources from RES_BASE on */
#define FILES ((int)(sizeof paths / sizeof paths[0]))
#define RES_BASE 2000
enum { ID_PATH = 101, ID_INSTALL };
static HWND s_path, s_status;
static HINSTANCE s_app;
static char s_err[600];

static int there(const char *p) { return GetFileAttributesA(p) != INVALID_FILE_ATTRIBUTES; }
static int fail(const char *what, const char *which)
{
    DWORD e = GetLastError();
    snprintf(s_err, sizeof s_err, "%s %s (Windows error %lu)%s", what, which, (unsigned long)e,
             e == ERROR_ACCESS_DENIED ? "\n\nWindows doesn't let you change that folder: right-click this program and choose Run as administrator." : "");
    return 0;
}
static int make_dirs(const char *path)
{
    char b[MAX_PATH];
    size_t i, n = strlen(path);
    if (n >= sizeof b) return 0;
    strcpy(b, path);
    for (i = 3; i <= n; i++) if (b[i] == '\\' || b[i] == '/' || !b[i]) {
        char c = b[i];
        b[i] = 0;
        if (!CreateDirectoryA(b, NULL) && GetLastError() != ERROR_ALREADY_EXISTS) return 0;
        b[i] = c;
    }
    return 1;
}
static int same(const char *path, const void *data, DWORD len)
{
    HANDLE f = CreateFileA(path, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_DELETE, NULL, OPEN_EXISTING, 0, NULL);
    static BYTE b[65536];
    DWORD got, at = 0;
    int yes = 1;
    if (f == INVALID_HANDLE_VALUE) return 0;
    if (GetFileSize(f, NULL) != len) yes = 0;
    while (yes && at < len) { if (!ReadFile(f, b, sizeof b, &got, NULL) || !got || got > len - at || memcmp(b, (const BYTE *)data + at, got)) yes = 0; at += got; }
    CloseHandle(f);
    return yes;
}
static int busy(void)
{
    HANDLE s = CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0);
    PROCESSENTRY32 p;
    int yes = 0, more;
    if (s == INVALID_HANDLE_VALUE) return 0;
    p.dwSize = sizeof p;
    for (more = Process32First(s, &p); more && !yes; more = Process32Next(s, &p)) yes = !_stricmp(p.szExeFile, "PUMPKO.exe");
    CloseHandle(s);
    return yes;
}
/* a new file takes the old one's place in one step.  A program that's running
   (the updater itself) can't be replaced, but it can be moved out of the way. */
static int place(const char *temp, const char *target)
{
    char old[MAX_PATH + 32];
    int i;
    if (MoveFileExA(temp, target, MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH)) return 1;
    for (i = 1; i < 100; i++) {
        snprintf(old, sizeof old, "%s.old%d", target, i);
        if (there(old) && !DeleteFileA(old)) continue;
        if (!MoveFileExA(target, old, 0)) return 0;
        if (MoveFileExA(temp, target, MOVEFILE_WRITE_THROUGH)) return 1;
        MoveFileExA(old, target, 0);
        return 0;
    }
    return 0;
}
static int install_file(const char *root, const char *backup, int i, int *kept)
{
    char target[MAX_PATH + 80], save[MAX_PATH + 160], temp[MAX_PATH + 100], dir[MAX_PATH + 80];
    HRSRC r = FindResourceA(s_app, MAKEINTRESOURCEA(RES_BASE + i), RT_RCDATA);
    HGLOBAL g = r ? LoadResource(s_app, r) : NULL;
    const void *data = g ? LockResource(g) : NULL;
    DWORD len = r ? SizeofResource(s_app, r) : 0, done = 0;
    HANDLE f;
    *kept = 0;
    if (!data) return fail("This installer is damaged:", paths[i]);
    snprintf(target, sizeof target, "%s\\%s", root, paths[i]);
    if (same(target, data, len)) return 1;
    strcpy(dir, target); *strrchr(dir, '\\') = 0;
    if (!make_dirs(dir)) return fail("Can't make the folder", dir);
    if (there(target)) {
        snprintf(save, sizeof save, "%s\\%s", backup, paths[i]);
        strcpy(temp, save); *strrchr(temp, '\\') = 0;
        if (!make_dirs(temp) || !CopyFileA(target, save, TRUE)) return fail("Can't back up", target);
        *kept = 1;
    }
    snprintf(temp, sizeof temp, "%s.new", target);
    if ((f = CreateFileA(temp, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL)) == INVALID_HANDLE_VALUE) return fail("Can't write", temp);
    if (!WriteFile(f, data, len, &done, NULL) || done != len) { fail("Can't write", temp); CloseHandle(f); DeleteFileA(temp); return 0; }
    if (!CloseHandle(f) || !place(temp, target)) { fail("Can't replace", target); DeleteFileA(temp); return 0; }
    return 1;
}
static int install_all(const char *root)
{
    char backup[MAX_PATH + 40], a[MAX_PATH + 160], b[MAX_PATH + 160];
    int kept[64] = { 0 }, i, bad = 0;
    DWORD at;
    s_err[0] = 0;
    if (strlen(root) > MAX_PATH - 80 || FILES > 64) { strcpy(s_err, "The folder's name is too long."); return 0; }
    for (i = 0; i < 2; i++) { snprintf(a, sizeof a, "%s\\%s", root, i ? "art" : "docs"); at = GetFileAttributesA(a); if (at != INVALID_FILE_ATTRIBUTES && (at & FILE_ATTRIBUTE_REPARSE_POINT)) { strcpy(s_err, "docs or art is a link to somewhere else: not touched."); return 0; } }
    snprintf(backup, sizeof backup, "%s\\update-backup-%lu", root, (unsigned long)GetTickCount());
    for (i = 0; i < FILES; i++) if (!install_file(root, backup, i, &kept[i])) {
        for (; i >= 0; i--) if (kept[i]) { snprintf(a, sizeof a, "%s\\%s", backup, paths[i]); snprintf(b, sizeof b, "%s\\%s", root, paths[i]); if (!CopyFileA(a, b, FALSE)) bad = 1; }
        strncat(s_err, bad ? "\n\nNot everything could be put back. The old files are in the update-backup folder." : "\n\nWhat was there is there again.", sizeof s_err - strlen(s_err) - 1);
        return 0;
    }
    return 1;
}
static void status(const char *s) { SetWindowTextA(s_status, s); UpdateWindow(s_status); }
static void install(HWND w)
{
    char root[MAX_PATH], p[MAX_PATH + 40], cmd[MAX_PATH + 40];
    STARTUPINFOA si;
    PROCESS_INFORMATION pi;
    DWORD code = 1;
    size_t n;
    int new_;
    GetWindowTextA(s_path, root, sizeof root);
    for (n = strlen(root); n > 3 && (root[n - 1] == '\\' || root[n - 1] == '/'); ) root[--n] = 0;
    if (n < 4 || root[1] != ':' || (root[2] != '\\' && root[2] != '/')) { MessageBoxA(w, "The folder's whole path, please, like C:\\sbbs\\xtrn\\PUMPKO", "PUMPKO Setup", MB_ICONWARNING); return; }
    if (busy()) { MessageBoxA(w, "Somebody is playing PUMPKO. Try again when they're done.", "PUMPKO Setup", MB_ICONWARNING); return; }
    snprintf(p, sizeof p, "%s\\pumpko.json", root); new_ = !there(p);
    EnableWindow(GetDlgItem(w, ID_INSTALL), FALSE);
    status("Installing. The art takes a moment...");
    if (!install_all(root)) { status("Nothing was installed."); MessageBoxA(w, s_err, "PUMPKO Setup", MB_ICONERROR); EnableWindow(GetDlgItem(w, ID_INSTALL), TRUE); return; }
    if (new_) {
        memset(&si, 0, sizeof si); si.cb = sizeof si;
        snprintf(p, sizeof p, "%s\\PUMPKO.exe", root); snprintf(cmd, sizeof cmd, "\"%s\" --setup", p);
        status("A few questions, in the other window...");
        if (CreateProcessA(p, cmd, NULL, NULL, FALSE, CREATE_NEW_CONSOLE, NULL, root, &si, &pi)) { WaitForSingleObject(pi.hProcess, INFINITE); GetExitCodeProcess(pi.hProcess, &code); CloseHandle(pi.hThread); CloseHandle(pi.hProcess); }
        status(code ? "Installed, but the questions weren't finished:\r\nrun PUMPKO.exe --setup in the door's folder." : "Installed. docs\\INSTALL.txt tells how to put it on your BBS.");
    } else status("Up to date. Your settings, players and scores are as they were.\r\nTo change the settings: PUMPKO.exe --setup");
    MessageBoxA(w, new_ && code ? "PUMPKO is installed, but not set up yet.\nRun PUMPKO.exe --setup in the door's folder." : "PUMPKO is installed.\nHe's glad you're here.", "PUMPKO Setup", new_ && code ? MB_ICONWARNING : MB_ICONINFORMATION);
    EnableWindow(GetDlgItem(w, ID_INSTALL), TRUE);
}
static LRESULT CALLBACK window(HWND h, UINT m, WPARAM w, LPARAM l)
{
    if (m == WM_CREATE) {
        HFONT font = (HFONT)GetStockObject(DEFAULT_GUI_FONT);
        HWND c[6];
        int i;
        c[0] = CreateWindowA("STATIC", "PUMPKO " APP_VERSION, WS_CHILD | WS_VISIBLE, 20, 15, 460, 20, h, 0, s_app, 0);
        c[1] = CreateWindowA("STATIC", "Folder to install in (if you have PUMPKO already, the one it's in):", WS_CHILD | WS_VISIBLE, 20, 45, 460, 20, h, 0, s_app, 0);
        c[2] = s_path = CreateWindowExA(WS_EX_CLIENTEDGE, "EDIT", "C:\\sbbs\\xtrn\\PUMPKO", WS_CHILD | WS_VISIBLE | WS_TABSTOP | ES_AUTOHSCROLL, 20, 68, 460, 24, h, (HMENU)ID_PATH, s_app, 0);
        c[3] = CreateWindowA("STATIC", "A new one asks for your BBS's name, and whether to share scores and chat with\r\nother BBSes. An older one keeps its settings, players and scores.", WS_CHILD | WS_VISIBLE, 20, 104, 460, 40, h, 0, s_app, 0);
        c[4] = CreateWindowA("BUTTON", "Install", WS_CHILD | WS_VISIBLE | WS_TABSTOP | BS_DEFPUSHBUTTON, 20, 154, 160, 30, h, (HMENU)ID_INSTALL, s_app, 0);
        c[5] = s_status = CreateWindowA("STATIC", "", WS_CHILD | WS_VISIBLE, 20, 198, 460, 40, h, 0, s_app, 0);
        for (i = 0; i < 6; i++) SendMessageA(c[i], WM_SETFONT, (WPARAM)font, TRUE);
        SetFocus(s_path);
        return 0;
    }
    if (m == WM_COMMAND && LOWORD(w) == ID_INSTALL) { install(h); return 0; }
    if (m == WM_DESTROY) { PostQuitMessage(0); return 0; }
    return DefWindowProcA(h, m, w, l);
}
int WINAPI WinMain(HINSTANCE h, HINSTANCE prev, LPSTR cmd, int show)
{
    WNDCLASSA wc;
    MSG msg;
    HWND w;
    int quiet = !strncmp(cmd, "--quiet ", 8);
    (void)prev; s_app = h;
    if (quiet || !strncmp(cmd, "--update ", 9)) {
        char root[MAX_PATH], p[MAX_PATH + 40];
        const char *s = cmd + (quiet ? 8 : 9);
        size_t n = strlen(s);
        if (n >= 2 && s[0] == '"' && s[n - 1] == '"') { s++; n -= 2; }
        if (!n || n >= sizeof root) return 1;
        memcpy(root, s, n); root[n] = 0;
        snprintf(p, sizeof p, "%s\\pumpko.json", root);
        if (!there(p)) return 1;
        if (install_all(root)) return 0;
        if (!quiet) MessageBoxA(NULL, s_err, "PUMPKO wasn't updated", MB_ICONERROR);
        return 1;
    }
    memset(&wc, 0, sizeof wc);
    wc.lpfnWndProc = window; wc.hInstance = h; wc.lpszClassName = "PumpkoSetup"; wc.hbrBackground = (HBRUSH)(COLOR_BTNFACE + 1); wc.hCursor = LoadCursor(NULL, IDC_ARROW);
    RegisterClassA(&wc);
    w = CreateWindowA(wc.lpszClassName, "PUMPKO Setup", WS_OVERLAPPED | WS_CAPTION | WS_SYSMENU | WS_MINIMIZEBOX, CW_USEDEFAULT, CW_USEDEFAULT, 520, 290, NULL, NULL, h, NULL);
    ShowWindow(w, show);
    while (GetMessageA(&msg, NULL, 0, 0) > 0) if (!IsDialogMessageA(w, &msg)) { TranslateMessage(&msg); DispatchMessageA(&msg); }
    return 0;
}
