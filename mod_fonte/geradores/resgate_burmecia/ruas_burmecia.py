"""Abre a passagem do portão e a rua original de Burmecia para o resgate."""

import re
from textwrap import dedent, indent


STORY = "( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13034 != 0 )"
RESCUED = "VARL_GenBool_13038"
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")


def _field(source: str, expected: int) -> tuple[str, str]:
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(expected)]:
        raise ValueError(f"Use somente o bloco original de trabalho do campo {expected}")
    return source.replace("\r\n", "\n"), "\r\n" if "\r\n" in source else "\n"


def _replace(text: str, old: str, new: str) -> str:
    if text.count(old) != 1:
        raise ValueError(f"Trecho inesperado em {old.splitlines()[0]!r}")
    return text.replace(old, new, 1)


def _routine(text: str, name: str) -> str:
    matches = re.findall(rf"(?ms)^Function {name}\n.*?(?=^#HW |\Z)", text)
    if len(matches) != 1:
        raise ValueError(f"Esperava a função {name} exatamente uma vez")
    return matches[0]


def _guard(body: str) -> str:
    return f"    if ( {STORY} ) {{\n" + indent(dedent(body).strip() + "\n", "        ") + "    }\n"


def patch_gate(source: str) -> str:
    """Torna a ação do portão norte uma passagem, com a transição original."""
    text, newline = _field(source, 750)
    door = _routine(text, "Region20_Range")
    first = door.index("    set VAR_GlobBool_162 = 1\n")
    last = door.index("    Field( 751 ) // Burmecia/Suburb\n") + len("    Field( 751 ) // Burmecia/Suburb\n")
    transition = dedent(door[first:last])
    action = _routine(text, "Region20_SpeakBTN")
    old = "        WindowSync( 0, 16, 358 )\n        EnableMove(  )\n        EnableMenu(  )\n"
    route = (
        f"        if ( {RESCUED} == 0 ) {{\n"
        "            WindowSync( 0, 16, 359 )\n"
        "        }\n"
        + indent(transition + "return\n", "        ")
    )
    updated = _replace(action, old, route)
    return _replace(text, action, updated).replace("\n", newline)


_STREET_SETUP = """\
DisableMove(  )
DisableMenu(  )
if ( General_FieldEntrance == 10000 ) {
    set General_FieldEntrance = 600
}
set VAR_GlobBool_144 = 0
set VAR_GlobBool_155 = 0
set VAR_GlobBool_156 = 0
set VAR_GlobBool_158 = 0
set VAR_GlobUInt8_30 = 75
SetWeather( 12, 38 )
SetRandomBattleFrequency( 0 )
InitObject( 16, 0 ) // Vivi
InitObject( 10, 0 ) // Freya
InitRegion( 14, 0 ) // Próximo pátio
InitRegion( 15, 0 ) // Portão
RunSoundCode( 0, 68 ) // Burmecia
while ( SyncSounds != 0 ) {
    Wait( 1 )
}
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
CalculateScreenPosition( 250 )
FadeFilter( 7, 16, 255, 0, 0, 0 )
Wait( 16 )
set VAR_GlobBool_159 = 1
EnableMenu(  )
EnableMove(  )
return
"""


