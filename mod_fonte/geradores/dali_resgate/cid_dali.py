"""Ligue a ponte da Hilda Garde ao moinho na campanha após o ataque."""

import re
from textwrap import dedent, indent


SHIP = 2850
MILL, MILL_ENTRANCE = 356, 730
STORY = "( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13045 != 0 ) && ( VARL_GenBool_13049 != 0 )"
BEFORE = "VARL_GenBool_13063 == 0"
STARTED = "VARL_GenBool_13064"
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")


def _replace(text: str, old: str, new: str) -> str:
    if text.count(old) != 1:
        raise ValueError(f"Ponte do ataque: trecho ausente ou repetido {old.splitlines()[0]!r}")
    return text.replace(old, new, 1)


def _condition(condition: str, body: str, otherwise: str = "") -> str:
    text = f"if ( {condition} ) {{\n" + indent(body, "    ")
    if otherwise:
        text += "} else {\n" + indent(otherwise, "    ")
    return text + "}\n"


def _village_route(navigation: str) -> str:
    match = re.search(r"(?ms)^                    set VARL_GenBool_13060 = 1\n.*?^                    Field\( 1450 \)\n"
                      r"                    return\n", navigation)
    if match is None:
        raise ValueError("Retorno à vila sem a transição 1450/720 da edição anterior")
    return dedent(match[0])


def _dali_route(village: str) -> str:
    route = village
    for old, new in (
        ("set VARL_GenBool_13060 = 1", f"set {STARTED} = 1\nset VARL_GenBool_13029 = 1\n"
                                        "set VARL_GenBool_13030 = 0\nset VARL_GenBool_13031 = 0"),
        ("PreloadField( 5, 1450 )", f"PreloadField( 5, {MILL} )"),
        ("set VAR_GlobInt16_21 = 1450", f"set VAR_GlobInt16_21 = {MILL}"),
        ("set General_FieldEntrance = 720", f"set General_FieldEntrance = {MILL_ENTRANCE}"),
        ("Field( 1450 )", f"Field( {MILL} )"),
    ):
        route = _replace(route, old, new)
    split = "".join(f"WindowSync( 0, 16, {number} )\n" for number in DEPARTURE)
    return _condition(f"{STARTED} == 0", split) + route


def patch_ship(source: str) -> str:
    """Acrescente Dali ao menu de Cid e encene a separação da equipe uma vez."""
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(SHIP)]:
        raise ValueError("Esperado apenas 2850 do complemento do Ataque à Vila")
    source = source.replace("\r\n", "\n")
    talk = re.search(r"(?ms)^Function Sailor_SpeakBTN\n.*?(?=^#HW |\Z)", source)
    if talk is None:
        raise ValueError("O diálogo de Cid não foi encontrado")
    selector = re.search(rf"(?ms)^        if \( {re.escape(STORY)} \) \{{\n.*?^        \}}\n", talk[0])
    if selector is None:
        raise ValueError("Faltou a seleção pós-Iifa na ponte")
    village = _village_route(selector[0])
    original = dedent(selector[0]).split("\n", 1)[1].rsplit("}\n", 1)[0]
    original = dedent(original)
    previous_prompt = _condition(BEFORE, "WindowSync( 0, 16, 301 )\n", "WindowSync( 0, 16, 302 )\n")
    original = _replace(original, indent(previous_prompt, "    "), "    WindowSync( 0, 16, 301 )\n")
    post = (
        "EnableDialogChoices( 15, 3 )\n"
        + _condition(f"{STARTED} == 0", "WindowSync( 0, 16, 307 )\n", "WindowSync( 0, 16, 308 )\n")
        + _condition("GetDialogChoice == 0", _dali_route(village))
        + _condition("GetDialogChoice == 1", village)
        + _condition("GetDialogChoice != 2", "EnableMenu(  )\nEnableMove(  )\nreturn\n")
    )
    updated = indent(_condition(STORY, _condition(BEFORE, original, post)), "        ")
    source = _replace(source, talk[0], _replace(talk[0], selector[0], updated))
    actor = f"            if ( {STORY} ) {{\n                InitObject( 8, 0 ) // Zidane\n"
    return _replace(source, actor, actor.replace(f"{STORY} )", f"{STORY} && ( {STARTED} == 0 ) )"))


def _yellow(word: str) -> str:
    return f"[C8B040][HSHD]{word}[C8C8C8][HSHD]"


DEPARTURE = {
    309: ("Beatrix\nSteiner vem comigo. Levamos a\ncópia para o conselho.",
          "Beatrix\nSteiner is coming with me. We'll\ntake the copy to the council."),
    310: ("[ZDNE]\nEu vou com vocês atrás da Dagger.\nVivi, fica com o grupo de Dali.",
          "[ZDNE]\nI'm coming with you for Dagger.\nVivi, stick with the Dali group."),
    311: ("[VIVI]\nA gente vai tirar os alunos de lá.\nLembra do trato?",
          "[VIVI]\nWe'll get the children out.\nRemember our deal?"),
    312: ("[ZDNE]\nNinguém some sem avisar.\nNos vemos do outro lado, baixinho.",
          "[ZDNE]\nNo disappearing without a word.\nSee you on the other side, little guy."),
    313: ("Glin\nSe eu sumir de vista, pode chamar.\nÀs vezes é só o chapéu na frente.",
          "Glin\nCall out if I disappear. Sometimes\nit's just my hat in the way."),
}


def ship_dali_text() -> str:
    rows = ["#HW filetype TEXT", "", "#HW fileid 186 // Hilda Garde III"]
    for index in (307, 308):
        first = index == 307
        rows.append(f"#HW text {index}")
        for locale in LANGUAGES:
            if locale == "us":
                prompt = (f"A Freya vigia a estrada. O {_yellow('moinho')}\né a nossa entrada em Dali." if first else
                          f"O caminho pelo {_yellow('moinho')} está livre.\nPosso deixar vocês em Dali.")
                options = ("Descer em Dali" if first else "Voltar a Dali", "Revisitar a vila", "Ver destinos anteriores", "Ficar na nave")
            else:
                prompt = (f"Freya is watching the road. The\n{_yellow('windmill')} is our way into Dali." if first else
                          f"The route through the {_yellow('windmill')}\nis clear. I can take you to Dali.")
                options = ("Land at Dali" if first else "Return to Dali", "Revisit the village", "See earlier destinations", "Stay aboard")
            choices = "\n".join(f"[MOVE=18,0]{option}" for option in options)
            rows.extend((f"#HW language {locale}", f"[STRT=244,8][PCHC=4,3][IMME]Cid\n{prompt}\n[CHOO]{choices}", ""))
    for index, (pt, en) in DEPARTURE.items():
        rows.append(f"#HW text {index}")
        for locale in LANGUAGES:
            rows.extend((f"#HW language {locale}", f"[STRT=244,3][FLIM]{pt if locale == 'us' else en}", ""))
    return "\n".join(rows)
