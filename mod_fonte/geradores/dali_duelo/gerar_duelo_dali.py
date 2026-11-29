"""Compila a passagem ao núcleo e o duelo de Vivi com a Unidade Zero."""

import argparse
import sys
from pathlib import Path

from duelo_formacao import DUEL_BATTLE, DUEL_FIELD, write_duel_battle


def _tools_dir() -> Path:
    parent = Path(__file__).resolve().parents[1]
    for name in ("dali_resgate", "dali-resgate"):
        folder = parent / name
        if (folder / "gerar_dali_resgate.py").is_file():
            return folder
    raise FileNotFoundError("A etapa anterior de Dali precisa estar junto deste gerador")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True, help="Pasta scripts_originais")
    parser.add_argument("--dali-build", type=Path, required=True, help="Build do primeiro resgate de Dali")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--hades", type=Path, help="HadesWorkshop.exe")
    parser.add_argument("--game", type=Path, help="Pasta Steam do FFIX")
    args = parser.parse_args()
    if args.hades and not args.game:
        parser.error("--hades requer --game")

    sys.path.insert(0, str(_tools_dir()))
    from gerar_dali_resgate import compile_hades, prepare, read
    from nucleo_dali import core_text, patch_capsules, patch_core

    fields = {
        402: patch_capsules(read(args.dali_build / "campo-402.txt")),
        DUEL_FIELD: patch_core(read(args.stock / "field_103.txt"), DUEL_BATTLE),
    }
    banks = prepare(args.out, fields, (core_text(),))
    if args.hades:
        from conversar_runtime import write_duel_runtime

        compile_hades(args.out, fields, banks, args.hades, args.dali_build, args.game)
        package = args.out / "steam"
        write_duel_battle(package)
        write_duel_runtime(package, args.game)


if __name__ == "__main__":
    main()
