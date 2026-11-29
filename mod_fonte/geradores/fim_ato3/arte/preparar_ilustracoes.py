"""Recorta as folhas autorais e prepara o atlas de equipamentos e a folha de conferência."""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps


NAMES = (
    "Manguito do Quadro", "Fita da Primeira Aula", "Avental da Panela", "Colher de Prova",
    "Pulseira do Coro", "Pingente da Luz Mansa", "Manguito de Duas Linhas", "Fio de Mãos Dadas",
    "Colete do Regresso", "Fivela do Trato", "Diadema da Testemunha", "Broche do Conselho",
    "Cota do Sino de Bronze", "Insígnia de Serviço", "Manopla da Escolha", "Fita dos Nomes",
    "Cota da Chuva Serena", "Fivela do Mensageiro", "Faixas do Desvio", "Nó da Guarda",
    "Braçadeira do Caminho", "Nó das Estrelas", "Avental da Nascente", "Concha de Cobre",
    "Manguito de Ressonância", "Sino da Chuva", "Manguito do Aprendiz", "Fio do Compasso",
    "Braçadeira da Aurora", "Fita do Professor", "Avental do Regresso", "Concha da Mesa Cheia",
    "Pulseira da Âncora", "Pingente do Último Pulso", "Manguito do Desatador", "Fio do Vínculo Próprio",
)


def _seams(coverage: np.ndarray, slots: int) -> list[int]:
    width = len(coverage)
    section = width / slots
    reach = round(section * .13)
    normalized = coverage / max(np.max(coverage), 1)
    cuts = [0]
    for i in range(1, slots):
        expected = round(i * section)
        choices = range(expected - reach, expected + reach + 1)
        cuts.append(min(choices, key=lambda pos: normalized[pos] + .08 * abs(pos - expected) / reach))
    return cuts + [width]


def extract(path: Path, columns: int, rows: int) -> list[Image.Image]:
    sheet = Image.open(path).convert("RGBA")
    alpha = np.array(sheet.getchannel("A"))
    foreground = alpha > 118
    columns_px = _seams(foreground.sum(axis=0), columns)
    rows_px = _seams(foreground.sum(axis=1), rows)
    sprites = []
    for row in range(rows):
        for column in range(columns):
            icon = sheet.crop((columns_px[column], rows_px[row], columns_px[column + 1], rows_px[row + 1]))
            coverage = icon.getchannel("A")
            visible = coverage.point(lambda a: 255 if a >= 42 else 0).getbbox()
            if not visible:
                raise ValueError(f"Célula vazia {row + 1}/{column + 1} de {path.name}")
            icon.putalpha(coverage.point(lambda a: a if a >= 12 else 0))
            icon = icon.crop(visible)
            if min(icon.size) < 40:
                raise ValueError(f"Ícone pequeno demais {row + 1}/{column + 1} de {path.name}")
            sprites.append(icon)
    return sprites


def _fitted(icon: Image.Image, size: int) -> Image.Image:
    fitted = icon.copy()
    fitted.thumbnail((size, size), Image.Resampling.LANCZOS)
    square = Image.new("RGBA", (size, size))
    square.alpha_composite(fitted, ((size - fitted.width) // 2, (size - fitted.height) // 2))
    return square


def atlas(icons: list[Image.Image], destination: Path) -> None:
    sheet = Image.new("RGBA", (512, 576))
    for index, icon in enumerate(icons):
        enabled = _fitted(icon, 54)
        gray = ImageOps.grayscale(enabled.convert("RGB")).convert("RGBA")
        gray.putalpha(enabled.getchannel("A"))
        for variant, sprite in enumerate((enabled, gray)):
            cell = index * 2 + variant
            sheet.alpha_composite(sprite, ((cell % 8) * 64 + 5, (cell // 8) * 64 + 5))
    sheet.save(destination, optimize=True)


def preview(icons: list[Image.Image], destination: Path) -> None:
    width, height = 1540, 1370
    canvas = Image.new("RGBA", (width, height), "#121b27")
    draw = ImageDraw.Draw(canvas)
    fonts = Path("C:/Windows/Fonts")
    title = ImageFont.truetype(str(fonts / "georgia.ttf"), 52)
    heading = ImageFont.truetype(str(fonts / "georgia.ttf"), 32)
    body = ImageFont.truetype(str(fonts / "segoeui.ttf"), 20)
    note = ImageFont.truetype(str(fonts / "segoeui.ttf"), 22)
    draw.text((52, 38), "Equipamentos de O Fio da Névoa", font=title, fill="#f4e7cc")
    draw.text((55, 106), "36 peças em três etapas da campanha", font=note, fill="#9daeb9")

    def split_label(value: str, max_width: int) -> list[str]:
        lines, line = [], ""
        for word in value.split():
            candidate = f"{line} {word}" if line else word
            if line and draw.textlength(candidate, font=body) > max_width:
                lines.append(line)
                line = word
            else:
                line = candidate
        return [*lines, line]

    def section(start: int, stop: int, columns: int, x: int, y: int, cell: int, title_text: str, accent: str) -> None:
        draw.text((x, y), title_text, font=heading, fill=accent)
        y += 49
        for offset, index in enumerate(range(start, stop)):
            px, py = x + offset % columns * cell, y + offset // columns * 183
            draw.rounded_rectangle((px, py, px + cell - 13, py + 169), radius=13, fill="#1c2938", outline="#2a394a", width=1)
            canvas.alpha_composite(_fitted(icons[index], 111), (px + (cell - 13 - 111) // 2, py + 12))
            lines = split_label(NAMES[index], cell - 28)
            draw.multiline_text((px + (cell - 13) // 2, py + 142), "\n".join(lines), font=body,
                                fill="#e2d7c1", anchor="mm", align="center", spacing=0)

    section(0, 20, 5, 55, 157, 288, "Primeira jornada", "#e9c695")
    section(20, 28, 4, 55, 949, 180, "Meio da jornada", "#a9d8cf")
    section(28, 36, 4, 778, 949, 180, "Fim da jornada", "#e9b9b8")
    canvas.convert("RGB").save(destination, optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("originais", type=Path)
    parser.add_argument("novos", type=Path)
    parser.add_argument("atlas", type=Path)
    parser.add_argument("previa", type=Path)
    args = parser.parse_args()
    all_icons = extract(args.originais, 5, 4) + extract(args.novos, 4, 4)
    atlas(all_icons, args.atlas)
    preview(all_icons, args.previa)
