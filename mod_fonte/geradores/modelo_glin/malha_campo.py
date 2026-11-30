"""Aplica as proporções de Glin ao FBX local, preservando os clipes e rig."""

import argparse
from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass
from itertools import accumulate
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import zlib

from compilar_campos_glin import MODELO_GLIN


SOURCE = Path('OFioDaNevoa/StreamingAssets/assets/resources/Models/2/662')
TARGET = Path(f'StreamingAssets/assets/resources/Models/2/{MODELO_GLIN}')
HEADER = b'Kaydara FBX Binary  \x00\x1a\x00'
META = struct.Struct('<QQQB')
TAMANHOS = {b'Y': 'h', b'I': 'i', b'L': 'q', b'F': 'f', b'D': 'd', b'C': 'B'}
ARRAYS = {b'd': 'd', b'i': 'i', b'f': 'f'}
OSSOS_CAMPO_PARA_BATALHA = {
    1: 17, 3: 27, 4: 22, 5: 19, 6: 20, 7: 21, 9: 23, 10: 24,
    11: 25, 12: 1, 13: 12, 14: 3, 15: 4, 16: 5, 18: 6, 19: 7,
    20: 11, 21: 10, 22: 8, 23: 9, 25: 13, 26: 14, 27: 15,
}


@dataclass(frozen=True)
class Node:
    start: int
    end: int
    name: bytes
    properties: int
    children: int
    prop_count: int


def siblings(data: bytes, pos: int):
    while True:
        end, count, total, width = META.unpack_from(data, pos)
        if not end:
            break
        name_start = pos + META.size
        prop_start = name_start + width
        children = prop_start + total
        if not pos < children <= end <= len(data):
            raise ValueError('Offset inválido no FBX.')
        yield Node(pos, end, data[name_start:prop_start], prop_start, children, count)
        pos = end


def children(data: bytes, parent: Node):
    if parent.children < parent.end:
        yield from siblings(data, parent.children)


def walk(data: bytes, first: int):
    for node in siblings(data, first):
        yield node
        if node.children < node.end:
            yield from walk(data, node.children)


def props(data: bytes, node: Node):
    pos = node.properties
    for _ in range(node.prop_count):
        tag = data[pos:pos + 1]
        pos += 1
        if tag in TAMANHOS:
            dtype = '<' + TAMANHOS[tag]
            yield struct.unpack_from(dtype, data, pos)[0]
            pos += struct.calcsize(dtype)
        elif tag in (b'S', b'R'):
            size, = struct.unpack_from('<I', data, pos)
            pos += 4
            yield data[pos:pos + size]
            pos += size
        elif tag in ARRAYS:
            count, encoding, size = struct.unpack_from('<III', data, pos)
            pos += 12
            raw = data[pos:pos + size]
            if encoding == 1:
                raw = zlib.decompress(raw)
            elif encoding != 0:
                raise ValueError(f'Codificação de array FBX inválida: {encoding}.')
            yield struct.unpack(f'<{count}{ARRAYS[tag]}', raw)
            pos += size
        else:
            raise ValueError(f'Tipo de propriedade FBX inesperado: {tag!r}.')
    if pos != node.children:
        raise ValueError('O tamanho da propriedade não coincide com o cabeçalho FBX.')


