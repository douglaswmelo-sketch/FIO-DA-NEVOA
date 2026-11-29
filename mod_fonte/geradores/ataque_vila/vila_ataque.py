"""Monta o regresso à Vila dos Magos e a investida de Varmont."""

import re
from textwrap import indent


ENTRADA, CLAREIRA, NAVE = 1450, 1451, 2850
POUSO, VOLTA_DA_CLAREIRA, PASSAGEM, VOLTA_NAVE = 720, 721, 722, 694
INVESTIGACAO = "VARL_GenBool_13058"
VISITA = "VARL_GenBool_13060"
BANCADA = "VARL_GenBool_13061"
ALERTA = "VARL_GenBool_13062"
ATAQUE = "VARL_GenBool_13063"
STORY = f"( General_ScenarioCounter >= 12070 ) && ( {INVESTIGACAO} != 0 ) && ( {VISITA} != 0 )"
GELO, CHUVA, RAIZ = 1004, 1005, 1006
BANK = 37
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")


def _gold(words: str) -> str:
    return f"[C8B040][HSHD]{words}[C8C8C8][HSHD]"


TEXT = {
    530: (f"[EIKO]\nMikoto está na {_gold('clareira')}.\nVamos levar as peças até ela.",
          f"[EIKO]\nMikoto's in the {_gold('clearing')}.\nLet's bring her the shards."),
    531: (f"Mikoto\nPonha o {_gold('Gelo')} e a {_gold('Chuva')} aqui.\nEiko, aproxime a Raiz.",
          f"Mikoto\nPut the {_gold('Ice')} and {_gold('Rain')} here.\nEiko, bring the Root closer."),
    532: ("Mikoto\nSem a matriz, o calor da Âncora\npode rachar as três peças.",
          "Mikoto\nWithout the matrix, the Anchor's\nheat could crack all three shards."),
    533: ("[VIVI]\nDeixa o Gelo e a Chuva aqui.\nOs pequenos têm direito a escolher.",
          "[VIVI]\nLeave the Ice and Rain here.\nThe little ones deserve a choice."),
    534: (f"Mikoto\nLeve a {_gold('Raiz')}. Sozinha, ela pode\nganhar tempo se a mão pesar.",
          f"Mikoto\nKeep the {_gold('Root')}. It can buy you\ntime if your hand grows heavy."),
    535: ("[EIKO]\nEm Iifa também tivemos a Chuva,\na Árvore e a mão de Zidane.",
          "[EIKO]\nAt Iifa we had the Rain, the tree\nand Zidane's hand as well."),
    536: ("Aluno\nProfessor, guardei seu lugar.\nPode sentar bem na frente hoje.",
          "Student\nI saved your seat, teacher.\nYou get to sit in front today."),
    537: (f"[EIKO]\nFreya enviou um mensageiro.\nVamos ao {_gold('posto na entrada')}.",
          f"[EIKO]\nFreya sent a messenger.\nLet's meet him at the {_gold('entrance')}."),
    538: ("Aluno\nVocê volta antes da aula, né?", "Student\nYou'll be back before class, right?"),
    539: (f"Mikoto\nAinda precisamos do {_gold('Gelo')},\nda {_gold('Chuva')} e da {_gold('Raiz')}.",
          f"Mikoto\nWe still need the {_gold('Ice')}, the {_gold('Rain')}\nand the {_gold('Root')}."),
    540: (f"Mensageiro de Freya\nA patrulha de Varmont travou\na {_gold('estrada de Burmecia')}.",
          f"Freya's messenger\nVarmont's patrol blocked\nthe {_gold('road from Burmecia')}."),
    541: ("Mensageiro de Freya\nUm soldado riscou minha carroça\ncom giz no posto de inspeção.",
          "Freya's messenger\nA soldier marked my cart\nwith chalk at the checkpoint."),
    542: ("[VIVI]\nAli. Tinha alguém esperando\na gente parar de olhar.",
          "[VIVI]\nThere. Someone was waiting\nfor us to look away."),
    543: ("O cristal de Mikoto esquenta.", "Mikoto's crystal grows warm."),
    544: ("Mikoto\nVivi! Seguiram o mensageiro.\nEstão indo para a bancada!",
          "Mikoto\nVivi! They followed the messenger.\nThey're heading to the workbench!"),
    545: (f"[VIVI]\nMikoto, sai daí!\nVamos voltar à {_gold('clareira')}.",
          f"[VIVI]\nMikoto, get away from there!\nWe're going back to the {_gold('clearing')}."),
    546: ("Vivi volta à clareira.\nNinguém responde da roda da aula.",
          "Vivi returns to the clearing.\nNo one answers from the circle."),
    547: ("[VIVI]\nOs pequenos... onde estão?", "[VIVI]\nThe little ones... where are they?"),
    548: ("Mikoto\nA Unidade Zero levou os alunos.\nEu não consegui alcançar a carroça.",
          "Mikoto\nUnit Zero took the children.\nI couldn't reach the cart."),
    549: (f"Mikoto\nTambém levaram o {_gold('Gelo')}\ne a {_gold('Chuva')} da bancada.",
          f"Mikoto\nThey took the {_gold('Ice')} and the {_gold('Rain')}\nfrom the workbench too."),
    550: (f"[EIKO]\nVocê ainda está com a {_gold('Raiz')}.\nMe avise se sua mão pesar.",
          f"[EIKO]\nYou still have the {_gold('Root')}.\nTell me if your hand grows heavy."),
    551: ("[STNR]\nMestre Vivi! Varmont tomou a guarda.\nA rainha está presa na torre!",
          "[STNR]\nMaster Vivi! Varmont took the guard.\nThe queen's being held in the tower!"),
    552: ("[ZDNE]\nSteiner! A Dagger está ferida?", "[ZDNE]\nSteiner! Is Dagger hurt?"),
    553: ("[STNR]\nVocê?! Estava vivo esse tempo todo?", "[STNR]\nYou?! You were alive all this time?"),
    554: ("[ZDNE]\nDepois eu explico. Agora conta\no que ela pediu pra vocês fazerem.",
          "[ZDNE]\nI'll explain later. Tell me\nwhat she asked you to do."),
    555: ("Beatrix\nEla mandou salvar esta cópia.\nVejam o selo sob a assinatura.",
          "Beatrix\nShe ordered us to save this copy.\nLook at the seal under the signature."),
    556: (f"Beatrix\nO intendente do Duque mandou\nos carregamentos para {_gold('Dali')}.",
          f"Beatrix\nThe Duke's quartermaster sent\nthe shipments to {_gold('Dali')}."),
    557: ("Mikoto\nTem uma linha sobre testar gente\nque ainda respira por conta própria.",
          "Mikoto\nThere's a line about testing people\nwho still breathe on their own."),
    558: ("[VIVI]\nEntão foi por isso que levaram\nas crianças. A gente vai buscá-las.",
          "[VIVI]\nThat's why they took the children.\nWe're going to get them back."),
    559: (f"Beatrix\nO moinho encobre a rota de Dali.\nLevem o registro de volta à {_gold('nave')}.",
          f"Beatrix\nThe mill hides the route into Dali.\nBring the record back to the {_gold('ship')}."),
    560: ("Mikoto\nA vila está se reunindo.\nEu fico até achar todos os outros.",
          "Mikoto\nThe village is gathering again.\nI'll stay until we find the others."),
    561: (f"Mensageiro de Freya\nVá à {_gold('clareira')}.\nVou mandar notícias a Burmecia.",
          f"Freya's messenger\nGet to the {_gold('clearing')}.\nI'll send word to Burmecia."),
    562: (f"[EIKO]\nPrimeiro vamos falar com {_gold('Mikoto')}\ne ver o que aconteceu aos alunos.",
          f"[EIKO]\nLet's speak to {_gold('Mikoto')} first\nand find out about the children."),
    563: (f"Mikoto\nO destino é {_gold('Dali')}. O registro de\nBeatrix aponta para o moinho.",
          f"Mikoto\nThe trail leads to {_gold('Dali')}.\nBeatrix's record points to the mill."),
    564: (f"[EIKO]\nO {_gold('mensageiro')} está no caminho\npara o ponto de pouso.",
          f"[EIKO]\nThe {_gold('messenger')} is on the path\nto the landing site."),
}


