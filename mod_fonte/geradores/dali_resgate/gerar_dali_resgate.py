"""Compila a incursão de campanha pelo moinho e o primeiro resgate em Dali."""

import argparse
import re
import shutil
import subprocess
from collections.abc import Iterable
from pathlib import Path

from cid_dali import SHIP, patch_ship, ship_dali_text


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def sections(source: str) -> dict[int, str]:
    matches = re.findall(r"(?ms)^#HW fileid (\d+)\b.*?\n(.*?)(?=^#HW fileid |\Z)", source)
    blocks = {int(key): value.strip() + "\n" for key, value in matches}
    if not blocks or len(blocks) != len(matches):
        raise ValueError("São necessários blocos #HW fileid únicos")
    return blocks


def prepare(out: Path, fields: dict[int, str], texts: Iterable[str]) -> tuple[int, ...]:
    out.mkdir(parents=True, exist_ok=True)
    for number, source in fields.items():
        block = sections(source)
        if block.keys() != {number}:
            raise ValueError(f"Esperado apenas o campo {number}")
        content = f"#HW filetype FIELDSCRIPT\n\n#HW fileid {number}\n" + block[number]
        (out / f"campo-{number}.txt").write_text(content, encoding="utf-8")

    banks: dict[int, str] = {}
    for source in texts:
        for bank, rows in sections(source).items():
            banks[bank] = banks.get(bank, "") + rows + "\n"
    for bank, rows in banks.items():
        ids = re.findall(r"(?m)^#HW text (\d+)\b", rows)
        if not ids or len(ids) != len(set(ids)):
            raise ValueError(f"IDs de diálogo ausentes ou repetidos no banco {bank}")
    combined = "#HW filetype TEXT\n\n" + "\n".join(f"#HW fileid {bank}\n{rows}" for bank, rows in banks.items())
    (out / "dali_resgate_textos.txt").write_text(combined, encoding="utf-8")
    return tuple(banks)


def compile_hades(out: Path, fields: Iterable[int], banks: Iterable[int], hades: Path, config: Path, game: Path) -> None:
    out = out.resolve()
    fields = tuple(fields)
    for name in ("ScriptAPI.txt", "HadesWorkshop.conf"):
        shutil.copyfile(config / name, out / name)
    command_file, log_file = out / "commands.txt", out / "hades.log"
    lines = [
        "config exit_on_stop true",
        "config error_stop true",
        "config warning_stop false",
        "config steam_language_save 127",
        f'open "{(game / "FF9_Launcher.exe").resolve().as_posix()}"',
        "load field text world",
        f'import text "{(out / "dali_resgate_textos.txt").as_posix()}"',
        *(f'import script "{(out / f"campo-{field}.txt").as_posix()}"' for field in fields),
        f'export script field "{(out / "checked_campos.txt").as_posix()}" {" ".join(map(str, fields))}',
        f'export text "{(out / "checked_textos.txt").as_posix()}" {" ".join(map(str, banks))}',
        f'save steam "{(out / "steam").as_posix()}" csv asset field text',
        "exit",
    ]
    command_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    result = subprocess.run(
        [str(hades.resolve()), "-i", str(command_file), "-o", str(log_file)],
        cwd=out, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), timeout=160,
    )
    log = read(log_file)
    if (result.returncode or log.count("importing scripts... done") != len(fields)
            or "importing text blocks... done" not in log
            or "generating a Steam mod folder... done" not in log):
        raise RuntimeError(log)
    print(log)


def main() -> None:
    from alunos_resgate import patch_rescue, rescue_text
    from moinho_campanha import moinho_text, patch_moinho, patch_producao
    from oficina_campanha import patch_workshop_campaign, workshop_text

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True, help="Pasta scripts_originais")
    parser.add_argument("--ataque-build", type=Path, required=True, help="Build do ataque à Vila")
    parser.add_argument("--incursao-build", type=Path, required=True, help="Build da incursão de teste em Dali")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--hades", type=Path, help="HadesWorkshop.exe")
    parser.add_argument("--game", type=Path, help="Pasta do FFIX da Steam")
    args = parser.parse_args()
    if args.hades and not args.game:
        parser.error("--hades requer --game")

    previous = args.incursao_build
    fields = {
        SHIP: patch_ship(read(args.ataque_build / f"campo-{SHIP}.txt")),
        356: patch_moinho(read(previous / "campo-356.txt")),
        403: patch_producao(read(previous / "campo-403.txt")),
        405: patch_workshop_campaign(read(previous / "campo-405.txt")),
        402: patch_rescue(read(args.stock / "field_105.txt")),
    }
    banks = prepare(args.out, fields, (ship_dali_text(), moinho_text(), workshop_text(), rescue_text()))
    if args.hades:
        compile_hades(args.out, fields, banks, args.hades, args.ataque_build, args.game)


if __name__ == "__main__":
    main()