def ler_geometria(data: bytes):
    top = {obj.name: obj for obj in siblings(data, 27)}
    defs = defaultdict(dict)
    for node in children(data, top[b'Objects']):
        if node.name in (b'Geometry', b'Model', b'Deformer'):
            ident, nome, tipo = props(data, node)
            defs[tipo][ident] = node, nome
    parents = defaultdict(set)
    for node in children(data, top[b'Connections']):
        link, obj, parent, *_ = props(data, node)
        if link == b'OO':
            parents[parent].add(obj)

    dados = []
    for facade, _ in defs[b'Mesh'].values():
        if facade.name != b'Geometry':
            continue
        ident, *_ = props(data, facade)
        vertices_no = next(node for node in children(data, facade) if node.name == b'Vertices')
        vertices, = props(data, vertices_no)
        skin, = defs[b'Skin'].keys() & parents[ident]
        pesos = [[] for _ in range(len(vertices) // 3)]
        for cluster in sorted(defs[b'Cluster'].keys() & parents[skin]):
            joint, = defs[b'LimbNode'].keys() & parents[cluster]
            joint_name = defs[b'LimbNode'][joint][1].split(b'\0', 1)[0]
            cluster_node = defs[b'Cluster'][cluster][0]
            elements = {node.name: node for node in children(data, cluster_node)}
            if b'Indexes' not in elements:
                continue
            nome_osso = int(joint_name[4:])
            remap = f'bone{OSSOS_CAMPO_PARA_BATALHA[nome_osso]:03d}'.encode('ascii')
            indices, = props(data, elements[b'Indexes'])
            weights, = props(data, elements[b'Weights'])
            transform, = props(data, elements[b'TransformLink'])
            pivo = (transform[12], -transform[13], -transform[14])
            for index, weight in zip(indices, weights, strict=True):
                if weight > 0.0:
                    pesos[index].append((remap, *pivo, weight))
        if any(not 1 <= len(p) <= 4 or abs(1.0 - sum(k[-1] for k in p)) > 1e-6 for p in pesos):
            raise ValueError('Pesos de skin inesperados na malha de campo de Glin.')
        dados.append((vertices_no, vertices, pesos))
    if sorted(len(vertices) // 3 for _, vertices, _ in dados) != [376, 1434]:
        raise ValueError('A malha de campo difere dos dois meshes do modelo aprovado.')
    return dados


def remodelar(data: bytes, runner: Path) -> bytes:
    if not data.startswith(HEADER) or struct.unpack_from('<I', data, len(HEADER))[0] != 7700:
        raise ValueError('Use a versão FBX 7700 fornecida na pasta de Glin.')
    geometrias = ler_geometria(data)
    mudancas = []
    with tempfile.TemporaryDirectory() as pasta:
        temporario = Path(pasta)
        for node, vertices, pesos in geometrias:
            entrada = temporario / 'vertices.bin'
            saida = temporario / 'remodelado.bin'
            with entrada.open('wb') as arquivo:
                for vertice, influencias in zip(zip(*[iter(vertices)] * 3, strict=True), pesos, strict=True):
                    arquivo.write(struct.pack('<3f', *vertice))
                    for nome, *valores in influencias + [(b'', 0., 0., 0., 0.)] * (4 - len(influencias)):
                        arquivo.write(struct.pack('<B', len(nome)) + nome + struct.pack('<4f', *valores))
            if saida.exists():
                saida.unlink()
            subprocess.run([str(runner), str(entrada), str(saida)], check=True, timeout=30)
            fila = struct.unpack(f'<{len(vertices)}f', saida.read_bytes())
            if max(abs(x - y) for x, y in zip(vertices, fila, strict=True)) < 5.0:
                raise ValueError('O utilitário não modificou a silhueta de Glin.')
            pacote = zlib.compress(struct.pack(f'<{len(fila)}d', *fila))
            valor = b'd' + struct.pack('<III', len(fila), 1, len(pacote)) + pacote
            mudancas.append((node, valor))
    mudancas.sort(key=lambda atualizacao: atualizacao[0].start)
    return gravar_vertices(data, mudancas)


def gravar_vertices(data: bytes, mudancas: list[tuple[Node, bytes]]) -> bytes:
    novo = bytearray()
    old_cursor = 0
    for node, valor in mudancas:
        novo.extend(data[old_cursor:node.properties])
        novo.extend(valor)
        old_cursor = node.children
    novo.extend(data[old_cursor:])
    termina_prop = [node.children for node, _ in mudancas]
    soma_delta = [0, *accumulate(len(valor) - (node.children - node.properties) for node, valor in mudancas)]

    def delta(offset: int) -> int:
        return soma_delta[bisect_right(termina_prop, offset)]

    tamanho = {node.start: len(valor) for node, valor in mudancas}
    for node in walk(data, 27):
        novo_inicio = node.start + delta(node.start)
        struct.pack_into('<Q', novo, novo_inicio, node.end + delta(node.end))
        if node.start in tamanho:
            struct.pack_into('<Q', novo, novo_inicio + 16, tamanho[node.start])

    pos_foot = list(siblings(data, 27))[-1].end + META.size
    old_version_pos = len(data) - 140
    if (data[old_version_pos:old_version_pos + 4] != struct.pack('<I', 7700) or
            any(data[pos_foot + 20:old_version_pos])):
        raise ValueError('Rodapé da versão FBX 7700 não reconhecido.')
    novo_foot_base = pos_foot + delta(pos_foot) + 20
    padding = (old_version_pos - novo_foot_base) % 16 or 16
    return bytes(novo[:novo_foot_base]) + b'\x00' * padding + data[old_version_pos:]


def gerar(game: Path, pacote: Path, runner: Path) -> Path:
    origem = game / SOURCE
    destino = pacote / TARGET
    destino.mkdir(parents=True, exist_ok=False)
    saida = destino / f'{MODELO_GLIN}.fbx'
    saida.write_bytes(remodelar((origem / '662.fbx').read_bytes(), runner.resolve(strict=True)))
    for textura in ('8_0.png', '8_1.png'):
        shutil.copyfile(origem / textura, destino / textura)
    return saida


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ('game', 'pacote', 'runner'):
        parser.add_argument('--' + flag, type=Path, required=True)
    args = parser.parse_args()
    print(gerar(args.game.resolve(), args.pacote.resolve(), args.runner.resolve()))
