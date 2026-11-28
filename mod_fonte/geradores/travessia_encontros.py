"""Encontros exclusivos da travessia solo de Vivi pelo mapa-múndi 9000."""

import re
from textwrap import indent


_MARCADOR = "// O Fio da Nevoa: encontros da Travessia de Vivi"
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

    primeiro_op = _formacao(primeiro)
    segundo_op = _formacao(segundo)
    # GetEntryPosY representa o outro eixo horizontal no mapa-múndi. A vila
    # abre em X=245484, Y=-101084; Conde Petie fica por volta de X=232077, Y=-90139.
    # Os bits ficam marcados ao iniciar o combate. Fugir não reapresenta o mesmo encontro.
    cena = f"""            if ( {_SOLO} ) {{
                if ( IsMovementEnabled && ( GetEntryPosX(255) >= 226000L ) && ( GetEntryPosX(255) <= 242000L ) && ( GetEntryPosY(255) >= ( 0 - 132000L ) ) && ( GetEntryPosY(255) <= ( 0 - 61500L ) ) ) {{
                    if ( !VARL_GenBool_12850 ) {{
                        set VARL_GenBool_12850 = 1
                        {primeiro_op}
                    }} else {{
                        if ( ( GetEntryPosX(255) <= 235000L ) && ( !VARL_GenBool_12851 ) ) {{
                            set VARL_GenBool_12851 = 1
                            {segundo_op}
                        }}
                    }}
                }}
            }} else {{
"""
    # Esta função preserva os encontros com ratos para os outros trechos do jogo.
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
