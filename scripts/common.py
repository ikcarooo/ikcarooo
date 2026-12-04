"""Moldura e texto compartilhados pelos cards SVG."""
import json
import re
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
WIDTH = 840


GLYPHS = json.loads(Path(__file__).with_name("font.json").read_text(encoding="utf-8"))
BASELINE = 1 + max(i for i, row in enumerate(GLYPHS["A"]) if "1" in row)
# símbolos que a fonte do jogo não tem
for symbol, art in {"★": ["0001000", "0011100", "1111111", "0111110", "0110110"],
                    "#": ["0101000", "1111100", "0101000", "1111100", "0101000"]}.items():
    GLYPHS[symbol] = ["0" * 7] * (BASELINE - 5) + art + ["0" * 7] * (16 - BASELINE)


def pixels(rows, value, offset):
    """Converte os pixels de um valor em um path SVG."""
    return "".join(f"M{offset + run.start()} {y}h{len(run.group())}v1h-{len(run.group())}z"
                   for y, row in enumerate(rows) for run in re.finditer(f"{value}+", row))


def text(x, y, content, size=16, color="#1c2b1a", anchor="start", weight=400):
    """Escreve com a fonte do Pokémon Emerald, com a sombra do jogo."""
    scale = max(1.5, round(size / 11 * 2) / 2)
    main, shadow, cursor = "", "", 0
    for char in content:
        rows = GLYPHS[char]
        main += pixels(rows, "1", cursor)
        shadow += pixels(rows, "2", cursor)
        cursor += len(rows[0])
    if anchor == "middle":
        x -= cursor * scale / 2
    return (f'<g transform="translate({x:g} {y - BASELINE * scale:g}) scale({scale:g})" '
            f'shape-rendering="crispEdges"><path d="{shadow}" fill="#00000033"/>'
            f'<path d="{main}" fill="{color}"/></g>')


def box(x, y, w, h, stroke="#4f9a68", fill="#ffffffcc"):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="3"/>')


def box_wallpaper(height, title):
    """Papel de parede e barra de título no estilo da Box do PC."""
    return ('<defs><pattern id="tile" width="48" height="48" patternUnits="userSpaceOnUse">'
            '<rect width="48" height="48" fill="#a8e0a0"/>'
            '<path d="M0 0H24V24H0zM24 24H48V48H24z" fill="#98d494"/>'
            '<circle cx="36" cy="12" r="4" fill="#c4efb8"/><circle cx="12" cy="36" r="4" fill="#c4efb8"/>'
            '</pattern></defs>'
            + box(3, 3, WIDTH - 6, height - 6, "#3b6ea5", "url(#tile)")
            + box(230, 10, 380, 36, "#2f5233", "#f8f8f0")
            + text(WIDTH // 2, 34, title, 18, "#25351f", "middle", 700)
            + arrow(200, -1) + arrow(640, 1))


def arrow(x, direction):
    return f'<path d="M{x} 15L{x + 18 * direction} 28L{x} 41Z" fill="#e3350d" stroke="#fff" stroke-width="2"/>'


def save(name, height, title, parts):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
           f'viewBox="0 0 {WIDTH} {height}">'
           + box_wallpaper(height, title)
           + "".join(parts) + "</svg>")
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / name).write_text(svg, encoding="utf-8")
