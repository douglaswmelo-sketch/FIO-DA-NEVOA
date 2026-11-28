"""Compila a viagem de Cid até o confronto nas ruínas de Cleyra."""

import argparse
import re
import shutil
import subprocess
from pathlib import Path

from cavaleiro_batalha import CAVALEIRO_BATTLE, write_knight_battle
from cid_cleyra import patch_cid_cleyra, text_edits
from confronto_cleyra import confrontation_text, patch_confrontation


STOCK_FIELDS = {1101: 299, 1105: 303, 1107: 305}


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def _section(source: str, number: int) -> str:
    blocks = re.findall(rf"(?ms)^#HW fileid {number}\b.*?(?=^#HW fileid |\Z)", source)
    if len(blocks) != 1:
        raise ValueError(f"Esperado um bloco do Hades para o ID {number}")
    return blocks[0].rstrip() + "\n"


def _rows(source: str, bank: int) -> str:
    return _section(source, bank).split("\n", 1)[1]


def _build(args: argparse.Namespace) -> tuple[int, ...]:
    from rota_cleyra import patch_entry, patch_town, route_text

    def stock(field: int) -> str:
        return _section(_read(args.stock / f"field_{STOCK_FIELDS[field]}.txt"), field)

    fields = {
        2850: patch_cid_cleyra(_section(_read(args.ponte_campo), 2850)),
        1101: patch_entry(stock(1101)),
        1105: patch_town(stock(1105)),
        1107: patch_confrontation(stock(1107), CAVALEIRO_BATTLE),
    }
    for number, field in fields.items():
        (args.out / f"campo-{number}.txt").write_text(
            "#HW filetype FIELDSCRIPT\n\n" + _section(field, number), encoding="utf-8",
        )

    banks = {
        186: _rows(_read(args.ponte_textos), 186) + "\n" + _rows(text_edits(), 186),
        290: _rows(route_text(), 290) + "\n" + confrontation_text(),
    }
    for bank, rows in banks.items():
        indices = re.findall(r"(?m)^#HW text (\d+)\b", rows)
        if not indices or len(indices) != len(set(indices)):
            raise ValueError(f"IDs ausentes ou duplicados no banco {bank}")
    texts = "#HW filetype TEXT\n\n" + "\n".join(f"#HW fileid {bank}\n{rows}" for bank, rows in banks.items())
    (args.out / "cleyra_textos.txt").write_text(texts, encoding="utf-8")
    return tuple(fields)


def _compile_steam(args: argparse.Namespace, fields: tuple[int, ...]) -> None:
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
        f'import text "{(out / "cleyra_textos.txt").as_posix()}"',
        *(f'import script "{(out / f"campo-{field}.txt").as_posix()}"' for field in fields),
        f'export script field "{(out / "checked_campos.txt").as_posix()}" {" ".join(map(str, fields))}',
        f'export text "{(out / "checked_textos.txt").as_posix()}" 186 290',
        f'save steam "{(out / "steam").as_posix()}" csv asset field text',
        "exit",
    ]
    command_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    proc = subprocess.run(
        [str(args.hades.resolve()), "-i", str(command_file), "-o", str(log_file)],
        cwd=out, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), check=False, timeout=100,
    )
    log = _read(log_file)
    if (proc.returncode != 0 or log.count("importing scripts... done") != len(fields)
            or "importing text blocks... done" not in log
            or "generating a Steam mod folder... done" not in log):
        raise RuntimeError(log)
    print(log)
    write_knight_battle(out / "steam")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True, help="Pasta scripts_originais")
    parser.add_argument("--ponte-campo", type=Path, required=True, help="campo-2850.txt da Ponte de Burmecia")
    parser.add_argument("--ponte-textos", type=Path, required=True, help="ponte_burmecia_textos.txt")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--hades", type=Path, help="HadesWorkshop.exe")
    parser.add_argument("--hades-config", type=Path, help="Pasta de ScriptAPI.txt e HadesWorkshop.conf")
    parser.add_argument("--game", type=Path, help="Pasta da instalação Steam")
    args = parser.parse_args()
    if args.hades and not (args.hades_config and args.game):
        parser.error("--hades requer --hades-config e --game")
    args.out.mkdir(parents=True, exist_ok=True)
    fields = _build(args)
    if args.hades:
        _compile_steam(args, fields)


if __name__ == "__main__":
    main()
