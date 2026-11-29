"""Retomada de Alexandria durante o primeiro resgate em Dali."""

from textwrap import indent

from fim_ato3 import (
    BEATRIX, CHECK, CLERK, GARNET, LANGUAGES, LOCK, STEINER,
    _actor, _arrange, _entry, _event, _gold, _guard, _intro, _once, _say, _scene, _transfer,
)


CAPSULES, TOWER, COURT = FIELDS = (402, 1820, 151)
DALI_DOOR, TOWER_DOOR, COURT_DOOR = 737, 743, 744
STARTED, REUNITED, RETAKEN, DALI_BRIEFED = (
    "VARL_GenBool_13100", "VARL_GenBool_13101", "VARL_GenBool_13102", "VARL_GenBool_13106",
)
ZIDANE = (98, 93, 200, 25, 38, 40, 41)
GUARD = (20, 87, 1921, 1920, 1924, 1926, 1918)

WORDS = {
    50: {
        1100: ("[EIKO]\nEu fico com ele. Se em Alexandria\njá estiverem na torre...",
               "[EIKO]\nI'll stay with him. If our friends\nhave made it to the tower..."),
        1101: ("[VIVI]\nZidane disse que ninguém mais\nia sumir sem avisar.",
               "[VIVI]\nZidane said no one would disappear\nwithout telling us again."),
        1102: ("[EIKO]\nA guarda já levou a notícia ao Cid.\nA rainha está livre.",
               "[EIKO]\nThe guard got word to Cid.\nThe queen is free."),
        1103: (f"[EIKO]\nZidane vem por cima. A gente entra\npor aqui. Abra a {_gold('passagem')}, Vivi.",
               f"[EIKO]\nZidane is coming from above. We'll\ngo this way. Open the {_gold('passage')}, Vivi."),
    },
    88: {
        1100: (f"Enquanto isso, em Alexandria...\nEncontre {_gold('Garnet')} na Torre Oeste.",
               f"Meanwhile, in Alexandria...\nFind {_gold('Garnet')} in the West Tower."),
        1101: ("[ZDNE]\nAmarant ficou no ancoradouro.\nO Baku ainda está no terceiro ato.",
               "[ZDNE]\nAmarant's at the landing.\nBaku's still on the third act."),
        1102: ("[ZDNE]\nGarnet?",
               "[ZDNE]\nGarnet?"),
        1103: ("Garnet\nEu reconheci o seu passo. Depois\nachei que era só vontade de ouvir.",
               "Garnet\nI knew your footsteps. Then I thought\nI was just hoping to hear them."),
        1104: ("[ZDNE]\nO da bota direita é mais alto.\nAinda tem um pedaço de Iifa nela.",
               "[ZDNE]\nThe right boot's louder.\nThere's still a bit of Iifa in it."),
        1105: ("Garnet\nEntão tire a bota antes de pisar\nno tapete da sala do trono.",
               "Garnet\nThen take it off before you tread\non the throne room carpet."),
        1106: ("Garnet\nO Duque usou meu selo para prender\npessoas. Quero ouvir quem viu.",
               "Garnet\nThe Duke used my seal to lock people\nup. I want to hear from a witness."),
        1107: ("[ZDNE]\nA Beatrix trouxe o conferente.\nEles esperam lá embaixo.",
               "[ZDNE]\nBeatrix brought the clerk.\nThey're waiting downstairs."),
        1108: ("Garnet\nEntão vem. Quero que nos vejam\ndescer pela escada da frente.",
               "Garnet\nCome with me. I want them to see us\ncome down the main stairs."),
    },
    3: {
        1100: (f"[STNR]\nA guarda espera. Fale com {_gold('Garnet')}\npara que todos ouçam o conferente.",
               f"[STNR]\nThe guard is waiting. Speak to\n{_gold('Garnet')} so they can hear the clerk."),
        1101: ("Garnet\nPode falar. Pedi que ninguém aqui\ndê ordens até o senhor terminar.",
               "Garnet\nGo ahead. I've asked everyone here\nto hold their orders until you're done."),
        1102: ("Conferente\nVi o intendente trocar as etiquetas.\nO minério do cais foi levado a Dali.",
               "Clerk\nI saw the quartermaster switch labels.\nThe ore for the docks went to Dali."),
        1103: ("Beatrix\nEsta é a cópia que guardei. Fui eu\nquem atendeu à primeira ordem.",
               "Beatrix\nI kept this copy. I was the one\nwho carried out the first order."),
        1104: ("Beatrix\nO selo parecia certo. Eu devia ter\nperguntado de quem era a ordem.",
               "Beatrix\nThe seal looked right. I should\nhave asked who gave the order."),
        1105: ("Conferente\nAqui consta a partida do Duque.\nEmbarcou para Dali esta manhã.",
               "Clerk\nHere is the Duke's departure record.\nHe left for Dali this morning."),
        1106: ("Guarda\nMandaram que eu vigiasse a torre.\nAgora sei quem mandei calar.",
               "Guard\nI was ordered to watch the tower.\nNow I know whom I made keep quiet."),
        1107: (f"Garnet\nEntregue as chaves à Beatrix. Toque\no {_gold('sino')} e abra a rota de socorro.",
               f"Garnet\nGive Beatrix the keys. Ring the\n{_gold('bell')} and open the relief route."),
        1108: ("Guarda\nSim, Majestade. A guarda responde\nà generala Beatrix.",
               "Guard\nYes, Your Majesty. The guard answers\nto General Beatrix."),
        1109: ("Beatrix\nA primeira escolta vai levar remédios.\nGuarde uma cópia para as cidades.",
               "Beatrix\nOur first escort will carry medicine.\nKeep a copy for the cities."),
        1110: ("Garnet\nSteiner, dê o sinal à nave do Cid.\nEm Dali ainda tem gente esperando.",
               "Garnet\nSteiner, signal Cid's ship.\nThere are people waiting in Dali."),
        1111: ("[ZDNE]\nO Vivi vai querer saber quem ficou\npara ouvir o sino. Vamos contar.",
               "[ZDNE]\nVivi will want to know who stayed\nto hear the bell. Let's tell him."),
        1112: ("Conferente\nDeixei a cópia aberta na página\nda primeira carga.",
               "Clerk\nI left the copy open\nat the first shipment."),
        1113: ("Guarda\nQuero ouvir o conferente.\nDesta vez eu espero.",
               "Guard\nI want to hear the clerk.\nThis time I'll wait."),
        1114: ("Beatrix\nTenho a cópia comigo.\nQue a rainha ouça a verdade inteira.",
               "Beatrix\nI have the copy with me.\nThe queen should hear all of it."),
        1115: (f"Conferente\nA escolta levou uma armadura com\n{_gold('quatro encaixes')}. Eu vi embarcar.",
               f"Clerk\nHis escort loaded armour with\n{_gold('four fittings')}. I saw them load it."),
    },
}


