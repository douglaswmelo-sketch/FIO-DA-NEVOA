"""Fecho da Caverna e abertura do Ato 2 a bordo da nave de Cid."""

import re
from textwrap import dedent, indent


CAVE_FIELD = 311
SHIP_FIELD = 2850
SHIP_DEPARTURE = 693
SHIP_RETURN = 694
BURMECIA_FIELD = 750
BURMECIA_ENTRANCE = 692
FLAG_ATO_2 = "VARL_GenBool_13034"
SHIP_MODE = f"( General_ScenarioCounter >= 12060 ) && ( {FLAG_ATO_2} != 0 )"
SHIP_ENTRANCE = f"( General_FieldEntrance == {SHIP_DEPARTURE} ) || ( General_FieldEntrance == {SHIP_RETURN} )"
SHIP_ACTIVE = f"{SHIP_MODE} && ( {SHIP_ENTRANCE} )"
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")


def _replace(text: str, old: str, new: str) -> str:
    if text.count(old) != 1:
        raise ValueError(f"Trecho obrigatório inesperado: {old.splitlines()[0]}")
    return text.replace(old, new, 1)


def _field(source: str, expected: int) -> tuple[str, str]:
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(expected)]:
        raise ValueError(f"Esperado apenas o campo {expected}")
    return source.replace("\r\n", "\n"), "\r\n" if "\r\n" in source else "\n"


def _routine(text: str, name: str) -> str:
    found = re.findall(rf"(?ms)^Function {name}\n.*?(?=^#HW |\Z)", text)
    if len(found) != 1:
        raise ValueError(f"Esperava uma função {name}")
    return found[0]


def _branch(condition: str, body: str, indentation: int = 4) -> str:
    prefix = " " * indentation
    code = indent(dedent(body).strip() + "\n", prefix + "    ")
    return f"{prefix}if ( {condition} ) {{\n{code}{prefix}}}\n"


def _insert(text: str, name: str, body: str, condition: str = SHIP_ACTIVE) -> str:
    anchor = f"Function {name}\n"
    return _replace(text, anchor, anchor + _branch(condition, body))


def patch_cave_exit(source: str) -> str:
    """Mantém a saída como ação de campo e coloca Cid antes das visitas de teste."""
    text, newline = _field(source, CAVE_FIELD)
    prompt = _routine(text, "Region4_Talk")
    choice = "    if ( GetDialogChoice == 3 ) {\n"
    dala = prompt.index(choice) + len(choice)
    finish_dali = "        set VARL_GenBool_13029 = 1\n"
    common = dedent(prompt[dala : prompt.index(finish_dali, dala)])
    common = common.replace("356", str(SHIP_FIELD)).replace("Moinho de Dali", "Nave do Cid")
    first = _branch(
        "GetDialogChoice == 0",
        common
        + "set VARL_GenBool_13029 = 0\nset VARL_GenBool_13030 = 0\nset VARL_GenBool_13031 = 0\n"
        + _branch("General_ScenarioCounter == 12060", "set General_ScenarioCounter = 12070", 0)
        + f"set {FLAG_ATO_2} = 1\nset General_FieldEntrance = {SHIP_DEPARTURE}\nField( {SHIP_FIELD} ) // Nave do Cid\nreturn\n",
    )
    with_first = _replace(prompt, choice, first + choice)
    with_first = _replace(
        with_first,
        "    DisableMove(  )\n    EnableDialogChoices( 15, 0 )",
        "    DisableMove(  )\n    DisableMenu(  )\n    EnableDialogChoices( 31, 4 )",
    )
    with_first = _replace(with_first, "        EnableMove(  )\n", "        EnableMenu(  )\n        EnableMove(  )\n")
    text = _replace(text, prompt, with_first)
    region = _routine(text, "Region4_Range")
    opening = "    if ( General_ScenarioCounter >= 12060 ) {\n        return\n    }\n"
    text = _replace(text, region, _replace(region, opening, opening.replace("        return", "        Bubble( 1 )\n        return")))
    return text.replace("\n", newline)


# O elenco usa slots existentes da ponte. Cada ramo termina antes da lógica vanilla.
ACTORS = {
    # modelo, cabeçalho, X, Z, direção, animações em ordem stand/walk/run/left/right e tamanho lógico
    "Zidane_Init": (8, 61, -525, -518, 185, (148, 571, 419, 917, 918), (20, 30, 44)),
    "Sailor_Init": (270, 112, -345, -604, 191, (12579, 12578, 12578, 12582, 12576), (20, 20, 30)),
    "Erin_Init": (662, 61, -540, -680, 148, (148, 571, 419, 917, 918), (12, 0, 0)),
    "Dagger_Init": (273, 92, -695, -550, 36, (3228, 3237, 3230, 3235, 3227), (20, 0, 0)),
    "Eiko_Init": (443, 63, -460, -705, 90, (7503, 7518, 7506, 7516, 7514), (20, 0, 0)),
}


