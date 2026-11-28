"""Compila a viagem da Floresta a Conde Petie e à entrada de Iifa."""

import argparse
import re
import shutil
import subprocess
from pathlib import Path

from cid_conde_iifa import patch_cid_conde_iifa, text_edits
from fonte_contaminada import patch_source, source_text
from rota_conde import conde_route_text, patch_conde_gate, patch_conde_market


STOCK_FIELDS = {1501: 426, 1507: 432, 1650: 454, 1651: 455}


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def _section(source: str, number: int) -> str:
    blocks = re.findall(rf"(?ms)^#HW fileid {number}\b.*?(?=^#HW fileid |\Z)", source)
    if len(blocks) != 1:
        raise ValueError(f"Esperado um bloco Hades para o ID {number}")
    return blocks[0].rstrip() + "\n"


def _rows(source: str, bank: int) -> str:
    return _section(source, bank).split("\n", 1)[1]


def _build(args: argparse.Namespace) -> tuple[int, ...]:
    from chegada_iifa import iifa_text, patch_iifa

    def stock(field: int) -> str:
        return _section(_read(args.stock / f"field_{STOCK_FIELDS[field]}.txt"), field)

    fields = {
        2850: patch_cid_conde_iifa(_section(_read(args.floresta_campo), 2850)),
        1500: patch_conde_gate(_section(_read(args.guardas_campos), 1500)),
        1501: patch_conde_market(stock(1501)),
        1507: patch_source(stock(1507)),
        1650: patch_iifa(stock(1650), 1650),
        1651: patch_iifa(stock(1651), 1651),
    }
    for number, field in fields.items():
        (args.out / f"campo-{number}.txt").write_text(
            "#HW filetype FIELDSCRIPT\n\n" + _section(field, number), encoding="utf-8",
        )

    banks = {
        186: _rows(_read(args.floresta_textos), 186) + "\n" + _rows(text_edits(), 186),
        32: _rows(_read(args.guardas_textos), 32) + "\n" + _rows(conde_route_text(), 32) + "\n" + _rows(source_text(), 32),
        738: _rows(iifa_text(), 738),
    }
    for bank, rows in banks.items():
        indices = re.findall(r"(?m)^#HW text (\d+)\b", rows)
        if not indices or len(indices) != len(set(indices)):
            raise ValueError(f"IDs ausentes ou duplicados no banco {bank}")
    texts = "#HW filetype TEXT\n\n" + "\n".join(f"#HW fileid {bank}\n{rows}" for bank, rows in banks.items())
    (args.out / "conde_iifa_textos.txt").write_text(texts, encoding="utf-8")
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
        f'import text "{(out / "conde_iifa_textos.txt").as_posix()}"',
        *(f'import script "{(out / f"campo-{field}.txt").as_posix()}"' for field in fields),
        f'export script field "{(out / "checked_campos.txt").as_posix()}" {" ".join(map(str, fields))}',
        f'export text "{(out / "checked_textos.txt").as_posix()}" 186 32 738',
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


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True, help="Pasta scripts_originais")
    parser.add_argument("--floresta-campo", type=Path, required=True, help="campo-2850.txt do complemento da Floresta")
    parser.add_argument("--floresta-textos", type=Path, required=True, help="floresta_ato2_textos.txt")
    parser.add_argument("--guardas-campos", type=Path, required=True, help="guardas_campos.txt da Travessia do Ato 1")
    parser.add_argument("--guardas-textos", type=Path, required=True, help="guardas_textos.txt da Travessia do Ato 1")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--hades", type=Path, help="HadesWorkshop.exe")
    parser.add_argument("--hades-config", type=Path, help="Pasta com ScriptAPI.txt e HadesWorkshop.conf")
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
