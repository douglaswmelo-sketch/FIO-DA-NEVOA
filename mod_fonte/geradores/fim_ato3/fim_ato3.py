"""Âncora de Vivi, audiência pública, jardim e epílogo da campanha."""

import csv
import re
from pathlib import Path
from textwrap import indent


HEART, COURT, GARDEN, VILLAGE = 401, 151, 158, 1451
ANCHORED, JUDGED, GARDEN_SEEN, EPILOGUE = (
    "VARL_GenBool_13090", "VARL_GenBool_13091", "VARL_GenBool_13092", "VARL_GenBool_13093",
)
POST_MAGIC_PRESET = 122
HEART_MODE = "( General_ScenarioCounter >= 12070 ) && ( General_FieldEntrance == 738 )"
COURT_MODE = (f"( General_ScenarioCounter >= 12070 ) && ( {ANCHORED} != 0 )"
              " && ( ( General_FieldEntrance == 740 ) || ( General_FieldEntrance == 10000 ) )")
GARDEN_MODE = (f"( General_ScenarioCounter >= 12070 ) && ( {JUDGED} != 0 )"
               " && ( ( General_FieldEntrance == 741 ) || ( General_FieldEntrance == 10000 ) )")
VILLAGE_MODE = (f"( General_ScenarioCounter >= 12070 ) && ( {GARDEN_SEEN} != 0 )"
                " && ( ( General_FieldEntrance == 742 ) || ( General_FieldEntrance == 722 )"
                " || ( General_FieldEntrance == 10000 ) || ( General_LoadedGame == 1 ) )")
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")


def _gold(text: str) -> str:
    return f"[C8B040][HSHD]{text}[C8C8C8][HSHD]"


