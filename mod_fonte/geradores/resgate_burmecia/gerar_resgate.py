"""Compila a rota do portão de Burmecia até o Fragmento da Chuva."""

import argparse
import re
import shutil
import subprocess
from pathlib import Path

from fragmento_chuva import excavation_text, patch_excavation, write_rain_item


STOCK_FIELDS = {751: 193, 752: 194, 754: 196}


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def section(source: str, index: int) -> str:
    sections = re.findall(rf"(?ms)^#HW fileid {index}\b.*?(?=^#HW fileid |\Z)", source)
    if len(sections) != 1:
        raise ValueError(f"Esperado um bloco do Hades para o ID {index}")
    return sections[0].rstrip() + "\n"


def text_rows(source: str) -> str:
    return section(source, 77).split("\n", 1)[1]


def build(args: argparse.Namespace) -> list[int]:
    from ruas_burmecia import patch_gate, patch_street, street_text
    from cena_cura import patch_cura, cura_text
    from escavador import ESCAVADOR_BATTLE

    def stock(field: int) -> str:
        return section(read(args.stock / f"field_{STOCK_FIELDS[field]}.txt"), field)

    fields = {
        750: patch_gate(section(read(args.ponte_campo), 750)),
        751: patch_street(stock(751)),
        752: patch_cura(stock(752)),
        754: patch_excavation(stock(754), ESCAVADOR_BATTLE),
    }
    for index, script in fields.items():
        (args.out / f"campo-{index}.txt").write_text(
            "#HW filetype FIELDSCRIPT\n\n" + section(script, index), encoding="utf-8",
        )

    texts = (
        "#HW filetype TEXT\n\n#HW fileid 77 // Burmecia\n"
        + "\n".join((
            text_rows(read(args.ponte_textos)),
            text_rows(street_text()),
            text_rows(cura_text()),
            excavation_text(),
        ))
    )
    rows = re.findall(r"(?m)^#HW text (\d+)\b", texts)
    if len(rows) != len(set(rows)):
        raise ValueError("IDs de texto duplicados no banco 77")
    (args.out / "resgate_burmecia_textos.txt").write_text(texts, encoding="utf-8")
    return list(fields)


def compile_steam(args: argparse.Namespace, fields: list[int]) -> None:
    from escavador import write_excavator_battle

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
        f'import text "{(out / "resgate_burmecia_textos.txt").as_posix()}"',
        *(f'import script "{(out / f"campo-{field}.txt").as_posix()}"' for field in fields),
        f'export script field "{(out / "checked_campos.txt").as_posix()}" {" ".join(map(str, fields))}',
        f'export text "{(out / "checked_textos.txt").as_posix()}" 77',
        f'save steam "{(out / "steam").as_posix()}" csv asset field text',
        "exit",
    ]
    command_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    proc = subprocess.run(
        [str(args.hades.resolve()), "-i", str(command_file), "-o", str(log_file)],
        cwd=out, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), timeout=100, check=False,
    )
    log = read(log_file)
    if (proc.returncode != 0 or log.count("importing scripts... done") != len(fields)
            or "importing text blocks... done" not in log
            or "generating a Steam mod folder... done" not in log):
        raise RuntimeError(log)
    print(log)
    package = out / "steam"
    write_excavator_battle(package)
    write_rain_item(package, args.ponte_asset)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True, help="Pasta scripts_originais do FFIX local")
    parser.add_argument("--ponte-campo", type=Path, required=True, help="campo-750.txt gerado pela Ponte de Burmecia")
    parser.add_argument("--ponte-textos", type=Path, required=True, help="ponte_burmecia_textos.txt")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--hades", type=Path, help="HadesWorkshop.exe")
    parser.add_argument("--hades-config", type=Path, help="Pasta com ScriptAPI.txt e HadesWorkshop.conf")
    parser.add_argument("--game", type=Path, help="Pasta da instalação Steam")
    parser.add_argument("--ponte-asset", type=Path, help="Pasta do mod Steam OFioDaNevoaPonteBurmecia")
    args = parser.parse_args()
    if args.hades and not (args.hades_config and args.game and args.ponte_asset):
        parser.error("--hades também requer --hades-config, --game e --ponte-asset")
    args.out.mkdir(parents=True, exist_ok=True)
    fields = build(args)
    if args.hades:
        compile_steam(args, fields)


if __name__ == "__main__":
    main()
