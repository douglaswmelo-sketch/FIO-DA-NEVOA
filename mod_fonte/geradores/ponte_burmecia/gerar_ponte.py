"""Compila a ligação do fim da Caverna até os portões de Burmecia."""

import argparse
import re
import shutil
import subprocess
from pathlib import Path
from textwrap import indent

import fragmento_gelo
from glin_cura import GLIN_PRESET, CURE_ABILITY, verify_base_tables, write_glin_cure


GLIN_ASSIGNED = "VARL_GenBool_13037"
FIELD_STOCK = {2850: 730, 750: 192}


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def _section(source: str, field: int) -> str:
    sections = re.findall(rf"(?ms)^#HW fileid {field}\b.*?(?=^#HW fileid |\Z)", source)
    if len(sections) != 1:
        raise ValueError(f"Esperava exatamente um bloco com ID {field}")
    return sections[0].rstrip() + "\n"


def add_glin_cure(source: str) -> str:
    old = "        SetCharacterData( 11, 1, 10, 5, 12 ) // Glin usa a vaga do Blank\n"
    level = "        SetCharacterLevel( 11, 15 )\n"
    if source.count(old) != 1 or source.count(level) != 1:
        raise ValueError("Campo 308: recrutamento do Glin alterado")
    source = source.replace(old, f"        SetCharacterData( 11, 1, 10, 5, {GLIN_PRESET} ) // Glin\n", 1)
    return source.replace(
        level, level + f"        LearnAbility( 11, {CURE_ABILITY} )\n"
        f"        set {GLIN_ASSIGNED} = 1\n", 1,
    )


def restore_glin_for_old_save(source: str) -> str:
    anchor = "Function Main_Init\n"
    if source.count(anchor) != 1:
        raise ValueError("Campo 311: Main_Init ausente")
    branch = (
        f"if ( ( General_ScenarioCounter >= 12060 ) && ( {GLIN_ASSIGNED} == 0 ) && IsInParty(11) ) {{\n"
        f"    SetCharacterData( 11, 0, 255, 255, {GLIN_PRESET} ) // Atualiza o conjunto do Glin no save anterior\n"
        f"    LearnAbility( 11, {CURE_ABILITY} )\n"
        f"    set {GLIN_ASSIGNED} = 1\n"
        "}\n"
    )
    return source.replace(anchor, anchor + indent(branch, "    "), 1)


def _check_banks(source: str) -> None:
    entries = re.findall(r"(?m)^#HW fileid (\d+)\b", source)
    if entries != ["8", "186", "77"]:
        raise ValueError(f"Os bancos esperados são 8, 186 e 77. Recebidos: {entries!r}")
    for bank in (8, 186, 77):
        rows = re.findall(r"(?m)^#HW text (\d+)\b", _section(source, bank))
        if len(rows) != len(set(rows)):
            raise ValueError(f"IDs de texto duplicados no banco {bank}")


def build(args: argparse.Namespace) -> list[int]:
    from cid_saida import patch_cave_exit, patch_cid_bridge, text_edits
    from chegada_burmecia import patch_burmecia, burmecia_text

    def stock(field: int) -> str:
        return _section(read(args.stock / f"field_{FIELD_STOCK[field]}.txt"), field)

    cave_story = _section(read(args.glin_campos), 308)
    cave_exit = _section(read(args.dali_caverna), 311)
    fields = {
        308: add_glin_cure(fragmento_gelo.after_kuja_memory(cave_story)),
        311: fragmento_gelo.recover_before_departure(restore_glin_for_old_save(patch_cave_exit(cave_exit))),
        2850: patch_cid_bridge(stock(2850)),
        750: patch_burmecia(stock(750)),
    }
    for number, text in fields.items():
        (args.out / f"campo-{number}.txt").write_text(
            "#HW filetype FIELDSCRIPT\n\n" + _section(text, number), encoding="utf-8",
        )

    cid = text_edits()
    cave_lines = _section(read(args.glin_textos), 8).split("\n", 1)[1]
    texts = (
        "#HW filetype TEXT\n\n"
        + _section(cid, 8) + "\n" + cave_lines + "\n" + fragmento_gelo.cave_text_rows()
        + "\n" + _section(cid, 186) + "\n"
        + _section(burmecia_text(), 77)
    )
    _check_banks(texts)
    (args.out / "ponte_burmecia_textos.txt").write_text(texts, encoding="utf-8")
    return list(fields)


def compile_steam(args: argparse.Namespace, fields: list[int]) -> None:
    out = args.out.resolve()
    for name in ("ScriptAPI.txt", "HadesWorkshop.conf"):
        shutil.copyfile(args.hades_config / name, out / name)

    entries = " ".join(map(str, fields))
    command_file = out / "commands.txt"
    log_file = out / "hades.log"
    lines = [
        "config exit_on_stop true",
        "config error_stop true",
        "config warning_stop false",
        "config steam_language_save 127",
        f'open "{(args.game / "FF9_Launcher.exe").resolve().as_posix()}"',
        "load field text world",
        f'import text "{(out / "ponte_burmecia_textos.txt").as_posix()}"',
        *(f'import script "{(out / f"campo-{field}.txt").as_posix()}"' for field in fields),
        f'export script field "{(out / "checked_campos.txt").as_posix()}" {entries}',
        f'export text "{(out / "checked_textos.txt").as_posix()}" 8 186 77',
        f'save steam "{(out / "steam").as_posix()}" csv asset field text',
        "exit",
    ]
    command_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    proc = subprocess.run(
        [str(args.hades.resolve()), "-i", str(command_file), "-o", str(log_file)],
        cwd=out, creationflags=flags, timeout=100, check=False,
    )
    log = read(log_file)
    if (proc.returncode != 0 or log.count("importing scripts... done") != len(fields)
            or "importing text blocks... done" not in log
            or "generating a Steam mod folder... done" not in log):
        raise RuntimeError(log)
    print(log)
    package = out / "steam"
    verify_base_tables(args.game)
    write_glin_cure(package)
    fragmento_gelo.write_inventory(package, args.contraluz)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True, help="scripts_originais do FFIX local")
    parser.add_argument("--glin-campos", type=Path, required=True, help="licao_glin_campos.txt")
    parser.add_argument("--glin-textos", type=Path, required=True, help="licao_glin_textos.txt")
    parser.add_argument("--dali-caverna", type=Path, required=True, help="campo-311.txt gerado pela incursão")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--hades", type=Path, help="HadesWorkshop.exe")
    parser.add_argument("--hades-config", type=Path, help="Pasta com ScriptAPI.txt e HadesWorkshop.conf")
    parser.add_argument("--game", type=Path, help="Pasta da instalação Steam")
    parser.add_argument("--contraluz", type=Path, help="Pasta do mod Steam OFioDaNevoaContraluz")
    args = parser.parse_args()
    if args.hades and not (args.hades_config and args.game and args.contraluz):
        parser.error("--hades também requer --hades-config, --game e --contraluz")
    args.out.mkdir(parents=True, exist_ok=True)
    fields = build(args)
    if args.hades:
        compile_steam(args, fields)


if __name__ == "__main__":
    main()
