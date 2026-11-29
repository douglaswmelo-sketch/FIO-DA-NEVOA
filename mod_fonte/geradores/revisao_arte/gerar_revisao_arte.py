"""Empacota os ícones e a camada de oclusão da passarela para a Steam."""

import argparse
from pathlib import Path
import shutil
import subprocess
import sys

from passarela.oclusao_passarela import patch_bridge_visibility, write_bridge_layers


LANGUAGES = {'us', 'uk', 'jp', 'gr', 'fr', 'it', 'es'}
FIELD_EVENTS = Path('StreamingAssets/assets/resources/commonasset/eventengine/eventbinary/field')


def compile_field(base: Path, game: Path, hades: Path, out: Path) -> Path:
    out.mkdir(parents=True, exist_ok=False)
    source = patch_bridge_visibility((base / 'campo-255.txt').read_text(encoding='utf-8-sig'))
    script = out / 'campo-255.txt'
    script.write_text(source, encoding='utf-8', newline='\n')
    for filename in ('ScriptAPI.txt', 'HadesWorkshop.conf'):
        shutil.copyfile(base / filename, out / filename)
    package = out / 'steam'
    checked = out / 'checked_campos.txt'
    command = out / 'commands.txt'
    log = out / 'hades.log'
    command.write_text('\n'.join((
        'config exit_on_stop true',
        'config error_stop true',
        'config warning_stop false',
        'config steam_language_save 127',
        f'open "{(game / "FF9_Launcher.exe").as_posix()}"',
        'load field',
        f'import script "{script.as_posix()}"',
        f'export script field "{checked.as_posix()}" 255',
        f'save steam "{package.as_posix()}" asset field',
        'exit',
        '',
    )), encoding='utf-8')
    result = subprocess.run([str(hades), '-i', str(command), '-o', str(log)], cwd=out,
                            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0), timeout=160)
    output = log.read_text(encoding='utf-8-sig')
    if result.returncode or 'importing scripts... done' not in output or 'generating a Steam mod folder... done' not in output:
        raise RuntimeError(output)
    exported = checked.read_text(encoding='utf-8-sig')
    if exported.count('ShowTile( 28,') != 3 or '#HW fileid 255' not in exported:
        raise RuntimeError('Hades não reexportou os três comandos do corrimão.')
    files = list((package / FIELD_EVENTS).glob('*/*.eb.bytes'))
    if len(files) != len(LANGUAGES) or {file.parent.name for file in files} != LANGUAGES:
        raise RuntimeError('A build precisa de um evento da floresta por variante de idioma.')
    print(output)
    return package


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--base', required=True, type=Path, help='Build ativa do Coração da Âncora')
    cli.add_argument('--game', required=True, type=Path)
    cli.add_argument('--hades', required=True, type=Path)
    cli.add_argument('--out', required=True, type=Path)
    cli.add_argument('--atlas', required=True, type=Path)
    cli.add_argument('--ponte', required=True, type=Path, help='PNG aprovado da passarela')
    args = cli.parse_args()
    game, out = args.game.resolve(strict=True), args.out.resolve()
    if out.is_relative_to(game):
        cli.error('Gere o pacote fora da instalação Steam')
    for parent in Path(__file__).resolve().parents:
        found = [parent / name / 'arte' for name in ('progressao_elenco', 'progressao-elenco')
                 if (parent / name / 'arte/arte_elenco.py').is_file()]
        if found:
            sys.path.insert(0, str(found[0]))
            break
    from arte_elenco import write_equipment_art

    package = compile_field(args.base.resolve(), game, args.hades.resolve(), out)
    write_bridge_layers(package, args.ponte)
    write_equipment_art(package, args.atlas)


if __name__ == '__main__':
    main()
