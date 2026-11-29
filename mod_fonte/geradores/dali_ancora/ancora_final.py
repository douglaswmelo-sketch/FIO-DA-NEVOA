"""Liga o núcleo ao Coração da Âncora e encena o resgate dos alunos de Dali."""

import re
from textwrap import indent


NUCLEUS, ANCHOR = 400, 401
ANCHOR_ENTRANCE, NUCLEUS_RETURN = 738, 739
MEMORY = "VARL_GenBool_13074"
DISARMED = "VARL_GenBool_13075"
CIRCUIT = "VARL_GenBool_13076"
FREED = "VARL_GenBool_13077"
PREPARED = "VARL_GenBool_13078"
ROOT_SHARD = "ConvertKeyItemId(1006)"
STORY = (
    "( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13063 != 0 )"
    " && ( VARL_GenBool_13064 != 0 ) && ( VARL_GenBool_13065 != 0 )"
    " && ( VARL_GenBool_13029 != 0 ) && ( VARL_GenBool_13030 == 0 ) && ( VARL_GenBool_13031 == 0 )"
    " && ( VARL_GenBool_13066 != 0 ) && ( VARL_GenBool_13068 != 0 )"
)
READY = f"{STORY} && ( VARL_GenBool_13069 != 0 ) && ( VARL_GenBool_13070 != 0 )"
ACTIVE = f"{READY} && ( General_FieldEntrance == {ANCHOR_ENTRANCE} )"
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")


def _gold(text: str) -> str:
    return f"[C8B040][HSHD]{text}[C8C8C8][HSHD]"


