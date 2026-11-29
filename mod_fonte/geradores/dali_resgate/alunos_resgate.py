"""Primeiro resgate na sala de produção de Dali, após a oficina de Carbuncle."""

import re
from textwrap import indent


FIELD = 402
WORKSHOP = 405
RESCUE_ENTRANCE = 734
WORKSHOP_RETURN = 735
BANK = 50
OPENED = "VARL_GenBool_13066"
HEARD = "VARL_GenBool_13067"
ACTIVE = (
    "( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13063 != 0 )"
    " && ( VARL_GenBool_13064 != 0 ) && ( VARL_GenBool_13065 != 0 )"
    " && ( VARL_GenBool_13029 != 0 ) && ( VARL_GenBool_13030 == 0 ) && ( VARL_GenBool_13031 == 0 )"
    f" && ( General_FieldEntrance == {RESCUE_ENTRANCE} )"
)
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")


def _gold(phrase: str) -> str:
    return f"[C8B040][HSHD]{phrase}[C8C8C8][HSHD]"


LINES = {
    570: ("Aluno\nProfessor? Eu ouvi o senhor!", "Student\nTeacher? I heard you!"),
    571: ("[VIVI]\nEu tô aqui. Vou chegar mais perto.", "[VIVI]\nI'm here. I'm coming closer."),
    572: (f"[EIKO]\nA {_gold('válvula auxiliar')} fica junto\nao primeiro tubo. Vamos até ela.",
          f"[EIKO]\nThe {_gold('service valve')} is beside\nthe first pipe. Let's go there."),
    573: (f"[EIKO]\nA luz de Carbuncle mostrou que\nesta cápsula tem {_gold('um desvio próprio')}.",
          f"[EIKO]\nCarbuncle's light showed that\nthis pod has {_gold('its own bypass')}."),
    574: ("[EIKO]\nPodemos isolar esta cápsula\nsem cortar o ar das outras.",
          "[EIKO]\nWe can isolate this pod and\nkeep the others' air flowing."),
    575: ("[VIVI]\nLembra da nossa aula? Respira\ncomigo até o vidro subir.",
          "[VIVI]\nRemember our lesson? Breathe\nwith me until the glass lifts."),
    577: ("A pressão baixa. A trava se solta.", "The pressure drops. The latch lets go."),
    578: ("Aluno\nContei as estrelas que eu lembrava.\nVoltei pro começo quando acabaram.",
          "Student\nI counted the stars I could remember.\nI started over when I ran out."),
    579: ("[VIVI]\nFuncionou. Agora fica perto da Eiko.\nVamos buscar os outros.",
          "[VIVI]\nIt worked. Stay close to Eiko now.\nWe'll get the others out."),
    580: (f"Aluno\nLevaram os outros para o {_gold('núcleo')}.\nEu ouvi o homem de elmo dizer isso.",
          f"Student\nThey took the others to the {_gold('core')}.\nI heard the man in the helmet say so."),
    581: ("Aluno\nA mão dele tremia quando fechou\no vidro. Ele virou de costas.",
          "Student\nHis hand shook as he closed\nthe glass. Then he turned away."),
    582: (f"[EIKO]\nAs outras cápsulas dependem do {_gold('núcleo')}.\nVamos ter de desligar por lá.",
          f"[EIKO]\nThe other pods depend on the {_gold('core')}.\nWe'll have to shut them down there."),
    583: ("A válvula mantém esta cápsula\nisolada do restante da linha.",
          "The valve keeps this pod isolated\nfrom the rest of the line."),
    584: (f"[EIKO]\nPrimeiro precisamos usar\na {_gold('válvula auxiliar')} na entrada.",
          f"[EIKO]\nFirst we need the {_gold('service valve')}\nnear the entrance."),
    585: (f"A passagem para o {_gold('núcleo')}\nestá travada pelo outro lado.",
          f"The path to the {_gold('core')}\nis locked from the other side."),
    586: ("Aluno\nPosso contar mais devagar agora?", "Student\nCan I count a little slower now?"),
    587: ("[VIVI]\nNo seu ritmo. Eu escuto.", "[VIVI]\nAt your own pace. I'm listening."),
    588: ("[EIKO]\nO primeiro aluno está a salvo.\nA oficina é por onde entramos.",
          "[EIKO]\nThe first student is safe.\nThe workshop is back the way we came."),
}


