"""Estoques e diálogos das lojas da Vila após a conclusão do epílogo."""

import re
from pathlib import Path
from textwrap import indent

from realce_npcs import _active_mods, _parse_mes, LANGUAGES, TEXT_ROOT


MOD = 'OFioDaNevoaProgressaoElenco'
ITEMS = Path('StreamingAssets/Data/Items')
EQUIPMENT_FAMILIES = (*range(1400, 1408), *range(1420, 1436))
REPLENISHMENT = (237, 238, 247, 253)
FIELD_BANK = 37
EPILOGUE = 'VARL_GenBool_13093'

# field, greeting in Act 1, catalog in Act 1, greeting after the epilogue, catalog after the epilogue
MERCHANTS = (
    (1455, 492, 104, 985, 104),
    (1456, 491, 102, 986, 116),
    (1460, 490, 101, 987, 115),
)
GREETINGS = {
    985: (
        'Mago Negro Nº 192\nO {Gato Preto} reabriu a bancada.\nTraga o que juntou na estrada.',
        'Black Mage No. 192\nThe {Black Cat} bench is open again.\nBring what you found on the road.',
    ),
    986: (
        'Mago Negro Nº 239\nSeparei os {pares da equipe}.\nAs primeiras peças estão aqui.',
        'Black Mage No. 239\nI set aside the {party sets}.\nThe early gear is here, too.',
    ),
    987: (
        'Mago Negro Nº 163\nChegaram {provisões} para a estrada.\nAgora temos Éter e Tenda.',
        'Black Mage No. 163\n{Travel supplies} just came in.\nWe have Ethers and Tents now.',
    ),
}


def patch_merchant(source: str, field: int) -> str:
    source = source.lstrip('\ufeff').replace('\r\n', '\n')
    if re.findall(r'(?m)^#HW fileid (\d+)\b', source) != [str(field)]:
        raise ValueError(f'Esperado apenas o campo {field}.')
    _, greeting, catalog, late_greeting, late_catalog = next(row for row in MERCHANTS if row[0] == field)
    message = f'        WindowSync( 0, 128, {greeting} )\n'
    old = message + f'        Wait( 3 )\n        Menu( 2, {catalog} )\n'
    if source.count(old) != 1:
        raise ValueError(f'Atendimento original do campo {field} mudou.')
    choice = f'        if ( {EPILOGUE} != 0 ) {{\n'
    if catalog == late_catalog:
        revised = (choice + f'            WindowSync( 0, 128, {late_greeting} )\n'
                   + '        } else {\n' + indent(message, '    ') + '        }\n' + old[len(message):])
    else:
        revised = (choice + f'            WindowSync( 0, 128, {late_greeting} )\n'
                   + f'            Wait( 3 )\n            Menu( 2, {late_catalog} )\n'
                   + '        } else {\n' + indent(old, '    ') + '        }\n')
    return source.replace(old, revised, 1)


def shop_text() -> str:
    lines = ['#HW filetype TEXT', '', f'#HW fileid {FIELD_BANK}']
    for index, (pt, en) in GREETINGS.items():
        lines.append(f'#HW text {index}')
        for lang in LANGUAGES:
            text = (pt if lang == 'us' else en).replace('{', '[C8B040][HSHD]').replace('}', '[C8C8C8][HSHD]')
            lines += [f'#HW language {lang}', f'[STRT=240,3][FLIM]{text}', '']
    return '\n'.join(lines)


def _rows(path: Path):
    if path.is_file():
        for line in path.read_text(encoding='utf-8-sig', errors='replace').splitlines():
            if line.strip() and not line.lstrip().startswith('#'):
                yield tuple(piece.strip() for piece in line.split(';'))


def _previous_tables(game: Path) -> tuple[dict[int, tuple[int, ...]], set[int]]:
    shops = {}
    items = set()
    for layer in (*_active_mods(game), game):
        if layer.name == MOD:
            continue
        for language in LANGUAGES:
            text = layer / TEXT_ROOT / language / 'field' / f'{FIELD_BANK}.mes'
            if text.is_file() and (collision := _parse_mes(text.read_text(encoding='utf-8-sig'), text).keys() & GREETINGS.keys()):
                raise ValueError(f'Falhas de ID no banco de lojas da Vila em {text}: {sorted(collision)}')
        for row in _rows(layer / ITEMS / 'ShopItems.csv'):
            number = int(row[1])
            if number in (115, 116):
                raise ValueError(f'O catálogo {number} já está em uso por {layer.name}.')
            if number in (101, 102):
                shops.setdefault(number, tuple(int(value) for value in row[2].split(',')))
        synthesis = layer / ITEMS / 'Synthesis.csv'
        if synthesis.is_file() and '#! UseShopList' in synthesis.read_text(encoding='utf-8-sig', errors='replace'):
            for row in _rows(synthesis):
                if collision := {int(value) for value in row[2].split(',') if value.strip()} & {115, 116}:
                    raise ValueError(f'Catálogo reservado para síntese em {synthesis}: {sorted(collision)}')
        table = layer / ITEMS / 'Items.csv'
        explicit = table.is_file() and '#! IncludeId' in table.read_text(encoding='utf-8-sig', errors='replace')
        for index, row in enumerate(_rows(table)):
            items.add(int(row[0]) if explicit else index)
    if set(shops) != {101, 102}:
        raise ValueError('Os catálogos autorais 101 e 102 precisam estar ativos.')
    return shops, items


def write_shop_items(package: Path, game: Path) -> Path:
    if package.resolve().is_relative_to(game.resolve()):
        raise ValueError('Monte os estoques fora da instalação Steam.')
    old, item_ids = _previous_tables(game)
    inventory = (
        ('Vila dos Magos - provisoes apos o epilogo', 115, dict.fromkeys((*old[101], *REPLENISHMENT))),
        ('Vila dos Magos - equipamento apos o epilogo', 116, dict.fromkeys((*old[102], *EQUIPMENT_FAMILIES))),
    )
    lines = []
    for name, number, ids in inventory:
        if missing := ids.keys() - item_ids:
            raise ValueError(f'Itens ausentes no catálogo {number}: {sorted(missing)}')
        lines.append(f'{name};{number};{", ".join(map(str, ids))}\n')
    out = package / ITEMS / 'ShopItems.csv'
    out.parent.mkdir(parents=True, exist_ok=True)
    data = ''.join(lines)
    if out.is_file() and out.read_text(encoding='utf-8-sig') != data:
        raise ValueError(f'O pacote já contém outro estoque em {out}.')
    out.write_text(data, encoding='utf-8', newline='')
    return out
