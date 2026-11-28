"""Gera os eventos e textos de Até a Pedra para o Hades Workshop."""

import argparse
import re
from pathlib import Path
from textwrap import dedent, indent

import campo_255
import hook_caverna
import passarela
import rotas
import travessia_passarela


ROUTES = 270
STARTED = "VARL_GenBool_13024"
STONE = "VARL_GenBool_13025"
DONE = "VARL_GenBool_13026"
ROPE = "ConvertKeyItemId(1000)"
BELL = "ConvertRegularItemId(1001)"
COND = campo_255.CONDICAO_MARGEM

TEXT = {
    260: ("Até a Pedra\nFloresta restaurada. Examine o rio\npara ajudar no resgate das mudas.",
          "As Far as the Stone\nRestored Forest. Examine the river\nto help rescue the seedlings."),
    261: ("O rio está subindo.\n[CHOO][MOVE=18,0]Agora não\n[MOVE=18,0]Ajudar no resgate\n[MOVE=18,0]Voltar à caverna",
          "The river is rising.\n[CHOO][MOVE=18,0]Not now\n[MOVE=18,0]Help with the rescue\n[MOVE=18,0]Return to the cavern"),
    262: ("Tratadora\nA água levou a passarela. As primeiras\nmudas ficaram do outro lado.",
          "Chocobo keeper\nThe water took the footbridge. Our\nfirst seedlings are on the far bank."),
    263: ("Tratadora\nUm nó fica neste lado. Dois vão\naté o mourão. É só sentir na mão.",
          "Chocobo keeper\nOne knot stays here. Two go to the\npost. You can tell them by touch."),
    264: ("Eiko toca a Flauta das Raízes. A raiz\npara de balançar até a primeira pedra.",
          "Eiko plays the Root Flute. The root\nsteadies as far as the first stone."),
    265: ("[EIKO]\nYgg, você consegue segurar\naté o outro lado?",
          "[EIKO]\nYgg, can you hold it\nall the way across?"),
    266: ("Ygg\nAté a pedra. Mais longe, eu\narranco as mudas da margem.",
          "Ygg\nAs far as the stone. Any farther\nand I'll pull up the seedlings."),
    267: ("Glin\nEu consigo até a pedra. Depois eu vejo.",
          "Glin\nI can make it to the stone.\nI'll see after that."),
    268: ("Como combinar a travessia?\n[CHOO][MOVE=18,0]Decidir depois\n[MOVE=18,0]Ir juntos até a pedra\n[MOVE=18,0]Glin guia da margem",
          "How should we cross?\n[CHOO][MOVE=18,0]Decide later\n[MOVE=18,0]Go to the stone together\n[MOVE=18,0]Glin guides from the bank"),
    269: ("Recebeu Corda de Dois Nós.",
          "Received the Two-Knot Rope."),
    285: ("Quina puxa os cestos uns após os\noutros. As oito mudas estão a salvo.",
          "Quina pulls the baskets in one by\none. All eight seedlings are safe."),
    286: ("[QUIN]\nResgatamos oito. Qual dá almoço?",
          "[QUIN]\nSaved eight. Which one is lunch?"),
    287: ("Tratadora\nTodas, se esperar crescer.",
          "Chocobo keeper\nAll of them, if you let them grow."),
    288: ("[QUIN]\nQuina já esperou oito cestos. Conta?",
          "[QUIN]\nQuina waited eight baskets. Count?"),
    289: ("Ygg\nPodem tirar a corda agora?\nEstá fazendo cócegas.",
          "Ygg\nCan you take the rope off now?\nThat tickles."),
    290: ("A tratadora guarda a corda para a\npassarela e entrega um Guizo de Barro.",
          "The keeper keeps the rope for the\nfootbridge and gives you a Clay Bell."),
    291: ("A tratadora amarrou a corda à nova\npassarela. As mudas já criaram raiz.",
          "The keeper tied the rope to the new\nfootbridge. The seedlings took root."),
    292: ("Na margem do rio\n[CHOO][MOVE=18,0]Agora não\n[MOVE=18,0]Ouvir Ygg\n[MOVE=18,0]Cruzar pela passarela\n[MOVE=18,0]Mais opções",
          "At the riverbank\n[CHOO][MOVE=18,0]Not now\n[MOVE=18,0]Listen to Ygg\n[MOVE=18,0]Cross the footbridge\n[MOVE=18,0]More options"),
    293: ("[CHOO][MOVE=18,0]Ficar no rio\n[MOVE=18,0]Testar outra rota\n[MOVE=18,0]Voltar à caverna",
          "[CHOO][MOVE=18,0]Stay at the river\n[MOVE=18,0]Try the rescue again\n[MOVE=18,0]Return to the cavern"),
    294: ("Ygg\nOuvi esse guizo quando os primeiros\nchocobos voltaram para o pasto.",
          "Ygg\nI heard that bell when the first\nchocobos came back to the pasture."),
    295: ("Os cestos voltam em segurança.\nA tratadora recolhe a corda.",
          "The baskets make it back safely.\nThe keeper takes the rope."),
    296: ("Voltar à Caverna de Gelo?\n[CHOO][MOVE=18,0]Ficar no rio\n[MOVE=18,0]Voltar à caverna",
          "Return to the Ice Cavern?\n[CHOO][MOVE=18,0]Stay at the river\n[MOVE=18,0]Return to the cavern"),
    297: ("O cabo firme leva Vivi até o outro\nlado. Ali, as mudas já estão brotando.",
          "The taut rope leads Vivi to the far\nbank. The seedlings are sprouting."),
}
CHOICES = {261: 3, 268: 3, 292: 4, 293: 3, 296: 2}


