"""Passagem jogável pelos depósitos subterrâneos durante a incursão de Dali."""

import re
from textwrap import dedent, indent


CONDICAO_INCURSAO = "( General_ScenarioCounter >= 12060 ) && ( VARL_GenBool_13029 == 1 )"
DEPOSITOS = {
    407: (23, -24, -4, 20, 21, 10000),
    408: (17, 32, 32, 14, 13, 37),
}


def _replace_once(source: str, anchor: str, result: str, field_id: int) -> str:
    if source.count(anchor) != 1:
        raise ValueError(f"Campo {field_id}: trecho inesperado em {anchor.splitlines()[0]!r}")
    return source.replace(anchor, result, 1)


def _incursao(body: str) -> str:
    code = indent(dedent(body).strip(), "        ")
    return f"    if ( {CONDICAO_INCURSAO} ) {{\n{code}\n    }}\n"


VIVI = """\
    SetModel( 8, 61 ) // Vivi
    CreateObject( VAR_GlobInt16_0, VAR_GlobInt16_4 )
    TurnInstant( VAR_GlobInt16_6 )
    SetStandAnimation( 148 )
    SetWalkAnimation( 571 )
    SetRunAnimation( 419 )
    SetLeftAnimation( 917 )
    SetRightAnimation( 918 )
    SetInactiveAnimation( 912 )
    SetObjectLogicalSize( 20, 30, 44 )
    SetAnimationStandSpeed( 14, 16, 18, 20 )
    SetHeadFocusMask( 65, 57 )
    SetPathing( 1 )
    DefinePlayerCharacter(  )
    set VAR_GlobBool_158 = 1
    return
"""


LIBERAR_CONTROLE = """\
    set VAR_GlobBool_156 = 0
    set VAR_GlobBool_144 = 0
    set VAR_GlobBool_159 = 1
    set VAR_GlobBool_158 = 1
    SetTriangleFlagMask( 255 )
    CalculateScreenPosition( 250 ) // Player Character
    FadeFilter( 7, 16, 255, 0, 0, 0 )
    Wait( 16 )
    EnableMove(  )
    EnableMenu(  )
    return
"""


def patch_depositos(source: str, field_id: int) -> str:
    """Abre os corredores do depósito e mantém os dois portões originais."""
    ids = re.findall(r"(?m)^#HW fileid (\d+)\b", source)
    if field_id not in DEPOSITOS or ids != [str(field_id)]:
        raise ValueError("Esperado um único bloco do depósito 407 ou 408")

    sid, control_x, control_y, entrada_frente, entrada_volta, reload_entrance = DEPOSITOS[field_id]
    newline = "\r\n" if "\r\n" in source else "\n"
    text = source.replace("\r\n", "\n")

    if reload_entrance != 10000:
        original_load = "    if ( General_LoadedGame == 1 ) {\n        set General_FieldEntrance = 10000\n    }"
        text = _replace_once(
            text,
            original_load,
            "    if ( General_LoadedGame == 1 ) {\n"
            f"        if ( {CONDICAO_INCURSAO} ) {{\n"
            f"            set General_FieldEntrance = {reload_entrance}\n"
            "        } else {\n"
            "            set General_FieldEntrance = 10000\n"
            "        }\n"
            "    }",
            field_id,
        )

    control = f"SetControlDirection( {control_x}, {control_y} )"
    init = dedent(
        f"""\
        DisableMove(  )
        DisableMenu(  )
        {control}
        SetRandomBattleFrequency( 0 )
        InitObject( {sid}, 0 ) // Vivi
        InitRegion( {entrada_frente}, 0 )
        InitRegion( {entrada_volta}, 0 )
        RunSoundCode( 0, 30 ) // The Evil Within
        while ( SyncSounds != 0 ) {{
            Wait( 1 )
        }}
        set Field_MusicVolume = 125
        RunSoundCode1( 16897, 30, Field_MusicVolume )
        set VAR_GlobBool_167 = 0
        EnablePath( 1, 0 )
        Wait( 2 )
        set Field_AmbientSoundState1 = 2
        RunSoundCode3( 53376, 1492, 0, -128, 87 )
        RunSoundCode3( 54145, 1492, 0, -128, 87 )
        """
    ) + dedent(LIBERAR_CONTROLE)
    anchor = f"    {control}\n    InitCode( 1, 0 ) // Code1\n"
    text = _replace_once(text, anchor, _incursao(init) + anchor, field_id)

    player = "    SetModel( 98, 93 ) // Zidane\n"
    text = _replace_once(text, player, _incursao(VIVI) + player, field_id)

    loop = "Function Main_Loop\n"
    text = _replace_once(text, loop, loop + _incursao("return"), field_id)

    if field_id == 408:
        reinit = "Function Main_Reinit\n"
        body = "SetRandomBattleFrequency( 0 )\nEnablePath( 1, 0 )\n" + dedent(LIBERAR_CONTROLE)
        text = _replace_once(text, reinit, reinit + _incursao(body), field_id)

    return text.replace("\n", newline)
