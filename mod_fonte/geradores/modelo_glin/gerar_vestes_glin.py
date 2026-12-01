"""Monta o traje creme e vermelho de Glin para campo e batalha."""

import argparse
from pathlib import Path

from gerar_modelo_glin import NAME as MODELO, build_vertices_runner, write_battle
from malha_campo import gerar
from vestes_campo import editar


NAME = 'OFioDaNevoaVestesGlin'
DESCRIPTION = f'''<Mod>
    <Name>O Fio da Névoa - Vestes de Glin</Name>
    <InstallationPath>{NAME}</InstallationPath>
    <Description>Túnica creme e vermelha de Glin em campo e em batalha.</Description>
</Mod>
'''


def build(game: Path, out: Path) -> None:
    if out.exists() or out.is_relative_to(game):
        raise ValueError('Use uma pasta de saída nova fora da instalação Steam.')
    alias = game / MODELO / 'DictionaryPatch.txt'
    if not alias.is_file() or '3DModel 14950 GEO_MAIN_F0_GLIN' not in alias.read_text(encoding='utf-8-sig').splitlines():
        raise ValueError('A camada de campo do modelo de Glin precisa estar instalada.')

    package = out / 'steam'
    write_battle(package, game, NAME, DESCRIPTION)
    runner = build_vertices_runner(game, out)
    mesh = gerar(game, out / 'forma', runner)
    editar(game, package, mesh)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    build(args.game.resolve(strict=True), args.out.resolve())
