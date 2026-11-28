"""Conclui a Floresta Petrificada com Glin, Ygg e os itens de história."""

import re
from pathlib import Path
from textwrap import indent


FIELD = 257
MODE = ("( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13026 != 0 ) && ( VARL_GenBool_13034 != 0 )"
        " && ( VARL_GenBool_13041 != 0 ) && ( VARL_GenBool_13042 != 0 )")
ROOT_RECEIVED = "VARL_GenBool_13043"
ROOT_ITEM = 1006
FLUTE_ITEM = 1007
LANGUAGES = {"us": "us", "en": "uk", "jp": "jp", "de": "gr", "fr": "fr", "it": "it", "sp": "es"}

DIALOGUE = {
    330: ("[EIKO]\nSinta o chão. A mesma batida\ndo outro lado do rio vem daqui.",
          "[EIKO]\nFeel the ground. The beat we felt\nacross the river comes from here."),
    331: ("[VIVI]\nA raiz está segurando até as folhas\nque ainda tentam crescer.",
          "[VIVI]\nThe root is holding on even to\nthe leaves that are still growing."),
    332: ("O Coração de Pedra ergue as raízes.", "The Stone Heart raises its roots."),
    333: ("[VIVI]\nEla prendeu meu pé. Glin!", "[VIVI]\nIt's caught my foot. Glin!"),
    334: ("Glin\nVocê está tentando segurar tudo\noutra vez. Pode soltar.",
          "Glin\nYou're trying to hold on to\neverything again. You can let go."),
    335: ("Glin\nEu seguro você.", "Glin\nI'll hold you."),
    336: ("[VIVI]\nA pedra cedeu. Agora… Fogo!", "[VIVI]\nThe stone's giving way. Now… Fire!"),
    337: ("O pó cai das raízes. Entre as folhas,\na luz volta a se mover.",
          "Dust falls from the roots. Light\nmoves through the leaves again."),
    338: ("Ygg\nVocê ouviu o que a pedra tentava\nfazer, pequeno. Obrigada.",
          "Ygg\nLittle one, you heard what the\nstone was trying to do. Thank you."),
    339: ("[EIKO]\nÉ você. Foi sua voz que a gente\nouviu junto do rio.",
          "[EIKO]\nIt's you. Yours was the voice\nwe heard by the river."),
    340: ("Ygg\nÀs vezes, uma raiz responde à outra\nmesmo quando cresce longe.",
          "Ygg\nSometimes roots answer each other\neven when they grow far apart."),
    341: ("Ygg\nIifa responde a este fragmento daqui.\nA peça sempre esteve na Floresta.",
          "Ygg\nIifa is answering this shard.\nThe shard was always in this forest."),
    342: ("[VIVI]\nEntão o que a Eiko ouviu em Iifa\nera a raiz respondendo de longe.",
          "[VIVI]\nSo what Eiko heard from Iifa\nwas this root answering far away."),
    343: ("[VIVI]\nGlin… você acha que consegue\nsoltar o que me faz parar?",
          "[VIVI]\nGlin… do you think you can loosen\nwhatever makes me stop?"),
    344: ("Glin\nAqui, a raiz estava amarrando tudo.\nEm você eu não sinto esse nó.",
          "Glin\nHere, the root was tying everything\nup. I don't feel that knot in you."),
    345: ("[VIVI]\nEstá bem. Obrigado por tentar.", "[VIVI]\nThat's all right. Thank you for trying."),
    346: ("Ygg\nEiko, leve a Flauta das Raízes.\nEla guarda o fôlego desta mata.",
          "Ygg\nEiko, take the Root Flute.\nIt holds this forest's breath."),
    347: ("Vivi guardou o Fragmento da Raiz.", "Vivi took the Root Shard."),
    348: ("Eiko recebeu a Flauta das Raízes.", "Eiko received the Root Flute."),
    349: ("[EIKO]\nVamos avisar Garnet quando\nvoltarmos à nave.",
          "[EIKO]\nLet's tell Garnet when\nwe get back to the ship."),
    350: ("Ygg\nAs mudas voltaram a crescer.\nO rio ainda lembra o caminho.",
          "Ygg\nThe seedlings are growing again.\nThe river still remembers the way."),
}

INVENTORY = {
    "imp_name.mes": (("Fragmento da Raiz", "Root Shard"), ("Flauta das Raízes", "Root Flute")),
    "imp_help.mes": (("Responde à Árvore de Iifa.", "Answers the Iifa Tree."),
                     ("Presente de Ygg para Eiko.", "Ygg's gift to Eiko.")),
    "imp_skin.mes": (("Um dos cinco fragmentos da Âncora.\nEstava na Floresta Petrificada.\nSua ressonância alcança Iifa.",
                     "One of the Anchor's five shards.\nIt lay in the Petrified Forest.\nIts resonance reaches Iifa."),
                    ("Flauta de madeira que Ygg confiou\na Eiko após o despertar da Floresta.",
                     "A wooden flute Ygg entrusted to Eiko\nafter the forest awoke.")),
}


