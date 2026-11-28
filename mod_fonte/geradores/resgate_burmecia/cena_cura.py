"""Monta o encontro com o ferido no segundo trecho do subúrbio de Burmecia."""

import re
from textwrap import dedent, indent


FIELD_ID = 752
TEXT_ID = 77
STORY = "( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13034 != 0 )"
RESCUED = "VARL_GenBool_13038"
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")

PATIENT = 12
GLIN = 13
FREYA = 14
VIVI = 23

PATIENT_X, PATIENT_Z = -1359, 3181
GLIN_START = (-1670, 2945)
GLIN_AT_PATIENT = (-1505, 3065)
FREYA_POS = (-1255, 2945)

SPAWNS = {602: (-2292, 517, 146), 605: (3674, 4838, 22)}

DIALOGUE = (
    (370, "Freya\nO chão cedeu sob ele.\nGlin, vem cá.", "Freya\nThe ground gave way under him.\nGlin, come here."),
    (371, "Glin\nEu sei cuidar disso.\nSó nunca tentei numa pessoa.", "Glin\nI know how to do this.\nI've just never tried it on someone."),
    (372, "[VIVI]\nLembra do gelo? Um passo de\ncada vez. Eu espero.", "[VIVI]\nRemember the ice? One step\nat a time. I'll wait."),
    (373, "Glin\nCura.", "Glin\nCure."),
    (374, "Soldado\nO ar voltou...\nQual é o seu nome?", "Soldier\nI can breathe again...\nWhat's your name?"),
    (375, "Glin\nGlin.", "Glin\nGlin."),
    (376, "Soldado\nObrigado, Glin. Sou Narel.", "Soldier\nThank you, Glin. I'm Narel."),
    (377, "Glin\nÉ a primeira vez que alguém\nme agradece por magia.", "Glin\nThat's the first time anyone's\nthanked me for magic."),
    (378, "[VIVI]\nVocê esperou ele respirar.\nFicou com ele até passar.", "[VIVI]\nYou waited for him to breathe.\nYou stayed until it passed."),
    (379, "Freya\nA escadaria a leste dá na oficina.\nOs engenheiros descem por ali.", "Freya\nThe east stairs lead to the workshop.\nThe engineers go below from there."),
    (380, "Freya\nA patrulha já vem buscar Narel.\nVamos ver o que houve lá embaixo.", "Freya\nThe patrol is coming for Narel.\nLet's see what happened down there."),
    (381, "Narel\nJá consigo ficar de pé.\nVou esperar a patrulha aqui.", "Narel\nI can stand now.\nI'll wait here for the patrol."),
    (382, "[VIVI]\nA Freya está com o ferido\nna rua de baixo. Vamos ajudá-lo.", "[VIVI]\nFreya's with the injured man\non the lower street. Let's help him."),
    (383, "Freya\nAntes de subir, examine o ferido\nà minha frente. Glin pode ajudar.", "Freya\nCheck on the injured man in front of\nme before we go up. Glin can help."),
    (384, "Freya\nPela escadaria do lado leste.\nEncontro vocês na oficina.", "Freya\nTake the stairs on the east side.\nI'll meet you at the workshop."),
)


def _replace(source: str, anchor: str, replacement: str) -> str:
    if source.count(anchor) != 1:
        raise ValueError(f"Campo {FIELD_ID}: trecho inesperado em {anchor.splitlines()[0]!r}")
    return source.replace(anchor, replacement, 1)


def _guard(body: str) -> str:
    return f"    if ( {STORY} ) {{\n{indent(dedent(body).strip(), '        ')}\n    }}\n"


def _after_header(source: str, name: str, body: str) -> str:
    anchor = f"Function {name}\n"
    return _replace(source, anchor, anchor + _guard(body))


def _after_movement_guard(source: str, name: str, body: str) -> str:
    anchor = f"Function {name}\n    ifnot ( IsMovementEnabled ) {{\n        return\n    }}\n"
    return _replace(source, anchor, anchor + _guard(body))


def _speak(actor: int, text_id: int) -> str:
    return f"WindowSyncEx( {actor}, 0, 128, {text_id} )"


def _face(actor: int, target: int) -> str:
    return (f"TimedTurnEx( {actor}, AngleOfVector(( GetEntryPosX({target}) - "
            f"GetEntryPosX({actor}) ), ( GetEntryPosY({target}) - "
            f"GetEntryPosY({actor}) )), 12 )")


def _actor(model: int, model_size: int, pos: tuple[int, int], angle: int,
           animations: tuple[int, int, int, int, int], radius: tuple[int, int, int], flags: int) -> str:
    stand, walk, run, left, right = animations
    return f"""\
SetModel( {model}, {model_size} )
CreateObject( {pos[0]}, {pos[1]} )
TurnInstant( {angle} )
SetStandAnimation( {stand} )
SetWalkAnimation( {walk} )
SetRunAnimation( {run} )
SetLeftAnimation( {left} )
SetRightAnimation( {right} )
SetObjectLogicalSize( {radius[0]}, {radius[1]}, {radius[2]} )
SetAnimationStandSpeed( 14, 16, 18, 20 )
SetObjectFlags( {flags} )
SetPathing( 1 )
"""


