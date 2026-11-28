"""Gera o encontro de Carbuncle e a anotação de Dali para o Hades Workshop."""

import argparse
import re
from pathlib import Path
from textwrap import indent

import campo_405
import cais_2458
import hook_contraluz
import incursao_403


DALI = 405
TEXT_BLOCK = 50
COND = campo_405.CONDICAO_CONTRALUZ
PREVIEW = campo_405.CONDICAO_PREVIA
STORY = campo_405.CONDICAO_INCURSAO
FOUND = "VARL_GenBool_13027"
GLASS = "ConvertKeyItemId(1002)"
JOURNAL = "ConvertKeyItemId(1003)"
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")

LINES = {
    230: (
        "Vidro de Contraluz\nExamine o registro na sala de Dali.",
        "Angled Glass\nExamine the record in the Dali room.",
    ),
    231: (
        "[EIKO]\nVamos usar a lasca que o vidraceiro\ndo cais guardou pra gente.",
        "[EIKO]\nLet's use the piece the glazier\nsaved for us at the dock.",
    ),
    233: (
        "Glin\nRasparam duas linhas. Ainda dá\npra sentir a escrita com o dedo.",
        "Glin\nSomeone scraped out two lines.\nI can still feel the writing.",
    ),
    234: (
        "[EIKO]\nCarbuncle, empresta uma luzinha?\nVivi, gira o vidro devagar.",
        "[EIKO]\nCarbuncle, could we borrow a little\nlight? Vivi, turn the glass slowly.",
    ),
    235: (
        "Para onde vai o reflexo?\n[CHOO][MOVE=18,0]Fechar o registro\n"
        "[MOVE=18,0]Para o teto\n[MOVE=18,0]Rente ao papel\n[MOVE=18,0]Voltar à caverna",
        "Where should the light go?\n[CHOO][MOVE=18,0]Close the record\n"
        "[MOVE=18,0]Up at the ceiling\n[MOVE=18,0]Across the paper\n[MOVE=18,0]Return to the cavern",
    ),
    236: (
        "[EIKO]\nO teto devolveu luz demais.\nA página ficou toda branca.",
        "[EIKO]\nThe ceiling threw back too much\nlight. The page is all white.",
    ),
    237: (
        "Glin\nDo teto eu consegui ler uma coisa.\nEstá precisando de uma vassoura.",
        "Glin\nI did manage to read the ceiling.\nIt says it needs a broom.",
    ),
    238: (
        "[EIKO]\nAssim. A luz pega de lado, e cada\nsulco deixa uma sombra pequena.",
        "[EIKO]\nThere. The light skims the page.\nEach groove casts a tiny shadow.",
    ),
    239: (
        "Na entrega, perguntar o nome.\nQuem ainda estiver pensando\npode deixar em branco.",
        "On delivery, ask their name.\nAnyone still deciding may\nleave it blank.",
    ),
    240: (
        "Glin\nQuanto tempo dava pra pensar?",
        "Glin\nHow long did they have to decide?",
    ),
    241: (
        "[EIKO]\nA pessoa que escreveu\ndeixou a linha inteira.",
        "[EIKO]\nWhoever wrote it left\nthe whole line.",
    ),
    242: (
        "[VIVI]\nNa caverna, eu li o seu nome no\nchapéu. Você é que disse se queria.",
        "[VIVI]\nIn the cavern, I read your name\non your hat. You said if you wanted it.",
    ),
    243: (
        "Registro sem assinatura anotado\nno Caderno de Anotações.",
        "Unsigned Record added\nto the Notebook.",
    ),
    244: (
        "O registro de Dali\n[CHOO][MOVE=18,0]Fechar o registro\n"
        "[MOVE=18,0]Reler a anotação\n[MOVE=18,0]Voltar à caverna",
        "Dali record\n[CHOO][MOVE=18,0]Close the record\n"
        "[MOVE=18,0]Read the note again\n[MOVE=18,0]Return to the cavern",
    ),
    245: (
        "[EIKO]\nGuarda o vidro. Pode ter mais\ngente escrevendo nas margens.",
        "[EIKO]\nKeep the glass. There might be\nother notes in the margins.",
    ),
    246: (
        "Nesta prévia, Eiko pode experimentar\ncom uma lasca emprestada. O vidro\ndo grupo está com o vidraceiro do cais.",
        "In this preview, Eiko can use a\nborrowed shard. The group's glass\nis with the glazier at the dock.",
    ),
    247: (
        "Para onde vai o reflexo?\n[CHOO][MOVE=18,0]Fechar o registro\n"
        "[MOVE=18,0]Para o teto\n[MOVE=18,0]Rente ao papel",
        "Where should the light go?\n[CHOO][MOVE=18,0]Close the record\n"
        "[MOVE=18,0]Up at the ceiling\n[MOVE=18,0]Across the paper",
    ),
    248: (
        "A prévia revelou o registro.\nDurante a incursão, a página\nvai para o Caderno.",
        "The preview revealed the note.\nDuring the raid, the page goes\ninto the Notebook.",
    ),
    249: (
        "O registro de Dali\n[CHOO][MOVE=18,0]Fechar o registro\n[MOVE=18,0]Reler a anotação",
        "Dali record\n[CHOO][MOVE=18,0]Close the record\n[MOVE=18,0]Read the note again",
    ),
    250: (
        "[EIKO]\nA rasura deixou sulcos no papel.\nCom o vidro do cais, talvez a luz\nde Carbuncle revele o que havia aqui.",
        "[EIKO]\nThe erased words left grooves.\nWith the glass from the dock,\nCarbuncle might bring them out.",
    ),
}
CHOICES = {235: 4, 244: 3, 247: 3, 249: 2}