def _replace(source: str, anchor: str, updated: str) -> str:
    if source.count(anchor) != 1:
        raise ValueError(f"Campo {FIELD}: âncora inesperada {anchor.splitlines()[0]!r}")
    return source.replace(anchor, updated, 1)


def _guard(body: str, spaces: int = 4) -> str:
    pad = " " * spaces
    return f"{pad}if ( {MODE} ) {{\n" + indent(body, pad + "    ") + pad + "}\n"


def _first(source: str, name: str, body: str) -> str:
    anchor = f"Function {name}\n"
    return _replace(source, anchor, anchor + _guard(body))


def _say(*rows: int) -> str:
    return "".join(f"WindowSync( 0, 16, {row} )\n" for row in rows)


_START = """\
DisableMove(  )
DisableMenu(  )
SetRandomBattleFrequency( 0 )
SetWeather( 0, 0 )
set VAR_GlobBool_144 = 0
set VAR_GlobBool_155 = 0
set VAR_GlobBool_156 = 0
set VAR_GlobBool_158 = 0
set Field_AmbientSoundState1 = 0
set Field_AmbientSoundState2 = 0
InitObject( 15, 0 ) // Vivi
InitObject( 12, 0 ) // Glin
InitRegion( 13, 0 ) // Volta ao rio
InitRegion( 14, 0 ) // As raízes de Ygg
RunSoundCode( 0, 4 ) // Danger in the Forest
while ( SyncSounds != 0 ) {
    Wait( 1 )
}
set Field_MusicVolume = 85
RunSoundCode1( 16897, 4, Field_MusicVolume )
set VAR_GlobBool_167 = 0
SetTriangleFlagMask( 255 )
Wait( 2 )
CalculateScreenPosition( 250 )
FadeFilter( 7, 16, 255, 0, 0, 0 )
Wait( 16 )
set VAR_GlobBool_159 = 1
EnableMove(  )
EnableMenu(  )
return
"""


def _actor(model: int, x: int, z: int, angle: int, *, player: bool) -> str:
    return f"""\
SetModel( {model}, 61 )
CreateObject( {x}, {z} )
TurnInstant( {angle} )
SetStandAnimation( 148 )
SetWalkAnimation( 571 )
SetRunAnimation( 419 )
SetLeftAnimation( 917 )
SetRightAnimation( 918 )
SetInactiveAnimation( 912 )
SetObjectLogicalSize( {20 if player else 15}, {30 if player else 0}, {44 if player else 0} )
SetHeadFocusMask( 65, 57 )
SetObjectFlags( {7 if player else 9} )
SetPathing( 1 )
""" + ("DefinePlayerCharacter(  )\nset VAR_GlobBool_158 = 1\n" if player else "") + "return\n"


_GLIN_CAST = """\
TurnTowardPosition( 1150, 3410 )
WaitTurn(  )
RunAnimation( 12598 )
Wait( 22 )
RunAnimation( 12596 )
Wait( 18 )
RunAnimation( 12594 )
Wait( 16 )
return
"""


def _give(item: int) -> str:
    return f"if ( GetItemCount(ConvertKeyItemId({item})) == 0 ) {{\n    AddItem( ConvertKeyItemId({item}), 1 )\n}}\n"


def _encounter(battle: int) -> str:
    return (
        "ifnot ( IsMovementEnabled ) {\n    return\n}\n"
        "DisableMove(  )\nDisableMenu(  )\n"
        f"if ( {ROOT_RECEIVED} != 0 ) {{\n"
        "    WindowSync( 0, 16, 350 )\n    EnableMove(  )\n    EnableMenu(  )\n    return\n}\n"
        + _say(330, 331, 332)
        + f"BattleEx( 1, 0, {battle} )\n"
        "Wait( 2 )\nFadeFilter( 7, 16, 255, 0, 0, 0 )\nWait( 16 )\n"
        "if ( ( GetBattleResult != 1 ) && ( GetBattleResult != 2 ) ) {\n"
        "    EnableMove(  )\n    EnableMenu(  )\n    return\n}\n"
        + _say(333, 334, 335)
        + "RunScriptSync( 2, 12, 16 ) // Glin solta as raízes\n"
        + _say(336)
        + "FadeFilter( 4, 8, 255, 173, 108, 60 )\nWait( 9 )\n"
        "FadeFilter( 4, 13, 255, 93, 142, 90 )\nWait( 14 )\n"
        "FadeFilter( 4, 20, 255, 0, 0, 0 )\nWait( 21 )\n"
        + _say(337, 338, 339, 340, 341, 342, 343)
        + "Wait( 24 )\n" + _say(344, 345, 346)
        + _give(ROOT_ITEM) + _give(FLUTE_ITEM)
        + f"set {ROOT_RECEIVED} = 1\n"
        + _say(347, 348, 349)
        + "EnableMove(  )\nEnableMenu(  )\nreturn\n"
    )


