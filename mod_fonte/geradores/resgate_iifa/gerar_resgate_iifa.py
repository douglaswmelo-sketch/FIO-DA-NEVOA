"""Compila o resgate em Iifa e as revisões de lojas, combate e diálogos."""

import argparse
import re
import shutil
import subprocess
from pathlib import Path

from guardiao_batalha import GUARDIAO_BATTLE, write_guardian_battle
from resgate_iifa import patch_rescue, rescue_text
from rota_iifa import patch_rota


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def _section(source: str, number: int) -> str:
    blocks = re.findall(rf"(?ms)^#HW fileid {number}\b.*?(?=^#HW fileid |\Z)", source)
    if len(blocks) != 1:
        raise ValueError(f"Esperado um bloco Hades para o ID {number}")
    return blocks[0].rstrip() + "\n"


def _rows(source: str, bank: int) -> str:
    return _section(source, bank).split("\n", 1)[1]


def _build(args: argparse.Namespace) -> tuple[tuple[int, ...], tuple[int, ...]]:
    from lojas_ato1 import patch_fields, shop_text

    def stock(field: int, ordinal: int) -> str:
        return _section(_read(args.stock / f"field_{ordinal}.txt"), field)

    fields = {
        1650: patch_rota(_section(_read(args.conde_build / "campo-1650.txt"), 1650), 1650),
        1651: patch_rota(_section(_read(args.conde_build / "campo-1651.txt"), 1651), 1651),
        1653: patch_rota(stock(1653, 457), 1653),
        1652: patch_rescue(stock(1652, 456), GUARDIAO_BATTLE),
        **patch_fields(_read(args.ato1_scripts), _read(args.travessia_fields)),
    }
    for number, field in fields.items():
        (args.out / f"campo-{number}.txt").write_text(
            "#HW filetype FIELDSCRIPT\n\n" + _section(field, number), encoding="utf-8",
        )

    shops = shop_text()
    shop_banks = [int(key) for key in re.findall(r"(?m)^#HW fileid (\d+)\b", shops)]
    banks = {
        738: _rows(_read(args.conde_build / "conde_iifa_textos.txt"), 738) + "\n" + rescue_text(),
        **{bank: _rows(shops, bank) for bank in shop_banks},
    }
    for bank, rows in banks.items():
        indices = re.findall(r"(?m)^#HW text (\d+)\b", rows)
        if not indices or len(indices) != len(set(indices)):
            raise ValueError(f"IDs ausentes ou duplicados no banco {bank}")
    texts = "#HW filetype TEXT\n\n" + "\n".join(f"#HW fileid {bank}\n{rows}" for bank, rows in banks.items())
    (args.out / "resgate_iifa_textos.txt").write_text(texts, encoding="utf-8")
    return tuple(fields), tuple(banks)


def _compile(args: argparse.Namespace, fields: tuple[int, ...], banks: tuple[int, ...]) -> None:
    from lojas_ato1 import write_shop_items, write_synthesis
    from realce_npcs import write_npc_text

    out = args.out.resolve()
    for name in ("ScriptAPI.txt", "HadesWorkshop.conf"):
        shutil.copyfile(args.hades_config / name, out / name)

    command_file = out / "commands.txt"
    log_file = out / "hades.log"
    lines = [
        "config exit_on_stop true",
        "config error_stop true",
        "config warning_stop false",
        "config steam_language_save 127",
        f'open "{(args.game / "FF9_Launcher.exe").resolve().as_posix()}"',
        "load field text world",
        f'import text "{(out / "resgate_iifa_textos.txt").as_posix()}"',
        *(f'import script "{(out / f"campo-{field}.txt").as_posix()}"' for field in fields),
        f'export script field "{(out / "checked_campos.txt").as_posix()}" {" ".join(map(str, fields))}',
        f'export text "{(out / "checked_textos.txt").as_posix()}" {" ".join(map(str, banks))}',
        f'save steam "{(out / "steam").as_posix()}" csv asset field text',
        "exit",
    ]
    command_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    process = subprocess.run(
        [str(args.hades.resolve()), "-i", str(command_file), "-o", str(log_file)],
        cwd=out, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), check=False, timeout=160,
    )
    log = _read(log_file)
    if (process.returncode != 0 or log.count("importing scripts... done") != len(fields)
            or "importing text blocks... done" not in log
            or "generating a Steam mod folder... done" not in log):
        raise RuntimeError(log)
    print(log)
    steam = out / "steam"
    write_guardian_battle(steam)
    write_shop_items(steam, args.game)
    write_synthesis(steam, args.game)
    write_npc_text(steam, args.game)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True, help="Pasta scripts_originais")
    parser.add_argument("--conde-build", type=Path, required=True, help="Build Hades de Conde Petie e Iifa")
    parser.add_argument("--ato1-scripts", type=Path, required=True, help="ato1_scripts.txt da base do projeto")
    parser.add_argument("--travessia-fields", type=Path, required=True, help="balanceamento_campos.txt da Travessia")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--hades", type=Path, help="HadesWorkshop.exe")
    parser.add_argument("--hades-config", type=Path, help="Pasta com ScriptAPI.txt e HadesWorkshop.conf")
    parser.add_argument("--game", type=Path, help="Pasta da instalação Steam")
    args = parser.parse_args()
    if args.hades and not (args.hades_config and args.game):
        parser.error("--hades requer --hades-config e --game")
    args.out.mkdir(parents=True, exist_ok=True)
    fields, banks = _build(args)
    if args.hades:
        _compile(args, fields, banks)


if __name__ == "__main__":
    main()