def rescue_text() -> str:
    out = ["#HW filetype TEXT", "", f"#HW fileid {BANK} // Dali Underground"]
    for number in sorted((*LINES, 576)):
        out.append(f"#HW text {number}")
        for language in LANGUAGES:
            out.append(f"#HW language {language}")
            if number == 576:
                option = (("Válvula auxiliar", "Isolar a cápsula", "Deixar como está") if language == "us"
                          else ("Service valve", "Isolate the pod", "Leave it alone"))
                out.append(f"[STRT=216,4][PCHC=2,1][IMME]{option[0]}\n"
                           f"[CHOO][MOVE=18,0]{option[1]}\n[MOVE=18,0]{option[2]}")
            else:
                line = LINES[number][language != "us"]
                out.append(f"[STRT=248,{len(line.splitlines())}][FLIM]{line}")
            out.append("")
    return "\n".join(out)


def _once(source: str, anchor: str, replacement: str) -> str:
    if source.count(anchor) != 1:
        raise ValueError(f"Campo {FIELD}: âncora inesperada {anchor.splitlines()[0]!r}")
    return source.replace(anchor, replacement, 1)


def _branch(condition: str, body: str) -> str:
    return f"if ( {condition} ) {{\n" + indent(body, "    ") + "}\n"


def _guard(body: str) -> str:
    return indent(_branch(ACTIVE, body), "    ")


def _inject(source: str, function: str, body: str, *, moving: bool = False) -> str:
    anchor = f"Function {function}\n" + (MOVE_CHECK if moving else "")
    return _once(source, anchor, anchor + _guard(body))


def _say(*ids: int) -> str:
    return "".join(f"WindowSync( 0, 16, {number} )\n" for number in ids)


def _actor(shape: tuple[int, ...], point: tuple[int, int, int], direction: int, flags: int,
           *, lead: bool = False) -> str:
    model, size, stand, walk, run, left, right = shape
    x, y, z = point
    radius = 20 if flags != 9 else 5
    setup = f"""\
SetModel( {model}, {size} )
CreateObject( {x}, {z} )
MoveInstantXZY( {x}, {y}, {z} )
TurnInstant( {direction} )
SetStandAnimation( {stand} )
SetWalkAnimation( {walk} )
SetRunAnimation( {run} )
SetLeftAnimation( {left} )
SetRightAnimation( {right} )
SetObjectLogicalSize( {radius}, 24, 38 )
SetAnimationStandSpeed( 14, 16, 18, 20 )
SetPathing( 1 )
SetObjectFlags( {flags} )
"""
    if lead:
        setup += "SetInactiveAnimation( 912 )\nDefinePlayerCharacter(  )\n"
    return setup + "return\n"


MOVE_CHECK = """    ifnot ( IsMovementEnabled ) {
        return
    }
"""

LOCK = """\
DisableMove(  )
DisableMenu(  )
set VAR_GlobBool_158 = 0
"""

UNLOCK = """\
set VAR_GlobBool_159 = 1
set VAR_GlobBool_158 = 1
SetTriangleFlagMask( 255 )
EnableMenu(  )
EnableMove(  )
return
"""

VIVI = (8, 61, 148, 571, 419, 917, 918)
EIKO = (443, 63, 7503, 7518, 7506, 7516, 7514)
STUDENT = (53, 87, 1257, 1255, 1243, 1248, 1244)


def _activate() -> str:
    machinery = "".join(f"ActivateTileAnimation( {i}, 1 )\nSetTileAnimationFlags( {i}, 16 )\n"
                        f"SetTileAnimationSpeed( {i}, {speed} )\n"
                        for i, speed in enumerate((114, 114, 99, 99, 69), start=1))
    intro = _branch(f"{HEARD} == 0", _say(570, 571, 572) + f"set {HEARD} = 1\n")
    return LOCK + """\
SetRandomBattleFrequency( 0 )
set VAR_GlobBool_144 = 0
set VAR_GlobBool_155 = 0
set VAR_GlobBool_156 = 0
set VAR_GlobBool_159 = 0
set Field_AmbientSoundState1 = 2
set Field_AmbientSoundState2 = 0
InitObject( 11, 0 ) // Vivi
InitObject( 5, 0 ) // Eiko
InitRegion( 8, 0 ) // válvula auxiliar
InitRegion( 9, 0 ) // porta lacrada
InitRegion( 10, 0 ) // oficina
""" + _branch(f"{OPENED} != 0", "InitObject( 13, 0 ) // aluno\n") + """\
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
""" + machinery + """\
CalculateScreenPosition( 250 )
FadeFilter( 7, 16, 255, 0, 0, 0 )
Wait( 17 )
""" + intro + UNLOCK