WORDS = {
    50: {
        960: (f"[EIKO]\nSe quiser o vínculo definitivo,\nfale comigo antes de partir.", "[EIKO]\nIf you want a lasting bond, speak\nto me before we leave."),
        961: ("[EIKO]\nA luz deu tempo aos outros.\nEu separei a sua carga, como pediu.", "[EIKO]\nThe light bought them time.\nI kept your charge aside."),
        962: ("[EIKO]\nPosso copiar o padrão de Zidane.\nO vínculo que nascer será seu.", "[EIKO]\nI can copy Zidane's pattern.\nThe bond it makes will be yours."),
        963: (f"[EIKO]\nA Névoa também vai embora.\nSua {_gold('Magia Negra')} pode se apagar.", f"[EIKO]\nThe Mist will leave you, too.\nYour {_gold('Black Magic')} may go with it."),
        964: ("[VIVI]\nEu quero escolher enquanto consigo\ndizer o que sinto.", "[VIVI]\nI want to choose while I can\nstill say how I feel."),
        965: ("[VIVI]\nEu quero ficar. Eiko, pode usar.", "[VIVI]\nI want to stay. Eiko, I'm ready."),
        966: ("[EIKO]\nZidane, a mão dele. Vivi, quando\neu pedir, respire bem devagar.", "[EIKO]\nZidane, take his hand. Vivi, when\nI ask, breathe very slowly."),
        967: ("Glin\nA batida voltou. Dessa vez não\nestou ouvindo mais nenhuma por cima.", "Glin\nHis heartbeat's back. There's\nno other beat over it this time."),
        968: ("[VIVI]\nMinha mão está quente.\nDá pra sentir até o meu dedo menor.", "[VIVI]\nMy hand's warm. I can even\nfeel my little finger."),
        969: ("[QUIN]\nQuina ouviu. Cinco dedos quentes\nseguram uma tigela inteira.", "[QUIN]\nQuina hear. Five warm fingers\ncan hold whole bowl."),
        970: (f"[EIKO]\nBeatrix tomou a guarda de volta.\nGarnet abriu a {_gold('audiência pública')}.", f"[EIKO]\nBeatrix won back the guard.\nGarnet called a {_gold('public hearing')}."),
        971: ("[EIKO]\nA Âncora está estável. Os pequenos\nvão decidir quando estiverem prontos.", "[EIKO]\nYour Anchor is steady. The others\nwill decide when they're ready."),
        974: ("[EIKO]\nVamos guardar a carga. Quando\nquiser conversar, eu fico aqui.", "[EIKO]\nWe'll keep the charge. I'll be\nhere when you want to talk."),
    },
    3: {
        960: (f"Beatrix\nA audiência está aberta. Fale com\n{_gold('Garnet')} quando estiver pronto.", f"Beatrix\nThe hearing is open. Speak to\n{_gold('Garnet')} when you're ready."),
        961: ("Garnet\nO conselho e as cidades estão aqui.\nVamos ler as ordens de Dali em voz alta.", "Garnet\nThe council and the cities are here.\nWe'll read the Dali orders aloud."),
        962: ("Conferente\nCopiei o registro antes da apreensão.\nOs números batem com cada carga.", "Clerk\nI copied the ledger before they took\nit. Every number matches a shipment."),
        963: ("Beatrix\nAs ordens falsificadas trazem o selo\nreal. O comando era do Duque.", "Beatrix\nThe forged orders bear the royal\nseal. The Duke gave the commands."),
        964: ("Aluno\nDisseram que eu era um número.\nEu queria que alguém dissesse meu nome.", "Student\nThey said I was a number.\nI wanted someone to say my name."),
        965: ("Garnet\nVamos escrever seu nome. Você pode\nfalar só o que quiser compartilhar.", "Garnet\nWe'll write your name down.\nShare only what you want to tell."),
        966: ("Varmont\nEu mandei trazer as peças.\nAchei que podia evitar outra guerra.", "Varmont\nI ordered the shards brought in.\nI thought I could stop another war."),
        967: ("Varmont\nSua mãe teria resolvido isso\nde outro jeito.", "Varmont\nYour mother would have\nhandled this differently."),
        968: ("Garnet\nO senhor mandou prender pessoas.\nAs cidades atingidas vão ter voz.", "Garnet\nYou ordered people imprisoned.\nThe cities you hurt will have a say."),
        969: ("Garnet\nPelas prisões e pelo uso do selo,\no conselho revoga seu comando.", "Garnet\nFor the imprisonment and the forged\norders, the council revokes your command."),
        970: ("Garnet\nOs bens da operação pagarão reparos.\nBurmecia e Cleyra vão fiscalizar.", "Garnet\nAssets from the operation will pay for\nrepairs. Burmecia and Cleyra will oversee it."),
        971: ("[STNR]\nA escolta já espera. Os registros\nseguem ao arquivo e às cidades.", "[STNR]\nThe escort is ready. Copies go\nto the archives and to the cities."),
        972: ("Beatrix\nJá reabrimos a rota de ajuda.\nA primeira carga tem remédios.", "Beatrix\nWe've reopened the aid route.\nThe first shipment carries medicine."),
        973: ("Garnet\nPode descansar, Vivi. Agora é a\nnossa vez de cumprir o que prometemos.", "Garnet\nYou can rest, Vivi. It's our turn\nto keep the promises we've made."),
        974: ("Conferente\nQuero que fique tudo por escrito.\nFalar sozinho foi a parte difícil.", "Clerk\nI want a record of every word.\nSpeaking alone was the hard part."),
        975: ("Aluno\nNa vila a gente vai ter aula?\nEstou com saudade de perguntar coisas.", "Student\nWill class start again at home?\nI miss asking questions."),
        980: ("Dias depois, no jardim do castelo.", "Days later, in the castle garden."),
        981: ("[VIVI]\nFogo.", "[VIVI]\nFire."),
        982: ("Vivi abre a mão.\nUma folha pousa nela.", "Vivi opens his hand.\nA leaf lands in it."),
        983: ("Mikoto\nSeu corpo tem um vínculo próprio.\nA Névoa não precisa mais sustentá-lo.", "Mikoto\nYour body has a bond of its own.\nThe Mist no longer has to sustain it."),
        984: ("Mikoto\nA Magia Negra foi embora com ela.", "Mikoto\nYour Black Magic went with it."),
        985: ("[VIVI]\nEu achava que ser mago\nera tudo o que eu sabia ser.", "[VIVI]\nI thought being a mage\nwas all I knew how to be."),
        986: ("[VIVI]\nAgora tenho tempo pra aprender\no resto.", "[VIVI]\nNow I've got time to learn\nwhat else I can be."),
        987: ("Glin\nA Quina me deixou escolher o tempero.\nQuer vir provar comigo?", "Glin\nQuina let me pick the seasoning.\nWant to come and taste it?"),
        988: ("[VIVI]\nVocê já provou alguma coisa\nque não fosse sapo?", "[VIVI]\nHave you ever tried anything\nthat wasn't frog?"),
        989: ("Glin\nHoje eu quero experimentar.", "Glin\nToday I want to try."),
        990: ("Glin\nUma pitada. Se a Quina disser\nque eu pus duas, foi o vento.", "Glin\nOne pinch. If Quina says\nI put in two, blame the wind."),
        991: ("Mikoto\nA nave pode nos levar à vila.\nOs pequenos vão querer ver você.", "Mikoto\nThe airship can take us home.\nThe children will want to see you."),
    },
    37: {
        960: (f"Mikoto\nA aula vai começar. {_gold('Unidade Zero')}\ntem uma coisa para dizer à turma.", f"Mikoto\nClass is about to start. {_gold('Unit Zero')}\nhas something to tell everyone."),
        961: ("[VIVI]\nQuer que eu leia o nome\nque você escolheu?", "[VIVI]\nWould you like me to read\nthe name you chose?"),
        962: ("Unidade Zero\nEu posso falar.\nMeu nome é Lume.", "Unit Zero\nI can speak for myself.\nMy name is Lume."),
        963: ("Aluno\nLume. Posso sentar do seu lado?", "Student\nLume. Can I sit next to you?"),
        964: ("Lume\nPode. Eu deixei um espaço.", "Lume\nYes. I saved you a spot."),
        965: ("[VIVI]\nE aquela ali pisca mais forte.\nQuer muito a nossa atenção.", "[VIVI]\nThat one's twinkling the hardest.\nIt really wants us to notice it."),
        966: ("Lume\nEu escolhi a que não pisca.\nEla já sabe que estamos olhando.", "Lume\nI chose the one that doesn't twinkle.\nIt already knows we're looking."),
        967: ("Aluno\nVivi, você sente falta da magia?", "Student\nVivi, do you miss your magic?"),
        968: ("[VIVI]\nÀs vezes. Hoje eu trouxe um lampião.\nSe o vento apagar, acendemos juntos.", "[VIVI]\nSometimes. I brought a lantern today.\nIf it goes out, we'll light it together."),
        969: ("Glin\nQuina! A mesa está aqui. Eu provei\no tempero e ainda estou de pé.", "Glin\nQuina! The table's here. I tried\nthe seasoning and I'm still standing."),
        970: ("[QUIN]\nSinal de que dá pra botar mais.", "[QUIN]\nMeans we can add more."),
        971: ("[VIVI]\nAntes, eu contava os dias que faltavam.", "[VIVI]\nI used to count the days I had left."),
        972: ("[VIVI]\nAgora eu posso perder a conta.", "[VIVI]\nNow I can lose count."),
        973: ("O Fio da Névoa\nFim do Ato 3", "The Thread of Mist\nEnd of Act 3"),
        974: ("Lume\nQuero ajudar com a próxima aula.\nPosso perguntar primeiro?", "Lume\nI'd like to help with the next lesson.\nMay I ask the first question?"),
        975: (f"Mikoto\nQuem quiser a Âncora pode me procurar.\nA {_gold('nave')} espera na entrada.", f"Mikoto\nAnyone who wants an Anchor can see me.\nThe {_gold('airship')} is by the entrance."),
        976: ("Aluno\nHoje eu contei até doze.\nDepois eu compartilhei três.", "Student\nI counted twelve today.\nThen I shared three."),
        977: ("Aluno\nA gente pode olhar o céu de novo\namanhã?", "Student\nCan we look up at the sky\nagain tomorrow?"),
        978: ("Glin\nAmanhã eu trago a primeira pergunta.\nHoje eu arrumei a mesa.", "Glin\nTomorrow I'll bring the first question.\nI set the table today."),
        979: ("[QUIN]\nTem lugar pra todo mundo.\nQuina contou pelo tamanho da panela.", "[QUIN]\nRoom for everybody.\nQuina counted by size of pot."),
    },
}

