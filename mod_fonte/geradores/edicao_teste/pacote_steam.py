"""Empacota e instala uma edição de teste de O Fio da Névoa no Memoria."""

import argparse
import hashlib
import json
import os
import re
import shutil
import tempfile
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


PREFIX = 'OFioDaNevoa'
MANIFEST = 'manifesto.json'
MODS = 'mods'
GUIDE_PAGES = ('roteiros/TESTE_CAMPANHA_COMPLETA.md', 'roteiros/ESTADO_EDICAO_TESTE.md')
LISTS = (b'FolderNames', b'Priorities')
MOD_NAME = re.compile(r'OFioDaNevoa[A-Za-z0-9]*\Z')
DIGEST = re.compile(r'[0-9a-f]{64}\Z')


def sha256(file: Path) -> str:
    result = hashlib.sha256()
    with file.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            result.update(chunk)
    return result.hexdigest()


def setting(ini: bytes, key: bytes) -> re.Match[bytes]:
    matches = list(re.finditer(rb'(?m)^([ \t]*' + key + rb'[ \t]*=[ \t]*)([^\r\n]*)', ini))
    if len(matches) != 1:
        raise ValueError(f'Confira a entrada {key.decode()} no Memoria.ini.')
    return matches[0]


def names(value: bytes) -> list[bytes]:
    if value.strip() and not re.fullmatch(rb'[ \t]*"[^"\r\n]*"(?:[ \t]*,[ \t]*"[^"\r\n]*")*[ \t]*', value):
        raise ValueError('O Memoria.ini contém uma lista de mods em formato inesperado.')
    return re.findall(rb'"([^"\r\n]+)"', value)


def own_layers(value: bytes) -> list[str]:
    return [name.decode('ascii') for name in names(value) if name.startswith(PREFIX.encode('ascii'))]


def updated_ini(original: bytes, order: list[str]) -> bytes:
    result = original
    preferred = [name.encode('ascii') for name in order]
    for key in LISTS:
        entry = setting(result, key)
        other = [name for name in names(entry[2]) if not name.startswith(PREFIX.encode('ascii'))]
        value = b', '.join(b'"' + name + b'"' for name in preferred + other)
        result = result[:entry.start(2)] + value + result[entry.end(2):]
    for key in (b'MergeScripts', b'NoRandomEncounter'):
        entry = setting(result, key)
        value = re.sub(rb'^[01](?=[ \t]*(?:[;#].*)?$)', b'0', entry[2])
        if not re.match(rb'^0(?=[ \t]*(?:[;#].*)?$)', value):
            raise ValueError(f'Confira o valor de {key.decode()} no Memoria.ini.')
        result = result[:entry.start(2)] + value + result[entry.end(2):]
    return result


def validate_game(game: Path) -> Path:
    game = game.resolve(strict=True)
    if not (game / 'FF9_Launcher.exe').is_file() or not (game / 'Memoria.ini').is_file():
        raise ValueError('Informe a pasta do FFIX Steam com o Memoria instalado.')
    return game


def files_in(layer: Path) -> dict[str, str]:
    if not layer.is_dir() or layer.is_symlink() or layer.resolve() != layer:
        raise ValueError(f'Pasta de mod inválida: {layer}')
    entries = {}
    for member in sorted(layer.rglob('*')):
        if member.is_symlink() or member.resolve() != member:
            raise ValueError(f'Link encontrado em uma pasta do mod: {member}')
        if member.is_file():
            entries[member.relative_to(layer).as_posix()] = sha256(member)
    if not entries:
        raise ValueError(f'A pasta de mod está vazia: {layer}')
    return entries


def safe_path(relative: str) -> PurePosixPath:
    path = PurePosixPath(relative)
    if (not path.parts or relative != path.as_posix() or path.is_absolute() or
            any(part in {'.', '..'} or re.search(r'[\\:\x00-\x1f]', part) for part in path.parts)):
        raise ValueError(f'Caminho inválido no pacote: {relative!r}')
    return path


def validate_manifest(manifest: dict) -> list[str]:
    if manifest['format'] != 1 or not re.fullmatch(r'[A-Za-z0-9.-]+', manifest['version']):
        raise ValueError('Versão de manifesto desconhecida.')
    order = manifest['order']
    if not order or set(order) != manifest['files'].keys() or len(set(order)) != len(order):
        raise ValueError('A ordem das pastas não combina com o manifesto.')
    for name in order:
        entries = manifest['files'][name]
        if not MOD_NAME.fullmatch(name) or not entries or len({p.casefold() for p in entries}) != len(entries):
            raise ValueError(f'Pasta inválida no manifesto: {name!r}')
        for path, digest in entries.items():
            safe_path(path)
            if not DIGEST.fullmatch(digest):
                raise ValueError(f'Hash inválido em {path}.')
    return order


def zip_write(package: ZipFile, relative: str, value: Path | bytes) -> None:
    entry = ZipInfo(relative)
    entry.compress_type = ZIP_DEFLATED
    with package.open(entry, 'w') as output:
        if isinstance(value, bytes):
            output.write(value)
        else:
            with value.open('rb') as source:
                shutil.copyfileobj(source, output)


