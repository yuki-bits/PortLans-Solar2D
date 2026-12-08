# Histórico do port de referência

Registro das mudanças do port **Only One**, que originou esta documentação.
Cada versão foi entregue como pacote fechado, com hash e LEIA-ME próprio.

## v7 — 07/12/2026

- Corrigido o upload da máscara grayscale usada pela barra de cooldown:
  `PlatformBitmap::kMask` passou a mapear para `Texture::kLuminance` também no
  Linux, casando com o buffer de **1 byte por pixel**.
- Créditos do jogo, do port e das ferramentas adicionados aos textos do
  pacote (`COMO-INSTALAR.txt` e `onlyone/LEIA-ME.txt`).
- Pacote final gerado com `resource.car`, assets soltos, stubs, launcher,
  bibliotecas e save.
- **Pendente:** confirmar a correção da máscara no R36S e no Anbernic.

## v6

- R36S passou a **testar de verdade** o modo de vídeo na primeira abertura:
  `bigpemu` → `pan4elec` → `bundled`.
- Modo escolhido memorizado em `onlyone/save/.video-mode`.
- Anbernic/Knulli (H700) mantido em `system`, sem teste automático.
- Fallback automático só em erro explícito de vídeo e quando o modo não foi
  forçado por `ONLYONE_SDL_MODE`.

## v5

- Calibragem de analógico deixou de rodar automaticamente no primeiro boot
  por padrão; passou a ser manual pelo atalho.
- Correções no mapeamento de eixos, incluindo a expansão de `both` conforme o
  campo (`left_x` usa eixos X; `left_y` usa eixos Y).
- Ajustes para não roubar L2/R2 em aparelhos que têm `BTN_SELECT`/`BTN_START`
  reais.

## v1 a v4

- Primeira versão funcional: engine Solar2D compilada para ARM64 com glibc
  compatível, gl4es, SDL2, leitura de controles por evdev, stubs de plugins
  Android, save com stub de `plugin.openssl` e launcher com log.
- Histórico detalhado de cada tentativa ficou no LEIA-ME do projeto de
  referência, não neste repositório.

## O que ainda falta validar

- Correção da máscara/cooldown no hardware (R36S e Anbernic).
- Comportamento em outros jogos Solar2D, com outros plugins e versões de
  engine.
- Áudio em CFWs que não foram testados.
