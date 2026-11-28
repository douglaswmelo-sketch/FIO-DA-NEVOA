"""Ressonância da raiz e primeiro caminho de Iifa no Ato 2."""

import re
from textwrap import dedent, indent


OUTER, ROOTS, AIRSHIP = 1650, 1651, 2850
LANDING, AIRSHIP_RETURN = 706, 694
TEXT_ID = 738
ECHO, REACHED_ROOTS = "VARL_GenBool_13047", "VARL_GenBool_13048"
STORY = (
    "( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13034 != 0 )"
    " && ( VARL_GenBool_13043 != 0 ) && ( VARL_GenBool_13044 != 0 )"
    " && ( VARL_GenBool_13045 == 0 )"
)
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")

DIALOGUE = {
    370: ("[EIKO]\nOuço tantas vozes aqui...\nSão almas. Muitas.", "[EIKO]\nThere are so many voices here...\nSouls. So many of them."),
    371: ("[QUINA]\nAguenta, Vivi. Quina segura firme.", "[QUINA]\nHold on, Vivi. Quina got you."),
    372: ("Glin\nA raiz deu dois pulos na minha mão.", "Glin\nThe root jumped twice in my hand."),
    373: ("[EIKO]\nFoi isso que Ygg sentiu. Encosta\na raiz aqui. Vamos ouvir.", "[EIKO]\nThat's what Ygg felt. Bring the root\nover here. Let's listen."),
    374: ("A raiz pulsa. Por baixo da pedra,\noutra raiz responde.", "The root pulses. Beneath the stone,\nanother root answers."),
    375: ("Glin\nFoi lá embaixo. Logo depois\nas raízes se mexeram.", "Glin\nIt came from down there. Then\nthe roots started moving."),
    376: ("[EIKO]\nAbriu uma passagem. Glin, guarde a\nraiz. Vou na frente com você.", "[EIKO]\nThere's a way through. Glin, keep\nthe root safe. I'll go ahead with you."),
    377: ("[QUINA]\nQuina leva o Vivi. Vão na frente\ne avisem onde o chão é firme.", "[QUINA]\nQuina carry Vivi. You go ahead\nand tell Quina where ground is firm."),
    378: ("[EIKO]\nA passagem está aberta. Desça pela\nraiz que passa junto à pedra.", "[EIKO]\nThe way is open. Follow the root\ndown past the stone."),
    379: ("[EIKO]\nA raiz está respondendo aqui.\nPrecisamos encostá-la na pedra.", "[EIKO]\nThe root is answering here.\nWe need to touch it to the stone."),
    380: ("[EIKO]\nA galeria segue para baixo.\nTem marcas antigas no chão.", "[EIKO]\nThe passage goes down.\nThere are old marks on the ground."),
    381: ("Glin\nPosso ir na frente e testar o chão?\nVocê tem as mãos ocupadas, Quina.", "Glin\nCan I go ahead and test the ground?\nYour hands are full, Quina."),
    382: ("[QUINA]\nPode. Aprende bem onde pisa.\nVivi vai querer saber como foi.", "[QUINA]\nGo ahead. Remember where you step.\nVivi want to hear how it went."),
    383: ("[EIKO]\nAs raízes ainda se mexem. Vamos\nfazer uma pausa antes de descer.", "[EIKO]\nThe roots are still moving.\nLet's pause before we go down."),
}

QUINA_ANIM = (3228, 3237, 3230, 3235, 3227)
EIKO_ANIM = (7503, 7518, 7506, 7516, 7514)
GLIN_ANIM = (148, 571, 419, 917, 918)


def _replace(source: str, anchor: str, replacement: str) -> str:
    if source.count(anchor) != 1:
        raise ValueError(f"Iifa: trecho inesperado em {anchor.splitlines()[0]!r}")
    return source.replace(anchor, replacement, 1)


def _guard(body: str, condition: str = STORY) -> str:
    return f"    if ( {condition} ) {{\n{indent(dedent(body).strip(), '        ')}\n    }}\n"


def _after_header(source: str, name: str, body: str) -> str:
    anchor = f"Function {name}\n"
    return _replace(source, anchor, anchor + _guard(body))


def _region(source: str, number: int, body: str, condition: str = STORY) -> str:
    cue = f"Function Region{number}_Range\n    ifnot ( IsMovementEnabled ) {{\n        return\n    }}\n"
    return _replace(source, cue, cue + _guard(body, condition))


def _region_speech(source: str, number: int, next_entry: int, text_id: int, condition: str) -> str:
    cue = f"#HW newentry {next_entry}\n"
    speaker = f"""\
#HW newfunction 3
Function Region{number}_SpeakBTN
    if ( ( {condition} ) && IsMovementEnabled ) {{
        DisableMove(  )
        DisableMenu(  )
        WindowSync( 0, 16, {text_id} )
        EnableMenu(  )
        EnableMove(  )
    }}
    return


"""
    return _replace(source, cue, speaker + cue)