TEXT = {
    630: (f"Eiko\nAcione o {_gold('controle de emergência')}.\nO ar precisa voltar às cápsulas.",
          f"Eiko\nUse the {_gold('emergency controls')}.\nThe capsules need air first."),
    631: (f"Glin\nO duto está quieto. Por aqui se chega\nao {_gold('Coração da Âncora')}.",
          f"Glin\nThe duct has quieted down. This\nway leads to the {_gold('Anchor Heart')}."),
    632: (f"Eiko\nA Raiz está pulsando. Mostre a peça\nà {_gold('Mikoto')}, junto à matriz.",
          f"Eiko\nThe Root is pulsing. Show it to\n{_gold('Mikoto')} beside the matrix."),
    633: ("Mikoto\nO Duque apagou esta sala dos planos.\nMas deixou a memória no registro.",
          "Mikoto\nThe duke erased this room from his\nplans. The record is still here."),
    634: ("Kuja\nSe alguém estiver vendo isto…\nentão eu fiquei sem tempo.",
          "Kuja\nIf anyone is seeing this…\nthen I ran out of time."),
    635: ("Kuja\nGarland me fez descartável. Eu o\nodiei e fiz a mesma coisa com vocês.",
          "Kuja\nGarland made me disposable. I hated\nhim and did the same to you."),
    636: ("Kuja\nEu dei um ano a cada vida.\nNa fábrica, chamavam isso de prazo.",
          "Kuja\nI gave each life a year.\nIn the factory we called it a deadline."),
    637: ("Kuja\nO Coração pode dar a cada mago\num vínculo próprio. E tempo.",
          "Kuja\nThe Heart can give each mage\na bond of their own. And time."),
    638: ("Kuja\nGlin foi o primeiro a acordar assim.\nEu o escondi no gelo, longe do Duque.",
          "Kuja\nGlin was the first to wake that way.\nI hid him in the ice, far from the duke."),
    639: ("Kuja\nTalvez seja tarde para mim.\nQue ainda haja tempo para vocês.",
          "Kuja\nIt may be too late for me.\nI hope there's still time for you."),
    640: ("[VIVI]\nEu achei que sabia tudo sobre ele.\nAcho que ninguém é só uma coisa.",
          "[VIVI]\nI thought I knew everything about him.\nI guess nobody is just one thing."),
    641: ("Glin\nEle me escondeu. Quando a caverna\nabriu, sair foi escolha minha.",
          "Glin\nHe hid me. When the cave opened,\nleaving was my choice."),
    642: (f"Mikoto\nSão {_gold('cinco peças')}. Temos a Raiz.\nAs outras quatro estão com o Duque.",
          f"Mikoto\nThere are {_gold('five shards')}. We have the\nRoot. The duke has the other four."),
    643: (f"Mikoto\nPrimeiro precisamos tirar as peças\nda {_gold('armadura de Varmont')}.",
          f"Mikoto\nFirst we need the shards fitted\ninto {_gold('Varmont’s armour')}."),
    644: ("Zidane\nVim pelo duto. Beatrix e Steiner\nainda estão em Alexandria.",
          "Zidane\nI came through the duct. Beatrix\nand Steiner are still in Alexandria."),
    645: ("[VIVI]\nVocê avisou. Eu ouvi sua voz\nantes de ver você.",
          "[VIVI]\nYou let me know. I heard you\nbefore I could see you."),
    646: ("[EIKO]\nRespire, Vivi. Ainda temos tempo\npara preparar o grupo.",
          "[EIKO]\nBreathe, Vivi. We've still got time\nto get everyone ready."),
    647: ("Varmont\nEu vi Alexandria queimar. Vi quem\nsegurava a guarda cair sem socorro.",
          "Varmont\nI saw Alexandria burn. I watched\nour guards fall with no help coming."),
    648: ("Varmont\nEu dei à cidade um exército\nque aguenta qualquer ordem.",
          "Varmont\nI gave the city an army that can\ncarry out any order."),
    649: ("[VIVI]\nOs pequenos fizeram perguntas\naté quando o senhor os levou.",
          "[VIVI]\nThe children kept asking questions\neven when you took them away."),
    650: ("[VIVI]\nEu prometi responder quando\nvoltasse para a aula.",
          "[VIVI]\nI promised to answer them when\nI came back to teach."),
    651: (f"[EIKO]\nMirem os {_gold('encaixes da armadura')}.\nOs alunos precisam de nós inteiros.",
          f"[EIKO]\nAim for the {_gold('armour’s fittings')}.\nThe children need us all standing."),
    652: ("[EIKO]\nRecuamos a tempo. Podemos voltar\nquando o grupo estiver pronto.",
          "[EIKO]\nWe pulled back in time. We can try\nagain when everyone's ready."),
    653: ("A armadura cede. As quatro peças\ncaem no estojo de segurança.",
          "The armour gives way. The four\nshards fall into the safety case."),
    654: ("Varmont\nUnidade Zero! Proteja seu comandante!",
          "Varmont\nUnit Zero! Protect your commander!"),
    655: ("Unidade Zero\nEu escolho ficar com os alunos.", "Unit Zero\nI choose to stay with the children."),
    656: ("Varmont\nO dreno ainda responde! As cápsulas\nvão me dar a força que falta.",
          "Varmont\nThe drain still answers! The capsules\nwill give me the strength I need."),
    657: (f"Mikoto\nLevem o estojo ao {_gold('Coração da Âncora')}.\nA Raiz completa a matriz.",
          f"Mikoto\nBring the case to the {_gold('Anchor Heart')}.\nThe Root completes the matrix."),
    658: ("Mikoto\nGelo, Chuva, Areia e Montanha estão\nnas quatro travas. Vivi, traga a Raiz.",
          "Mikoto\nIce, Rain, Sand, and Mountain are\nin their four slots. Vivi, the Root."),
    659: ("Mikoto\nZidane fornece o padrão. Glin,\nsegure o fio da ordem até o meu sinal.",
          "Mikoto\nZidane gives us the pattern. Glin,\nhold that order until my signal."),
    660: ("Glin\nEncontrei. Está apertado igual\nà raiz que a gente soltou na Floresta.",
          "Glin\nFound it. It's tied as tightly as\nthe root we loosened in the Forest."),
    661: ("[VIVI]\nAlguém do lado de fora precisa\ndar luz ao Coração. Eu posso.",
          "[VIVI]\nSomeone outside has to give\nthe Heart light. I can do it."),
    662: ("[EIKO]\nVou guardar uma carga pra você.\nComo em Iifa, vamos ficar por perto.",
          "[EIKO]\nI'll keep a charge for you.\nWe'll stay close, like at Iifa."),
    663: ("[VIVI]\nEntão estou avisando. Vou precisar\nde vocês quando a luz apagar.",
          "[VIVI]\nI'm telling you now. I'll need you\nwhen the light goes out."),
    664: ("Zidane\nEu fico aqui. Você ainda me deve\num passeio pra ver as estrelas.",
          "Zidane\nI'll be here. You still owe me\na walk to look at the stars."),
    665: ("Mikoto\nAgora, Glin. Quando a luz chegar,\neu fecho o dreno.",
          "Mikoto\nNow, Glin. As soon as the light\nreaches it, I'll close the drain."),
    666: ("Vivi protege a primeira faísca com\nas mãos e a entrega ao Coração.",
          "Vivi shelters the first spark in\nhis hands and gives it to the Heart."),
    667: ("A luz corre pelos tubos.\nAs travas das últimas cápsulas cedem.",
          "Light runs through the pipes.\nThe last capsule latches release."),
    668: ("[EIKO]\nZidane, segura a mão dele.\nVivi, escuta a minha voz.",
          "[EIKO]\nZidane, take his hand.\nVivi, listen to my voice."),
    669: ("Aluno\nEu fiquei contando. Um, dois, três…\nAí a gente ouviu vocês.",
          "Student\nI kept counting. One, two, three…\nThen we heard you."),
    670: ("[VIVI]\nEu ouvi também. Vamos devagar.\nUma estrela por vez.",
          "[VIVI]\nI heard you too. Let's go slowly.\nOne star at a time."),
    671: ("Mikoto\nTodos saíram. A carga dá tempo\npara respirar e decidir com calma.",
          "Mikoto\nEveryone's out. The charge gives\nus time to breathe and decide."),
    672: ("Unidade Zero\nQuando eles estiverem prontos,\neu também quero ouvir a escolha.",
          "Unit Zero\nWhen they're ready, I want to\nhear about that choice too."),
    673: ("Aluno\nPode ficar mais um pouco?\nEu ainda estou lembrando do céu.",
          "Student\nCan you stay a little longer?\nI'm still remembering the sky."),
    674: ("Mikoto\nAs cápsulas estão abertas. As crianças\nseguem juntas pelo corredor.",
          "Mikoto\nThe capsules are open. The children\nwill go through the passage together."),
    675: (f"Mikoto\nA {_gold('Raiz')} responde ao registro.\nPrecisamos aproximá-la da matriz.",
          f"Mikoto\nThe {_gold('Root')} answers the record.\nBring it close to the matrix."),
    676: ("Varmont está desarmado.\nZidane vigia a saída.",
          "Varmont is disarmed.\nZidane is watching the exit."),
    677: ("Drenagem encerrada.\nAs cápsulas permanecem abertas.",
          "The drain is closed.\nThe capsules remain open."),
    678: ("Unidade Zero\nEu fico aqui até o último pequeno\npassar pela porta.",
          "Unit Zero\nI'll stay here until the last child\ngets through the door."),
    679: ("Unidade Zero\nQuando o comando apertar,\nme lembre de que eu posso escolher.",
          "Unit Zero\nWhen the order tightens its grip,\nremind me I still have a choice."),
    680: ("Varmont\nAntes de falarmos, olhe a máquina.\nFoi o seu criador que a deixou aqui.",
          "Varmont\nBefore we speak, look at the machine.\nYour creator left it here."),
    681: ("Mikoto\nA matriz ainda está vazia.\nPrecisamos do estojo de Varmont.",
          "Mikoto\nThe matrix is still empty.\nWe need Varmont's case."),
    682: ("[EIKO]\nO ar está firme. Os alunos já saíram\ndas cápsulas no Coração.",
          "[EIKO]\nThe air is steady. The children\nare out of their capsules now."),
    689: ("Aluno\nO professor conta até três.\nEu posso contar até quatro?", "Student\nTeacher counts to three.\nCan I count to four?"),
    690: ("Mikoto\nAs cinco peças estão no lugar.\nVivi, a matriz espera pela sua luz.",
          "Mikoto\nThe five shards are in place.\nVivi, the matrix is waiting for your light."),
}

