# 17 — Perguntas frequentes

Respostas curtas para os problemas mais comuns. Cada resposta aponta o
documento com o detalhe completo.

---

## O jogo abre, tem áudio, mas a tela fica preta

Quase sempre é **modo de vídeo errado** ou pipeline gráfico incompatível.

1. Rode o atalho **Teste de Video**.
2. Veja no log qual modo foi usado (`=== VIDEO: modo ...`).
3. Teste outro modo:

```sh
ONLYONE_SDL_MODE=system bash "./Only One.sh"
ONLYONE_SDL_MODE=pan4elec bash "./Only One.sh"
ONLYONE_SDL_MODE=bigpemu bash "./Only One.sh"
ONLYONE_SDL_MODE=bundled bash "./Only One.sh"
```

Se o teste de vídeo mostrar as 4 cores, o problema é a cena/jogo. Se não
mostrar, o problema é o pipeline. Detalhes em
[04 — Vídeo](04-gl4es-sdl2-video.md).

---

## Aparece `EXIT CODE 127` e o caminho tem `LIBGL: Initialising gl4es`

O CFW exportou `LD_PRELOAD` com o gl4es do bigpemu, e o banner do gl4es
contaminou uma substituição de comando (`$(dirname ...)`, `$(pwd)`).

Correção no launcher, **antes de qualquer `$(...)`**:

```sh
ONLYONE_ORIG_PRELOAD="${LD_PRELOAD:-}"
unset LD_PRELOAD
export LIBGL_NOBANNER=1
```

Detalhes em
[08 — Empacotamento](08-empacotamento-launcher-e-entrega.md).

---

## `GLIBC_2.xx not found` / o binário nem inicia

O engine foi compilado em uma glibc mais nova que a do aparelho.

```sh
aarch64-linux-gnu-objdump -T onlyone/onlyone \
  | grep -o 'GLIBC_[0-9.]*' | sort -V | tail -1
```

Compile em rootfs compatível com o CFW (no projeto: glibc 2.30, binário com
máximo `GLIBC_2.29`). Detalhes em
[03 — Ambiente e build](03-preparacao-do-ambiente-e-build.md).

---

## `kmsdrm not available` ou `Couldn't initialize SDL`

A SDL2 escolhida não combina com o modo de vídeo.

- `system`, `pan4elec` e `bigpemu` usam a SDL2 do firmware.
- `bundled` usa a SDL2 empacotada, que precisa ter KMSDRM.

No Knulli, prefira `system`. No R36S, deixe o teste automático escolher.
Detalhes em [04 — Vídeo](04-gl4es-sdl2-video.md).

---

## Start e Select não funcionam

O aparelho pode expor esses botões em `gpio-keys`, não em `js*`.

1. Confirme no log se o evdev foi lido:

```text
[onlyone] input /dev/input/eventX 'NOME' ...
[onlyone] dispatch buttonStart down
```

2. Se o código aparecer como não mapeado, crie `onlyone/input-map.txt`:

```txt
314=buttonSelect
315=buttonStart
```

Detalhes em
[05 — Entrada e controles](05-entrada-controles-e-analogicos.md).

---

## L2/R2 viraram Select/Start sem querer

Em alguns kernels, Start/Select físicos aparecem como `BTN_TL2/BTN_TR2`.
Mapear L2/R2 é útil **só quando o aparelho não anuncia**
`BTN_SELECT`/`BTN_START` reais.

Controle por ambiente:

```sh
SOLAR2D_EVDEV_L2R2_AS_SELECTSTART=0   # desliga
SOLAR2D_EVDEV_L2R2_AS_SELECTSTART=1   # força
```

No RG35XX 2024/Knulli confirmado, os botões reais existem: não roube L2/R2.

---

## O analógico não move, está invertido ou o vertical anda para os lados

1. Rode o atalho **Calibrar Analogico**.
2. Se não resolver, ajuste `onlyone/save/axis-map.txt`:

```ini
[GO-Super Gamepad]
left_x=ABS_RX
left_y=ABS_RY
invert_x=1
invert_y=1
```

O caso clássico é `left_y=both` sendo expandido para eixos X. `left_x` deve
expandir para `ABS_X,ABS_RX`; `left_y`, para `ABS_Y,ABS_RY`.

Detalhes em
[05 — Entrada e controles](05-entrada-controles-e-analogicos.md).

---

## Como calibrar o analógico

Atalho **Only One - Calibrar Analogico**, ou:

