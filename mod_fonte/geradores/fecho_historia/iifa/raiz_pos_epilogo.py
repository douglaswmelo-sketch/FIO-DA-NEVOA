"""Vinheta de Iifa em duas camadas de cenário, acionada após o epílogo."""

from pathlib import Path
import re
from textwrap import indent

from PIL import Image, ImageDraw, ImageFilter


VILLAGE, IIFA = 1451, 1652
VILLAGE_RETURN, IIFA_POSTLUDE = 743, 753
SEEN, EN_ROUTE = 'VARL_GenBool_13104', 'VARL_GenBool_13105'
FINISHED = '( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13092 != 0 ) && ( VARL_GenBool_13093 != 0 )'
CRACK_ID, LIGHT_ID = 8, 9

MAP_NAME = 'FBG_N31_IFTR_MAP552_IF_BAS_0'
ART_DIRECTORY = Path('StreamingAssets/assets/resources/FieldMaps') / MAP_NAME
ART_ORIGIN = 412, 219
ART_SIZE = 52, 34
CRACK_DEPTH, LIGHT_DEPTH = 900, 899
CRACK_FILE, LIGHT_FILE = 'raiz_fissura.png', 'raiz_luz.png'


def _script(source: str, map_id: int) -> str:
    source = source.lstrip('\ufeff').replace('\r\n', '\n')
    if re.findall(r'(?m)^#HW fileid (\d+)\s*$', source) != [str(map_id)]:
        raise ValueError(f'Esperado apenas o campo {map_id}.')
    if SEEN in source or EN_ROUTE in source:
        raise ValueError(f'O campo {map_id} já usa as variáveis da vinheta.')
    return source


def _replace_once(source: str, old: str, new: str) -> str:
    if source.count(old) != 1:
        raise ValueError(f'Instrução ou função esperada uma vez: {old!r}')
    return source.replace(old, new, 1)


def _village_departure(spaces: int) -> str:
    return indent(f'''if ( {SEEN} == 0 ) {{
    set {EN_ROUTE} = 1
    set VAR_GlobBool_162 = 1
    set VAR_GlobBool_163 = 1
    SetTriangleFlagMask( 127 )
    PreloadField( 5, {IIFA} )
    set VAR_GlobInt16_21 = {IIFA}
    FadeFilter( 6, 24, 255, 255, 255, 255 )
    Wait( 25 )
    set General_FieldEntrance = {IIFA_POSTLUDE}
    Field( {IIFA} )
    return
}}
''', ' ' * spaces)


def patch_village(source: str) -> str:
    source = _script(source, VILLAGE)
    old_entrances = '( General_FieldEntrance == 742 ) || ( General_FieldEntrance == 722 )'
    if source.count(old_entrances) != 17 or f'General_FieldEntrance == {VILLAGE_RETURN}' in source:
        raise ValueError('Mudaram as entradas da Vila no epílogo.')
    source = source.replace(old_entrances, f'{old_entrances} || ( General_FieldEntrance == {VILLAGE_RETURN} )')

    # A entrada 743 usa o percurso já transitável do retorno da loja de itens.
    new_entrances = f'{old_entrances} || ( General_FieldEntrance == {VILLAGE_RETURN} )'
    player_marker = f'{new_entrances} || ( General_FieldEntrance == 10000 )'
    end_of_gate = ' || ( General_LoadedGame == 1 ) || ( ( VARL_GenBool_13093 != 0 ) && ( ( General_FieldEntrance == 10 ) || ( General_FieldEntrance == 11 ) ) ) ) ) {\n'
    spawn = '''        SetModel( 8, 61 )
        CreateObject( -558, -1884 )
        MoveInstantXZY( -558, 6, -1884 )
        TurnInstant( 96 )
'''
    new_spawn = f'''        SetModel( 8, 61 )
        if ( General_FieldEntrance == {VILLAGE_RETURN} ) {{
            CreateObject( -722, -88 )
            MoveInstantXZY( -722, 0, -88 )
            TurnInstant( 96 )
        }} else {{
            CreateObject( -558, -1884 )
            MoveInstantXZY( -558, 6, -1884 )
            TurnInstant( 96 )
        }}
'''
    source = _replace_once(source, player_marker + end_of_gate + spawn, player_marker + end_of_gate + new_spawn)

    # A migração de quem já encerrou acontece ao procurar Lume novamente.
    old_greeting = '            WindowSync( 0, 16, 974 )\n'
    source = _replace_once(source, old_greeting, _village_departure(12) + old_greeting)
    card = '        WindowSync( 0, 16, 973 )\n'
    return _replace_once(source, card, card + _village_departure(8))


