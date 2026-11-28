"""Resgate de Zidane, Guardião e estabilização temporária de Vivi."""

import re
from textwrap import indent


FIELD = 1652
STORY = ("( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13034 != 0 )"
         " && ( VARL_GenBool_13043 != 0 ) && ( ( VARL_GenBool_13044 != 0 ) || ( VARL_GenBool_13045 != 0 ) )"
         " && ( VARL_GenBool_13047 != 0 )")
VIVI_AWAKE = "VARL_GenBool_13045"
PACT = "VARL_GenBool_13049"
REACHED_ZIDANE = "VARL_GenBool_13050"
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")


def emphasis(phrase: str) -> str:
    return f"[C8B040][HSHD]{phrase}[C8C8C8][HSHD]"


DIALOGUE = {
    390: (f"[EIKO]\nA galeria abre mais adiante.\nOlhe perto das {emphasis('raízes baixas')}.",
          f"[EIKO]\nThe passage opens up ahead.\nLook near the {emphasis('low roots')}."),
    391: ("[EIKO]\nTem alguém ali… Zidane!", "[EIKO]\nThere's someone there… Zidane!"),
    392: ("[ZDNE]\nEiko? Quina?\nEu tô sonhando de novo?", "[ZDNE]\nEiko? Quina?\nAm I dreaming again?"),
    393: ("[EIKO]\nSeu bobo! Todo mundo achou\nque você tinha morrido!", "[EIKO]\nYou idiot! We all thought\nyou were dead!"),
    394: ("[ZDNE]\nAs raízes fecharam a galeria e me\nmantiveram preso, quase dormindo.",
          "[ZDNE]\nThe roots closed the passage and\nkept me trapped, barely awake."),
    395: ("[ZDNE]\nEspera. Por que a Quina\nestá carregando o Vivi?", "[ZDNE]\nWait. Why is Quina\ncarrying Vivi?"),
    396: ("[QUIN]\nVivi caiu. Quina trouxe até aqui.\nEiko sabe o que fazer.", "[QUIN]\nVivi fell. Quina brought him here.\nEiko know what to do."),
    397: (f"[EIKO]\nA gente precisa da {emphasis('Chuva')}\ne da {emphasis('Raiz')} para ajudar Vivi.",
          f"[EIKO]\nWe need the {emphasis('Rain Shard')}\nand the {emphasis('Root Shard')} to help Vivi."),
    398: ("[ZDNE]\nA passagem está atrás daquela raiz.\nFiquei ouvindo ela se mexer.",
          "[ZDNE]\nThe way out is behind that root.\nI kept hearing it move."),
    399: ("Glin\nDá pra respirar aqui um pouco.\nEu fico de olho na passagem.",
          "Glin\nWe can catch our breath here.\nI'll keep an eye on the passage."),
    400: ("[EIKO]\nQuina, a raiz está se mexendo.\nVamos abrir espaço pro Zidane.",
          "[EIKO]\nQuina, the root's moving.\nLet's clear a way for Zidane."),
    401: ("O Guardião fecha o caminho\nentre as raízes.", "The Guardian blocks the way\nthrough the roots."),
    402: (f"[EIKO]\nZidane, segura a mão dele.\nVou aproximar a {emphasis('Chuva')} e a {emphasis('Raiz')}.",
          f"[EIKO]\nZidane, hold his hand. I'll bring\nthe {emphasis('Rain Shard')} and {emphasis('Root Shard')} close."),
    403: ("Glin\nA árvore está respondendo.\nAgora os dois estão no mesmo ritmo.",
          "Glin\nThe tree is answering.\nNow they're beating together."),
    404: ("[QUIN]\nVivi ficou quentinho.\nQuina sente na mão.", "[QUIN]\nVivi feels warm.\nQuina feel it in his hand."),
    405: ("[VIVI]\n…Zidane?", "[VIVI]\n…Zidane?"),
    406: ("[ZDNE]\nOi, baixinho.", "[ZDNE]\nHey, little guy."),
    407: ("[EIKO]\nO pulso firmou. A árvore vai\ndar tempo pra gente.", "[EIKO]\nThe pulse is steady. The tree's\nbought us some time."),
    408: ("[VIVI]\nEu já estava travando na vila.\nFiquei com medo de contar.", "[VIVI]\nI was already stopping back home.\nI was afraid to tell anyone."),
    409: ("[ZDNE]\nEu fui atrás do Kuja sozinho.\nSem dizer a ninguém pra onde eu ia.", "[ZDNE]\nI went after Kuja alone.\nI didn't tell anyone where."),
    410: ("[VIVI]\nEu não queria ser mais um peso.", "[VIVI]\nI didn't want to be a burden."),
    411: ("[ZDNE]\nÉ… a gente fez a mesma coisa.\nTentou carregar tudo sozinho.", "[ZDNE]\nYeah… we did the same thing.\nTried to carry it all alone."),
    412: ("[ZDNE]\nTrato? Daqui pra frente,\nninguém some sem avisar.", "[ZDNE]\nDeal? From now on,\nno disappearing without a word."),
    413: ("[VIVI]\nTrato.", "[VIVI]\nDeal."),
    414: (f"[EIKO]\nQuando você segurou Vivi, eu vi\no desenho de um {emphasis('Genoma')}.",
          f"[EIKO]\nWhen you held Vivi, I saw\nthe shape of a {emphasis('Genome')} pattern."),
    415: ("[EIKO]\nPodemos ler esse padrão pra cada\nmago ficar com o próprio vínculo.",
          "[EIKO]\nWe can read that pattern so each\nmage can have a bond of their own."),
    416: ("[ZDNE]\nPode contar comigo. Agora vamos\nvoltar por onde vocês entraram.", "[ZDNE]\nCount me in. Let's go back\nthe way you came."),
    417: ("[ZDNE]\nVai devagar. Desta vez,\na gente sai junto.", "[ZDNE]\nTake it slow. This time\nwe're getting out together."),
    419: ("[ZDNE]\nEu acordava por instantes. Tentava\nchamar alguém, mas não saía som.",
          "[ZDNE]\nI'd wake up for a moment and try\nto call out. No sound came out."),
    420: ("[ZDNE]\nAntes de morrer, Kuja pediu desculpa.\nDisse que deixou algo por terminar.",
          "[ZDNE]\nBefore he died, Kuja said he was sorry.\nHe said he'd left something unfinished."),
    421: (f"[ZDNE]\nEle falou em {emphasis('Dali')}. Disse que o que\nmontou lá já esperava por alguém.",
          f"[ZDNE]\nHe mentioned {emphasis('Dali')}. Said whatever\nhe built was already waiting for someone."),
}