def _actor(model: int, model_size: int, position: str, animations: tuple[int, int, int, int, int], flags: int) -> str:
    stand, walk, run, left, right = animations
    return f"""\
SetModel( {model}, {model_size} )
{position}
SetStandAnimation( {stand} )
SetWalkAnimation( {walk} )
SetRunAnimation( {run} )
SetLeftAnimation( {left} )
SetRightAnimation( {right} )
SetObjectLogicalSize( 20, 30, 44 )
SetAnimationStandSpeed( 14, 16, 18, 20 )
SetObjectFlags( {flags} )
SetPathing( 1 )
"""


def _position(x: int, z: int, turn: int) -> str:
    return f"CreateObject( {x}, {z} )\nTurnInstant( {turn} )"


def _quina(field: int) -> str:
    position = _position(2807, 1140, 160)
    if field == OUTER:
        position = (
            "if ( General_FieldEntrance == 5 ) {\n" + indent(_position(2809, -3209, 223), "    ")
            + "\n} else {\n" + indent(_position(5064, -5101, 88), "    ") + "\n}"
        )
    return _actor(273, 92, position, QUINA_ANIM, 7) + "DefinePlayerCharacter(  )\nset VAR_GlobBool_158 = 1\nreturn"


def _start(field: int) -> str:
    if field == OUTER:
        actors = """\
InitObject( 19, 0 ) // Quina
InitObject( 25, 0 ) // Eiko
InitObject( 20, 0 ) // Glin
InitCode( 6, 0 ) // Overlays do selo
InitRegion( 12, 0 ) // Entrada das raízes
InitRegion( 13, 0 ) // Volta à nave
"""
        scenery = "RunTileAnimation( 0, 0 )\nSetTileAnimationFlags( 0, 16 )\nSetTileAnimationSpeed( 0, 112 )"
        scene = ""
        flowers = 5
    else:
        actors = """\
InitObject( 10, 0 ) // Quina
InitObject( 11, 0 ) // Eiko
InitObject( 12, 0 ) // Glin
InitRegion( 8, 0 ) // Entrada da galeria profunda
InitRegion( 9, 0 ) // Volta à superfície
"""
        scenery = """\
SetTilePositionEx( 0, 0, 0, -1280 )
SetTileCamera( 0, 0 )
SetupTileLoopingWindow( 0, 0, 0, 336, 240 )
MoveTileLoop( 0, 1, 32767, 256 )
SetTileLoopType( 0, 1 )
ShowTile( 3, 0 )
ShowTile( 2, 0 )
ShowTile( 6, 0 )
ShowTile( 5, 0 )
MoveTile( 7, 1, 192, 192 )
SetTileColor( 0, 128, 128, 128 )
""".strip()
        scene = f"""\
if ( {REACHED_ROOTS} == 0 ) {{
    WindowSyncEx( 11, 0, 128, 380 )
    WindowSyncEx( 12, 0, 128, 381 )
    WindowSyncEx( 10, 0, 128, 382 )
    set {REACHED_ROOTS} = 1
}}
"""
        flowers = 1
    return f"""\
DisableMove(  )
DisableMenu(  )
set VAR_GlobBool_144 = 0
set VAR_GlobBool_155 = 0
set VAR_GlobBool_156 = 0
set VAR_GlobBool_158 = 0
SetWeather( 0, 0 )
SetRandomBattleFrequency( 0 )
{actors}InitObject( {flowers}, 128 ) // Flor da raiz
InitObject( {flowers}, 129 )
InitObject( {flowers}, 130 )
RunSoundCode( 0, 109 ) // Iifa, the Ancient Tree of Life
while ( SyncSounds != 0 ) {{
    Wait( 1 )
}}
set Field_MusicVolume = 125
RunSoundCode1( 16897, 109, Field_MusicVolume )
set VAR_GlobBool_167 = 0
SetTriangleFlagMask( 255 )
Wait( 2 )
{scenery}
set Field_AmbientSoundState1 = 2
RunSoundCode3( 53376, 2288, 0, -128, 87 )
RunSoundCode3( 54145, 2288, 0, -128, 87 )
CalculateScreenPosition( 250 )
FadeFilter( 7, 16, 255, 0, 0, 0 )
Wait( 16 )
{scene}set VAR_GlobBool_159 = 1
EnableMenu(  )
EnableMove(  )
return
"""