```sh
ONLYONE_AXIS_CALIBRATE=1 bash "./Only One.sh"
```

Empurre o mesmo analógico nos 4 passos e segure até a barra encher. A
calibragem **não** roda automaticamente no primeiro boot por padrão.

---

## Como sair do jogo

Segure **Select+Start** (ou **Menu+Start**) por cerca de **800 ms**. Toque
rápido não sai.

```sh
ONLYONE_EXIT_HOLD_MS=1500   # muda o tempo
ONLYONE_NO_EXIT_HOTKEY=1    # desliga o combo
```

---

## O save não persiste ou dá `attempt to concatenate a nil value`

Dois suspeitos:

1. **HOME errado.** O launcher precisa definir `HOME` para a pasta `save/` do
   port.
2. **Stub de `plugin.openssl` vazio.** O jogo espera `version()` retornando
   valores seguros e um cipher reversível.

Teste fechando e abrindo o jogo. Detalhes em
[06 — Plugins, stubs e save](06-plugins-stubs-e-save.md).

---

## A barra de cooldown ou o fundo do menu aparecem errados

Máscara grayscale tratada como RGBA. No Linux, `PlatformBitmap::kMask` tem
**1 byte por pixel** e deve virar `Texture::kLuminance` — não `kRGBA`.

A correção fica em `librtt/Display/Rtt_PlatformBitmapTexture.cpp`. Detalhes em
[07 — Máscaras e bugs visuais](07-mascaras-graficos-e-bugs-visuais.md).

> A correção da v7 ainda precisa de confirmação no hardware.

---

## O wizard/calibragem não aparece ou o jogo crasha ao abrir

Pode ser:

- atlas de fonte do ImGui vazio (SIGSEGV em `ImGui::NewFrame`);
- estado GL vazado pelo ImGui (jogo só com áudio e tela preta);
- calibragem bloqueante no primeiro boot.

O padrão seguro é o jogo iniciar direto e a calibragem ser manual. Detalhes em
[04](04-gl4es-sdl2-video.md) e
[09](09-checklist-e-erros-para-evitar.md).

---

## Como forçar um modo de vídeo

```sh
ONLYONE_SDL_MODE=system bash "./Only One.sh"
ONLYONE_SDL_MODE=pan4elec bash "./Only One.sh"
ONLYONE_SDL_MODE=bigpemu bash "./Only One.sh"
ONLYONE_SDL_MODE=bundled bash "./Only One.sh"
```

Modo forçado **não** entra no fallback automático. Para ver o teste de vídeo:

```sh
ONLYONE_VIDEO_TEST=1 bash "./Only One.sh"
```

---

## Como saber qual modo de vídeo foi escolhido

```sh
cat onlyone/save/.video-mode
grep -E "VIDEO|GL vendor|EXIT" onlyone/onlyone_boot.log
```

Se o pacote ou as libs de vídeo mudarem, o teste roda de novo por causa da
assinatura em `.video-stamp`.

---

## O jogo fecha sozinho ou dá exit 139

1. Leia o `onlyone_boot.log` e o `EXIT CODE`.
2. Rode com diagnóstico:

```sh
ONLYONE_DEBUG=1 bash "./Only One.sh"
```

3. Para gerar backtrace em travamento:

```sh
timeout -s ABRT 30 bash "./Only One.sh"
```

Use `-s ABRT` (não `KILL`). As causas mais comuns estão em
[13 — Crash e tela preta](13-causas-de-crash-e-tela-preta.md).

---

## Não sai áudio

O port usa SDL2/OpenAL. Verifique:

- se as bibliotecas de áudio estão no pacote;
- se o dispositivo ALSA aparece no log;
- se o jogo não está mudo nas opções.

Áudio foi menos explorado que vídeo e controles neste projeto. Se o vídeo
funciona e o áudio não, o problema é na pilha de áudio do ambiente, não no
`resource.car`.

---

## Posso distribuir o port pronto?

Não. O conhecimento é para uso pessoal, a partir da **sua cópia** do jogo.
Não envie ports ao PortMaster nem a catálogos públicos. Este repositório não
inclui jogos nem assets.

---

## Onde peço ajuda ou envio um relato?

Abra uma issue no GitHub:

- **Relato de compatibilidade:** aparelho, CFW, modo de vídeo, o que funciona.
- **Problema em um port:** sintoma, log, teste de vídeo, como reproduzir.

Não anexe APK, assets, saves de terceiros ou dados pessoais.
