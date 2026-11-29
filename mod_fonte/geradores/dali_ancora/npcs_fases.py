"""Diálogos e presenças que acompanham a campanha nas áreas revisitáveis."""

import re
from pathlib import Path
from textwrap import indent


BASES = {
    1450: "ataque-vila/build-01/campo-1450.txt",
    1451: "ataque-vila/build-01/campo-1451.txt",
    2458: "contraluz-cais/build-03/campo-2458.txt",
    2850: "dali-resgate/build-01/campo-2850.txt",
    751: "resgate-burmecia/build-01/campo-751.txt",
    752: "resgate-burmecia/build-01/campo-752.txt",
    1105: "cleyra/build-01/campo-1105.txt",
    255: "floresta-ato2/build-02/campo-255.txt",
    257: "floresta-ato2/build-02/campo-257.txt",
    1507: "conde-iifa/build-01/campo-1507.txt",
    1652: "resgate-iifa/build-02/campo-1652.txt",
}
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")
YELLOW = "[C8B040][HSHD]"
RESET = "[C8C8C8][HSHD]"
MOVING = "    ifnot ( IsMovementEnabled ) {\n        return\n    }\n"
SHIP = ("( General_ScenarioCounter >= 12060 ) && ( VARL_GenBool_13034 != 0 )"
        " && ( ( General_FieldEntrance == 693 ) || ( General_FieldEntrance == 694 ) )")
CLEYRA = ("( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13034 != 0 )"
          " && ( VARL_GenBool_13040 != 0 )")
IIFA = ("( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13034 != 0 ) && ( VARL_GenBool_13043 != 0 )"
        " && ( ( VARL_GenBool_13044 != 0 ) || ( VARL_GenBool_13045 != 0 ) ) && ( VARL_GenBool_13047 != 0 )")


def _flag(number: int) -> str:
    return f"VARL_GenBool_{number} != 0"


def _say(number: int, *, window: str = "WindowSync( 0, 16, {} )") -> str:
    return window.format(number) + "\n"


def _block(condition: str, body: str, fallback: str = "") -> str:
    lines = f"if ( {condition} ) {{\n" + indent(body, "    ")
    if fallback:
        lines += "} else {\n" + indent(fallback, "    ")
    return lines + "}\n"


def _phases(cases: tuple[tuple[int, int], ...], fallback: int, *,
            window: str = "WindowSync( 0, 16, {} )") -> str:
    body = _say(fallback, window=window)
    for flag, number in reversed(cases):
        body = _block(_flag(flag), _say(number, window=window), body)
    return body


def _once(source: str, cue: str, replacement: str) -> str:
    if source.count(cue) != 1:
        raise ValueError(f"Trecho de diálogo ausente ou repetido {cue.splitlines()[0]!r}")
    return source.replace(cue, replacement, 1)


def _function(source: str, name: str) -> str:
    found = re.findall(rf"(?ms)^Function {re.escape(name)}\n.*?(?=^#HW |\Z)", source)
    if len(found) != 1:
        raise ValueError(f"A função {name} precisa ser única no escopo")
    return found[0]


def _entry(source: str, number: int) -> str:
    found = re.findall(rf"(?ms)^#HW newentry {number}\b.*?(?=^#HW newentry |\Z)", source)
    if len(found) != 1:
        raise ValueError(f"Esperada apenas a entrada {number}")
    return found[0]


def _in_function(source: str, name: str, cue: str, replacement: str) -> str:
    routine = _function(source, name)
    return _once(source, routine, _once(routine, cue, replacement))


def _locked_speech(body: str) -> str:
    return ("ifnot ( IsMovementEnabled ) {\n    return\n}\nDisableMove(  )\nDisableMenu(  )\n" + body
            + "EnableMenu(  )\nEnableMove(  )\nreturn\n")


