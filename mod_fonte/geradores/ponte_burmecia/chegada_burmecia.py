"""Prepara o portão de Burmecia para a chegada da nave de Cid."""

import re
from textwrap import dedent, indent


FIELD_ID = 750
TEXT_ID = 77
ENTRANCE = 692
AIRSHIP_FIELD = 2850
AIRSHIP_RETURN = 694
STORY = "( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13034 != 0 )"
GREETED_FREYA = "VARL_GenBool_13036"
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")

# Os UIDs são os mesmos do campo original. Glin ocupa o ator de Vivi
# porque PC0 já controla Vivi no novo trecho.
VIVI_UID = 22
GLIN_UID = 23
FREYA_UID = 26

DIALOGUE = (
    (350, "Glin\nVivi! O céu está caindo!", "Glin\nVivi! The sky is falling!"),
    (351, "[VIVI]\nÉ chuva, Glin. Só água.", "[VIVI]\nIt's rain, Glin. Just water."),
    (352, "Glin\nO céu está triste?", "Glin\nIs the sky sad?"),
    (353, "Freya\nVivi! Faz tempo que não vejo\numa cara amiga por aqui.",
          "Freya\nVivi! It's been a long time since\nI saw a friendly face here."),
    (354, "Freya\nOs engenheiros de Alexandria vieram\najudar. Só que cavam sob o palácio.",
          "Freya\nAlexandria sent engineers to help.\nAll they do is dig under the palace."),
    (355, "Freya\nUma rua cedeu esta manhã. Tem gente\nferida do outro lado dos escombros.",
          "Freya\nA street gave way this morning.\nPeople are hurt beyond the rubble."),
    (356, "Glin\nAcho que posso ajudar os feridos.\nVocê me leva até eles?",
          "Glin\nI think I can help the injured.\nCan you take me to them?"),
    (357, "Freya\nAssim que a patrulha abrir passagem.\nCuidado com as rachaduras.",
          "Freya\nAs soon as the patrol clears a path.\nWatch out for cracks in the ground."),
    (358, "A rua cedeu adiante.\nA patrulha está abrindo passagem.",
          "The road ahead has collapsed.\nThe patrol is clearing a path."),
)


def _replace(source: str, anchor: str, result: str) -> str:
    if source.count(anchor) != 1:
        raise ValueError(f"Campo {FIELD_ID}: trecho inesperado em {anchor.splitlines()[0]!r}")
    return source.replace(anchor, result, 1)


def _guard(body: str) -> str:
    return f"    if ( {STORY} ) {{\n{indent(dedent(body).strip(), '        ')}\n    }}\n"


def _after_header(source: str, name: str, body: str) -> str:
    anchor = f"Function {name}\n"
    return _replace(source, anchor, anchor + _guard(body))


def _after_movement_guard(source: str, name: str, body: str) -> str:
    anchor = f"Function {name}\n    ifnot ( IsMovementEnabled ) {{\n        return\n    }}\n"
    return _replace(source, anchor, anchor + _guard(body))


def _vivi_model(model: int, x: int, z: int, angle: int, *, controller: bool) -> str:
    player = "DefinePlayerCharacter(  )\nset VAR_GlobBool_158 = 1\n" if controller else ""
    size = "20, 30, 44" if controller else "12, 0, 0"
    return dedent(
        f"""\
        SetModel( {model}, 61 )
        CreateObject( {x}, {z} )
        TurnInstant( {angle} )
        SetStandAnimation( 148 )
        SetWalkAnimation( 571 )
        SetRunAnimation( 419 )
        SetLeftAnimation( 917 )
        SetRightAnimation( 918 )
        SetInactiveAnimation( 912 )
        SetObjectLogicalSize( {size} )
        SetAnimationStandSpeed( 14, 16, 18, 20 )
        SetHeadFocusMask( 65, 57 )
        SetObjectFlags( 7 )
        SetPathing( 1 )
        """
    ) + player + "return\n"


