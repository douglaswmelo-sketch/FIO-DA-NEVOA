"""Implementa a escavação de Burmecia, a memória de Kuja e a posse da chuva."""

import re
from pathlib import Path
from textwrap import indent


MODE = "( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13034 != 0 ) && ( VARL_GenBool_13038 != 0 )"
DEFEATED = "VARL_GenBool_13039"
COLLECTED = "VARL_GenBool_13040"
ITEM = 1005
LANGUAGES = {"us": "us", "en": "uk", "jp": "jp", "de": "gr", "fr": "fr", "it": "it", "sp": "es"}

DIALOGUE = {
    390: ("Engenheiro\nNinguém passa daqui. Ordens do Duque.",
          "Engineer\nNo one gets through. The duke's orders."),
    391: ("Freya\nEsta é a minha cidade.\nQuem dá ordens aqui é Burmecia.",
          "Freya\nThis is my city.\nBurmecia gives the orders here."),
    392: ("Engenheiro\nNão cheguem perto! O escavador\ncontinua cortando mesmo sem piloto!",
          "Engineer\nStand back! The excavator keeps\ncutting even without an operator!"),
    393: ("[VIVI]\nTem uma luz onde ele estava cavando.\nA chuva está indo toda pra lá.",
          "[VIVI]\nThere's a light where it was digging.\nAll the rain is running towards it."),
    394: ("Garland\nVocê foi feito para servir, Kuja.\nQuando sua utilidade acabar, você acaba.",
          "Garland\nYou were made to serve, Kuja.\nWhen your use ends, so do you."),
    395: ("Kuja\nQuanto tempo?", "Kuja\nHow much time?"),
    396: ("Garland\nO suficiente pra cumprir sua função.\nNem um dia a mais.",
          "Garland\nEnough to fulfill your purpose.\nNot a day more."),
    397: ("[VIVI]\nEle também tinha um prazo.", "[VIVI]\nHe had a time limit too."),
    398: ("[EIKO]\nQuem?", "[EIKO]\nWho?"),
    399: ("[VIVI]\nO Kuja. Fizeram com ele o mesmo\nque ele fez com a gente.",
          "[VIVI]\nKuja. They did to him what\nhe did to us."),
    400: ("Freya\nIsso não desfaz o que ele fez.", "Freya\nThat doesn't undo what he did."),
    401: ("[VIVI]\nEu sei. Mas eu queria\nnão ter descoberto.",
          "[VIVI]\nI know. I wish I hadn't found out."),
    402: ("Vivi guardou o Fragmento da Chuva.", "Vivi took the Rain Shard."),
    403: ("Freya\nVou ficar pra ajudar os feridos.\nLevem a peça e voltem pela rua.",
          "Freya\nI'll stay to help the injured.\nTake the shard and go back by the street."),
    404: ("Freya\nMeus mensageiros vigiam as estradas.\nSe o Duque se mexer, vocês vão saber.",
          "Freya\nMy messengers will watch the roads.\nYou'll know if the duke makes a move."),
    405: ("Freya\nA chuva já está com vocês.\nO caminho de volta passa pela rua.",
          "Freya\nYou have the Rain Shard.\nGo back through the street."),
}
INVENTORY = {
    "imp_name.mes": ("Fragmento da Chuva", "Rain Shard"),
    "imp_help.mes": ("Fragmento da Âncora encontrado em Burmecia.", "An Anchor shard found in Burmecia."),
    "imp_skin.mes": (
        "Um dos cinco fragmentos da Âncora.\nVivi o tirou da escavação de Burmecia.\nCarrega a lembrança do prazo de Kuja.",
        "One of the Anchor's five shards.\nVivi took it from the Burmecia dig.\nIt holds a memory of Kuja's time limit.",
    ),
}


def _replace(source: str, marker: str, after: str) -> str:
    if source.count(marker) != 1:
        raise ValueError(f"Campo 754: âncora inesperada {marker.splitlines()[0]!r}")
    return source.replace(marker, after, 1)


def _mode(script: str) -> str:
    return f"    if ( {MODE} ) {{\n" + indent(script, "        ") + "    }\n"


def _at_start(source: str, name: str, script: str) -> str:
    marker = f"Function {name}\n"
    return _replace(source, marker, marker + _mode(script))


def _lines(*ids: int) -> str:
    return "".join(f"WindowSync( 0, 16, {code} )\n" for code in ids)