def _ship_actor(source: str, actor: str, cases: tuple[tuple[int, int], ...], fallback: int, radius: int) -> str:
    init, speak = f"{actor}_Init", f"{actor}_SpeakBTN"
    original = f"        SetObjectLogicalSize( {radius}, 0, 0 )\n"
    source = _in_function(source, init, original, f"        SetObjectLogicalSize( {radius}, 18, 27 )\n")
    source = _in_function(source, init, "        SetObjectFlags( 9 )\n", "        SetObjectFlags( 5 )\n")
    guard = indent(_block(SHIP, "return\n"), "    ")
    speech = _locked_speech(_phases(cases, fallback, window="WindowSync( 0, 128, {} )"))
    return _in_function(source, speak, guard, indent(_block(SHIP, speech), "    "))


def _ship(source: str) -> str:
    source = _ship_actor(source, "Erin", ((13077, 808), (13070, 807), (13066, 806), (13063, 805),
                                          (13043, 804), (13041, 803), (13040, 802), (13038, 801)), 800, 12)
    source = _ship_actor(source, "Eiko", ((13077, 817), (13070, 816), (13065, 815), (13063, 814),
                                          (13045, 813), (13044, 812), (13043, 811)), 810, 20)
    source = _ship_actor(source, "Dagger", ((13077, 824), (13066, 823), (13063, 822), (13045, 821)), 820, 20)
    # Later menus use the existing choice indexes and the existing sail/return branches.
    prompt = "                    WindowSync( 0, 16, 308 )\n"
    updated = _phases(((13077, 828), (13070, 827), (13066, 826), (13065, 825)), 308)
    return _in_function(source, "Sailor_SpeakBTN", prompt, indent(updated, "                    "))


def _village_entry(source: str) -> str:
    # The departure is a cutscene. Update the giver's farewell in place, so it is seen even on a straight run.
    match = re.search(r"(?m)^        WindowSyncEx\( 3, 0, 128, 365 \)[^\n]*\n", source)
    if match is None:
        raise ValueError("Faltou a despedida no primeiro mapa da vila")
    source = _once(source, match[0], "        WindowSyncEx( 3, 0, 128, 800 ) // Mago do chocobo\n")
    speaker = _function(source, "Black_MageA_SpeakBTN")
    start = "( General_ScenarioCounter >= 12000 ) && ( General_ScenarioCounter < 12010 ) && ( General_FieldEntrance != 500 )"
    lines = _block(start, _locked_speech(_say(801, window="WindowSync( 0, 128, {} )")))
    return _once(source, speaker, _once(speaker, MOVING, MOVING + indent(lines, "    ")))


def _village_square(source: str) -> str:
    times = ((13077, 807), (13070, 806), (13066, 805), (13064, 804))
    legacy = "            WindowSync( 0, 16, 560 )\n            WindowSync( 0, 16, 563 )\n"
    updated = _phases(times, 560)
    # Preserve the original clue until leaving for Dali.
    updated += _block("VARL_GenBool_13064 == 0", _say(563))
    source = _once(source, legacy, indent(updated, "            "))
    child = "        WindowSync( 0, 16, 538 )\n"
    return _once(source, child, indent(_phases(((13061, 803),), 802), "        "))


def _wharf(source: str) -> str:
    cue = "        WindowSync( 4, 128, 280 )\n"
    states = ((13077, 804), (13027, 803), (13063, 802), (13058, 801))
    return _in_function(source, "Vidraceiro_SpeakBTN", cue, indent(_phases(states, 800, window="WindowSync( 4, 128, {} )"), "        "))


def _burmecia_street(source: str) -> str:
    cue = "            WindowSync( 0, 128, 361 )\n"
    return _once(source, cue, indent(_phases(((13077, 804), (13063, 803), (13040, 802), (13039, 801)),
                                             800, window="WindowSync( 0, 128, {} )"), "            "))


