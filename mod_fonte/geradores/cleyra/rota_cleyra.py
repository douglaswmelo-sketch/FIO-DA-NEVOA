"""Abre uma rota jogável pelas ruínas entre o pouso de Cid e o mirante."""

import re
from textwrap import dedent, indent


MODE = "( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13034 != 0 ) && ( VARL_GenBool_13040 != 0 )"
SAND_LOST = "VARL_GenBool_13041"
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")

LINES = (
    (460, "[EIKO]\nO cristal puxa em direção à vila.\nVamos subir por aqui.",
          "[EIKO]\nThe crystal's pulling toward town.\nLet's take this way up."),
    (461, "Glin\nDá pra ouvir o vento nas casas.\nNinguém veio fechar as portas?",
          "Glin\nI can hear wind inside the houses.\nDidn't anyone close the doors?"),
    (462, "[VIVI]\nAcho que tiveram de sair depressa.\nVamos com cuidado.",
          "[VIVI]\nI think they had to leave in a hurry.\nLet's be careful."),
    (463, "[EIKO]\nTá brilhando mais forte.\nÉ pelo caminho do mirante.",
          "[EIKO]\nIt's getting brighter.\nTake the path to the lookout."),
)


def _field(source: str, expected: int) -> tuple[str, str]:
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(expected)]:
        raise ValueError(f"Use somente o bloco de trabalho do campo {expected}")
    newline = "\r\n" if "\r\n" in source else "\n"
    return source.replace("\r\n", "\n"), newline


def _replace(text: str, anchor: str, replacement: str) -> str:
    if text.count(anchor) != 1:
        raise ValueError(f"Trecho ausente ou repetido: {anchor.splitlines()[0]!r}")
    return text.replace(anchor, replacement, 1)


def _routine(text: str, name: str) -> str:
    matches = re.findall(rf"(?ms)^Function {name}\n.*?(?=^#HW |\Z)", text)
    if len(matches) != 1:
        raise ValueError(f"Esperava a função {name} exatamente uma vez")
    return matches[0]


def _block(body: str) -> str:
    return f"    if ( {MODE} ) {{\n" + indent(dedent(body).strip() + "\n", "        ") + "    }\n"


def _before_stock(text: str, function: str, body: str) -> str:
    anchor = f"Function {function}\n"
    return _replace(text, anchor, anchor + _block(body))


def _vivi(spawn: str) -> str:
    return "SetModel( 8, 61 ) // Vivi\n" + spawn + """\
SetStandAnimation( 148 )
SetWalkAnimation( 571 )
SetRunAnimation( 419 )
SetLeftAnimation( 917 )
SetRightAnimation( 918 )
SetInactiveAnimation( 912 )
SetObjectLogicalSize( 20, 30, 44 )
SetAnimationStandSpeed( 14, 16, 18, 20 )
SetHeadFocusMask( 65, 57 )
SetObjectFlags( 7 )
SetPathing( 1 )
DefinePlayerCharacter(  )
set VAR_GlobBool_158 = 1
return
"""


def _intro(entrance: int, texts: tuple[int, ...]) -> str:
    boxes = "".join(f"    WindowSync( 0, 16, {index} )\n" for index in texts)
    return f"if ( ( General_FieldEntrance == {entrance} ) && ( {SAND_LOST} == 0 ) ) {{\n{boxes}}}\n"


