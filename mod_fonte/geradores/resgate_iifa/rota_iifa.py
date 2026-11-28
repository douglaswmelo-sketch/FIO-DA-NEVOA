"""Liga a trilha de Iifa ao ponto de resgate e mantém a volta à nave."""

import re
from textwrap import indent


OUTER_SEAL, FIRST_ROOTS, BRIDGE_ROOTS, RESCUE_ROOTS = 1650, 1651, 1653, 1652
RETURN_TO_FIRST_ROOTS = 707
RECOVERED = "VARL_GenBool_13045"
CAMPAIGN = "( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13034 != 0 ) && ( VARL_GenBool_13043 != 0 )"
COLLAPSED = "VARL_GenBool_13044"
MODE = f"{CAMPAIGN} && ( ( {COLLAPSED} != 0 ) || ( {RECOVERED} != 0 ) )"
OLD_MODE = f"{CAMPAIGN} && ( {COLLAPSED} != 0 ) && ( {RECOVERED} == 0 )"


def _once(source: str, anchor: str, replacement: str) -> str:
    if source.count(anchor) != 1:
        raise ValueError(f"Iifa: trecho inesperado em {anchor.splitlines()[0]!r}")
    return source.replace(anchor, replacement, 1)


def _function(source: str, name: str) -> re.Match:
    matches = list(re.finditer(rf"(?ms)^Function {name}\n.*?(?=^#HW |\Z)", source))
    if len(matches) != 1:
        raise ValueError(f"Iifa: função ausente ou repetida {name}")
    return matches[0]


def _guard(body: str) -> str:
    return f"    if ( {MODE} ) {{\n{indent(body.strip(), '        ')}\n    }}\n"


def _insert(source: str, name: str, body: str) -> str:
    cue = f"Function {name}\n"
    return _once(source, cue, cue + _guard(body))


def _existing_guard(source: str, name: str, body: str) -> str:
    f = _function(source, name)
    cue = re.escape(f"    if ( {MODE} ) {{\n")
    inside = re.search(rf"(?ms)^{cue}.*?^    }}\n", f[0])
    if not inside:
        raise ValueError(f"Iifa: ramo instalado ausente em {name}")
    return source[:f.start() + inside.start()] + _guard(body) + source[f.start() + inside.end():]


def _create_at(x: int, z: int, direction: int) -> str:
    return f"CreateObject( {x}, {z} )\nTurnInstant( {direction} )"


def _position(field: int) -> str:
    entrances = {
        OUTER_SEAL: (5, (2809, -3209, 223), (5064, -5101, 88)),
        FIRST_ROOTS: (RETURN_TO_FIRST_ROOTS, (2680, 3450, 32), (2807, 1140, 160)),
        BRIDGE_ROOTS: (12, (-4285, 1850, 204), (6776, 3334, 64)),
    }
    entrance, returned, initial = entrances[field]
    return (
        f"if ( General_FieldEntrance == {entrance} ) {{\n"
        + indent(_create_at(*returned), "    ") + "\n} else {\n"
        + indent(_create_at(*initial), "    ") + "\n}"
    )


def _model(field: int, actor: tuple[int, int, int, int, int, int, int]) -> str:
    model, size, stand, walk, run, left, right = actor
    return f"""\
SetModel( {model}, {size} )
{_position(field)}
SetStandAnimation( {stand} )
SetWalkAnimation( {walk} )
SetRunAnimation( {run} )
SetLeftAnimation( {left} )
SetRightAnimation( {right} )
"""


def _player(field: int) -> str:
    quina = _model(field, (273, 92, 3228, 3237, 3230, 3235, 3227))
    vivi = _model(field, (8, 61, 148, 571, 419, 917, 918)) + "SetInactiveAnimation( 912 )\n"
    return (
        f"if ( {RECOVERED} == 0 ) {{\n" + indent(quina, "    ")
        + "} else {\n" + indent(vivi, "    ") + "}\n"
        + "SetObjectLogicalSize( 20, 30, 44 )\nSetAnimationStandSpeed( 14, 16, 18, 20 )\n"
        "SetObjectFlags( 7 )\nSetPathing( 1 )\nDefinePlayerCharacter(  )\n"
        "set VAR_GlobBool_158 = 1\nreturn\n"
    )


