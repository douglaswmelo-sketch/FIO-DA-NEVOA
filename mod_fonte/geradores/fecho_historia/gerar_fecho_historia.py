"""Compila a retomada de Alexandria e a cena nas raízes de Iifa."""

import argparse
import re
from pathlib import Path
import sys


def previous_tool(work: Path, name: str) -> Path:
    tracked = Path(__file__).resolve().parents[1] / name.replace('-', '_')
    return tracked if tracked.is_dir() else work / name


def check_package(package: Path, game: Path, fields: dict[int, str], banks: dict[int, set[int]]) -> None:
    from realce_npcs import LANGUAGES, TEXT_ROOT, _active_mods, _parse_mes

    events = package / 'StreamingAssets/assets/resources/commonasset/eventengine/eventbinary/field'
    layers = [p for p in _active_mods(game) if p.name != 'OFioDaNevoaFechoHistoria']
    for lang in ('us', 'uk', 'jp', 'gr', 'fr', 'it', 'es'):
        if len(list((events / lang).glob('*.eb.bytes'))) != len(fields):
            raise RuntimeError(f'Campos da edição incompletos em {lang}.')
    for lang in LANGUAGES:
        for bank, ids in banks.items():
            relative = TEXT_ROOT / lang / 'field' / f'{bank}.mes'
            output = package / relative
            compiled = _parse_mes(output.read_text(encoding='utf-8-sig'), output)
            if compiled.keys() != ids:
                raise RuntimeError(f'Mensagens compiladas divergentes em {output}.')
            for layer in layers:
                existing = layer / relative
                if existing.is_file():
                    other = _parse_mes(existing.read_text(encoding='utf-8-sig'), existing)
                    if conflict := ids & other.keys():
                        raise ValueError(f'IDs de texto compartilhados com {existing}: {sorted(conflict)}')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work', type=Path, required=True, help='Pasta com as builds anteriores')
    parser.add_argument('--stock', type=Path, required=True, help='Pasta scripts_originais')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--hades', type=Path, help='HadesWorkshop.exe')
    parser.add_argument('--game', type=Path, help='Pasta Steam do FFIX')
    args = parser.parse_args()
    if args.hades and not args.game:
        parser.error('--hades requer --game')
    if args.game and args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Gere os arquivos fora da instalação Steam')

    work = args.work.resolve()
    sys.path[:0] = [str(previous_tool(work, name)) for name in ('dali-resgate', 'resgate-iifa', 'fim-ato3')]
    from gerar_dali_resgate import compile_hades, prepare, read, sections
    from alexandria.retomada_alexandria import FIELDS, alexandria_text, patch_alexandria
    from iifa.raiz_pos_epilogo import patch_iifa, patch_village, write_root_art
    from plano_de_dali import briefing_text, escort_text, patch_briefing, patch_escort

    anchor = work / 'dali-ancora/build-02'
    ending = work / 'fim-ato3/build-01'
    village = work / 'progressao-elenco/build-02'
    alex_sources = {
        151: ending / 'campo-151.txt',
        402: anchor / 'campo-402.txt',
        1820: args.stock / 'field_505.txt',
    }
    if set(alex_sources) != set(FIELDS):
        raise ValueError('As fontes esperadas da retomada de Alexandria mudaram.')
    fields = {field: patch_alexandria(read(path), field) for field, path in alex_sources.items()}
    fields[401] = patch_escort(read(ending / 'campo-401.txt'))
    fields[2850] = patch_briefing(read(ending / 'campo-2850.txt'))
    fields[1451] = patch_village(read(village / 'campo-1451.txt'))
    fields[1652] = patch_iifa(read(anchor / 'campo-1652.txt'))
    banks = prepare(args.out, fields, (alexandria_text(), briefing_text(), escort_text()))

    if args.hades:
        compile_hades(args.out, fields, banks, args.hades, anchor, args.game)
        package = args.out / 'steam'
        published = sections(read(args.out / 'dali_resgate_textos.txt'))
        ids = {bank: set(map(int, re.findall(r'(?m)^#HW text (\d+)\b', text))) for bank, text in published.items()}
        check_package(package, args.game, fields, ids)
        write_root_art(package)


if __name__ == '__main__':
    main()
