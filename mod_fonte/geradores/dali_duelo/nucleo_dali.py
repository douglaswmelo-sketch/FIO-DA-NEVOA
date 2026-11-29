"""Encadeia as cápsulas de Dali, o duelo de Vivi e o controle de emergência."""

import re
from textwrap import indent


CAPSULES, CORE = 402, 400
FROM_WORKSHOP, TO_CORE, BACK_TO_CAPSULES = 734, 736, 737
CAPSULES_STABLE = "VARL_GenBool_13070"
DOOR_OPEN = "VARL_GenBool_13068"
DUEL_DONE = "VARL_GenBool_13069"
SURRENDER = "VARL_GenBool_13071"
STORY = (
    "( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13063 != 0 )"
    " && ( VARL_GenBool_13064 != 0 ) && ( VARL_GenBool_13065 != 0 )"
    " && ( VARL_GenBool_13029 != 0 ) && ( VARL_GenBool_13030 == 0 ) && ( VARL_GenBool_13031 == 0 )"
)
CORE_READY = f"{STORY} && ( VARL_GenBool_13066 != 0 ) && ( {DOOR_OPEN} != 0 )"
CORE_ACTIVE = f"{CORE_READY} && ( General_FieldEntrance == {TO_CORE} )"
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")


def _yellow(phrase: str) -> str:
    return f"[C8B040][HSHD]{phrase}[C8C8C8][HSHD]"


TEXT = {
    590: (f"Glin\nA trava cede pelo {_yellow('duto auxiliar')}.\nÉ o desvio que a Eiko viu no mapa.",
          f"Glin\nThe latch opens at the {_yellow('service pipe')}.\nIt's the bypass Eiko saw on the map."),
    591: ("[EIKO]\nO ar continua passando.\nVamos pelo corredor.", "[EIKO]\nThe air is still flowing.\nLet's take the corridor."),
    592: ("Unidade Zero\nAcesso negado. Retornem.", "Unit Zero\nAccess denied. Turn back."),
    593: ("[VIVI]\nEu quero tentar falar com ele.\nFiquem aqui, por favor.",
          "[VIVI]\nI want to try talking to him.\nWill you wait here, please?"),
    594: (f"[EIKO]\nA gente fica. Se precisar da gente,\n{_yellow('levanta a mão')}.",
          f"[EIKO]\nWe'll wait. {_yellow('Raise your hand')}\nif you need us."),
    595: ("[VIVI]\nUma mão. E ninguém some\nsem avisar.", "[VIVI]\nOne hand. And nobody disappears\nwithout a word."),
    596: ("[QUIN]\nQuina fica. Se demorar,\nQuina guarda sopa pro Vivi.",
          "[QUIN]\nQuina stay. If Vivi take long,\nQuina save him some soup."),
    597: (f"[VIVI]\nEu vou {_yellow('Conversar')}.\nEles já deram ordens demais.",
          f"[VIVI]\nI'll {_yellow('Talk')}.\nThey've had enough orders."),
    598: ("[EIKO]\nRespira. O sinal ainda vale.\nA gente espera até você chamar.",
          "[EIKO]\nBreathe. The signal still stands.\nWe'll wait until you call."),
    599: ("Unidade Zero\nA ordem ainda está aqui.\nMas eu consigo abaixar a mão.",
          "Unit Zero\nThe order is still there.\nBut I can lower my hand."),
    600: ("Unidade Zero\nVivi. O que eu sou?", "Unit Zero\nVivi. What am I?"),
    601: ("[VIVI]\nEu demorei muito pra começar\na responder isso. Mas eu te ajudo.",
          "[VIVI]\nIt took me a long time to even\nstart answering. But I'll help you."),
    602: ("Glin\nAinda tem um fio puxando ele.\nVi isso nas raízes da Floresta.",
          "Glin\nThere's still a thread pulling him.\nI saw it in the roots of the Forest."),
    603: (f"Unidade Zero\nA passagem está livre. Usem o\n{_yellow('controle de emergência')} no fim.",
          f"Unit Zero\nThe passage is clear. Use the\n{_yellow('emergency controls')} at the end."),
    604: ("Unidade Zero\nEu vou segurar a trava.\nÉ uma escolha minha.",
          "Unit Zero\nI'll hold the latch.\nThat's my choice."),
    605: (f"A ligação não responde daqui.\nA {_yellow('Unidade Zero')} guarda o comando.",
          f"The circuit won't respond here.\n{_yellow('Unit Zero')} guards the switch."),
    606: ("Mikoto\nPodemos desviar o ar e impedir\na drenagem por um tempo.",
          "Mikoto\nWe can divert the air and stop\nthe drain for a while."),
    607: ("[EIKO]\nVamos dar ar pras cápsulas primeiro.\nDepois vemos como soltar as travas.",
          "[EIKO]\nLet's get air to the capsules first.\nThen we'll work on the latches."),
    608: ("A tubulação perde pressão.\nAs cápsulas recuperam o ar.",
          "The pipes ease. Air flows\nback into the capsules."),
    609: ("Aluno\nProfessor? Ele falou que a gente\ntinha que dormir pra ficar forte.",
          "Student\nTeacher? He said we had to sleep\nto grow strong."),
    610: ("[VIVI]\nVocê pode ficar acordado comigo.\nVamos contar devagar.",
          "[VIVI]\nYou can stay awake with me.\nWe'll count slowly."),
    611: (f"Mikoto\nAgora eles têm ar. As travas só\ncedem no {_yellow('Coração da Âncora')}.",
          f"Mikoto\nThey have air now. Only the\n{_yellow('Heart of the Anchor')} can unlock them."),
    612: ("Glin\nEnquanto eles contam, eu escuto.\nPode demorar o tempo que for.",
          "Glin\nI'll listen while they count.\nHowever long it takes."),
    613: ("O ar segue pelas cápsulas.\nOs alunos respondem do outro lado.",
          "Air is flowing through the capsules.\nThe children answer from inside."),
    614: ("[EIKO]\nAs vozes vêm do outro lado\nda máquina. Estamos perto.",
          "[EIKO]\nThe voices are coming from behind\nthe machine. We're close."),
}

