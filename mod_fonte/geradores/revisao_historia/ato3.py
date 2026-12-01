"""Revisão dos eventos da oficina, do Coração e do depoimento de Alexandria."""

import re
from textwrap import indent


DESARME_PAGO = "VARL_GenBool_13140"
GRUPO_DE_DALI = (1, 5, 6, 11)
GIL_DO_RESGATE = 760
XP_POR_MEMBRO = 360
ETER = 238


WORDS = {
    50: {
        271: (
            "Voz de Mikoto\nO cristal captou um pulso nos dutos.\nAs cápsulas estão nessa linha.",
            "Mikoto, over the crystal\nThe crystal picked up a pulse in the\npipes. The capsules are on that line.",
        ),
        272: (
            "[EIKO]\nCarbuncle, desvie essa descarga.\nO cano de serviço está vazio.",
            "[EIKO]\nCarbuncle, divert that surge.\nThe service pipe is empty.",
        ),
        273: (
            "Voz de Mikoto\nA luz revelou o desvio. A passagem\ndas cápsulas fica atrás dos dutos.",
            "Mikoto, over the crystal\nThe light showed us the bypass.\nThe way down is behind the pipes.",
        ),
        274: (
            "[EIKO]\nA válvula separa uma cápsula por vez.\nAbrir à força corta o ar das outras.",
            "[EIKO]\nThe valve can isolate one capsule.\nForce it and the others lose air.",
        ),
        275: (
            "[VIVI]\nVamos pela passagem de serviço.\nEles precisam saber que chegamos.",
            "[VIVI]\nLet's take the service passage.\nThey need to know we're here.",
        ),
        651: (
            "[EIKO]\nAtaquem a armadura. Quando ceder,\nos encaixes vão soltar as peças.",
            "[EIKO]\nHit the armour. Once it gives way,\nthe fittings will release the shards.",
        ),
        653: (
            "Os quatro encaixes se soltam.\nAs peças caem no estojo de segurança.",
            "All four fittings give way. The\nshards fall into the safety case.",
        ),
        1230: (
            "[EIKO]\nCarbuncle levou a descarga pro cano.\nO ar da primeira cápsula voltou.",
            "[EIKO]\nCarbuncle sent the surge down the\npipe. The first capsule has air again.",
        ),
        1231: (
            "Mikoto\nFalei pelo cristal lá na oficina.\nVim assim que o ar voltou ao duto.",
            "Mikoto\nYou heard me over the crystal.\nI came once air was back in the duct.",
        ),
        1232: (
            "Mikoto\nA guarda levou a Montanha do\nsantuário com uma ordem do Duque.",
            "Mikoto\nThe guards took the Mountain Shard\nfrom its shrine on the duke's orders.",
        ),
        1233: (
            "Glin\nNa pedra, firmei a corda com a bota.\nDesta vez, seguro o fio com as mãos.",
            "Glin\nI held the rope with my boot at the\nstone. I'll hold this with my hands.",
        ),
        1234: (
            "Glin\nDa margem eu contei com a água.\nMikoto, desta vez eu conto com você.",
            "Glin\nI counted with the water last time.\nMikoto, this time I'll count with you.",
        ),
        1235: (
            "Suprimentos de resgate recuperados.\nA equipe ganhou experiência.",
            "Rescue supplies recovered.\nThe party gained experience.",
        ),
    },
    3: {
        962: (
            "Conferente\nA ordem de Dali repete o número da\nautorização legítima do cais.",
            "Clerk\nThe Dali order uses the same number\nas the lawful dock permit.",
        ),
        963: (
            "Beatrix\nEsta é a via que Garnet assinou.\nDali nunca esteve autorizado.",
            "Beatrix\nThis is the copy Garnet signed.\nShe never authorised Dali.",
        ),
        1102: (
            "Conferente\nA ordem liberava pedra para o cais.\nRepetiram o número na carga de Dali.",
            "Clerk\nThe permit was for stone at the dock.\nThey reused its number for Dali.",
        ),
        1103: (
            "Beatrix\nGuardei a via que a rainha assinou.\nSó esta traz o destino verdadeiro.",
            "Beatrix\nI kept the copy the queen signed.\nOnly this one has the true destination.",
        ),
    },
    37: {
        1240: (
            "Glin\nNo caderno, podia deixar em branco.\nQuer escrever seu nome na página?",
            "Glin\nThe notebook said you could leave it\nblank. Want to write your name in it?",
        ),
    },
}


