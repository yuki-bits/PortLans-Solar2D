# 15 — Hashes e versões da combinação que funcionou

Registro da build final v7 (07/12/2026). Serve para conferir se você está
usando exatamente o mesmo conjunto.

## Engine

| Item | Valor |
|---|---|
| Fonte | `/root/src/corona` |
| Alvo CMake | `Solar2D` |
| Build | `/root/src/corona/build-eoan/Solar2D` |
| glibc máxima | `GLIBC_2.29` |
| Binário de build (não stripped) | `2e1d5f7038892c6dd5b847f2f4269b2ef8c327ad046e75b68eb552c2f656eff9` |
| Binário empacotado (stripped) | `386fc9fbeb59eb24e7c40a63bfdd013895a73ae404edcad5f23865d293834114` |

Comando de build:

```bash
cd /root/src/corona
LD_LIBRARY_PATH=/root/eoan-cc-libs ninja -C build-eoan Solar2D -j2
```

## gl4es

| Item | Valor |
|---|---|
| Fonte | `/root/src/gl4es` |
| Commit | `8b1a3da` |
| Versão | 1.1.7 |
| Libs | `libGL.so.1`, `libEGL.so.1` |
| Flags principais | `NOX11=ON`, `NOEGL=OFF`, `DEFAULT_ES=2`, `EGL_WRAPPER=ON`, `GLX_STUBS=ON` |

## SDL2

| Item | Valor |
|---|---|
| Fonte/build | SDL2 2.0.20 com KMSDRM |
| Soname | `libSDL2-2.0.so.0.18.2` |
| Lib empacotada | `onlyone/lib/libSDL2-2.0.so.0` |

## Launcher

| Item | Valor |
|---|---|
| `onlyone/run.sh` | `c1ed6088161f105e8daff4c1434c819572091136d61c13bf9087e39ab6bf6745` |

## Entrega v7

| Item | Valor |
|---|---|
| Zip | `entregas/v7/OnlyOne-versao-unica-2026-12-07g.zip` |
| SHA-256 | `220c50f72a3a475b0d4af19e3117ce37a0ebae70edfe751b8131048bbc1ee72f` |
| Tamanho | 47 143 001 bytes |
| Entradas | 497 |
| FALLBACK | mesmo hash |

## Como conferir

```bash
sha256sum /root/src/corona/build-eoan/Solar2D
sha256sum versao-unica/onlyone/onlyone
sha256sum versao-unica/onlyone/run.sh
sha256sum entregas/v7/*.zip
aarch64-linux-gnu-objdump -T versao-unica/onlyone/onlyone \
  | grep -o 'GLIBC_[0-9.]*' | sort -V | tail -1
```

## Observação

Hashes provam que o arquivo é o mesmo. Não provam que o aparelho vai funcionar.
O teste no hardware continua sendo a validação final.