def _actor(name: str) -> str:
    model, skeleton, x, z, angle, animations, size = ACTORS[name]
    a, b, c, d, e = animations
    radius, height, search = size
    player = name == "Zidane_Init"
    body = f"""\
SetModel( {model}, {skeleton} )
CreateObject( {x}, {z} )
TurnInstant( {angle} )
SetStandAnimation( {a} )
SetWalkAnimation( {b} )
SetRunAnimation( {c} )
SetLeftAnimation( {d} )
SetRightAnimation( {e} )
SetObjectLogicalSize( {radius}, {height}, {search} )
SetAnimationStandSpeed( 14, 16, 18, 20 )
SetObjectFlags( {7 if player else 5 if name == 'Sailor_Init' else 9} )
SetPathing( 1 )
"""
    if player:
        body += "SetInactiveAnimation( 912 )\nSetHeadFocusMask( 65, 57 )\nDefinePlayerCharacter(  )\nset VAR_GlobBool_158 = 1\n"
    return body + "return\n"


def _travel(destination: int, entrance: int, label: str) -> str:
    return f"""\
set VAR_GlobBool_158 = 0
SetTriangleFlagMask( 127 )
CalculateExitPosition(  )
ExitField(  )
PreloadField( 5, {destination} ) // {label}
set VAR_GlobInt16_21 = {destination}
CalculateScreenPosition( 250 )
FadeFilter( 6, 24, 255, 255, 255, 255 )
Wait( 25 )
RunSoundCode( 265, 65535 ) // Stop Current Music
RunSoundCode1( 20864, 2867, 0 ) // Stop airship motor
set General_FieldEntrance = {entrance}
Field( {destination} ) // {label}
return
"""


ARRIVAL_LINES = range(280, 292)


def patch_cid_bridge(source: str) -> str:
    """Monta a ponte e usa as entradas próprias desta viagem para conservar as cenas originais."""
    text, newline = _field(source, SHIP_FIELD)
    opening = f"""\
if ( ( General_FieldEntrance == {SHIP_DEPARTURE} ) || ( General_FieldEntrance == {SHIP_RETURN} ) || ( General_LoadedGame == 1 ) ) {{
    if ( General_LoadedGame == 1 ) {{
        set General_FieldEntrance = {SHIP_RETURN}
    }}
    set General_LoadedGame = 0
    set VAR_GlobBool_159 = 0
    set VAR_GlobBool_158 = 0
    set VAR_GlobBool_156 = 0
    set VAR_GlobBool_155 = 0
    set VAR_GlobBool_144 = 0
    set VAR_GlobUInt8_17 = 255
    set Field_AmbientSoundID1 = 65535
    set Field_AmbientSoundID2 = 65535
    set Field_AmbientSoundState1 = 0
    set Field_AmbientSoundState2 = 0
    DisableMove(  )
    DisableMenu(  )
    SetRandomBattleFrequency( 0 )
    SetControlDirection( -64, -64 )
    SetCameraBounds( 0, 0, 496, 0, 256 )
    SetTileCamera( 4, 0 )
    SetupTileLoopingWindow( 0, 80, 0, 416, 256 )
    MoveTileLoop( 4, 1, -96, 0 )
    InitObject( 5, 0 ) // Vivi
    InitObject( 2, 0 ) // Cid
    InitObject( 1, 0 ) // Glin
    InitObject( 7, 0 ) // Quina
    InitObject( 11, 0 ) // Eiko
    RunSoundCode( 0, 112 ) // Aboard the Hilda Garde
    while ( SyncSounds != 0 ) {{
        Wait( 1 )
    }}
    set Field_MusicVolume = 125
    RunSoundCode1( 16897, 112, Field_MusicVolume )
    set VAR_GlobBool_167 = 0
    SetTriangleFlagMask( 255 )
    Wait( 2 )
    CalculateScreenPosition( 250 )
    FadeFilter( 7, 16, 255, 0, 0, 0 )
    RunSoundCode3( 53248, 2867, 0, -128, 125 )
    Wait( 18 )
    if ( General_FieldEntrance == {SHIP_DEPARTURE} ) {{
""" + "".join(f"        WindowSync( 0, 16, {line} )\n" for line in ARRIVAL_LINES) + """\
    }
    set VAR_GlobBool_159 = 1
    set VAR_GlobBool_158 = 1
    EnableMenu(  )
    EnableMove(  )
    return
}
"""
    text = _insert(text, "Main_Init", opening, SHIP_MODE)
    text = _insert(text, "Main_Loop", "return\n")
    for name in ACTORS:
        text = _insert(text, name, _actor(name))
    for name in ("Erin_SpeakBTN", "Dagger_SpeakBTN", "Eiko_SpeakBTN"):
        text = _insert(text, name, "return\n")

    talk = """\
ifnot ( IsMovementEnabled ) {
    return
}
DisableMove(  )
DisableMenu(  )
EnableDialogChoices( 7, 2 )
WindowSync( 0, 16, 292 )
"""
    talk += _branch("GetDialogChoice == 0", _travel(BURMECIA_FIELD, BURMECIA_ENTRANCE, "Burmecia/Portão"), 0)
    talk += _branch("GetDialogChoice == 1", _travel(CAVE_FIELD, 682, "Saída da Caverna de Gelo"), 0)
    talk += "EnableMenu(  )\nEnableMove(  )\nreturn\n"
    text = _insert(text, "Sailor_SpeakBTN", talk)
    return text.replace("\n", newline)


