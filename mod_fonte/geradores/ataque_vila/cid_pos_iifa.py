"""Abre a investigação e o retorno à Vila na ponte da Hilda Garde."""

import re
from textwrap import dedent, indent


SHIP = 2850
ALEXANDRIA, ALEXANDRIA_ENTRANCE = 1803, 710
VILLAGE, VILLAGE_ENTRANCE = 1450, 720
AWAKE = "( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13045 != 0 ) && ( VARL_GenBool_13049 != 0 )"
SHIP_MODE = ("( General_ScenarioCounter >= 12060 ) && ( VARL_GenBool_13034 != 0 )"
             " && ( ( General_FieldEntrance == 693 ) || ( General_FieldEntrance == 694 ) )")
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")


def _once(source: str, anchor: str, value: str) -> str:
    if source.count(anchor) != 1:
        raise ValueError(f"Campo {SHIP}: âncora inesperada {anchor.splitlines()[0]!r}")
    return source.replace(anchor, value, 1)


def _branch(condition: str, body: str, otherwise: str = "") -> str:
    text = f"if ( {condition} ) {{\n" + indent(body, "    ")
    if otherwise:
        text += "} else {\n" + indent(otherwise, "    ")
    return text + "}\n"


def _landing(source: str, field: int, entrance: int, flag: int) -> str:
    match = re.search(r"(?ms)^                set VAR_GlobBool_158 = 0\n"
                      r"(?=                SetTriangleFlagMask\( 127 \)).*?"
                      r"^                Field\( 1650 \)[^\n]*\n                return\n", source)
    if match is None:
        raise ValueError("A rota existente para Iifa não foi encontrada na ponte")
    route = dedent(match[0])
    for old, new in (
        ("PreloadField( 5, 1650 ) // Árvore Iifa", f"PreloadField( 5, {field} )"),
        ("set VAR_GlobInt16_21 = 1650", f"set VAR_GlobInt16_21 = {field}"),
        ("set General_FieldEntrance = 706", f"set General_FieldEntrance = {entrance}"),
        ("Field( 1650 ) // Árvore Iifa", f"Field( {field} )"),
    ):
        route = _once(route, old, new)
    return f"set VARL_GenBool_{flag} = 1\n" + route


def _navigation(source: str) -> str:
    alexandria = _landing(source, ALEXANDRIA, ALEXANDRIA_ENTRANCE, 13056)
    village = _landing(source, VILLAGE, VILLAGE_ENTRANCE, 13060)
    state = _branch(
        "VARL_GenBool_13058 == 0", "WindowSync( 0, 16, 300 )\n",
        _branch("VARL_GenBool_13063 == 0", "WindowSync( 0, 16, 301 )\n", "WindowSync( 0, 16, 302 )\n"),
    )
    decide = _branch("VARL_GenBool_13058 == 0", alexandria, village)
    return _branch(AWAKE, "EnableDialogChoices( 7, 2 )\n" + state
                   + _branch("GetDialogChoice == 0", decide)
                   + _branch("GetDialogChoice != 1", "EnableMenu(  )\nEnableMove(  )\nreturn\n"))


def _passenger(source: str) -> str:
    crew = "            InitObject( 11, 0 ) // Eiko\n"
    arrival = indent(_branch(AWAKE, "InitObject( 8, 0 ) // Zidane\n"), "            ")
    source = _once(source, crew, crew + arrival)
    mode = f"( {SHIP_MODE} ) && ( {AWAKE} )"
    appearance = """\
SetModel( 98, 93 )
CreateObject( -845, -400 )
MoveInstantXZY( -845, -188, -400 )
TurnInstant( 197 )
SetStandAnimation( 200 )
SetWalkAnimation( 25 )
SetRunAnimation( 38 )
SetLeftAnimation( 40 )
SetRightAnimation( 41 )
SetObjectLogicalSize( 22, 24, 40 )
SetHeadFocusMask( 97, 61 )
SetAnimationStandSpeed( 14, 16, 18, 20 )
SetObjectFlags( 5 )
SetPathing( 1 )
return
"""
    dialogue = (
        "DisableMove(  )\nDisableMenu(  )\n"
        + _branch("VARL_GenBool_13058 == 0", "WindowSync( 0, 128, 303 )\n",
                  _branch("VARL_GenBool_13063 == 0", "WindowSync( 0, 128, 304 )\n", "WindowSync( 0, 128, 305 )\n"))
        + "EnableMenu(  )\nEnableMove(  )\nreturn\n"
    )
    actor = "Function Steiner_Init\n"
    source = _once(source, actor, actor + indent(_branch(mode, appearance), "    "))
    talk = "Function Steiner_SpeakBTN\n    ifnot ( IsMovementEnabled ) {\n        return\n    }\n"
    return _once(source, talk, talk + indent(_branch(mode, dialogue), "    "))


