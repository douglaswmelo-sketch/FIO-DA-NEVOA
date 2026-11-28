"""Liga Até a Pedra à jornada da nave de Cid e ao bosque de Ygg."""

import re
from textwrap import dedent, indent


FOREST = 255
PREVIEW_ENTRANCE = 681
AIRSHIP_ENTRANCE = 695
YGG_FIELD = 257
YGG_ENTRANCE = 696
YGG_RETURN = 698
AIRSHIP_FIELD = 2850
AIRSHIP_RETURN = 694
CAMPAIGN_ORIGIN = "VARL_GenBool_13042"
RESCUED = "VARL_GenBool_13026"

PREVIEW = f"( General_ScenarioCounter >= 12060 ) && ( General_FieldEntrance == {PREVIEW_ENTRANCE} )"
CAMPAIGN_PHASE = f"( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13041 != 0 ) && ( {CAMPAIGN_ORIGIN} != 0 )"
CAMPAIGN = f"( {CAMPAIGN_PHASE} ) && ( ( General_FieldEntrance == {AIRSHIP_ENTRANCE} ) || ( General_FieldEntrance == {YGG_RETURN} ) )"
MODE = f"( {PREVIEW} ) || ( {CAMPAIGN} )"
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")


def _replace(source: str, anchor: str, replacement: str) -> str:
    if source.count(anchor) != 1:
        raise ValueError(f"Campo 255: trecho ausente ou repetido: {anchor.splitlines()[0]!r}")
    return source.replace(anchor, replacement, 1)


def _routine(source: str, name: str) -> str:
    matches = re.findall(rf"(?ms)^Function {name}\n.*?(?=^#HW |\Z)", source)
    if len(matches) != 1:
        raise ValueError(f"Campo 255: esperava a função {name} exatamente uma vez")
    return matches[0]


def _branch(condition: str, body: str, level: int = 4) -> str:
    spacing = " " * level
    return (
        f"{spacing}if ( {condition} ) {{\n"
        + indent(dedent(body).strip() + "\n", spacing + "    ")
        + f"{spacing}}}\n"
    )


def _box(text: int) -> str:
    return f"WindowSync( 0, 16, {text} )\n"


def _choose(count: int, text: int) -> str:
    return f"EnableDialogChoices( {2 ** count - 1}, 0 )\n" + _box(text)


def _transfer(destination: int, entrance: int, *, clear_origin: bool = False) -> str:
    reset = f"set {CAMPAIGN_ORIGIN} = 0\n" if clear_origin else ""
    return f"""\
set VAR_GlobBool_158 = 0
set VAR_GlobBool_162 = 0
set VAR_GlobBool_163 = 0
CalculateExitPosition(  )
ExitField(  )
SetTriangleFlagMask( 127 )
PreloadField( 5, {destination} )
set VAR_GlobInt16_21 = {destination}
CalculateScreenPosition( 250 )
FadeFilter( 6, 24, 255, 0, 0, 0 )
Wait( 25 )
set Field_AmbientSoundState1 = 3
set Field_AmbientSoundState2 = 3
RunSoundCode1( 20864, 655, 0 )
RunSoundCode1( 20864, 651, 0 )
{reset}set General_FieldEntrance = {entrance}
Field( {destination} )
return
"""


def _campaign_or_preview(campaign: str, preview: str, level: int) -> str:
    spacing = " " * level
    return (
        f"{spacing}if ( {CAMPAIGN} ) {{\n"
        + indent(campaign, spacing + "    ")
        + f"{spacing}}} else {{\n"
        + indent(preview, spacing + "    ")
        + f"{spacing}}}\n"
    )


def _restore_entry(source: str) -> str:
    main = _routine(source, "Main_Init")
    original = f"""\
    if ( General_LoadedGame == 1 ) {{
        if ( General_ScenarioCounter >= 12060 ) {{
            set General_FieldEntrance = {PREVIEW_ENTRANCE}
        }} else {{
            set General_FieldEntrance = 10000
        }}
    }}
    set General_LoadedGame = 0
"""
    arrival = f"""\
    if ( General_LoadedGame == 1 ) {{
        if ( {CAMPAIGN_PHASE} ) {{
            set General_FieldEntrance = {AIRSHIP_ENTRANCE}
        }} else {{
            if ( General_ScenarioCounter >= 12060 ) {{
                set General_FieldEntrance = {PREVIEW_ENTRANCE}
            }} else {{
                set General_FieldEntrance = 10000
            }}
        }}
    }}
    set General_LoadedGame = 0
    if ( {PREVIEW} ) {{
        set {CAMPAIGN_ORIGIN} = 0
    }}
"""
    return _replace(source, main, _replace(main, original, arrival))