VIVI = (8, 61, 148, 571, 419, 917, 918)
MIKOTO = (539, 87, 1717, 1738, 1726, 1730, 1734)
EIKO = (443, 63, 7503, 7518, 7506, 7516, 7514)
STUDENT = (53, 87, 1257, 1255, 1243, 1248, 1244)
MESSENGER = (66, 100, 4676, 4699, 4678, 4680, 4686)
WATCHER = (118, 87, 1921, 1920, 1924, 1926, 1918)
ZIDANE = (98, 93, 200, 25, 38, 40, 41)
BEATRIX = (204, 100, 2978, 2975, 2981, 2980, 2974)
STEINER = (5489, 104, 2001, 1996, 2005, 1986, 2010)


def _lines(*rows: int) -> str:
    return "".join(f"WindowSync( 0, 16, {number} )\n" for number in rows)


def _branch(condition: str, body: str) -> str:
    return f"if ( {condition} ) {{\n{indent(body, '    ')}}}\n"


def _guard(body: str) -> str:
    return indent(_branch(STORY, body), "    ")


def _unlock() -> str:
    return """\
set VAR_GlobBool_158 = 1
SetTriangleFlagMask( 255 )
EnableMove(  )
EnableMenu(  )
return
"""


LOCK = """\
DisableMove(  )
DisableMenu(  )
set VAR_GlobBool_158 = 0
"""