CHOICES = {
    683: (("Passagem de manutenção", "Entrar no Coração da Âncora", "Ficar no núcleo"),
          ("Service passage", "Enter the Anchor Heart", "Stay in the core")),
    684: (("Registro de memória", "Aproximar a Raiz", "Guardar a Raiz"),
          ("Memory record", "Bring the Root closer", "Put the Root away")),
    685: (("Varmont vigia a matriz.", "Enfrentar Varmont", "Preparar o grupo"),
          ("Varmont guards the matrix.", "Confront Varmont", "Prepare the party")),
    686: (("Coração da Âncora", "Encaixar as cinco peças", "Esperar"),
          ("Anchor Heart", "Fit the five shards", "Wait")),
    687: (("O circuito está pronto.", "Luz das Estrelas", "Esperar"),
          ("The circuit is ready.", "Light of the Stars", "Wait")),
    688: (("Voltar pelo duto?", "Voltar ao núcleo", "Ficar no Coração"),
          ("Go back through the duct?", "Go back to the core", "Stay at the Heart")),
}


def anchor_text() -> str:
    rows = ["#HW filetype TEXT", "", "#HW fileid 50 // Dali Underground"]
    for number in sorted(TEXT.keys() | CHOICES.keys()):
        rows.append(f"#HW text {number}")
        for locale in LANGUAGES:
            lang = int(locale != "us")
            rows.append(f"#HW language {locale}")
            if number in CHOICES:
                title, first, cancel = CHOICES[number][lang]
                rows.append(f"[STRT=247,4][PCHC=2,1][IMME]{title}\n[CHOO][MOVE=18,0]{first}\n[MOVE=18,0]{cancel}")
            else:
                body = TEXT[number][lang]
                rows.append(f"[STRT=248,{len(body.splitlines())}][FLIM]{body}")
            rows.append("")
    return "\n".join(rows)


