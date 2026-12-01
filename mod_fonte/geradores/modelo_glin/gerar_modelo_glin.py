"""Monta a camada do modelo de Glin e o gancho de batalha do Fio da Névoa."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys


NAME = 'OFioDaNevoaModeloGlin'
DESCRIPTION = f'''<Mod>
    <Name>O Fio da Névoa - Modelo de Glin</Name>
    <InstallationPath>{NAME}</InstallationPath>
    <Description>Silhueta e trajes de Glin inspirados no retrato do projeto.</Description>
</Mod>
'''


def write_battle(package: Path, game: Path, name: str = NAME, description: str = DESCRIPTION) -> None:
    generators = Path(__file__).resolve().parents[1]
    source = generators / 'edicao_teste'
    sys.path[:0] = [str(generators / 'resgate_iifa'), str(source)]
    from batalhas_loja.chefes_e_estoque import compile_battle_names
    from glin.visual_glin import escrever_visual_glin

    art = source / 'glin'
    compile_battle_names(package, game, name, art / 'ArteBatalhaGlin.cs', art / 'FormaGlin.cs')
    escrever_visual_glin(game, package)
    (package / 'ModDescription.xml').write_text(description, encoding='utf-8')


def build_vertices_runner(game: Path, out: Path) -> Path:
    source = Path(__file__).resolve().parent
    forma = source.parent / 'edicao_teste/glin/FormaGlin.cs'
    managed = game / 'x64/FF9_Data/Managed'
    csc = Path(os.environ.get('WINDIR', r'C:\Windows')) / 'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
    tool = out / 'remodelar'
    tool.mkdir()
    runner = tool / 'RemodelarVertices.exe'
    unity = managed / 'UnityEngine.dll'
    shutil.copyfile(unity, tool / unity.name)
    subprocess.run([str(csc), '/nologo', '/codepage:65001', '/optimize+', '/target:exe', '/out:' + str(runner),
                    '/reference:' + str(unity), str(source / 'RemodelarVertices.cs'), str(forma)],
                   check=True, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    return runner


def write_field(package: Path, game: Path, work: Path, hades: Path, out: Path) -> None:
    from compilar_campos_glin import compilar_campos
    from eventos_modelo_glin import escrever_eventos
    from malha_campo import gerar

    runner = build_vertices_runner(game, out)
    prova = out / 'prova-campo'
    compilar_campos(work, game, hades, out / 'hades', prova)
    escrever_eventos(game, prova, package, NAME)
    gerar(game, package, runner)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--work', type=Path)
    parser.add_argument('--hades', type=Path)
    args = parser.parse_args()
    game, out = args.game.resolve(strict=True), args.out.resolve()
    if out.exists() or out.is_relative_to(game):
        raise ValueError('Use uma pasta de saída nova fora da instalação Steam.')
    if bool(args.work) != bool(args.hades):
        parser.error('Use --work e --hades juntos para montar também os campos.')
    package = out / 'steam'
    write_battle(package, game)
    if args.work:
        write_field(package, game, args.work.resolve(strict=True), args.hades.resolve(strict=True), out)
