"""Acrescenta as paradas de Conde Petie e Iifa à ponte de Cid."""

import re
from textwrap import dedent, indent


SHIP = 2850
CONDE = 1500
CONDE_ENTRANCE = 699
IIFA = 1650
IIFA_ENTRANCE = 706
READY = "( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13043 != 0 )"
COLLAPSED = "VARL_GenBool_13044 != 0"
UNCONSCIOUS = f"( {READY} ) && ( {COLLAPSED} ) && ( VARL_GenBool_13045 == 0 )"
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")


def _routine(text: str, name: str) -> str:
    found = re.findall(rf"(?ms)^Function {name}\n.*?(?=^#HW |\Z)", text)
    if len(found) != 1:
        raise ValueError(f"Faltou a função {name} da nave")
    return found[0]


def _replace(text: str, old: str, new: str) -> str:
    if text.count(old) != 1:
        raise ValueError(f"Trecho da nave não reconhecido: {old.splitlines()[0]}")
    return text.replace(old, new, 1)


def _branch(condition: str, body: str, otherwise: str = "") -> str:
    result = f"if ( {condition} ) {{\n" + indent(body, "    ")
    if otherwise:
        result += "} else {\n" + indent(otherwise, "    ")
    return result + "}\n"


def _navigation(choice: int, route: str) -> str:
    return _branch(f"GetDialogChoice == {choice}", route)


def _landing(template: str, field: int, entrance: int, name: str) -> str:
    for old, new in (
        ("PreloadField( 5, 1101 ) // Cleyra", f"PreloadField( 5, {field} ) // {name}"),
        ("set VAR_GlobInt16_21 = 1101", f"set VAR_GlobInt16_21 = {field}"),
        ("set General_FieldEntrance = 697", f"set General_FieldEntrance = {entrance}"),
        ("Field( 1101 ) // Cleyra", f"Field( {field} ) // {name}"),
    ):
        template = _replace(template, old, new)
    return template


def _menu(text_id: int, options: int) -> str:
    return f"EnableDialogChoices( {(1 << options) - 1}, {options - 1} )\nWindowSync( 0, 16, {text_id} )\n"


def _patch_trips(text: str, conde_field: int, conde_entrance: int, iifa_field: int, iifa_entrance: int) -> str:
    talk = _routine(text, "Sailor_SpeakBTN")
    cleyra = re.search(r"(?ms)^            if \( GetDialogChoice == 2 \) \{\n(.*?)^            \}\n", talk)
    if cleyra is None:
        raise ValueError("Faltou a rota anterior para Cleyra")
    route = dedent(cleyra[1])
    conde = _landing(route, conde_field, conde_entrance, "Conde Petie")
    iifa = _landing(route, iifa_field, iifa_entrance, "Árvore Iifa")
    stay = "EnableMenu(  )\nEnableMove(  )\nreturn\n"

    urgent = _menu(296, 3) + _navigation(0, iifa) + _navigation(1, conde) + stay
    recovered = _menu(297, 4) + _navigation(0, iifa) + _navigation(1, conde)
    recovered += _branch("GetDialogChoice != 2", stay)
    after_root = _menu(295, 3) + _navigation(0, conde) + _branch("GetDialogChoice != 1", stay)
    regular = _branch(COLLAPSED, recovered, after_root)
    navigation = indent(_branch(UNCONSCIOUS, urgent) + _branch(READY, regular), "        ")
    anchor = "        if ( VARL_GenBool_13040 != 0 ) {\n"
    return _replace(text, talk, _replace(talk, anchor, navigation + anchor))


