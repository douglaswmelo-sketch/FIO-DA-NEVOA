"""Encaixa as quatro folhas autorais nas células compatíveis com o menu de FFIX."""

import argparse
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps


SHEETS = (
    ('base.png', 5, 4, 1400),
    ('quarteto.png', 4, 4, 1420),
    ('aliados_meio.png', 4, 3, 1436),
    ('aliados_fim.png', 4, 3, 1448),
)


def _source_package(names: tuple[str, ...], filename: str) -> Path:
    for parent in Path(__file__).resolve().parents:
        for name in names:
            art = parent / name / 'arte'
            if (art / filename).is_file():
                return art
    raise FileNotFoundError(f'Gerador anterior não encontrado: {filename}')


sys.path.insert(0, str(_source_package(('fim_ato3', 'fim-ato3'), 'preparar_ilustracoes.py')))
from preparar_ilustracoes import _fitted

sys.path.insert(0, str(_source_package(('progressao_elenco', 'progressao-elenco'), 'arte_elenco.py')))
from arte_elenco import COLUMNS, FIRST_ID, HEIGHT, LIMIT_ID, TILE, WIDTH, sheet_description


def _isolated_components(alpha: np.ndarray) -> np.ndarray:
    """Label opaque islands before choosing cells, so a straight cut never drops outlines."""
    foreground = alpha >= 96
    labels = Image.fromarray(np.int32(foreground))
    pixels = labels.load()
    code = 2
    y, x = np.nonzero(foreground)
    for row, column in zip(y.tolist(), x.tolist()):
        if pixels[column, row] == 1:
            ImageDraw.floodfill(labels, (column, row), code)
            code += 1
    return np.asarray(labels, dtype=np.int32)


def checked_sheet(path: Path, columns: int, rows: int, first: int) -> list[Image.Image]:
    with Image.open(path) as source:
        if 'A' not in source.getbands() and 'transparency' not in source.info:
            raise ValueError(f'Esperada folha transparente: {path}')
        rgba = source.convert('RGBA')
    alpha = np.asarray(rgba.getchannel('A'))
    if np.count_nonzero(alpha < 12) < alpha.size // 12:
        raise ValueError(f'A folha não tem fundo transparente suficiente: {path}')

    labels = _isolated_components(alpha)
    cells: list[list[int]] = [[] for _ in range(columns * rows)]
    for code, count in enumerate(np.bincount(labels.ravel())):
        if code < 2 or count < 16:
            continue
        ys, xs = np.nonzero(labels == code)
        center_x = (xs.min() + xs.max()) / 2
        center_y = (ys.min() + ys.max()) / 2
        column = min(columns - 1, int(center_x / rgba.width * columns))
        row = min(rows - 1, int(center_y / rgba.height * rows))
        cells[row * columns + column].append(code)

    icons = []
    for index, group in enumerate(cells):
        if not group:
            raise ValueError(f'Célula vazia ou unida à vizinha em {path.name}, ícone {first + index}.')
        mask = Image.fromarray(np.uint8(np.isin(labels, group) * 255))
        bounds = mask.getbbox()
        x1, y1, x2, y2 = bounds
        margin = 2
        bounds = (max(0, x1-margin), max(0, y1-margin), min(rgba.width, x2+margin), min(rgba.height, y2+margin))
        tile = rgba.crop(bounds)
        frontier = np.asarray(mask.crop(bounds).filter(ImageFilter.MaxFilter(5))) != 0
        region = labels[bounds[1]:bounds[3], bounds[0]:bounds[2]]
        other_figure = (region != 0) & ~np.isin(region, group)
        original_alpha = np.asarray(tile.getchannel('A'))
        visible = Image.fromarray(np.where(frontier & ~other_figure & (original_alpha >= 12), original_alpha, 0))
        tile.putalpha(visible)
        icons.append(tile.crop(visible.getbbox()))
    return icons


def render_atlas(icons: list[Image.Image]) -> Image.Image:
    if len(icons) != LIMIT_ID - FIRST_ID:
        raise ValueError(f'Esperados {LIMIT_ID - FIRST_ID} ícones: {len(icons)} recebidos.')
    image = Image.new('RGBA', (WIDTH, HEIGHT))
    for index, icon in enumerate(icons):
        enabled = _fitted(icon, 54)
        disabled = ImageOps.grayscale(enabled.convert('RGB')).convert('RGBA')
        disabled.putalpha(enabled.getchannel('A'))
        for color, sprite in enumerate((enabled, disabled)):
            cell = 2 * index + color
            image.alpha_composite(sprite, (cell % COLUMNS * TILE + 5, cell // COLUMNS * TILE + 5))
    return image


def validate_atlas(image: Image.Image, descriptor: str) -> None:
    if image.mode != 'RGBA' or image.size != (WIDTH, HEIGHT) or descriptor != sheet_description():
        raise ValueError('Dimensões, alfa ou nomes do atlas divergem do descritor do Memoria.')
    alpha_enabled = {}
    for entry in descriptor.splitlines()[4:]:
        name, left, top, width, height, _, _ = entry.split(';')
        x, y, w, h = map(int, (left, top, width, height))
        identifier, variant = map(int, name.removeprefix('item').split('_'))
        red, green, blue, alpha = image.crop((x, y, x + w, y + h)).split()
        bounds = alpha.getbbox()
        if not bounds or min(bounds[:2]) < 5 or max(bounds[2:]) > 59:
            raise ValueError(f'Ícone vazio ou sem margem transparente: {name}')
        if alpha.point(lambda value: 255 if value >= 128 else 0).histogram()[255] < 200:
            raise ValueError(f'Ícone pequeno ou transparente demais: {name}')
        if variant == 0:
            alpha_enabled[identifier] = alpha.tobytes()
        elif variant != 15 or alpha.tobytes() != alpha_enabled[identifier] or not red.tobytes() == green.tobytes() == blue.tobytes():
            raise ValueError(f'Variante indisponível incompatível: {name}')


def build_atlas(sources: Path, output: Path) -> tuple[Path, Path]:
    icons = [icon for file, columns, rows, first in SHEETS for icon in checked_sheet(sources / file, columns, rows, first)]
    image = render_atlas(icons)
    description = sheet_description()
    validate_atlas(image, description)
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output, optimize=True)
    metadata = output.with_suffix('.png.tpsheet')
    metadata.write_text(description, encoding='utf-8', newline='\n')
    return output, metadata


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--folhas', required=True, type=Path)
    args.add_argument('--saida', required=True, type=Path)
    parsed = args.parse_args()
    for asset in build_atlas(parsed.folhas, parsed.saida):
        print(asset)
