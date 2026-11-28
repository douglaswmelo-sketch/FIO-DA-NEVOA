"""Abre a rota de Cid para a margem da Floresta Petrificada após Cleyra."""

import re
from textwrap import indent


SHIP = 2850
FOREST = 255
FOREST_ENTRANCE = 695
FLAG_CLEYRA = "VARL_GenBool_13041"
FLAG_FOREST_ROUTE = "VARL_GenBool_13042"
TEXT_ID = 294
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")


def patch_cid_floresta(source: str, destination: int = FOREST, entrance: int = FOREST_ENTRANCE) -> str:
    """Acrescenta a próxima parada depois do confronto com a Unidade Zero."""
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(SHIP)]:
        raise ValueError(f"Esperado um script do campo {SHIP}")
    newline = "\r\n" if "\r\n" in source else "\n"
    text = source.replace("\r\n", "\n")
    found = re.search(r"(?ms)^Function Sailor_SpeakBTN\n(.*?)(?=^#HW |\Z)", text)
    if found is None:
        raise ValueError("Faltou o diálogo de navegação do Cid")
    menu = "            EnableDialogChoices( 15, 3 )\n            WindowSync( 0, 16, 293 )\n"
    landing = re.search(r"(?ms)^            if \( GetDialogChoice == 2 \) \{\n(.*?)^            \}\n", found.group())
    if landing is None or found.group().count(menu) != 1:
        raise ValueError("Use a ponte de Cid já preparada para pousar em Cleyra")

    route = landing[1]
    for old, new in (
        ("PreloadField( 5, 1101 ) // Cleyra", f"PreloadField( 5, {destination} ) // Floresta Petrificada"),
        ("set VAR_GlobInt16_21 = 1101", f"set VAR_GlobInt16_21 = {destination}"),
        ("set General_FieldEntrance = 697", f"set {FLAG_FOREST_ROUTE} = 1\n                set General_FieldEntrance = {entrance}"),
        ("Field( 1101 ) // Cleyra", f"Field( {destination} ) // Floresta Petrificada"),
    ):
        if route.count(old) != 1:
            raise ValueError(f"Transição de Cleyra sem a âncora {old!r}")
        route = route.replace(old, new, 1)

    revised = (
        f"            if ( {FLAG_CLEYRA} != 0 ) {{\n"
        "                EnableDialogChoices( 31, 4 )\n"
        f"                WindowSync( 0, 16, {TEXT_ID} )\n"
        "                if ( GetDialogChoice == 3 ) {\n"
        + indent(route, "    ")
        + "                }\n"
        "            } else {\n"
        + indent(menu, "    ")
        + "            }\n"
    )
    cave = "            set General_FieldEntrance = 682\n            Field( 311 ) // Saída da Caverna de Gelo\n"
    if found.group().count(cave) != 1:
        raise ValueError("Faltou a rota de retorno à Caverna de Gelo")
    dialogue = found.group().replace(menu, revised, 1)
    dialogue = dialogue.replace(cave, f"            set {FLAG_FOREST_ROUTE} = 0\n" + cave, 1)
    return (text[: found.start()] + dialogue + text[found.end() :]).replace("\n", newline)


def text_edits() -> str:
    menus = (
        (
            "Cid\nGarnet avisou que a pedra avançou\nalém da mata. Onde querem pousar?",
            "Descer em Burmecia", "Voltar à Caverna", "Descer em Cleyra", "Descer na Floresta", "Ficar na nave",
        ),
        (
            "Cid\nGarnet says the stone has spread\npast the forest. Where to?",
            "Land in Burmecia", "Return to the cavern", "Land in Cleyra", "Land at the forest", "Stay on the airship",
        ),
    )
    lines = ["#HW filetype TEXT", "", "#HW fileid 186 // Hilda Garde III", f"#HW text {TEXT_ID}"]
    for language in LANGUAGES:
        title, *choices = menus[int(language != "us")]
        options = "\n".join(f"[MOVE=18,0]{choice}" for choice in choices)
        lines.extend((f"#HW language {language}", f"[STRT=232,9][PCHC=5,4][IMME]{title}\n[CHOO]{options}", ""))
    return "\n".join(lines)
