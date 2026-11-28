"""Monta o confronto e registra o destino da areia no mirante de Cleyra."""

import re
from textwrap import indent


FIELD = 1107
BANK = 290
ROUTE = "( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13034 != 0 ) && ( VARL_GenBool_13040 != 0 )"
SAND_WITH_VARMONT = "VARL_GenBool_13041"
PLAYER_POSITION = (-800, -1524)
KNIGHT_POSITION = (-966, -1091)
ESCAPE_PATH = ((-957, -1009), (-925, -760), (-896, -523), (-885, -207), (-924, 31), (-862, 156))
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")

DIALOGUE = {
    470: ("[EIKO]\nO cristal está brilhando forte.\nEstá logo ali!", "[EIKO]\nThe crystal's shining so brightly.\nIt has to be right here!"),
    471: ("[VIVI]\nEspera! Esse fragmento não é seu!", "[VIVI]\nWait! That shard isn't yours!"),
    472: ("Cavaleiro Sem Rosto\nAlvo identificado. Obstáculos repetidos.\nEliminação prioritária.",
          "Faceless Knight\nTarget identified. Repeated obstacles.\nElimination takes priority."),
    473: ("O elmo se parte. O visor cai na areia.", "The helmet cracks. Its visor falls into the sand."),
    474: ("[VIVI]\nVocê… você é um mago negro.", "[VIVI]\nYou're… a black mage."),
    475: ("Cavaleiro Sem Rosto\nDesignação: Unidade Zero.\nEstabilizado pelo Duque Varmont.",
          "Faceless Knight\nDesignation: Unit Zero.\nStabilized by Duke Varmont."),
    476: ("[VIVI]\nEstabilizado? Então você não para?", "[VIVI]\nStabilized? So you don't stop?"),
    477: ("Unidade Zero\nUnidade Zero não para.\nUnidade Zero obedece.",
          "Unit Zero\nUnit Zero does not stop.\nUnit Zero obeys."),
    478: ("[EIKO]\nO ritmo dele parece com o seu, Vivi.\nTem uma segunda batida por cima.",
          "[EIKO]\nHis rhythm is like yours, Vivi.\nThere's a second beat over it."),
    479: ("[EIKO]\nO fragmento da montanha sustenta\na ordem. É isso que o prende.",
          "[EIKO]\nThe Mountain Shard sustains the order.\nThat's what's keeping him bound."),
    480: ("[VIVI]\nEu sou o Vivi. Moro numa vila com\noutros como nós. Você pode vir.",
          "[VIVI]\nI'm Vivi. I live in a village with others\nlike us. You can come with me."),
    481: ("Unidade Zero\n…Vi…vi…", "Unit Zero\n…Vi…vi…"),
    482: ("Unidade Zero\nErro. Ordem prioritária:\nretornar ao Duque.",
          "Unit Zero\nError. Priority order:\nreturn to the duke."),
    483: ("A Unidade Zero fugiu com\no Fragmento da Areia.", "Unit Zero escaped with\nthe Sand Shard."),
    484: ("[VIVI]\nÉ isso que ele quer. Magos negros que\ndurem enquanto a máquina funcionar…",
          "[VIVI]\nThat's what he wants. Black mages who\nlast as long as the machine runs…"),
    485: ("[VIVI]\n…e passem esse tempo todo\nsem saber quem são.", "[VIVI]\n…and spend all that time\nwithout knowing who they are."),
    486: ("[EIKO]\nVamos voltar pra nave.\nCid precisa saber da areia.",
          "[EIKO]\nLet's go back to the ship.\nCid needs to know about the shard."),
}


def _once(source: str, marker: str, updated: str) -> str:
    if source.count(marker) != 1:
        raise ValueError(f"Campo {FIELD}: âncora inesperada {marker.splitlines()[0]!r}")
    return source.replace(marker, updated, 1)


