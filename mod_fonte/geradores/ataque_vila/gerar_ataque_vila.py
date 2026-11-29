"""Compila os campos pós-Iifa, a investigação em Alexandria e o ataque à Vila."""

import argparse
import re
import shutil
import subprocess
from collections.abc import Iterable
from pathlib import Path

from cid_pos_iifa import SHIP, patch_cid, ship_text


INVESTIGATION_STOCK = {151: 41, 1803: 490}


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def _sections(source: str) -> dict[int, str]:
    pattern = r"(?ms)^#HW fileid (\d+)\b.*?\n(.*?)(?=^#HW fileid |\Z)"
    sections = dict((int(bank), rows.rstrip() + "\n") for bank, rows in re.findall(pattern, source))
    if not sections:
        raise ValueError("Nenhum bloco #HW fileid foi encontrado")
    return sections


def prepare(out: Path, fields: dict[int, str], texts: Iterable[str]) -> tuple[int, ...]:
    out.mkdir(parents=True, exist_ok=True)
    for number, texts_for_field in fields.items():
        section = _sections(texts_for_field)
        if section.keys() != {number}:
            raise ValueError(f"A fonte precisa ter só o campo {number}")
        content = f"#HW filetype FIELDSCRIPT\n\n#HW fileid {number}\n" + section[number]
        (out / f"campo-{number}.txt").write_text(content, encoding="utf-8")

    merged: dict[int, str] = {}
    for source in texts:
        for bank, rows in _sections(source).items():
            merged[bank] = merged.get(bank, "") + "\n" + rows
    for bank, rows in merged.items():
        ids = re.findall(r"(?m)^#HW text (\d+)\b", rows)
        if not ids or len(ids) != len(set(ids)):
            raise ValueError(f"Banco de diálogo {bank} tem IDs ausentes ou repetidos")
    messages = "#HW filetype TEXT\n\n" + "\n".join(f"#HW fileid {bank}\n{rows}" for bank, rows in merged.items())
    (out / "ataque_vila_textos.txt").write_text(messages, encoding="utf-8")
    return tuple(merged)


def compile_hades(out: Path, fields: Iterable[int], banks: Iterable[int], hades: Path, config: Path, game: Path) -> None:
    out = out.resolve()
    fields = tuple(fields)
    for name in ("ScriptAPI.txt", "HadesWorkshop.conf"):
        shutil.copyfile(config / name, out / name)
    command_file = out / "commands.txt"
    log_file = out / "hades.log"
    lines = [
        "config exit_on_stop true",
        "config error_stop true",
        "config warning_stop false",
        "config steam_language_save 127",
        f'open "{(game / "FF9_Launcher.exe").resolve().as_posix()}"',
        "load field text world",
        f'import text "{(out / "ataque_vila_textos.txt").as_posix()}"',
        *(f'import script "{(out / f"campo-{field}.txt").as_posix()}"' for field in fields),
        f'export script field "{(out / "checked_campos.txt").as_posix()}" {" ".join(map(str, fields))}',
        f'export text "{(out / "checked_textos.txt").as_posix()}" {" ".join(map(str, banks))}',
        f'save steam "{(out / "steam").as_posix()}" csv asset field text',
        "exit",
    ]
    command_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    process = subprocess.run(
        [str(hades.resolve()), "-i", str(command_file), "-o", str(log_file)],
        cwd=out, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), check=False, timeout=160,
    )
    log = _read(log_file)
    if (process.returncode or log.count("importing scripts... done") != len(fields)
            or "importing text blocks... done" not in log
            or "generating a Steam mod folder... done" not in log):
        raise RuntimeError(log)
    print(log)


def main() -> None:
    from investigacao import investigation_text, patch_investigation
    from vila_ataque import patch_vila, vila_text

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True, help="Pasta scripts_originais")
    parser.add_argument("--ato1-scripts", type=Path, required=True, help="ato1_scripts.txt da base")
    parser.add_argument("--conde-build", type=Path, required=True, help="Build anterior de Conde Petie e Iifa")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--hades", type=Path, help="HadesWorkshop.exe")
    parser.add_argument("--game", type=Path, help="Pasta do FFIX da Steam")
    args = parser.parse_args()
    if args.hades and not args.game:
        parser.error("--hades requer --game")

    fields = {SHIP: patch_cid(_read(args.conde_build / f"campo-{SHIP}.txt"))}
    for number, ordinal in INVESTIGATION_STOCK.items():
        source = _read(args.stock / f"field_{ordinal}.txt")
        fields[number] = patch_investigation(source, number)
    fields.update(patch_vila(_read(args.ato1_scripts)))
    banks = prepare(args.out, fields, (ship_text(), investigation_text(), vila_text()))
    if args.hades:
        compile_hades(args.out, fields, banks, args.hades, args.conde_build, args.game)


if __name__ == "__main__":
    main()