PROMPTS = {
    615: (("Passagem para o núcleo", "Entrar no núcleo", "Ficar nas cápsulas"),
          ("Passage to the core", "Enter the core", "Stay in the capsule room")),
    616: (("A Unidade Zero bloqueia o caminho.", "Falar com a Unidade Zero", "Esperar"),
          ("Unit Zero blocks the way.", "Speak to Unit Zero", "Wait")),
    617: (("Controle de emergência", "Desviar o ar para as cápsulas", "Deixar como está"),
          ("Emergency controls", "Divert air to the capsules", "Leave it alone")),
    618: (("Voltar à sala das cápsulas?", "Voltar às cápsulas", "Ficar no núcleo"),
          ("Return to the capsule room?", "Go back to the capsules", "Stay in the core")),
}


def core_text() -> str:
    rows = ["#HW filetype TEXT", "", "#HW fileid 50 // Dali Underground"]
    for number in sorted(TEXT.keys() | PROMPTS.keys()):
        rows.append(f"#HW text {number}")
        for locale in LANGUAGES:
            lang = int(locale != "us")
            rows.append(f"#HW language {locale}")
            if number in PROMPTS:
                title, first, cancel = PROMPTS[number][lang]
                rows.append(f"[STRT=245,4][PCHC=2,1][IMME]{title}\n[CHOO][MOVE=18,0]{first}\n[MOVE=18,0]{cancel}")
            else:
                body = TEXT[number][lang]
                rows.append(f"[STRT=244,{len(body.splitlines())}][FLIM]{body}")
            rows.append("")
    return "\n".join(rows)


def _once(source: str, cue: str, replacement: str) -> str:
    if source.count(cue) != 1:
        raise ValueError(f"Núcleo de Dali: trecho inesperado {cue.splitlines()[0]!r}")
    return source.replace(cue, replacement, 1)


