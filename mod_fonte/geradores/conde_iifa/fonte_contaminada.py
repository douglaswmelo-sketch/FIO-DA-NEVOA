"""Fonte de Conde Petie, colapso de Vivi e passagem do controle a Quina."""

import re
from textwrap import indent


FIELD = 1507
BANK = 32
MODE = "( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13034 != 0 ) && ( VARL_GenBool_13043 != 0 )"
COLLAPSED = "VARL_GenBool_13044"
RECOVERED = "VARL_GenBool_13045"
SOURCE_CLOSED = "VARL_GenBool_13046"
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")

DIALOGUE = {
    420: ("Anão\nRally-ho! Ainda bem que vieram.\nA nossa fonte precisa de ajuda.",
          "Dwarf\nRally-ho! Glad you came.\nOur spring needs help."),
    421: ("[QUINA]\nRally-ho! Quina lembra a saudação!", "[QUINA]\nRally-ho! Quina remember greeting!"),
    422: ("Anão\nUm comboio do Monte Gulug parou aqui.\nUm barril rachou perto da nascente.",
          "Dwarf\nA convoy from Mount Gulug stopped here.\nA barrel cracked near the spring."),
    423: ("Anão\nA água escureceu. Olhem o barril\nque ficou na beira do canal.",
          "Dwarf\nThe water turned dark. Look at the\nbarrel by the channel."),
    424: ("[EIKO]\nRestos da escavação. A Névoa\nescorreu pela rachadura.",
          "[EIKO]\nLeftovers from the dig. The Mist\nseeped through the crack."),
    425: ("[EIKO]\nO Duque deve ter levado a peça\nem outro recipiente.",
          "[EIKO]\nThe duke must have taken the shard\nin another container."),
    426: ("Anão\nPuxem o barril pra fora. Eu fecho\na comporta quando ele passar.",
          "Dwarf\nPull the barrel clear. I'll shut\nthe sluice once it's past."),
    427: ("O barril sai da água. O anão fecha\no canal que alimenta a fonte.",
          "The barrel comes out of the water.\nThe dwarf shuts the spring's channel."),
    428: ("Anão\nAgora dá pra trocar a água. A gente\ncuida daqui. Voltem pela trilha.",
          "Dwarf\nNow we can change the water. We'll\ntake it from here. Head back down the path."),
    429: ("[VIVI]\nEspera… eu não estou sentindo\na ponta dos dedos.",
          "[VIVI]\nWait… I can't feel\nthe tips of my fingers."),
    430: ("[QUINA]\nVivi? Vivi!", "[QUINA]\nVivi? Vivi!"),
    431: ("[EIKO]\nO efeito do gelo passou.\nQuina, segura a mão dele.",
          "[EIKO]\nThe Ice Shard's effect wore off.\nQuina, hold his hand."),
    432: ("[EIKO]\nA raiz está respondendo a Iifa.\nLá o pulso pode ficar forte o bastante.",
          "[EIKO]\nThe Root Shard is answering Iifa.\nThe pulse might be strong enough there."),
    433: ("[QUINA]\nQuina carrega. Quina é forte. Vamos!", "[QUINA]\nQuina carry him. Quina strong. Let's go!"),
    434: ("Glin\nEu fico na frente com a Eiko.\nQuina, segura ele firme.",
          "Glin\nI'll go up front with Eiko.\nHold him tight, Quina."),
    435: ("[EIKO]\nDe volta à nave. Cid pode\nlevar a gente a Iifa.",
          "[EIKO]\nBack to the ship.\nCid can get us to Iifa."),
    436: ("Anão\nO canal está fechado. Vamos\nlimpar a fonte antes de reabrir.",
          "Dwarf\nThe channel is shut. We'll clean\nthe spring before opening it again."),
}


def _replace(source: str, marker: str, updated: str) -> str:
    if source.count(marker) != 1:
        raise ValueError(f"Campo {FIELD}: âncora inesperada {marker.splitlines()[0]!r}")
    return source.replace(marker, updated, 1)


def _branch(condition: str, body: str, spaces: int = 4) -> str:
    pad = " " * spaces
    return f"{pad}if ( {condition} ) {{\n" + indent(body, pad + "    ") + pad + "}\n"


def _first(source: str, name: str, body: str) -> str:
    anchor = f"Function {name}\n"
    return _replace(source, anchor, anchor + _branch(MODE, body))


def _say(*rows: int) -> str:
    return "".join(f"WindowSync( 0, 16, {row} )\n" for row in rows)


