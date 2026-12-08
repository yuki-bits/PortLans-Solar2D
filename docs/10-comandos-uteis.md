# 10 — Comandos úteis

## Build do engine

```bash
cd /root/src/corona
LD_LIBRARY_PATH=/root/eoan-cc-libs ninja -C build-eoan Solar2D -j2
```

## Conferir glibc máxima

```bash
aarch64-linux-gnu-objdump -T /root/src/corona/build-eoan/Solar2D \
  | grep -o 'GLIBC_[0-9.]*' | sort -V | tail -1
```

## Ver informações do binário

```bash
file /root/src/corona/build-eoan/Solar2D
sha256sum /root/src/corona/build-eoan/Solar2D
```

## Extrair resource.car

```bash
python3 tools/car_extract.py "caminho/assets/resource.car" /tmp/resource_extraido
```

## Gerar pacote

O script `make_dist.sh` do projeto de referência não faz parte deste
repositório porque contém caminhos e decisões daquele port. A lógica está
descrita em `08-empacotamento-launcher-e-entrega.md`.

No projeto de referência, o uso era:

```bash
cd "/mnt/sdcard/projeto Only One"

bash port/tools/make_dist.sh \
  /root/src/corona/build-eoan/Solar2D \
  "game_onlyone/apk_extracted/assets" \
  port/stubs /root/rootfs-eoan \
  /tmp/opencode/dist_v7
```

Saída em `/tmp/opencode/dist_v7/onlyone`. Adapte os caminhos ao seu projeto.

## Gerar zip preservando +x

```bash
python3 /tmp/opencode/make_zip_unique.py \
  "entregas/v7/OnlyOne-versao-unica-2026-12-07g.zip"
```

## Conferir zip

```bash
unzip -t arquivo.zip
unzip -Z -l arquivo.zip | grep -E 'Only One|onlyone/onlyone$|run.sh$'
unzip -l arquivo.zip | tail -2
```

## Rodar no aparelho com diagnóstico

```bash
ONLYONE_DEBUG=1 bash "./Only One.sh"
ONLYONE_VIDEO_TEST=1 bash "./Only One.sh"
ONLYONE_SDL_MODE=system bash "./Only One.sh"
ONLYONE_SDL_MODE=pan4elec bash "./Only One.sh"
ONLYONE_SDL_MODE=bigpemu bash "./Only One.sh"
ONLYONE_SDL_MODE=bundled bash "./Only One.sh"
ONLYONE_NO_VIDEO_AUTOTEST=1 bash "./Only One.sh"
ONLYONE_AXIS_CALIBRATE=1 bash "./Only One.sh"
```

## Ver log

```bash
tail -n 200 onlyone/onlyone_boot.log
grep -E 'VIDEO|GL |axis|input|EXIT' onlyone/onlyone_boot.log
ls -la onlyone/save/video-selftest-*.log
```

## Testar watchdog/diagnóstico

```bash
timeout -s ABRT 30 bash "./Only One.sh"
```

Use `-s ABRT` (não KILL) para gerar backtrace.

## Ver controles no Linux

```bash
ls /dev/input/
cat /proc/bus/input/devices
evtest
```

`evtest` ajuda a descobrir códigos reais dos botões/eixos.

## Ver SoC/DT

```bash
cat /proc/device-tree/compatible | tr '\0' '\n'
cat /etc/os-release
```

## Ver framebuffer

```bash
cat /sys/class/graphics/fb0/virtual_size
cat /sys/class/graphics/fb0/bits_per_pixel
```

## Ver dependências do binário

```bash
ldd onlyone/onlyone
```

## Procurar símbolos/strings no binário

```bash
strings onlyone/onlyone | grep -i onlyone
aarch64-linux-gnu-nm -an onlyone/onlyone | grep -i axis
```

## Comparar hashes

```bash
sha256sum onlyone/onlyone
sha256sum entregas/v7/*.zip
```