def _replace(source: str, old: str, new: str) -> str:
    if source.count(old) != 1:
        raise ValueError(f"Trecho do Ato 3 ausente ou repetido: {old.splitlines()[0]}")
    return source.replace(old, new, 1)


def _function(source: str, name: str) -> str:
    matches = re.findall(rf"(?ms)^Function {re.escape(name)}\n.*?(?=^#HW |\Z)", source)
    if len(matches) != 1:
        raise ValueError(f"Função do Ato 3 ausente ou repetida: {name}")
    return matches[0]


def _say(text_id: int) -> str:
    return f"WindowSync( 0, 16, {text_id} )\n"


def _flash(red: int, green: int, blue: int) -> str:
    return (
        f"FadeFilter( 4, 6, -1, {red}, {green}, {blue} )\n"
        "Wait( 7 )\nFadeFilter( 4, 8, -1, 0, 0, 0 )\nWait( 9 )\n"
    )


def _workshop(source: str) -> str:
    routine = _function(source, "Region3_SpeakBTN")
    position = "            RunScriptAsync( 4, 8, 40 ) // Eiko\n"
    surge = indent(_flash(89, 42, 44), "            ")
    revised = _replace(routine, position, surge + position)
    before = indent(_say(273) + _say(274) + _say(275), "            ")
    revised = _replace(revised, before, indent(_say(1230), "            ") + before)
    return _replace(source, routine, revised)


def _supplies() -> str:
    experience = "".join(
        f"    if ( IsInParty({member}) ) {{\n"
        f"        SetCharacterExp( {member}, ( GetCharacterExp({member}) + {XP_POR_MEMBRO} ) )\n"
        "    }\n"
        for member in GRUPO_DE_DALI
    )
    return (
        f"if ( {DESARME_PAGO} == 0 ) {{\n"
        f"    set {DESARME_PAGO} = 1\n"
        f"    AddGil( {GIL_DO_RESGATE} )\n"
        f"    AddItem( {ETER}, 1 )\n"
        + experience
        + indent(_say(1235), "    ")
        + "}\n"
    )


def _heart(source: str) -> str:
    source = _replace(
        source,
        "        WindowSync( 0, 16, 633 )\n",
        indent(_say(1231) + _say(633), "        "),
    )
    decision = _function(source, "Mikoto_SpeakBTN")
    before = "        WindowSync( 0, 16, 642 )\n"
    revised = _replace(decision, before, indent(_say(1232), "        ") + before)
    source = _replace(source, decision, revised)
    memory_of_forest = (
        "if ( VARL_GenBool_13026 != 0 ) {\n"
        "    if ( VARL_GenBool_13025 != 0 ) {\n"
        + indent(_say(1233), "        ")
        + "    } else {\n"
        + indent(_say(1234), "        ")
        + "    }\n"
        "} else {\n"
        + indent(_say(660), "    ")
        + "}\n"
    )
    source = _replace(
        source, "            WindowSync( 0, 16, 660 )\n", indent(memory_of_forest, "            ")
    )
    transition = (
        "        set VARL_GenBool_13075 = 1\n"
        "        WindowSync( 0, 16, 653 )\n"
    )
    show_break = _flash(134, 121, 94) + _flash(148, 169, 182)
    battle = _function(source, "NoblemanA_SpeakBTN")
    revised = _replace(
        battle, transition, indent("set VARL_GenBool_13075 = 1\n" + show_break + _say(653), "        ")
    )
    after = "        WindowSync( 0, 16, 657 )\n"
    revised = _replace(revised, after, after + indent(_supplies(), "        "))
    return _replace(source, battle, revised)


def patch_fields(fields: dict[int, str]) -> dict[int, str]:
    """Devolve somente os dois campos cujo evento muda nesta etapa."""
    result = {}
    for field, patch in ((405, _workshop), (401, _heart)):
        source = fields[field].lstrip("\ufeff").replace("\r\n", "\n")
        if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(field)]:
            raise ValueError(f"Use o texto vigente do campo {field}")
        result[field] = patch(source)
    return result