def _once(source: str, old: str, new: str) -> str:
    if source.count(old) != 1:
        raise ValueError(f"Coração da Âncora: trecho inesperado {old.splitlines()[0]!r}")
    return source.replace(old, new, 1)


def _field(source: str, number: int) -> str:
    text = source.lstrip("\ufeff").replace("\r\n", "\n")
    if re.findall(r"(?m)^#HW fileid (\d+)\b", text) != [str(number)]:
        raise ValueError(f"Esperado apenas o campo {number}")
    return text


def _branch(condition: str, body: str, otherwise: str = "") -> str:
    branch = f"if ( {condition} ) {{\n" + indent(body, "    ")
    return branch + (("} else {\n" + indent(otherwise, "    ")) if otherwise else "") + "}\n"


def _say(*numbers: int) -> str:
    return "".join(f"WindowSync( 0, 16, {number} )\n" for number in numbers)


LOCK = "DisableMove(  )\nDisableMenu(  )\nset VAR_GlobBool_158 = 0\n"
UNLOCK = ("set VAR_GlobBool_159 = 1\nset VAR_GlobBool_158 = 1\nSetTriangleFlagMask( 255 )\n"
          "EnableMenu(  )\nEnableMove(  )\nreturn\n")
CHECK_MOVE = "ifnot ( IsMovementEnabled ) {\n    return\n}\n"


def _choice(number: int) -> str:
    return "EnableDialogChoices( 3, 1 )\n" + _say(number) + _branch("GetDialogChoice != 0", UNLOCK)


def _transfer(field: int, entrance: int) -> str:
    return f"""\
set VAR_GlobBool_162 = 1
set VAR_GlobBool_163 = 1
CalculateExitPosition(  )
ExitField(  )
{LOCK}SetTriangleFlagMask( 127 )
PreloadField( 5, {field} )
set VAR_GlobInt16_21 = {field}
CalculateScreenPosition( 250 )
FadeFilter( 6, 24, 255, 255, 255, 255 )
Wait( 25 )
set General_FieldEntrance = {entrance}
Field( {field} )
return
"""


