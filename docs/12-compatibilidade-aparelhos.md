# 12 — Compatibilidade por aparelho

Este documento separa o que foi **confirmado em teste** do que é
**esperado/detectado**. Não invente compatibilidade que não foi testada.

## Matriz resumida

| Aparelho / CFW | SoC/GPU | Vídeo | Controles | Estado |
|---|---|---|---|---|
| R36S / ArkOS / dArkOS | RK3326 / Mali-G31 | testa e memoriza (`bigpemu`→`pan4elec`→`bundled`) | evdev + axis-map | testado (imagem OK, saída OK) |
| Anbernic RG35XX Plus / Knulli | H700 / Mali-G31 | `system` (SDL2 do firmware) | evdev + perfis H700 | testado (vídeo OK na v5/v6) |
| RG35XX 2024 / Knulli (sem analógico) | H700 | `system` | evdev, Start/Select 314/315 | testado por log de input |
| Pan4ELEC (ex.: BatleXP G350) | Mali | `pan4elec` + `LIBGL_NOTEST` | evdev | detectado por `/etc/os-release` |
| Aparelho desconhecido com DRM | — | entra em `auto-r36s` (testa) | evdev | fallback |

## R36S / ArkOS / dArkOS

### O que funcionou

- Modo de vídeo escolhido por teste real na primeira abertura.
- Ordem: `bigpemu` (se houver gl4es do CFW) → `pan4elec` → `bundled`.
- Cache em `onlyone/save/.video-mode`.
- Resultado real: imagem, `ONLY ONE START GAME`, calibragem
  `left_x=ABS_RX left_y=ABS_RY invert_x=1 invert_y=1`, `EXIT CODE: 0`.

### Cuidados

- dArkOS/bigpemu pode exportar `LD_PRELOAD` com gl4es e banner no stdout.
- Alguns clones trocam/invertem o stick esquerdo.
- Não forçar `bundled` sem testar.

## Anbernic RG35XX Plus / H700 / Knulli

### O que funcionou

- `system`: SDL2/EGL/GLES do firmware.
- Não precisa testar vídeo (vai direto no modo do firmware).
- Controles por evdev; perfis H700.

### Cuidados

- A SDL2 empacotada com KMSDRM pode falhar (`kmsdrm not available`).
- No RG35XX H, o analógico esquerdo pode ser `ABS_Z/ABS_RZ`
  (direito `ABS_RX/ABS_RY`). O engine detecta.
- Knulli/muOS/Batocera: detecção por `/etc/os-release`.

## RG35XX 2024 (sem analógico)

### O que funcionou

- D-pad e botões.
- Start/Select em `gpio-keys` (evdev): `314=Select`, `315=Start`.
- L2/R2 **não** devem roubar Start/Select quando os botões reais existem.

### Cuidados

- Ler só `js*` pode perder Start/Select.
- Ter `input-map.txt` para emergência.

## Pan4ELEC

### O que é

CFW em que o modo `pan4elec` foi pensado:
- SDL2/EGL/GLES do firmware;
- gl4es do pacote;
- `LIBGL_NOTEST=1`.

### Cuidados

- `LIBGL_NOTEST` é importante no Mali para evitar sonda EGL que deixa a
  tela preta.

## Aparelho desconhecido com DRM

Se o device-tree não puder ser lido e existir `/dev/dri/card0`, o launcher
entra em `auto-r36s` em vez de adivinhar `bundled`. Isso evita piorar em
aparelhos não mapeados.

## O que NÃO afirmar

- Não dizer que um aparelho funciona se só foi testado em outro.
- Não dizer que o áudio funciona se só a imagem foi testada.
- Não prometer 100% sem teste real.
- Não generalizar “Mali funciona” — modelo/driver/CFW importam.
