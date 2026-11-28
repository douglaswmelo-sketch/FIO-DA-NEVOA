"""Abre a rota pós-Ygg entre o portão de Conde Petie e a fonte."""

import re
from textwrap import dedent, indent


MODE = "( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13043 != 0 )"
VIVI_COLLAPSED = "( VARL_GenBool_13044 != 0 ) && ( VARL_GenBool_13045 == 0 )"
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")

LINES = (
    (360, "Conde Petie\nAtravesse o mercado e siga a\npassagem para a nascente.",
          "Conde Petie\nCross the market and follow\nthe passage to the spring."),
    (361, "A nave do Cid está na outra\nponta da ponte.",
          "Cid’s airship is at the other\nend of the bridge."),
    (362, "A passagem para a nascente\nfica no fundo do mercado.",
          "The passage to the spring\nis at the back of the market."),
)


def _field(source: str, expected: int) -> tuple[str, str]:
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(expected)]:
        raise ValueError(f"Use somente o bloco de trabalho do campo {expected}")
    newline = "\r\n" if "\r\n" in source else "\n"
    return source.replace("\r\n", "\n"), newline


def _replace(text: str, anchor: str, after: str) -> str:
    if text.count(anchor) != 1:
        raise ValueError(f"Trecho ausente ou repetido: {anchor.splitlines()[0]!r}")
    return text.replace(anchor, after, 1)


def _block(body: str) -> str:
    return f"    if ( {MODE} ) {{\n" + indent(dedent(body).strip() + "\n", "        ") + "    }\n"


def _before_stock(text: str, function: str, body: str) -> str:
    anchor = f"Function {function}\n"
    return _replace(text, anchor, anchor + _block(body))


def _player(spawn: str) -> str:
    return f"""\
if ( {VIVI_COLLAPSED} ) {{
    SetModel( 273, 92 ) // Quina
}} else {{
    SetModel( 8, 61 ) // Vivi
}}
{spawn}if ( {VIVI_COLLAPSED} ) {{
    SetStandAnimation( 3228 )
    SetWalkAnimation( 3237 )
    SetRunAnimation( 3230 )
    SetLeftAnimation( 3235 )
    SetRightAnimation( 3227 )
    SetHeadFocusMask( 65, 45 )
}} else {{
    SetStandAnimation( 148 )
    SetWalkAnimation( 571 )
    SetRunAnimation( 419 )
    SetLeftAnimation( 917 )
    SetRightAnimation( 918 )
    SetInactiveAnimation( 912 )
    SetHeadFocusMask( 65, 57 )
}}
SetObjectLogicalSize( 20, 30, 44 )
SetAnimationStandSpeed( 14, 16, 18, 20 )
SetObjectFlags( 7 )
SetPathing( 1 )
DefinePlayerCharacter(  )
set VAR_GlobBool_158 = 1
return
"""