def _mode(body: str) -> str:
    return f"    if ( {ROUTE} ) {{\n" + indent(body, "        ") + "    }\n"


def _at_start(source: str, name: str, body: str) -> str:
    marker = f"Function {name}\n"
    return _once(source, marker, marker + _mode(body))


def _lines(*ids: int) -> str:
    return "".join(f"WindowSync( 0, 16, {number} )\n" for number in ids)


def _coordinate(pair: tuple[int, int]) -> str:
    return ", ".join(map(str, pair))


_START = f"""\
DisableMove(  )
DisableMenu(  )
SetRandomBattleFrequency( 0 )
SetWeather( 0, 0 )
set VAR_GlobBool_144 = 0
set VAR_GlobBool_155 = 0
set VAR_GlobBool_156 = 0
set VAR_GlobBool_158 = 0
InitObject( 15, 0 ) // Vivi
InitRegion( 14, 0 ) // Volta para a vila
if ( {SAND_WITH_VARMONT} == 0 ) {{
    InitObject( 4, 0 ) // Cavaleiro
}}
RunSoundCode( 0, 89 ) // Mourning in the Sky
while ( SyncSounds != 0 ) {{
    Wait( 1 )
}}
set Field_MusicVolume = 125
RunSoundCode1( 16897, 89, Field_MusicVolume )
set VAR_GlobBool_167 = 0
SetTriangleFlagMask( 255 )
Wait( 2 )
CalculateScreenPosition( 250 )
FadeFilter( 7, 16, 255, 0, 0, 0 )
Wait( 16 )
if ( {SAND_WITH_VARMONT} == 0 ) {{
    WindowSync( 0, 16, 470 )
}}
set VAR_GlobBool_159 = 1
EnableMove(  )
EnableMenu(  )
return
"""

_VIVI = f"""\
SetModel( 8, 61 ) // Vivi
CreateObject( {_coordinate(PLAYER_POSITION)} )
TurnInstant( 126 )
SetStandAnimation( 148 )
SetWalkAnimation( 571 )
SetRunAnimation( 419 )
SetLeftAnimation( 917 )
SetRightAnimation( 918 )
SetInactiveAnimation( 912 )
SetObjectLogicalSize( 20, 30, 44 )
SetHeadFocusMask( 65, 57 )
SetObjectFlags( 7 )
SetPathing( 1 )
DefinePlayerCharacter(  )
set VAR_GlobBool_158 = 1
return
"""

_KNIGHT = f"""\
SetModel( 169, 75 ) // O mesmo Cavaleiro da Caverna de Gelo
CreateObject( {_coordinate(KNIGHT_POSITION)} )
TurnInstant( 0 )
SetStandAnimation( 2547 )
SetWalkAnimation( 2546 )
SetRunAnimation( 2546 )
SetObjectLogicalSize( 32, 32, 45 )
SetHeadFocusMask( 96, 1 )
SetObjectFlags( 5 )
SetModelColor( 255, 70, 70, 96 )
SetPathing( 1 )
return
"""

_UNMASKED = f"""\
SetModel( 53, 87 ) // Mago negro
CreateObject( {_coordinate(KNIGHT_POSITION)} )
TurnInstant( 0 )
SetStandAnimation( 1257 )
SetWalkAnimation( 1255 )
SetRunAnimation( 1243 )
SetLeftAnimation( 1248 )
SetRightAnimation( 1244 )
SetObjectLogicalSize( 26, 26, 37 )
SetHeadFocusMask( 0, 65 )
SetObjectFlags( 9 )
SetPathing( 1 )
return
"""

_ESCAPE = (
    "SetWalkAnimation( 1243 )\nSetWalkSpeed( 48 )\n"
    + "".join(f"InitWalk(  )\nWalk( {_coordinate(point)} )\n" for point in ESCAPE_PATH)
    + "SetObjectFlags( 8 )\nreturn\n"
)


