"""Conecta a nave ao moinho e à investigação da fábrica na campanha de Dali."""

import re
from textwrap import indent


MOINHO, POUSO, NAVE, VOLTA_NAVE = 356, 730, 2850, 694
PRODUCAO, CHEGADA_PRODUCAO = 403, 38
CAMPANHA = (
    "( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13063 != 0 )"
    " && ( VARL_GenBool_13064 != 0 ) && ( VARL_GenBool_13029 != 0 )"
    " && ( VARL_GenBool_13031 == 0 )"
)
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")


def _once(source: str, anchor: str, replacement: str) -> str:
    if source.count(anchor) != 1:
        raise ValueError(f"Incursão de Dali: âncora inesperada {anchor.splitlines()[0]!r}")
    return source.replace(anchor, replacement, 1)


def _field(source: str, field: int) -> str:
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(field)]:
        raise ValueError(f"Use o export compilável do campo {field}")
    return source.replace("\r\n", "\n")


def _routine(source: str, name: str) -> str:
    found = re.findall(rf"(?ms)^Function {name}\n.*?(?=^#HW |\Z)", source)
    if len(found) != 1:
        raise ValueError(f"Incursão de Dali: rotina {name} ausente ou repetida")
    return found[0]


def _say(*numbers: int) -> str:
    return "".join(f"WindowSync( 0, 16, {number} )\n" for number in numbers)


def _branch(condition: str, code: str, fallback: str = "") -> str:
    body = f"if ( {condition} ) {{\n" + indent(code, "    ")
    if fallback:
        body += "} else {\n" + indent(fallback, "    ")
    return body + "}\n"


def patch_moinho(source: str) -> str:
    """Acrescenta a chegada e a saída da nave sobre o moinho da incursão anterior."""
    text = _field(source, MOINHO)
    init = _routine(text, "Main_Init")
    fade = "    FadeFilter( 7, 16, VAR_GlobUInt8_17, 0, 0, 0 )\n"
    briefing = (
        "DisableMove(  )\nDisableMenu(  )\nWait( 17 )\n"
        + _say(263, 264, 265)
        + "EnableMenu(  )\nEnableMove(  )\n"
    )
    first_arrival = f"( {CAMPANHA} ) && ( General_FieldEntrance == {POUSO} ) && ( VARL_GenBool_13065 == 0 )"
    text = _once(text, init, _once(init, fade, fade + indent(_branch(first_arrival, briefing), "    ")))

    door = _routine(text, "Region8_Range")
    may_move = "    ifnot ( IsMovementEnabled ) {\n        return\n    }\n"
    route = f"""\
DisableMove(  )
DisableMenu(  )
set VAR_GlobBool_158 = 0
CalculateExitPosition(  )
ExitField(  )
SetTriangleFlagMask( 127 )
PreloadField( 5, {NAVE} )
set VAR_GlobInt16_21 = {NAVE}
CalculateScreenPosition( 250 )
FadeFilter( 6, 24, 255, 255, 255, 255 )
Wait( 25 )
RunSoundCode( 265, 65535 )
RunSoundCode1( 20864, 1490, 0 )
set Field_AmbientSoundState1 = 0
set VAR_GlobBool_167 = 0
set VARL_GenBool_13029 = 0
set General_FieldEntrance = {VOLTA_NAVE}
Field( {NAVE} )
return
"""
    return _once(text, door, _once(door, may_move, may_move + indent(_branch(CAMPANHA, route), "    ")))


def patch_producao(source: str) -> str:
    """Atualiza a pista da oficina no caminho de campanha e conserva a conversa de ensaio."""
    text = _field(source, PRODUCAO)
    init = _routine(text, "Main_Init")
    old_rows = _say(260, 261, 262)
    campaign_rows = _branch("VARL_GenBool_13065 == 0", _say(263, 264, 265))
    selected_rows = _branch(CAMPANHA, campaign_rows, old_rows)
    old_scene = indent(_branch(f"General_FieldEntrance == {CHEGADA_PRODUCAO}", old_rows), "        ")
    new_scene = indent(_branch(f"General_FieldEntrance == {CHEGADA_PRODUCAO}", selected_rows), "        ")
    return _once(text, init, _once(init, old_scene, new_scene))


def _yellow(phrase: str) -> str:
    return "[C8B040][HSHD]" + phrase + "[C8C8C8][HSHD]"


LINES = {
    47: {
        263: (f"Mikoto\nO registro confirma o trajeto.\nA descida é pelo {_yellow('alçapão')}.",
              f"Mikoto\nThe ledger confirms the route.\nWe go down through the {_yellow('trapdoor')}."),
        264: ("[VIVI]\nFoi aqui que eu descobri\nde onde eu vim.",
              "[VIVI]\nThis is where I found out\nwhere I came from."),
        265: ("[QUIN]\nDa outra vez, Vivi quis sair.\nHoje Quina ajuda todo mundo a sair.",
              "[QUIN]\nLast time, Vivi want out.\nToday Quina help everyone out."),
    },
    50: {
        263: ("Mikoto\nOs tubos ainda estão mornos.\nA fábrica está funcionando.",
              "Mikoto\nThese pipes are still warm.\nThe factory is running."),
        264: ("[VIVI]\nE se eles estiverem lá dentro?", "[VIVI]\nWhat if they're in there?"),
        265: (f"[EIKO]\nA porta adiante dá na {_yellow('oficina')}.\nLá vamos descobrir como abrir as cápsulas.",
              f"[EIKO]\nThe next door leads to the {_yellow('workshop')}.\nWe'll learn how to open the pods there."),
    },
}


def moinho_text() -> str:
    rows = ["#HW filetype TEXT", ""]
    for bank, messages in LINES.items():
        rows.append(f"#HW fileid {bank}")
        for number, (pt, en) in messages.items():
            rows.append(f"#HW text {number}")
            for language in LANGUAGES:
                body = pt if language == "us" else en
                rows.extend((f"#HW language {language}", f"[STRT=235,3][FLIM]{body}", ""))
    return "\n".join(rows)