CHOICES = {
    50: {
        972: (("A Âncora é uma escolha de Vivi.", "Aceitar a Âncora", "Pensar mais um pouco"),
              ("The Anchor is Vivi's choice.", "Accept the Anchor", "Think a little longer")),
        973: (("O conselho está reunido.", "Ir à audiência em Alexandria", "Ficar em Dali"),
              ("The council is assembled.", "Go to the Alexandria hearing", "Stay in Dali")),
    },
    3: {
        992: (("A nave parte quando quiser.", "Voltar à Vila dos Magos", "Ficar no jardim"),
              ("The airship leaves when you wish.", "Return to Black Mage Village", "Stay in the garden")),
    },
}


def ending_text() -> str:
    out = ["#HW filetype TEXT", ""]
    for bank, rows in WORDS.items():
        choices = CHOICES.get(bank, {})
        out.append(f"#HW fileid {bank}")
        for number in sorted(rows.keys() | choices.keys()):
            out.append(f"#HW text {number}")
            for language in LANGUAGES:
                translation = int(language != "us")
                out.append(f"#HW language {language}")
                if number in choices:
                    title, yes, later = choices[number][translation]
                    out.append(f"[STRT=250,4][PCHC=2,1][IMME]{title}\n[CHOO][MOVE=18,0]{yes}\n[MOVE=18,0]{later}")
                else:
                    line = rows[number][translation]
                    out.append(f"[STRT=248,{len(line.splitlines())}][FLIM]{line}")
                out.append("")
    return "\n".join(out)


