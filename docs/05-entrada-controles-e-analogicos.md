# 05 — Entrada, controles e analógicos

## Objetivo

Fazer os controles físicos do portátil funcionarem no jogo Solar2D sem
depender de X11 e sem quebrar aparelhos diferentes.

## Como a entrada foi lida

O port lê dispositivos em `/dev/input/`.

- Preferência: **evdev** (`event*`) — necessário especialmente no RG35XX 2024,
  onde Start/Select podem estar em `gpio-keys` que não aparece como `js*`.
- Fallback: `js*` (joystick legacy).

No Linux, o engine foi adaptado para mapear botões/eixos e gerar eventos que
o jogo entende.

## Por que evdev importa

Alguns aparelhos expõem:
- gamepad principal em um `event*`;
- botões extras (Start/Select/Menu/volume) em outro `event*` (ex.: `gpio-keys`).

Se ler só `js*`, pode perder Start/Select.

## Perfis

O projeto tratou principalmente:

- **R36S/RK3326/ArkOS/dArkOS**: família com variações de DTB/clone; analógicos
  podem vir trocados/invertidos.
- **Anbernic H700/Knulli** (RG35XX Plus/H/2024 etc.): mapeamento diferente;
  no RG35XX H o analógico esquerdo pode usar `ABS_Z/ABS_RZ`.
- **RG35XX 2024 sem analógico**: precisa funcionar no D-pad/botões.

## Mapeamento de botões

O jogo espera nomes lógicos como:
- `buttonA`, `buttonB`, `buttonX`, `buttonY`
- `buttonStart`, `buttonSelect`
- `up`, `down`, `left`, `right`

O arquivo `onlyone/input-map.txt` permite remapear por código Linux:

```txt
314=buttonSelect
315=buttonStart
```

Formato aceito: `CODIGO=NOME` (ou `CODIGO:NOME`).

Locais:
- `onlyone/input-map.txt`
- `onlyone/save/input-map.txt` (override)
- `ONLYONE_INPUT_MAP=/caminho`

## Diagnóstico de botão

No log:

```text
[onlyone] probe /dev/input/eventX 'NOME' -> ...
[onlyone] input /dev/input/eventX 'NOME' ...
[onlyone]   start=315:buttonStart select=314:buttonSelect
[onlyone] INPUT 'NOME' key=315 value=1 name=(nao mapeado)
[onlyone] dispatch buttonStart down (code=315)
```

Interpretação:
- `start=- select=-`: código não reconhecido; use `input-map.txt`.
- `name=(nao mapeado)`: evento chegou, mas não foi traduzido.
- `dispatch ...`: evento chegou ao runtime; se o jogo não reagiu, o problema
  é no jogo/mapeamento lógico.

## Caso real: L2/R2 como Start/Select

Em alguns kernels Anbernic, Start/Select físicos podem aparecer como
`BTN_TL2/BTN_TR2` em vez de `BTN_SELECT/BTN_START`.

Regra usada:
- se o aparelho **não** anuncia `BTN_SELECT/BTN_START`, pode mapear L2->Select
  e R2->Start;
- se anuncia os dois (caso RG35XX 2024/Knulli confirmado), **não** roubar
  L2/R2.

Controle por ambiente:
```sh
SOLAR2D_EVDEV_L2R2_AS_SELECTSTART=1   # força
SOLAR2D_EVDEV_L2R2_AS_SELECTSTART=0   # desliga
```

## Analógicos

O jogo lê eixo lógico `x/y` para movimento. O problema é que o hardware pode
expor o stick esquerdo como:
- `ABS_X/ABS_Y`
- `ABS_RX/ABS_RY`
- `ABS_Z/ABS_RZ`
- ou combinação trocada/invertida.

### axis-map.txt

```ini
[GO-Super Gamepad]
left_x=ABS_RX
left_y=ABS_RY
invert_x=0
invert_y=1
```

Aceita `ABS_X,ABS_RX` ou `both` para cobrir clones.

Ordem de leitura (último vence):
- `<pasta do binário>/axis-map.txt`
- `./axis-map.txt`
- `$HOME/axis-map.txt` (normalmente `onlyone/save/axis-map.txt`)
- `$ONLYONE_AXIS_MAP`

## Calibragem

A calibragem serve para descobrir qual eixo físico corresponde a
cima/baixo/esquerda/direita.

### Como usar

Atalho: **Only One - Calibrar Analogico**.

Ou:
```sh
ONLYONE_AXIS_CALIBRATE=1 bash "./Only One.sh"
```

Fluxo:
- 4 passos: cima, baixo, esquerda, direita.
- empurre o mesmo analógico e segure até a barra encher.
- mostra o eixo lido em tempo real.
- B por 2s pula.
- sem movimento por 30s, continua com mapa atual.

### Decisão importante da v5

Não rodar calibragem automaticamente no primeiro boot por padrão.
Motivo: podia prender o usuário numa tela confusa/invisível antes do jogo.

O padrão seguro:
- jogo inicia direto;
- mapa padrão aceita os dois analógicos comuns;
- calibragem manual pelo atalho.

Para forçar auto no primeiro boot:
```sh
ONLYONE_AXIS_AUTOCALIBRATE=1 bash "./Only One.sh"
```

## Bug real de calibragem

Quando o fallback gravava `left_y=both`, o parser expandia `both` sempre para
eixos X (`ABS_X,ABS_RX`). Resultado: eixo vertical virava horizontal.

Correção: expandir `both` conforme o campo:
- `left_x` -> `ABS_X,ABS_RX`
- `left_y` -> `ABS_Y,ABS_RY`

## Saída do jogo

O jogo não tem botão de quit confiável no fluxo alvo. Foi adicionada hotkey:

- segurar **Select+Start** (ou Menu+Start) por ~800 ms.
- toque rápido não sai.

Desativar:
```sh
ONLYONE_NO_EXIT_HOTKEY=1
```

Ajustar tempo:
```sh
ONLYONE_EXIT_HOLD_MS=1500
```

## O que NÃO fazer

- Não mapear só por `js*` quando o aparelho tem botões em `gpio-keys`.
- Não hardcodar um perfil e quebrar os outros.
- Não roubar L2/R2 no RG35XX 2024 se Start/Select reais existem.
- Não rodar calibragem bloqueante no primeiro boot.
- Não assumir que `ABS_RX/RY` é sempre o analógico direito.
- Não ignorar faixa invertida (min/max invertidos) nos eixos.
