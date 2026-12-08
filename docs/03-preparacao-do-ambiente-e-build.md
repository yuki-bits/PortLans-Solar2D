# 03 — Preparação do ambiente e build

## Regra crítica: compatibilidade de glibc

O portátil R36S/ArkOS testado usa glibc antiga (Ubuntu 19.10 / glibc 2.30).
Se você compilar num Ubuntu novo, o binário pode exigir `GLIBC_2.38+` e não
vai abrir no aparelho.

### Como verificar

```bash
aarch64-linux-gnu-objdump -T ./onlyone | grep -o 'GLIBC_[0-9.]*' | sort -V | tail -1
```

O objetivo neste projeto foi: **máximo GLIBC_2.29**.

## O que NÃO fazer

- Não rodar `platform/linux/setup_dev.sh` cegamente.
  Ele instala pacotes desktop (GTK/WebKit/Xorg) e pode bagunçar ambiente.
- Não usar o binário compilado no host novo como artefato final para ArkOS antigo.
- Não misturar libs do sistema novo no pacote sem conferir glibc.

## Estratégia que funcionou

1. Ter o código da Solar2D em `/root/src/corona`.
2. Ter um rootfs compatível: Ubuntu 19.10 (eoan), glibc 2.30.
3. Compilar o engine dentro/desse ambiente compatível.
4. Compilar `gl4es` compatível também.
5. Empacotar libs necessárias.

## Dependências típicas (dev)

Para o player Linux, os cabeçalhos/libs comuns incluem:

- SDL2
- OpenAL
- OpenGL headers (para compilar) / GLES no device
- zlib, libpng, libjpeg
- freetype
- openssl/crypto
- curl
- alsa, drm, gbm, udev (conforme build)

Mas a lista exata depende da árvore da Solar2D. No projeto, a compilação final
funcionou com toolchain/rootfs eoan e libs empacotadas.

## CMake/Build

O build do player foi feito com Ninja:

```bash
cd /root/src/corona
LD_LIBRARY_PATH=/root/eoan-cc-libs ninja -C build-eoan Solar2D -j2
```

Binário gerado:
- `/root/src/corona/build-eoan/Solar2D`

## Conferências após compilar

```bash
ls -la /root/src/corona/build-eoan/Solar2D
file /root/src/corona/build-eoan/Solar2D
aarch64-linux-gnu-objdump -T /root/src/corona/build-eoan/Solar2D | grep -o 'GLIBC_[0-9.]*' | sort -V | tail -1
sha256sum /root/src/corona/build-eoan/Solar2D
```

## Sobre o gl4es

O player Solar2D Linux pede OpenGL desktop. O Mali do portátil é GLES.
O gl4es traduz GL -> GLES.

Arquivos importantes:
- `libGL.so.1`
- `libEGL.so.1` (wrapper EGL do gl4es)

O wrapper EGL foi essencial para aceitar o contexto pedido pelo engine em
ambientes onde o EGL do sistema rejeitaria.

## Sobre SDL2

O pacote usa SDL2 com suporte KMSDRM para modo `bundled`.
Também existem modos que usam SDL2 do firmware (`system/pan4elec/bigpemu`).

Não use a SDL2 errada para o modo errado:
- `bundled` espera a SDL2 empacotada (com KMSDRM).
- `system/pan4elec/bigpemu` usam a SDL2 do firmware.

## Símbolo/diagnóstico útil

Para confirmar que a correção entrou no binário:

```bash
strings build-eoan/Solar2D | grep onlyone
aarch64-linux-gnu-nm -an build-eoan/Solar2D | grep ImFontAtlas
```

(ajuste conforme a correção procurada.)
