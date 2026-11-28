"""Prepara a ligação opcional entre a saída da caverna e a margem do rio."""

import argparse
import re
from pathlib import Path


CAVE_FIELD = 311
CAVE_RETURN = 682
MISSION_FIELD = 255
MISSION_ENTRANCE = 681
PROMPT_ID = 228
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")


def read_section(path: Path, file_id: int) -> str:
    source = path.read_text(encoding="utf-8-sig")
    pattern = rf"^#HW fileid {file_id}\b[^\n]*\n.*?(?=^#HW fileid |\Z)"
    matches = re.findall(pattern, source, flags=re.MULTILINE | re.DOTALL)
    if len(matches) != 1:
        raise ValueError(f"{path}: esperado um único bloco #HW fileid {file_id}")
    return matches[0].rstrip() + "\n"


def replace_once(source: str, anchor: str, replacement: str) -> str:
    if source.count(anchor) != 1:
        raise ValueError(f"Campo 311: ponto de inserção alterado: {anchor.strip()!r}")
    return source.replace(anchor, replacement, 1)


def patch_field(source: str) -> str:
    if not re.match(r"#HW fileid 311\b", source):
        raise ValueError("O gancho precisa receber o bloco 311 do Ato 1.")
    if "Function Region4_Talk\n" in source:
        raise ValueError("Campo 311: a função de ação da saída já existe.")

    # Usa a mesma transição com fade, controle e áudio da passagem 311 → 310.
    transition = re.search(
        r"(?ms)^Function Region3_Range\n.*?"
        r"(^    RunSoundCode2\( 38401, 65535, 48, 0 \)[^\n]*\n.*?)"
        r"(?=^    return\n\n)",
        source,
    )
    if not transition:
        raise ValueError("Campo 311: transição original da Região 3 ausente.")
    transfer = transition.group(1)
    transfer = replace_once(
        transfer,
        "PreloadField( 5, 310 ) // Ice Cavern/Waterfall",
        f"PreloadField( 5, {MISSION_FIELD} ) // Ate a Pedra",
    )
    transfer = replace_once(
        transfer,
        "set VAR_GlobInt16_21 = 310",
        f"set VAR_GlobInt16_21 = {MISSION_FIELD}",
    )
    transfer = replace_once(
        transfer,
        "set General_FieldEntrance = 11\n    Field( 310 ) // Ice Cavern/Waterfall",
        f"set General_FieldEntrance = {MISSION_ENTRANCE}\n"
        f"    Field( {MISSION_FIELD} ) // Ate a Pedra",
    )

    # A Região 4 tenta executar sua função Range automaticamente a cada passo.
    # A escolha fica na função Talk, que só é chamada ao pressionar confirmar.
    original_gate = (
        "    if ( General_ScenarioCounter >= 12000 ) { // O Fio da Nevoa: "
        "fim do Ato 1, mapa-mundi fechado por enquanto\n"
    )
    source = replace_once(
        source,
        original_gate,
        "    if ( General_ScenarioCounter >= 12060 ) {\n"
        "        return\n"
        "    }\n"
        + original_gate,
    )
    talk = f"""#HW newfunction 3
Function Region4_Talk
    if ( ( General_ScenarioCounter < 12060 ) || ( !IsMovementEnabled ) ) {{
        return
    }}
    DisableMove(  )
    EnableDialogChoices( 3, 0 )
    WindowSync( 0, 16, {PROMPT_ID} ) // Convite para Ate a Pedra
    if ( GetDialogChoice != 1 ) {{
        EnableMove(  )
        return
    }}
{transfer}    return


"""
    source = replace_once(source, "#HW newentry PC0\n", talk + "#HW newentry PC0\n")

    # O ponto já usado por quem vem do mapa 310 fica fora da região de saída.
    return_spawn = "    if ( General_FieldEntrance == 10 ) {\n"
    source = replace_once(
        source,
        return_spawn,
        "    if ( ( General_FieldEntrance == 10 ) || "
        f"( ( General_FieldEntrance == {CAVE_RETURN} ) && "
        "( General_ScenarioCounter >= 12060 ) ) ) {\n",
    )
    return source


def text_patch(base: str, lesson: str) -> str:
    for source in (base, lesson):
        if re.search(rf"(?m)^#HW (?:universal|text) {PROMPT_ID}\b", source):
            raise ValueError(f"Bloco 8: o ID {PROMPT_ID} já está em uso.")

    portuguese = (
        "Eiko tem notícias da floresta.\n"
        "Quer ir com ela até o rio?\n"
        "[CHOO][MOVE=18,0]Ficar na caverna\n"
        "[MOVE=18,0]Ir para a floresta"
    )
    english = (
        "Eiko has news from the forest.\n"
        "Go with her to the river?\n"
        "[CHOO][MOVE=18,0]Stay in the cavern\n"
        "[MOVE=18,0]Go to the forest"
    )
    lines = ["#HW filetype TEXT", "", "#HW fileid 8 // Ice Cavern", f"#HW text {PROMPT_ID}"]
    for language in LANGUAGES:
        lines.append(f"#HW language {language}")
        copy = portuguese if language == "us" else english
        lines.extend((f"[STRT=196,5][PCHC=2,0][IMME]{copy}", ""))
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ato1_scripts", type=Path)
    parser.add_argument("ato1_textos", type=Path)
    parser.add_argument("licao_glin_textos", type=Path)
    parser.add_argument("saida_campos", type=Path)
    parser.add_argument("saida_textos", type=Path)
    args = parser.parse_args()

    field = patch_field(read_section(args.ato1_scripts, CAVE_FIELD))
    text = text_patch(read_section(args.ato1_textos, 8), read_section(args.licao_glin_textos, 8))
    args.saida_campos.write_text("#HW filetype FIELDSCRIPT\n\n" + field, encoding="utf-8")
    args.saida_textos.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
