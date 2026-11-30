"""Mantém os segredos da Caverna de Gelo com Vivi no controle."""

from functools import partial
import re
from textwrap import indent


CAMPAIGN = 'General_ScenarioCounter >= 12000'
ORIGINAL = 'General_ScenarioCounter < 12000'
EXIT_TEXT_ID = 1120


def replace_once(source: str, before: str, after: str) -> str:
    if source.count(before) != 1:
        raise ValueError(f'Trecho da Caverna de Gelo não está na revisão esperada: {before}')
    return source.replace(before, after, 1)


def keep_original_actors_in_original_campaign(source: str) -> str:
    actors = re.compile(
        r'(?m)^        InitObject\( \d+, 0 \) // Vivi\n'
        r'(?:        InitObject\( \d+, 0 \) // (?:Steiner_Bis|Dagger)\n){2}'
    )
    match, = actors.finditer(source)
    return replace_once(source, match[0], f'        if ( {ORIGINAL} ) {{\n' + indent(match[0], '    ') + '        }\n')


def add_cast(source: str, function: int, turn: str, effects: str, flag: str) -> str:
    entry = re.search(r'(?ms)^#HW newentry PC0\s*\n.*?(?=^#HW newentry |\Z)', source)
    if entry is None or 'Function Zidane_Init' not in entry[0] or 'SetModel( 8, 61 )' not in entry[0]:
        raise ValueError('O personagem jogável da Caverna de Gelo deixou de ser Vivi.')
    if re.search(rf'(?m)^#HW newfunction {function}\s*$', entry[0]):
        raise ValueError(f'A função de magia {function} já existe no ator jogável.')
    cast = f'''#HW newfunction {function}
Function Vivi_Derreter_{function}
    {turn}
    WaitTurn(  )
    RunAnimation( 12598 )
    RunSoundCode3( 53248, 2490, 0, -128, 125 )
    WaitAnimation(  )
    RunAnimation( 12596 )
    RunSoundCode3( 53248, 2491, 0, -128, 125 )
{indent(effects, '    ')}
    WaitAnimation(  )
    RunAnimation( 12594 )
    WaitAnimation(  )
    set {flag} = 1
    return


'''
    return source[:entry.end()] + cast + source[entry.end():]


def use_cast(source: str, region: int, function: int, flag: str, requires: str = '') -> str:
    ready = f'( {flag} == 0 ) && IsInParty(1)'
    if requires:
        ready += f' && ( {requires} != 0 )'
    check = '    ifnot ( IsMovementEnabled ) {\n        return\n    }\n'
    speak = f'Function Region{region}_SpeakBTN\n' + check
    bubble = f'Function Region{region}_Range\n' + check
    action = f'''    if ( {CAMPAIGN} ) {{
        if ( {ready} ) {{
            DisableMove(  )
            DisableMenu(  )
            set VAR_GlobBool_158 = 0
            set VAR_GlobBool_159 = 0
            SetTriangleFlagMask( 127 )
            RunScriptSync( 2, 250, {function} )
            set VAR_GlobBool_159 = 1
            set VAR_GlobBool_158 = 1
            EnableMove(  )
            SetTriangleFlagMask( 255 )
            if ( VAR_GlobBool_144 == 0 ) {{
                EnableMenu(  )
            }}
        }}
        return
    }}
'''
    hint = f'''    if ( {CAMPAIGN} ) {{
        if ( {ready} ) {{
            Bubble( 1 )
        }}
        return
    }}
'''
    source = replace_once(source, speak, speak + action)
    return replace_once(source, bubble, bubble + hint)


def melt_tile(frames: int, *tiles: int) -> str:
    hide_tiles = '\n'.join(f'ShowTile( {tile}, 0 )' for tile in tiles)
    return f'''RunTileAnimationEx( 0, 0, 4 )
SetTileAnimationSpeed( 0, 96 )
Wait( {frames} )
ResetTileAnimation( 0, 0 )
{hide_tiles}'''