def patch_iifa(source: str) -> str:
    source = _script(source, IIFA)
    if re.search(r'\bShowTile\( (?:8|9),', source) or f'General_FieldEntrance == {IIFA_POSTLUDE}' in source:
        raise ValueError('As camadas ou a entrada da vinheta de Iifa já existem.')

    hide = f'    ShowTile( {CRACK_ID}, 0 )\n    ShowTile( {LIGHT_ID}, 0 )\n'
    sequence = f'''    if ( ( {FINISHED} ) && ( ( General_FieldEntrance == {IIFA_POSTLUDE} ) || ( {EN_ROUTE} != 0 ) ) ) {{
        set VAR_GlobBool_159 = 0
        set VAR_GlobBool_158 = 0
        set General_LoadedGame = 0
        set General_FieldEntrance = {IIFA_POSTLUDE}
        DisableMove(  )
        DisableMenu(  )
        SetRandomBattleFrequency( 0 )
        SetWeather( 0, 0 )
        set Field_AmbientSoundState1 = 0
        set Field_AmbientSoundState2 = 0
        SetFieldCamera( 0 )
        SetCameraBounds( 0, 16, 496, 0, 336 )
        EnableCameraServices( 1, 0, 0 )
        MoveCamera( 284, 182, 1, 0 )
        Wait( 2 )
        if ( ( {EN_ROUTE} != 0 ) && ( {SEEN} == 0 ) ) {{
            RunSoundCode( 0, 109 )
            while ( SyncSounds != 0 ) {{
                Wait( 1 )
            }}
            RunSoundCode1( 16897, 109, 68 )
            FadeFilter( 7, 24, 255, 0, 0, 0 )
            MoveCamera( 299, 194, 56, 8 )
            Wait( 61 )
            RunSoundCode3( 53248, 2307, 0, -128, 82 )
            ShowTile( {CRACK_ID}, 1 )
            Wait( 13 )
            ShowTile( {LIGHT_ID}, 1 )
            Wait( 76 )
            FadeFilter( 6, 26, 255, 255, 255, 255 )
            Wait( 27 )
            set {SEEN} = 1
        }}
        set {EN_ROUTE} = 0
        set VAR_GlobBool_162 = 1
        set VAR_GlobBool_163 = 1
        PreloadField( 5, {VILLAGE} )
        set VAR_GlobInt16_21 = {VILLAGE}
        set General_FieldEntrance = {VILLAGE_RETURN}
        Field( {VILLAGE} )
        return
    }}
'''
    source = _replace_once(source, 'Function Main_Init\n', 'Function Main_Init\n' + hide + sequence)
    loop_guard = f'''    if ( General_FieldEntrance == {IIFA_POSTLUDE} ) {{
        return
    }}
'''
    source = _replace_once(source, 'Function Main_Loop\n', 'Function Main_Loop\n' + loop_guard)
    return _replace_once(source, 'Function Main_Reinit\n', 'Function Main_Reinit\n' + hide)