VIVI = """\
SetModel( 8, 61 ) // Vivi
CreateObject( -523, 2278 )
TurnInstant( 128 )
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

START = """\
DisableMove(  )
DisableMenu(  )
SetRandomBattleFrequency( 0 )
SetWeather( 0, 0 )
set VAR_GlobBool_144 = 0
set VAR_GlobBool_155 = 0
set VAR_GlobBool_156 = 0
InitObject( 6, 0 ) // Vivi
InitRegion( 5, 0 ) // Volta pelas ruas
InitObject( 2, 0 ) // Engenheiro
InitObject( 3, 0 ) // Freya
SetTriangleFlagMask( 255 )
Wait( 2 )
SetTileAnimationFlags( 0, 16 )
SetTileAnimationSpeed( 0, 58 )
RunTileAnimation( 0, 1 )
RunSoundCode( 0, 68 ) // Burmecia
while ( SyncSounds != 0 ) {
    Wait( 1 )
}
set Field_MusicVolume = 125
RunSoundCode1( 16897, 68, Field_MusicVolume )
set VAR_GlobBool_167 = 0
set Field_AmbientSoundState1 = 2
set Field_AmbientSoundState2 = 2
RunSoundCode3( 53376, 1321, 0, -128, 90 )
RunSoundCode3( 53440, 1322, 0, -128, 90 )
CalculateScreenPosition( 250 )
FadeFilter( 7, 16, 255, 0, 0, 0 )
Wait( 16 )
set VAR_GlobBool_159 = 1
EnableMenu(  )
EnableMove(  )
return
"""


def _engineer_action(battle_scene: int) -> str:
    record = (
        _lines(393)
        + "FadeFilter( 4, 12, 255, 188, 206, 239 )\nWait( 13 )\n"
        "FadeFilter( 4, 16, 255, 0, 0, 0 )\nWait( 17 )\n"
        + _lines(394, 395, 396)
        + "FadeFilter( 4, 12, 255, 188, 206, 239 )\nWait( 13 )\n"
        "FadeFilter( 4, 16, 255, 0, 0, 0 )\nWait( 17 )\n"
        + _lines(397, 398, 399, 400, 401)
        + f"if ( GetItemCount(ConvertKeyItemId({ITEM})) == 0 ) {{\n"
        f"    AddItem( ConvertKeyItemId({ITEM}), 1 )\n"
        "}\n"
        f"set {COLLECTED} = 1\n"
        + _lines(402, 403, 404)
    )
    challenge = (
        _lines(390, 391, 392)
        + f"BattleEx( 1, 0, {battle_scene} )\n"
        "Wait( 2 )\nFadeFilter( 7, 16, 255, 0, 0, 0 )\nWait( 16 )\n"
        "if ( ( GetBattleResult != 1 ) && ( GetBattleResult != 2 ) ) {\n"
        "    EnableMove(  )\n    EnableMenu(  )\n    return\n"
        "}\n"
        f"set {DEFEATED} = 1\n"
    )
    return indent(
        "ifnot ( IsMovementEnabled ) {\n    return\n}\n"
        "DisableMove(  )\nDisableMenu(  )\n"
        f"if ( {DEFEATED} == 0 ) {{\n" + indent(challenge, "    ") + "}\n"
        f"if ( {COLLECTED} == 0 ) {{\n" + indent(record, "    ") + "} else {\n"
        + indent(_lines(405), "    ") + "}\n"
        "EnableMove(  )\nEnableMenu(  )\nreturn\n",
        "    ",
    )


ENGINEER = """\
SetModel( 182, 100 ) // Soldado de Alexandria
CreateObject( -277, 2494 )
TurnInstant( 0 )
SetStandAnimation( 2370 )
SetObjectLogicalSize( 20, 20, 30 )
SetHeadFocusMask( 64, 1 )
SetObjectFlags( 5 )
SetPathing( 1 )
return
"""

FREYA = """\
SetModel( 192, 94 ) // Freya
CreateObject( -639, 2677 )
TurnInstant( 32 )
SetStandAnimation( 2556 )
SetObjectLogicalSize( 26, 34, 48 )
SetHeadFocusMask( 105, 53 )
SetObjectFlags( 9 )
SetPathing( 1 )
return
"""


def _reuse_chest(source: str, number: int, actor: str, action: str = "") -> str:
    pattern = rf"(?ms)^#HW newentry {number}\b.*?(?=^#HW newentry |\Z)"
    match = re.search(pattern, source)
    if not match:
        raise ValueError(f"Campo 754: entrada {number} ausente")
    chunk = _at_start(match[0], "ChestA_Init", actor)
    chunk = _at_start(chunk, "ChestA_Range", "return\n")
    if action:
        chunk = chunk.rstrip() + (
            "\n\n\n#HW newfunction 3\nFunction ChestA_SpeakBTN\n"
            f"    if ( {MODE} ) {{\n" + indent(action, "    ")
            + "    }\n    return\n\n\n"
        )
    return source[:match.start()] + chunk + source[match.end():]


def patch_excavation(source: str, battle_scene: int) -> str:
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != ["754"]:
        raise ValueError("Esperado somente o campo 754")
    text = source.replace("\r\n", "\n")
    control = "    SetControlDirection( -16, 0 )\n"
    text = _replace(text, control, control + _mode(START))
    text = _at_start(text, "Zidane_Init", VIVI)
    text = _at_start(
        text, "Main_Reinit",
        "SetTriangleFlagMask( 255 )\n"
        "SetRandomBattleFrequency( 0 )\n"
        "set VAR_GlobBool_158 = 1\n"
        "set VAR_GlobBool_159 = 1\n"
        "CalculateScreenPosition( 250 )\nreturn\n",
    )
    text = _reuse_chest(text, 2, ENGINEER, _engineer_action(battle_scene))
    return _reuse_chest(text, 3, FREYA)


def excavation_text() -> str:
    rows = []
    for index, variations in DIALOGUE.items():
        rows.append(f"#HW text {index}")
        for language in LANGUAGES:
            rows.extend((
                f"#HW language {language}",
                f"[STRT=233,3][MPOS=32,127][FLIM]{variations[language != 'us']}",
                "",
            ))
    return "\n".join(rows)


def write_rain_item(package: Path, bridge_package: Path) -> None:
    for language in LANGUAGES.values():
        base = Path("FF9_Data", "EmbeddedAsset", "Text", language, "KeyItem")
        for name, variations in INVENTORY.items():
            previous = (bridge_package / base / name).read_text(encoding="utf-8-sig")
            if f"[TXID={ITEM}]" in previous:
                raise ValueError(f"ID {ITEM} já ocupado em {base / name}")
            dest = package / base / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(
                f"{previous}[TXID={ITEM}]{variations[language != 'us']}[ENDN]",
                encoding="utf-8",
            )