def _burmecia_healed(source: str) -> str:
    cue = "            WindowSyncEx( 12, 0, 128, 381 )\n"
    return _once(source, cue, indent(_phases(((13077, 808), (13063, 807), (13040, 806)),
                                             805, window="WindowSyncEx( 12, 0, 128, {} )"), "            "))


def _cleyra(source: str) -> str:
    cue = "        InitObject( 35, 0 ) // Vivi\n"
    source = _once(source, cue, cue + "        InitObject( 17, 0 ) // Cuidador do mirante\n")
    entry = _entry(source, 17)
    changed = _in_function(entry, "Cleyran_Priest_Loop", "Function Cleyran_Priest_Loop\n",
                           "Function Cleyran_Priest_Loop\n" + indent(_block(CLEYRA, "return\n"), "    "))
    changed = _in_function(changed, "Cleyran_Priest_Init", "    SetHeadFocusMask( 0, 65 )\n",
                           "    SetHeadFocusMask( 0, 65 )\n" + indent(_block(CLEYRA, "SetObjectFlags( 5 )\nSetPathing( 1 )\n"), "    "))
    dialogue = _locked_speech(_phases(((13077, 803), (13063, 802), (13041, 801)), 800, window="WindowSync( 0, 128, {} )"))
    speech = "#HW newfunction 3\nFunction Cleyran_Priest_SpeakBTN\n" + indent(_block(CLEYRA, dialogue), "    ") + "    return\n\n"
    return _once(source, entry, changed.rstrip() + "\n\n" + speech)


def _forest_river(source: str) -> str:
    cue = "                    EnableDialogChoices( 31, 0 )\n                    WindowSync( 0, 16, 311 )\n"
    lines = _block(_flag(13043), _phases(((13077, 801),), 800))
    return _once(source, cue, indent(lines, "                    ") + cue)


def _forest_ygg(source: str) -> str:
    cue = "            WindowSync( 0, 16, 350 )\n"
    rows = _phases(((13077, 804), (13063, 803), (13045, 802)), 350)
    return _once(source, cue, indent(rows, "            "))


def _conde(source: str) -> str:
    cue = "            WindowSync( 0, 16, 436 )\n"
    stages = ((13077, 802), (13063, 801), (13045, 800))
    return _in_function(source, "Conde_HighPriest_SpeakBTN", cue, indent(_phases(stages, 436), "            "))


def _iifa(source: str) -> str:
    cue = "            WindowSync( 0, 16, 417 )\n"
    source = _in_function(source, "Moogle_Book_SpeakBTN", cue, "            WindowSync( 0, 16, 800 )\n")
    # After Alexandria, Zidane waits elsewhere. Eiko is the contact on later returns to the roots.
    cue = "        InitObject( 8, 0 ) // Zidane\n"
    was_rescued = "( VARL_GenBool_13045 != 0 ) && ( VARL_GenBool_13056 != 0 )"
    source = _once(source, cue, indent(_block(f"!( {was_rescued} )", "InitObject( 8, 0 ) // Zidane\n"), "        "))
    source = _in_function(source, "Eiko_Init", "        SetObjectFlags( 9 )\n", "        SetObjectFlags( 5 )\n")
    lines = _phases(((13077, 804), (13063, 803), (13045, 802)), 801, window="WindowSync( 0, 128, {} )")
    body = indent(_block(IIFA, _locked_speech(lines)), "    ")
    # PC6 is last in this field. Insert after its functions, like the existing animation slot 45.
    role = re.split(r"(?m)^#HW newentry ", source)[-1]
    if not role.startswith("PC6\n") or re.search(r"(?m)^#HW newfunction 3\b", role):
        raise ValueError("Esperada Eiko na última entrada sem uma fala existente em Iifa")
    return (source.rstrip() + "\n\n\n#HW newfunction 3\nFunction Eiko_SpeakBTN\n" + body + "    return\n")