def _travel(field: int, entrance: int) -> str:
    return f"""\
set VAR_GlobBool_162 = 1
set VAR_GlobBool_163 = 1
CalculateExitPosition(  )
ExitField(  )
set VAR_GlobBool_158 = 0
DisableMove(  )
DisableMenu(  )
SetTriangleFlagMask( 127 )
PreloadField( 5, {field} )
set VAR_GlobInt16_21 = {field}
CalculateScreenPosition( 250 )
FadeFilter( 6, 24, 255, 255, 255, 255 )
Wait( 25 )
set General_FieldEntrance = {entrance}
Field( {field} )
return
"""


def _past_movement_check(source: str, name: str, body: str) -> str:
    cue = f"Function {name}\n    ifnot ( IsMovementEnabled ) {{\n        return\n    }}\n"
    return _once(source, cue, cue + _guard(body))


def _bridge(source: str) -> str:
    init = _function(source, "Main_Init")
    old_battle = re.search(
        r"(?ms)^    if \( General_ScenarioCounter < 6790 \) \{\n.*?^    \}\n(?=    InitObject\( 5, 0 \))",
        init[0],
    )
    if not old_battle:
        raise ValueError("Iifa: configuração original dos encontros do campo 1653 mudou")
    # Conservar as duas tabelas originais a quem não estiver nesta rota.
    original = old_battle[0].rstrip()
    replacement = (f"    if ( {MODE} ) {{\n        SetRandomBattleFrequency( 0 )\n    }} else {{\n"
                   + indent(original, "    ") + "\n    }\n")
    source = source[:init.start() + old_battle.start()] + replacement + source[init.start() + old_battle.end():]
    source = _insert(source, "Zidane_Init", _player(BRIDGE_ROOTS))
    source = _insert(source, "Main_Reinit", """\
SetRandomBattleFrequency( 0 )
SetTriangleFlagMask( 255 )
set VAR_GlobBool_158 = 1
set VAR_GlobBool_159 = 1
CalculateScreenPosition( 250 )
FadeFilter( 7, 16, 255, 0, 0, 0 )
EnableMove(  )
EnableMenu(  )
return
""")
    source = _past_movement_check(source, "Region3_Range", _travel(FIRST_ROOTS, RETURN_TO_FIRST_ROOTS))
    return _past_movement_check(source, "Region4_Range", _travel(RESCUE_ROOTS, 13))


def patch_rota(source: str, field_id: int) -> str:
    """Aplica o novo trecho ao campo stock 1653 ou aos campos 1650/1651 montados no Ato 2."""
    if field_id not in (OUTER_SEAL, FIRST_ROOTS, BRIDGE_ROOTS):
        raise ValueError("Campo da rota deve ser 1650, 1651 ou 1653")
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(field_id)]:
        raise ValueError(f"Use somente o bloco correspondente ao campo {field_id}")
    newline = "\r\n" if "\r\n" in source else "\n"
    text = source.replace("\r\n", "\n")
    if field_id == BRIDGE_ROOTS:
        return _bridge(text).replace("\n", newline)

    if OLD_MODE not in text:
        raise ValueError("Iifa: o campo precisa da etapa anterior de Conde Petie a Iifa")
    text = text.replace(OLD_MODE, MODE)
    text = _existing_guard(text, "Zidane_Init", _player(field_id))
    if field_id == FIRST_ROOTS:
        text = _existing_guard(text, "Region8_Range", _travel(BRIDGE_ROOTS, 5))
        old_hint = _function(text, "Region8_SpeakBTN")
        text = text[:old_hint.start()] + "Function Region8_SpeakBTN\n    return\n\n\n" + text[old_hint.end():]
    return text.replace("\n", newline)
