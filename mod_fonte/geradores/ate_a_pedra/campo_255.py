"""Entradas e atores para a visita à margem do rio no campo 255."""

from textwrap import dedent, indent


ENTRADA_MARGEM = 681
ENTRADA_RETORNO_CAVERNA = 682
CONDICAO_MARGEM = (
    f"( General_ScenarioCounter >= 12060 ) && ( General_FieldEntrance == {ENTRADA_MARGEM} )"
)


def _replace_once(text: str, anchor: str, replacement: str) -> str:
    if text.count(anchor) != 1:
        raise ValueError(f"Trecho inesperado no campo 255: {anchor.splitlines()[0]}")
    return text.replace(anchor, replacement, 1)


def _routine(name: str, tag: int, body: str) -> str:
    code = indent(dedent(body).strip(), "    ")
    return f"#HW newfunction {tag}\nFunction {name}\n{code}\n    return\n"


def _actor_init(model: str, position: str, animations: str, settings: str) -> str:
    return "\n".join(
        (
            f"SetModel( {model} )",
            f"CreateObject( {position} )",
            "TurnInstant( 128 )",
            dedent(animations).strip(),
            dedent(settings).strip(),
            "SetAnimationStandSpeed( 14, 16, 18, 20 )",
            "SetPathing( 1 )",
            # Os acompanhantes da cena não bloqueiam o corredor de Vivi.
            "SetObjectFlags( 7 )",
        )
    )


VIVI_ANIMATIONS = """\
    SetStandAnimation( 148 )
    SetWalkAnimation( 571 )
    SetRunAnimation( 419 )
    SetLeftAnimation( 917 )
    SetRightAnimation( 918 )
    SetInactiveAnimation( 912 )
    """

VIVI_INIT = _actor_init(
    "8, 61",
    "-608, -1721",
    VIVI_ANIMATIONS,
    """\
    SetObjectLogicalSize( 20, 30, 44 )
    SetHeadFocusMask( 65, 57 )
    """,
)

GLIN_INIT = _actor_init(
    "662, 61",
    "-648, -1570",
    VIVI_ANIMATIONS,
    """\
    SetObjectLogicalSize( 12, 0, 0 )
    SetHeadFocusMask( 65, 57 )
    SetWalkSpeed( 8 )
    """,
)

EIKO_INIT = _actor_init(
    "443, 63",
    "-562, -1515",
    """\
    SetStandAnimation( 7503 )
    SetWalkAnimation( 7518 )
    SetRunAnimation( 7506 )
    SetLeftAnimation( 7516 )
    SetRightAnimation( 7514 )
    """,
    """\
    SetObjectLogicalSize( 20, 0, 0 )
    SetHeadFocusMask( 65, 5 )
    """,
)

QUINA_INIT = _actor_init(
    "273, 92",
    "-694, -1504",
    """\
    SetStandAnimation( 3228 )
    SetWalkAnimation( 3237 )
    SetRunAnimation( 3230 )
    SetLeftAnimation( 3235 )
    SetRightAnimation( 3227 )
    """,
    """\
    SetObjectLogicalSize( 40, 0, 0 )
    SetHeadFocusMask( 65, 45 )
    """,
)


def _walk_routine(name: str, tag: int, x: int, z: int) -> str:
    return _routine(name, tag, f"InitWalk(  )\nWalk( {x}, {z} )\nTurnInstant( 128 )")