VIVI_ANIMATIONS = (148, 571, 419, 917, 918)


def _player() -> str:
    street_x, street_z, street_angle = SPAWNS[602]
    stair_x, stair_z, stair_angle = SPAWNS[605]
    base = _actor(8, 61, (street_x, street_z), street_angle, VIVI_ANIMATIONS, (20, 30, 44), 7)
    marker = f"CreateObject( {street_x}, {street_z} )\nTurnInstant( {street_angle} )"
    slots = f"""\
if ( General_FieldEntrance == 605 ) {{
    CreateObject( {stair_x}, {stair_z} )
    TurnInstant( {stair_angle} )
}} else {{
    CreateObject( {street_x}, {street_z} )
    TurnInstant( {street_angle} )
}}"""
    return _replace(base, marker, slots) + "SetInactiveAnimation( 912 )\nDefinePlayerCharacter(  )\nset VAR_GlobBool_158 = 1\nreturn"


def _arrival() -> str:
    return f"""\
DisableMove(  )
DisableMenu(  )
set VAR_GlobBool_144 = 0
set VAR_GlobBool_155 = 0
set VAR_GlobBool_156 = 0
set VAR_GlobBool_158 = 0
set VAR_GlobUInt8_30 = 85
SetWeather( 14, 40 )
SetRandomBattleFrequency( 0 )
InitObject( {VIVI}, 0 ) // Vivi
InitObject( {PATIENT}, 0 ) // Narel
InitObject( {GLIN}, 0 ) // Glin
InitObject( {FREYA}, 0 ) // Freya
InitRegion( 19, 0 ) // Oficina
InitRegion( 21, 0 ) // Portão de Burmecia
RunSoundCode( 0, 68 ) // Burmecia
while ( SyncSounds != 0 ) {{
    Wait( 1 )
}}
set Field_MusicVolume = 125
RunSoundCode1( 16897, 68, Field_MusicVolume )
set VAR_GlobBool_167 = 0
set Field_AmbientSoundState1 = 2
set Field_AmbientSoundState2 = 2
RunSoundCode3( 53376, 1321, 0, -128, VAR_GlobUInt8_30 )
RunSoundCode3( 54145, 1321, 0, -128, VAR_GlobUInt8_30 )
RunSoundCode3( 53440, 1322, 0, -128, VAR_GlobUInt8_30 )
RunSoundCode3( 54145, 1322, 0, -128, VAR_GlobUInt8_30 )
SetTriangleFlagMask( 255 )
Wait( 2 )
SetTileAnimationFrame( 2, 5 )
SetTileAnimationFrame( 3, 5 )
CalculateScreenPosition( 250 )
FadeFilter( 7, 16, 255, 0, 0, 0 )
Wait( 16 )
set VAR_GlobBool_159 = 1
EnableMove(  )
EnableMenu(  )
return
"""


def _patient_scene() -> str:
    return f"""\
DisableMove(  )
DisableMenu(  )
if ( {RESCUED} != 0 ) {{
    {_speak(PATIENT, 381)}
}} else {{
    {_face(VIVI, PATIENT)}
    {_face(FREYA, PATIENT)}
    Wait( 12 )
    {_speak(FREYA, 370)}
    RunScriptSync( 2, {GLIN}, 16 ) // Glin se aproxima do ferido
    {_speak(GLIN, 371)}
    {_face(VIVI, GLIN)}
    {_speak(VIVI, 372)}
    {_speak(GLIN, 373)}
    RunScriptAsync( 2, {GLIN}, 17 ) // Glin lança Cura
    Wait( 16 )
    RunSoundCode3( 53248, 1992, 0, -128, 125 ) // Encantamento
    RunSPSCode( 1, 130, 1963, 0, 0 ) // Luz de cura
    RunSPSCode( 1, 135, {PATIENT_X}, -87, {PATIENT_Z} )
    RunSPSCode( 1, 140, 0, 0, 0 )
    RunSPSCode( 1, 145, 1880, 0, 0 )
    RunSPSCode( 1, 155, 255, 0, 0 )
    RunSPSCode( 1, 160, 18, 0, 0 )
    RunSPSCode( 1, 170, 0, 0, 0 )
    RunSPSCode( 1, 156, 1, 0, 0 )
    SetModelColor( 255, 146, 163, 149 )
    Wait( 27 )
    SetModelColor( 255, 128, 128, 128 )
    SetStandAnimation( 4676 ) // Narel fica de pé
    RunAnimation( 4676 )
    {_face(PATIENT, GLIN)}
    Wait( 14 )
    RunSPSCode( 1, 130, -1, 0, 0 )
    {_speak(PATIENT, 374)}
    {_speak(GLIN, 375)}
    {_speak(PATIENT, 376)}
    {_face(GLIN, VIVI)}
    {_speak(GLIN, 377)}
    {_speak(VIVI, 378)}
    {_face(FREYA, VIVI)}
    {_speak(FREYA, 379)}
    {_speak(FREYA, 380)}
    set {RESCUED} = 1
}}
EnableMove(  )
EnableMenu(  )
return
"""


