"""Liga o registro de Carbuncle ao primeiro resgate da campanha de Dali."""

import re
from textwrap import dedent, indent


FIELD, BANK = 405, 50
RESCUE, RESCUE_ENTRANCE = 402, 734
WORKSHOP_ENTRANCE, BACK_FROM_RESCUE = 39, 735
SOLVED = "VARL_GenBool_13065"
FOUND = "VARL_GenBool_13027"
GLASS, JOURNAL = "ConvertKeyItemId(1002)", "ConvertKeyItemId(1003)"
DIRECT = "( General_ScenarioCounter >= 12060 ) && ( General_FieldEntrance == 683 )"
PREVIEW = ("( General_ScenarioCounter >= 12060 ) && ( VARL_GenBool_13029 != 0 )"
           f" && ( General_FieldEntrance == {WORKSHOP_ENTRANCE} )")
DISPLAY_ACTORS = f"( {DIRECT} ) || ( {PREVIEW} )"
STORY = (
    "( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13063 != 0 )"
    " && ( VARL_GenBool_13064 != 0 ) && ( VARL_GenBool_13029 != 0 )"
    " && ( VARL_GenBool_13030 == 0 ) && ( VARL_GenBool_13031 == 0 )"
)
CAMPAIGN = (
    f"( {STORY} ) && ( ( General_FieldEntrance == {WORKSHOP_ENTRANCE} )"
    f" || ( General_FieldEntrance == {BACK_FROM_RESCUE} ) )"
)
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")


def _emphasis(words: str) -> str:
    return f"[C8B040][HSHD]{words}[C8C8C8][HSHD]"


LINES = {
    271: ("Mikoto\nO registro ainda tem o desenho\ndas máquinas. A tinta mal aparece.",
          "Mikoto\nThe machines are drawn here.\nThe ink is barely visible."),
    272: ("[EIKO]\nCarbuncle, uma luzinha aqui?\nQuero ver para onde vai o traço.",
          "[EIKO]\nCarbuncle, a little light here?\nI want to see where this line goes."),
    273: (f"Mikoto\nÉ um desvio para as {_emphasis('cápsulas')}.\nA passagem fica atrás dos dutos.",
          f"Mikoto\nA branch leads to the {_emphasis('capsules')}.\nThe passage is behind the pipes."),
    274: (f"[EIKO]\nAs cápsulas recebem ar do {_emphasis('núcleo')}.\nAbrir à força corta o fluxo.",
          f"[EIKO]\nThe {_emphasis('core')} sends air to the capsules.\nForcing them open cuts it off."),
    275: ("[VIVI]\nVamos achar os pequenos primeiro.\nEles precisam saber que chegamos.",
          "[VIVI]\nLet's find the little ones first.\nThey need to know we're here."),
}

MENUS = {
    276: (("Descer às cápsulas", "Reler o traçado", "Fechar o registro"),
          ("Go down to the capsules", "Read the diagram again", "Close the record")),
    277: (("Descer às cápsulas", "Examinar a margem com o vidro", "Reler o traçado", "Fechar o registro"),
          ("Go down to the capsules", "Check the margin with the glass", "Read the diagram again", "Close the record")),
    278: (("Descer às cápsulas", "Reler a anotação da margem", "Reler o traçado", "Fechar o registro"),
          ("Go down to the capsules", "Read the note in the margin", "Read the diagram again", "Close the record")),
}


def _replace(source: str, anchor: str, new: str, count: int = 1) -> str:
    if source.count(anchor) != count:
        raise ValueError(f"Campo {FIELD}: âncora inesperada {anchor.splitlines()[0]!r}")
    return source.replace(anchor, new, count)


def _routine(source: str, name: str) -> str:
    match = re.findall(rf"(?ms)^Function {name}\n.*?(?=^#HW |\Z)", source)
    if len(match) != 1:
        raise ValueError(f"Campo {FIELD}: esperada uma única rotina {name}")
    return match[0]


def _guard(condition: str, body: str, otherwise: str = "") -> str:
    result = f"if ( {condition} ) {{\n" + indent(body, "    ")
    if otherwise:
        result += "} else {\n" + indent(otherwise, "    ")
    return result + "}\n"


def _box(*rows: int) -> str:
    return "".join(f"WindowSync( 0, 16, {row} )\n" for row in rows)


def _menu(row: int) -> str:
    n = len(MENUS[row][0])
    return f"EnableDialogChoices( {(1 << n) - 1}, {n - 1} )\n" + _box(row)


def _camera(y: int) -> str:
    return f"MoveCamera( 240, {y}, 18, 8 )\nWait( 18 )\n"


def _gleam(rgb: tuple[int, int, int]) -> str:
    red, green, blue = rgb
    return (
        f"FadeFilter( 4, 10, 255, {red}, {green}, {blue} )\n"
        "Wait( 11 )\nFadeFilter( 4, 14, 255, 0, 0, 0 )\nWait( 15 )\n"
    )


def _route_to_capsules(source: str) -> str:
    exit_routine = _routine(source, "Region2_Range")
    native_start = exit_routine.rfind("    RunSoundCode2( 38401, 65535, 48, 0 )")
    if native_start < 0:
        raise ValueError("Campo 405: saída nativa do maquinário não encontrada")
    native = dedent(exit_routine[native_start:]).strip() + "\n"
    for old, new in (
        ("PreloadField( 5, 403 ) // Dali/Production Area", f"PreloadField( 5, {RESCUE} )"),
        ("set VAR_GlobInt16_21 = 403", f"set VAR_GlobInt16_21 = {RESCUE}"),
        ("set General_FieldEntrance = 40", f"set General_FieldEntrance = {RESCUE_ENTRANCE}"),
        ("Field( 403 ) // Dali/Production Area", f"Field( {RESCUE} )"),
    ):
        native = _replace(native, old, new)
    return native