def window(text_id: int) -> str:
    if text_id in CHOICES:
        mask = (1 << CHOICES[text_id]) - 1
        return f"EnableDialogChoices( {mask}, 0 )\nWindowSync( 0, 16, {text_id} )"
    return f"WindowSync( 0, 16, {text_id} )"


def replace_once(text: str, anchor: str, replacement: str) -> str:
    if text.count(anchor) != 1:
        raise ValueError(f"Margem do rio: ponto de inserção alterado: {anchor!r}")
    return text.replace(anchor, replacement, 1)


def rescue_scene() -> str:
    approach = "RunScriptSync( 2, 8, 21 )"
    route_stone = rotas.field_scene(
        ROUTES, "pedra",
        approach=("RunScriptAsync( 2, 10, 21 )", approach, "Wait( 20 )"),
        crossing=("RunScriptSync( 2, 8, 23 )",), indent="    ",
    )
    route_bank = rotas.field_scene(
        ROUTES, "margem", approach=(approach,),
        crossing=("RunScriptSync( 2, 8, 23 )",), indent="    ",
    )
    return (
        f"if ( {STARTED} == 0 ) {{\n"
        f"    {window(262)}\n    {window(263)}\n"
        "}\n"
        + "\n".join(map(window, range(264, 268))) + "\n"
        + window(268) + "\n"
        "if ( ( GetDialogChoice != 1 ) && ( GetDialogChoice != 2 ) ) {\n"
        "    EnableMenu(  )\n    EnableMove(  )\n    return\n"
        "}\n"
        # Store the branch in a scratch value before the receipt window can reset the choice.
        "set VAR_LocUInt8_0 = GetDialogChoice\n"
        f"if ( GetItemCount({ROPE}) == 0 ) {{\n"
        f"    AddItem( {ROPE}, 1 )\n    {window(269)}\n"
        "}\n"
        f"set {STARTED} = 1\n"
        "if ( VAR_LocUInt8_0 == 1 ) {\n" + route_stone
        + f"    set {STONE} = 1\n"
        "} else {\n" + route_bank
        + f"    set {STONE} = 0\n"
        "}\n"
        + "\n".join(map(window, range(285, 290))) + "\n"
        "RunScriptSync( 2, 10, 22 )\n"
        "RunScriptSync( 2, 8, 24 )\n"
        f"RemoveItem( {ROPE}, 1 )\n"
        f"if ( {DONE} == 0 ) {{\n"
        f"    AddItem( {BELL}, 1 )\n"
        f"    set {DONE} = 1\n"
        f"    {window(290)}\n"
        "} else {\n"
        f"    {window(295)}\n"
        "}\n"
    )


