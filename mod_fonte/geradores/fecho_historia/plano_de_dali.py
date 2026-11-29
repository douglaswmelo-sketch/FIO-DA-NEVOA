"""Mostra como as duas equipes chegam a Alexandria e Dali."""

import re


FIELD = 2850
BANK = 186
HEART = 401
HEART_BANK = 50
LANGUAGES = ('us', 'en', 'jp', 'de', 'fr', 'it', 'sp')
FIRST = 904
SECOND = 905


LINES = {
    FIRST: (
        'Cid\nAmarant achou uma passagem pelo {lago}.\nA estrada está cheia de patrulhas.',
        'Cid\nAmarant found a way in by the {lake}.\nThe roads are full of patrols.',
    ),
    SECOND: (
        '[ZDNE]\nO Baku vai chamar a atenção da guarda.\nA gente passa enquanto olham o palco.',
        '[ZDNE]\nBaku will get the guards looking.\nWe go through while they watch the stage.',
    ),
}

ESCORT = {
    975: (
        '[EIKO]\nGarnet e Freya nos esperam no moinho.\nAs carroças têm remédios e cobertores.',
        '[EIKO]\nGarnet and Freya are at the mill.\nThe carts have medicine and blankets.',
    ),
    976: (
        'Glin\nDeixei espaço na lista. Tem aluno\nque quer escrever o nome sozinho.',
        'Glin\nI left space on the list. Some of them\nwant to write their own names.',
    ),
}


def patch_briefing(source: str) -> str:
    source = source.lstrip('\ufeff').replace('\r\n', '\n')
    if re.findall(r'(?m)^#HW fileid (\d+)\b', source) != [str(FIELD)]:
        raise ValueError('Use o campo ativo da ponte da Hilda Garde.')
    marker = ('                if ( GetDialogChoice == 0 ) {\n'
              '                    if ( VARL_GenBool_13064 == 0 ) {\n'
              '                        WindowSync( 0, 16, 309 )\n'
              '                        WindowSync( 0, 16, 310 )\n')
    if source.count(marker) != 1:
        raise ValueError('A primeira partida para Dali mudou na ponte de Cid.')
    return source.replace(marker, marker + f'                        WindowSync( 0, 16, {FIRST} )\n'
                          + f'                        WindowSync( 0, 16, {SECOND} )\n', 1)


def briefing_text() -> str:
    return _text(BANK, LINES)


def patch_escort(source: str) -> str:
    source = source.lstrip('\ufeff').replace('\r\n', '\n')
    if re.findall(r'(?m)^#HW fileid (\d+)\b', source) != [str(HEART)]:
        raise ValueError('Use o campo ativo do Coração da Âncora.')
    marker = '        if ( VARL_GenBool_13090 == 0 ) {\n            WindowSync( 0, 16, 961 )\n'
    if source.count(marker) != 1 or 'VARL_GenBool_13103' in source:
        raise ValueError('A cena de Eiko após o resgate mudou.')
    report = ('        if ( ( VARL_GenBool_13102 != 0 ) && ( VARL_GenBool_13103 == 0 ) ) {\n'
              '            WindowSync( 0, 16, 975 )\n'
              '            WindowSync( 0, 16, 976 )\n'
              '            set VARL_GenBool_13103 = 1\n'
              '        }\n')
    return source.replace(marker, report + marker, 1)


def escort_text() -> str:
    return _text(HEART_BANK, ESCORT)


def _text(bank: int, messages: dict[int, tuple[str, str]]) -> str:
    lines = ['#HW filetype TEXT', '', f'#HW fileid {bank}']
    for number, (pt, en) in messages.items():
        lines.append(f'#HW text {number}')
        for lang in LANGUAGES:
            words = (pt if lang == 'us' else en).replace('{', '[C8B040][HSHD]').replace('}', '[C8C8C8][HSHD]')
            lines += [f'#HW language {lang}', f'[STRT=240,3][FLIM]{words}', '']
    return '\n'.join(lines)