def _once(source: str, old: str, new: str) -> str:
    if source.count(old) != 1:
        raise ValueError(f"Âncora inesperada no encerramento: {old.splitlines()[0][:90]}")
    return source.replace(old, new, 1)


def _entry(source: str, slot: str) -> str:
    matches = re.findall(rf"(?ms)^#HW newentry {slot}\b.*?(?=^#HW newentry |\Z)", source)
    if len(matches) != 1:
        raise ValueError(f"Esperada uma entrada {slot} no encerramento")
    return matches[0]


def _guard(condition: str, body: str) -> str:
    return f"if ( {condition} ) {{\n" + indent(body, "    ") + "}\n"


def _intro(source: str, slot: str, routine: str, mode: str, body: str) -> str:
    block = _entry(source, slot)
    head = f"Function {routine}\n"
    return _once(source, block, _once(block, head, head + indent(_guard(mode, body), "    ")))


def _event(source: str, slot: str, actor: str, tag: int, mode: str, body: str) -> str:
    block = _entry(source, slot)
    if re.search(rf"(?m)^#HW newfunction {tag}\b", block):
        return _intro(source, slot, actor, mode, body)
    added = f"\n\n#HW newfunction {tag}\nFunction {actor}\n{indent(_guard(mode, body), '    ')}    return\n\n\n"
    return _once(source, block, block.rstrip() + added)


def _say(*ids: int) -> str:
    return "".join(f"WindowSync( 0, 16, {number} )\n" for number in ids)


CHECK = "ifnot ( IsMovementEnabled ) {\n    return\n}\n"
LOCK = "DisableMove(  )\nDisableMenu(  )\nset VAR_GlobBool_158 = 0\n"
UNLOCK = ("set VAR_GlobBool_159 = 1\nset VAR_GlobBool_158 = 1\nSetTriangleFlagMask( 255 )\n"
          "EnableMove(  )\nEnableMenu(  )\nreturn\n")


def _choice(number: int, cancel: str = "") -> str:
    return "EnableDialogChoices( 3, 1 )\n" + _say(number) + _guard("GetDialogChoice != 0", cancel + UNLOCK)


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


def _glow(r: int, g: int, b: int) -> str:
    return f"FadeFilter( 4, 14, 255, {r}, {g}, {b} )\nWait( 15 )\nFadeFilter( 4, 18, 255, 0, 0, 0 )\nWait( 19 )\n"


VIVI = (8, 61, 148, 571, 419, 917, 918)
GLIN = (662, 61, 148, 571, 419, 917, 918)
QUINA = (273, 92, 3228, 3237, 3230, 3235, 3227)
MIKOTO = (539, 87, 1717, 1738, 1726, 1730, 1734)
MAGUS = (53, 87, 1257, 1255, 1243, 1248, 1244)
GARNET = (419, 91, 3602, 3606, 3606, 3606, 3606)
VARMONT = (177, 100, 10357, 10352, 10348, 10355, 10351)
STEINER = (5489, 104, 2001, 1996, 2005, 1986, 2010)
BEATRIX = (204, 100, 2978, 2975, 2981, 2980, 2974)
CLERK = (118, 87, 1921, 1920, 1924, 1926, 1918)


