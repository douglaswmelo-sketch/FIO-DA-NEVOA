"""Compila as correções de continuidade dos campos da campanha."""

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

from ato1 import caverna_limpa
from ato3 import atos_finais
import vila_inicio


NAME = 'OFioDaNevoaRevisaoCampanha'
STORY_SOURCES = {
    311: ('ponte-burmecia', 'build-04'),
    402: ('restante-historia', 'build-02'),
    1450: ('progressao-elenco', 'build-02'),
    1451: ('restante-historia', 'build-02'),
    1455: ('progressao-elenco', 'build-02'),
    1456: ('progressao-elenco', 'build-02'),
    2456: ('resgate-iifa', 'build-01'),
}
MOOGLES = (300, 306, 2456)
EVENT_ROOT = Path('StreamingAssets/assets/resources/commonasset/eventengine/eventbinary/field')
WORLD_ROOT = EVENT_ROOT.with_name('world')


def previous_tool(work: Path, name: str) -> Path:
    tracked = Path(__file__).resolve().parents[1] / name.replace('-', '_')
    return tracked if tracked.is_dir() else work / name


def read_field(work: Path, base: Path, field: int) -> str:
    if field in STORY_SOURCES:
        layer, version = STORY_SOURCES[field]
        source = work / layer / version / f'campo-{field}.txt'
    else:
        source = base / f'field_{field}.txt'
    return source.read_text(encoding='utf-8-sig')


def check_package(package: Path, game: Path, count: int, banks: dict[int, set[int]]) -> None:
    from realce_npcs import LANGUAGES, TEXT_ROOT, _active_mods, _parse_mes

    events = package / EVENT_ROOT
    event_names = {file.name for file in (events / 'us').glob('*.eb.bytes')}
    if len(event_names) != count:
        raise ValueError('A edição compilou uma quantidade inesperada de campos.')
    for locale in LANGUAGES:
        if {file.name for file in (events / locale).glob('*.eb.bytes')} != event_names:
            raise ValueError(f'Os campos compilados divergem na variante {locale}.')
    layers = [layer for layer in _active_mods(game) if layer.name != NAME]
    for locale in LANGUAGES:
        for bank, ids in banks.items():
            relative = TEXT_ROOT / locale / 'field' / f'{bank}.mes'
            output = package / relative
            compiled = _parse_mes(output.read_text(encoding='utf-8-sig'), output)
            if compiled.keys() != ids:
                raise ValueError(f'Mensagens ausentes ou extras em {output}.')
            for layer in layers:
                other = layer / relative
                if other.is_file():
                    old = _parse_mes(other.read_text(encoding='utf-8-sig'), other)
                    if overlap := ids & old.keys():
                        raise ValueError(f'Os IDs {sorted(overlap)} já estão em {other}.')


def compile_world(out: Path, world: Path, ids: tuple[int, ...], hades: Path, game: Path) -> None:
    from realce_npcs import LANGUAGES

    world_dir, package = out / 'world-proof', out / 'steam'
    world_dir.mkdir()
    for name in ('ScriptAPI.txt', 'HadesWorkshop.conf'):
        shutil.copyfile(out / name, world_dir / name)
    commands = '\n'.join((
        'config exit_on_stop true', 'config error_stop true', 'config warning_stop false',
        'config steam_language_save 127', f'open "{(game / "FF9_Launcher.exe").as_posix()}"',
        'load world', f'import script "{world.as_posix()}"',
        f'export script world "checked_mundo.txt" {" ".join(map(str, ids))}',
        'save steam "steam" csv asset world', 'exit', '',
    ))
    (world_dir / 'commands.txt').write_text(commands, encoding='utf-8')
    result = subprocess.run([str(hades.resolve()), '-i', 'commands.txt', '-o', 'hades.log'],
                            cwd=world_dir, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0), timeout=120)
    log = (world_dir / 'hades.log').read_text(encoding='utf-8-sig')
    print(log)
    if result.returncode or 'importing scripts... done' not in log or 'generating a Steam mod folder... done' not in log:
        raise RuntimeError('Falha ao compilar o mapa-múndi.')
    compiled = world_dir / 'steam' / WORLD_ROOT
    expected = {f'evt_world_world{field - 9000:02d}.eb.bytes' for field in ids}
    for locale in LANGUAGES:
        if {item.name for item in (compiled / locale).glob('*.eb.bytes')} != expected:
            raise ValueError(f'Os mapas-múndi compilados divergem na variante {locale}.')
    shutil.copytree(compiled, package / WORLD_ROOT)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work', type=Path, required=True, help='Diretório com as builds anteriores')
    parser.add_argument('--base', type=Path, required=True, help='mod_fonte/campos do projeto')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--hades', type=Path)
    parser.add_argument('--game', type=Path)
    args = parser.parse_args()
    if args.hades and not args.game:
        parser.error('--hades requer --game')
    if args.game and args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Gere os arquivos fora da instalação Steam')

    work = args.work.resolve()
    sys.path[:0] = [str(previous_tool(work, name)) for name in ('dali-resgate', 'resgate-iifa')]
    from gerar_dali_resgate import compile_hades, prepare, read, sections

    required = sorted(set(caverna_limpa.PATCHES) | set(MOOGLES) | set(vila_inicio.FIELDS) | set(atos_finais.FIELDS))
    fields = {field: read_field(work, args.base, field) for field in required}
    for field, patch in caverna_limpa.PATCHES.items():
        fields[field] = patch(fields[field])
    for field in MOOGLES:
        fields[field] = vila_inicio.patch_moogle_menu(fields[field])
    for patcher in (vila_inicio, atos_finais):
        for field in patcher.FIELDS:
            fields[field] = patcher.patch_field(fields[field], field)
    messages = (caverna_limpa.ice_text(), vila_inicio.field_text(), atos_finais.field_text())
    banks = prepare(args.out, fields, messages)
    world_source = work / 'travessia-random/build-01/checked_mundo.txt'
    world = caverna_limpa.patch_world(read(world_source))
    if sections(world).keys() != {9000}:
        raise ValueError('Esperado o mapa-múndi a pé da Travessia.')
    world_file = args.out.resolve() / 'mundo.txt'
    world_file.write_text(world, encoding='utf-8')

    if args.hades:
        config = work / 'restante-historia/build-02'
        compile_hades(args.out, fields, banks, args.hades, config, args.game)
        published = sections(read(args.out / 'dali_resgate_textos.txt'))
        ids = {bank: set(map(int, re.findall(r'(?m)^#HW text (\d+)\b', text))) for bank, text in published.items()}
        check_package(args.out / 'steam', args.game, len(fields), ids)
        compile_world(args.out.resolve(), world_file, (9000,), args.hades, args.game.resolve())


if __name__ == '__main__':
    main()
