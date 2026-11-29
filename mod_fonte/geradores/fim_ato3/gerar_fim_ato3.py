"""Compila o fim do Ato 3, o epílogo e a progressão dos equipamentos."""

import argparse
import sys
from pathlib import Path

from arte.equipamento_arte import write_equipment_art
from equipamentos_etapas import equipment_text, patch_equipment_ship, write_equipment_tiers
from fim_ato3 import ending_text, patch_ending, write_anchored_vivi


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True, help="Pasta scripts_originais")
    parser.add_argument("--work", type=Path, required=True, help="Pasta com as builds anteriores")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--atlas", type=Path, default=Path(__file__).resolve().parent / "arte/icones_equipamento.png")
    parser.add_argument("--hades", type=Path, help="HadesWorkshop.exe")
    parser.add_argument("--game", type=Path, help="Pasta Steam do FFIX")
    args = parser.parse_args()
    if args.hades and not args.game:
        parser.error("--hades requer --game")

    tools = Path(__file__).resolve().parents[1] / "dali_resgate"
    if not tools.is_dir():
        tools = args.work.resolve() / "dali-resgate"
    sys.path.insert(0, str(tools))
    from gerar_dali_resgate import compile_hades, prepare, read

    anchor = args.work / "dali-ancora/build-02"
    attack = args.work / "ataque-vila/build-01"
    bases = {
        401: anchor / "campo-401.txt",
        151: attack / "campo-151.txt",
        158: args.stock / "field_47.txt",
        1451: anchor / "campo-1451.txt",
    }
    fields = {field: patch_ending(read(path), field) for field, path in bases.items()}
    fields[2850] = patch_equipment_ship(read(anchor / "campo-2850.txt"))
    banks = prepare(args.out, fields, (ending_text(), equipment_text()))

    if args.hades:
        compile_hades(args.out, fields, banks, args.hades, anchor, args.game)
        package = args.out / "steam"
        write_anchored_vivi(package, args.game)
        write_equipment_tiers(package, args.game)
        write_equipment_art(package, args.atlas)


if __name__ == "__main__":
    main()