def _entry(text: str, slot: str) -> str:
    blocks = re.findall(rf"(?ms)^#HW newentry {slot}\b.*?(?=^#HW newentry |\Z)", text)
    if len(blocks) != 1:
        raise ValueError(f"Esperada uma entrada {slot} no campo de Dali")
    return blocks[0]


def _into(text: str, slot: str, routine: str, mode: str, body: str) -> str:
    original = _entry(text, slot)
    cue = f"Function {routine}\n"
    revised = _once(original, cue, cue + indent(_branch(mode, body), "    "))
    return _once(text, original, revised)


def _event(text: str, slot: str, routine: str, tag: int, mode: str, body: str) -> str:
    original = _entry(text, slot)
    if re.search(rf"(?m)^#HW newfunction {tag}\b", original):
        raise ValueError(f"A entrada {slot} já tem a função {tag}")
    new = f"\n\n#HW newfunction {tag}\nFunction {routine}\n{indent(_branch(mode, body), '    ')}    return\n\n\n"
    return _once(text, original, original.rstrip() + new)


def patch_nucleus(source: str) -> str:
    """Acrescenta a porta do Coração à versão do núcleo que já contém o duelo."""
    text = _field(source, NUCLEUS)
    old_mode = f"{STORY} && ( General_FieldEntrance == 736 )"
    mode = f"{STORY} && ( ( General_FieldEntrance == 736 ) || ( General_FieldEntrance == {NUCLEUS_RETURN} ) )"
    if old_mode not in text:
        raise ValueError("Campo 400 sem o modo do duelo da Unidade Zero")
    text = text.replace(old_mode, mode)
    init = "        InitRegion( 8, 0 ) // Controle de emergência\n"
    text = _once(text, init, init + "        InitRegion( 6, 0 ) // Passagem para o Coração\n")
    zero = "        InitObject( 5, 0 ) // Unidade Zero\n"
    text = _once(text, zero, indent(_branch(f"{MEMORY} == 0", zero.lstrip()), "        "))
    spawn = "        CreateObject( -2306, -2279 )\n"
    near_door = ("MoveInstantXZY( -1230, -399, -879 )\nTurnInstant( 30 )\n")
    point = "        MoveInstantXZY( -2306, -399, -2279 )\n        TurnInstant( 83 )\n"
    alternate = _branch(f"General_FieldEntrance == {NUCLEUS_RETURN}", near_door, point.replace("        ", ""))
    text = _once(text, spawn + point,
                 "        if ( General_FieldEntrance == 739 ) {\n"
                 "            CreateObject( -1230, -879 )\n"
                 "        } else {\n" + indent(spawn, "    ") + "        }\n" + indent(alternate, "        "))

    zone = "SetRegion( ( -1040, -1010 ), ( -755, -1010 ), ( -755, -695 ), ( -1040, -695 ) )\nreturn\n"
    text = _into(text, "6", "Entry6_Init", mode, zone)
    text = _event(text, "6", "Entry6_Range", 2, mode, CHECK_MOVE + "Bubble( 1 )\nreturn\n")
    enter = CHECK_MOVE + LOCK + _branch("( VARL_GenBool_13069 == 0 ) || ( VARL_GenBool_13070 == 0 )", _say(630) + UNLOCK)
    enter += _branch(f"{FREED} == 0", _say(631)) + _choice(683) + _transfer(ANCHOR, ANCHOR_ENTRANCE)
    text = _event(text, "6", "Entry6_SpeakBTN", 3, mode, enter)
    old_revisit = _branch("VARL_GenBool_13070 != 0", _say(613) + UNLOCK)
    summary = _branch(f"{FREED} != 0", _say(682), _say(613))
    return _once(text, indent(old_revisit, "        "), indent(_branch("VARL_GenBool_13070 != 0", summary + UNLOCK), "        "))


