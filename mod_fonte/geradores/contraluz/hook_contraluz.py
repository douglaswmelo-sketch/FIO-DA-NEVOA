"""Adiciona o desvio de teste para Dali ao menu da Caverna de Gelo."""

import re
from textwrap import indent

from campo_405 import MARCADOR_PREVIA

CAVE_FIELD = 311
CAVE_RETURN = 682
DALI_ENTRANCE = 683
FOREST_FIELD = 255
FOREST_ENTRANCE = 681
PROMPT_ID = 228
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")

_PROMPT = (
    "    EnableDialogChoices( 3, 0 )\n"
    "    WindowSync( 0, 16, 228 ) // Convite para Ate a Pedra\n"
)
_TRANSFER_START = "    RunSoundCode2( 38401, 65535, 48, 0 )"
_FOREST_EXIT = (
    f"    set General_FieldEntrance = {FOREST_ENTRANCE}\n"
    f"    Field( {FOREST_FIELD} ) // Ate a Pedra\n"
)


def _replace_once(source: str, before: str, after: str) -> str:
    if source.count(before) != 1:
        raise ValueError(f"Campo 311: Âncora do menu da caverna alterada: {before!r}")
    return source.replace(before, after, 1)


def _run_to_dali(transfer: str, field: int, entrance: int) -> str:
    for before, after in (
        (f"PreloadField( 5, {FOREST_FIELD} ) // Ate a Pedra", f"PreloadField( 5, {field} ) // Dali"),
        (f"set VAR_GlobInt16_21 = {FOREST_FIELD}", f"set VAR_GlobInt16_21 = {field}"),
        (
            _FOREST_EXIT,
            f"    set {MARCADOR_PREVIA} = 1\n"
            f"    set General_FieldEntrance = {entrance}\n    Field( {field} ) // Dali\n",
        ),
    ):
        transfer = _replace_once(transfer, before, after)
    return transfer


def patch_field(
    source: str,
    *,
    dali_field: int,
    dali_entrance: int = DALI_ENTRANCE,
    prompt_id: int = PROMPT_ID,
    dali_condition: str | None = None,
) -> str:
    """Recebe o campo 311 já processado por hook_caverna.patch_field."""
    if not 0 <= dali_field <= 32767 or dali_field in (CAVE_FIELD, FOREST_FIELD):
        raise ValueError("Informe um campo distinto para o teste em Dali")
    if not 0 <= dali_entrance <= 32767 or dali_entrance in (FOREST_ENTRANCE, CAVE_RETURN):
        raise ValueError("A entrada de Dali deve diferir das entradas da floresta e de retorno")
    if dali_condition is not None and (not dali_condition.strip() or "\n" in dali_condition or "\r" in dali_condition):
        raise ValueError("A condição de acesso deve ser uma única expressão do Hades")

    newline = "\r\n" if "\r\n" in source else "\n"
    source = source.replace("\r\n", "\n")
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != [str(CAVE_FIELD)]:
        raise ValueError("Informe somente o bloco 311 já preparado para Até a Pedra")
    matches = re.findall(r"(?ms)^Function Region4_Talk\n.*?(?=^#HW )", source)
    if len(matches) != 1:
        raise ValueError("Não encontrei uma única função Region4_Talk no campo 311")
    original = matches[0]
    transfer_matches = re.findall(
        rf"(?ms)^{re.escape(_TRANSFER_START)}.*?{re.escape(_FOREST_EXIT)}(?=    return\n)",
        original,
    )
    if len(transfer_matches) != 1:
        raise ValueError("Não encontrei a transição existente da Caverna para a floresta")

    if dali_condition is None:
        availability = "    EnableDialogChoices( 7, 0 )\n"
        guard = ""
    else:
        availability = (
            f"    if ( {dali_condition} ) {{\n"
            "        EnableDialogChoices( 7, 0 )\n"
            "    } else {\n"
            "        EnableDialogChoices( 3, 0 )\n"
            "    }\n"
        )
        guard = (
            f"        ifnot ( {dali_condition} ) {{\n"
            "            EnableMove(  )\n"
            "            return\n"
            "        }\n"
        )
    update = (
        availability
        + f"    WindowSync( 0, 16, {prompt_id} ) // Destinos da Caverna de Gelo\n"
        + "    if ( GetDialogChoice == 2 ) {\n"
        + guard
        + indent(_run_to_dali(transfer_matches[0], dali_field, dali_entrance), "    ")
        + "        return\n"
        + "    }\n"
    )
    patched = _replace_once(original, _PROMPT, update)
    return _replace_once(source, original, patched).replace("\n", newline)


def text_patch(*, prompt_id: int = PROMPT_ID) -> str:
    """Gera o texto que substitui o prompt 228 no bloco 8 do Hades."""
    portuguese = (
        "Para onde vamos agora?\n"
        "[CHOO][MOVE=18,0]Ficar na caverna\n"
        "[MOVE=18,0]Ir para a floresta\n"
        "[MOVE=18,0]Prévia de Dali"
    )
    english = (
        "Where should we go now?\n"
        "[CHOO][MOVE=18,0]Stay in the cavern\n"
        "[MOVE=18,0]Go to the forest\n"
        "[MOVE=18,0]Dali preview"
    )
    lines = ["#HW filetype TEXT", "", "#HW fileid 8 // Ice Cavern", f"#HW text {prompt_id}"]
    for language in LANGUAGES:
        lines.append(f"#HW language {language}")
        lines.extend((f"[STRT=196,6][PCHC=3,0][IMME]{portuguese if language == 'us' else english}", ""))
    return "\n".join(lines)