def _start_scene(source: str) -> str:
    main = _routine(source, "Main_Loop")
    return_from_ygg = f"( General_FieldEntrance == {YGG_RETURN} ) && ( {RESCUED} != 0 )"
    campaign = (
        f"if ( {return_from_ygg} ) {{\n"
        "    RunScriptSync( 2, 8, 27 ) // Volta pela passarela do mesmo modo\n"
        + indent(_box(319), "    ") + "} else {\n"
        f"    if ( {RESCUED} == 0 ) {{\n"
        + indent(_box(313) + _box(314), "        ") + "    } else {\n"
        + indent(_box(320), "        ") + "    }\n}\n"
    )
    main_new = _replace(main, "        WindowSync( 0, 16, 260 )\n", _campaign_or_preview(campaign, _box(260), 8))
    main_new = _replace(main_new, "            WindowSync( 0, 16, 291 )\n", _branch(f"!( {CAMPAIGN} )", _box(291), 12))
    return _replace(source, main, main_new)


def _finish_rescue(source: str) -> str:
    river = _routine(source, "Region6_Talk")
    main_menu = "                EnableDialogChoices( 15, 0 )\n                WindowSync( 0, 16, 292 )\n"
    to_ship = _transfer(AIRSHIP_FIELD, AIRSHIP_RETURN, clear_origin=True)
    to_ygg = _transfer(YGG_FIELD, YGG_ENTRANCE)
    woods = (
        "RunScriptSync( 2, 8, 25 ) // Travessia guiada até o tablado\n"
        "RunScriptSync( 2, 8, 26 ) // Desembarque no solo firme\n"
        + _box(318) + to_ygg
    )
    campaign_menu = (
        _choose(5, 311)
        + _branch("GetDialogChoice == 3", woods, 0)
        + _branch("GetDialogChoice == 4", to_ship, 0)
    )
    river_new = _replace(river, main_menu, _campaign_or_preview(campaign_menu, _choose(4, 292), 16))
    river_new = _replace(
        river_new,
        "            EnableDialogChoices( 7, 0 )\n            WindowSync( 0, 16, 293 )\n",
        _campaign_or_preview(_choose(3, 321), _choose(3, 293), 12),
    )
    river_new = _replace(
        river_new,
        "            EnableDialogChoices( 7, 0 )\n            WindowSync( 0, 16, 261 )\n",
        _campaign_or_preview(_choose(3, 310), _choose(3, 261), 12),
    )
    # As três primeiras escolhas conservam o comportamento original, incluindo ouvir as raízes.
    preview_exit = "        if ( GetDialogChoice == 2 ) {\n            DisableMove(  )\n"
    river_new = _replace(river_new, preview_exit, preview_exit + _branch(CAMPAIGN, to_ship, 12))
    land_bridge = (
        "ShowTile( 27, 1 )\n"
        "set VAR_LocUInt8_1 = 1\n"
        + _box(315)
    )
    end = "            } else {\n                WindowSync( 0, 16, 295 )\n            }\n"
    river_new = _replace(river_new, end, end + _branch(CAMPAIGN, land_bridge, 12))
    return _replace(source, river, river_new)


def _campaign_exit(source: str) -> str:
    exit_talk = _routine(source, "Region7_Talk")
    selection = "        EnableDialogChoices( 3, 0 )\n        WindowSync( 0, 16, 296 )\n"
    exit_new = _replace(exit_talk, selection, _campaign_or_preview(_choose(2, 312), _choose(2, 296), 8))
    cue = "        if ( GetDialogChoice == 1 ) {\n            DisableMove(  )\n"
    exit_new = _replace(exit_new, cue, cue + _branch(CAMPAIGN, _transfer(AIRSHIP_FIELD, AIRSHIP_RETURN, clear_origin=True), 12))
    return _replace(source, exit_talk, exit_new)


def _reverse_passarela(source: str) -> str:
    initializer = _routine(source, "Zidane_Init")
    original = "        CreateObject( -608, -1721 )\n        TurnInstant( 128 )\n"
    landing = "CreateObject( -600, -1370 )\nTurnInstant( 192 )\n"
    from_ygg = f"( {CAMPAIGN} ) && ( General_FieldEntrance == {YGG_RETURN} ) && ( {RESCUED} != 0 )"
    saved = (
        f"        if ( {from_ygg} ) {{\n" + indent(landing, "            ") + "        } else {\n"
        + indent(dedent(original), "            ") + "        }\n"
    )
    source = _replace(source, initializer, _replace(initializer, original, saved))

    movement = (
        ((-471, -249, -1337), 60), ((-416, -291, -1364), 60), ((-420, -339, -1384), 60),
        ((-834, -328, -1332), 96), ((-823, -276, -1311), 60),
        ((-758, -238, -1299), 60), ((-648, -193, -1280), 60),
    )
    step_commands = []
    for point, limit in movement:
        if limit == 96:
            step_commands.append("TurnInstant( 64 )")
        x, y, z = point
        step_commands.extend(("InitWalk(  )", f"SetAnimationFlags( 0, {limit} )", f"WalkXZY( {x}, {y}, {z} )"))
    reverse = (
        "SetWalkSpeed( 10 )\nSetPathing( 0 )\nDisableShadow(  )\n"
        "MoveInstantXZY( -600, -193, -1370 )\n"
        + "\n".join(step_commands) + "\n"
        "MoveInstantXZY( -648, -193, -1280 )\nSetPathing( 1 )\nSetWalkSpeed( 30 )\n"
        "EnableShadow(  )\nWait( 1 )\nreturn\n"
    )
    new = "#HW newfunction 27\nFunction Vivi_27\n" + indent(reverse, "    ") + "\n\n"
    return _replace(source, "#HW newentry PC1\n", new + "#HW newentry PC1\n")