def _replace(source: str, anchor: str, revised: str) -> str:
    if source.count(anchor) != 1:
        raise ValueError(f"Campo {FIELD}: âncora inesperada {anchor.splitlines()[0]!r}")
    return source.replace(anchor, revised, 1)


def _guard(body: str, spaces: int = 4) -> str:
    pad = " " * spaces
    return f"{pad}if ( {STORY} ) {{\n" + indent(body, pad + "    ") + pad + "}\n"


def _first(source: str, function: str, body: str) -> str:
    anchor = f"Function {function}\n"
    return _replace(source, anchor, anchor + _guard(body))


def _add_function(source: str, cue: str, name: str, tag: int, body: str) -> str:
    fragment = f"#HW newfunction {tag}\nFunction {name}\n" + indent(body, "    ") + "\n\n"
    return _replace(source, cue, fragment + cue)


def _say(*ids: int) -> str:
    return "".join(f"WindowSync( 0, 16, {index} )\n" for index in ids)


_START = f"""\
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
InitObject( 15, 0 ) // Avatar
InitObject( 8, 0 ) // Zidane
InitObject( 21, 0 ) // Eiko
InitObject( 17, 0 ) // Glin
if ( {VIVI_AWAKE} == 0 ) {{
    InitObject( 16, 0 ) // Vivi inconsciente
}}
InitRegion( 12, 0 ) // Retorno pela galeria
RunSoundCode( 0, 109 ) // Iifa, the Ancient Tree of Life
while ( SyncSounds != 0 ) {{
    Wait( 1 )
}}
set Field_MusicVolume = 110
RunSoundCode1( 16897, 109, Field_MusicVolume )
set VAR_GlobBool_167 = 0
SetTriangleFlagMask( 255 )
Wait( 2 )
SetCameraBounds( 0, 16, 496, 0, 336 )
CalculateScreenPosition( 250 )
FadeFilter( 7, 16, 255, 0, 0, 0 )
Wait( 16 )
if ( {REACHED_ZIDANE} == 0 ) {{
    WindowSync( 0, 16, 390 )
}}
set VAR_GlobBool_159 = 1
EnableMove(  )
EnableMenu(  )
return
"""


VIVI_ANIM = (148, 571, 419, 917, 918)
QUINA_ANIM = (3228, 3237, 3230, 3235, 3227)
ZIDANE_ANIM = (200, 25, 38, 40, 41)
EIKO_ANIM = (7503, 7518, 7506, 7516, 7514)


