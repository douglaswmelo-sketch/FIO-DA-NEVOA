"""Investiga os carregamentos em Alexandria e encena a detenção de Garnet."""

import re
from textwrap import indent


GUARDHOUSE, THRONE, AIRSHIP = 1803, 151, 2850
GUARDHOUSE_ENTRANCE, THRONE_ENTRANCE, AIRSHIP_ENTRANCE = 710, 711, 694
STARTED, PROOF, DETAINED = (f"VARL_GenBool_{number}" for number in (13056, 13057, 13058))
ACTIVE = (f"( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13045 != 0 )"
          f" && ( {STARTED} != 0 ) && ( {DETAINED} == 0 )")
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")


def _em(phrase: str) -> str:
    return f"[C8B040][HSHD]{phrase}[C8C8C8][HSHD]"


GUARDHOUSE_TEXT = {
    730: ("Beatrix\nMajestade, saíram mais três\ncarroças de minério esta noite.",
          "Beatrix\nYour Majesty, three more ore\nwaggons left last night."),
    731: ("Garnet\nEu autorizei a guarda para ajudar\nna reconstrução de Alexandria.",
          "Garnet\nI gave the guard permission to\nhelp rebuild Alexandria."),
    732: (f"Beatrix\nO {_em('conferente de cargas')} viu\nquem trouxe as ordens.",
          f"Beatrix\nThe {_em('cargo clerk')} saw who\nbrought the orders."),
    733: ("Conferente\nEu devia marcar as caixas para\na obra no cais, Majestade.",
          "Cargo clerk\nI was supposed to mark the crates\nfor the work on the docks."),
    734: (f"Conferente\nO {_em('intendente de Varmont')} trocou\nas etiquetas na saída do portão.",
          f"Cargo clerk\n{_em('Varmont’s quartermaster')} switched\nthe labels at the gate."),
    735: ("Garnet\nComo sabe que era o intendente?",
          "Garnet\nHow do you know it was him?"),
    736: ("Conferente\nEu mesmo conferi a assinatura.\nEle trouxe a ordem com seu selo.",
          "Cargo clerk\nI checked his signature myself.\nHe brought an order with your seal."),
    737: ("Conferente\nGuardei a via dos carregadores.\nO destino verdadeiro está aqui.",
          "Cargo clerk\nI kept the dockhands’ copy.\nThe real destination is right here."),
    738: (f"Beatrix\n{_em('Dali')}. Minério para as cubas\nda antiga fábrica. Remessa de hoje.",
          f"Beatrix\n{_em('Dali')}. Ore for the old factory’s\nvats. Today’s shipment."),
    739: ("Garnet\nA fábrica foi fechada.\nPor que ainda precisa de cubas?",
          "Garnet\nThe factory was shut down.\nWhy would it still need vats?"),
    740: ("Beatrix\nAs remessas seguem toda noite.\nFiz uma cópia de cada linha.",
          "Beatrix\nThe shipments run every night.\nI copied every line."),
    741: ("Garnet\nSaia pela porta de serviço.\nSua família está esperando.",
          "Garnet\nUse the service door.\nYour family’s waiting."),
    742: ("Conferente\nSe a senhora precisar de uma voz\nalém desse papel, eu volto.",
          "Cargo clerk\nIf you need a voice as well as\nthis paper, I’ll come back."),
    743: (f"Beatrix\nGuardei a {_em('cópia do registro')}.\nPodemos ir falar com o conselho.",
          f"Beatrix\nI have the {_em('copy of the ledger')}.\nWe can speak to the council now."),
    744: ("Steiner\nEu posso entrar e exigir uma\nexplicação em nome da rainha!",
          "Steiner\nI can march in and demand an\nexplanation in the Queen’s name!"),
    745: ("Garnet\nPrimeiro ouvimos o conferente.\nEm meu nome, baixinho, por favor.",
          "Garnet\nFirst we hear the clerk. In my\nname, quietly, if you please."),
    746: ("Steiner\nEm voz baixa, Majestade!",
          "Steiner\nQuietly, Your Majesty!"),
    747: ("Steiner\nVou com Vossa Majestade\naté o salão do trono.",
          "Steiner\nI’ll accompany Your Majesty\nto the throne room."),
    748: ("Garnet\nVamos mostrar isso ao conselho.", "Garnet\nLet’s show this to the council."),
}