def patch_ice(source: str, field: int) -> str:
    if not re.search(rf'(?m)^#HW fileid {field}\b', source):
        raise ValueError(f'Esperava o campo {field} da Caverna de Gelo.')
    source = keep_original_actors_in_original_campaign(source)
    if field == 302:
        effects = melt_tile(6, 0, 4) + '\nRunScriptSync( 6, 16, 39 )\nEnablePath( 1, 1 )\nEnablePathTriangle( 192, 0 )'
        source = add_cast(source, 63, 'TurnTowardObject( 16, 16 )', effects, 'VARL_GenBool_3462')
        return use_cast(source, 14, 63, 'VARL_GenBool_3462')
    if field == 303:
        effects = melt_tile(5, 0, 1, 2, 3, 4) + '\nRunScriptSync( 6, 19, 59 )\nEnablePath( 1, 1 )'
        source = add_cast(source, 63, 'TurnTowardObject( 19, 16 )', effects, 'VARL_GenBool_3460')
        source = use_cast(source, 15, 63, 'VARL_GenBool_3460')
        bridge = '''RunTileAnimationEx( 1, 0, 5 )
SetTileAnimationSpeed( 1, 256 )
Wait( 12 )
ShowTile( 5, 0 )
ShowTile( 10, 1 )
EnablePath( 3, 1 )
EnablePath( 2, 0 )'''
        source = add_cast(source, 64, 'TimedTurn( 192, 16 )', bridge, 'VARL_GenBool_3461')
        return use_cast(source, 16, 64, 'VARL_GenBool_3461', 'VARL_GenBool_12832')
    if field == 304:
        effects = melt_tile(5, 0, 1, 2, 3, 4) + '\nEnablePath( 1, 1 )\nSetCameraBounds( 0, 0, 432, 0, 496 )'
        source = add_cast(source, 63, 'TimedTurn( 115, 16 )', effects, 'VARL_GenBool_3459')
        return use_cast(source, 15, 63, 'VARL_GenBool_3459')
    if field == 306:
        effects = '''SetTileColor( 3, 30, 30, 30 )
Wait( 7 )
SetTileColor( 3, 12, 12, 12 )
Wait( 7 )
ShowTile( 3, 0 )
EnablePathTriangle( 72, 1 )
set VARL_GlobBool_335 = 1
set VAR_GlobUInt8_33 = 3
while ( VARL_GlobBool_335 == 1 ) {
    Wait( 1 )
}'''
        source = add_cast(source, 63, 'TimedTurn( 248, 16 )', effects, 'VARL_GenBool_3463')
        return use_cast(source, 11, 63, 'VARL_GenBool_3463')
    raise ValueError(field)


def patch_exit(source: str) -> str:
    talk = re.search(r'(?ms)^Function Region4_Talk\n.*?(?=^#HW newentry )', source)
    if not re.search(r'(?m)^#HW fileid 311\b', source) or talk is None:
        raise ValueError('Use o campo ativo da saída da Caverna de Gelo.')
    old = talk[0]
    new = replace_once(
        old,
        '    EnableDialogChoices( 31, 4 )\n    WindowSync( 0, 16, 228 ) // Destinos da Caverna de Gelo\n',
        f'    EnableDialogChoices( 3, 1 )\n    WindowSync( 0, 16, {EXIT_TEXT_ID} )\n',
    )
    old_flags = '''        set VARL_GenBool_13029 = 0
        set VARL_GenBool_13030 = 0
        set VARL_GenBool_13031 = 0
        if ( General_ScenarioCounter == 12060 ) {
            set General_ScenarioCounter = 12070
        }
        set VARL_GenBool_13034 = 1
        set General_FieldEntrance = 693
'''
    flags = '''        if ( VARL_GenBool_13034 == 0 ) {
            set VARL_GenBool_13029 = 0
            set VARL_GenBool_13030 = 0
            set VARL_GenBool_13031 = 0
            set General_FieldEntrance = 693
        } else {
            set General_FieldEntrance = 694
        }
        if ( General_ScenarioCounter == 12060 ) {
            set General_ScenarioCounter = 12070
        }
        set VARL_GenBool_13034 = 1
'''
    new = replace_once(new, old_flags, flags)
    previous_test_menu = '    if ( GetDialogChoice == 3 ) {\n'
    if new.count(previous_test_menu) != 1 or '    Field( 255 ) // Ate a Pedra\n' not in new:
        raise ValueError('O menu de testes da caverna mudou.')
    keep_exploring = '    EnableMenu(  )\n    EnableMove(  )\n    return\n\n\n'
    return replace_once(source, old, new[:new.index(previous_test_menu)] + keep_exploring)


