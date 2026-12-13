#!/usr/bin/env python3
"""
Extrator de resource.car (Corona SDK / Solar2D).

Formato do arquivo (little-endian):
  "rac" + u8 version(1)

  Depois vem uma sequencia de blocos [tag u32][len u32]:
    tag 1 (contents):
        u32 count
        count x { u32 type; u32 offset; string name }   # string = u32 len + bytes + NUL + pad4
    tag 2 (data), apontado por cada offset:
        u32 tag(=2); u32 tagLen; u32 resourceLen; bytes[resourceLen]; padding
    tag 3 (EOF)

  O payload real do arquivo comeca em offset+12 e tem resourceLen bytes.
  Os .lu sao bytecode Lua 5.1 de 32 bits (Solar2D le isso em 64-bit tambem).

Uso:
  python3 car_extract.py -l resource.car
  python3 car_extract.py resource.car pasta_de_saida
"""
import os
import struct
import sys

K_CONTENTS = 1
K_DATA = 2
K_EOF = 3


def u32(buf, off):
    return struct.unpack_from("<I", buf, off)[0]


def parse_entries(data):
    if data[:3] != b"rac":
        raise ValueError("nao e um .car (falta magic 'rac')")
    version = data[3]
    pos = 4
    tag = u32(data, pos)
    pos += 8  # tag + len
    if tag != K_CONTENTS:
        raise ValueError(f"primeiro bloco nao e contents (tag={tag})")
    count = u32(data, pos)
    pos += 4

    entries = []
    for _ in range(count):
        ftype = u32(data, pos)
        offset = u32(data, pos + 4)
        pos += 8
        nlen = u32(data, pos)
        pos += 4
        name = data[pos:pos + nlen].decode("utf-8", "replace")
        pos += nlen + 1
        pos = (pos + 3) & ~3
        entries.append({"type": ftype, "offset": offset, "name": name})
    return version, entries


def read_payload(data, entry):
    off = entry["offset"]
    tag = u32(data, off)
    taglen = u32(data, off + 4)
    rlen = u32(data, off + 8)
    if tag != K_DATA:
        raise ValueError(f"tag de dados invalida para {entry['name']}: {tag}")
    if taglen != 4 + ((rlen + 3) & ~3):
        raise ValueError(f"tagLen inconsistente em {entry['name']}")
    return data[off + 12:off + 12 + rlen]


def main():
    args = sys.argv[1:]
    if len(args) == 2 and args[0] in ("-l", "--list"):
        data = open(args[1], "rb").read()
        version, entries = parse_entries(data)
        print(f"versao={version} arquivos={len(entries)}")
        for e in entries:
            print(f"{u32(data, e['offset'] + 8):8d}  {e['name']}")
        return 0

    if len(args) != 2:
        print(__doc__)
        return 2

    src, outdir = args
    data = open(src, "rb").read()
    version, entries = parse_entries(data)
    print(f"rac v{version}: {len(entries)} arquivos")

    os.makedirs(outdir, exist_ok=True)
    ok = 0
    for entry in entries:
        blob = read_payload(data, entry)
        safe = os.path.normpath(entry["name"]).lstrip("/")
        if safe.startswith(".."):
            print(f"ignorando path suspeito: {entry['name']}")
            continue
        dest = os.path.join(outdir, safe)
        os.makedirs(os.path.dirname(dest) or outdir, exist_ok=True)
        with open(dest, "wb") as f:
            f.write(blob)
        if blob[:4] == b"\x1bLua":
            ok += 1
        print(f"{len(blob):8d}  {entry['name']}")

    print(f"\nOK: {len(entries)} arquivos, {ok} com assinatura Lua")
    return 0


if __name__ == "__main__":
    sys.exit(main())