THRONE_TEXT = {
    730: ("Garnet\nUsei meu selo para reforçar a obra.\nQuem deu a ordem para ir a Dali?",
          "Garnet\nI sealed orders for the rebuilding.\nWho ordered the wagons to Dali?"),
    731: ("Garnet\nO registro leva a assinatura\ndo seu intendente, duque.",
          "Garnet\nThe ledger bears your quartermaster’s\nsignature, Duke."),
    732: ("Varmont\nAs ordens levam o seu selo.\nO conselho já as recebeu.",
          "Varmont\nThe orders bear your seal.\nThe council has already seen them."),
    733: ("Varmont\nA maioria me deu o comando da guarda\naté que a remessa seja investigada.",
          "Varmont\nThe majority placed me in command\nuntil the shipment is investigated."),
    734: ("Garnet\nEntão que ouçam os carregadores.\nAs etiquetas foram trocadas.",
          "Garnet\nThen let them hear the dockhands.\nSomeone switched the labels."),
    735: ("Varmont\nA guarda vai recolher os papéis.\nEscoltem a rainha até a torre.",
          "Varmont\nThe guard will take the papers.\nEscort the Queen to the tower."),
    736: ("Guarda\nMajestade…", "Guard\nYour Majesty…"),
    737: ("Garnet\nSei que ouviu o que eu disse.\nQuero que se lembre disso.",
          "Garnet\nI know you heard me.\nI want you to remember it."),
    738: ("Garnet\nSteiner. Beatrix. Saiam agora.", "Garnet\nSteiner. Beatrix. Go. Now."),
    739: ("Steiner\nJamais deixarei Vossa Majestade!",
          "Steiner\nI will never leave Your Majesty!"),
    740: (f"Garnet\nÉ uma ordem. Levem a {_em('cópia')}\ne ponham o conferente a salvo.",
          f"Garnet\nThat’s an order. Get the {_em('copy')}\nand the clerk to safety."),
    741: ("Garnet\nTestemunhem lá fora por quem\nnão tem voz aqui dentro.",
          "Garnet\nSpeak for those who have no voice\nin this room."),
    742: ("Beatrix\nEntendido. Venha, Steiner.", "Beatrix\nUnderstood. Come, Steiner."),
    743: ("Garnet\nJá sei onde fica a torre.\nPodem caminhar atrás de mim.",
          "Garnet\nI know where the tower is.\nYou can walk behind me."),
}


def _say(*numbers: int) -> str:
    return "".join(f"WindowSync( 0, 16, {number} )\n" for number in numbers)


def _body(code: str) -> str:
    return f"    if ( {ACTIVE} ) {{\n{indent(code.strip(), '        ')}\n    }}\n"


def _replace(script: str, anchor: str, updated: str) -> str:
    if script.count(anchor) != 1:
        raise ValueError(f"Alexandria: âncora ausente ou duplicada {anchor.splitlines()[0]}")
    return script.replace(anchor, updated, 1)


def _insert(script: str, function: str, code: str) -> str:
    anchor = f"Function {function}\n"
    return _replace(script, anchor, anchor + _body(code))


def _actor(shape: tuple, x: int, y: int, z: int, facing: int, flags: int, *, player: bool = False) -> str:
    model, height, stand, walk, run, left, right = shape
    character = f"""\
SetModel( {model}, {height} )
CreateObject( {x}, {z} )
MoveInstantXZY( {x}, {y}, {z} )
TurnInstant( {facing} )
SetStandAnimation( {stand} )
SetWalkAnimation( {walk} )
SetRunAnimation( {run} )
SetLeftAnimation( {left} )
SetRightAnimation( {right} )
SetObjectLogicalSize( 22, 28, 38 )
SetAnimationStandSpeed( 14, 16, 18, 20 )
SetObjectFlags( {flags} )
SetPathing( 1 )
"""
    if player:
        character += "DefinePlayerCharacter(  )\n"
    return character + "return\n"


GARNET = (419, 91, 3602, 3606, 3606, 3606, 3606)
BEATRIX = (204, 100, 2978, 2975, 2981, 2980, 2974)
STEINER = (5489, 104, 2001, 1996, 2005, 1986, 2010)
CLERK = (118, 87, 1921, 1920, 1924, 1926, 1918)
VARMONT = (177, 100, 10357, 10352, 10348, 10355, 10351)

LOCK = """\
DisableMove(  )
DisableMenu(  )
set VAR_GlobBool_158 = 0
"""