VIVI = (8, 61, 148, 571, 419, 917, 918)
EIKO = (443, 63, 7503, 7518, 7506, 7516, 7514)
GLIN = (662, 61, 148, 571, 419, 917, 918)
QUINA = (273, 92, 3228, 3237, 3230, 3235, 3227)
VARMONT = (177, 100, 10357, 10352, 10348, 10355, 10351)
ZIDANE = (98, 93, 200, 25, 38, 40, 41)
KUJA = (267, 112, 1698, 1711, 1711, 1703, 1707)
MAGUS = (53, 87, 1257, 1255, 1243, 1248, 1244)
MIKOTO = (539, 87, 1717, 1738, 1726, 1730, 1734)


def _actor(shape: tuple[int, ...], point: tuple[int, int], angle: int, flags: int, *, lead: bool = False) -> str:
    model, size, idle, walk, run, left, right = shape
    x, z = point
    actor = f"""\
SetModel( {model}, {size} )
CreateObject( {x}, {z} )
MoveInstantXZY( {x}, -399, {z} )
TurnInstant( {angle} )
SetStandAnimation( {idle} )
SetWalkAnimation( {walk} )
SetRunAnimation( {run} )
SetLeftAnimation( {left} )
SetRightAnimation( {right} )
SetObjectLogicalSize( {20 if flags != 9 else 6}, 25, 40 )
SetAnimationStandSpeed( 14, 16, 18, 20 )
SetPathing( 1 )
SetObjectFlags( {flags} )
"""
    if lead:
        actor += "SetInactiveAnimation( 912 )\nDefinePlayerCharacter(  )\n"
    return actor + "return\n"


def _glow(rgb: tuple[int, int, int]) -> str:
    return (f"FadeFilter( 4, 14, 255, {rgb[0]}, {rgb[1]}, {rgb[2]} )\nWait( 15 )\n"
            "FadeFilter( 4, 18, 255, 0, 0, 0 )\nWait( 19 )\n")


def _initialize() -> str:
    return LOCK + """\
SetRandomBattleFrequency( 0 )
set VAR_GlobBool_144 = 0
set VAR_GlobBool_155 = 0
set VAR_GlobBool_156 = 0
set VAR_GlobBool_159 = 0
set Field_AmbientSoundState1 = 2
set Field_AmbientSoundState2 = 0
InitObject( 14, 0 ) // Vivi
InitObject( 1, 0 ) // Quina
InitObject( 3, 0 ) // Unidade Zero
InitObject( 4, 0 ) // Glin
InitObject( 5, 0 ) // Eiko
InitObject( 8, 0 ) // Varmont
InitObject( 11, 0 ) // Mikoto
InitRegion( 7, 0 ) // Matriz
InitRegion( 12, 0 ) // Volta ao núcleo
""" + _branch(f"{PREPARED} != 0", "InitObject( 2, 0 ) // Zidane\n") + _branch(
        f"{FREED} != 0", "InitObject( 6, 0 ) // Aluno\nInitObject( 9, 0 ) // Outro aluno\n"
    ) + """\
RunSoundCode( 0, 30 ) // The Evil Within
while ( SyncSounds != 0 ) {
    Wait( 1 )
}
set Field_MusicVolume = 95
RunSoundCode1( 16897, 30, Field_MusicVolume )
set VAR_GlobBool_167 = 0
RunSoundCode3( 53376, 1493, 0, -128, 75 )
RunSoundCode3( 54145, 1493, 0, -128, 75 )
RunTileAnimation( 0, 1 )
SetTileAnimationFlags( 0, 16 )
SetTileAnimationSpeed( 0, 128 )
RunTileAnimation( 1, 1 )
SetTileAnimationFlags( 1, 16 )
SetTileAnimationSpeed( 1, 128 )
""" + _branch(f"{FREED} != 0", "SetTileAnimationSpeed( 0, 64 )\nSetTileAnimationSpeed( 1, 64 )\n") + """\
SetTriangleFlagMask( 255 )
Wait( 2 )
CalculateScreenPosition( 250 )
FadeFilter( 7, 16, 255, 0, 0, 0 )
Wait( 17 )
""" + _branch(f"{MEMORY} == 0", _say(632)) + UNLOCK


