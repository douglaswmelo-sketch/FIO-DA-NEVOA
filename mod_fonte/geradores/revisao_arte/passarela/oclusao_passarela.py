"""Subdivide a passarela pintada em tablado e corrimão dianteiro."""

import hashlib
from math import sqrt
import re
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter


FIELD = 'FBG_N04_EVFT_MAP075_EF_NRV_0'
FIELD_DIRECTORY = Path('StreamingAssets/assets/resources/FieldMaps') / FIELD
ART_SHA256 = '586b99f970c90afc432da677f3b74e5c24de90ee7217ee85b8d489fd4778ff6e'
BODY_ID, RAIL_ID = 27, 28
BODY_DEPTH, RAIL_DEPTH = 2218, 2166
BODY_FILE, RAIL_FILE = 'passarela_tablado.png', 'passarela_corrimao.png'


# Caminho parcial pela corda da frente, em pixels da arte aprovada (400 × 128).
# Os dois postes desenhados abaixo são os mais próximos da câmera.
RAIL_CENTER = (
    (23, 81), (37, 82), (54, 85), (73, 87), (92, 89), (114, 89), (136, 89),
    (164, 88), (183, 86), (205, 85), (223, 83), (241, 81), (259, 78),
    (275, 76), (294, 73), (309, 70), (325, 66), (340, 62), (354, 57),
    (365, 53), (373, 49), (380, 45),
)
LEFT_POST = (
    (4, 51), (9, 45), (21, 41), (26, 44), (26, 58), (27, 68),
    (32, 73), (34, 83), (28, 90), (33, 111), (33, 124), (8, 125),
    (8, 105), (10, 91), (4, 86), (3, 76), (5, 68),
)
RIGHT_POST = (
    (377, 21), (396, 19), (397, 34), (390, 49), (393, 64),
    (391, 87), (373, 91), (368, 85), (374, 68), (374, 55),
    (371, 50), (374, 42), (376, 31),
)


def patch_bridge_visibility(source: str) -> str:
    source = source.lstrip('\ufeff').replace('\r\n', '\n')
    if re.findall(r'(?m)^#HW fileid (\d+)\b', source) != ['255']:
        raise ValueError('Esperado apenas o export ativo do campo 255.')
    if re.search(r'(?m)^\s*ShowTile\( 28,', source):
        raise ValueError('O campo já tem uma mudança de visibilidade do corrimão.')
    body = re.compile(r'(?m)^(?P<space>[ \t]*)ShowTile\( 27, (?P<state>VAR_LocUInt8_0|1) \)[^\n]*$')
    found = [m['state'] for m in body.finditer(source)]
    if found != ['VAR_LocUInt8_0', 'VAR_LocUInt8_0', '1']:
        raise ValueError(f'Os três comandos originais de visibilidade mudaram: {found}')
    return body.sub(lambda match: match[0] + f'\n{match["space"]}ShowTile( 28, {match["state"]} )', source)


def _separate(source: Image.Image) -> tuple[Image.Image, Image.Image]:
    mask = Image.new('L', source.size)
    draw = ImageDraw.Draw(mask)
    draw.line(RAIL_CENTER, fill=255, width=6, joint='curve')
    draw.polygon(LEFT_POST, fill=255)
    draw.polygon(RIGHT_POST, fill=255)

    alpha = source.getchannel('A')
    has_color = alpha.point(lambda value: 255 if value else 0)
    foreground = ImageChops.multiply(mask, has_color)
    # A fronteira interna conserva a cor nas duas camadas. Escolhemos duas
    # opacidades que recompõem o alfa original e reduzem frestas na filtragem.
    rim = ImageChops.subtract(foreground, foreground.filter(ImageFilter.MinFilter(5)))
    overlap = ImageChops.multiply(rim, alpha.point(lambda value: 255 if value >= 224 else 0))
    rail_lut, body_lut = [], []
    for value in range(256):
        front = round(255 - sqrt((255 - value) * 255))
        back = front if front == 255 else round((value - front) * 255 / (255 - front))
        rail_lut.append(front)
        body_lut.append(back)

    rail_alpha = ImageChops.multiply(alpha, foreground)
    rail_alpha.paste(alpha.point(rail_lut), mask=overlap)
    rail = source.copy()
    rail.putalpha(rail_alpha)

    body_alpha = alpha.copy()
    body_alpha.paste(0, mask=foreground)
    body_alpha.paste(alpha.point(body_lut), mask=overlap)
    body = source.copy()
    body.putalpha(body_alpha)

    if Image.alpha_composite(body, rail).tobytes() != source.tobytes():
        raise RuntimeError('A recomposição precisa ser idêntica à arte aprovada.')
    return body, rail


def write_bridge_layers(package: Path, source_png: Path) -> tuple[Path, ...]:
    if hashlib.sha256(source_png.read_bytes()).hexdigest() != ART_SHA256:
        raise ValueError('A máscara foi traçada sobre a arte original aprovada da passarela.')
    with Image.open(source_png) as original:
        rgba = original.convert('RGBA')
        minimum, maximum = rgba.getchannel('A').getextrema()
        if rgba.size != (400, 128) or minimum != 0 or maximum < 224:
            raise ValueError('A passarela precisa ter 400 × 128 pixels e transparência.')
        body, rail = _separate(rgba)
    output = package / FIELD_DIRECTORY
    output.mkdir(parents=True, exist_ok=True)
    paths = output / BODY_FILE, output / RAIL_FILE, output / f'{FIELD}.bgx'
    for path, image in zip(paths[:2], (body, rail)):
        image.save(path, 'PNG')
    blocks = ['USE_BASE_SCENE\n']
    for depth, name in ((BODY_DEPTH, BODY_FILE), (RAIL_DEPTH, RAIL_FILE)):
        blocks.append(f'\nOVERLAY\nCameraId: 0\nViewportId: 0\nPosition: 102, 176, {depth}\n'
                      f'Size: 100, 32\nImage: {name}\nShader: PSX/FieldMap_Abr_None\n')
    paths[2].write_text(''.join(blocks), encoding='utf-8', newline='\n')
    return paths
