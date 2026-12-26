// confere a troca sem abrir o jogo: mapeia o ze1.exe (sem executar) e chama a mesma rotina
#define TESTE
#include "d3d9.cpp"
#include <stdio.h>
int main(int c, char **v) {
    HMODULE m = LoadLibraryExA(v[1], NULL, DONT_RESOLVE_DLL_REFERENCES); if (!m) { printf("nao mapeou %lu\n", GetLastError()); return 1; }
    BYTE *b = (BYTE *)m; int ok = 0;
    // o ponteiro no arquivo vale para a base 0x400000; se mapeou em outra, ajusta para o teste
    for (int i = 0; i < N_TEXTOS; i++) if (textos[i].ponteiro) { DWORD a; VirtualProtect(b + textos[i].ponteiro, 4, PAGE_READWRITE, &a); *(BYTE **)(b + textos[i].ponteiro) = b + textos[i].texto; }
    if (c > 2) { DWORD a; VirtualProtect(b + textos[3].texto, 4, PAGE_READWRITE, &a); b[textos[3].texto] = 'X'; }
    base = b; troca();
    for (int i = 0; i < N_TEXTOS; i++) { const char *t = textos[i].ponteiro ? *(char **)(b + textos[i].ponteiro) : (char *)b + textos[i].texto; ok += !strcmp(t, textos[i].pt); }
    printf("%d de %d trocados\n", ok, N_TEXTOS);
    void *d = P_Create9(32); printf("Direct3D %s\n", d ? "ok" : "nulo"); return 0;
}