def _branch(condition: str, body: str, otherwise: str = "") -> str:
    text = f"if ( {condition} ) {{\n" + indent(body, "    ")
    if otherwise:
        text += "} else {\n" + indent(otherwise, "    ")
    return text + "}\n"


def _say(*numbers: int) -> str:
    return "".join(f"WindowSync( 0, 16, {number} )\n" for number in numbers)


def _choice(number: int) -> str:
    return "EnableDialogChoices( 3, 1 )\n" + _say(number)


def _field(source: str, number: int) -> str:
    source = source.lstrip("\ufeff").replace("\r\n", "\n")
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(number)]:
        raise ValueError(f"Esperado apenas o campo {number}")
    return source


LOCK = "DisableMove(  )\nDisableMenu(  )\nset VAR_GlobBool_158 = 0\n"
UNLOCK = ("set VAR_GlobBool_159 = 1\nset VAR_GlobBool_158 = 1\nSetTriangleFlagMask( 255 )\n"
          "EnableMenu(  )\nEnableMove(  )\nreturn\n")
CAN_INTERACT = "ifnot ( IsMovementEnabled ) {\n    return\n}\n"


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


def patch_capsules(source: str) -> str:
    """Abre a porta do capítulo anterior só depois do primeiro resgate."""
    text = _field(source, CAPSULES)
    original_condition = f"{STORY} && ( General_FieldEntrance == {FROM_WORKSHOP} )"
    entrances = (f"( ( General_FieldEntrance == {FROM_WORKSHOP} )"
                 f" || ( General_FieldEntrance == {BACK_TO_CAPSULES} ) )")
    if original_condition not in text:
        raise ValueError("Faltou o modo do primeiro resgate no campo 402")
    text = text.replace(original_condition, f"{STORY} && {entrances}")
    spawn = "        CreateObject( -1203, -82 )\n        MoveInstantXZY( -1203, 18, -82 )\n        TurnInstant( 130 )\n"
    return_point = "CreateObject( -555, 7100 )\nMoveInstantXZY( -555, 12, 7100 )\nTurnInstant( 128 )\n"
    text = _once(text, spawn, indent(_branch(f"General_FieldEntrance == {BACK_TO_CAPSULES}", return_point,
                                              spawn.replace("        ", "")), "        "))
    opening = (_branch(f"{DOOR_OPEN} == 0", _say(590, 591) + f"set {DOOR_OPEN} = 1\n") + _choice(615)
               + _branch("GetDialogChoice != 0", UNLOCK) + _transfer(CORE, TO_CORE))
    old = "        WindowSync( 0, 16, 585 )\n        WindowSync( 0, 16, 588 )\n" + indent(UNLOCK, "        ")
    return _once(text, old, indent(opening, "        "))


def _entry(text: str, marker: str) -> str:
    matches = re.findall(rf"(?ms)^#HW newentry {marker}\b.*?(?=^#HW newentry |\Z)", text)
    if len(matches) != 1:
        raise ValueError(f"O núcleo precisa de uma entrada {marker}")
    return matches[0]


def _inside(text: str, entry: str, function: str, body: str) -> str:
    original = _entry(text, entry)
    cue = f"Function {function}\n"
    block = indent(_branch(CORE_ACTIVE, body), "    ")
    return _once(text, original, _once(original, cue, cue + block))


def _new(text: str, entry: str, function: str, tag: int, body: str) -> str:
    block = _entry(text, entry)
    if re.search(rf"(?m)^#HW newfunction {tag}\b", block):
        raise ValueError(f"A entrada {entry} já tem a função {tag}")
    added = f"\n\n#HW newfunction {tag}\nFunction {function}\n{indent(_branch(CORE_ACTIVE, body), '    ')}    return\n\n\n"
    return _once(text, block, block.rstrip() + added)