def _entry(source: str, number: int) -> re.Match[str]:
    match = re.search(rf"(?ms)^#HW newentry {number}\b.*?(?=^#HW newentry |\Z)", source)
    if not match:
        raise ValueError(f"Campo {FIELD}: entrada {number} ausente")
    return match


def _add_function(class_name: str, number: int, body: str, *, talk: bool = False) -> str:
    name = f"{class_name}_{'SpeakBTN' if talk else number}"
    return f"\n\n\n#HW newfunction {number}\nFunction {name}\n" + indent(body, "    ") + "\n\n"


_MIST = """\
RunSPSCode( 8, 130, 108, 0, 0 ) // Névoa junto do recipiente
RunSPSCode( 8, 135, 52, -85, 417 )
RunSPSCode( 8, 140, 0, 0, 0 )
RunSPSCode( 8, 145, 2560, 0, 0 )
RunSPSCode( 8, 155, 118, 0, 0 )
RunSPSCode( 8, 160, 16, 0, 0 )
RunSPSCode( 8, 156, 1, 0, 0 )
"""

_START = (
    "DisableMove(  )\nDisableMenu(  )\nSetRandomBattleFrequency( 0 )\nSetWeather( 0, 0 )\n"
    "set VAR_GlobBool_144 = 0\nset VAR_GlobBool_155 = 0\nset VAR_GlobBool_156 = 0\nset VAR_GlobBool_158 = 0\n"
    "InitObject( 12, 0 ) // Avatar\nInitObject( 3, 0 ) // Anão responsável pela fonte\n"
    "InitRegion( 8, 0 ) // Volta ao corredor\n"
    f"if ( {SOURCE_CLOSED} == 0 ) {{\n    InitObject( 4, 0 ) // Barril rachado\n"
    + indent(_MIST, "    ") + "}\n"
    "SetTriangleFlagMask( 255 )\nWait( 2 )\n"
    "set Field_AmbientSoundState1 = 2\nRunSoundCode3( 53376, 1332, 0, -128, 90 )\n"
    "CalculateScreenPosition( 250 )\nFadeFilter( 7, 16, 255, 0, 0, 0 )\nWait( 16 )\n"
    "set VAR_GlobBool_159 = 1\nEnableMove(  )\nEnableMenu(  )\nreturn\n"
)


def _actor(model: int, skeleton: int, pos: tuple[int, int], angle: int,
           animations: tuple[int, int, int, int, int], size: tuple[int, int, int], *, flags: int = 7) -> str:
    stand, walk, run, left, right = animations
    x, z = pos
    width, height, reach = size
    return f"""\
SetModel( {model}, {skeleton} )
CreateObject( {x}, {z} )
TurnInstant( {angle} )
SetStandAnimation( {stand} )
SetWalkAnimation( {walk} )
SetRunAnimation( {run} )
SetLeftAnimation( {left} )
SetRightAnimation( {right} )
SetObjectLogicalSize( {width}, {height}, {reach} )
SetHeadFocusMask( 65, 57 )
SetAnimationStandSpeed( 14, 16, 18, 20 )
SetObjectFlags( {flags} )
SetPathing( 1 )
"""


_QUINA_ANIMS = (3228, 3237, 3230, 3235, 3227)


def _player() -> str:
    quina = _actor(273, 92, (424, -313), 64, _QUINA_ANIMS, (39, 32, 44))
    vivi = _actor(8, 61, (424, -313), 64, (148, 571, 419, 917, 918), (20, 30, 44))
    return (
        f"if ( ( {COLLAPSED} != 0 ) && ( {RECOVERED} == 0 ) ) {{\n"
        + indent(quina, "    ") + "} else {\n" + indent(vivi, "    ") + "}\n"
        "DefinePlayerCharacter(  )\nset VAR_GlobBool_158 = 1\nreturn\n"
    )


_PRIEST = _actor(564, 75, (113, 580), 32, (4459, 4468, 4462, 4466, 4464), (32, 32, 45), flags=5) + "return\n"
_PRIEST_TALK = (
    "ifnot ( IsMovementEnabled ) {\n    return\n}\nDisableMove(  )\nDisableMenu(  )\n"
    f"if ( {SOURCE_CLOSED} == 0 ) {{\n" + indent(_say(420, 421, 422, 423), "    ")
    + "} else {\n" + indent(_say(436), "    ") + "}\nEnableMove(  )\nEnableMenu(  )\nreturn\n"
)

_BARREL = """\
SetModel( 241, 93 ) // Barril
CreateObject( 52, 417 )
TurnInstant( 127 )
SetStandAnimation( 1904 )
SetObjectLogicalSize( 25, 31, 38 )
SetModelColor( 255, 72, 70, 92 )
SetObjectFlags( 5 )
SetPathing( 1 )
return
"""