def patch_cura(source: str) -> str:
    """Monta a cena e libera a conexão nativa com a residência após o resgate."""
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(FIELD_ID)]:
        raise ValueError(f"Use somente o bloco stock {FIELD_ID}")
    newline = "\r\n" if "\r\n" in source else "\n"
    text = source.replace("\r\n", "\n")

    control = "    SetControlDirection( 16, 16 )\n"
    text = _replace(text, control, control + _guard(_arrival()))
    text = _after_header(text, "Zidane_Init", _player())
    text = _after_header(text, "Zidane_Loop", "return")
    text = _after_header(
        text, "Main_Reinit", "SetWeather( 14, 40 )\nSetRandomBattleFrequency( 0 )\n"
        "SetTriangleFlagMask( 255 )\nset VAR_GlobBool_158 = 1\nset VAR_GlobBool_159 = 1\n"
        "CalculateScreenPosition( 250 )\nFadeFilter( 7, 16, 255, 0, 0, 0 )\n"
        "EnableMove(  )\nEnableMenu(  )\nreturn",
    )

    patient = _actor(66, 100, (PATIENT_X, PATIENT_Z), 63, (4676, 4699, 4678, 4680, 4686), (26, 45, 73), 5)
    patient += f"if ( {RESCUED} == 0 ) {{\n    SetStandAnimation( 11099 ) // Deitado\n}}\nreturn"
    glin = _actor(662, 61, GLIN_START, 111, VIVI_ANIMATIONS, (15, 0, 0), 9) + "return"
    freya = _actor(192, 94, FREYA_POS, 145, (2556, 2553, 2558, 2555, 2551), (26, 32, 48), 5) + "return"
    for native, initial in (("Burmecian_SoldierA", patient), ("Burmecian_Woman", glin), ("Burmecian_SoldierB", freya)):
        text = _after_header(text, f"{native}_Init", initial)
        text = _after_header(text, f"{native}_Loop", "return")

    text = _after_movement_guard(text, "Burmecian_SoldierA_SpeakBTN", _patient_scene())
    text = _after_movement_guard(text, "Burmecian_Woman_SpeakBTN", "return")
    text = _after_movement_guard(text, "Burmecian_SoldierB_SpeakBTN", f"""\
        DisableMove(  )
        DisableMenu(  )
        if ( {RESCUED} == 0 ) {{
            {_speak(FREYA, 383)}
        }} else {{
            {_speak(FREYA, 384)}
        }}
        EnableMove(  )
        EnableMenu(  )
        return
        """)

    cue = "#HW newentry 14\n"
    text = _replace(text, cue, f"""\
#HW newfunction 16
Function Burmecian_Woman_16
    SetPathing( 0 )
    SetWalkSpeed( 15 )
    InitWalk(  )
    WalkXZY( {GLIN_AT_PATIENT[0]}, GetEntryPosZ(255), {GLIN_AT_PATIENT[1]} )
    SetWalkSpeed( 20 )
    SetPathing( 1 )
    TurnTowardObject( {PATIENT}, 12 )
    WaitTurn(  )
    return


#HW newfunction 17
Function Burmecian_Woman_17
    RunAnimation( 12598 ) // Gesto de conjuração de Vivi reaproveitado pelo Glin
    Wait( 22 )
    RunAnimation( 12596 )
    Wait( 18 )
    RunAnimation( 12594 )
    Wait( 16 )
    SetStandAnimation( 148 )
    return


""" + cue)

    range_cue = "Function Region19_Range\n    ifnot ( IsMovementEnabled ) {\n        return\n    }\n"
    text = _replace(text, range_cue, range_cue + f"""\
    if ( ( {STORY} ) && ( {RESCUED} == 0 ) ) {{
        Bubble( 1 )
        return
    }}
""")
    next_region = "#HW newentry 20\n"
    text = _replace(text, next_region, f"""\
#HW newfunction 3
Function Region19_SpeakBTN
    if ( ( {STORY} ) && ( {RESCUED} == 0 ) && IsMovementEnabled ) {{
        DisableMove(  )
        DisableMenu(  )
        WindowSync( 0, 16, 382 )
        EnableMove(  )
        EnableMenu(  )
    }}
    return


""" + next_region)
    return text.replace("\n", newline)


def cura_text() -> str:
    """Retorna os novos textos narrativos do banco 77."""
    lines = ["#HW filetype TEXT", "", f"#HW fileid {TEXT_ID} // Burmecia"]
    for text_id, portuguese, english in DIALOGUE:
        lines.append(f"#HW text {text_id}")
        for lang in LANGUAGES:
            body = portuguese if lang == "us" else english
            lines.extend((f"#HW language {lang}", f"[STRT=244,{len(body.splitlines())}]{body}", ""))
    return "\n".join(lines)