def _root_art() -> tuple[Image.Image, Image.Image]:
    # Os pontos seguem as fibras da raiz seca à direita da câmera original.
    fracture = [(431.1, 232.9), (432.8, 233.8), (432.4, 235.5), (434.5, 236.3),
                (435.8, 237.9), (435.1, 239.6), (437.5, 240.8), (439.5, 242.4), (441.1, 243.9)]
    opening = [(431.1, 232.9), (433.1, 233.1), (433.3, 234.1), (433.1, 235.15),
               (435, 235.7), (436.8, 237.6), (436.1, 239.15), (438.1, 240.2),
               (441.1, 243.9), (438.2, 242.35), (436.8, 241.5), (434.0, 240.2),
               (434.55, 238.15), (433.7, 237.35), (431.8, 236.2), (431.8, 234.5)]
    split = [(435.4, 239.4), (433.8, 240.8), (433.15, 242.3), (431.85, 243.05)]
    scale = 8
    canvas = tuple(value * scale for value in ART_SIZE)

    def point(x: float, y: float) -> tuple[int, int]:
        return round((x - ART_ORIGIN[0]) * scale), round((y - ART_ORIGIN[1]) * scale)

    def stroke(draw: ImageDraw.ImageDraw, path: list[tuple[float, float]], color: object,
               width: float, dx: float = 0, dy: float = 0) -> None:
        draw.line([point(x + dx, y + dy) for x, y in path], fill=color,
                  width=round(width * scale), joint='curve')

    crack = Image.new('RGBA', canvas)
    bark = ImageDraw.Draw(crack)
    bark.polygon([point(x, y) for x, y in opening], fill=(19, 17, 18, 214))
    stroke(bark, fracture[2:-2], (12, 14, 17, 232), 0.77)
    stroke(bark, split, (30, 27, 24, 173), 0.49)
    stroke(bark, opening[1:5], (184, 157, 123, 128), 0.52, 0.16, -0.03)
    stroke(bark, opening[5:8], (141, 113, 87, 115), 0.59, 0.38, -0.11)
    stroke(bark, opening[9:12], (134, 119, 103, 99), 0.41, -0.08, 0.13)
    bark.polygon([point(429.7, 234.6), point(430.85, 235.4), point(429.55, 235.92)], fill=(154, 131, 102, 147))
    bark.polygon([point(439.1, 237), point(441.3, 237.66), point(440.2, 238.51)], fill=(163, 142, 120, 109))

    halo_mask = Image.new('L', canvas)
    stroke(ImageDraw.Draw(halo_mask), fracture[1:-1], 220, 3.7)
    halo = Image.new('RGBA', canvas, (192, 194, 181))
    halo.putalpha(halo_mask.filter(ImageFilter.GaussianBlur(2.65 * scale)))
    core = Image.new('RGBA', canvas)
    gleam = ImageDraw.Draw(core)
    stroke(gleam, fracture[1:-1], (212, 212, 189, 153), 1.03)
    stroke(gleam, fracture[2:7], (240, 234, 212, 224), 0.61)
    gleam.ellipse((point(433.9, 236.25), point(436.55, 238.7)), fill=(227, 224, 199, 158))
    gleam.ellipse((point(434.8, 237.0), point(436.1, 238.19)), fill=(249, 242, 220, 233))
    light = Image.alpha_composite(halo, core)
    package_size = tuple(value * 4 for value in ART_SIZE)
    return crack.resize(package_size, Image.Resampling.LANCZOS), light.resize(package_size, Image.Resampling.LANCZOS)


def write_root_art(package: Path) -> tuple[Path, Path, Path]:
    output = package / ART_DIRECTORY
    output.mkdir(parents=True, exist_ok=True)
    crack, light = _root_art()
    paths = output / CRACK_FILE, output / LIGHT_FILE, output / f'{MAP_NAME}.bgx'
    crack.save(paths[0])
    light.save(paths[1])
    x, y = ART_ORIGIN
    width, height = ART_SIZE
    blocks = ['USE_BASE_SCENE\n']
    for layer, depth in ((CRACK_FILE, CRACK_DEPTH), (LIGHT_FILE, LIGHT_DEPTH)):
        blocks.append(f'\nOVERLAY\nCameraId: 0\nViewportId: 0\nPosition: {x}, {y}, {depth}\n'
                      f'Size: {width}, {height}\nImage: {layer}\nShader: PSX/FieldMap_Abr_None\n')
    paths[2].write_text(''.join(blocks), encoding='utf-8', newline='\n')
    return paths
