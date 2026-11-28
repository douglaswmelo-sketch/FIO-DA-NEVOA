"""Encontros aleatórios da travessia solo de Vivi no mapa-múndi 9000."""

import re
from textwrap import indent


_MARCADOR = "// O Fio da Nevoa: encontros aleatorios da Travessia"
_OUTROS_PERSONAGENS = (0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11)
_SOLO = (
    "( General_ScenarioCounter == 12010 ) && ( World_CurrentTransport == 0 )"
    " && IsInParty(1) && !( "
    + " || ".join(f"IsInParty({cid})" for cid in _OUTROS_PERSONAGENS)
    + " )"
)


def _formacao(encontro: tuple[int, int]) -> str:
    cena, grupo = encontro
    if not 0 < cena < 32768 or not 0 <= grupo < 4:
        raise ValueError(f"Cena ou formação de batalha inválida: {encontro}")
    return f"BattleEx( 0, {grupo}, {cena} )"


def patch_world(script: str, primeiro: tuple[int, int], segundo: tuple[int, int]) -> str:
    """Recebe a seção isolada 9000 e dois pares (ID da cena, índice do grupo)."""
    if re.findall(r"(?m)^#HW fileid (\d+)\b", script) != ["9000"]:
        raise ValueError("O balanceamento precisa da seção isolada do mapa-múndi 9000.")
    if _MARCADOR in script:
        raise ValueError("O mapa-múndi 9000 já contém o balanceamento da Travessia.")

    freq_regra = re.compile(
        r"(?m)(^Function Code9_Loop\n)"
        r"(    switch 25 \( GetWorldZone \) from 0 \{\n(?:[^\n]*\n)*?"
        r"^    SetRandomBattleFrequency\( VAR_LocUInt8_0 \)\n)"
        r"(?=^    Wait\( 1 \)\n    loop\b)"
    )

    def ajustar_frequencia(bloco: re.Match[str]) -> str:
        return (
            f"{bloco[1]}    if ( {_SOLO} ) {{ {_MARCADOR}\n"
            "        SetRandomBattleFrequency( 0 )\n"
            "    } else {\n"
            + indent(bloco[2], "    ")
            + "    }\n"
        )

    script, total = freq_regra.subn(ajustar_frequencia, script)
    if total != 1:
        raise ValueError("A regra original de frequência de batalhas mudou no mapa 9000.")

    locais = "#HW newentry PC0\n#HW locals\nallocate 9\n#HW endlocals\n\n#HW newfunction 0\nFunction World_Zidane_Init\n"
    if script.count(locais) != 1:
        raise ValueError("A estrutura de variáveis do jogador mudou no mapa 9000.")
    script = script.replace(locais, locais.replace("allocate 9", "allocate 25"), 1)

    # X/Y são os eixos horizontais no mapa-múndi. Os locais Int24 9/12 guardam
    # posição, 15/18 delta por eixo e os Int16 21/23, distância andada e alvo.
    reset = (
        "set VAR_LocInt16_21 = 0\n"
        "set VAR_LocInt16_23 = 4800 + ( GetRandom * 24 )\n"
    )
    inicio = "    TurnInstant( World_PlayerAngle )\n    return\n\n\n#HW newfunction 1\nFunction World_Zidane_Loop\n"
    if script.count(inicio) != 1:
        raise ValueError("A inicialização da posição do jogador mudou no mapa 9000.")
    inicializar = (
        "    TurnInstant( World_PlayerAngle )\n"
        f"    if ( {_SOLO} ) {{\n"
        "        set VAR_LocInt24_9 = GetEntryPosX(255)\n"
        "        set VAR_LocInt24_12 = GetEntryPosY(255)\n"
        + indent(reset, "        ")
        + "    }\n    return\n\n\n#HW newfunction 1\nFunction World_Zidane_Loop\n"
    )
    script = script.replace(inicio, inicializar, 1)

    primeiro_op = _formacao(primeiro)
    segundo_op = _formacao(segundo)
    # Um salto brusco não representa caminhada. Estar parado ou com o controle
    # bloqueado também não aproxima o jogador do próximo combate.
    cena = f"""            if ( {_SOLO} ) {{
                set VAR_LocInt24_15 = GetEntryPosX(255) - VAR_LocInt24_9
                set VAR_LocInt24_18 = GetEntryPosY(255) - VAR_LocInt24_12
                set VAR_LocInt24_9 = GetEntryPosX(255)
                set VAR_LocInt24_12 = GetEntryPosY(255)
                if ( VAR_LocInt24_15 < 0 ) {{
                    set VAR_LocInt24_15 = 0 - VAR_LocInt24_15
                }}
                if ( VAR_LocInt24_18 < 0 ) {{
                    set VAR_LocInt24_18 = 0 - VAR_LocInt24_18
                }}
                set VAR_LocInt24_15 += VAR_LocInt24_18
                if ( VAR_LocInt24_15 > 2048 ) {{
{indent(reset, '                    ')}                }} else {{
                    if ( IsMovementEnabled && ( VAR_LocInt24_15 > 0 ) ) {{
                        set VAR_LocInt16_21 += VAR_LocInt24_15
                        if ( VAR_LocInt16_21 >= VAR_LocInt16_23 ) {{
{indent(reset, '                            ')}                            if ( GetRandom < 164 ) {{
                                {primeiro_op}
                            }} else {{
                                {segundo_op}
                            }}
                        }}
                    }}
                }}
            }} else {{
"""
    rato_regra = re.compile(
        r"(?m)(^Function World_Zidane_Loop\n(?:[^\n]*\n)*?)"
        r"(^            if \( IsMouseEncounterable \) \{\n(?:[^\n]*\n)*?^            \}\n)"
        r"(?=^        \}\n        break\n)"
    )
    script, total = rato_regra.subn(
        lambda bloco: bloco[1] + cena + indent(bloco[2], "    ") + "            }\n",
        script,
    )
    if total != 1:
        raise ValueError("O controle original do personagem mudou no mapa 9000.")
    return script