def patch_npc_fields(workspace: Path) -> dict[int, str]:
    """Aplique sobre os exports de campo de cada etapa ativa da campanha."""
    edits = (_village_entry, _village_square, _wharf, _ship, _burmecia_street, _burmecia_healed,
             _cleyra, _forest_river, _forest_ygg, _conde, _iifa)
    output = {}
    for (field, relative), apply in zip(BASES.items(), edits, strict=True):
        text = (workspace / relative).read_text(encoding="utf-8-sig")
        if re.findall(r"(?m)^#HW fileid (\d+)\b", text) != [str(field)]:
            raise ValueError(f"Use um export que contenha apenas o campo {field}")
        output[field] = apply(text)
    return output


def _mark(text: str) -> str:
    return re.sub(r"\{([^{}]+)\}", rf"{YELLOW}\1{RESET}", text)


def _text(*pairs: tuple[str, str], start: int = 800) -> dict[int, tuple[str, str]]:
    return dict(enumerate(pairs, start=start))


DIALOGUES = {
    37: _text(
        ("Mago do chocobo\nPus pão e água na sua bolsa.\nSe cansar, pare. A aula pode esperar.",
         "Chocobo keeper\nI put bread and water in your bag.\nRest if you need to. Class can wait."),
        ("Mago negro\nSe o {cristal} vibrar na estrada, pare\num pouco pra ouvir a Mikoto.",
         "Black mage\nIf your {crystal} shakes on the road,\nstop a moment to listen to Mikoto."),
        ("Aluno\nAinda lembro de três estrelas.\nTomara que hoje a aula tenha quatro.",
         "Student\nI still remember three stars.\nI hope we get four in today's lesson."),
        ("Aluno\nVamos guardar seu lugar na roda.\nAquele perto do lampião.",
         "Student\nWe'll save your place in the circle.\nThe one by the lantern."),
        ("Mikoto\nO moinho leva à oficina. Escute\nantes de abrir o que encontrar.",
         "Mikoto\nThe windmill leads to the workshop.\nListen before opening anything."),
        ("Mikoto\nUm dos pequenos já saiu. Deixei\nágua pronta para os outros.",
         "Mikoto\nOne of the children is out. I have\nwater ready for the others."),
        ("Mikoto\nO ar volta a circular em Dali.\nAinda precisamos abrir as cápsulas.",
         "Mikoto\nAir is flowing again in Dali.\nThe pods still have to be opened."),
        ("Mikoto\nReacendi os lampiões da clareira.\nTem lugar para todos na roda.",
         "Mikoto\nI lit the lamps in the clearing.\nThere's room in the circle for everyone."),
    ),
    946: _text(
        ("Vidraceiro\nO vidro só revela os riscos\nquando a luz vem de lado.",
         "Glassmaker\nThe glass shows the scratches\nwhen the light comes from the side."),
        ("Vidraceiro\nAgora pedem ordem selada até\npara descarregar areia do cais.",
         "Glassmaker\nNow they want a sealed order\njust to unload sand at the docks."),
        ("Vidraceiro\nSeparei vigias para o cais.\nPor aqui também passam notícias.",
         "Glassmaker\nWe've posted watchers at the docks.\nNews passes through here too."),
        ("Vidraceiro\nO vidro fez aparecer a escrita?\nPodem ficar com ele.",
         "Glassmaker\nDid the glass bring out the writing?\nGo on and keep it."),
        ("Vidraceiro\nSeparei vidro pros lampiões da vila.\nEles vão precisar de luz.",
         "Glassmaker\nI set glass aside for the village lamps.\nThey'll need some light."),
    ),
    77: _text(
        ("Sentinela de Burmecia\nNarel saiu da escada. Freya ainda\nprecisa de ajuda na obra escavada.",
         "Burmecian sentry\nNarel is off the stairs. Freya still\nneeds help at the excavation."),
        ("Sentinela de Burmecia\nO escavador parou. Freya espera\nnotícias do que acharam lá dentro.",
         "Burmecian sentry\nThe excavator has stopped. Freya's\nwaiting for news of what you found."),
        ("Sentinela de Burmecia\nMarquei os degraus soltos. Pode\npassar pelo centro da escada.",
         "Burmecian sentry\nI marked the loose steps. You can\nwalk down the middle of the stairs."),
        ("Sentinela de Burmecia\nA Freya mandou mensageiros em dupla.\nDesta vez, vigiam a retaguarda.",
         "Burmecian sentry\nFreya sent the messengers in pairs.\nThis time they watch each other's backs."),
        ("Sentinela de Burmecia\nAbrimos o salão seco para receber\nquem voltar de Dali.",
         "Burmecian sentry\nWe opened the dry hall for anyone\ncoming back from Dali."),
        ("Narel\nJá consigo ficar em pé sem apoio.\nDiga ao Glin que me lembrei dele.",
         "Narel\nI can stand without help now.\nTell Glin I remembered him."),
        ("Narel\nO braço já firma o escudo. A gente\npode reabrir a passagem.",
         "Narel\nMy arm can hold a shield again.\nWe can reopen the passage."),
        ("Narel\nA Freya me pôs no posto do sino.\nAgora eu aviso quando alguém chega.",
         "Narel\nFreya put me on bell duty. Now\nI can tell people when someone arrives."),
        ("Narel\nSe os pequenos precisarem de ajuda,\nchamem. Eu conheço um bom curandeiro.",
         "Narel\nCall if the little ones need help.\nI know a good healer."),
    ),
    290: _text(
        ("Cuidador do mirante\nVi uma armadura subir para o\n{mirante}. A areia não cobriu os passos.",
         "Lookout keeper\nI saw someone in armour head to\nthe {lookout}. Sand never hid the tracks."),
        ("Cuidador do mirante\nA armadura desceu com a areia.\nTapei a brecha por onde ela passou.",
         "Lookout keeper\nThe armoured one left with the sand.\nI sealed the breach they went through."),
        ("Cuidador do mirante\nO vento baixou. Vou separar tecido\npara quem perdeu casa na vila.",
         "Lookout keeper\nThe wind's eased. I'll put cloth aside\nfor those who lost homes in the village."),
        ("Cuidador do mirante\nJá dá para ouvir passos novamente.\nDeixei um sino tocando lá em cima.",
         "Lookout keeper\nWe can hear footsteps again.\nI left a bell ringing up there."),
    ),
    4: _text(
        ("Tratadora\nA água chegou às mudas que vocês\ntiraram do rio. A {passarela} firmou.",
         "Caretaker\nWater reached the saplings you saved.\nThe {footbridge} is steady."),
        ("Tratadora\nPlantei mudas para as crianças.\nUm dia elas voltam para escolher uma.",
         "Caretaker\nI planted saplings for the children.\nThey can come and pick one someday."),
        ("Ygg\nO pulso de Iifa alcançou estas raízes.\nDesta vez ele trouxe alguém de volta.",
         "Ygg\nIifa's pulse reached these roots.\nThis time it brought someone back."),
        ("Ygg\nA vila sentiu o golpe. A raiz ainda\npode ganhar tempo para quem o pede.",
         "Ygg\nThe village felt the blow. The root\ncan still buy time for those who ask."),
        ("Ygg\nAs raízes reconhecem o caminho dos\npequenos. Hoje a seiva corre mais calma.",
         "Ygg\nThe roots know the children's way.\nThe sap is flowing more calmly today."),
    ),
    32: _text(
        ("Anão da nascente\nA água está clara. Mandamos o\nprimeiro balde à feira esta manhã.",
         "Spring keeper\nThe water's clear. We sent the first\nbucket to market this morning."),
        ("Anão da nascente\nHá baldes limpos no {ponto de pouso}\npara levar de volta à vila.",
         "Spring keeper\nThere are clean buckets at the {landing}\nto take back to the village."),
        ("Anão da nascente\nReservei água limpa pra quem voltar\nda fábrica. Tem o bastante.",
         "Spring keeper\nI put clean water aside for those\nreturning from the factory. There's plenty."),
    ),
    738: _text(
        ("[ZDNE]\nAinda sinto o pulso na mão.", "[ZDNE]\nI can still feel the pulse in my hand."),
        ("[EIKO]\nA raiz está vibrando. Preciso chegar\nperto do Vivi pra entender o pulso.",
         "[EIKO]\nThe root's humming. I need to get\nclose to Vivi to read the pulse."),
        ("[EIKO]\nIifa ajudou a acordar você.\nA {saída} fica depois das raízes baixas.",
         "[EIKO]\nIifa helped wake you. Keep past\nthe low roots to find the {exit}."),
        ("[EIKO]\nA Raiz ainda pode ganhar tempo.\nÉ hora de voltar com o Cid.",
         "[EIKO]\nThe Root can still buy us time.\nLet's get back to Cid."),
        ("[EIKO]\nO pulso acalmou. Agora dá pra ouvir\na água correndo sob as raízes.",
         "[EIKO]\nThe pulse has settled. Now we can\nhear the water running under the roots."),
    ),
    186: {
        **_text(
            ("Glin\nNa caverna eu olhava pro chão.\nAqui em cima é difícil escolher onde.",
             "Glin\nIn the cave I watched my feet.\nUp here I don't know where to look."),
            ("Glin\nNarel levantou depois da Cura.\nEu tinha medo de apertar demais.",
             "Glin\nNarel stood up after the Cure.\nI was scared of pressing too hard."),
            ("Glin\nO Narel me chamou pelo nome.\nEu queria ouvir ele dizer de novo.",
             "Glin\nNarel called me by my name.\nI'd like to hear him say it again."),
            ("Glin\nEle ficou com a areia. Ainda assim,\nouvi a voz dele mudar por um instante.",
             "Glin\nHe took the sand. I still heard\nhis voice change for a moment."),
            ("Glin\nUma muda pegou na margem. Dá\npara ver daqui se eu subir num caixote.",
             "Glin\nA sapling took root by the river.\nI can see it if I stand on a crate."),
            ("Glin\nOs pequenos guardaram meu lugar\nna roda. Vou guardar o deles agora.",
             "Glin\nThe children saved my place in the\ncircle. I'll save theirs now."),
            ("Glin\nO primeiro aluno contou quando saiu.\nDesta vez fui eu que escutei.",
             "Glin\nThe first student counted as he left.\nThis time I was the one listening."),
            ("Glin\nTem ar nas outras cápsulas. Dá\npra ouvir uma voz entre os tubos.",
             "Glin\nThere's air in the other pods.\nYou can hear a voice through the pipes."),
            ("Glin\nQuero refazer a roda da aula.\nAgora sei deixar espaço para todos.",
             "Glin\nI'd like to put the lesson circle\nback together. I'll leave room for all."),
        ),
        **_text(
            ("[EIKO]\nFalemos com {Cid} primeiro.\nEle conhece o rumo de Burmecia.",
             "[EIKO]\nTalk to {Cid} first.\nHe knows the way to Burmecia."),
            ("[EIKO]\nAs raízes puxam o cristal.\nYgg nos mandou procurar a fonte.",
             "[EIKO]\nThe roots pull the crystal.\nYgg sent us to find the spring."),
            ("[EIKO]\nEu preciso chegar às raízes de {Iifa}.\nO pulso dele está muito fraco.",
             "[EIKO]\nI need to reach {Iifa}'s roots.\nHis pulse is very weak."),
            ("[EIKO]\nEm Iifa, a árvore amplificou o pulso.\nSe sua mão pesar, me avise.",
             "[EIKO]\nIifa made the pulse stronger.\nTell me if your hand gets heavy."),
            ("[EIKO]\nO moinho é a entrada. Se vir uma\ncápsula, procura o desvio primeiro.",
             "[EIKO]\nThe windmill's our entrance. Look\nfor a bypass when you see a pod."),
            ("[EIKO]\nCarbuncle mostrou a passagem.\nEla começa atrás dos dutos.",
             "[EIKO]\nCarbuncle showed us the passage.\nIt begins behind the pipes."),
            ("[EIKO]\nO ar voltou às cápsulas. Agora\nprecisamos do {Coração da Âncora}.",
             "[EIKO]\nAir's back in the pods. Now\nwe need the {Heart of the Anchor}."),
            ("[EIKO]\nJá posso ouvir os pequenos\nsem contar o tempo entre as vozes.",
             "[EIKO]\nI can listen to the kids without\ncounting the time between their voices."),
            start=810,
        ),
        **_text(
            ("[QUIN]\nQuina guardou bolinho.\nViagem longa pede dois bolinhos.",
             "[QUIN]\nQuina saved dumpling.\nLong trip needs two dumplings."),
            ("[QUIN]\nQuina lembra do peso do Vivi.\nHoje Vivi carrega a própria sopa.",
             "[QUIN]\nQuina remembers Vivi's weight.\nToday Vivi carries own soup."),
            ("[QUIN]\nQuina faz sopa para a volta.\nCriança pode escolher o tempero.",
             "[QUIN]\nQuina makes soup for return.\nChildren choose seasoning."),
            ("[QUIN]\nPrimeiro pequeno gosta de caldo.\nQuina ainda pergunta pros outros.",
             "[QUIN]\nFirst little one likes soup.\nQuina still asks the others."),
            ("[QUIN]\nPorção pra cada um. Quem quiser\nmais chama Quina pelo nome.",
             "[QUIN]\nOne bowl each. For more,\ncall Quina by name."),
            start=820,
        ),
    },
}