def _campaign_field(text: str, *, control: str, player: int, zones: tuple[int, ...],
                    spawn: str, starting_view: str = "", hint: str = "") -> str:
    regions = "".join(f"InitRegion( {uid}, 0 )\n" for uid in zones)
    start = f"""\
set General_LoadedGame = 0
set VAR_GlobBool_159 = 0
set VAR_GlobBool_158 = 0
set VAR_GlobBool_144 = 0
set VAR_GlobBool_155 = 0
set VAR_GlobBool_156 = 0
set VAR_GlobUInt8_17 = 255
DisableMove(  )
DisableMenu(  )
SetWeather( 0, 0 )
SetRandomBattleFrequency( 0 )
SetControlDirection( {control} )
set Field_AmbientSoundID1 = 1332
set Field_AmbientSoundID2 = 65535
set Field_AmbientSoundState1 = 2
set Field_AmbientSoundState2 = 0
InitObject( {player}, 0 ) // Vivi ou Quina, conforme o estado da história
{regions}RunSoundCode( 0, 90 ) // Conde Petie
while ( SyncSounds != 0 ) {{
    Wait( 1 )
}}
set Field_MusicVolume = 125
RunSoundCode1( 16897, 90, Field_MusicVolume )
set VAR_GlobBool_167 = 0
RunSoundCode3( 53376, 1332, 0, -128, 90 )
RunSoundCode3( 54145, 1332, 0, -128, 90 )
SetTriangleFlagMask( 255 )
Wait( 2 )
{starting_view}CalculateScreenPosition( 250 )
FadeFilter( 7, 16, 255, 0, 0, 0 )
Wait( 18 )
{hint}set VAR_GlobBool_159 = 1
EnableMove(  )
EnableMenu(  )
return
"""
    text = _before_stock(text, "Main_Init", start)
    text = _before_stock(text, "Main_Loop", "return")
    if "Function Main_Reinit\n" in text:
        text = _before_stock(text, "Main_Reinit", """\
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
    return _before_stock(text, "Zidane_Init", _player(spawn))


_TO_AIRSHIP = """\
DisableMove(  )
DisableMenu(  )
set VAR_GlobBool_158 = 0
set VAR_GlobBool_162 = 0
set VAR_GlobBool_163 = 0
CalculateExitPosition(  )
ExitField(  )
SetTriangleFlagMask( 127 )
PreloadField( 5, 2850 ) // Nave de Cid
set VAR_GlobInt16_21 = 2850
CalculateScreenPosition( 250 )
FadeFilter( 6, 24, 255, 0, 0, 0 )
Wait( 25 )
RunSoundCode( 265, 65535 ) // Stop Current Music
RunSoundCode1( 20864, 1332, 0 ) // Stop Sound Res
set Field_AmbientSoundState1 = 3
set General_FieldEntrance = 694
Field( 2850 ) // Nave de Cid
return
"""


def patch_conde_gate(source: str) -> str:
    """Estende o campo 1500 autoral sem alterar o embarque da Travessia do Ato 1."""
    text, newline = _field(source, 1500)
    if "BattleEx( 1, 0, 271 )" not in text:
        raise ValueError("Use o campo 1500 da build dos guardas de Conde Petie")
    text = _campaign_field(
        text, control="8, 0", player=6, zones=(3, 4),
        spawn="""\
if ( General_FieldEntrance == 4 ) {
    CreateObject( -1566, 247 )
    TurnInstant( 0 )
} else {
    CreateObject( -1566, -2963 )
    TurnInstant( 128 )
}
""",
        starting_view="ShowTile( 5, 0 )\nShowTile( 6, 0 )\n",
        hint=f"""\
if ( ( General_FieldEntrance == 699 ) && !( {VIVI_COLLAPSED} ) ) {{
    WindowSync( 0, 16, 360 )
}}
if ( ( General_FieldEntrance == 4 ) && ( {VIVI_COLLAPSED} ) ) {{
    WindowSync( 0, 16, 361 )
}}
""",
    )
    cue = "    ifnot ( IsMovementEnabled ) {\n        return\n    }\n"
    marker = "Function Region3_Range\n" + cue
    text = _replace(text, marker, marker + _block("Bubble( 1 )\nreturn"))
    entry = "#HW newentry 4\n"
    talk = "#HW newfunction 3\nFunction Region3_SpeakBTN\n" + cue + _block(_TO_AIRSHIP) + "    return\n\n\n"
    return _replace(text, entry, talk + entry).replace("\n", newline)


def patch_conde_market(source: str) -> str:
    """Mantém as saídas nativas do mercado para a ponte e o caminho da fonte."""
    text, newline = _field(source, 1501)
    text = _campaign_field(
        text, control="-14, 0", player=14, zones=(8, 9),
        spawn="""\
if ( General_FieldEntrance == 12 ) {
    CreateObject( -761, 680 )
    TurnInstant( 200 )
} else {
    CreateObject( -1011, -989 )
    TurnInstant( 128 )
}
""",
        hint=f"""\
if ( ( General_FieldEntrance == 3 ) && !( {VIVI_COLLAPSED} ) ) {{
    WindowSync( 0, 16, 362 )
}}
""",
    )
    return text.replace("\n", newline)


def conde_route_text() -> str:
    """Devolve os novos avisos do percurso no banco 32 de Conde Petie."""
    out = ["#HW filetype TEXT", "", "#HW fileid 32 // Conde Petie"]
    for number, portuguese, english in LINES:
        out.append(f"#HW text {number}")
        for language in LANGUAGES:
            body = portuguese if language == "us" else english
            out.extend((f"#HW language {language}", f"[STRT=238,{len(body.splitlines())}][MPOS=35,127][FLIM]{body}", ""))
    return "\n".join(out)