def _actor(model: int, size: int, point: tuple[int, int, int], direction: int,
           animations: tuple[int, int, int, int, int], *, flags: int, radius: int) -> str:
    x, height, z = point
    stand, walk, run, left, right = animations
    return f"""\
SetModel( {model}, {size} )
CreateObject( {x}, {z} )
MoveInstantXZY( {x}, {height}, {z} )
TurnInstant( {direction} )
SetStandAnimation( {stand} )
SetWalkAnimation( {walk} )
SetRunAnimation( {run} )
SetLeftAnimation( {left} )
SetRightAnimation( {right} )
SetObjectLogicalSize( {radius}, 30, 44 )
SetHeadFocusMask( 65, 57 )
SetAnimationStandSpeed( 14, 16, 18, 20 )
SetObjectFlags( {flags} )
SetPathing( 1 )
"""


def _player() -> str:
    point = (596, -167, -2073)
    quina = _actor(273, 92, point, 107, QUINA_ANIM, flags=7, radius=33)
    vivi = _actor(8, 61, point, 107, VIVI_ANIM, flags=7, radius=20)
    return (
        f"if ( {VIVI_AWAKE} == 0 ) {{\n" + indent(quina, "    ") + "} else {\n"
        + indent(vivi, "    ") + "}\nDefinePlayerCharacter(  )\nset VAR_GlobBool_158 = 1\nreturn\n"
    )


_ZIDANE = (
    _actor(98, 93, (-1860, 2041, 6550), 0, ZIDANE_ANIM, flags=5, radius=22)
    + f"if ( {VIVI_AWAKE} == 0 ) {{\n    SetStandAnimation( 2588 ) // Ajoelhado\n}}\nreturn\n"
)
_VIVI = (
    _actor(8, 61, (-2060, 2041, 6440), 20, VIVI_ANIM, flags=9, radius=12)
    + "DisableInactiveAnimation(  )\nEnableHeadFocus( 0 )\nSetAnimationFlags( 1, 0 )\n"
    "SetAnimationInOut( 107, 108 )\nSetStandAnimation( 3798 )\nRunAnimation( 3798 )\nWaitAnimation(  )\nreturn\n"
)
_EIKO = _actor(443, 63, (-1660, 2041, 6530), 24, EIKO_ANIM, flags=9, radius=14) + "return\n"
_GLIN = _actor(662, 61, (-1740, 2041, 6200), 100, VIVI_ANIM, flags=9, radius=5) + "return\n"


def _rest() -> str:
    script = []
    for ally, level_floor in ((5, 13), (6, 14), (11, 15)):
        script.append(f"if ( IsInParty({ally}) ) {{\n"
                      f"    if ( GetCharacterLevel({ally}) < {level_floor} ) {{\n"
                      f"        SetCharacterLevel( {ally}, {level_floor} )\n    }}\n"
                      f"    if ( GetHP({ally}) < ( ( GetMaxHP({ally}) + 1 ) / 2 ) ) {{\n"
                      f"        SetHP( {ally}, ( GetMaxHP({ally}) + 1 ) / 2 )\n    }}\n"
                      f"    if ( GetMP({ally}) < ( ( GetMaxMP({ally}) + 2 ) / 3 ) ) {{\n"
                      f"        SetMP( {ally}, ( GetMaxMP({ally}) + 2 ) / 3 )\n    }}\n}}\n")
    return "".join(script)