def patch_forest(source: str) -> str:
    source = campo_255.patch_field_255(source)
    source = replace_once(
        source,
        "#HW newentry 0\n",
        "#HW newentry 0\n#HW locals\nallocate 1\n#HW endlocals\n",
    )
    # A visibilidade é decidida na chegada, antes do fade. A conclusão do
    # resgate atualiza DONE sem alterar esta visita.
    source = replace_once(
        source,
        "    set General_LoadedGame = 0\n",
        "    set General_LoadedGame = 0\n"
        "    set VAR_LocUInt8_0 = 0\n"
        f"    if ( ( {COND} ) && ( {DONE} != 0 ) ) {{\n"
        "        set VAR_LocUInt8_0 = 1\n"
        "    }\n"
        f"    ShowTile( {passarela.OVERLAY_ID}, VAR_LocUInt8_0 )\n",
    )
    source = replace_once(
        source,
        "Function Main_Reinit\n",
        "Function Main_Reinit\n"
        f"    ShowTile( {passarela.OVERLAY_ID}, VAR_LocUInt8_0 )\n",
    )
    opening = f"""\
        Function Main_Loop
            if ( {COND} ) {{
                Wait( 12 )
                DisableMove(  )
                DisableMenu(  )
                {window(260)}
                if ( {DONE} != 0 ) {{
                    RunScriptSync( 2, 6, 21 )
                    {window(291)}
                }}
                EnableMenu(  )
                EnableMove(  )
            }}
        """
    source = replace_once(source, "Function Main_Loop\n", dedent(opening))
    source = replace_once(source, "#HW newentry 6\n",
                          "#HW newentry 6\n#HW locals\nallocate 2\n#HW endlocals\n")
    for region in (6, 7):
        anchor = f"Function Region{region}_Range\n"
        source = replace_once(source, anchor, anchor + f"    if ( {COND} ) {{\n        return\n    }}\n")

    transfer = campo_255.return_to_311()
    morning = (
        "if ( VAR_LocUInt8_1 != 0 ) {\n"
        + indent(window(292), "    ") + "\n"
        "    if ( GetDialogChoice == 1 ) {\n"
        f"        if ( {STONE} != 0 ) {{\n" + rotas.revisit_scene(ROUTES, "pedra", indent="            ")
        + "        } else {\n" + rotas.revisit_scene(ROUTES, "margem", indent="            ")
        + "        }\n"
        f"        if ( GetItemFullCount(1001) > 0 ) {{\n            {window(294)}\n        }}\n"
        "        EnableMenu(  )\n        EnableMove(  )\n        return\n"
        "    }\n"
        "    if ( GetDialogChoice == 2 ) {\n"
        f"        RunScriptSync( 2, 8, {travessia_passarela.IDA_TAG} )\n"
        f"        {window(297)}\n"
        f"        RunScriptSync( 2, 8, {travessia_passarela.DESEMBARQUE_TAG} )\n"
        "        EnableMenu(  )\n        EnableMove(  )\n        return\n"
        "    }\n"
        "    if ( GetDialogChoice == 0 ) {\n"
        "        EnableMenu(  )\n        EnableMove(  )\n        return\n"
        "    }\n"
        "}\n"
    )
    dialogue = (
        f"if ( {DONE} != 0 ) {{\n"
        + indent(morning, "    ")
        + indent(window(293), "    ") + "\n"
        "} else {\n" + indent(window(261), "    ") + "\n"
        "}\n"
        "if ( GetDialogChoice == 2 ) {\n" + indent(transfer, "    ") + "\n}\n"
        "if ( GetDialogChoice == 1 ) {\n" + indent(rescue_scene(), "    ") + "}\n"
    )
    for region, body in (
        (6, dialogue),
        (7, window(296) + "\nif ( GetDialogChoice == 1 ) {\n" + indent(transfer, "    ") + "\n}\n"),
    ):
        following = "#HW newentry 7\n" if region == 6 else "#HW newentry PC0\n"
        talk = (
            f"#HW newfunction 3\nFunction Region{region}_Talk\n"
            f"    if ( ( {COND} ) && IsMovementEnabled ) {{\n"
            "        DisableMove(  )\n        DisableMenu(  )\n"
            + indent(body, "        ")
            + "        EnableMenu(  )\n        EnableMove(  )\n    }\n    return\n\n\n"
        )
        if region == 6:
            talk += "#HW newfunction 21\nFunction Region6_21\n    set VAR_LocUInt8_1 = 1\n    return\n\n\n"
        source = replace_once(source, following, talk + following)

    # Short, stock walkmesh moves inside the river interaction area.
    moves = """\
        #HW newfunction 23
        Function Vivi_23
            InitWalk(  )
            Walk( -623, -1250 )
            return


        #HW newfunction 24
        Function Vivi_24
            InitWalk(  )
            Walk( -648, -1280 )
            return


        """
    return replace_once(
        source, "#HW newentry PC1\n",
        dedent(moves) + travessia_passarela.rotinas() + "#HW newentry PC1\n",
    )