def _actor(actor: tuple[int, ...], pos: tuple[int, int, int], direction: int, flags: int,
           *, player: bool = False) -> str:
    model, size, idle, walk, run, left, right = actor
    x, y, z = pos
    body = f"""\
SetModel( {model}, {size} )
CreateObject( {x}, {z} )
MoveInstantXZY( {x}, {y}, {z} )
TurnInstant( {direction} )
SetStandAnimation( {idle} )
SetWalkAnimation( {walk} )
SetRunAnimation( {run} )
SetLeftAnimation( {left} )
SetRightAnimation( {right} )
SetObjectLogicalSize( {20 if flags != 9 else 6}, 24, 37 )
SetObjectFlags( {flags} )
SetPathing( 1 )
"""
    if player:
        body += "SetInactiveAnimation( 912 )\nDefinePlayerCharacter(  )\n"
    return body + "return\n"


def _scene_sound(music: bool) -> str:
    if not music:
        return "RunSoundCode( 265, 65535 )\nset VAR_GlobBool_167 = 0\n"
    return """\
RunSoundCode( 0, 82 )
while ( SyncSounds != 0 ) {
    Wait( 1 )
}
set Field_MusicVolume = 100
RunSoundCode1( 16897, 82, Field_MusicVolume )
set VAR_GlobBool_167 = 0
"""


def _start(field: int) -> str:
    direction = 12 if field == ENTRADA else 32
    opening = f"""\
{LOCK}if ( General_LoadedGame == 1 ) {{
    set General_FieldEntrance = 10000
}}
set General_LoadedGame = 0
SetControlDirection( {direction}, {direction} )
SetRandomBattleFrequency( 0 )
SetWeather( 0, 0 )
set VAR_GlobBool_144 = 0
set VAR_GlobBool_155 = 0
set VAR_GlobBool_156 = 0
set VAR_GlobBool_159 = 0
InitObject( 12, 0 )
InitRegion( 6, 0 )
"""
    if field == ENTRADA:
        opening += ("InitRegion( 7, 0 )\n"
                    + _branch(f"( {BANCADA} != 0 ) && ( {ATAQUE} == 0 )", "InitObject( 2, 0 )\n"))
    else:
        opening += ("InitObject( 3, 0 )\nInitObject( 13, 0 )\n"
                    + _branch(f"{ALERTA} == 0", "InitObject( 4, 0 )\nInitObject( 5, 0 )\n")
                    + _branch(f"{ATAQUE} != 0", "InitObject( 14, 0 )\nInitObject( 1, 0 )\nInitObject( 2, 0 )\n"))
    opening += (f"if ( {ALERTA} == 0 ) {{\n" + indent(_scene_sound(True), "    ")
                + "} else {\n" + indent(_scene_sound(False), "    ") + "}\n"
                "SetTriangleFlagMask( 255 )\nWait( 2 )\nCalculateScreenPosition( 250 )\n"
                "FadeFilter( 7, 16, 255, 0, 0, 0 )\nWait( 17 )\n")
    if field == ENTRADA:
        opening += _branch(f"( General_FieldEntrance == {POUSO} ) && ( {BANCADA} == 0 )", _lines(530))
    else:
        opening += _branch(f"( {ALERTA} != 0 ) && ( {ATAQUE} == 0 )", _lines(546))
    return opening + "set VAR_GlobBool_159 = 1\n" + _unlock()


def _goto(field: int, entrance: int) -> str:
    return f"""\
set VAR_GlobBool_162 = 1
set VAR_GlobBool_163 = 1
CalculateExitPosition(  )
ExitField(  )
{LOCK}SetTriangleFlagMask( 127 )
PreloadField( 5, {field} )
set VAR_GlobInt16_21 = {field}
FadeFilter( 6, 24, 255, 255, 255, 255 )
Wait( 25 )
set General_FieldEntrance = {entrance}
Field( {field} )
return
"""