def _patch_passengers(text: str) -> str:
    init = _routine(text, "Main_Init")
    party = "            InitObject( 7, 0 ) // Quina\n"
    new_party = (
        f"            ifnot ( {UNCONSCIOUS} ) {{\n"
        "                InitObject( 7, 0 ) // Quina\n"
        "            }\n"
    )
    text = _replace(text, init, _replace(init, party, new_party))

    actor = _routine(text, "Dagger_Init")
    appearance = re.search(r"(?ms)^        SetModel\( 273, 92 \)\n.*?^        SetPathing\( 1 \)\n", actor)
    if appearance is None:
        raise ValueError("Faltou a configuração de Quina no elenco da ponte")
    avatar = dedent(appearance[0])
    for old, new in (
        ("CreateObject( -695, -550 )", "CreateObject( -525, -518 )"),
        ("TurnInstant( 36 )", "TurnInstant( 185 )"),
        ("SetObjectLogicalSize( 20, 0, 0 )", "SetObjectLogicalSize( 20, 30, 44 )"),
        ("SetObjectFlags( 9 )", "SetObjectFlags( 7 )"),
    ):
        avatar = _replace(avatar, old, new)
    avatar += "SetHeadFocusMask( 92, 5 )\nDefinePlayerCharacter(  )\nset VAR_GlobBool_158 = 1\nreturn\n"
    player = _routine(text, "Zidane_Init")
    anchor = "        SetModel( 8, 61 )\n"
    player_with_quina = _replace(player, anchor, indent(_branch(UNCONSCIOUS, avatar), "        ") + anchor)
    return _replace(text, player, player_with_quina)


def patch_cid_conde_iifa(
    source: str,
    conde_field: int = CONDE,
    conde_entrance: int = CONDE_ENTRANCE,
    iifa_field: int = IIFA,
    iifa_entrance: int = IIFA_ENTRANCE,
) -> str:
    """Preserva a nave e os destinos anteriores quando Vivi pode viajar por conta própria."""
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(SHIP)]:
        raise ValueError(f"Esperado um script do campo {SHIP}")
    newline = "\r\n" if "\r\n" in source else "\n"
    text = source.replace("\r\n", "\n")
    text = _patch_trips(text, conde_field, conde_entrance, iifa_field, iifa_entrance)
    return _patch_passengers(text).replace("\n", newline)


DESTINATIONS = {
    295: (
        "Cid\nA fonte de Conde Petie escureceu.\nOs anões pediram ajuda.",
        "Cid\nThe spring at Conde Petie went dark.\nThe dwarves asked for help.",
        ("Descer em Conde Petie", "Ver destinos anteriores", "Ficar na nave"),
        ("Land at Conde Petie", "See earlier destinations", "Stay on the airship"),
    ),
    296: (
        "Cid\nVivi está na cabine. Já tracei\na rota para as raízes de Iifa.",
        "Cid\nVivi is in the cabin. I've set\na course for the roots of Iifa.",
        ("Descer em Iifa", "Voltar a Conde Petie", "Ficar na nave"),
        ("Land at Iifa", "Return to Conde Petie", "Stay on the airship"),
    ),
    297: (
        "Cid\nVivi acordou.\nPara onde seguimos?",
        "Cid\nVivi's awake.\nWhere to next?",
        ("Descer em Iifa", "Descer em Conde Petie", "Ver destinos anteriores", "Ficar na nave"),
        ("Land at Iifa", "Land at Conde Petie", "See earlier destinations", "Stay on the airship"),
    ),
}


def text_edits() -> str:
    out = ["#HW filetype TEXT", "", "#HW fileid 186 // Hilda Garde III"]
    for number, (pt, en, pt_choices, en_choices) in DESTINATIONS.items():
        out.append(f"#HW text {number}")
        for language in LANGUAGES:
            title, choices = (pt, pt_choices) if language == "us" else (en, en_choices)
            options = "\n".join(f"[MOVE=18,0]{choice}" for choice in choices)
            n = len(choices)
            out.extend((f"#HW language {language}", f"[STRT=226,8][PCHC={n},{n - 1}][IMME]{title}\n[CHOO]{options}", ""))
    return "\n".join(out)