def _remove_barrel() -> str:
    return (
        f"if ( ( !IsMovementEnabled ) || ( {SOURCE_CLOSED} != 0 ) ) {{\n    return\n}}\n"
        "DisableMove(  )\nDisableMenu(  )\n" + _say(424, 425, 426)
        + "SetPathing( 0 )\nMoveInstantXZY( 37, 0, 428 )\nWait( 3 )\n"
        "MoveInstantXZY( 22, 0, 440 )\nWait( 3 )\nMoveInstantXZY( 7, 0, 451 )\nWait( 3 )\n"
        "RunSPSCode( 8, 130, -1, 0, 0 )\nSetObjectFlags( 8 )\n"
        f"set {SOURCE_CLOSED} = 1\n" + _say(427, 428)
        + "EnableMove(  )\nEnableMenu(  )\nTerminateEntry( 255 )\nreturn\n"
    )


_QUINA_SCENE = _actor(273, 92, (560, -252), 64, _QUINA_ANIMS, (24, 0, 0), flags=9) + "return\n"
_VIVI_FALL = """\
DisableInactiveAnimation(  )
EnableHeadFocus( 0 )
SetAnimationFlags( 1, 0 )
RunAnimation( 2465 ) // Shiver_1
WaitAnimation(  )
RunAnimation( 3798 ) // Cold_Fall de Vivi
WaitAnimation(  )
SetAnimationInOut( 107, 108 )
SetStandAnimation( 3798 )
RunAnimation( 3798 )
WaitAnimation(  )
return
"""


def _collapse_at_exit() -> str:
    return (
        "DisableMove(  )\nDisableMenu(  )\nCalculateScreenPosition( 250 )\n"
        + _say(429)
        + "RunScriptSync( 2, 12, 45 ) // Vivi cai\nInitObject( 5, 0 ) // Quina se aproxima por trás\nWait( 2 )\n"
        + _say(430, 431, 432, 433, 434, 435)
        + "RemoveParty( 1 ) // Vivi permanece fora dos combates até se recuperar\n"
        + f"set {COLLAPSED} = 1\n"
    )


def patch_source(source: str) -> str:
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(FIELD)]:
        raise ValueError(f"Esperado somente o campo {FIELD}")
    text = source.replace("\r\n", "\n")
    control = "    SetControlDirection( -8, -2 )\n"
    text = _replace(text, control, control + _branch(MODE, _START))
    text = _first(text, "Main_Loop", "return\n")
    text = _first(text, "Main_Reinit", "SetRandomBattleFrequency( 0 )\nSetTriangleFlagMask( 255 )\n"
                  "set VAR_GlobBool_158 = 1\nset VAR_GlobBool_159 = 1\nCalculateScreenPosition( 250 )\n"
                  "FadeFilter( 7, 16, 255, 0, 0, 0 )\nEnableMove(  )\nEnableMenu(  )\nreturn\n")
    text = _first(text, "Zidane_Init", _player())
    text = _first(text, "Conde_HighPriest_Init", _PRIEST)
    text = _first(text, "Conde_HighPriest_Loop", "return\n")
    text = _first(text, "Conde_HighPriest_SpeakBTN", _PRIEST_TALK)
    text = _first(text, "Conde_FemaleB_Init", _QUINA_SCENE)
    barrel = _entry(text, 4)
    block = _first(barrel[0], "Conde_MaleB_Init", _BARREL)
    block = block.rstrip() + _add_function("Conde_MaleB", 3, _branch(MODE, _remove_barrel(), 0) + "return\n", talk=True)
    text = text[:barrel.start()] + block + text[barrel.end():]
    player_end = "#HW newentry PC1\n"
    text = _replace(text, player_end, _add_function("Zidane", 45, _VIVI_FALL) + player_end)
    exit_guard = "Function Region8_Range\n    ifnot ( IsMovementEnabled ) {\n        return\n    }\n"
    ready = f"( {MODE} ) && ( {SOURCE_CLOSED} != 0 ) && ( {COLLAPSED} == 0 )"
    return _replace(text, exit_guard, exit_guard + _branch(ready, _collapse_at_exit()))


def source_text() -> str:
    rows = ["#HW filetype TEXT", "", f"#HW fileid {BANK} // Conde Petie"]
    for number, values in DIALOGUE.items():
        rows.append(f"#HW text {number}")
        for language in LANGUAGES:
            rows.extend((f"#HW language {language}", f"[STRT=238,3][MPOS=32,127][FLIM]{values[language != 'us']}", ""))
    return "\n".join(rows)