def _confrontation(battle: int) -> str:
    return (
        f"if ( ( !IsMovementEnabled ) || ( {SAND_WITH_VARMONT} != 0 ) ) {{\n    return\n}}\n"
        "DisableMove(  )\nDisableMenu(  )\n"
        "TurnTowardObject( 250, 12 )\nWaitTurn(  )\n"
        + _lines(471, 472)
        + f"BattleEx( 1, 0, {battle} )\n"
        "Wait( 2 )\nFadeFilter( 7, 16, 255, 0, 0, 0 )\nWait( 16 )\n"
        "if ( ( GetBattleResult != 1 ) && ( GetBattleResult != 2 ) ) {\n"
        "    EnableMove(  )\n    EnableMenu(  )\n    return\n}\n"
        "FadeFilter( 4, 8, 255, 225, 222, 209 )\nWait( 9 )\n"
        "SetObjectFlags( 8 )\nSetPathing( 0 )\nInitObject( 5, 0 ) // Unidade Zero sem elmo\n"
        "Wait( 2 )\nFadeFilter( 4, 12, 255, 0, 0, 0 )\nWait( 13 )\n"
        + _lines(473, 474, 475, 476, 477, 478, 479, 480)
        + "Wait( 24 )\n" + _lines(481, 482)
        + "RunScriptSync( 2, 5, 20 ) // Fuga da Unidade Zero\nTerminateEntry( 5 )\n"
        f"set {SAND_WITH_VARMONT} = 1\n"
        + _lines(483, 484, 485, 486)
        + "EnableMove(  )\nEnableMenu(  )\nTerminateEntry( 255 )\nreturn\n"
    )


def _reuse_maiden(text: str, entry: int, init: str, *, talk: str, escape: str = "") -> str:
    match = re.search(rf"(?ms)^#HW newentry {entry}\b.*?(?=^#HW newentry |\Z)", text)
    if not match:
        raise ValueError(f"Campo {FIELD}: entrada {entry} ausente")
    block = _at_start(match[0], "Cleyran_Maiden_Init", init)
    block = _at_start(block, "Cleyran_Maiden_Loop", "return\n")
    block = _at_start(block, "Cleyran_Maiden_SpeakBTN", talk)
    if escape:
        block = block.rstrip() + "\n\n\n#HW newfunction 20\nFunction Cleyran_Maiden_20\n" + indent(escape, "    ") + "\n\n"
    return text[:match.start()] + block + text[match.end():]


def patch_confrontation(source: str, battle: int) -> str:
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(FIELD)]:
        raise ValueError(f"Esperado somente o campo {FIELD}")
    text = source.replace("\r\n", "\n")
    direction = "    SetControlDirection( -16, -8 )\n"
    text = _once(text, direction, direction + _mode(_START))
    reinit = (
        "#HW newfunction 10\nFunction Main_Reinit\n"
        + _mode("SetRandomBattleFrequency( 0 )\nSetTriangleFlagMask( 255 )\n"
                "set VAR_GlobBool_158 = 1\nset VAR_GlobBool_159 = 1\nCalculateScreenPosition( 250 )\n")
        + "    return\n\n\n"
    )
    text = _once(text, "#HW newentry 1\n", reinit + "#HW newentry 1\n")
    text = _at_start(text, "Zidane_Init", _VIVI)
    text = _at_start(text, "Zidane_Loop", "return\n")
    text = _reuse_maiden(text, 4, _KNIGHT, talk=_confrontation(battle))
    return _reuse_maiden(text, 5, _UNMASKED, talk="return\n", escape=_ESCAPE)


def confrontation_text() -> str:
    rows = []
    for number, values in DIALOGUE.items():
        rows.append(f"#HW text {number}")
        for language in LANGUAGES:
            rows.extend((f"#HW language {language}", f"[STRT=233,3][MPOS=32,127][FLIM]{values[language != 'us']}", ""))
    return "\n".join(rows)