def patch_riverbank(source: str) -> str:
    """Estende o campo 255 da build da passarela, preservando a visita 681."""
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(FOREST)]:
        raise ValueError("Use apenas o bloco autoral 255 da build da passarela")
    newline = "\r\n" if "\r\n" in source else "\n"
    text = source.replace("\r\n", "\n")
    checks = text.count(PREVIEW)
    if checks < 8:
        raise ValueError(f"Campo 255: esperava os controles da visita 681, encontrados {checks}")
    text = text.replace(PREVIEW, MODE)
    text = _replace(
        text,
        f"( ( General_ScenarioCounter < 12060 ) || ( General_FieldEntrance != {PREVIEW_ENTRANCE} ) )",
        f"!( {MODE} )",
    )
    text = _restore_entry(text)
    reinit = "Function Main_Reinit\n    ShowTile( 27, VAR_LocUInt8_0 )\n"
    current_bridge = _branch(f"( {CAMPAIGN} ) && ( {RESCUED} != 0 )", "set VAR_LocUInt8_0 = 1")
    text = _replace(text, reinit, "Function Main_Reinit\n" + current_bridge + "    ShowTile( 27, VAR_LocUInt8_0 )\n")
    text = _start_scene(text)
    text = _finish_rescue(text)
    text = _campaign_exit(text)
    return _reverse_passarela(text).replace("\n", newline)


DIALOGUE = (
    (313, "Floresta Petrificada\nO rio transbordou. A tratadora pede\najuda com as mudas na margem.",
          "Petrified Forest\nThe river spilled over. The caretaker\nneeds help with her saplings."),
    (314, "Tratadora\nSe ouvirem uma voz na água, é Ygg.\nEla nos alcança pelas raízes.",
          "Caretaker\nIf you hear a voice in the water, it's Ygg.\nShe reaches us through the roots."),
    (315, "Tratadora\nAs mudas estão a salvo. Com a corda\nfirme, dá pra montar a passarela.",
          "Caretaker\nThe saplings are safe. With the rope\nsecure, we can put up the footbridge."),
    (318, "[EIKO]\nA voz de Ygg vem lá do fundo.\nPor entre essas raízes, Vivi.",
          "[EIKO]\nYgg's voice is coming from deeper in.\nThrough these roots, Vivi."),
    (319, "[EIKO]\nA nave do Cid está no ponto de pouso.\nVamos pela margem.",
          "[EIKO]\nCid's airship is at the landing site.\nLet's follow the riverbank."),
    (320, "A passarela continua firme.\nExamine o rio para seguir ao bosque.",
          "The footbridge is still sturdy.\nCheck the river to reach the grove."),
)

MENUS = (
    (310, "O rio está subindo.", ("Agora não", "Ajudar no resgate", "Voltar à nave de Cid"),
          "The river is rising.", ("Not now", "Help the saplings", "Return to Cid’s airship")),
    (311, "Na margem do rio", ("Agora não", "Ouvir Ygg", "Cruzar pela passarela", "Seguir pelo bosque", "Voltar à nave de Cid"),
          "At the riverbank", ("Not now", "Listen to Ygg", "Cross the footbridge", "Enter the grove", "Return to Cid’s airship")),
    (312, "Voltar à nave de Cid?", ("Ficar no rio", "Voltar à nave de Cid"),
          "Return to Cid’s airship?", ("Stay by the river", "Board the airship")),
    (321, "Na margem do rio", ("Ficar no rio", "Testar outra rota", "Voltar à nave de Cid"),
          "At the riverbank", ("Stay by the river", "Try the other route", "Return to Cid’s airship")),
)


def riverbank_text() -> str:
    """Diálogos e menus de campanha no banco 4, sem reescrever a prévia."""
    out = ["#HW filetype TEXT", "", "#HW fileid 4 // Evil Forest"]
    for index, portuguese, english in DIALOGUE:
        out.append(f"#HW text {index}")
        for language in LANGUAGES:
            body = portuguese if language == "us" else english
            out.extend((f"#HW language {language}", f"[STRT=248,{len(body.splitlines())}][MPOS=35,127][FLIM]{body}", ""))

    for index, portuguese, pt_choices, english, en_choices in MENUS:
        out.append(f"#HW text {index}")
        for language in LANGUAGES:
            title, choices = (portuguese, pt_choices) if language == "us" else (english, en_choices)
            body = "\n".join(f"[MOVE=18,0]{choice}" for choice in choices)
            out.extend((f"#HW language {language}", f"[STRT=207,{len(choices) + 1}][MPOS=28,95][PCHC={len(choices)},0][IMME]{title}\n[CHOO]{body}", ""))
    return "\n".join(out)
