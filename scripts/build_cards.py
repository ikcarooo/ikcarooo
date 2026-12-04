"""Gera os cards fixos do perfil, com os sprites embutidos em base64."""
import base64
import struct
import urllib.request
import zlib

from common import box, save, text

BASE = "https://play.pokemonshowdown.com/sprites"
ICONS = "https://raw.githubusercontent.com/rh-hideout/pokeemerald-expansion/master/graphics/pokemon"
# (sprite, nome, área, cor do tipo)
TEAM = [
    ("ani-shiny/rayquaza", "Rayquaza ★", "IA e vibe coding", "#5a28c8"),
    ("ani/metagross", "Metagross", "JavaScript", "#55556e"),
    ("ani/garchomp", "Garchomp", "HTML e CSS", "#3446b0"),
    ("ani/tyranitar", "Tyranitar", "Redes de computadores", "#6e5c10"),
    ("ani/swampert", "Swampert", "Git e GitHub", "#24559e"),
    ("ani/electivire", "Electivire", "Sites sob medida", "#8a6d00"),
]


def download(url):
    request = urllib.request.Request(url, headers={"User-Agent": "profile-builder"})
    data = urllib.request.urlopen(request, timeout=30).read()
    if data[1:4] != b"PNG":
        raise ValueError(f"sprite inválido: {url}")
    return data


def transparent(png):
    """Torna transparente a cor de fundo (índice 0 da paleta) do ícone."""
    if b"tRNS" in png:
        return png
    chunk = b"tRNS" + bytes(1)
    trns = struct.pack(">I", 1) + chunk + struct.pack(">I", zlib.crc32(chunk))
    position = png.index(b"IDAT") - 4
    return png[:position] + trns + png[position:]


def image(data, x, y, w, h):
    uri = "data:image/png;base64," + base64.b64encode(data).decode()
    return f'<image href="{uri}" x="{x}" y="{y}" width="{w}" height="{h}" style="image-rendering:pixelated"/>'


def box_icon(name, x, y, size):
    """Ícone da Box: o PNG tem dois quadros empilhados que se alternam."""
    sheet = image(transparent(download(f"{ICONS}/{name}/icon.png")), 0, 0, 32, 64)
    frames = ('<animateTransform attributeName="transform" type="translate" values="0 0;0 -32" '
              'calcMode="discrete" dur="0.5s" repeatCount="indefinite"/>')
    return (f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 32 32">'
            f'<g>{sheet}{frames}</g></svg>')


def show(content, values):
    """Visibilidade num ciclo: sprite normal, transição, ícone da box, transição."""
    return (f'<g>{content}<animate attributeName="opacity" values="{values}" '
            'keyTimes="0;0.45;0.5;0.95;1" dur="8s" repeatCount="indefinite"/></g>')


def hop(content):
    return (f'<g>{content}<animateTransform attributeName="transform" type="translate" '
            'values="0 0;0 -10;0 0" calcMode="discrete" dur="0.75s" repeatCount="indefinite"/></g>')


def sprite(path, x, y, w, h):
    """Alterna, pulando, entre o sprite normal e o ícone da box."""
    folder, name = path.split("/")
    normal = image(download(f"{BASE}/{folder.replace('ani', 'gen5')}/{name}.png"), x, y, w, h)
    size = min(w, h) * 0.9
    icon = box_icon(name, x + (w - size) / 2, y + (h - size) / 2, size)
    return hop(show(normal, "1;1;0;0;1") + show(icon, "0;0;1;1;0"))


BADGES = "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/badges"
HOENN = range(17, 25)  # números das oito insígnias de Hoenn no PokeAPI


def badge_row(x, y, size):
    return "".join(image(download(f"{BADGES}/{number}.png"), x + index * (size + 8), y, size, size)
                   for index, number in enumerate(HOENN))


def trainer_card():
    save("trainer.svg", 270, "TRAINER CARD", [
        box(24, 58, 792, 194),
        text(40, 108, "ikcarooo", 48, weight=700),
        badge_row(40, 118, 28),
        text(40, 178, "Vibe Coder · Engenheiro de IA aprendiz", 19, "#1d5c9e"),
        text(40, 212, "Vertex · Freelancer", 17, "#3f5a3a"),
        sprite("ani-shiny/rayquaza", 590, 75, 200, 160),
        '<g>' + text(420, 242, "PRESS START", 18, "#25351f", "middle", 700)
        + '<animate attributeName="opacity" values="1;0" calcMode="discrete" '
          'dur="1.2s" repeatCount="indefinite"/></g>',
    ])


def trainer_sheet():
    rows = [("Formação", "Ensino médio recém-concluído"),
            ("Trabalho", "Startup Vertex"),
            ("Por conta própria", "Freelancer"),
            ("Habilidade especial", "Faz de tudo um pouco")]
    parts = [box(24, 56, 792, 140)]
    for index, (label, value) in enumerate(rows):
        y = 78 + index * 34
        parts += [text(40, y, label, 16, "#3f5a3a"), text(280, y, value, 16)]
    save("sheet.svg", 210, "FICHA DO TREINADOR", parts)


def team_card():
    parts = []
    for index, (path, name, area, color) in enumerate(TEAM):
        x = 24 + (index % 3) * 268
        y = 56 + (index // 3) * 192
        parts += [box(x, y, 256, 180, color),
                  sprite(path, x + 53, y + 10, 150, 105),
                  text(x + 128, y + 140, name, 17, anchor="middle", weight=700),
                  text(x + 128, y + 163, area, 14, color, "middle")]
    save("team.svg", 444, "MEU TIME", parts)


def pokedex_card():
    entries = [("#001", "Vertex", "Startup · sites sob medida", "vertex-site-beta.vercel.app"),
               ("#002", "NetVision", "TCC de Redes de Computadores", "CEMAGRE")]
    parts = []
    for index, (number, name, description, footer) in enumerate(entries):
        x = 24 + index * 402
        parts += [box(x, 56, 390, 130),
                  text(x + 20, 90, f"{number}  {name}", 20, weight=700),
                  text(x + 20, 125, description, 15),
                  text(x + 20, 158, footer, 14, "#1d5c9e")]
    save("pokedex.svg", 210, "POKÉDEX DE PROJETOS", parts)


if __name__ == "__main__":
    for build in (trainer_card, trainer_sheet, team_card, pokedex_card):
        build()
