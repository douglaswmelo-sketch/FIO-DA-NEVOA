"""Reabre as lojas de campanha da Vila após a conversa do epílogo."""

import re
from collections.abc import Mapping
from textwrap import indent


FIELD_IDS = frozenset((1450, 1451, 1455, 1460))
POST_EPILOGUE = "( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13093 != 0 )"
AFTER_DIALOGUE = "VARL_GenBool_13093 != 0"
MOVEMENT_CHECK = "    ifnot ( IsMovementEnabled ) {\n        return\n    }\n"
POND_ROUTE = (
    "( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13092 != 0 ) && "
    "( ( General_FieldEntrance == 742 ) || ( General_FieldEntrance == 722 ) || "
    "( General_FieldEntrance == 10000 ) || ( General_LoadedGame == 1 ) )"
)
POND_STORE_RETURN = "( ( General_FieldEntrance == 10 ) || ( General_FieldEntrance == 11 ) )"


def _replace_once(source: str, old: str, new: str) -> str:
    if source.count(old) != 1:
        raise ValueError(f"Esperada uma ocorrência de {old.strip()[:120]}")
    return source.replace(old, new, 1)


def _in_function(source: str, name: str, old: str, new: str) -> str:
    found = list(re.finditer(rf"(?ms)^Function {re.escape(name)}\n.*?(?=^#HW |\Z)", source))
    if len(found) != 1:
        raise ValueError(f"Esperada uma função {name}")
    block = found[0]
    return source[:block.start()] + _replace_once(block[0], old, new) + source[block.end():]


def _branch(condition: str, body: str, depth: int = 1) -> str:
    block = f"if ( {condition} ) {{\n" + indent(body, "    ") + "}\n"
    return indent(block, "    " * depth)


def _inside(init: str, stage: str, *regions: int) -> str:
    load = "".join(f"InitRegion( {uid}, 0 )\n" for uid in regions)
    return init + _branch(stage, load, 2)


def _transfer(field: int, entrance: int, *, directional: bool) -> str:
    # These are the native doors. Keep the native facing test for rooms with a second side.
    body = f"""\
set VAR_GlobBool_162 = 1
set VAR_GlobBool_163 = 1
ExitField(  )
DisableMove(  )
DisableMenu(  )
set VAR_GlobBool_158 = 0
SetTriangleFlagMask( 127 )
PreloadField( 5, {field} )
set VAR_GlobInt16_21 = {field}
CalculateScreenPosition( 250 )
FadeFilter( 6, 24, 255, 255, 255, 255 )
Wait( 25 )
set General_FieldEntrance = {entrance}
Field( {field} )
"""
    if directional:
        facing = "( VAR_GlobInt16_6 < 48 ) || ( VAR_GlobInt16_6 > 208 )"
        body = ("set VAR_GlobInt16_6 = ( ( GetEntryAngle(250) - "
                "AngleOfVector(( GetFieldExitX - GetEntryPosX(250) ), "
                "( GetFieldExitY - GetEntryPosY(250) )) ) & 255 )\n" + _branch(facing, body, 0))
    return "CalculateExitPosition(  )\n" + body + "return\n"


def _door(source: str, region: int, field: int, entrance: int, *, directional: bool = True) -> str:
    transfer = _branch(POST_EPILOGUE, _transfer(field, entrance, directional=directional))
    return _in_function(source, f"Region{region}_Range", MOVEMENT_CHECK, MOVEMENT_CHECK + transfer)


def _shop_return(source: str, door: int, point: tuple[int, int, int, int]) -> str:
    x, y, z, angle = point
    condition = f"{POST_EPILOGUE} && ( General_FieldEntrance == {door} )"
    body = f"""\
SetModel( 8, 61 )
CreateObject( {x}, {z} )
MoveInstantXZY( {x}, {y}, {z} )
TurnInstant( {angle} )
SetStandAnimation( 148 )
SetWalkAnimation( 571 )
SetRunAnimation( 419 )
SetLeftAnimation( 917 )
SetRightAnimation( 918 )
SetObjectLogicalSize( 20, 24, 37 )
SetObjectFlags( 7 )
SetPathing( 1 )
SetInactiveAnimation( 912 )
DefinePlayerCharacter(  )
return
"""
    head = "Function Zidane_Init\n"
    return _in_function(source, "Zidane_Init", head, head + _branch(condition, body))


def _entrance(source: str) -> str:
    gate = "        InitRegion( 6, 0 )\n        InitRegion( 7, 0 )\n"
    source = _in_function(source, "Main_Init", gate, _inside(gate, AFTER_DIALOGUE, 8, 10))
    music = "        if ( VARL_GenBool_13062 == 0 ) {\n            RunSoundCode( 0, 82 )\n"
    source = _in_function(source, "Main_Init", music, music.replace(
        "VARL_GenBool_13062 == 0", f"( VARL_GenBool_13062 == 0 ) || ( {AFTER_DIALOGUE} )",
    ))
    source = _door(source, 8, 1456, 5)
    source = _door(source, 10, 1460, 5, directional=False)
    source = _shop_return(source, 9, (-1636, -28, -3525, 226))
    return _shop_return(source, 10, (586, 26, -2267, 38))


def _pond(source: str) -> str:
    if source.count(POND_ROUTE) != 17:
        raise ValueError("O campo 1451 deve conter o epílogo ativo do Ato 3")
    expanded = POND_ROUTE[:-2] + f" || ( ( {AFTER_DIALOGUE} ) && {POND_STORE_RETURN} ) )"
    source = source.replace(POND_ROUTE, expanded)
    gate = "        InitObject( 14, 0 )\n        InitRegion( 6, 0 )\n"
    source = _in_function(source, "Main_Init", gate, _inside(gate, AFTER_DIALOGUE, 8, 9))
    ending = "        set VARL_GenBool_13093 = 1\n"
    after_ending = ending + "        InitRegion( 8, 0 )\n        InitRegion( 9, 0 )\n"
    source = _in_function(source, "Code2_SpeakBTN", ending, after_ending)
    source = _door(source, 8, 1460, 6)
    source = _door(source, 9, 1455, 6)
    source = _shop_return(source, 10, (-600, 9, -1080, 71))
    return _shop_return(source, 11, (-722, 0, -88, 0))


def _keep_old_side_route_before_epilogue(source: str, region: int, *, depth: int) -> str:
    # The reopened services have two ancillary entrances to unreviewed stock scenes.
    # Keep the roof and inn out of the epilogue while retaining the pre-attack routes.
    cue = f"{'    ' * depth}InitRegion( {region}, 0 ) // Region{region}\n"
    return _in_function(source, "Main_Init", cue, _branch(f"!( {POST_EPILOGUE} )", cue.lstrip(), depth))


def patch_village_shops(active_fields: Mapping[int, str]) -> dict[int, str]:
    """Patch four active exports, preserving the existing merchant service IDs."""
    handlers = {
        1450: _entrance,
        1451: _pond,
        1455: lambda source: _keep_old_side_route_before_epilogue(source, 9, depth=2),
        1460: lambda source: _keep_old_side_route_before_epilogue(source, 7, depth=2),
    }
    fields = {}
    for field, patch in handlers.items():
        source = active_fields[field].lstrip("\ufeff").replace("\r\n", "\n")
        if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(field)]:
            raise ValueError(f"Esperado apenas o export ativo do campo {field}")
        fields[field] = patch(source)
    return fields