def forest_text(base: str) -> str:
    occupied = set(map(int, re.findall(r"(?m)^#HW (?:universal|text) (\d+)\b", base)))
    new_ids = set(TEXT) | set(rotas.text_ids(ROUTES).values())
    if occupied & new_ids:
        raise ValueError(f"Bloco 4: IDs de missão ocupados: {sorted(occupied & new_ids)}")
    lines = ["#HW fileid 4 // Evil Forest"]
    for index, (pt, en) in TEXT.items():
        if index == 285:
            lines.extend(line.replace("[MPOS=90,140]", "[MPOS=35,112]")
                         for line in rotas.text_lines(ROUTES))
        lines.append(f"#HW text {index}")
        for lang in rotas.LANGUAGES:
            body = pt if lang == "us" else en
            visible = re.sub(r"\[CHOO\]|\[MOVE=18,0\]", "", body).splitlines()
            width = min(254, max(130, max(map(len, visible)) * 6 + 22))
            if index in CHOICES:
                markup = f"[MPOS=28,95][PCHC={CHOICES[index]},0][IMME]"
            else:
                markup = "[MPOS=35,127][FLIM]"
            lines.extend((f"#HW language {lang}", f"[STRT={width},{len(visible)}]{markup}{body}", ""))
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ato1-scripts", type=Path, required=True)
    parser.add_argument("--ato1-textos", type=Path, required=True)
    parser.add_argument("--floresta-scripts", type=Path, required=True)
    parser.add_argument("--floresta-textos", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    cave = hook_caverna.patch_field(hook_caverna.read_section(args.ato1_scripts, 311))
    forest = hook_caverna.read_section(args.floresta_scripts, 255)
    forest = patch_forest("#HW filetype FIELDSCRIPT\n\n" + forest)
    cave_text = hook_caverna.text_patch(hook_caverna.read_section(args.ato1_textos, 8), "")
    forest_t = forest_text(hook_caverna.read_section(args.floresta_textos, 4))
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "ate_a_pedra_campos.txt").write_text(forest.rstrip() + "\n\n" + cave, encoding="utf-8")
    (args.out / "ate_a_pedra_textos.txt").write_text(cave_text.rstrip() + "\n\n" + forest_t, encoding="utf-8")


if __name__ == "__main__":
    main()
