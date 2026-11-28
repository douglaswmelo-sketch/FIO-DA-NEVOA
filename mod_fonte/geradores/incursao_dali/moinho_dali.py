"""Liga a entrada de teste da Caverna ao alçapão original do moinho de Dali."""

import re
from textwrap import dedent, indent


CAVE_FIELD = 311
CAVE_RETURN = 682
MILL_FIELD = 356
MILL_ENTRANCE = 691
ROAD_ENTRANCES = "( General_FieldEntrance == 1 ) || ( General_FieldEntrance == 11 )"
DALI_ENTRANCE = 683
PROMPT_ID = 228
FLAG_INCURSAO = "VARL_GenBool_13029"
FLAG_PREVIA = "VARL_GenBool_13030"
FLAG_TESTE = "VARL_GenBool_13031"
INCURSAO = f"( General_ScenarioCounter >= 12060 ) && ( {FLAG_INCURSAO} != 0 )"
TESTE = f"( {INCURSAO} ) && ( {FLAG_TESTE} != 0 )"
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")


def _replace(source: str, anchor: str, replacement: str) -> str:
    if source.count(anchor) != 1:
        raise ValueError(f"Ponto de inserção ausente ou repetido: {anchor.splitlines()[0]!r}")
    return source.replace(anchor, replacement, 1)


def _field(source: str, expected: int) -> tuple[str, str]:
    newline = "\r\n" if "\r\n" in source else "\n"
    text = source.replace("\r\n", "\n")
    if re.findall(r"(?m)^#HW fileid (\d+)\b", text) != [str(expected)]:
        raise ValueError(f"Use somente o bloco original de trabalho do campo {expected}")
    return text, newline


def _routine(text: str, name: str) -> str:
    matches = re.findall(rf"(?ms)^Function {name}\n.*?(?=^#HW |\Z)", text)
    if len(matches) != 1:
        raise ValueError(f"Esperava a função {name} uma vez")
    return matches[0]


def _guard(condition: str, body: str) -> str:
    return f"    if ( {condition} ) {{\n" + indent(body, "        ") + "    }\n"


def _set_flags(*, incursao: int, previa: int, teste: int) -> str:
    return f"set {FLAG_INCURSAO} = {incursao}\nset {FLAG_PREVIA} = {previa}\nset {FLAG_TESTE} = {teste}\n"


def patch_field_311(source: str) -> str:
    """Acrescenta a quarta opção à saída 311 já compilável de Contraluz no Cais."""
    text, newline = _field(source, CAVE_FIELD)
    menu = _routine(text, "Region4_Talk")
    preview = re.search(
        r"(?ms)^    if \( GetDialogChoice == 2 \) \{\n(.*?)"
        r"(?=^        return\n    \}\n)",
        menu,
    )
    if preview is None:
        raise ValueError("Campo 311: opção de prévia de Dali ausente")

    existing = preview.group(1)
    branch = existing
    branch = _replace(branch, "PreloadField( 5, 405 ) // Dali", f"PreloadField( 5, {MILL_FIELD} ) // Moinho de Dali")
    branch = _replace(branch, "set VAR_GlobInt16_21 = 405", f"set VAR_GlobInt16_21 = {MILL_FIELD}")
    branch = _replace(
        branch,
        f"        set {FLAG_PREVIA} = 1\n"
        f"        set General_FieldEntrance = {DALI_ENTRANCE}\n"
        "        Field( 405 ) // Dali\n",
        indent(_set_flags(incursao=1, previa=0, teste=1), "        ")
        + f"        set General_FieldEntrance = {MILL_ENTRANCE}\n"
        f"        Field( {MILL_FIELD} ) // Moinho de Dali\n",
    )
    new_menu = _replace(menu, "    EnableDialogChoices( 7, 0 )\n", "    EnableDialogChoices( 15, 0 )\n")
    new_menu = _replace(
        new_menu,
        "    if ( GetDialogChoice == 2 ) {\n",
        _guard("GetDialogChoice == 3", dedent(branch) + "return\n")
        + "    if ( GetDialogChoice == 2 ) {\n",
    )
    new_menu = _replace(
        new_menu,
        f"        set {FLAG_PREVIA} = 1\n",
        indent(_set_flags(incursao=0, previa=1, teste=0), "        "),
    )
    new_menu = _replace(
        new_menu,
        "    set General_FieldEntrance = 681\n    Field( 255 ) // Ate a Pedra\n",
        indent(_set_flags(incursao=0, previa=0, teste=0), "    ")
        + "    set General_FieldEntrance = 681\n    Field( 255 ) // Ate a Pedra\n",
    )
    return _replace(text, menu, new_menu).replace("\n", newline)


def text_patch() -> str:
    """Substitui o menu 228 no bloco 8 do Hades."""
    portuguese = (
        "Para onde vamos agora?\n"
        "[CHOO][MOVE=18,0]Ficar na caverna\n"
        "[MOVE=18,0]Ir para a floresta\n"
        "[MOVE=18,0]Prévia de Dali\n"
        "[MOVE=18,0]Descer a Dali"
    )
    english = (
        "Where should we go now?\n"
        "[CHOO][MOVE=18,0]Stay in the cavern\n"
        "[MOVE=18,0]Go to the forest\n"
        "[MOVE=18,0]Dali preview\n"
        "[MOVE=18,0]Descend into Dali"
    )
    lines = ["#HW filetype TEXT", "", "#HW fileid 8 // Ice Cavern", f"#HW text {PROMPT_ID}"]
    for lang in LANGUAGES:
        lines.append(f"#HW language {lang}")
        lines.extend((f"[STRT=200,7][PCHC=4,0][IMME]{portuguese if lang == 'us' else english}", ""))
    return "\n".join(lines)