def _prepare() -> str:
    missing = " || ".join(f"( GetItemCount(ConvertKeyItemId({item})) == 0 )" for item in (GELO, CHUVA, RAIZ))
    return (_branch(missing, _lines(539) + _unlock())
            + _lines(531)
            + "FadeFilter( 4, 12, 255, 130, 172, 151 )\nWait( 13 )\n"
              "FadeFilter( 4, 16, 255, 0, 0, 0 )\nWait( 17 )\n"
            + _lines(532, 533, 534, 535, 536, 537)
            + f"set {BANCADA} = 1\n" + _unlock())


def _messenger() -> str:
    return (LOCK + _branch(f"{ALERTA} != 0", _lines(561) + _unlock())
            + "TurnTowardObject( 250, 16 )\nWaitTurn(  )\n"
            + _lines(540, 541)
            + "InitObject( 3, 0 )\nWait( 2 )\nRunScriptAsync( 2, 3, 45 )\n"
            + _lines(542)
            + "RunSoundCode( 265, 65535 )\nset VAR_GlobBool_167 = 0\n"
              "FadeFilter( 4, 6, 255, 187, 83, 41 )\nWait( 7 )\n"
              "FadeFilter( 4, 19, 255, 0, 0, 0 )\nWait( 20 )\n"
            + _lines(543, 544, 545)
            + f"set {ALERTA} = 1\n" + _unlock())


def _raid() -> str:
    return (_lines(547, 548, 549)
            + f"RemoveItem( ConvertKeyItemId({GELO}), 1 )\nRemoveItem( ConvertKeyItemId({CHUVA}), 1 )\n"
            + _lines(550)
            + "InitObject( 14, 0 ) // Beatrix\nInitObject( 1, 0 ) // Steiner\n"
              "InitObject( 2, 0 ) // Zidane\nWait( 18 )\n"
            + _lines(551, 552, 553, 554, 555, 556, 557, 558, 559)
            + f"set {ATAQUE} = 1\n" + _unlock())


def _talk_mikoto() -> str:
    return (LOCK + "TurnTowardObject( 250, 16 )\nWaitTurn(  )\n"
            + _branch(f"{ATAQUE} != 0", _lines(560, 563) + _unlock())
            + _branch(f"{ALERTA} != 0", _raid())
            + _branch(f"{BANCADA} != 0", _lines(564) + _unlock())
            + _prepare())


MOVING = "    ifnot ( IsMovementEnabled ) {\n        return\n    }\n"


def _entry(source: str, marker: str) -> str:
    entries = re.findall(rf"(?ms)^#HW newentry {marker}\b.*?(?=^#HW newentry |\Z)", source)
    if len(entries) != 1:
        raise ValueError(f"O export da Vila precisa de uma entrada {marker}.")
    return entries[0]


def _insert(source: str, marker: str, function: str, body: str, *, after_moving: bool = False) -> str:
    entry = _entry(source, marker)
    cue = f"Function {function}\n" + (MOVING if after_moving else "")
    if entry.count(cue) != 1:
        raise ValueError(f"A função {function} da entrada {marker} mudou.")
    patched = entry.replace(cue, cue + _guard(body), 1)
    return source.replace(entry, patched, 1)


def _new(source: str, marker: str, function: str, tag: int, body: str) -> str:
    entry = _entry(source, marker)
    if re.search(rf"(?m)^#HW newfunction {tag}\b", entry):
        raise ValueError(f"A função {tag} da entrada {marker} já existe.")
    standard = MOVING if tag == 3 else ""
    added = f"\n\n#HW newfunction {tag}\nFunction {function}\n{standard}{_guard(body)}    return\n\n\n"
    return source.replace(entry, entry.rstrip() + added, 1)


def _common(source: str, field: int) -> str:
    source = _insert(source, "0", "Main_Init", _start(field))
    source = _insert(source, "0", "Main_Reinit", "SetRandomBattleFrequency( 0 )\n" + _unlock())
    return _insert(source, "0", "Main_Loop", "return\n")