SHIP_PROMPTS = _text(
    ("Cid\nA passagem fica atrás dos dutos.\nAinda podemos voltar por {Dali}.",
     "Cid\nThe passage is behind the pipes.\nWe can still go back through {Dali}."),
    ("Cid\nO primeiro aluno saiu.\nO moinho ainda dá acesso aos outros.",
     "Cid\nThe first child is out. The windmill\nstill gets you to the others."),
    ("Cid\nO ar voltou às cápsulas.\nVamos ao {Coração da Âncora}.",
     "Cid\nAir is flowing in the pods again.\nLet's reach the {Heart of the Anchor}."),
    ("Cid\nOs pequenos estão livres. Posso\nlevar vocês a Dali ou de volta à vila.",
     "Cid\nThe children are free. I can take\nyou to Dali or back to the village."),
    start=825,
)


def npc_phase_text() -> str:
    rows = ["#HW filetype TEXT", ""]
    for bank, messages in DIALOGUES.items():
        prompts = SHIP_PROMPTS if bank == 186 else {}
        rows.append(f"#HW fileid {bank}")
        for number, (pt, en) in (messages | prompts).items():
            rows.append(f"#HW text {number}")
            for language in LANGUAGES:
                rows.append(f"#HW language {language}")
                line = _mark(pt if language == "us" else en)
                if number in prompts:
                    labels = ("Voltar a Dali", "Revisitar a vila", "Ver destinos anteriores", "Ficar na nave") if language == "us" else (
                        "Return to Dali", "Revisit the village", "See earlier destinations", "Stay aboard")
                    choices = "\n".join(f"[MOVE=18,0]{label}" for label in labels)
                    rows.append(f"[STRT=244,8][PCHC=4,3][IMME]{line}\n[CHOO]{choices}")
                else:
                    rows.append(f"[STRT=242,{len(line.splitlines())}][FLIM]{line}")
                rows.append("")
    return "\n".join(rows)
