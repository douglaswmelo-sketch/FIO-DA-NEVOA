"""Entradas de prévia e de história para o Vidro de Contraluz em Dali."""

from textwrap import dedent, indent


ENTRADA_CONTRALUZ = 683
ENTRADA_INCURSAO = 39
MARCADOR_INCURSAO = "VARL_GenBool_13029"
MARCADOR_PREVIA = "VARL_GenBool_13030"
CONDICAO_PREVIA = (
    f"( General_ScenarioCounter >= 12060 ) && ( General_FieldEntrance == {ENTRADA_CONTRALUZ} )"
)
CONDICAO_INCURSAO = (
    f"( General_ScenarioCounter >= 12060 ) && ( {MARCADOR_INCURSAO} != 0 ) && "
    f"( General_FieldEntrance == {ENTRADA_INCURSAO} )"
)
CONDICAO_CONTRALUZ = f"( {CONDICAO_PREVIA} ) || ( {CONDICAO_INCURSAO} )"


def _replace(text: str, old: str, new: str, count: int = 1) -> str:
    if text.count(old) != count:
        raise ValueError(f"Trecho inesperado no campo 405: {old.splitlines()[0]}")
    return text.replace(old, new, count)


def _branch(body: str, otherwise: str | None = None) -> str:
    code = indent(dedent(body).strip(), "        ")
    branch = f"    if ( {CONDICAO_CONTRALUZ} ) {{\n{code}\n"
    if otherwise is not None:
        fallback = indent(dedent(otherwise).strip(), "        ")
        branch += f"    }} else {{\n{fallback}\n"
    return branch + "    }\n"


VIVI = """\
    SetModel( 8, 61 ) // Vivi
    CreateObject( 924, -1608 )
    TurnInstant( 145 )
    SetStandAnimation( 148 )
    SetWalkAnimation( 571 )
    SetRunAnimation( 419 )
    SetLeftAnimation( 917 )
    SetRightAnimation( 918 )
    SetInactiveAnimation( 912 )
    SetObjectLogicalSize( 20, 30, 44 )
    SetAnimationStandSpeed( 14, 16, 18, 20 )
    SetHeadFocusMask( 65, 57 )
    SetObjectFlags( 7 )
    SetPathing( 1 )
    DefinePlayerCharacter(  )
    set VAR_GlobBool_158 = 1
    return
"""

EIKO = """\
    SetModel( 443, 63 ) // Eiko
    CreateObject( 1030, -1510 )
    TurnInstant( 140 )
    SetStandAnimation( 7503 )
    SetWalkAnimation( 7518 )
    SetRunAnimation( 7506 )
    SetLeftAnimation( 7516 )
    SetRightAnimation( 7514 )
    SetObjectLogicalSize( 12, 0, 0 )
    SetAnimationStandSpeed( 14, 16, 18, 20 )
    SetHeadFocusMask( 65, 5 )
    SetObjectFlags( 7 )
    SetPathing( 1 )
    return
"""

GLIN = """\
    SetModel( 662, 61 ) // Glin
    CreateObject( 720, -1630 )
    TurnInstant( 154 )
    SetStandAnimation( 148 )
    SetWalkAnimation( 571 )
    SetRunAnimation( 419 )
    SetLeftAnimation( 917 )
    SetRightAnimation( 918 )
    SetObjectLogicalSize( 12, 0, 0 )
    SetAnimationStandSpeed( 14, 16, 18, 20 )
    SetHeadFocusMask( 65, 57 )
    SetObjectFlags( 7 )
    SetPathing( 1 )
    return
"""


def patch_field_405(source: str) -> str:
    """Mantém a sala original fora das duas visitas do Fio da Névoa."""
    if "#HW fileid 405 // Dali/Underground" not in source:
        raise ValueError("O script deve ser o do campo 405, subterrâneo de Dali")
    newline = "\r\n" if "\r\n" in source else "\n"
    text = source.replace("\r\n", "\n")

    text = _replace(
        text,
        "    if ( General_LoadedGame == 1 ) {\n        set General_FieldEntrance = 10000\n    }\n",
        "    if ( General_LoadedGame == 1 ) {\n"
        f"        if ( ( General_ScenarioCounter >= 12060 ) && ( {MARCADOR_PREVIA} != 0 ) ) {{\n"
        f"            set General_FieldEntrance = {ENTRADA_CONTRALUZ}\n"
        "        } else {\n"
        f"            if ( ( General_ScenarioCounter >= 12060 ) && ( {MARCADOR_INCURSAO} != 0 ) ) {{\n"
        f"                set General_FieldEntrance = {ENTRADA_INCURSAO}\n"
        "            } else {\n"
        "                set General_FieldEntrance = 10000\n"
        "            }\n"
        "        }\n"
        "    }\n",
    )

    old_objects = """\
    SetRandomBattleFrequency( 255 )
    SetRandomBattles( 1, 139, 139, 139, 139 )
    InitObject( 7, 0 ) // Zidane
    InitObject( 4, 0 ) // ChestA
    InitObject( 5, 0 ) // ChestA
    InitObject( 6, 0 ) // ChestA
"""
    new_objects = _branch(
        f"""\
        if ( {CONDICAO_PREVIA} ) {{
            SetRandomBattleFrequency( 0 )
        }} else {{
            SetRandomBattleFrequency( 255 )
            SetRandomBattles( 1, 139, 139, 139, 139 )
        }}
        set VAR_GlobBool_156 = 0
        set VAR_GlobBool_144 = 0
        set VAR_GlobBool_155 = 0
        InitObject( 7, 0 ) // Vivi
        InitObject( 8, 0 ) // Eiko
        InitObject( 9, 0 ) // Glin
        """,
        old_objects,
    )
    text = _replace(text, old_objects, new_objects)

    for name, body in (("Zidane_Init", VIVI), ("Vivi_Init", EIKO), ("Dagger_Init", GLIN)):
        anchor = f"Function {name}\n"
        text = _replace(text, anchor, anchor + _branch(body))

    old_reinit = """\
    RunScriptAsync( 0, 250, 11 ) // Player Character
    if ( VAR_GlobBool_155 == 1 ) {
        ATE( 1 )
    }
"""
    text = _replace(
        text, old_reinit,
        _branch(f"if ( {CONDICAO_PREVIA} ) {{\n    SetRandomBattleFrequency( 0 )\n}}", old_reinit),
    )

    camera_anchor = "    set VAR_GlobBool_159 = 1\n    if ( VAR_GlobBool_158 == 1 ) {\n"
    camera = _branch("MoveCamera( 240, 160, 1, 8 )\nWait( 1 )")
    text = _replace(text, camera_anchor, camera + camera_anchor, count=2)

    return text.replace("\n", newline)
