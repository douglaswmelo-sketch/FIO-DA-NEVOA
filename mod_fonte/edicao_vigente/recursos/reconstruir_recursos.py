"""Remonta os recursos da edição fora da instalação do jogo."""

import argparse
import base64
import hashlib
import json
from pathlib import Path, PurePosixPath
import sys

from normalizar_fbx import normalizar_fbx


FONTES = Path(__file__).resolve().parent


def caminho_local(pasta: Path, nome: str) -> Path:
    relativo = PurePosixPath(nome)
    if relativo.is_absolute() or not relativo.parts or '..' in relativo.parts or '\\' in nome or ':' in nome:
        raise ValueError(f'Caminho inválido no inventário: {nome}')
    caminho = pasta.joinpath(*relativo.parts).resolve()
    if not caminho.is_relative_to(pasta):
        raise ValueError(f'Caminho fora da pasta esperada: {caminho}')
    return caminho


def verificar(entrada: dict, dados: bytes) -> None:
    sha = hashlib.sha256(dados).hexdigest()
    if len(dados) != entrada['bytes'] or sha != entrada['sha256']:
        raise ValueError(f"{entrada['arquivo']}: esperado SHA-256 {entrada['sha256']}, recebido {sha}.")


def aplicar_vestes(fbx: bytes, delta: Path, repo: Path, *, alinhar: bool = False) -> bytes:
    sys.path.insert(0, str(repo / 'mod_fonte/geradores/modelo_glin'))
    try:
        from alinhar_fbx import alinhar_fbx
        from malha_campo import gravar_vertices, ler_geometria
    finally:
        sys.path.pop(0)

    formatos = json.loads(delta.read_text(encoding='utf-8'))
    vertices = {no.start: no for no, _, _ in ler_geometria(fbx)}
    offsets = [entrada['offset'] for entrada in formatos]
    if offsets != sorted(vertices):
        raise ValueError(f'As malhas do modelo exportado não correspondem a {delta.name}.')
    mudancas = [(vertices[entrada['offset']], base64.b64decode(entrada['dados'], validate=True))
                for entrada in formatos]
    modelo = gravar_vertices(fbx, mudancas)
    return alinhar_fbx(modelo) if alinhar else modelo


def montar(repo: Path, jogo: Path, saida: Path, fbx: Path, atlas: Path) -> int:
    if not (jogo / 'FF9_Launcher.exe').is_file() or not (jogo / 'Memoria.ini').is_file():
        raise ValueError(f'Indique uma instalação Steam de FFIX com Memoria: {jogo}')
    if saida.is_relative_to(jogo) or saida.is_relative_to(repo):
        raise ValueError('Indique uma pasta de preparação fora do jogo e do repositório.')

    inventario = json.loads((FONTES / 'inventario.json').read_text(encoding='utf-8'))
    if inventario['versao'] != 1:
        raise ValueError('Versão de inventário incompatível.')
    externos = {'fbx_vivi': fbx.read_bytes(), 'atlas_floresta': atlas.read_bytes()}
    if hashlib.sha256(externos['fbx_vivi']).hexdigest() != inventario['exportacoes']['fbx_vivi']['sha256']:
        metadados = json.loads((FONTES / 'modelos/metadados_hades.json').read_text(encoding='utf-8'))
        externos['fbx_vivi'] = normalizar_fbx(externos['fbx_vivi'], metadados, repo)
    for nome, dados in externos.items():
        verificar(inventario['exportacoes'][nome], dados)

    origens = {'estatico': FONTES / 'estaticos', 'repo': repo}
    preparados = {}
    for entrada in inventario['arquivos']:
        destino = caminho_local(saida, entrada['arquivo'])
        tipo, origem = entrada['tipo'], entrada['origem']
        if tipo == 'exportacao':
            dados = externos[origem]
        elif tipo in ('vertices_editados', 'vertices_editados_alinhados'):
            dados = aplicar_vestes(externos['fbx_vivi'], caminho_local(FONTES, origem), repo,
                                  alinhar=tipo == 'vertices_editados_alinhados')
        else:
            dados = caminho_local(origens[tipo], origem).read_bytes()
        verificar(entrada, dados)
        if destino in preparados:
            raise ValueError(f'Destino repetido no inventário: {destino}')
        if destino.exists() and destino.read_bytes() != dados:
            raise FileExistsError(f'O destino já contém outra versão: {destino}')
        preparados[destino] = dados

    for destino, dados in preparados.items():
        if not destino.exists():
            destino.parent.mkdir(parents=True, exist_ok=True)
            with destino.open('xb') as arquivo:
                arquivo.write(dados)
    return len(preparados)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True, help='Raiz do checkout do Fio da Névoa')
    parser.add_argument('--jogo', type=Path, required=True, help='Raiz da instalação Steam com Memoria')
    parser.add_argument('--saida', type=Path, required=True, help='Pasta de preparação do pacote')
    parser.add_argument('--fbx-vivi', type=Path, required=True, help='Modelo 8.fbx exportado no Hades')
    parser.add_argument('--atlas-floresta', type=Path, required=True, help='Atlas do mapa 072 montado no Hades')
    args = parser.parse_args()
    try:
        quantidade = montar(args.repo.resolve(strict=True), args.jogo.resolve(strict=True), args.saida.resolve(),
                            args.fbx_vivi.resolve(strict=True), args.atlas_floresta.resolve(strict=True))
    except (KeyError, OSError, ValueError) as erro:
        parser.exit(1, f'{erro}\n')
    print(f'{quantidade} recursos conferidos e montados em {args.saida}.')


if __name__ == '__main__':
    main()