_MOVABLE = "    ifnot ( IsMovementEnabled ) {\n        return\n    }\n"

_PLAYER = """\
if ( General_FieldEntrance == 35 ) {
    set VAR_GlobInt16_0 = 350
    set VAR_GlobInt16_4 = 65378 // -158
    set VAR_GlobInt16_6 = 148
} else {
    set VAR_GlobInt16_0 = 608
    set VAR_GlobInt16_4 = 65349 // -187
    set VAR_GlobInt16_6 = 94
}
SetModel( 8, 61 ) // Vivi
CreateObject( VAR_GlobInt16_0, VAR_GlobInt16_4 )
TurnInstant( VAR_GlobInt16_6 )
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


def patch_field_356(source: str) -> str:
    """Usa o alçapão de Dali durante a incursão e preserva as entradas originais."""
    text, newline = _field(source, MILL_FIELD)

    init = _routine(text, "Main_Init")
    arrival = "    set General_LoadedGame = 0\n"
    road_arrival = _guard(f"( General_ScenarioCounter >= 12060 ) && ( {ROAD_ENTRANCES} )",
                          _set_flags(incursao=1, previa=0, teste=0))
    updated_init = _replace(init, arrival, arrival + road_arrival)
    stock_objects = re.search(r"(?ms)^    InitCode\( 1, 0 \).*?(?=^    if \( \( VARL_GenUInt16_297 & 1 \))", init)
    if stock_objects is None:
        raise ValueError("Campo 356: inicialização de atores e regiões alterada")
    replaced_objects = (
        f"    if ( {INCURSAO} ) {{\n"
        "        set VAR_GlobBool_144 = 0\n"
        "        set VAR_GlobBool_155 = 0\n"
        "        set VAR_GlobBool_156 = 0\n"
        "        InitObject( 16, 0 ) // Vivi\n"
        "        InitRegion( 8, 0 ) // Saída do moinho\n"
        "        InitRegion( 10, 0 ) // Alçapão\n"
        "    } else {\n"
        + indent(stock_objects.group(0), "    ")
        + "    }\n"
    )
    text = _replace(text, init, _replace(updated_init, stock_objects.group(0), replaced_objects))

    for name in ("Main_Loop", "Zidane_Loop"):
        anchor = f"Function {name}\n"
        text = _replace(text, anchor, anchor + _guard(INCURSAO, "return\n"))
    anchor = "Function Zidane_Init\n"
    text = _replace(text, anchor, anchor + _guard(INCURSAO, _PLAYER))

    hatch = _routine(text, "Region10_SpeakBTN")
    original_descent = _routine(text, "Dagger_15")
    travel = re.search(
        r"(?ms)^        set Field_MusicVolume = 0\n.*?"
        r"^        Field\( 404 \) // Dali/Entrance\n",
        original_descent,
    )
    if travel is None:
        raise ValueError("Campo 356: transição original para o porão 404 ausente")
    descend = _replace(dedent(travel.group(0)), "set VARL_GenBool_2103 = 0\n", "")
    descend = descend.replace("set General_FieldEntrance = 11\n", f"set {FLAG_PREVIA} = 0\nset General_FieldEntrance = 11\n")
    animation = _routine(text, "Region10_16").split("\n", 1)[1]
    animation = dedent(animation).split("\nreturn\n", 1)[0] + "\n"
    hatch_branch = "DisableMove(  )\nDisableMenu(  )\n" + animation + descend + "return\n"
    text = _replace(text, hatch, _replace(hatch, _MOVABLE, _MOVABLE + _guard(INCURSAO, hatch_branch)))

    exit_door = _routine(text, "Region8_Range")
    first_sound = "    RunSoundCode2( 38401, 65535, 48, 0 )"
    exit_start = exit_door.index(first_sound)
    exit_end = exit_door.index("    Field( 350 ) // Dali/Village Road\n") + len("    Field( 350 ) // Dali/Village Road\n")
    cave_return = dedent(exit_door[exit_start:exit_end])
    for old, new in (
        ("PreloadField( 5, 350 ) // Dali/Village Road", f"PreloadField( 5, {CAVE_FIELD} ) // Caverna de Gelo"),
        ("set VAR_GlobInt16_21 = 350", f"set VAR_GlobInt16_21 = {CAVE_FIELD}"),
        (
            "set General_FieldEntrance = 11\nField( 350 ) // Dali/Village Road\n",
            _set_flags(incursao=0, previa=0, teste=0)
            + f"set General_FieldEntrance = {CAVE_RETURN}\nField( {CAVE_FIELD} ) // Caverna de Gelo\n",
        ),
    ):
        cave_return = _replace(cave_return, old, new)
    text = _replace(text, exit_door, _replace(exit_door, _MOVABLE, _MOVABLE + _guard(TESTE, cave_return + "return\n")))
    return text.replace("\n", newline)