def _echo_scene() -> str:
    return f"""\
#HW newfunction 3
Function Eiko_SpeakBTN
    if ( ( {STORY} ) && IsMovementEnabled ) {{
        DisableMove(  )
        DisableMenu(  )
        if ( {ECHO} == 0 ) {{
            WindowSyncEx( 25, 0, 128, 370 )
            WindowSyncEx( 19, 0, 128, 371 )
            WindowSyncEx( 20, 0, 128, 372 )
            WindowSyncEx( 25, 0, 128, 373 )
            RunAnimation( 3792 ) // Eiko ergue a cabeça
            Wait( 18 )
            RunSoundCode3( 53248, 2305, 0, -128, 87 )
            RunSPSCode( 0, 130, 298, 0, 0 ) // Eco da raiz
            RunSPSCode( 0, 135, GetEntryPosX(25), GetEntryPosZ(25) - 100, GetEntryPosY(25) )
            RunSPSCode( 0, 145, 7000, 0, 0 )
            RunSPSCode( 0, 155, 128, 0, 0 )
            RunSPSCode( 0, 160, 24, 0, 0 )
            RunSPSCode( 0, 156, 1, 0, 0 )
            Wait( 20 )
            RunSPSCode( 0, 130, -1, 0, 0 )
            RunSoundCode3( 53248, 2305, 0, -128, 73 )
            WindowSync( 0, 16, 374 )
            RunAnimation( 3805 )
            SetStandAnimation( 7503 )
            WindowSyncEx( 20, 0, 128, 375 )
            WindowSyncEx( 25, 0, 128, 376 )
            WindowSyncEx( 19, 0, 128, 377 )
            set {ECHO} = 1
        }} else {{
            WindowSyncEx( 25, 0, 128, 378 )
        }}
        EnableMenu(  )
        EnableMove(  )
    }}
    return
"""


def _back_to_ship() -> str:
    return f"""\
DisableMove(  )
DisableMenu(  )
CalculateExitPosition(  )
ExitField(  )
set VAR_GlobBool_158 = 0
SetTriangleFlagMask( 127 )
PreloadField( 5, {AIRSHIP} )
set VAR_GlobInt16_21 = {AIRSHIP}
CalculateScreenPosition( 250 )
FadeFilter( 6, 24, 255, 255, 255, 255 )
Wait( 25 )
set Field_AmbientSoundState1 = 3
RunSoundCode1( 20864, 2288, 0 )
RunSoundCode( 265, 65535 )
set General_FieldEntrance = {AIRSHIP_RETURN}
Field( {AIRSHIP} )
return
"""


def _outside(source: str) -> str:
    eiko = _actor(443, 63, _position(2475, -2940, 96), EIKO_ANIM, 5) + "return"
    glin = _actor(662, 61, _position(2695, -3160, 145), GLIN_ANIM, 9) + "return"
    for stock, body in (("Eiko", eiko), ("Vivi", glin)):
        source = _after_header(source, f"{stock}_Init", body)
        source = _after_header(source, f"{stock}_Loop", "return")
    source = source.rstrip() + "\n\n\n" + _echo_scene()
    blocked = f"( {STORY} ) && ( {ECHO} == 0 )"
    source = _region(source, 12, "Bubble( 1 )\nreturn", blocked)
    source = _region_speech(source, 12, 13, 379, blocked)
    return _region(source, 13, _back_to_ship())


def _inside(source: str) -> str:
    source = _region(source, 8, "Bubble( 1 )\nreturn")
    source = _region_speech(source, 8, 9, 383, STORY)
    cast = ((11, "Eiko", 443, 63, _position(2920, 1285, 96), EIKO_ANIM),
            (12, "Glin", 662, 61, _position(3020, 1425, 145), GLIN_ANIM))
    for uid, name, model, size, position, animations in cast:
        body = indent(_actor(model, size, position, animations, 9) + "return", "    ")
        source = source.rstrip() + f"\n\n\n#HW newentry {uid}\n#HW newfunction 0\nFunction {name}_Init\n{body}\n"
    return source


def patch_iifa(source: str, field_id: int) -> str:
    """Conserva os campos originais e abre a trilha curta sob as flags da campanha."""
    if field_id not in (OUTER, ROOTS) or re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(field_id)]:
        raise ValueError("Use somente o bloco stock 1650 ou 1651 correspondente")
    newline = "\r\n" if "\r\n" in source else "\n"
    text = source.replace("\r\n", "\n")
    control = "    SetControlDirection( -32, -32 )\n" if field_id == OUTER else "    SetControlDirection( 0, 0 )\n"
    text = _replace(text, control, control + _guard(_start(field_id)))
    text = _after_header(text, "Zidane_Init", _quina(field_id))
    text = _after_header(text, "Zidane_Loop", "return")
    if field_id == ROOTS:
        text = _after_header(text, "Main_Reinit", "SetRandomBattleFrequency( 0 )\n"
                             "SetTriangleFlagMask( 255 )\nset VAR_GlobBool_158 = 1\nset VAR_GlobBool_159 = 1\n"
                             "CalculateScreenPosition( 250 )\nFadeFilter( 7, 16, 255, 0, 0, 0 )\n"
                             "EnableMove(  )\nEnableMenu(  )\nreturn")
    return (_outside(text) if field_id == OUTER else _inside(text)).replace("\n", newline)


def iifa_text() -> str:
    """Novos textos do caminho das raízes no banco stock 738."""
    lines = ["#HW filetype TEXT", "", f"#HW fileid {TEXT_ID} // Iifa Tree Roots"]
    for text_id, (portuguese, english) in DIALOGUE.items():
        lines.append(f"#HW text {text_id}")
        for lang in LANGUAGES:
            body = portuguese if lang == "us" else english
            lines.extend((f"#HW language {lang}", f"[STRT=238,{len(body.splitlines())}]{body}", ""))
    return "\n".join(lines)