def _actor(shape: tuple[int, ...], x: int, y: int, z: int, angle: int, *, lead: bool = False, speak: bool = True) -> str:
    model, size, idle, walk, run, left, right = shape
    flags = 7 if lead else 5 if speak else 9
    return f"""\
SetModel( {model}, {size} )
CreateObject( {x}, {z} )
MoveInstantXZY( {x}, {y}, {z} )
TurnInstant( {angle} )
SetStandAnimation( {idle} )
SetWalkAnimation( {walk} )
SetRunAnimation( {run} )
SetLeftAnimation( {left} )
SetRightAnimation( {right} )
SetObjectLogicalSize( {20 if lead else 12}, 25, 40 )
SetAnimationStandSpeed( 14, 16, 18, 20 )
SetPathing( 1 )
SetObjectFlags( {flags} )
""" + ("SetInactiveAnimation( 912 )\nDefinePlayerCharacter(  )\n" if lead else "") + "return\n"


def _arrange(source: str, actors: tuple, mode: str) -> str:
    for slot, name, shape, position, lead, speak in actors:
        source = _intro(source, slot, name + "_Init", mode, _actor(shape, *position, lead=lead, speak=speak))
        if f"Function {name}_Loop\n" in _entry(source, slot):
            source = _intro(source, slot, name + "_Loop", mode, "return\n")
    return source


def _scene(objects: tuple[int, ...], music: int, *, camera: int | None = None, extra: str = "") -> str:
    camera_setup = f"SetFieldCamera( {camera} )\n" if camera is not None else ""
    actors = "".join(f"InitObject( {uid}, 0 )\n" for uid in objects)
    return LOCK + """\
SetRandomBattleFrequency( 0 )
set VAR_GlobBool_144 = 0
set VAR_GlobBool_155 = 0
set VAR_GlobBool_156 = 0
set VAR_GlobBool_159 = 0
set Field_AmbientSoundState1 = 0
set Field_AmbientSoundState2 = 0
SetDialogProgression( 0 )
""" + actors + camera_setup + extra + f"""\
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
"""


def _heart(source: str) -> str:
    scope = f"{HEART_MODE} && ( VARL_GenBool_13077 != 0 )"
    actor = _entry(source, "5")
    old_flags = "        SetObjectFlags( 9 )\n"
    new_flags = ("        if ( VARL_GenBool_13077 != 0 ) {\n"
                 "            SetObjectFlags( 5 )\n        } else {\n"
                 "            SetObjectFlags( 9 )\n        }\n")
    text = _once(source, actor, _once(actor, old_flags, new_flags))
    activation = (_say(961, 962, 963, 964) + _choice(972, _say(974)) + _say(965, 966)
                  + _glow(137, 149, 180) + f"SetCharacterData( 1, 0, 255, 255, {POST_MAGIC_PRESET} )\n"
                  + f"set {ANCHORED} = 1\n" + "Wait( 20 )\n" + _say(967, 968, 969, 970) + UNLOCK)
    talk = (CHECK + LOCK + _guard(f"{ANCHORED} == 0", activation) + _guard(f"{JUDGED} != 0", _say(971) + UNLOCK)
            + _say(970) + _choice(973) + _transfer(COURT, 740))
    text = _event(text, "5", "Black_MageD_SpeakBTN", 3, scope, talk)
    make_interactive = "SetObjectFlags( 5 )\nreturn\n"
    text = _event(text, "5", "Black_MageD_42", 42, scope, make_interactive)
    freed = "        set VARL_GenBool_13077 = 1\n"
    text = _once(text, freed, freed + "        RunScriptSync( 2, 5, 42 )\n")
    text = _once(text, "        WindowSync( 0, 16, 672 )\n",
                 "        WindowSync( 0, 16, 672 )\n        WindowSync( 0, 16, 960 )\n")
    text = _once(text, "            WindowSync( 0, 16, 677 )\n",
                 "            WindowSync( 0, 16, 677 )\n" + indent(_guard(f"{ANCHORED} == 0", _say(960)), "            "))
    return _once(text, "        InitObject( 8, 0 ) // Varmont\n",
                 indent(_guard(f"{JUDGED} == 0", "InitObject( 8, 0 ) // Varmont\n"), "        "))


