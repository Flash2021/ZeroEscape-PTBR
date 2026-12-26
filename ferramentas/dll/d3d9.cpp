// Auxiliar da traducao PT-BR de 999 (Zero Escape: The Nonary Games). Autor: Flash21
// O jogo carrega este d3d9.dll, que repassa tudo ao d3d9.dll do Windows. Quando o jogo ja abriu e pede o Direct3D,
// troca na memoria os textos que ficam dentro do ze1.exe. Nao altera nenhum arquivo e nao toca na conferencia da Steam.
// So troca se cada texto em ingles estiver exatamente onde deveria; em qualquer outro programa ou versao, nao faz nada.
#include <windows.h>
#include <string.h>
#include "textos.h"   // gerado por faz_dll.py: struct T { DWORD texto, ponteiro; const char *en, *pt; }

static HMODULE real;
static BYTE *base;   // so o teste muda
static bool cabe(BYTE *b, DWORD tam, DWORD rva, DWORD n) { return rva < tam && n <= tam - rva; }

static void troca() {
    static LONG feito = 0;
    if (InterlockedExchange(&feito, 1)) return;
    BYTE *b = base ? base : (BYTE *)GetModuleHandleW(NULL);
    IMAGE_NT_HEADERS *nt = (IMAGE_NT_HEADERS *)(b + ((IMAGE_DOS_HEADER *)b)->e_lfanew);
    DWORD tam = nt->OptionalHeader.SizeOfImage;
    if (nt->FileHeader.TimeDateStamp != CARIMBO || tam != TAMANHO) return;
    for (int i = 0; i < N_TEXTOS; i++) {
        const T &t = textos[i];
        DWORD n = (DWORD)strlen(t.en) + 1;
        if (!cabe(b, tam, t.texto, n) || memcmp(b + t.texto, t.en, n)) return;
        if (t.ponteiro && (!cabe(b, tam, t.ponteiro, 4) || *(BYTE **)(b + t.ponteiro) != b + t.texto)) return;
    }
    for (int i = 0; i < N_TEXTOS; i++) {
        const T &t = textos[i];
        DWORD a, n = t.ponteiro ? 4 : (DWORD)strlen(t.pt) + 1;
        BYTE *p = b + (t.ponteiro ? t.ponteiro : t.texto);
        if (!VirtualProtect(p, n, PAGE_READWRITE, &a)) continue;
        if (t.ponteiro) *(const char **)p = t.pt; else memcpy(p, t.pt, n);
        VirtualProtect(p, n, a, &a);
    }
}

static FARPROC pega(const char *nome) {
    if (!real) {
        wchar_t c[MAX_PATH + 16];
        UINT n = GetSystemDirectoryW(c, MAX_PATH);
        if (!n || n >= MAX_PATH) return NULL;
        lstrcatW(c, L"\\d3d9.dll");
        real = LoadLibraryW(c);
    }
    return real ? GetProcAddress(real, nome) : NULL;
}

extern "C" {
void *WINAPI P_Create9(UINT v) { troca(); auto f = (void *(WINAPI *)(UINT))pega("Direct3DCreate9"); return f ? f(v) : NULL; }
HRESULT WINAPI P_Create9Ex(UINT v, void **o) { troca(); auto f = (HRESULT(WINAPI *)(UINT, void **))pega("Direct3DCreate9Ex"); return f ? f(v, o) : E_FAIL; }
int WINAPI P_Begin(DWORD c, LPCWSTR s) { auto f = (int(WINAPI *)(DWORD, LPCWSTR))pega("D3DPERF_BeginEvent"); return f ? f(c, s) : -1; }
int WINAPI P_End() { auto f = (int(WINAPI *)())pega("D3DPERF_EndEvent"); return f ? f() : -1; }
DWORD WINAPI P_Status() { auto f = (DWORD(WINAPI *)())pega("D3DPERF_GetStatus"); return f ? f() : 0; }
BOOL WINAPI P_Repeat() { auto f = (BOOL(WINAPI *)())pega("D3DPERF_QueryRepeatFrame"); return f ? f() : FALSE; }
void WINAPI P_Marker(DWORD c, LPCWSTR s) { auto f = (void(WINAPI *)(DWORD, LPCWSTR))pega("D3DPERF_SetMarker"); if (f) f(c, s); }
void WINAPI P_Options(DWORD o) { auto f = (void(WINAPI *)(DWORD))pega("D3DPERF_SetOptions"); if (f) f(o); }
void WINAPI P_Region(DWORD c, LPCWSTR s) { auto f = (void(WINAPI *)(DWORD, LPCWSTR))pega("D3DPERF_SetRegion"); if (f) f(c, s); }
}
BOOL WINAPI DllMain(HINSTANCE h, DWORD r, LPVOID) { if (r == DLL_PROCESS_ATTACH) DisableThreadLibraryCalls(h); return TRUE; }