def alexandria_text() -> str:
    out = ["#HW filetype TEXT", ""]
    for bank, rows in WORDS.items():
        out.append(f"#HW fileid {bank}")
        for number, (portuguese, english) in rows.items():
            out.append(f"#HW text {number}")
            for language in LANGUAGES:
                line = portuguese if language == "us" else english
                out += [f"#HW language {language}", f"[STRT=248,{len(line.splitlines())}][FLIM]{line}", ""]
    return "\n".join(out)


def _campaign_scene(entrance: int, stage: str) -> str:
    return (f"( General_ScenarioCounter >= 12070 ) && ( {STARTED} != 0 )"
            f" && ( {stage} ) && ( ( General_FieldEntrance == {entrance} )"
            " || ( General_FieldEntrance == 10000 ) )")


# Field characters change for this interlude while Dali's battle party stays intact.
FIELD_CONTROL = ("set VAR_GlobBool_159 = 1\nset VAR_GlobBool_158 = 1\n"
                 "SetTriangleFlagMask( 255 )\nEnableMove(  )\nreturn\n")


def _opening(source: str, mode: str, scene: str) -> str:
    control = "    SetControlDirection( -12, 0 )\n"
    return _once(source, control, control + indent(_guard(mode, scene), "    "))


def _lead(source: str, slot: str, actor: str, position: tuple[int, ...], mode: str) -> str:
    zidane = _actor(ZIDANE, *position, lead=True, speak=False).replace(
        "SetInactiveAnimation( 912 )", "SetInactiveAnimation( 54 )",
    )
    source = _intro(source, slot, actor + "_Init", mode, zidane)
    return _intro(source, slot, actor + "_Loop", mode, "return\n")


