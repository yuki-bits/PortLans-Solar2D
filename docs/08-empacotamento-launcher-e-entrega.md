# 08 — Empacotamento, launcher e entrega

## Estrutura final do pacote

```
OnlyOne-versao-unica-.../
├── COMO-INSTALAR.txt
├── Only One.sh
├── Only One - Calibrar Analogico.sh
├── Only One - Teste de Video.sh
└── onlyone/
    ├── onlyone                 # binário do engine
    ├── run.sh                  # launcher comum (escolhe modo de vídeo)
    ├── LEIA-ME.txt
    ├── axis-map.txt
    ├── input-map.txt
    ├── onlyone.gptk
    ├── lib/                    # gl4es, SDL2, libs do sysroot
    ├── Resources/              # resource.car + assets + stubs
    └── save/                   # HOME do jogo (progresso/calibragem/logs)
```

## Por que separar os launchers

- `Only One.sh`: entrada do menu Ports; roda uma vez, tenta fallback de vídeo
  se o primeiro modo falhar com erro de vídeo explícito.
- `onlyone/run.sh`: escolhe a pilha de vídeo por aparelho e executa o binário.
- atalhos: `Calibrar Analogico` e `Teste de Video` exportam variáveis e
  chamam `Only One.sh`.

## Cuidado crítico: LD_PRELOAD e banner do gl4es

Alguns CFW (dArkOS/bigpemu) exportam `LD_PRELOAD=/opt/bigpemu/libGL.so.1`
globalmente.

O gl4es imprime banner no stdout no construtor. Isso contamina substituições
de comando:
- `$(dirname "$0")`
- `$(pwd)`
- `$(sed ...)`

Resultado clássico:
```
run.sh: line 3: cd: $'LIBGL: Initialising gl4es\n...'
/home/ark/LIBGL: Shutting down/onlyone: No such file or directory
EXIT CODE: 127
```

### Correção obrigatória

Antes de qualquer `$(...)`:
```sh
unset LD_PRELOAD
export LIBGL_NOBANNER=1
```

E guardar o preload original se for usar o gl4es do bigpemu:
```sh
ONLYONE_ORIG_PRELOAD="${LD_PRELOAD:-}"
unset LD_PRELOAD
export LIBGL_NOBANNER=1
```

Se o `control.txt`/`get_controls` do PortMaster reexportar preload, limpar de novo.

## Detecção de modo de vídeo

`run.sh` detecta:
- `/etc/os-release` (pan4elec, knulli/muos/batocera)
- `/proc/device-tree/compatible` (allwinner/sun50i/h700 -> system;
  rockchip/rk3326 -> auto-r36s)
- presença de `/dev/dri/card0`
- SDL2 do sistema

Se `ONLYONE_SDL_MODE` for definido, respeita.

## Fallback do launcher externo

`Only One.sh` pode repetir uma vez com outro modo **apenas** se o erro for de
vídeo explícito (ex.: `kmsdrm not available`, `No available video device`,
`Couldn't initialize SDL`).

Nunca repetir em:
- crash normal do jogo;
- saída normal;
- modo forçado por `ONLYONE_SDL_MODE`.

## Save e HOME

`run.sh` faz:
```sh
export HOME="$DIR/save"
```

Então o jogo grava tudo em `onlyone/save/`.

Apagar essa pasta zera progresso/calibragem.

## Logs

Manter log sempre, com rotação:
- `onlyone/onlyone_boot.log`
- `.1`, `.2`, `.3`
- incluir `EXIT CODE`

O log deve mostrar:
- modo de vídeo;
- SoC/DT;
- SDL2 encontrada;
- ldd;
- GL vendor/renderer;
- input.

## Empacotamento de libs

Copiar:
- gl4es (`libGL.so.1`, `libEGL.so.1`);
- SDL2 empacotada (com KMSDRM) — se usar modo bundled;
- libs do sysroot necessárias (exceto glibc base).

Não copiar o `lib` do sysroot inteiro (quebra comandos do host/CFW).

## Permissões no zip

No projeto de referência, o sistema de arquivos em `/sdcard` (FUSE) podia não preservar
`chmod`. Ao gerar zip,
definir modo explicitamente:
- launchers: `0755`;
- `onlyone/onlyone` e `onlyone/run.sh`: `0755`;
- resto: `0644`.

No projeto, foi usado um script Python com `zipfile` e `external_attr`.

## Entrega

Cada versão em `entregas/vN/`:
- zip principal;
- cópia FALLBACK (mesmo hash, nome alternativo);
- `.sha256`;
- `LEIA-ME.txt` com data, hash, mudanças.

## O que NÃO fazer

- Não colocar o libdir inteiro do sysroot no pacote.
- Não deixar `LD_PRELOAD` sujo.
- Não usar `chmod` como única garantia (FUSE pode perder).
- Não colocar anotações internas de desenvolvimento no zip de entrega.
- Não esquecer de preservar +x no binário e scripts.
- Não empacotar `resource.car` sem os assets soltos.
