"""Libera o pouso em Cleyra na ponte da nave de Cid depois de Burmecia."""

import re
from textwrap import indent


SHIP = 2850
CLEYRA = 1101
CLEYRA_ENTRANCE = 697
FLAG_CHUVA = "VARL_GenBool_13040"
TEXT_ID = 293
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")


def patch_cid_cleyra(source: str, destination: int = CLEYRA, entrance: int = CLEYRA_ENTRANCE) -> str:
    """Conserva os dois destinos existentes e abre a viagem a Cleyra com a chuva."""
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(SHIP)]:
        raise ValueError(f"Esperado um script do campo {SHIP}")
    newline = "\r\n" if "\r\n" in source else "\n"
    text = source.replace("\r\n", "\n")
    found = re.search(r"(?ms)^Function Sailor_SpeakBTN\n(.*?)(?=^#HW |\Z)", text)
    if found is None:
        raise ValueError("Faltou o diálogo de navegação do Cid")
    old_menu = "        EnableDialogChoices( 7, 2 )\n        WindowSync( 0, 16, 292 )\n"
    landing = re.search(
        r"(?ms)^        if \( GetDialogChoice == 0 \) \{\n(.*?)^        \}\n", found.group()
    )
    if landing is None or found.group().count(old_menu) != 1:
        raise ValueError("Use a ponte de Cid já preparada para a viagem a Burmecia")

    trip = landing[1]
    for old, new in (
        ("PreloadField( 5, 750 ) // Burmecia/Portão", f"PreloadField( 5, {destination} ) // Cleyra"),
        ("set VAR_GlobInt16_21 = 750", f"set VAR_GlobInt16_21 = {destination}"),
        ("set General_FieldEntrance = 692", f"set General_FieldEntrance = {entrance}"),
        ("Field( 750 ) // Burmecia/Portão", f"Field( {destination} ) // Cleyra"),
    ):
        if trip.count(old) != 1:
            raise ValueError(f"Transição de Burmecia sem a âncora {old!r}")
        trip = trip.replace(old, new, 1)

    revised_menu = (
        f"        if ( {FLAG_CHUVA} != 0 ) {{\n"
        "            EnableDialogChoices( 15, 3 )\n"
        f"            WindowSync( 0, 16, {TEXT_ID} )\n"
        "            if ( GetDialogChoice == 2 ) {\n"
        + indent(trip, "    ")
        + "            }\n"
        "        } else {\n"
        + indent(old_menu, "    ")
        + "        }\n"
    )
    dialogue = found.group().replace(old_menu, revised_menu, 1)
    return (text[: found.start()] + dialogue + text[found.end() :]).replace("\n", newline)


def text_edits() -> str:
    menus = (
        (
            "Cid\nO sinal de Cleyra acendeu no cristal.\nOnde querem que eu pouse?",
            "Descer em Burmecia", "Voltar à Caverna", "Descer em Cleyra", "Ficar na nave",
        ),
        (
            "Cid\nCleyra lit up in the crystal.\nWhere should we set down?",
            "Land in Burmecia", "Return to the cavern", "Land in Cleyra", "Stay on the airship",
        ),
    )
    lines = ["#HW filetype TEXT", "", "#HW fileid 186 // Hilda Garde III", f"#HW text {TEXT_ID}"]
    for language in LANGUAGES:
        title, *choices = menus[int(language != "us")]
        options = "\n".join(f"[MOVE=18,0]{choice}" for choice in choices)
        lines.extend((f"#HW language {language}", f"[STRT=226,8][PCHC=4,3][IMME]{title}\n[CHOO]{options}", ""))
    return "\n".join(lines)
