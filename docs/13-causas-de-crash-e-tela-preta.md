# 13 — Causas de crash e tela preta (diagnóstico rápido)

Tabela sintoma → causa provável → correção → como confirmar.

## Crash antes de qualquer imagem

| Sintoma | Causa provável | Correção | Confirmação |
|---|---|---|---|
| `GLIBC_2.xx not found` | binário compilado com glibc nova | compilar em rootfs compatível | `objdump -T` |
| `EXIT CODE 127`, caminho com `LIBGL: Initialising gl4es` | `LD_PRELOAD` do CFW + banner no stdout | `unset LD_PRELOAD`; `LIBGL_NOBANNER=1` | log limpo e `DIR` correto |
| `kmsdrm not available` | SDL2 empacotada sem stack KMSDRM compatível | usar modo `system`/firmware | `=== VIDEO: modo system` |
| `No available video device` | driver SDL errado | escolher SDL2 do firmware ou KMSDRM correto | `VIDEO driver=` no log |
| `Couldn't initialize SDL` | SDL2/EGL incompatível | trocar modo de vídeo | fallback do launcher |
| exit 139 no init | contexto GL inválido / destrutor sem contexto | checar nulos; não desligar ImGui sem contexto | backtrace |

## Abre, tem áudio, mas tela preta

| Sintoma | Causa provável | Correção | Confirmação |
|---|---|---|---|
| áudio + preto | modo de vídeo errado | testar `system`/`pan4elec`/`bundled` | `=== VIDEO: modo` |
| áudio + preto no R36S | `bundled` forçado | usar `auto-r36s`/teste real | `matched=4/4` |
| áudio + preto no Mali | falta `LIBGL_NOTEST=1` | manter no `pan4elec` | teste de vídeo |
| áudio + preto após wizard | ImGui vazou estado GL | salvar/restaurar estado | sumiu após correção |
| GL lê cor, painel preto | desenhou em FBO, não no painel | ler `/dev/fb0` também | `fb0=` no log |

## Crash na calibragem / wizard

| Sintoma | Causa provável | Correção | Confirmação |
|---|---|---|---|
| SIGSEGV em `ImGui::NewFrame` | atlas de fonte vazio | construir fonte + fail-safe | sem crash |
| wizard invisível | pipeline ImGui incompatível | renderer fixed-function + estado | wizard aparece |
| jogo não começa | wizard bloqueando | calibragem manual por padrão | jogo inicia direto |
| analógico vertical move para os lados | `both` expandido como X | expandir por campo | `left_y=ABS_Y,ABS_RY` |

## Crash no save

| Sintoma | Causa provável | Correção | Confirmação |
|---|---|---|---|
| `attempt to concatenate a nil value` | stub de openssl retorna nil/1 valor | `version()` com múltiplos valores | save abre |
| save some | HOME errado | `HOME=onlyone/save` | arquivos em `save/` |
| save corrompe | cipher stub não reversível | pass-through íntegro | fechar/abrir |

## Bug visual de máscara

| Sintoma | Causa provável | Correção | Confirmação |
|---|---|---|---|
| barra de cooldown com faixa | `kMask` 1 byte/pixel lido como RGBA | `kLuminance` | efeito correto |
| fundo de menu errado | mesma máscara | mesma correção | menu correto |
| textura preta | formato de textura errado | casar formato com buffer | sem preto |

## Controles

| Sintoma | Causa provável | Correção | Confirmação |
|---|---|---|---|
| Start/Select não funcionam | lendo só `js*` | evdev + `input-map.txt` | `dispatch buttonStart` |
| L2 vira Select sem querer | mapeamento agressivo | só mapear se não houver BTN_SELECT | ombros normais |
| analógico morto | eixo não detectado | `axis-map.txt`/calibragem | eixo no log |
| eixo invertido | DTB/clone | `invert_x/y` | direção correta |

## Ordem de diagnóstico recomendada

1. O binário abre? (glibc)
2. O launcher chega ao `exec`? (LD_PRELOAD/banner)
3. O SDL/EGL cria contexto? (modo de vídeo)
4. O teste de vídeo mostra 4 cores? (pipeline)
5. O jogo desenha? (cena/assets)
6. Os controles chegam? (evdev/input-map)
7. O save funciona? (stub/HOME)

Não pule etapas. Cada uma tem log próprio.