def _margin() -> str:
    question = "EnableDialogChoices( 7, 0 )\n" + _box(247)
    wrong = _camera(132) + _gleam((44, 45, 47)) + _camera(160) + _box(236, 237) + question
    success = (
        _camera(152) + _gleam((27, 49, 52)) + _box(238, 239, 240, 241, 242)
        + _guard(f"GetItemCount({JOURNAL}) == 0", f"AddItem( {JOURNAL}, 1 )\n")
        + f"set {FOUND} = 1\n" + _box(243, 245) + _camera(160)
    )
    return (
        _box(231, 233, 234) + question
        + "while ( GetDialogChoice == 1 ) {\n" + indent(wrong, "    ") + "}\n"
        + _guard("GetDialogChoice == 2", success)
    )


def _read_workshop(source: str) -> str:
    has_glass = f"GetItemCount({GLASS}) != 0"
    found = f"{FOUND} != 0"
    diagram = _box(273, 274)
    reading = (
        _box(271, 272)
        + "RunScriptAsync( 4, 8, 40 ) // Eiko\n"
        + _camera(152) + _gleam((24, 66, 57)) + diagram + _box(275) + _camera(160)
        + f"set {SOLVED} = 1\n"
    )
    second_choice = _guard(found, _box(239), _guard(has_glass, _margin(), diagram))
    third_choice = _guard(f"( GetDialogChoice == 2 ) && ( ( {found} ) || ( {has_glass} ) )", diagram)
    return (
        "ifnot ( IsMovementEnabled ) {\n    return\n}\nDisableMove(  )\nDisableMenu(  )\n"
        + _guard(f"{SOLVED} == 0", reading)
        + _guard(found, _menu(278), _guard(has_glass, _menu(277), _menu(276)))
        + _guard(f"( GetDialogChoice == 0 ) && ( {SOLVED} != 0 )", _route_to_capsules(source))
        + _guard("GetDialogChoice == 1", second_choice, third_choice)
        + "EnableMenu(  )\nEnableMove(  )\nreturn\n"
    )


def patch_workshop_campaign(source: str) -> str:
    """Aplica só a rota após o ataque sobre o campo ativo da incursão anterior."""
    text = source.lstrip("\ufeff").replace("\r\n", "\n")
    if re.findall(r"(?m)^#HW fileid (\d+)\b", text) != [str(FIELD)]:
        raise ValueError("Informe apenas o campo 405 da incursão anterior")

    for name, occurrences in (("Main_Init", 2), ("Main_Reinit", 2), ("Zidane_Init", 1),
                               ("Vivi_Init", 1), ("Dagger_Init", 1)):
        routine = _routine(text, name)
        revised = _replace(routine, DISPLAY_ACTORS, f"( {DISPLAY_ACTORS} ) || ( {CAMPAIGN} )", occurrences)
        if name.startswith("Main_"):
            clause = f"        if ( {DIRECT} ) {{\n"
            revised = _replace(revised, clause, f"        if ( ( {DIRECT} ) || ( {CAMPAIGN} ) ) {{\n")
        if name == "Main_Init":
            original = (
                "    if ( General_LoadedGame == 1 ) {\n"
                "        if ( ( General_ScenarioCounter >= 12060 ) && ( VARL_GenBool_13030 != 0 ) ) {\n"
            )
            campaign_reload = (
                f"    if ( ( General_LoadedGame == 1 ) && ( {STORY} ) ) {{\n"
                f"        set General_FieldEntrance = {WORKSHOP_ENTRANCE}\n"
                "        set General_LoadedGame = 0\n"
                "    }\n"
            )
            revised = _replace(revised, original, campaign_reload + original)
        text = _replace(text, routine, revised)

    marker = "Function Region3_SpeakBTN\n"
    text = _replace(text, marker, marker + indent(_guard(CAMPAIGN, _read_workshop(text)), "    "))
    eiko_action = (
        "#HW newfunction 40\nFunction Vivi_40\n"
        "    RunAnimation( 3792 ) // Eiko - Look_Up_1\n"
        "    Wait( 20 )\n"
        "    SetStandAnimation( 7503 )\n"
        "    return\n\n\n"
    )
    return _replace(text, "#HW newentry PC2\n", eiko_action + "#HW newentry PC2\n")


def workshop_text() -> str:
    """Acrescenta textos da história ao banco 50, sem substituir os da prévia."""
    out = ["#HW filetype TEXT", "", f"#HW fileid {BANK}"]
    for row, (portuguese, english) in LINES.items():
        out.append(f"#HW text {row}")
        for locale in LANGUAGES:
            detail = portuguese if locale == "us" else english
            out.extend((f"#HW language {locale}", f"[STRT=246,3][MPOS=34,126][FLIM]{detail}", ""))
    for row, choices in MENUS.items():
        out.append(f"#HW text {row}")
        for locale in LANGUAGES:
            labels = choices[0 if locale == "us" else 1]
            title = "Registro da oficina" if locale == "us" else "Workshop record"
            lines = "\n".join(f"[MOVE=18,0]{label}" for label in labels)
            mode = f"[STRT=250,{len(labels) + 1}][MPOS=28,88][PCHC={len(labels)},{len(labels) - 1}][IMME]"
            out.extend((f"#HW language {locale}", f"{mode}{title}\n[CHOO]{lines}", ""))
    return "\n".join(out)