def _entries(source: str, number: int) -> re.Match[str]:
    match = re.search(rf"(?ms)^#HW newentry {number}\b.*?(?=^#HW newentry |\Z)", source)
    if match is None:
        raise ValueError(f"Campo {FIELD}: entrada {number} ausente")
    return match


def _function(number: int, name: str, body: str) -> str:
    return f"\n\n\n#HW newfunction {number}\nFunction {name}\n" + indent(body, "    ") + "\n\n"


def _patch_regions(text: str, battle: int) -> str:
    back = _entries(text, 13)
    native = back[0].split("Function Entry13_Range\n", 1)[1]
    travel = re.sub(r"(?m)^    ", "", native).rstrip() + "\n"
    travel = travel.replace("256 ) // Evil Forest/Trail", "255 ) // Evil Forest/Riverbank")
    travel = _replace(travel, "set VAR_GlobInt16_21 = 256", "set VAR_GlobInt16_21 = 255")
    travel = _replace(travel, "set General_FieldEntrance = 29", "set General_FieldEntrance = 698")
    bubble = "if ( IsMovementEnabled ) {\n    Bubble( 1 )\n}\nreturn\n"
    back_block = _first(back[0], "Entry13_Range", bubble)
    back_block = back_block.rstrip() + _function(3, "Entry13_SpeakBTN", _guard(travel, 0) + "return\n")
    text = text[:back.start()] + back_block + text[back.end():]

    roots = _entries(text, 14)
    block = _first(roots[0], "Entry14_Init", "SetRegion( ( 930, 3130 ), ( 1430, 3130 ), ( 1430, 3770 ), ( 930, 3770 ) )\nreturn\n")
    block = _first(block, "Entry14_Range", bubble)
    block = block.rstrip() + _function(3, "Entry14_SpeakBTN", _guard(_encounter(battle), 0) + "return\n")
    return text[:roots.start()] + block + text[roots.end():]


def patch_ygg(source: str, battle: int) -> str:
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(FIELD)]:
        raise ValueError(f"Esperado somente o campo {FIELD}")
    text = source.replace("\r\n", "\n")
    setup = "    SetControlDirection( -24, -24 )\n"
    text = _replace(text, setup, setup + _guard(_START))
    text = _first(text, "Main_Loop", "return\n")
    text = _first(text, "Main_Reinit", "SetRandomBattleFrequency( 0 )\nSetTriangleFlagMask( 255 )\n"
                  "set VAR_GlobBool_158 = 1\nset VAR_GlobBool_159 = 1\nCalculateScreenPosition( 250 )\nreturn\n")
    text = _first(text, "Zidane_Init", _actor(8, 2021, -301, 72, player=True))
    text = _first(text, "Zidane_Loop", "return\n")
    glin = _entries(text, 12)
    actor = _first(glin[0], "Plant_Spider_Init", _actor(662, 985, 3494, 80, player=False))
    actor = _first(actor, "Plant_Spider_Loop", "return\n")
    actor = actor.rstrip() + _function(16, "Plant_Spider_16", _GLIN_CAST)
    return _patch_regions(text[:glin.start()] + actor + text[glin.end():], battle)


def ygg_text() -> str:
    rows = []
    for number, values in DIALOGUE.items():
        rows.append(f"#HW text {number}")
        for language in LANGUAGES:
            rows.extend((f"#HW language {language}", f"[STRT=233,3][MPOS=32,127][FLIM]{values[language != 'us']}", ""))
    return "\n".join(rows)


def write_root_items(package: Path, burmecia: Path) -> None:
    for language in LANGUAGES.values():
        bank = Path("FF9_Data", "EmbeddedAsset", "Text", language, "KeyItem")
        for filename, item_names in INVENTORY.items():
            prior = (burmecia / bank / filename).read_text(encoding="utf-8-sig")
            rows = []
            for item, names in zip((ROOT_ITEM, FLUTE_ITEM), item_names):
                if f"[TXID={item}]" in prior:
                    raise ValueError(f"ID {item} ocupado em {bank / filename}")
                rows.append(f"[TXID={item}]{names[language != 'us']}[ENDN]")
            dest = package / bank / filename
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(prior + "".join(rows), encoding="utf-8")