def write_archive(destination: Path, guide: Path, roots: dict[str, Path], manifest: dict) -> None:
    validate_manifest(manifest)
    if destination.exists():
        raise FileExistsError(destination)
    source_code = Path(__file__).resolve()
    with tempfile.TemporaryDirectory(dir=destination.parent, prefix='.fio-pacote-') as temp:
        archive = Path(temp) / destination.name
        with ZipFile(archive, 'x') as package:
            zip_write(package, MANIFEST, (json.dumps(manifest, ensure_ascii=True, indent=2) + '\n').encode('utf-8'))
            zip_write(package, 'pacote_steam.py', source_code)
            zip_write(package, 'LEIA-ME.md', guide)
            for page in GUIDE_PAGES:
                zip_write(package, page, guide.parent / page)
            for name, files in manifest['files'].items():
                for relative in files:
                    zip_write(package, f'{MODS}/{name}/{relative}', roots[name] / relative)
        os.rename(archive, destination)


def export(game: Path, destination: Path, version: str, guide: Path, first: Path | None = None) -> None:
    game = validate_game(game)
    original = (game / 'Memoria.ini').read_bytes()
    order = own_layers(setting(original, b'FolderNames')[2])
    if order != own_layers(setting(original, b'Priorities')[2]):
        raise ValueError('FolderNames e Priorities divergem na ordem da campanha.')
    roots = {name: game / name for name in order}
    if first is not None:
        first = first.resolve(strict=True)
        if first.name in roots:
            raise ValueError('O complemento da edição já está ativo na origem.')
        order.insert(0, first.name)
        roots[first.name] = first
    manifest = {'format': 1, 'version': version, 'order': order,
                'files': {name: files_in(roots[name]) for name in order}}
    write_archive(destination, guide, roots, manifest)


def extract_layer(package: ZipFile, name: str, expected: dict[str, str], target: Path) -> None:
    for relative in expected:
        output = target.joinpath(*safe_path(relative).parts)
        output.parent.mkdir(parents=True, exist_ok=True)
        with package.open(f'{MODS}/{name}/{relative}') as source, output.open('xb') as dest:
            shutil.copyfileobj(source, dest)
    if files_in(target) != expected:
        raise ValueError(f'A camada {name} diverge do manifesto.')


def install(archive: Path, game: Path) -> None:
    game = validate_game(game)
    config = game / 'Memoria.ini'
    original = config.read_bytes()
    with ZipFile(archive) as package:
        manifest = json.loads(package.read(MANIFEST))
        order = validate_manifest(manifest)
        revised = updated_ini(original, order)
        entries = package.namelist()
        if len(entries) != len(set(entries)):
            raise ValueError('O ZIP contém entradas duplicadas.')
        missing = []
        for name in order:
            dest = game / name
            if dest.exists():
                if files_in(dest) != manifest['files'][name]:
                    raise ValueError(f'{name} contém arquivos de outra versão. Use um perfil separado para testar.')
            else:
                missing.append(name)
        with tempfile.TemporaryDirectory(dir=game, prefix='.fio-instalacao-') as temp:
            staging = Path(temp)
            for name in missing:
                layer = staging / name
                layer.mkdir()
                extract_layer(package, name, manifest['files'][name], layer)
            if config.read_bytes() != original:
                raise RuntimeError('O Memoria.ini mudou enquanto a edição era preparada.')
            for name in missing:
                dest = game / name
                if dest.parent != game or dest.exists():
                    raise RuntimeError(f'O destino {name} mudou durante a instalação.')
                os.rename(staging / name, dest)
            if revised != original:
                backup = game / f'Memoria.ini.pre-fio-{manifest["version"]}'
                if not backup.exists():
                    with backup.open('xb') as output:
                        output.write(original)
                next_config = staging / 'Memoria.ini'
                next_config.write_bytes(revised)
                if config.read_bytes() != original:
                    raise RuntimeError('O Memoria.ini mudou durante a instalação.')
                os.replace(next_config, config)
    actual = config.read_bytes()
    if actual != revised or any(own_layers(setting(actual, key)[2]) != order for key in LISTS):
        raise RuntimeError('A ordem de mods instalada divergiu do manifesto.')
    count = sum(len(files) for files in manifest['files'].values())
    print(f'{manifest["version"]}: {len(order)} camadas e {count} arquivos conferidos.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    exporter = commands.add_parser('exportar')
    exporter.add_argument('--game', type=Path, required=True)
    exporter.add_argument('--out', type=Path, required=True)
    exporter.add_argument('--version', required=True)
    exporter.add_argument('--guide', type=Path, required=True)
    exporter.add_argument('--first', type=Path)
    installer = commands.add_parser('instalar')
    installer.add_argument('--archive', type=Path, required=True)
    installer.add_argument('--game', type=Path, required=True)
    args = parser.parse_args()
    if args.command == 'exportar':
        export(args.game, args.out, args.version, args.guide, args.first)
    else:
        install(args.archive, args.game)
