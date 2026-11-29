"""Compila o Coração da Âncora, os NPCs por fase e os equipamentos da campanha."""

import argparse
import sys
from pathlib import Path

from revisitas_dali import patch_capsule_revisit, revisit_text
from varmont_batalha import BATTLE, FIELD, compile_varmont, write_varmont_battle


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True, help="Pasta scripts_originais")
    parser.add_argument("--work", type=Path, required=True, help="Pasta com as builds anteriores da campanha")
    parser.add_argument("--out", type=Path, required=True)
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
    from ancora_final import anchor_text, patch_anchor, patch_nucleus
    from itens_exclusivos import exclusive_items_text, patch_cid_equipment, patch_glin_gift, write_exclusive_items
    from npcs_fases import npc_phase_text, patch_npc_fields

    current = args.work / "dali-duelo/build-02"
    fields = patch_npc_fields(args.work)
    final_fields = {308, 400, 402, FIELD}
    if fields.keys() & final_fields:
        raise ValueError("A revisão de NPCs colide com campos modificados por outra etapa")
    fields[2850] = patch_cid_equipment(fields[2850])
    fields[308] = patch_glin_gift(read(args.work / "ponte-burmecia/build-04/campo-308.txt"))
    fields[400] = patch_nucleus(read(current / "campo-400.txt"))
    fields[FIELD] = patch_anchor(read(args.stock / "field_104.txt"), BATTLE)
    fields[402] = patch_capsule_revisit(read(current / "campo-402.txt"))
    banks = prepare(args.out, fields, (anchor_text(), npc_phase_text(), exclusive_items_text(), revisit_text()))

    if args.hades:
        compile_hades(args.out, fields, banks, args.hades, current, args.game)
        package = args.out / "steam"
        write_varmont_battle(package)
        compile_varmont(package, args.game)
        write_exclusive_items(package, args.game)


if __name__ == "__main__":
    main()