_VIVI = """\
SetModel( 8, 61 ) // Vivi
if ( General_FieldEntrance == 603 ) {
    CreateObject( -1799, 7150 )
    TurnInstant( 244 )
} else {
    CreateObject( -63, 640 )
    TurnInstant( 120 )
}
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


_FREYA = f"""\
SetModel( 192, 94 ) // Freya
if ( General_FieldEntrance == 603 ) {{
    CreateObject( -1525, 7131 )
    TurnInstant( 220 )
}} else {{
    CreateObject( -122, 755 )
    TurnInstant( 120 )
}}
SetStandAnimation( 2556 )
SetWalkAnimation( 2553 )
SetRunAnimation( 2558 )
SetLeftAnimation( 2555 )
SetRightAnimation( 2551 )
SetObjectLogicalSize( 18, 24, 35 )
SetAnimationStandSpeed( 14, 16, 18, 20 )
SetHeadFocusMask( 105, 53 )
SetObjectFlags( 5 )
SetPathing( 1 )
return
"""


_GUIDE = f"""\
if ( ( General_FieldEntrance == 600 ) && ( {RESCUED} == 0 ) ) {{
    Wait( 90 )
    SetWalkSpeed( 35 )
    InitWalk(  )
    Walk( -169, 1003 )
    Walk( -250, 1266 )
    Walk( -350, 1532 )
    Walk( -423, 1830 )
}}
return
"""


_GUIDE_TALK = f"""\
ifnot ( IsMovementEnabled ) {{
    return
}}
DisableMove(  )
DisableMenu(  )
if ( {RESCUED} == 0 ) {{
    WindowSync( 0, 128, 360 )
}} else {{
    WindowSync( 0, 128, 361 )
}}
EnableMenu(  )
EnableMove(  )
return
"""


def _insert(text: str, name: str, body: str) -> str:
    anchor = f"Function {name}\n"
    return _replace(text, anchor, anchor + _guard(body))


def patch_street(source: str) -> str:
    """Mantém as duas saídas da rua e coloca Freya no caminho dos feridos."""
    text, newline = _field(source, 751)
    main = _routine(text, "Main_Init")
    # Os códigos 1 a 8 geram partículas de chuva nas esquinas nativas.
    rain = main[main.index("    InitCode( 1, 0 )"):main.index("    SetRandomBattleFrequency( 64 )")]
    body = _STREET_SETUP.replace("SetWeather( 12, 38 )\n", "SetWeather( 12, 38 )\n" + dedent(rain), 1)
    control = "    SetControlDirection( -10, -9 )\n"
    text = _replace(text, main, _replace(main, control, control + _guard(body)))
    text = _insert(text, "Zidane_Init", _VIVI)
    text = _insert(
        text,
        "Main_Reinit",
        "SetWeather( 12, 38 )\nSetTriangleFlagMask( 255 )\nSetRandomBattleFrequency( 0 )\n"
        "set VAR_GlobBool_158 = 1\nset VAR_GlobBool_159 = 1\n"
        "CalculateScreenPosition( 250 )\nFadeFilter( 7, 16, 255, 0, 0, 0 )\n"
        "EnableMove(  )\nEnableMenu(  )\nreturn\n",
    )

    actor = re.search(r"(?ms)^#HW newentry 10\n.*?(?=^#HW newentry 11\n)", text)
    if actor is None:
        raise ValueError("Ator de Freya não encontrado no campo 751")
    patched = actor[0]
    for name, body in (("Init", _FREYA), ("Loop", _GUIDE), ("SpeakBTN", _GUIDE_TALK)):
        patched = _insert(patched, f"Burmecian_SoldierA_{name}", body)
    return (text[:actor.start()] + patched + text[actor.end():]).replace("\n", newline)


def street_text() -> str:
    """Textos adicionais de Freya no banco 77 de Burmecia."""
    rows = (
        (359, "Freya\nA patrulha abriu uma passagem.\nPor aqui!", "Freya\nThe patrol cleared a passage.\nThis way!"),
        (360, "Freya\nSiga pela rua principal.\nO aviso veio do pátio adiante.", "Freya\nFollow the main road.\nThe call came from the next courtyard."),
        (361, "Freya\nA patrulha já está levando os feridos\npara um lugar seco.", "Freya\nThe patrol is bringing the injured\nsomewhere dry."),
    )
    out = ["#HW filetype TEXT", "", "#HW fileid 77 // Burmecia"]
    for index, portuguese, english in rows:
        out.append(f"#HW text {index}")
        for language in LANGUAGES:
            out.extend((f"#HW language {language}", f"[STRT=220,3]{portuguese if language == 'us' else english}", ""))
    return "\n".join(out)