def patch_ice_entrance(source: str) -> str:
    if not re.search(r'(?m)^#HW fileid 300\b', source):
        raise ValueError('Use o campo ativo da entrada da Caverna de Gelo.')
    region = '            InitRegion( 2, 0 ) // Region2\n'
    old = '        if ( ( General_ScenarioCounter < 12000 ) || ( General_ScenarioCounter >= 12060 ) ) {\n' + region
    return replace_once(source, old, f'        if ( {ORIGINAL} ) {{\n' + region)


def patch_world(source: str) -> str:
    if re.findall(r'(?m)^#HW fileid (\d+)\b', source) != ['9000']:
        raise ValueError('Use a exportação ativa do mapa-múndi 9000.')
    # Os índices de terreno vêm das entradas normais de Conde Petie e da Vila.
    locations = (
        (35441, 28, 10, 33), (35697, 28, 11, 33),
        (35957, 29, 12, 31), (35701, 29, 11, 31),
        (35961, 30, 12, 31), (35705, 30, 11, 31),
    )
    callbacks = []
    for index, x, y, location in locations:
        if re.search(rf'(?m)^#HW newfunction {index}$', source):
            raise ValueError(f'O mapa-múndi já usa o evento {index}.')
        callbacks.append(f'''#HW newfunction {index}
Function Main_x{x}_y{y}_T1
    if ( ( General_ScenarioCounter == 12010 ) && ( VAR_GlobUInt8_24 == 100 ) && ( !World_CurrentTransport ) ) {{
        set VAR_GlobUInt8_39 = {location}
        RunScriptAsync( 6, 1, 11 )
    }}
    return


''')
    entry = '#HW newentry 1\n'
    source = replace_once(source, entry, ''.join(callbacks) + entry)
    show_location = 'Function Code1_11\n'
    limits = '''    if ( ( General_ScenarioCounter == 12010 ) && ( VAR_GlobUInt8_39 != 31 ) && ( VAR_GlobUInt8_39 != 33 ) ) {
        return
    }
'''
    source = replace_once(source, show_location, show_location + limits)
    old = '''                    case +29:
                        if ( General_ScenarioCounter < 6200 ) {
'''
    new = '''                    case +29:
                        if ( General_ScenarioCounter == 12010 ) {
                            set General_FieldEntrance = 0
                            Field( 1450 )
                            return
                        }
                        if ( General_ScenarioCounter < 6200 ) {
'''
    if source.count(old) != 2:
        raise ValueError('As duas variantes de entrada da Vila no mapa-múndi mudaram.')
    return source.replace(old, new)


def ice_text() -> str:
    lines = ['#HW filetype TEXT', '', '#HW fileid 8 // Ice Cavern', f'#HW text {EXIT_TEXT_ID}']
    for language in ('us', 'en', 'jp', 'de', 'fr', 'it', 'sp'):
        if language == 'us':
            message = 'A nave do Cid está lá fora.\n[CHOO][MOVE=18,0]Embarcar com Cid\n[MOVE=18,0]Ficar na caverna'
        else:
            message = "Cid's airship is waiting outside.\n[CHOO][MOVE=18,0]Board Cid's airship\n[MOVE=18,0]Stay in the cavern"
        lines.extend((f'#HW language {language}', '[STRT=208,4][PCHC=2,1][IMME]' + message, ''))
    return '\n'.join(lines)


PATCHES = {field: partial(patch_ice, field=field) for field in (302, 303, 304, 306)}
PATCHES[300] = patch_ice_entrance
PATCHES[311] = patch_exit