CAVE_CHOICES = (
    ("A nave do Cid está lá fora.", "Cid's airship is waiting outside."),
    ("Embarcar com Cid", "Board Cid's airship"),
    ("Ir para a floresta", "Go to the forest"),
    ("Prévia de Dali", "Dali preview"),
    ("Descer a Dali", "Descend into Dali"),
    ("Ficar na caverna", "Stay in the cavern"),
)
DEPARTURE_CHOICES = (
    ("Cid\nOnde querem que eu pouse?", "Cid\nWhere should we set down?"),
    ("Descer em Burmecia", "Land in Burmecia"),
    ("Voltar à Caverna", "Return to the cavern"),
    ("Ficar na nave", "Stay on the airship"),
)
SHIP_LINES = {
    280: ("Cid\nTodo mundo a bordo?\nSegurem firme. Vou subir.", "Cid\nEveryone aboard? Hold tight.\nWe're going up."),
    281: ("Mikoto\nVivi. Está me ouvindo?", "Mikoto\nVivi. Can you hear me?"),
    282: ("Glin\nA pedra está falando?", "Glin\nIs the rock talking?"),
    283: ("[VIVI]\nÉ a Mikoto. Ela está longe, mas\no cristal traz a voz dela até aqui.", "[VIVI]\nThat's Mikoto. She's far away,\nbut the crystal carries her voice."),
    284: ("Glin\nOi, Mikoto. Eu sou o Glin.", "Glin\nHello, Mikoto. I'm Glin."),
    285: ("Mikoto\nOi, Glin. O fragmento de gelo\nrevelou mais quatro pontos.", "Mikoto\nHello, Glin. The ice fragment\nrevealed four more points."),
    286: ("Mikoto\nBurmecia, Cleyra, Monte Gulug\ne a Floresta Petrificada.", "Mikoto\nBurmecia, Cleyra, Mount Gulug,\nand the Petrified Forest."),
    287: ("Mikoto\nKuja separou as cinco peças.\nA matriz que as reúne ficou em Dali.", "Mikoto\nKuja split the five pieces. The matrix\nthat fits them together stayed in Dali."),
    288: ("[EIKO]\nIifa está respondendo de longe.\nE o ponto do Monte Gulug?", "[EIKO]\nIifa's responding from far away.\nWhat about the point at Mount Gulug?"),
    289: ("Mikoto\nO sinal do Gulug apagou.\nAlguém chegou lá primeiro.", "Mikoto\nThe signal at Mount Gulug went out.\nSomeone got there first."),
    290: ("[QUINA]\nEntão come rápido e sai correndo.", "[QUINA]\nThen we eat fast and get going."),
    291: ("Cid\nBurmecia fica mais perto.\nQuando quiserem descer, falem comigo.", "Cid\nBurmecia's closest. Talk to me\nwhen you're ready to land."),
}


def _menu(content, language_index: int, width: int) -> str:
    title, *choices = (row[language_index] for row in content)
    option_lines = "\n".join("[MOVE=18,0]" + answer for answer in choices)
    return f"[STRT={width},7][PCHC={len(choices)},{len(choices) - 1}][IMME]{title}\n[CHOO]{option_lines}"


def text_edits() -> str:
    out = ["#HW filetype TEXT", "", "#HW fileid 8 // Ice Cavern", "#HW text 228"]
    for language in LANGUAGES:
        out.extend((f"#HW language {language}", _menu(CAVE_CHOICES, int(language != "us"), 207), ""))
    out.append("#HW fileid 186 // Hilda Garde III")
    for text_id, wording in SHIP_LINES.items():
        out.append(f"#HW text {text_id}")
        for language in LANGUAGES:
            out.extend((f"#HW language {language}", "[STRT=245,3][MPOS=35,126][FLIM]" + wording[int(language != "us")], ""))
    out.append("#HW text 292")
    for language in LANGUAGES:
        out.extend((f"#HW language {language}", _menu(DEPARTURE_CHOICES, int(language != "us"), 205), ""))
    return "\n".join(out)