def read_section(file: Path, number: int) -> str:
    text = file.read_text(encoding="utf-8-sig")
    pattern = rf"^#HW fileid {number}\b[^\n]*\n.*?(?=^#HW fileid |\Z)"
    matches = re.findall(pattern, text, re.MULTILINE | re.DOTALL)
    if len(matches) != 1:
        raise ValueError(f"{file}: esperado um único bloco {number}")
    return matches[0].rstrip() + "\n"


def replace_once(text: str, anchor: str, replacement: str) -> str:
    if text.count(anchor) != 1:
        raise ValueError(f"Campo 405: âncora alterada: {anchor!r}")
    return text.replace(anchor, replacement, 1)


def box(index: int) -> str:
    command = f"WindowSync( 0, 16, {index} )\n"
    if index in CHOICES:
        return f"EnableDialogChoices( {(1 << CHOICES[index]) - 1}, 0 )\n" + command
    return command


def gleam(rgb: tuple[int, int, int]) -> str:
    red, green, blue = rgb
    return (
        f"FadeFilter( 4, 10, 255, {red}, {green}, {blue} )\n"
        "Wait( 11 )\n"
        "FadeFilter( 4, 14, 255, 0, 0, 0 )\n"
        "Wait( 15 )\n"
    )


def return_to_cave(source: str) -> str:
    # Mantém a saída nativa da sala, inclusive a parada do som da máquina.
    transition = re.search(
        r"(?ms)^Function Region2_Range\n.*?(^    RunSoundCode2\( 38401, 65535, 48, 0 \)[^\n]*\n.*?)"
        r"(?=^    return\n\n)",
        source,
    )
    if not transition:
        raise ValueError("Campo 405: transição de saída original ausente")
    transfer = transition.group(1)
    for before, after in (
        ("PreloadField( 5, 403 ) // Dali/Production Area", "PreloadField( 5, 311 ) // Ice Cavern/Exit"),
        ("set VAR_GlobInt16_21 = 403", "set VAR_GlobInt16_21 = 311"),
        (
            "set General_FieldEntrance = 40",
            f"set {campo_405.MARCADOR_PREVIA} = 0\n    set General_FieldEntrance = 682",
        ),
        ("Field( 403 ) // Dali/Production Area", "Field( 311 ) // Ice Cavern/Exit"),
    ):
        transfer = replace_once(transfer, before, after)
    return "\n".join(line[4:] for line in transfer.splitlines()) + "\nreturn\n"