def _duel(battle: int) -> str:
    pact = _say(*range(408, 416), 420, 421, 416) + f"set {PACT} = 1\n"
    return (
        "ifnot ( IsMovementEnabled ) {\n    return\n}\nDisableMove(  )\nDisableMenu(  )\n"
        f"if ( {VIVI_AWAKE} != 0 ) {{\n"
        f"    if ( {PACT} == 0 ) {{\n" + indent(pact, "        ")
        + "    } else {\n        WindowSync( 0, 16, 417 )\n    }\n"
        "    EnableMenu(  )\n    EnableMove(  )\n    return\n}\n"
        f"if ( {REACHED_ZIDANE} == 0 ) {{\n" + indent(_say(391, 392, 393, 394, 419, 395, 396, 398, 399) + _rest(), "    ")
        + f"    set {REACHED_ZIDANE} = 1\n}}\n"
        "if ( ( GetItemCount(ConvertKeyItemId(1005)) == 0 ) || ( GetItemCount(ConvertKeyItemId(1006)) == 0 ) ) {\n"
        "    WindowSync( 0, 16, 397 )\n    EnableMenu(  )\n    EnableMove(  )\n    return\n}\n"
        "EnableDialogChoices( 3, 1 )\nWindowSync( 0, 16, 418 )\n"
        "if ( GetDialogChoice != 0 ) {\n    EnableMenu(  )\n    EnableMove(  )\n    return\n}\n"
        + _say(400, 401)
        + f"BattleEx( 1, 0, {battle} )\n"
        "Wait( 2 )\nFadeFilter( 7, 16, 255, 0, 0, 0 )\nWait( 16 )\n"
        "if ( ( GetBattleResult != 1 ) && ( GetBattleResult != 2 ) ) {\n"
        "    EnableMenu(  )\n    EnableMove(  )\n    return\n}\n"
        + _say(402)
        + "RunScriptSync( 2, 21, 45 ) // Eiko aproxima a chuva e a raiz\n"
        + _say(403)
        + "FadeFilter( 4, 10, 255, 105, 166, 142 )\nWait( 11 )\n"
        "RunScriptSync( 2, 16, 45 ) // Vivi volta a se mover\n"
        "FadeFilter( 4, 16, 255, 0, 0, 0 )\nWait( 17 )\n"
        + _say(404, 405, 406, 407)
        + "SetHP( 1, ( GetMaxHP(1) + 1 ) / 2 )\n"
        "if ( !IsInParty(1) ) {\n    set VAR_GlobBool_147 = AddParty(1)\n}\n"
        f"set {VIVI_AWAKE} = 1\n"
        "SetStandAnimation( 200 )\n"
        "RunScriptSync( 2, 15, 45 ) // Quina dá espaço\n"
        "RunScriptSync( 2, 16, 46 ) // O controle volta a Vivi\n"
        "CalculateScreenPosition( 250 )\nWait( 22 )\n"
        + pact
        + "EnableMove(  )\nEnableMenu(  )\nreturn\n"
    )


def patch_rescue(source: str, battle: int) -> str:
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(FIELD)]:
        raise ValueError(f"Esperado somente o campo {FIELD}")
    text = source.replace("\r\n", "\n")
    control = "    SetControlDirection( -8, -8 )\n"
    text = _replace(text, control, control + _guard(_START))
    for function in ("Main_Loop", "Zidane_Loop", "Vivi_Loop", "Eiko_Loop", "Dagger_Loop", "Moogle_Book_Loop"):
        text = _first(text, function, "return\n")
    text = _first(text, "Main_Reinit", "SetRandomBattleFrequency( 0 )\nSetTriangleFlagMask( 255 )\n"
                  "set VAR_GlobBool_158 = 1\nset VAR_GlobBool_159 = 1\nCalculateScreenPosition( 250 )\nreturn\n")
    for name, body in (("Zidane", _player()), ("Vivi", _VIVI), ("Eiko", _EIKO), ("Dagger", _GLIN), ("Moogle_Book", _ZIDANE)):
        text = _first(text, f"{name}_Init", body)
    text = _add_function(text, "#HW newentry 9\n", "Moogle_Book_SpeakBTN", 3, _guard(_duel(battle), 0) + "return\n")
    text = _add_function(text, "#HW newentry PC1\n", "Zidane_45", 45,
                         "SetObjectFlags( 9 )\nSetObjectLogicalSize( 5, 0, 0 )\nreturn\n")
    text = _add_function(text, "#HW newentry PC2\n", "Vivi_45", 45,
                         "SetAnimationInOut( 0, 255 )\nSetStandAnimation( 148 )\nRunAnimation( 148 )\nreturn\n")
    text = _add_function(text, "#HW newentry PC2\n", "Vivi_46", 46,
                         "SetObjectFlags( 7 )\nSetObjectLogicalSize( 20, 30, 44 )\nSetPathing( 1 )\nDefinePlayerCharacter(  )\nreturn\n")
    return text.rstrip() + "\n\n\n#HW newfunction 45\nFunction Eiko_45\n" + indent(
        "RunAnimation( 3792 )\nWait( 22 )\nRunSoundCode3( 53248, 2305, 0, -128, 85 )\nSetStandAnimation( 7503 )\nreturn\n", "    "
    )


def rescue_text() -> str:
    out = []
    for number, (portuguese, english) in DIALOGUE.items():
        out.append(f"#HW text {number}")
        for language in LANGUAGES:
            out.extend((f"#HW language {language}", f"[STRT=232,3][MPOS=32,127][FLIM]{portuguese if language == 'us' else english}", ""))

    out.append("#HW text 418")
    for language in LANGUAGES:
        prompt, fight, pause = ("Zidane precisa sair daqui.", "Enfrentar o Guardião", "Preparar o grupo") if language == "us" else (
            "We need to get Zidane out.", "Face the Guardian", "Prepare the party"
        )
        out.extend((f"#HW language {language}", f"[STRT=216,4][PCHC=2,1][IMME]{prompt}\n"
                    f"[CHOO][MOVE=18,0]{fight}\n[MOVE=18,0]{pause}", ""))
    return "\n".join(out)