def _court(source: str) -> str:
    order = "    SetControlDirection( -12, 0 )\n"
    scene = _scene((5, 4, 17, 12, 1, 7), 27, camera=1, extra=_guard(f"{JUDGED} == 0", "InitObject( 3, 0 )\n"))
    scene += _guard(f"{JUDGED} == 0", _say(960)) + UNLOCK
    text = _once(source, order, order + indent(_guard(COURT_MODE, scene), "    "))
    cast = (
        ("5", "Thorn", VIVI, (0, -7740, -9240, 0), True, False),
        ("4", "Zorn", GARNET, (400, -7740, -9550, 185), False, True),
        ("3", "Queen_Brahne", VARMONT, (0, -7740, -10100, 128), False, False),
        ("PC11", "Beatrix", BEATRIX, (610, -7740, -9390, 128), False, False),
        ("PC3", "Steiner", STEINER, (-610, -7740, -9390, 128), False, False),
        ("1", "Code1", CLERK, (-350, -7740, -9220, 20), False, True),
        ("7", "Alexandrian_SoldierB", MAGUS, (-600, -7740, -9525, 35), False, True),
    )
    text = _arrange(text, cast, COURT_MODE)
    verdict = CHECK + LOCK + _guard(f"{JUDGED} != 0", _transfer(GARDEN, 741)) + _say(*range(961, 972))
    verdict += "RunScriptAsync( 2, 3, 41 )\nWait( 30 )\n" + _say(972, 973) + f"set {JUDGED} = 1\n" + _transfer(GARDEN, 741)
    text = _event(text, "4", "Zorn_SpeakBTN", 3, COURT_MODE, verdict)
    text = _event(text, "3", "Queen_Brahne_41", 41, COURT_MODE, "SetObjectFlags( 14 )\nreturn\n")
    text = _event(text, "1", "Code1_SpeakBTN", 3, COURT_MODE, CHECK + LOCK + _say(974) + UNLOCK)
    return _event(text, "7", "Alexandrian_SoldierB_SpeakBTN", 3, COURT_MODE, CHECK + LOCK + _say(975) + UNLOCK)


def _garden(source: str) -> str:
    order = "    SetControlDirection( 0, 0 )\n"
    scene = _scene((6, 1, 2), 138) + _guard(f"{GARDEN_SEEN} == 0", _say(980)) + UNLOCK
    text = _once(source, order, order + indent(_guard(GARDEN_MODE, scene), "    "))
    cast = (
        ("PC3", "Steiner", VIVI, (0, -250, -15100, 0), True, False),
        ("1", "Region1", MIKOTO, (-300, -250, -14250, 141), False, True),
        ("2", "Region2", GLIN, (300, -250, -14300, 168), False, True),
    )
    text = _arrange(text, cast, GARDEN_MODE)
    reveal = _say(981) + "Wait( 42 )\n" + _say(*range(982, 990)) + f"set {GARDEN_SEEN} = 1\n"
    mikoto = (CHECK + LOCK + _guard(f"{GARDEN_SEEN} == 0", reveal) + _say(991) + _choice(992)
              + _transfer(VILLAGE, 742))
    text = _event(text, "1", "Region1_SpeakBTN", 3, GARDEN_MODE, mikoto)
    return _event(text, "2", "Region2_SpeakBTN", 3, GARDEN_MODE, CHECK + LOCK + _say(990) + UNLOCK)