def patch_field_255(text: str) -> str:
    """Prepara a entrada 681 para a lógica de missão aplicada pelo chamador."""
    if "#HW fileid 255 // Evil Forest/Riverbank" not in text:
        raise ValueError("O script deve ser o do campo 255, margem da Floresta Maligna")
    newline = "\r\n" if "\r\n" in text else "\n"
    text = text.replace("\r\n", "\n")

    text = _replace_once(
        text,
        "    if ( General_LoadedGame == 1 ) {\n        set General_FieldEntrance = 10000\n    }",
        "    if ( General_LoadedGame == 1 ) {\n"
        "        if ( General_ScenarioCounter >= 12060 ) {\n"
        f"            set General_FieldEntrance = {ENTRADA_MARGEM}\n"
        "        } else {\n"
        "            set General_FieldEntrance = 10000\n"
        "        }\n"
        "    }",
    )
    text = _replace_once(
        text,
        "    InitObject( 8, 0 ) // Zidane\n"
        "    InitRegion( 6, 0 ) // Region6\n"
        "    InitRegion( 7, 0 ) // Region7\n"
        "    if ( VAR_GenUInt16_236 ) {",
        "    InitObject( 8, 0 )\n"
        f"    if ( {CONDICAO_MARGEM} ) {{\n"
        "        SetRandomBattleFrequency( 0 )\n"
        "        InitObject( 10, 0 ) // Glin\n"
        "        InitObject( 11, 0 ) // Eiko\n"
        "        InitObject( 12, 0 ) // Quina\n"
        "    }\n"
        "    InitRegion( 6, 0 ) // Region6\n"
        "    InitRegion( 7, 0 ) // Region7\n"
        "    if ( VAR_GenUInt16_236 && ( ( General_ScenarioCounter < 12060 ) || "
        f"( General_FieldEntrance != {ENTRADA_MARGEM} ) ) ) {{",
    )

    vivi_branch = f"    if ( {CONDICAO_MARGEM} ) {{\n"
    vivi_branch += indent(VIVI_INIT, "        ") + "\n"
    vivi_branch += """\
        DefinePlayerCharacter(  )
        set VAR_GlobBool_158 = 1
        return
    }
"""
    text = _replace_once(text, "Function Zidane_Init\n", "Function Zidane_Init\n" + vivi_branch)
    text = _replace_once(
        text,
        "Function Zidane_Loop\n    RunModelCode( 4, 1, -275, 0 ) // Slice\n    DisableShadow(  )",
        "Function Zidane_Loop\n"
        f"    ifnot ( {CONDICAO_MARGEM} ) {{\n"
        "        RunModelCode( 4, 1, -275, 0 ) // Slice\n"
        "        DisableShadow(  )\n"
        "    }",
    )

    # PC é o marcador de um ator no export de Hades. A ordem da tabela dá o SID.
    # A posição 9 é reservada para que os três atores tenham SIDs 10, 11 e 12.
    extra_entries = (
        _walk_routine("Vivi_21", 21, -625, -1310),
        _walk_routine("Vivi_22", 22, -608, -1721),
        "#HW newentry PC1\n#HW newfunction 0\nFunction Reserva_Init\n    return\n",
        "#HW newentry PC2\n" + _routine("Glin_Init", 0, GLIN_INIT),
        _walk_routine("Glin_21", 21, -678, -1190),
        _walk_routine("Glin_22", 22, -648, -1570),
        "#HW newentry PC3\n" + _routine("Eiko_Init", 0, EIKO_INIT),
        "#HW newentry PC4\n" + _routine("Quina_Init", 0, QUINA_INIT),
    )
    return (text.rstrip() + "\n\n\n" + "\n\n".join(extra_entries)).replace("\n", newline)


def return_to_311(entrance: int = ENTRADA_RETORNO_CAVERNA) -> str:
    """Código de saída a inserir na ação de retorno, com uma entrada dedicada no 311."""
    return dedent(
        f"""\
        DisableMove(  )
        DisableMenu(  )
        set VAR_GlobBool_158 = 0
        set VAR_GlobBool_162 = 0
        set VAR_GlobBool_163 = 0
        CalculateExitPosition(  )
        ExitField(  )
        SetTriangleFlagMask( 127 )
        PreloadField( 5, 311 ) // Ice Cavern/Exit
        set VAR_GlobInt16_21 = 311
        CalculateScreenPosition( 250 ) // Player Character
        FadeFilter( 6, 24, 255, 0, 0, 0 )
        Wait( 25 )
        set Field_AmbientSoundState1 = 3
        set Field_AmbientSoundState2 = 3
        RunSoundCode1( 20864, 655, 0 )
        RunSoundCode1( 20864, 651, 0 )
        set General_FieldEntrance = {entrance}
        Field( 311 ) // Ice Cavern/Exit
        return
        """
    ).strip()
