"""Extrai da folha de glifos do pokeemerald a fonte usada nos cards (font.json)."""
import json
import re
import struct
import urllib.request
import zlib
from pathlib import Path

REPO = "https://raw.githubusercontent.com/pret/pokeemerald/master"
CELL, COLUMNS = 16, 16


def download(path):
    request = urllib.request.Request(f"{REPO}/{path}", headers={"User-Agent": "profile-builder"})
    return urllib.request.urlopen(request, timeout=30).read()


def read_pixels(png):
    """Decodifica um PNG indexado de 2 bits em linhas de índices de cor."""
    width, height, depth = struct.unpack(">IIB", png[16:25])
    assert depth == 2
    position, data = 8, b""
    while position < len(png):
        size = struct.unpack(">I", png[position:position + 4])[0]
        if png[position + 4:position + 8] == b"IDAT":
            data += png[position + 8:position + 8 + size]
        position += size + 12
    raw, stride = zlib.decompress(data), width // 4
    rows, previous, offset = [], [0] * stride, 0
    for _ in range(height):
        kind, line = raw[offset], list(raw[offset + 1:offset + 1 + stride])
        offset += stride + 1
        for i in range(stride):
            a = line[i - 1] if i else 0
            b, c = previous[i], previous[i - 1] if i else 0
            p = a + b - c
            paeth = min((a, b, c), key=lambda v: abs(p - v))
            line[i] = (line[i] + (0, a, b, (a + b) // 2, paeth)[kind]) & 255
        previous = line
        rows.append([(byte >> shift) & 3 for byte in line for shift in (6, 4, 2, 0)])
    return rows


def build():
    pixels = read_pixels(download("graphics/fonts/latin_normal.png"))
    charmap = download("charmap.txt").decode("utf-8")
    source = download("src/fonts.c").decode("utf-8")
    block = source.split("gFontNormalLatinGlyphWidths[] = {")[1].split("}")[0]
    widths = [int(n) for n in re.findall(r"\d+", block)]
    glyphs = {}
    for char, code in re.findall(r"^'([^'\s]{1,2}| )'\s*=\s*([0-9A-F]{2})", charmap, re.M):
        char, index = char[-1], int(code, 16)
        if char in glyphs:
            continue
        x, y = (index % COLUMNS) * CELL, (index // COLUMNS) * CELL
        rows = ["".join(str(pixels[y + r][x + c]) for c in range(widths[index])) for r in range(CELL)]
        glyphs[char] = rows
    # ã e õ não existem no jogo: usam o til do ñ sobre a letra
    top = next(i for i, row in enumerate(glyphs["n"]) if "1" in row)
    for accented, base in (("ã", "a"), ("õ", "o")):
        glyphs[accented] = glyphs["ñ"][:top] + glyphs[base][top:]
    Path(__file__).with_name("font.json").write_text(json.dumps(glyphs, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    build()
