"""Compila a reabertura de comércio da Vila e os dados de equipamento do elenco."""

import argparse
from pathlib import Path
import sys

from arte.arte_elenco import write_equipment_art
from auditoria.reabrir_lojas import patch_village_shops
from dados.progressao_elenco import write_equipment_tiers


def source_dir(work: Path, name: str) -> Path:
    generators = Path(__file__).resolve().parents[1]
    versioned = generators / name.replace('-', '_')
    return versioned if versioned.is_dir() else work / name


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--work', type=Path, required=True, help='Pasta com as builds anteriores')
    cli.add_argument('--out', type=Path, required=True, help='Destino fora da instalação Steam')
    cli.add_argument('--hades', type=Path, help='HadesWorkshop.exe')
    cli.add_argument('--game', type=Path, help='Pasta da Steam do FFIX')
    cli.add_argument('--atlas', type=Path, default=Path(__file__).resolve().parent / 'arte/icones_elenco.png')
    args = cli.parse_args()
    if args.hades and not args.game:
        cli.error('--hades requer --game')
    if args.game and args.out.resolve().is_relative_to(args.game.resolve()):
        cli.error('Gere o pacote fora da instalação Steam')

    work = args.work.resolve()
    sys.path[:0] = [str(source_dir(work, tool)) for tool in ('dali-resgate', 'resgate-iifa')]
    from gerar_dali_resgate import compile_hades, prepare, read
    from lojas_pos_epilogo import MERCHANTS, patch_merchant, shop_text, write_shop_items

    current = {
        1450: work / 'dali-ancora/build-02/campo-1450.txt',
        1451: work / 'fim-ato3/build-01/campo-1451.txt',
        1455: work / 'resgate-iifa/build-02/campo-1455.txt',
        1456: work / 'resgate-iifa/build-02/campo-1456.txt',
        1460: work / 'resgate-iifa/build-02/campo-1460.txt',
    }
    fields = {field: read(path) for field, path in current.items()}
    routed_fields = {field: fields[field] for field in (1450, 1451, 1455, 1460)}
    fields.update(patch_village_shops(routed_fields))
    for field, *_ in MERCHANTS:
        fields[field] = patch_merchant(fields[field], field)
    banks = prepare(args.out, fields, (shop_text(),))

    if args.hades:
        compile_hades(args.out, fields, banks, args.hades, work / 'dali-ancora/build-02', args.game)
        package = args.out / 'steam'
        write_equipment_tiers(package, args.game)
        write_shop_items(package, args.game)
        write_equipment_art(package, args.atlas)


if __name__ == '__main__':
    main()