def _village(source: str) -> str:
    scene = ("if ( General_LoadedGame == 1 ) {\n    set General_FieldEntrance = 742\n}\n"
             "set General_LoadedGame = 0\nSetControlDirection( 32, 32 )\nSetWeather( 0, 0 )\n"
             + _scene((12, 3, 2, 4, 5, 13, 14), 82, extra="InitRegion( 6, 0 )\n")
             + _guard(f"{EPILOGUE} == 0", _say(960)) + UNLOCK)
    text = _intro(source, "0", "Main_Init", VILLAGE_MODE, scene)
    text = _intro(text, "0", "Main_Loop", VILLAGE_MODE, "return\n")
    cast = (
        ("PC0", "Zidane", VIVI, (-558, 6, -1884, 96), True, False),
        ("3", "Black_MageA", MIKOTO, (-335, 3, -90, 121), False, True),
        ("2", "Code2", MAGUS, (-450, 2, -300, 58), False, True),
        ("4", "Black_MageA", MAGUS, (-590, 0, -330, 80), False, True),
        ("5", "Black_MageD", MAGUS, (-230, 10, -380, 72), False, True),
        ("PC1", "Vivi", GLIN, (-530, 0, -480, 72), False, True),
        ("PC2", "Dagger", QUINA, (-150, 16, -250, 50), False, True),
    )
    text = _arrange(text, cast, VILLAGE_MODE)
    start = CHECK + LOCK + _guard(f"{EPILOGUE} != 0", _say(974) + UNLOCK)
    start += _say(*range(961, 971)) + "Wait( 24 )\n" + _say(971, 972) + _glow(108, 128, 174)
    start += f"set {EPILOGUE} = 1\n" + _say(973) + UNLOCK
    text = _event(text, "2", "Code2_SpeakBTN", 3, VILLAGE_MODE, start)
    for slot, name, number in (("3", "Black_MageA", 975), ("4", "Black_MageA", 976),
                               ("5", "Black_MageD", 977), ("PC1", "Vivi", 978), ("PC2", "Dagger", 979)):
        text = _event(text, slot, name + "_SpeakBTN", 3, VILLAGE_MODE, CHECK + LOCK + _say(number) + UNLOCK)
    return _event(text, "6", "Region6_Range", 2, VILLAGE_MODE, CHECK + _transfer(1450, 721))


def patch_ending(source: str, field: int) -> str:
    text = source.lstrip("\ufeff").replace("\r\n", "\n")
    if re.findall(r"(?m)^#HW fileid (\d+)\b", text) != [str(field)]:
        raise ValueError(f"Esperado apenas o campo {field}")
    return {HEART: _heart, COURT: _court, GARDEN: _garden, VILLAGE: _village}[field](text)


def write_anchored_vivi(package: Path, game: Path) -> tuple[Path, Path]:
    """Cria o conjunto definitivo de Vivi sem comandos ou magias ativas."""
    package, game = package.resolve(), game.resolve()
    if package.is_relative_to(game):
        raise ValueError("Gere os dados fora da instalação")
    data = Path("StreamingAssets/Data/Characters")
    ini = (game / "Memoria.ini").read_text(encoding="utf-8-sig")
    folders = re.search(r"(?m)^FolderNames\s*=\s*(.+)$", ini)
    if not folders:
        raise ValueError("A configuração de mods está ausente")
    active = next(csv.reader([folders[1]], skipinitialspace=True))
    stack = [game / name.strip() for name in active if name.strip() != "OFioDaNevoaFimAto3"] + [game]
    for layer in stack:
        file = layer / data / "CommandSets.csv"
        if file.is_file():
            rows = file.read_text(encoding="utf-8-sig", errors="replace").splitlines()
            if any(row.partition(";")[0].strip() == str(POST_MAGIC_PRESET) for row in rows):
                raise ValueError(f"O preset {POST_MAGIC_PRESET} já existe em {file}")

    ability_folder = data / "Abilities"
    vivi = next((layer / ability_folder / "Vivi.csv" for layer in stack
                 if (layer / ability_folder / "Vivi.csv").is_file()), None)
    if vivi is None:
        raise FileNotFoundError("Conjunto original de habilidades de Vivi")
    lines = [line.strip() for line in vivi.read_text(encoding="utf-8-sig", errors="replace").splitlines()
             if line.strip() and not line.lstrip().startswith("#")]
    if not any(line.startswith("SA:") for line in lines) or not any(line.startswith("AA:") for line in lines):
        raise ValueError("O conjunto original de Vivi precisa de habilidades ativas e de suporte")
    # AP is stored by slot index. Replace retired slots with Void so the other passives retain their AP.
    passives = tuple(line if line.startswith("SA:") and not re.match(r"^SA:54\s*;", line) else "0;0;# Void"
                     for line in lines)
    commands = package / data / "CommandSets.csv"
    abilities = package / ability_folder / f"{POST_MAGIC_PRESET}.csv"
    values = {
        commands: "#! IncludeId\n#! IncludeFullSet\n122;1;4;0;0;14;7;1;4;0;0;14;7;# Vivi apos a Ancora\n",
        abilities: "# Habilidades de suporte após a Âncora\n" + "\n".join(passives) + "\n",
    }
    for path, content in values.items():
        if path.exists() and path.read_text(encoding="utf-8-sig") != content:
            raise ValueError(f"O pacote já contém dados diferentes em {path}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="")
    return commands, abilities