def _memory() -> str:
    before = _branch(f"{DISARMED} != 0", _say(657), _say(643))
    revisit = _branch(f"{FREED} != 0", _say(674), _branch(f"{CIRCUIT} != 0", _say(690), before))
    return (CHECK_MOVE + LOCK + _branch(f"{MEMORY} != 0", revisit + UNLOCK)
            + _branch(f"GetItemCount({ROOT_SHARD}) == 0", _say(675) + UNLOCK)
            + _say(633) + _choice(684) + "InitObject( 10, 0 ) // Projeção de Kuja\nWait( 2 )\n"
            + _glow((106, 117, 165)) + _say(*range(634, 640))
            + "RunScriptSync( 2, 10, 40 )\n" + _glow((90, 109, 147))
            + _say(640, 641, 642, 643) + f"set {MEMORY} = 1\n" + UNLOCK)


def _confrontation(battle: int) -> str:
    resources = (
        _branch("GetHP(1) < ( ( GetMaxHP(1) * 3 ) / 5 )", "SetHP( 1, ( GetMaxHP(1) * 3 ) / 5 )\n")
        + _branch("GetMP(1) < ( GetMaxMP(1) / 3 )", "SetMP( 1, GetMaxMP(1) / 3 )\n")
    )
    prepare = "InitObject( 2, 0 ) // Zidane\nWait( 2 )\n" + _say(644, 645, 646) + resources + f"set {PREPARED} = 1\n"
    recover = "".join(
        _branch(f"IsInParty({ally}) && ( GetHP({ally}) == 0 )",
                f"CureStatus( {ally}, 127 )\nSetHP( {ally}, ( GetMaxHP({ally}) + 1 ) / 2 )\n")
        for ally in (1, 5, 6, 11)
    )
    return (CHECK_MOVE + LOCK
            + _branch(f"{DISARMED} != 0", _say(676) + UNLOCK)
            + _branch(f"{MEMORY} == 0", _say(680) + UNLOCK)
            + _branch(f"{PREPARED} == 0", prepare)
            + _choice(685) + _say(647, 648, 649, 650, 651) + f"BattleEx( 1, 0, {battle} )\n"
            + "Wait( 2 )\nSetTriangleFlagMask( 255 )\nFadeFilter( 7, 16, 255, 0, 0, 0 )\nWait( 17 )\n"
            + _branch("( GetBattleResult != 1 ) && ( GetBattleResult != 2 ) && ( GetBattleResult != 7 )",
                      recover + _say(652) + UNLOCK)
            + f"set {DISARMED} = 1\n" + _say(653, 654, 655, 656, 657)
            + "MoveInstantXZY( -2190, -399, -2460 )\nTurnInstant( 154 )\n" + UNLOCK)


def _heart() -> str:
    mount = (_choice(686) + _say(658, 659, 660) + _glow((138, 156, 110))
             + f"set {CIRCUIT} = 1\n" + _say(661, 662))
    liberate = (
        _choice(687) + _say(663, 664, 665, 666) + _glow((246, 215, 138))
        + "SetTileAnimationSpeed( 0, 64 )\nSetTileAnimationSpeed( 1, 64 )\n"
        + f"set {FREED} = 1\nInitObject( 6, 0 ) // Aluno\nInitObject( 9, 0 ) // Outro aluno\nWait( 18 )\n"
        + _say(667, 668, 669, 670, 671, 672) + UNLOCK
    )
    return (CHECK_MOVE + LOCK
            + _branch(f"{FREED} != 0", _say(677) + UNLOCK)
            + _branch(f"{DISARMED} == 0", _say(681) + UNLOCK)
            + _branch(f"GetItemCount({ROOT_SHARD}) == 0", _say(675) + UNLOCK)
            + _branch(f"{CIRCUIT} == 0", mount) + liberate)


