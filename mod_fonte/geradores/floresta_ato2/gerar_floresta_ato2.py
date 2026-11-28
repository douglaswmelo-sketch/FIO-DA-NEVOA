"""Compila a rota de Cleyra a Ygg pela missão Até a Pedra."""

import argparse
import re
import shutil
import subprocess
from pathlib import Path

from cid_floresta import patch_cid_floresta, text_edits
from coracao_batalha import CORACAO_BATTLE, write_stone_heart_battle
from rota_floresta_ato2 import patch_riverbank, riverbank_text
from ygg_e_raiz import patch_ygg, write_root_items, ygg_text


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
    fields = {
        2850: patch_cid_floresta(_section(_read(args.cleyra_campo), 2850)),
        255: patch_riverbank(_section(_read(args.ate_campos), 255)),
        257: patch_ygg(_section(_read(args.stock / "field_74.txt"), 257), CORACAO_BATTLE),
    }
    for number, field in fields.items():
        (args.out / f"campo-{number}.txt").write_text(
            "#HW filetype FIELDSCRIPT\n\n" + _section(field, number), encoding="utf-8",
        )

    banks = {
        186: _rows(_read(args.cleyra_textos), 186) + "\n" + _rows(text_edits(), 186),
        4: _rows(_read(args.ate_textos), 4) + "\n" + _rows(riverbank_text(), 4) + "\n" + ygg_text(),
    }
    for bank, rows in banks.items():
        indices = re.findall(r"(?m)^#HW text (\d+)\b", rows)
        if not indices or len(indices) != len(set(indices)):
            raise ValueError(f"IDs ausentes ou duplicados no banco {bank}")
    texts = "#HW filetype TEXT\n\n" + "\n".join(f"#HW fileid {bank}\n{rows}" for bank, rows in banks.items())
    (args.out / "floresta_ato2_textos.txt").write_text(texts, encoding="utf-8")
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
        f'import text "{(out / "floresta_ato2_textos.txt").as_posix()}"',
        *(f'import script "{(out / f"campo-{field}.txt").as_posix()}"' for field in fields),
        f'export script field "{(out / "checked_campos.txt").as_posix()}" {" ".join(map(str, fields))}',
        f'export text "{(out / "checked_textos.txt").as_posix()}" 186 4',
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
    write_stone_heart_battle(out / "steam")
    write_root_items(out / "steam", args.resgate_asset)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True, help="Pasta scripts_originais")
    parser.add_argument("--cleyra-campo", type=Path, required=True, help="campo-2850.txt do complemento Cleyra")
    parser.add_argument("--cleyra-textos", type=Path, required=True, help="cleyra_textos.txt")
    parser.add_argument("--ate-campos", type=Path, required=True, help="ate_a_pedra_campos.txt da travessia")
    parser.add_argument("--ate-textos", type=Path, required=True, help="ate_a_pedra_textos.txt da travessia")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--hades", type=Path, help="HadesWorkshop.exe")
    parser.add_argument("--hades-config", type=Path, help="Pasta de ScriptAPI.txt e HadesWorkshop.conf")
    parser.add_argument("--game", type=Path, help="Pasta da instalação Steam")
    parser.add_argument("--resgate-asset", type=Path, help="Pasta OFioDaNevoaResgateBurmecia com os itens de história")
    args = parser.parse_args()
    if args.hades and not (args.hades_config and args.game and args.resgate_asset):
        parser.error("--hades requer --hades-config, --game e --resgate-asset")
    args.out.mkdir(parents=True, exist_ok=True)
    fields = _build(args)
    if args.hades:
        _compile_steam(args, fields)


if __name__ == "__main__":
    main()