UNLOCK = """\
set VAR_GlobBool_158 = 1
EnableMenu(  )
EnableMove(  )
return
"""

MAY_SPEAK = """\
ifnot ( IsMovementEnabled ) {
    return
}
"""


def _setup(music: int, actors: tuple[int, ...], *, special_camera: bool = False) -> str:
    objects = "".join(f"InitObject( {actor}, 0 )\n" for actor in actors)
    camera = "SetFieldCamera( 1 )\n" if special_camera else ""
    return LOCK + """\
SetRandomBattleFrequency( 0 )
set VAR_GlobBool_144 = 0
set VAR_GlobBool_155 = 0
set VAR_GlobBool_156 = 0
set VAR_GlobBool_159 = 0
set Field_AmbientSoundState1 = 0
set Field_AmbientSoundState2 = 0
SetDialogProgression( 0 )
""" + objects + camera + f"""\
RunSoundCode( 0, {music} )
while ( SyncSounds != 0 ) {{
    Wait( 1 )
}}
RunSoundCode1( 16897, {music}, 105 )
set VAR_GlobBool_167 = 0
SetTriangleFlagMask( 255 )
Wait( 2 )
CalculateScreenPosition( 250 )
FadeFilter( 7, 16, 255, 0, 0, 0 )
Wait( 17 )
set VAR_GlobBool_159 = 1
"""


def _transfer(field: int, entrance: int) -> str:
    return f"""\
set VAR_GlobBool_162 = 1
set VAR_GlobBool_163 = 1
CalculateExitPosition(  )
ExitField(  )
SetTriangleFlagMask( 127 )
PreloadField( 5, {field} )
set VAR_GlobInt16_21 = {field}
CalculateScreenPosition( 250 )
FadeFilter( 6, 24, 255, 0, 0, 0 )
Wait( 25 )
set General_FieldEntrance = {entrance}
Field( {field} )
return
"""


def _guardhouse(text: str) -> str:
    control = "    SetControlDirection( -4, 0 )\n"
    setup = _replace(_setup(27, (12, 3, 4, 6)), "InitObject( 6, 0 )\n",
                     f"if ( {PROOF} == 0 ) {{\n    InitObject( 6, 0 )\n}}\n")
    intro = ("ShowTile( 12, 0 )\nShowTile( 13, 0 )\n" + setup
             + f"if ( {PROOF} == 0 ) {{\n{indent(_say(730, 731, 732), '    ')}}}\n" + UNLOCK)
    text = _replace(text, control, control + _body(intro))
    for function, actor in (
        ("Zidane_Init", _actor(GARNET, -1350, 0, 382, 196, 7, player=True)),
        ("Doctor_Tot_Init", _actor(BEATRIX, -780, 0, 375, 70, 5)),
        ("Moogle_Book_Init", _actor(CLERK, 180, 0, 0, 95, 5)),
    ):
        text = _insert(text, function, actor)

    # The two stock letter objects share their exported function name.
    first_letter = "#HW newentry 4\n#HW locals\nallocate 2\n#HW endlocals\n\n#HW newfunction 0\nFunction Moogle_LetterA_Init\n"
    steiner = _actor(STEINER, -970, 0, 130, 64, 5)
    text = _replace(text, first_letter, first_letter + _body(steiner))
    for function in ("Doctor_Tot_Loop", "Moogle_Book_Loop", "Zidane_Loop"):
        text = _insert(text, function, "return\n")

    beatrix = (MAY_SPEAK + LOCK
               + f"if ( {PROOF} == 0 ) {{\n{indent(_say(732) + UNLOCK, '    ')}}}\n"
               + _say(743, 748) + _transfer(THRONE, THRONE_ENTRANCE))
    text = _insert(text, "Doctor_Tot_SpeakBTN", beatrix)

    witness = (MAY_SPEAK + LOCK
               + f"if ( {PROOF} == 0 ) {{\n"
                 f"{indent(_say(733, 734, 735, 736, 737, 738, 739, 740, 741, 742), '    ')}"
                 f"    set {PROOF} = 1\n"
                 "    RunScriptAsync( 2, 6, 40 )\n"
                 "}\n" + _say(743) + UNLOCK)
    witness_functions = ("#HW newfunction 3\nFunction Moogle_Book_SpeakBTN\n" + _body(witness) + "    return\n\n\n"
                         "#HW newfunction 40\nFunction Moogle_Book_40\n"
                         "    SetObjectFlags( 14 )\n    SetObjectLogicalSize( 1, 0, 0 )\n    return\n\n\n")
    text = _replace(text, "#HW newentry 7\n", witness_functions + "#HW newentry 7\n")
    advice = (MAY_SPEAK + LOCK + f"if ( {PROOF} == 0 ) {{\n{indent(_say(744, 745, 746), '    ')}}} else {{\n"
              + indent(_say(747), '    ') + "}\n" + UNLOCK)
    steiner_functions = "#HW newfunction 3\nFunction Moogle_LetterA_SpeakBTN\n" + _body(advice) + "    return\n\n\n"
    return _replace(text, "#HW newentry 5\n", steiner_functions + "#HW newentry 5\n")


