"""Preserva a apresentação de Cid e a continuidade das revisitas a Dali."""

import re


SHIP_FIELD = 2850
HEART_FIELD = 401
CAPSULES_FIELD = 402
SHIP_BRIEFED = "VARL_GenBool_13107"
FREYA_GREETED = "VARL_GenBool_13036"
GARDEN_SCENE = "VARL_GenBool_13092"


def _once(source: str, old: str, new: str) -> str:
    if source.count(old) != 1:
        raise ValueError(f"Trecho inesperado em {old.splitlines()[0]!r}.")
    return source.replace(old, new, 1)


def _field(source: str, field: int) -> str:
    source = source.lstrip("\ufeff").replace("\r\n", "\n")
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(field)]:
        raise ValueError(f"Esperado somente o campo {field}.")
    return source


def patch_bridge(source: str) -> str:
    source = _field(source, SHIP_FIELD)
    if SHIP_BRIEFED in source:
        raise ValueError("A flag da primeira conversa com Cid já está em uso.")
    load = (
        "            if ( General_LoadedGame == 1 ) {\n"
        "                set General_FieldEntrance = 694\n"
        "            }\n"
    )
    # Saves anteriores à flag nova mantêm a ponte livre após a chegada em Burmecia.
    resume = (
        "            if ( General_LoadedGame == 1 ) {\n"
        f"                if ( ( {SHIP_BRIEFED} == 0 ) && ( {FREYA_GREETED} == 0 ) ) {{\n"
        "                    set General_FieldEntrance = 693\n"
        "                } else {\n"
        "                    set General_FieldEntrance = 694\n"
        "                }\n"
        "            }\n"
    )
    source = _once(source, load, resume)
    start = "            if ( General_FieldEntrance == 693 ) {\n                WindowSync( 0, 16, 280 )\n"
    guard = (
        f"            if ( ( General_FieldEntrance == 693 ) && ( {SHIP_BRIEFED} == 0 ) ) {{\n"
        "                WindowSync( 0, 16, 280 )\n"
    )
    source = _once(source, start, guard)
    end = "                WindowSync( 0, 16, 291 )\n            }\n"
    return _once(source, end, f"                WindowSync( 0, 16, 291 )\n                set {SHIP_BRIEFED} = 1\n            }}\n")


def patch_capsules(source: str) -> str:
    source = _field(source, CAPSULES_FIELD)
    actor = "            InitObject( 13, 0 ) // aluno\n"
    old = "        if ( VARL_GenBool_13066 != 0 ) {\n" + actor
    new = f"        if ( ( VARL_GenBool_13066 != 0 ) && ( {GARDEN_SCENE} == 0 ) ) {{\n" + actor
    return _once(source, old, new)


def patch_heart(source: str) -> str:
    source = _field(source, HEART_FIELD)
    # Até o jardim, Unidade Zero e os alunos esperam pela escolta em Dali.
    unit = "        InitObject( 3, 0 ) // Unidade Zero\n"
    source = _once(source, unit, f"        if ( {GARDEN_SCENE} == 0 ) {{\n    {unit}        }}\n")
    children = "            InitObject( 6, 0 ) // Aluno\n            InitObject( 9, 0 ) // Outro aluno\n"
    old = "        if ( VARL_GenBool_13077 != 0 ) {\n" + children
    new = f"        if ( ( VARL_GenBool_13077 != 0 ) && ( {GARDEN_SCENE} == 0 ) ) {{\n" + children
    source = _once(source, old, new)
    evacuation = "            WindowSync( 0, 16, 674 )\n"
    after_departure = (
        f"            if ( {GARDEN_SCENE} != 0 ) {{\n"
        "                WindowSync( 0, 16, 677 )\n"
        "            } else {\n"
        f"    {evacuation}"
        "            }\n"
    )
    return _once(source, evacuation, after_departure)


FIELD_PATCHES = {
    SHIP_FIELD: patch_bridge,
    HEART_FIELD: patch_heart,
    CAPSULES_FIELD: patch_capsules,
}