def _dali(source: str) -> str:
    door = _entry(source, "9")
    before_transfer = (
        "        set VAR_GlobBool_162 = 1\n"
        "        set VAR_GlobBool_163 = 1\n"
        "        CalculateExitPosition(  )\n"
        "        ExitField(  )\n"
        "        DisableMove(  )\n"
        "        DisableMenu(  )\n"
        "        set VAR_GlobBool_158 = 0\n"
        "        SetTriangleFlagMask( 127 )\n"
        "        PreloadField( 5, 400 )\n"
    )
    ready = (f"( {RETAKEN} == 0 ) && ( VARL_GenBool_13057 != 0 ) && ( VARL_GenBool_13058 != 0 )"
             " && ( VARL_GenBool_13069 == 0 ) && ( VARL_GenBool_13077 == 0 )")
    interlude = _say(1100, 1101) + f"set {STARTED} = 1\n" + _transfer(TOWER, TOWER_DOOR)
    door_update = indent(_guard(ready, interlude), "        ") + before_transfer
    source = _once(source, door, _once(door, before_transfer, door_update))
    resume = "        if ( VARL_GenBool_13067 == 0 ) {\n"
    return _once(source, resume, indent(_guard(
        f"( {RETAKEN} != 0 ) && ( General_FieldEntrance == {DALI_DOOR} )"
        f" && ( {DALI_BRIEFED} == 0 ) && ( VARL_GenBool_13069 == 0 )",
        _say(1102, 1103) + f"set {DALI_BRIEFED} = 1\n",
    ), "        ") + resume)


def _tower(source: str) -> str:
    mode = _campaign_scene(TOWER_DOOR, f"{REUNITED} == 0")
    source = _opening(source, mode, _scene((5, 1), 137) + _say(1100, 1101) + FIELD_CONTROL)
    source = _lead(source, "PC0", "Zidane", (330, 0, -3200, 64), mode)
    source = _arrange(source, (("1", "Code1", GARNET, (1040, 0, -3210, 192), False, True),), mode)
    reunion = (_say(1102) + "Wait( 24 )\n" + _say(1103, 1104, 1105, 1106, 1107, 1108)
               + f"set {REUNITED} = 1\n" + _transfer(COURT, COURT_DOOR))
    return _event(source, "1", "Code1_SpeakBTN", 3, mode, CHECK + LOCK + reunion)


def _court(source: str) -> str:
    stage = f"( {REUNITED} != 0 ) && ( {RETAKEN} == 0 )"
    mode = _campaign_scene(COURT_DOOR, stage)
    source = _opening(source, mode, _scene((5, 4, 17, 12, 1, 7), 27, camera=1) + _say(1100) + FIELD_CONTROL)
    source = _lead(source, "5", "Thorn", (0, -7740, -9240, 0), mode)
    cast = (
        ("4", "Zorn", GARNET, (400, -7740, -9550, 185), False, True),
        ("PC11", "Beatrix", BEATRIX, (610, -7740, -9390, 128), False, True),
        ("PC3", "Steiner", STEINER, (-610, -7740, -9390, 128), False, False),
        ("1", "Code1", CLERK, (-350, -7740, -9220, 20), False, True),
        ("7", "Alexandrian_SoldierB", GUARD, (-600, -7740, -9525, 35), False, True),
    )
    source = _arrange(source, cast, mode)
    bell = "RunSoundCode3( 53248, 1313, 0, -108, 95 )\nWait( 24 )\n"
    hearing = (_say(1101, 1102, 1103, 1104, 1105, 1115, 1106, 1107, 1108) + bell + _say(1109, 1110, 1111)
               + f"set {RETAKEN} = 1\n" + _transfer(CAPSULES, DALI_DOOR))
    source = _event(source, "4", "Zorn_SpeakBTN", 3, mode, CHECK + LOCK + hearing)
    for slot, actor, number in (
        ("1", "Code1", 1112), ("7", "Alexandrian_SoldierB", 1113), ("PC11", "Beatrix", 1114),
    ):
        source = _event(source, slot, actor + "_SpeakBTN", 3, mode, CHECK + LOCK + _say(number) + FIELD_CONTROL)
    return source


def patch_alexandria(source: str, field: int) -> str:
    return {CAPSULES: _dali, TOWER: _tower, COURT: _court}[field](source)