def patch_dali(stock: str) -> str:
    if not stock.startswith("#HW fileid 405"):
        raise ValueError("Use o export original do campo 405")
    transfer = return_to_cave(stock)
    source = campo_405.patch_field_405(stock)

    def guarded(anchor: str, body: str, condition: str = COND) -> None:
        nonlocal source
        source = replace_once(
            source, anchor,
            anchor + f"    if ( {condition} ) {{\n" + indent(body, "        ") + "    }\n",
        )

    def menu(preview: int, story: int) -> str:
        return (
            f"if ( {PREVIEW} ) {{\n" + indent(box(preview), "    ")
            + "} else {\n" + indent(box(story), "    ") + "}\n"
        )

    guarded(
        "Function Main_Loop\n",
        "Wait( 12 )\nDisableMove(  )\nDisableMenu(  )\n"
        + box(230) + "EnableMenu(  )\nEnableMove(  )\nreturn\n",
        PREVIEW,
    )
    guarded("Function Main_Loop\n", "return\n", STORY)
    guarded(
        "Function Region2_Range\n",
        "if ( !IsMovementEnabled ) {\n    return\n}\n" + transfer,
        PREVIEW,
    )

    save_entry = (
        f"if ( GetItemCount({JOURNAL}) == 0 ) {{\n"
        f"    AddItem( {JOURNAL}, 1 )\n"
        "}\n"
        f"set {FOUND} = 1\n"
        + box(243) + box(245)
    )
    success = (
        "MoveCamera( 240, 152, 18, 8 )\nWait( 18 )\n"
        + gleam((27, 49, 52))
        + "".join(box(index) for index in range(238, 243))
        + f"if ( ( {STORY} ) && ( GetItemCount({GLASS}) != 0 ) ) {{\n"
        + indent(save_entry, "    ")
        + "} else {\n" + indent(box(248), "    ") + "}\n"
        + "MoveCamera( 240, 160, 18, 8 )\nWait( 18 )\n"
    )
    attempt = (
        f"if ( GetItemCount({GLASS}) == 0 ) {{\n"
        f"    if ( {STORY} ) {{\n"
        + indent(box(250) + "EnableMenu(  )\nEnableMove(  )\nreturn\n", "        ")
        + "    }\n" + indent(box(246), "    ")
        + "} else {\n" + indent(box(231), "    ") + "}\n"
        + box(233) + box(234) + menu(235, 247)
        + "while ( GetDialogChoice == 1 ) {\n"
        + indent(
            "MoveCamera( 240, 132, 18, 8 )\nWait( 18 )\n"
            + gleam((44, 45, 47))
            + "MoveCamera( 240, 160, 18, 8 )\nWait( 18 )\n"
            + box(236) + box(237) + menu(235, 247), "    ",
        )
        + "}\n"
        f"if ( ( {PREVIEW} ) && ( GetDialogChoice == 3 ) ) {{\n"
        + indent(transfer, "    ") + "}\n"
        "if ( GetDialogChoice == 2 ) {\n" + indent(success, "    ") + "}\n"
    )
    review = (
        menu(244, 249)
        + f"if ( ( {PREVIEW} ) && ( GetDialogChoice == 2 ) ) {{\n"
        + indent(transfer, "    ") + "}\n"
        "if ( GetDialogChoice == 1 ) {\n" + indent(box(239), "    ") + "}\n"
    )
    guarded(
        "Function Region3_SpeakBTN\n",
        "if ( !IsMovementEnabled ) {\n    return\n}\n"
        "DisableMove(  )\nDisableMenu(  )\n"
        f"if ( {FOUND} == 0 ) {{\n" + indent(attempt, "    ") + "} else {\n"
        + indent(review, "    ") + "}\nEnableMenu(  )\nEnableMove(  )\nreturn\n",
    )
    return source


def dali_text(base: str) -> str:
    taken = set(map(int, re.findall(r"(?m)^#HW (?:text|universal) (\d+)\b", base)))
    if taken.intersection(LINES):
        raise ValueError(f"Bloco 50: IDs ocupados: {sorted(taken.intersection(LINES))}")
    lines = ["#HW fileid 50 // Dali underground"]
    for index, words in LINES.items():
        lines.append(f"#HW text {index}")
        for lang in LANGUAGES:
            text = words[0 if lang == "us" else 1]
            visible = re.sub(r"\[(?:CHOO|MOVE=18,0)\]", "", text).splitlines()
            width = min(250, max(140, max(map(len, visible)) * 6 + 21))
            layout = (f"[MPOS=28,88][PCHC={CHOICES[index]},0][IMME]"
                      if index in CHOICES else "[MPOS=35,126][FLIM]")
            lines += [f"#HW language {lang}", f"[STRT={width},{len(visible)}]{layout}{text}", ""]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--caverna", type=Path, required=True)
    parser.add_argument("--dali-scripts", type=Path, required=True)
    parser.add_argument("--dali-textos", type=Path, required=True)
    parser.add_argument("--producao", type=Path, required=True)
    parser.add_argument("--cais-scripts", type=Path, required=True)
    parser.add_argument("--cais-textos", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    cave = hook_contraluz.patch_field(read_section(args.caverna, 311), dali_field=DALI)
    room = patch_dali(read_section(args.dali_scripts, DALI))
    production = incursao_403.patch_field_403(read_section(args.producao, 403))
    dock = cais_2458.patch_field_2458(read_section(args.cais_scripts, 2458))
    dialogs = hook_contraluz.text_patch().rstrip() + "\n\n"
    dialogs += dali_text(read_section(args.dali_textos, TEXT_BLOCK)).rstrip() + "\n\n"
    dock_text = cais_2458.text_patch(read_section(args.cais_textos, 946))
    dialogs += dock_text.removeprefix("#HW filetype TEXT\n").lstrip()
    args.out.mkdir(parents=True, exist_ok=True)
    for number, field in ((311, cave), (403, production), (405, room), (2458, dock)):
        (args.out / f"contraluz_campo_{number}.txt").write_text(
            "#HW filetype FIELDSCRIPT\n\n" + field.strip() + "\n", encoding="utf-8"
        )
    (args.out / "contraluz_textos.txt").write_text(dialogs, encoding="utf-8")


if __name__ == "__main__":
    main()