def patch_anchor(source: str, battle: int = 312) -> str:
    """Cria a memória, o duelo do grupo e a libertação no campo 401."""
    text = _field(source, ANCHOR)
    control = "    SetControlDirection( 0, 0 )\n"
    resume = _branch(f"{READY} && ( General_FieldEntrance == 10000 )", f"set General_FieldEntrance = {ANCHOR_ENTRANCE}\n")
    text = _once(text, control, control + indent(resume + _branch(ACTIVE, _initialize()), "    "))
    text = _into(text, "0", "Main_Loop", ACTIVE, "return\n")
    text = _event(text, "0", "Main_Reinit", 10, ACTIVE, "SetRandomBattleFrequency( 0 )\nreturn\n")

    actors = (
        ("1", "Code1", QUINA, (-2240, -1950), 101, 9),
        ("2", "Zidane_holding_Dagger", ZIDANE, (-1980, -1750), 112, 9),
        ("3", "Entry3", MAGUS, (-2080, -1440), 130, 5),
        ("4", "Black_MageD", GLIN, (-1840, -1710), 142, 9),
        ("5", "Black_MageD", EIKO, (-2130, -1760), 116, 9),
        ("6", "Chocobo", MAGUS, (-1020, -910), 80, 5),
        ("8", "Dali_Barrel", VARMONT, (-1640, -1300), 60, 5),
        ("9", "Dali_Coffin", MAGUS, (-905, -770), 100, 5),
        ("10", "Dali_ManA", KUJA, (-2110, -910), 132, 9),
        ("11", "Dali_Woman", MIKOTO, (-1990, -1580), 60, 5),
        ("PC1", "Vivi", VIVI, (-2170, -2140), 150, 7),
    )
    for slot, actor, shape, point, angle, flags in actors:
        body = _actor(shape, point, angle, flags, lead=(slot == "PC1"))
        if slot == "10":
            body = body.replace("return\n", "SetModelColor( 255, 127, 157, 212 )\nreturn\n")
        if slot == "8":
            body = _branch(f"{DISARMED} != 0", _actor(shape, (-2190, -2460), 154, flags)) + body
        text = _into(text, slot, f"{actor}_Init", ACTIVE, body)
        if f"Function {actor}_Loop\n" in _entry(text, slot):
            text = _into(text, slot, f"{actor}_Loop", ACTIVE, "return\n")

    text = _event(text, "10", "Dali_ManA_40", 40, ACTIVE, "SetObjectFlags( 14 )\nreturn\n")
    text = _event(text, "11", "Dali_Woman_SpeakBTN", 3, ACTIVE, _memory())
    text = _event(text, "8", "Dali_Barrel_SpeakBTN", 3, ACTIVE, _confrontation(battle))
    text = _event(text, "6", "Chocobo_SpeakBTN", 3, ACTIVE, CHECK_MOVE + LOCK + _say(673) + UNLOCK)
    text = _event(text, "9", "Dali_Coffin_SpeakBTN", 3, ACTIVE, CHECK_MOVE + LOCK + _say(689) + UNLOCK)
    zero = CHECK_MOVE + LOCK + _branch(f"{FREED} != 0", _say(678), _say(679)) + UNLOCK
    text = _event(text, "3", "Entry3_SpeakBTN", 3, ACTIVE, zero)

    def region(text: str, slot: str, name: str, polygon: str, interact: str) -> str:
        text = _into(text, slot, f"{name}_Init", ACTIVE, f"SetRegion( {polygon} )\nreturn\n")
        proximity = CHECK_MOVE + "Bubble( 1 )\nreturn\n"
        if slot == "12":
            text = _into(text, slot, f"{name}_Range", ACTIVE, proximity)
        else:
            text = _event(text, slot, f"{name}_Range", 2, ACTIVE, proximity)
        return _event(text, slot, f"{name}_SpeakBTN", 3, ACTIVE, interact)

    text = region(text, "7", "Dali_Cart", "( -1440, -1030 ), ( -1120, -1030 ), ( -1120, -746 ), ( -1440, -746 )", _heart())
    return region(text, "12", "Region12", "( -2280, -3140 ), ( -1720, -3140 ), ( -1720, -2750 ), ( -2280, -2750 )",
                  CHECK_MOVE + LOCK + _choice(688) + _transfer(NUCLEUS, NUCLEUS_RETURN))
