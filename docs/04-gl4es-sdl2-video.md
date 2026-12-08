# 04 — Vídeo: gl4es, SDL2, EGL/GLES e tela preta

Este foi o ponto mais sensível do port.

## Sintoma clássico

- jogo abre;
- áudio toca;
- tela fica preta;
- às vezes só o menu/wizard não aparece.

Pode haver mais de uma causa diferente com o mesmo sintoma.

## Camadas do vídeo

1. SDL2 abre janela/contexto.
2. EGL/GLES fornece contexto gráfico.
3. gl4es traduz chamadas GL do engine para GLES.
4. O engine desenha.
5. O framebuffer/painel realmente mostra a imagem.

Um "desenhou" no GL não garante que apareceu no painel.

## Por que gl4es

Solar2D no Linux usa API estilo OpenGL desktop. Os GPUs dos portáteis
(Mali etc.) expõem GLES.

Solução: usar `libGL.so.1` do gl4es. Também foi necessário o `libEGL.so.1`
do gl4es (wrapper EGL) em alguns cenários.

## Modos de vídeo usados

### system
Usa SDL2/EGL/GLES do firmware.
Bom para Knulli/Anbernic H700 quando o firmware já tem stack gráfica correta.

### pan4elec
Usa SDL2 do firmware + gl4es do pacote + `LIBGL_NOTEST=1`.
Foi caminho importante no R36S.

### bigpemu
Usa SDL2/EGL/GLES do firmware + `libGL.so.1` herdado do bigpemu (dArkOS).
Foi o caminho histórico que deu imagem no R36S em alguns casos.

### bundled
Usa SDL2 empacotada (com KMSDRM) + libs do pacote.
Pode funcionar em alguns aparelhos, mas no R36S testado deu risco de
`EGL_BAD_DISPLAY`/tela preta dependendo do cenário.

## R36S: não adivinhar

O erro da v5 foi escolher `bundled` por heurística. Funcionou em parte dos
testes anteriores, mas não garantiu imagem.

A correção da v6 foi: **testar de verdade** na primeira abertura.

Ordem no R36S (`auto-r36s`):
1. `bigpemu` (se existir gl4es do CFW)
2. `pan4elec`
3. `bundled`

O teste desenha 4 cores, lê pixel do GL e lê pixel do framebuffer `/dev/fb0`.
Só aceita quando as 4 cores baterem.

Cache:
- `onlyone/save/.video-mode` — modo escolhido
- `onlyone/save/.video-stamp` — assinatura do pacote/binário/libs de vídeo

Se o pacote mudar, o teste roda de novo.

## Teste de vídeo manual

Existe atalho "Only One - Teste de Video" (`ONLYONE_VIDEO_TEST=1`).
Ele pinta cores fortes e registra no log:

- driver SDL
- renderer/vendor/version GL
- drawable/context
- pixel lido do GL
- pixel lido do framebuffer

Use isso para separar:
- problema de pipeline de vídeo;
- problema do jogo/cena.

## Causas reais de tela preta encontradas

### 1) SDL2/KMSDRM errada
No Knulli, forçar a SDL2 empacotada sem stack compatível pode dar
`kmsdrm not available`.

### 2) EGL errado
O EGL do sistema pode recusar contexto que o engine pede. O wrapper
`libEGL.so.1` do gl4es ajuda.

### 3) `LIBGL_NOTEST`
Necessário em alguns modos (`pan4elec`) para evitar sonda EGL que bagunça o
Mali/painel.

### 4) Estado GL vazado pelo ImGui
O wizard/calibragem desenhava com pipeline fixed-function e deixava estado
sujo para o Solar2D (blend, matrix mode, viewport/scissor, textura ativa,
texenv etc.). Resultado: áudio tocava, imagem preta.

Correção: salvar/restaurar estado GL completo ao redor do draw do ImGui.

### 5) Desenhou no GL mas não apareceu no painel
Por isso o selftest lê `/dev/fb0` também, não só `glReadPixels`.

## O que NÃO fazer

- Não forçar `bundled` em todo aparelho.
- Não assumir que "GL draw OK" = imagem na tela.
- Não remover `LIBGL_NOTEST` do modo pan4elec sem testar no aparelho.
- Não deixar ImGui mexer no GL sem restaurar estado.
- Não depender de X11.
- Não usar SDL2 do sistema no modo bundled sem saber o que está fazendo.

## Logs úteis

No `onlyone_boot.log`:
- `=== VIDEO: modo ... ===`
- `[onlyone] VIDEO driver=...`
- `[onlyone] GL vendor=... renderer=... version=...`
- `=== VIDEO: selftest modo ... = exit ...`
- `video-selftest-*.log`
- `pixel=... fb0=... matched=N/4`

## Variáveis úteis

```sh
ONLYONE_SDL_MODE=system|pan4elec|bigpemu|bundled
ONLYONE_NO_VIDEO_AUTOTEST=1
ONLYONE_VIDEO_TEST=1
ONLYONE_DEBUG=1
LIBGL_ES=2
LIBGL_GL=21
LIBGL_NOTEST=1
SDL_VIDEODRIVER=kmsdrm
```