def _valve() -> str:
    return (LOCK + _branch(f"{OPENED} != 0", _say(583) + UNLOCK) + _say(573, 574)
            + "EnableDialogChoices( 3, 1 )\nWindowSync( 0, 16, 576 )\n"
            + _branch("GetDialogChoice != 0", UNLOCK) + _say(575)
            + "FadeFilter( 4, 10, 255, 120, 167, 145 )\nWait( 11 )\n"
              f"set {OPENED} = 1\nInitObject( 13, 0 )\nWait( 2 )\n"
              "FadeFilter( 4, 16, 255, 0, 0, 0 )\nWait( 17 )\n"
            + _say(577, 578, 579, 580, 581, 582) + UNLOCK)


def _return_to_workshop() -> str:
    return f"""\
set VAR_GlobBool_162 = 1
set VAR_GlobBool_163 = 1
CalculateExitPosition(  )
ExitField(  )
{LOCK}SetTriangleFlagMask( 127 )
PreloadField( 5, {WORKSHOP} )
set VAR_GlobInt16_21 = {WORKSHOP}
CalculateScreenPosition( 250 )
FadeFilter( 6, 24, 255, 255, 255, 255 )
Wait( 25 )
set General_FieldEntrance = {WORKSHOP_RETURN}
Field( {WORKSHOP} )
return
"""


def patch_rescue(source: str, field_id: int = FIELD) -> str:
    if field_id != FIELD or re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(FIELD)]:
        raise ValueError(f"Esperado um único campo {FIELD}")
    text = source.lstrip("\ufeff").replace("\r\n", "\n")
    cue = "    SetControlDirection( -16, 4 )\n"
    incoming = ACTIVE.replace(f"( General_FieldEntrance == {RESCUE_ENTRANCE} )",
                              "( General_FieldEntrance == 10000 )")
    reload = indent(_branch(f"( {incoming} ) && ( {HEARD} != 0 )",
                            f"set General_FieldEntrance = {RESCUE_ENTRANCE}\n"), "    ")
    text = _once(text, cue, cue + reload + _guard(_activate()))
    actors = (
        ("Zidane", _actor(VIVI, (-1203, 18, -82), 130, 7, lead=True)),
        ("Chocobo", _actor(EIKO, (-780, 6, 2320), 180, 9)),
        ("Dagger", _actor(STUDENT, (-920, 6, 2210), 35, 5)),
    )
    for name, setup in actors:
        text = _inject(text, f"{name}_Init", setup)
        text = _inject(text, f"{name}_Loop", "return\n")
    text = _inject(text, "Main_Loop", "return\n")
    text = _inject(text, "Main_Reinit", "SetRandomBattleFrequency( 0 )\n" + UNLOCK)
    text = _inject(text, "Region8_SpeakBTN", _valve(), moving=True)
    text = _inject(text, "Region9_Range", "Bubble( 1 )\nreturn\n", moving=True)
    text = _inject(text, "Region10_Range", _return_to_workshop(), moving=True)

    next_entry = "#HW newentry 10\n"
    sealed = LOCK + _branch(f"{OPENED} == 0", _say(584) + UNLOCK) + _say(585, 588) + UNLOCK
    inspect_door = ("#HW newfunction 3\nFunction Region9_SpeakBTN\n"
                    + MOVE_CHECK + _guard(sealed) + "    return\n\n\n")
    text = _once(text, next_entry, inspect_door + next_entry)
    speak = MOVE_CHECK + _guard(LOCK + _say(586, 587) + UNLOCK) + "    return\n"
    return text.rstrip() + "\n\n\n#HW newfunction 3\nFunction Dagger_SpeakBTN\n" + speak