def _actor(shape: tuple[int, ...], point: tuple[int, int], direction: int, flags: int,
           *, lead: bool = False) -> str:
    model, size, idle, walk, run, left, right = shape
    x, z = point
    setup = f"""\
SetModel( {model}, {size} )
CreateObject( {x}, {z} )
MoveInstantXZY( {x}, -399, {z} )
TurnInstant( {direction} )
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
        setup += "SetInactiveAnimation( 912 )\nDefinePlayerCharacter(  )\n"
    return setup + "return\n"


VIVI = (8, 61, 148, 571, 419, 917, 918)
EIKO = (443, 63, 7503, 7518, 7506, 7516, 7514)
GLIN = (662, 61, 148, 571, 419, 917, 918)
QUINA = (273, 92, 3228, 3237, 3230, 3235, 3227)
ZERO = (53, 87, 1257, 1255, 1243, 1248, 1244)


def _initialize() -> str:
    return LOCK + """\
SetRandomBattleFrequency( 0 )
set VAR_GlobBool_144 = 0
set VAR_GlobBool_155 = 0
set VAR_GlobBool_156 = 0
set VAR_GlobBool_159 = 0
set Field_AmbientSoundState1 = 2
set Field_AmbientSoundState2 = 0
InitObject( 9, 0 ) // Vivi
InitObject( 10, 0 ) // Eiko
InitObject( 11, 0 ) // Glin
InitObject( 3, 0 ) // Quina
InitObject( 5, 0 ) // Unidade Zero
InitRegion( 2, 0 ) // Volta
InitRegion( 8, 0 ) // Controle de emergência
RunSoundCode( 0, 30 ) // The Evil Within
while ( SyncSounds != 0 ) {
    Wait( 1 )
}
set Field_MusicVolume = 110
RunSoundCode1( 16897, 30, Field_MusicVolume )
set VAR_GlobBool_167 = 0
RunSoundCode3( 53376, 1493, 0, -128, 87 )
RunSoundCode3( 54145, 1493, 0, -128, 87 )
SetTriangleFlagMask( 255 )
Wait( 2 )
CalculateScreenPosition( 250 )
FadeFilter( 7, 16, 255, 0, 0, 0 )
Wait( 17 )
""" + _branch(f"{DUEL_DONE} == 0", _say(614)) + UNLOCK


def _party(before: bool) -> str:
    members = [f"VAR_LocUInt8_{i}" for i in range(3, 7)]
    snapshot = "".join(f"set {member} = GetPartyMember({slot})\n" for slot, member in enumerate(members))
    remove = "".join(_branch(f"{member} < 12", f"RemoveParty( {member} )\n") for member in members)
    restore = "".join(_branch(f"{member} < 12", f"set VAR_GlobBool_147 = AddParty({member})\n") for member in members)
    if before:
        return snapshot + remove + "set VAR_GlobBool_147 = AddParty(1)\n"
    return "RemoveParty( 1 )\n" + restore


def _duel(battle: int) -> str:
    return (CAN_INTERACT + LOCK + _branch(f"{DUEL_DONE} != 0", _say(604) + UNLOCK)
            + _choice(616) + _branch("GetDialogChoice != 0", UNLOCK)
            + _say(592, 593, 594, 595, 596, 597)
            + _branch("GetHP(1) < ( ( GetMaxHP(1) * 3 ) / 4 )", "SetHP( 1, ( GetMaxHP(1) * 3 ) / 4 )\n")
            + _party(True)
            + f"set {SURRENDER} = 0\nset VARL_GenBool_13072 = 0\nset VARL_GenBool_13073 = 0\n"
            + "SetCharacterData( 1, 0, 255, 255, 121 )\n"
            + f"BattleEx( 1, 0, {battle} )\n"
            + "SetCharacterData( 1, 0, 255, 255, 1 )\n"
            + _party(False)
            + "Wait( 2 )\nSetTriangleFlagMask( 255 )\nFadeFilter( 7, 16, 255, 0, 0, 0 )\nWait( 17 )\n"
            + _branch(f"( {SURRENDER} == 0 ) || ( ( GetBattleResult != 1 ) && ( GetBattleResult != 2 ) )",
                      _say(598) + UNLOCK)
            + f"set {DUEL_DONE} = 1\n"
            + "TurnTowardObject( 250, 10 )\nWaitTurn(  )\n" + _say(599, 600, 601, 602, 603, 604)
            + "MoveInstantXZY( -1980, -399, -700 )\nTurnInstant( 66 )\n" + UNLOCK)


def _console() -> str:
    return (CAN_INTERACT + LOCK + _branch(f"{DUEL_DONE} == 0", _say(605) + UNLOCK)
            + _branch(f"{CAPSULES_STABLE} != 0", _say(613) + UNLOCK)
            + _say(606, 607) + _choice(617) + _branch("GetDialogChoice != 0", UNLOCK)
            + "FadeFilter( 4, 10, 255, 121, 168, 148 )\nWait( 11 )\n"
              "FadeFilter( 4, 16, 255, 0, 0, 0 )\nWait( 17 )\n"
            + _say(608, 609, 610, 611, 612) + f"set {CAPSULES_STABLE} = 1\n" + UNLOCK)


def patch_core(source: str, battle: int = 922) -> str:
    """Cria o corredor do duelo e permite aliviar a drenagem das cápsulas."""
    text = _field(source, CORE)
    entry = "    SetControlDirection( -16, 0 )\n"
    resume = indent(_branch(f"{CORE_READY} && ( General_FieldEntrance == 10000 )",
                            f"set General_FieldEntrance = {TO_CORE}\n"), "    ")
    text = _once(text, entry, entry + resume + indent(_branch(CORE_ACTIVE, _initialize()), "    "))
    text = _inside(text, "0", "Main_Loop", "return\n")
    text = _new(text, "0", "Main_Reinit", 10, "SetRandomBattleFrequency( 0 )\nreturn\n")
    for marker, name, shape, point, direction, flags in (
        ("PC0", "Zidane", VIVI, (-2306, -2279), 83, 7),
        ("PC1", "Vivi", EIKO, (-2160, -2020), 121, 9),
        ("PC2", "Dagger", GLIN, (-1910, -1865), 111, 9),
        ("3", "Black_MageD", QUINA, (-2055, -2320), 106, 9),
    ):
        text = _inside(text, marker, f"{name}_Init", _actor(shape, point, direction, flags, lead=(marker == "PC0")))
        text = _inside(text, marker, f"{name}_Loop", "return\n")
    zero = _branch(f"{DUEL_DONE} != 0", _actor(ZERO, (-1980, -700), 66, 5))
    zero += _actor(ZERO, (-1570, -1240), 214, 5)
    text = _inside(text, "5", "Black_MageD_Init", zero)
    text = _inside(text, "5", "Black_MageD_Loop", "return\n")
    opponent = _entry(text, "5")
    text = _once(text, opponent, _once(opponent, "allocate 3\n", "allocate 7\n"))
    text = _new(text, "5", "Black_MageD_SpeakBTN", 3, _duel(battle))

    for marker, region, polygon, action in (
        ("2", "Entry2", "( -2280, -2650 ), ( -2020, -2650 ), ( -2020, -2400 ), ( -2280, -2400 )",
         CAN_INTERACT + LOCK + _choice(618) + _branch("GetDialogChoice != 0", UNLOCK)
         + _transfer(CAPSULES, BACK_TO_CAPSULES)),
        ("8", "Entry8", "( -1620, -890 ), ( -1280, -890 ), ( -1280, -600 ), ( -1620, -600 )", _console()),
    ):
        text = _inside(text, marker, f"{region}_Init", f"SetRegion( {polygon} )\nreturn\n")
        text = _new(text, marker, f"{region}_Range", 2, CAN_INTERACT + "Bubble( 1 )\nreturn\n")
        text = _new(text, marker, f"{region}_SpeakBTN", 3, action)
    return text
