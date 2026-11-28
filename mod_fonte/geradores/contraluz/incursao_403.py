"""Reserva a passagem da incursão de Dali na Área de Produção."""

import re

from campo_405 import MARCADOR_INCURSAO, MARCADOR_PREVIA


FIELD_ID = 403
INCURSION_CONDITION = f"( General_ScenarioCounter >= 12060 ) && ( {MARCADOR_INCURSAO} != 0 )"

_DOOR_GUARD = (
    "Function Region11_Range\n"
    "    ifnot ( IsMovementEnabled ) {\n"
    "        return\n"
    "    }\n"
)
_VANILLA_GATE = "    [us,uk,gr,fr,it,es] if ( VARL_GenBool_2090 == 0 ) {\n"
_VANILLA_TRANSFER = re.compile(
    r"(?ms)^        RunSoundCode2\( 38401, 65535, 48, 0 \)[^\n]*\n"
    r".*?^        set General_FieldEntrance = 39\n"
    r"        Field\( 405 \) // Dali/Underground\n"
)


def patch_field_403(source: str) -> str:
    """Abre a porta lateral para 405/39 apenas durante a incursão explícita."""
    newline = "\r\n" if "\r\n" in source else "\n"
    text = source.replace("\r\n", "\n")
    if re.findall(r"(?m)^#HW fileid (\d+)\b", text) != [str(FIELD_ID)]:
        raise ValueError("Informe somente o campo 403 original, Área de Produção de Dali")

    anchor = _DOOR_GUARD + _VANILLA_GATE
    if text.count(anchor) != 1:
        raise ValueError("A entrada da Região 11 de Dali está diferente do export original")
    original_door = re.findall(r"(?ms)^Function Region11_Range\n.*?(?=^#HW )", text)
    if len(original_door) != 1:
        raise ValueError("Esperava uma única função de alcance da porta de Dali")

    transfers = _VANILLA_TRANSFER.findall(original_door[0])
    if len(transfers) != 2 or transfers[0] != transfers[1]:
        raise ValueError("A transferência original para 405/39 diverge entre idiomas")

    destination = "        set General_FieldEntrance = 39\n"
    transfer = transfers[0].replace(destination, f"        set {MARCADOR_PREVIA} = 0\n" + destination)
    incursion = (
        f"    if ( {INCURSION_CONDITION} ) {{\n"
        f"{transfer}"
        "        return\n"
        "    }\n"
    )
    text = text.replace(anchor, _DOOR_GUARD + incursion + _VANILLA_GATE, 1)
    # A função de interação só tem corpo em japonês no export original.
    # O Hades exige um retorno também nas outras variantes ao reimportá-la.
    speak_end = "    [jp] return\n\n\n#HW newentry 12\n"
    if text.count(speak_end) != 1:
        raise ValueError("A função de interação da escada está diferente do export original")
    text = text.replace(speak_end, "    return\n\n\n#HW newentry 12\n", 1)
    return text.replace("\n", newline)
