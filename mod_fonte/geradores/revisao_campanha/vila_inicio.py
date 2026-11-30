"""Revê interações de serviço ainda ligadas ao FFIX original na Vila."""

import re
from textwrap import indent


FIELDS = (1450, 1454, 1458)
CAMPAIGN = 'General_ScenarioCounter >= 12000'
SAVE_TENT_AND_CANCEL = (1 << 0) | (1 << 1) | (1 << 6)
LOCALES = ('us', 'en', 'jp', 'de', 'fr', 'it', 'sp')

LODGE_LINES = {
    1120: ('Deixei um cobertor perto da caixa de música.\nPode usar, Vivi.',
           'I left a blanket by the music box.\nYou can use it, Vivi.'),
    1121: ('Seu chapéu descansou tanto que\nquase tive de acordar os dois.',
           'Your hat rested so well that I almost\nhad to wake you both up.'),
    1122: ('A cama fica pronta. Se mudar de ideia,\né só bater na porta.',
           'The bed will be ready. If you change\nyour mind, just knock.'),
}


def _once(source: str, original: str, replacement: str) -> str:
    if source.count(original) != 1:
        raise ValueError(f'Trecho da Vila esperado uma vez: {original!r}')
    return source.replace(original, replacement, 1)


def _inn_line(source: str, new: int, old: int, spaces: int, following: str = '') -> str:
    padding = ' ' * spaces
    pattern = rf'(?m)^{padding}WindowSync\( 0, 128, {old} \)[^\n]*\n{following}'
    matches = list(re.finditer(pattern, source))
    if len(matches) != 1:
        raise ValueError(f'Fala {old} da estalagem mudou.')
    original = matches[0][0]
    line, suffix = original.split('\n', 1)
    replacement = (f'{padding}if ( {CAMPAIGN} ) {{\n'
                   f'{padding}    WindowSync( 0, 128, {new} )\n'
                   f'{padding}}} else {{\n    {line}\n{padding}}}\n{suffix}')
    return _once(source, original, replacement)


def _inn(source: str) -> str:
    source = _inn_line(source, 1120, 270, 16, r'                RunSoundCode2\(')
    source = _inn_line(source, 1121, 271, 16)
    return _inn_line(source, 1122, 272, 12)


def _departure(source: str) -> str:
    original_gate = '    if ( General_ScenarioCounter == 12000 ) {\n        // O FIO DA NEVOA: partir da vila\n'
    gate = ('    if ( ( General_ScenarioCounter == 12000 ) || ( General_ScenarioCounter == 12010 ) ) {\n'
            '        // O FIO DA NEVOA: partir da vila\n')
    source = _once(source, original_gate, gate)
    passage = re.search(r'(?ms)^            set General_ScenarioCounter = 12010[^\n]*\n.*?'
                        r'(?=^            set VAR_GenInt24_64 = 245484L)', source)
    if passage is None or 'WindowAsync( 0, 16, 487 )' not in passage[0]:
        raise ValueError('Mudou a cena da primeira partida da Vila.')
    return _once(source, passage[0], '            if ( General_ScenarioCounter == 12000 ) {\n'
                 + indent(passage[0], '    ') + '            }\n')


def patch_moogle_menu(source: str) -> str:
    # The native menu remains in charge of save/tent. Its old mail routes
    # don't match the campaign destinations or its party management.
    old = ('            if ( VAR_LocInt8_1 >= 0 ) {\n'
           '                set VAR_LocUInt8_10 |= 8\n'
           '            }\n'
           '            while ( VAR_LocUInt8_9 < 128 ) {\n')
    part = (f'            if ( {CAMPAIGN} ) {{\n'
            f'                set VAR_LocUInt8_10 = {SAVE_TENT_AND_CANCEL}\n'
            '            }\n')
    return _once(source, old, old.replace('            while', part + '            while'))


def patch_field(source: str, field: int) -> str:
    return {1450: _departure, 1454: _inn, 1458: patch_moogle_menu}[field](source)


def field_text() -> str:
    blocks = ['#HW filetype TEXT', '', '#HW fileid 37']
    for number, (portuguese, english) in LODGE_LINES.items():
        blocks.append(f'#HW text {number}')
        for locale in LOCALES:
            line = f'Mago Negro Nº 234\n{portuguese}' if locale == 'us' else f'Black Mage No. 234\n{english}'
            blocks.extend((f'#HW language {locale}', f'[STRT=207,4][FLIM]{line}', ''))
    return '\n'.join(blocks) + '\n'
