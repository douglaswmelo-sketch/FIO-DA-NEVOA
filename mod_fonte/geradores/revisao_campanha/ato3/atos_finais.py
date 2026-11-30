"""Adapta as interações da Vila acessíveis na campanha e no epílogo."""

import re
from textwrap import indent


FIELDS = (402, 1451, 1455, 1456)
VILLAGE_BANK = 37
CAMPAIGN = 'General_ScenarioCounter >= 12000'
EPILOGUE = '( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13092 != 0 )'
LANGUAGES = ('us', 'en', 'jp', 'de', 'fr', 'it', 'sp')
EARLY_GREETING, LATE_GREETING = 1090, 1091

GREETINGS = {
    EARLY_GREETING: (
        'Mago Negro Nº 78\nUma alça frouxa incomoda a viagem toda.\nVivi, posso apertar a da sua bolsa?',
        'Black Mage No. 78\nA loose strap wears on you all day.\nVivi, can I tighten yours?',
    ),
    LATE_GREETING: (
        'Mago Negro Nº 78\nLume trouxe o lampião da aula.\nA alça agora cabe na mão dele.',
        'Black Mage No. 78\nLume brought the lantern from class.\nIts handle fits his hand now.',
    ),
}


def _routine(source: str, name: str) -> re.Match[str]:
    found = list(re.finditer(rf'(?ms)^Function {re.escape(name)}\n.*?(?=^#HW |\Z)', source))
    if len(found) != 1:
        raise ValueError(f'Esperada uma rotina {name}, encontradas {len(found)}.')
    return found[0]


def _disable_stock_card_dialogue(source: str, actor: str, condition: str) -> str:
    event = _routine(source, actor + '_CardBTN')
    start = event.start() + event[0].index('\n') + 1
    if not source.startswith('    ifnot ( IsMovementEnabled ) {\n', start):
        raise ValueError(f'Mudou a interação de cartas de {actor}.')
    guard = f'    if ( {condition} ) {{\n        return\n    }}\n'
    return source[:start] + guard + source[start:]


def _patch_weapon_shop(source: str) -> str:
    event = _routine(source, 'Black_MageD_SpeakBTN')
    body = event[0]
    legacy_start = '    if ( General_ScenarioCounter < 9990 ) {\n'
    legacy_end = '    set VAR_GlobBool_158 = 1\n'
    if body.count(legacy_start) != 1 or body.count(legacy_end) != 1:
        raise ValueError('Mudou o diálogo do mago na loja de armas.')
    start = body.index(legacy_start)
    stop = body.index(legacy_end, start)
    greeting = f'''    if ( {CAMPAIGN} ) {{
        if ( VARL_GenBool_13093 != 0 ) {{
            WindowSync( 0, 128, {LATE_GREETING} )
        }} else {{
            WindowSync( 0, 128, {EARLY_GREETING} )
        }}
    }} else {{
'''
    return (source[:event.start() + start] + greeting + indent(body[start:stop], '    ')
            + '    }\n' + source[event.start() + stop:])


def _patch_capsule_reload(source: str) -> str:
    main = _routine(source, 'Main_Init')
    previous = re.compile(
        r'(?m)^    if \( \( (?P<campaign>.*) && \( General_FieldEntrance == 10000 \) \)'
        r' && \( VARL_GenBool_13067 != 0 \) \) \{\n'
        r'        set General_FieldEntrance = 734\n'
        r'    \}\n'
    )
    found = list(previous.finditer(main[0]))
    if len(found) != 1:
        raise ValueError('Mudou a entrada de recarga da Sala das Cápsulas.')
    old = found[0]
    route = f'''    if ( {old['campaign']} && ( General_FieldEntrance == 10000 ) ) {{
        if ( ( VARL_GenBool_13102 != 0 ) && ( VARL_GenBool_13106 == 0 ) && ( VARL_GenBool_13069 == 0 ) ) {{
            set General_FieldEntrance = 737
        }} else {{
            set General_FieldEntrance = 734
        }}
    }}
'''
    return source[:main.start() + old.start()] + route + source[main.start() + old.end():]


def patch_field(source: str, field: int) -> str:
    source = source.lstrip('\ufeff').replace('\r\n', '\n')
    if field not in FIELDS or re.findall(r'(?m)^#HW fileid (\d+)\b', source) != [str(field)]:
        raise ValueError(f'Esperado um único bloco do campo {field}.')
    if field == 402:
        return _patch_capsule_reload(source)
    if field == 1451:
        return _disable_stock_card_dialogue(source, 'Black_MageD', EPILOGUE)
    if field == 1455:
        return _disable_stock_card_dialogue(source, 'Black_MageA', CAMPAIGN)
    return _patch_weapon_shop(source)


def field_text() -> str:
    lines = ['#HW filetype TEXT', '', f'#HW fileid {VILLAGE_BANK}']
    for number, (pt, en) in GREETINGS.items():
        lines.append(f'#HW text {number}')
        for language in LANGUAGES:
            text = pt if language == 'us' else en
            lines += [f'#HW language {language}', f'[STRT=240,3][FLIM]{text}', '']
    return '\n'.join(lines)