def _walkable(text: str, *, control: str, player: int, regions: tuple[int, ...],
              spawn: str, ambience: str, intro: str) -> str:
    controls = f"    SetControlDirection( {control} )\n"
    doors = "".join(f"InitRegion( {uid}, 0 )\n" for uid in regions)
    init = f"""\
DisableMove(  )
DisableMenu(  )
SetRandomBattleFrequency( 0 )
SetWeather( 0, 0 )
set VAR_GlobBool_144 = 0
set VAR_GlobBool_155 = 0
set VAR_GlobBool_156 = 0
set VAR_GlobBool_158 = 0
set Field_AmbientSoundState1 = 0
set Field_AmbientSoundState2 = 0
InitCode( 1, 0 ) // Cintilação do cenário no original
InitObject( {player}, 0 ) // Vivi
{doors}RunSoundCode( 0, 89 ) // Mourning in the Sky
while ( SyncSounds != 0 ) {{
    Wait( 1 )
}}
set Field_MusicVolume = 125
RunSoundCode1( 16897, 89, Field_MusicVolume )
set VAR_GlobBool_167 = 0
SetTriangleFlagMask( 255 )
Wait( 2 )
{ambience}CalculateScreenPosition( 250 )
FadeFilter( 7, 16, 255, 0, 0, 0 )
Wait( 16 )
{intro}set VAR_GlobBool_159 = 1
EnableMove(  )
EnableMenu(  )
return
"""
    function = _routine(text, "Main_Init")
    text = _replace(text, function, _replace(function, controls, controls + _block(init)))
    text = _before_stock(text, "Zidane_Init", _vivi(spawn))
    text = _before_stock(text, "Zidane_Loop", "return")
    return _before_stock(text, "Main_Reinit", """\
SetRandomBattleFrequency( 0 )
SetTriangleFlagMask( 255 )
set VAR_GlobBool_158 = 1
set VAR_GlobBool_159 = 1
CalculateScreenPosition( 250 )
FadeFilter( 7, 16, 255, 0, 0, 0 )
EnableMove(  )
EnableMenu(  )
return
""")


def patch_entry(source: str) -> str:
    """Entrada do embarque, subida pela vila e retorno pelo ponto de pouso."""
    text, newline = _field(source, 1101)
    text = _walkable(
        text, control="4, 4", player=25, regions=(20, 22),
        spawn="""\
if ( General_FieldEntrance == 811 ) {
    CreateObject( 1681, 3616 )
    TurnInstant( 68 )
} else {
    CreateObject( -683, -1676 )
    TurnInstant( 170 )
}
""",
        ambience="RunTileAnimation( 0, 0 )\nSetTileAnimationFlags( 0, 16 )\nSetTileAnimationSpeed( 0, 128 )\n",
        intro=_intro(697, (460,)),
    )
    # A região original do tronco tem o balão de embarque apenas nesta história.
    door = _routine(text, "Region22_Range")
    cue = "    ifnot ( IsMovementEnabled ) {\n        return\n    }\n"
    travel = dedent(door.split(cue, 1)[1]).rstrip() + "\n"
    travel = travel.replace("1100", "2850").replace("Cleyra/Tree Trunk", "Nave de Cid")
    travel = _replace(travel, "set General_FieldEntrance = 801\n", "set General_FieldEntrance = 694\n")
    door_updated = _replace(door, cue, cue + _block("Bubble( 1 )\nreturn"))
    talk = (
        "#HW newfunction 3\nFunction Region22_SpeakBTN\n" + cue
        + _block("DisableMove(  )\nDisableMenu(  )\n" + travel) + "    return\n\n\n"
    )
    return _replace(text, door, door_updated + talk).replace("\n", newline)


def patch_town(source: str) -> str:
    """Mantém os caminhos naturais do portão e do mirante, com Vivi jogável."""
    text, newline = _field(source, 1105)
    text = _walkable(
        text, control="-16, 0", player=35, regions=(27, 30),
        spawn="""\
if ( General_FieldEntrance == 816 ) {
    CreateObject( -1033, 6431 )
    TurnInstant( 238 )
} else {
    CreateObject( 309, -531 )
    TurnInstant( 132 )
}
""",
        ambience="", intro=_intro(801, (461, 462, 463)),
    )
    return text.replace("\n", newline)


def route_text() -> str:
    """As falas novas da travessia no banco 290 de Cleyra."""
    out = ["#HW filetype TEXT", "", "#HW fileid 290 // Cleyra"]
    for index, portuguese, english in LINES:
        out.append(f"#HW text {index}")
        for language in LANGUAGES:
            body = portuguese if language == "us" else english
            out.extend((f"#HW language {language}", f"[STRT=252,3][MPOS=32,127][FLIM]{body}", ""))
    return "\n".join(out)