def _arrival() -> str:
    actors = (GLIN_UID, VIVI_UID, GLIN_UID, FREYA_UID, FREYA_UID, FREYA_UID, GLIN_UID, FREYA_UID)
    scene = "\n".join(f"    WindowSyncEx( {actor}, 0, 128, {text_id} )" for actor, text_id in zip(actors, range(350, 358)))
    overlays = "\n".join(f"ShowTile( {tile}, 0 )" for tile in range(2, 12))
    return f"""\
DisableMove(  )
DisableMenu(  )
if ( General_FieldEntrance == 10000 ) {{
    set General_FieldEntrance = {ENTRANCE}
}}
set VAR_GlobBool_144 = 0
set VAR_GlobBool_155 = 0
set VAR_GlobBool_156 = 0
set VAR_GlobBool_158 = 0
set VAR_GlobUInt8_31 = 75
SetWeather( 8, 32 )
{overlays}
SetRandomBattleFrequency( 0 )
InitObject( {VIVI_UID}, 0 ) // Vivi
InitObject( {GLIN_UID}, 0 ) // Glin
InitObject( {FREYA_UID}, 0 ) // Freya
InitRegion( 20, 0 ) // Passagem para o bairro
InitRegion( 21, 0 ) // Saida para a nave
RunSoundCode( 0, 68 ) // Burmecia
while ( SyncSounds != 0 ) {{
    Wait( 1 )
}}
set Field_MusicVolume = 125
RunSoundCode1( 16897, 68, Field_MusicVolume )
set VAR_GlobBool_167 = 0
set Field_AmbientSoundState1 = 2
set Field_AmbientSoundState2 = 2
RunSoundCode3( 53376, 1321, 0, -128, VAR_GlobUInt8_31 )
RunSoundCode3( 54145, 1321, 0, -128, VAR_GlobUInt8_31 )
RunSoundCode3( 53440, 1322, 0, -128, VAR_GlobUInt8_31 )
RunSoundCode3( 54145, 1322, 0, -128, VAR_GlobUInt8_31 )
SetTriangleFlagMask( 255 )
Wait( 2 )
CalculateScreenPosition( 250 )
FadeFilter( 7, 16, 255, 0, 0, 0 )
Wait( 16 )
if ( {GREETED_FREYA} == 0 ) {{
{scene}
    set {GREETED_FREYA} = 1
}}
set VAR_GlobBool_159 = 1
EnableMove(  )
EnableMenu(  )
return
"""


def patch_burmecia(source: str) -> str:
    """Ativa a chegada com Freya sem despachar para os eventos originais da cidade."""
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(FIELD_ID)]:
        raise ValueError(f"Use somente o bloco do campo {FIELD_ID}")
    newline = "\r\n" if "\r\n" in source else "\n"
    text = source.replace("\r\n", "\n")
    cue = "    SetControlDirection( -10, -4 )\n"
    text = _replace(text, cue, cue + _guard(_arrival()))
    text = _after_header(text, "Zidane_Init", _vivi_model(8, 1, -197, 134, controller=True))
    text = _after_header(text, "Vivi_Init", _vivi_model(662, -160, 102, 0, controller=False))
    freya = "Function Freya_Init\n    set VAR_GlobInt16_0 = 352\n    set VAR_GlobInt16_4 = 63717\n"
    replacement = (
        f"Function Freya_Init\n    if ( {STORY} ) {{\n"
        "        set VAR_GlobInt16_0 = 185\n        set VAR_GlobInt16_4 = 220\n"
        "    } else {\n        set VAR_GlobInt16_0 = 352\n        set VAR_GlobInt16_4 = 63717\n    }\n"
    )
    text = _replace(text, freya, replacement)
    for loop in ("Zidane_Loop", "Vivi_Loop", "Freya_Loop"):
        text = _after_header(text, loop, "return")
    text = _after_header(
        text, "Main_Reinit",
        "SetWeather( 8, 32 )\nSetTriangleFlagMask( 255 )\nSetRandomBattleFrequency( 0 )\n"
        "set VAR_GlobBool_158 = 1\nset VAR_GlobBool_159 = 1\n"
        "CalculateScreenPosition( 250 )\nFadeFilter( 7, 16, 255, 0, 0, 0 )\n"
        "EnableMove(  )\nEnableMenu(  )\nreturn",
    )

    text = _after_movement_guard(text, "Region20_Range", "Bubble( 1 )\nreturn")
    north = """\
#HW newfunction 3
Function Region20_SpeakBTN
    if ( ( IsMovementEnabled ) && ( {story} ) ) {{
        DisableMove(  )
        DisableMenu(  )
        WindowSync( 0, 16, 358 )
        EnableMove(  )
        EnableMenu(  )
    }}
    return


""".format(story=STORY)
    region21 = "#HW newentry 21\n"
    text = _replace(text, region21, north + region21)
    text = _after_movement_guard(
        text, "Region21_Range",
        f"""\
        DisableMove(  )
        DisableMenu(  )
        CalculateExitPosition(  )
        ExitField(  )
        set VAR_GlobBool_158 = 0
        SetTriangleFlagMask( 127 )
        PreloadField( 5, {AIRSHIP_FIELD} )
        set VAR_GlobInt16_21 = {AIRSHIP_FIELD}
        CalculateScreenPosition( 250 )
        FadeFilter( 6, 24, VAR_GlobUInt8_17, 255, 255, 255 )
        Wait( 25 )
        SetWeather( 0, 0 )
        set Field_AmbientSoundState1 = 3
        set Field_AmbientSoundState2 = 3
        RunSoundCode1( 20864, 1321, 0 )
        RunSoundCode1( 20864, 1322, 0 )
        set General_FieldEntrance = {AIRSHIP_RETURN}
        Field( {AIRSHIP_FIELD} )
        return
        """,
    )
    return text.replace("\n", newline)


def burmecia_text() -> str:
    """Retorna somente os novos textos 350–358 do banco 77."""
    lines = ["#HW filetype TEXT", "", f"#HW fileid {TEXT_ID} // Burmecia"]
    for text_id, portuguese, english in DIALOGUE:
        lines.append(f"#HW text {text_id}")
        for lang in LANGUAGES:
            body = portuguese if lang == "us" else english
            lines.extend((f"#HW language {lang}", f"[STRT=229,3]{body}", ""))
    return "\n".join(lines)