def _outside(source: str) -> str:
    source = _common(source, ENTRADA)
    player = _branch(f"General_FieldEntrance == {VOLTA_DA_CLAREIRA}", _actor(VIVI, (-122, 26, -2169), 168, 7, player=True))
    player += _actor(VIVI, (183, 218, -4619), 124, 7, player=True)
    source = _insert(source, "PC0", "Zidane_Init", player)
    source = _insert(source, "2", "Black_MageD_Init", _actor(MESSENGER, (-140, 218, -3150), 171, 5))
    source = _insert(source, "2", "Black_MageD_SpeakBTN", _messenger(), after_moving=True)
    source = _insert(source, "2", "Black_MageD_CardBTN", "return\n")
    source = _insert(source, "3", "Black_MageA_Init", _actor(WATCHER, (-300, 218, -3380), 3, 9))
    source = _insert(source, "3", "Black_MageA_Loop", "return\n")
    source = _new(source, "3", "Black_MageA_45", 45,
                  "SetWalkSpeed( 65 )\nInitWalk(  )\nWalk( -100, -3000 )\n"
                  "InitWalk(  )\nWalk( -180, -2850 )\nSetObjectFlags( 14 )\nreturn\n")
    source = _insert(source, "7", "Region7_Range", _goto(CLAREIRA, PASSAGEM), after_moving=True)
    source = _insert(source, "6", "Region6_Range", "Bubble( 1 )\nreturn\n", after_moving=True)
    leave = (LOCK + _branch(f"( {ALERTA} != 0 ) && ( {ATAQUE} == 0 )", _lines(562) + _unlock())
             + "EnableDialogChoices( 3, 1 )\nWindowSync( 0, 16, 565 )\n"
             + _branch("GetDialogChoice != 0", _unlock()) + _goto(NAVE, VOLTA_NAVE))
    return _new(source, "6", "Region6_SpeakBTN", 3, leave)


def _clearing(source: str) -> str:
    source = _common(source, CLAREIRA)
    source = _insert(source, "PC0", "Zidane_Init", _actor(VIVI, (-558, 6, -1884), 96, 7, player=True))
    source = _insert(source, "PC1", "Vivi_Init", _actor(EIKO, (-455, 3, -360), 58, 9))
    source = _insert(source, "PC2", "Dagger_Init", _actor(BEATRIX, (-150, 16, -250), 50, 9))
    source = _insert(source, "3", "Black_MageA_Init", _actor(MIKOTO, (-330, 3, -65), 121, 5))
    source = _insert(source, "3", "Black_MageA_SpeakBTN", _talk_mikoto(), after_moving=True)
    source = _insert(source, "3", "Black_MageA_CardBTN", "return\n")
    source = _insert(source, "4", "Black_MageA_Init", _actor(STUDENT, (-580, 0, -300), 80, 5))
    source = _new(source, "4", "Black_MageA_SpeakBTN", 3, LOCK + _lines(538) + _unlock())
    source = _insert(source, "5", "Black_MageD_Init", _actor(STUDENT, (-530, 0, -480), 72, 9))
    source = _insert(source, "1", "Code1_Init", _actor(STEINER, (-340, 7, -260), 102, 9))
    source = _insert(source, "1", "Code1_Loop", "return\n")
    source = _insert(source, "2", "Code2_Init", _actor(ZIDANE, (-310, 5, -130), 192, 9))
    source = _insert(source, "2", "Code2_Loop", "return\n")
    return _insert(source, "6", "Region6_Range", _goto(ENTRADA, VOLTA_DA_CLAREIRA), after_moving=True)


def patch_vila(ato1_source: str) -> dict[int, str]:
    source = ato1_source.lstrip("\ufeff").replace("\r\n", "\n")
    result = {}
    for field, patch in ((ENTRADA, _outside), (CLAREIRA, _clearing)):
        matches = re.findall(rf"(?ms)^#HW fileid {field}\b.*?(?=^#HW fileid |\Z)", source)
        if len(matches) != 1:
            raise ValueError(f"O export do Ato 1 precisa de um bloco para o campo {field}.")
        result[field] = patch(matches[0]).rstrip() + "\n"
    return result


def vila_text() -> str:
    rows = ["#HW filetype TEXT", "", f"#HW fileid {BANK} // Black Mage Village (1)"]
    for number, (portuguese, english) in TEXT.items():
        rows.append(f"#HW text {number}")
        for locale in LANGUAGES:
            body = portuguese if locale == "us" else english
            lines = len(body.splitlines())
            rows.extend((f"#HW language {locale}", f"[STRT=230,{lines}][MPOS=32,127][FLIM]{body}", ""))
    rows.append("#HW text 565")
    for locale in LANGUAGES:
        prompt, yes, no = ("Voltar à nave do Cid?", "Embarcar", "Ficar na vila") if locale == "us" else (
            "Return to Cid's ship?", "Board the ship", "Stay in the village"
        )
        rows.extend((f"#HW language {locale}", f"[STRT=210,4][PCHC=2,1][IMME]{prompt}\n"
                     f"[CHOO][MOVE=18,0]{yes}\n[MOVE=18,0]{no}", ""))
    return "\n".join(rows)