def patch_cid(source: str) -> str:
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(SHIP)]:
        raise ValueError(f"Esperado somente o campo {SHIP}")
    source = source.replace("\r\n", "\n")
    match = re.search(r"(?ms)^Function Sailor_SpeakBTN\n.*?(?=^#HW |\Z)", source)
    if match is None:
        raise ValueError("O diálogo de Cid não foi encontrado")
    anchor = "        DisableMove(  )\n        DisableMenu(  )\n"
    talk = _once(match[0], anchor, anchor + indent(_navigation(match[0]), "        "))
    old_menu = "                WindowSync( 0, 16, 297 )\n"
    later_menu = _branch(AWAKE, "WindowSync( 0, 16, 306 )\n", "WindowSync( 0, 16, 297 )\n")
    talk = _once(talk, old_menu, indent(later_menu, "                "))
    return _passenger(_once(source, match[0], talk))


def _highlight(phrase: str) -> str:
    return "[C8B040][HSHD]" + phrase + "[C8C8C8][HSHD]"


MENUS = {
    300: (
        f"Beatrix achou uma ordem em {_highlight('Alexandria')}.\nEla tem o selo da rainha.",
        f"Beatrix found an order in {_highlight('Alexandria')}.\nIt bears the queen's seal.",
        "Ver Alexandria", "See Alexandria",
    ),
    301: (
        f"A cópia está a salvo. Mikoto espera\nvocês na {_highlight('Vila dos Magos Negros')}.",
        f"The copy is safe. Mikoto is waiting\nat the {_highlight('Black Mage Village')}.",
        "Voltar à Vila dos Magos", "Return to the Black Mage Village",
    ),
    302: (
        f"O registro aponta pra {_highlight('Dali')}.\nMikoto ainda está na vila.",
        f"The ledger points to {_highlight('Dali')}.\nMikoto is still in the village.",
        "Revisitar a vila", "Revisit the village",
    ),
}

ZIDANE = {
    303: ("Se a ordem tem o selo dela, quero\nouvir da própria Beatrix.",
          "If the order bears her seal, I want\nto hear it from Beatrix herself."),
    304: ("A Dagger tirou os dois de lá com\numa ordem. Vamos usar essa chance.",
          "Dagger ordered them to get out.\nWe'd better make that chance count."),
    305: ("Quem foi pra Dali precisa da gente.\nA Dagger também. Vamos falar com o Cid.",
          "The kids in Dali need us. So does\nDagger. Let's talk to Cid."),
}


def ship_text() -> str:
    out = ["#HW filetype TEXT", "", "#HW fileid 186"]
    for number, (pt, en, pt_choice, en_choice) in MENUS.items():
        out.append(f"#HW text {number}")
        for language in LANGUAGES:
            if language == "us":
                prompt, options = pt, (pt_choice, "Ver destinos anteriores", "Ficar na nave")
            else:
                prompt, options = en, (en_choice, "See earlier destinations", "Stay aboard")
            choices = "\n".join(f"[MOVE=18,0]{option}" for option in options)
            text = f"[STRT=255,7][PCHC=3,2][IMME]Cid\n{prompt}\n[CHOO]{choices}"
            out.extend((f"#HW language {language}", text, ""))
    for number, (pt, en) in ZIDANE.items():
        out.append(f"#HW text {number}")
        for language in LANGUAGES:
            out.extend((f"#HW language {language}", f"[STRT=244,3][FLIM][ZDNE]\n{pt if language == 'us' else en}", ""))
    out.append("#HW text 306")
    for language in LANGUAGES:
        if language == "us":
            prompt = "Qual é o próximo pouso?"
            options = ("Descer em Iifa", "Descer em Conde Petie", "Ver outros destinos", "Ficar na nave")
        else:
            prompt = "Where are we landing next?"
            options = ("Land at Iifa", "Land at Conde Petie", "See other destinations", "Stay aboard")
        choices = "\n".join(f"[MOVE=18,0]{option}" for option in options)
        out.extend((f"#HW language {language}", f"[STRT=226,7][PCHC=4,3][IMME]Cid\n{prompt}\n[CHOO]{choices}", ""))
    return "\n".join(out)
