"""Reconstrói e confere a edição vigente de O Fio da Névoa."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / 'mod_fonte' / 'edicao_vigente'
sys.path.insert(0, str(HERE.parent / 'edicao_teste'))
import pacote_steam as pacote


def load_manifest() -> dict:
    manifest = json.loads((SOURCE / 'manifesto.json').read_text(encoding='utf-8'))
    pacote.validate_manifest(manifest)
    return manifest


def verify(root: Path, manifest: dict, *, strict: bool) -> int:
    names = set(manifest['order'])
    if strict and {path.name for path in root.iterdir()} != names:
        raise ValueError('A pasta reconstruída diverge da lista de camadas do manifesto.')
    total = 0
    for name in manifest['order']:
        expected = {path.casefold(): digest for path, digest in manifest['files'][name].items()}
        files = pacote.files_in(root / name)
        actual = {path.casefold(): digest for path, digest in files.items()}
        if len(files) != len(actual):
            raise ValueError(f'{name}: há caminhos que só diferem em maiúsculas e minúsculas.')
        differences = sorted(path for path in expected.keys() | actual.keys()
                             if expected.get(path) != actual.get(path))
        if differences:
            examples = ', '.join(differences[:5])
            raise ValueError(f'{name}: {len(differences)} arquivo(s) divergente(s). {examples}')
        total += len(expected)
    configuration = root / 'Memoria.ini'
    if configuration.is_file():
        ini = configuration.read_bytes()
        if any(pacote.own_layers(pacote.setting(ini, key)[2]) != manifest['order'] for key in pacote.LISTS):
            raise ValueError('A ordem das camadas no Memoria.ini diverge do manifesto.')
        for key in (b'MergeScripts', b'NoRandomEncounter'):
            value = pacote.setting(ini, key)[2].split(b';', 1)[0].split(b'#', 1)[0].strip()
            if value != b'0':
                raise ValueError(f'O Memoria.ini precisa manter {key.decode()} = 0.')
    print(f'{len(names)} camadas e {total} arquivos conferidos por SHA-256.', flush=True)
    return total


def run(script: Path, *args: str | Path) -> None:
    subprocess.run([sys.executable, str(script), *(str(arg) for arg in args)], check=True)


def build(args: argparse.Namespace, manifest: dict) -> None:
    game = pacote.validate_game(args.steam)
    output = args.saida.resolve()
    if output.is_relative_to(game) or output.is_relative_to(ROOT):
        raise ValueError('Use uma pasta de saída nova, fora da Steam e do checkout.')
    if output.exists():
        raise FileExistsError(output)
    archive = args.zip.resolve() if args.zip else None
    if archive and (archive.is_relative_to(game) or archive.is_relative_to(output)):
        raise ValueError('Salve o ZIP fora da Steam e da pasta de saída.')
    if archive and archive.exists():
        raise FileExistsError(archive)

    with tempfile.TemporaryDirectory(dir=output.parent, prefix='fio-') as work:
        stage = Path(work) / 'mods'
        stage.mkdir()
        run(HERE / 'eventos.py', '--steam', game, '--saida', stage)
        run(ROOT / 'mod_fonte' / 'textos' / 'finais' / 'reconstruir.py',
            '--jogo', game, '--saida', stage)
        run(SOURCE / 'recursos' / 'reconstruir_recursos.py',
            '--repo', ROOT, '--jogo', game, '--saida', stage,
            '--fbx-vivi', args.fbx_vivi.resolve(strict=True),
            '--atlas-floresta', args.atlas_floresta.resolve(strict=True))
        verify(stage, manifest, strict=True)
        if archive:
            roots = {name: stage / name for name in manifest['order']}
            pacote.write_archive(archive, ROOT / 'docs' / 'EDICAO_TESTE_STEAM.md', roots, manifest)
            print(f'Pacote: {archive}')
        os.rename(stage, output)
    print(f'Camadas reconstruídas em {output}')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest='action', required=True)
    reconstruct = actions.add_parser('montar', help='reconstrói em uma pasta nova')
    reconstruct.add_argument('--steam', type=Path, required=True)
    reconstruct.add_argument('--saida', type=Path, required=True)
    reconstruct.add_argument('--fbx-vivi', type=Path, required=True)
    reconstruct.add_argument('--atlas-floresta', type=Path, required=True)
    reconstruct.add_argument('--zip', type=Path)
    verify_only = actions.add_parser('verificar', help='confere camadas prontas ou instaladas')
    verify_only.add_argument('--pasta', type=Path, required=True)
    args = parser.parse_args()
    try:
        manifest = load_manifest()
        if args.action == 'montar':
            build(args, manifest)
        else:
            verify(args.pasta.resolve(strict=True), manifest, strict=False)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