def _throne(text: str) -> str:
    control = "    SetControlDirection( -12, 0 )\n"
    scene = (_setup(27, (4, 3, 12, 17, 6, 7), special_camera=True)
             + _say(730, 731, 732, 733, 734, 735)
             + "RunScriptSync( 2, 6, 40 )\nRunScriptSync( 2, 7, 40 )\n"
             + _say(736, 737, 738, 739, 740, 741, 742)
             + "RunScriptSync( 2, 17, 40 )\nRunScriptSync( 2, 12, 40 )\n"
             + _say(743) + f"set {DETAINED} = 1\n" + _transfer(AIRSHIP, AIRSHIP_ENTRANCE))
    text = _replace(text, control, control + _body(scene))
    for function, actor in (
        ("Zorn_Init", _actor(GARNET, 0, -7740, -9240, 0, 7, player=True)),
        ("Queen_Brahne_Init", _actor(VARMONT, 0, -7740, -10100, 128, 9)),
        ("Beatrix_Init", _actor(BEATRIX, 610, -7740, -9390, 128, 9)),
        ("Steiner_Init", _actor(STEINER, -610, -7740, -9390, 128, 9)),
    ):
        text = _insert(text, function, actor)
    for function in ("Zorn_Loop", "Queen_Brahne_Loop", "Beatrix_Loop", "Steiner_Loop"):
        text = _insert(text, function, "return\n")
    for next_entry, actor_name, motion in (
        ("#HW newentry 7\n", "Alexandrian_SoldierB", "TurnTowardObject( 4, 20 )\nWaitTurn(  )\n"),
        ("#HW newentry 8\n", "Alexandrian_SoldierB", "TurnTowardObject( 4, 20 )\nWaitTurn(  )\n"),
        ("#HW newentry PC11\n", "Steiner", "SetObjectFlags( 14 )\n"),
    ):
        function = f"#HW newfunction 40\nFunction {actor_name}_40\n{indent(motion + 'return', '    ')}\n\n\n"
        text = _replace(text, next_entry, function + next_entry)
    return text.rstrip() + "\n\n\n#HW newfunction 40\nFunction Beatrix_40\n    SetObjectFlags( 14 )\n    Wait( 8 )\n    return\n"


def patch_investigation(source: str, field: int) -> str:
    """Aplica o episódio a um único campo exportado do Hades."""
    source = source.replace("\r\n", "\n")
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(field)]:
        raise ValueError(f"Esperado um bloco para o campo {field} de Alexandria")
    if field == GUARDHOUSE:
        patched, entrance, extra = _guardhouse(source), GUARDHOUSE_ENTRANCE, ""
    elif field == THRONE:
        patched, entrance, extra = _throne(source), THRONE_ENTRANCE, f" && ( {PROOF} != 0 )"
    else:
        raise ValueError(f"Campo sem investigação de Alexandria: {field}")
    checkpoint = f"( ( General_FieldEntrance == {entrance} ) || ( General_FieldEntrance == 10000 ) )"
    return patched.replace(ACTIVE, f"{ACTIVE}{extra} && {checkpoint}")


def investigation_text() -> str:
    """Devolve as novas caixas com PT-BR e fallback em inglês."""
    out = ["#HW filetype TEXT", ""]
    for bank, rows in ((88, GUARDHOUSE_TEXT), (3, THRONE_TEXT)):
        out.append(f"#HW fileid {bank}")
        for number, (portuguese, english) in rows.items():
            out.append(f"#HW text {number}")
            for locale in LANGUAGES:
                dialogue = portuguese if locale == "us" else english
                out.extend((f"#HW language {locale}", f"[STRT=240,{len(dialogue.splitlines())}][FLIM]{dialogue}", ""))
        out.append("")
    return "\n".join(out)
