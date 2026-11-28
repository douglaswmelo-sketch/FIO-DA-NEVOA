"""Movimento guiado de Vivi sobre a arte da passarela do campo 255."""


IDA_TAG = 25
DESEMBARQUE_TAG = 26
MARGEM_DE_PARTIDA = (-648, -193, -1280)
TABLADO_ESQUERDO = (-834, -328, -1332)
TABLADO_DIREITO = (-420, -339, -1384)
MARGEM_DE_CHEGADA = (-600, -193, -1370)

# Em WalkXZY, a altura usa o sinal do BGI, invertido em relação ao eixo Y
# da Unity. Os pontos do tablado estão à frente da camada 27 em projeção.
SUBIDA = ((-758, -238, -1299), (-823, -276, -1311), TABLADO_ESQUERDO)
DESCIDA = ((-416, -291, -1364), (-471, -249, -1337), MARGEM_DE_CHEGADA)


def andar(opcode: str, destino: tuple[int, ...], limite: int = 60) -> tuple[str, ...]:
    # AMODE grava também o contador usado por Walk. Um limite finito
    # permite terminar o evento mesmo se o movimento for bloqueado.
    xzy = ", ".join(map(str, destino))
    return ("InitWalk(  )", f"SetAnimationFlags( 0, {limite} )", f"{opcode}( {xzy} )")


def funcao(tag: int, comandos: tuple[str, ...]) -> str:
    linhas = [f"#HW newfunction {tag}", f"Function Vivi_{tag}"]
    linhas.extend("    " + cmd for cmd in comandos)
    linhas.extend(("    return", "", "", ""))
    return "\n".join(linhas)


def rotinas() -> str:
    x, _, z = MARGEM_DE_PARTIDA
    destino = ", ".join(map(str, MARGEM_DE_CHEGADA))
    ida = (
        "SetWalkSpeed( 10 )",
        *andar("Walk", (x, z)),
        "SetPathing( 0 )",
        "DisableShadow(  )",
        *(cmd for ponto in SUBIDA for cmd in andar("WalkXZY", ponto)),
        "TurnInstant( 192 )",
        *andar("WalkXZY", TABLADO_DIREITO, limite=96),
        "Wait( 6 )",
    )
    desembarque = (
        *(cmd for ponto in DESCIDA for cmd in andar("WalkXZY", ponto)),
        f"MoveInstantXZY( {destino} )",
        "SetPathing( 1 )",
        "SetWalkSpeed( 30 )",
        "EnableShadow(  )",
        "Wait( 1 )",
    )
    return funcao(IDA_TAG, ida) + funcao(DESEMBARQUE_TAG, desembarque)
