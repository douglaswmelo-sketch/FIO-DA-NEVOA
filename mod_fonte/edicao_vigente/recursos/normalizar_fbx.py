"""Reaplica os metadados da edição a uma exportação equivalente do Hades."""

import base64
from pathlib import Path
import struct
import sys
import zlib


def _identificadores(dados: bytes, raiz: dict, children) -> list[int]:
    nos = [no for no in children(dados, raiz[b'Documents']) if no.name == b'Document']
    nos.extend(children(dados, raiz[b'Objects']))
    if any(dados[no.properties:no.properties + 1] != b'L' for no in nos):
        raise ValueError('Identificador de objeto FBX fora do padrão do Hades.')
    return [struct.unpack_from('<q', dados, no.properties + 1)[0] for no in nos]


def _conexoes(dados: bytes, raiz: dict, mapa: dict[int, int], children) -> bytearray:
    """Remapeia IDs dos objetos e das conexões sem tocar nas curvas de animação."""
    saida = bytearray(dados)
    nos = [no for no in children(dados, raiz[b'Documents']) if no.name == b'Document']
    nos.extend(children(dados, raiz[b'Objects']))
    for no in nos:
        identificador, = struct.unpack_from('<q', dados, no.properties + 1)
        struct.pack_into('<q', saida, no.properties + 1, mapa[identificador])
    for no in children(dados, raiz[b'Connections']):
        if no.name != b'C' or dados[no.properties:no.properties + 1] != b'S':
            raise ValueError('Conexão FBX fora do padrão do Hades.')
        tamanho, = struct.unpack_from('<I', dados, no.properties + 1)
        pos = no.properties + 5 + tamanho
        for _ in range(2):
            if dados[pos:pos + 1] != b'L':
                raise ValueError('Identificador de conexão FBX fora do padrão do Hades.')
            identificador, = struct.unpack_from('<q', dados, pos + 1)
            if identificador:
                struct.pack_into('<q', saida, pos + 1, mapa[identificador])
            pos += 9
    return saida


def normalizar_fbx(dados: bytes, metadados: dict, repo: Path) -> bytes:
    sys.path.insert(0, str(repo / 'mod_fonte/geradores/modelo_glin'))
    try:
        from malha_campo import HEADER, META, children, gravar_vertices, props, siblings
    finally:
        sys.path.pop(0)

    if not dados.startswith(HEADER) or struct.unpack_from('<I', dados, len(HEADER))[0] != 7700:
        raise ValueError('Use o FBX binário 7700 exportado pelo Hades Workshop 0.52.')

    raiz = {no.name: no for no in siblings(dados, 27)}
    cabecalho = {no.name: no for no in children(dados, raiz[b'FBXHeaderExtension'])}
    data = {no.name: no for no in children(dados, cabecalho[b'CreationTimeStamp'])}
    cena = {no.name: no for no in children(dados, cabecalho[b'SceneInfo'])}
    muda = {('raiz', chave.decode('ascii')): raiz[chave] for chave in (b'FileId', b'CreationTime')}
    for chave in (b'Year', b'Month', b'Day', b'Hour', b'Minute', b'Second', b'Millisecond'):
        muda['data', chave.decode('ascii')] = data[chave]
    for no in children(dados, cena[b'Properties70']):
        if no.name == b'P':
            nome = next(props(dados, no))
            if nome in (b'DocumentUrl', b'SrcDocumentUrl'):
                muda['cena', nome.decode('ascii')] = no
    alteracoes = [(no, base64.b64decode(metadados['propriedades'][secao][nome], validate=True))
                  for (secao, nome), no in muda.items()]
    alteracoes.sort(key=lambda item: item[0].start)

    if 'identificadores_objetos' in metadados:
        originais = zlib.decompress(base64.b64decode(metadados['identificadores_objetos'], validate=True))
        atuais = _identificadores(dados, raiz, children)
        if len(originais) != len(atuais) * 8 or len(atuais) != len(set(atuais)):
            raise ValueError('O conjunto de objetos FBX não corresponde à edição de referência.')
        ordenados = struct.unpack(f'<{len(atuais)}q', originais)
        dados = _conexoes(dados, raiz, dict(zip(atuais, ordenados, strict=True)), children)

    resultado = bytearray(gravar_vertices(dados, alteracoes))
    pos_rodape = list(siblings(resultado, 27))[-1].end + META.size
    assinatura = base64.b64decode(metadados['identificador_rodape'], validate=True)
    if len(assinatura) != 16:
        raise ValueError('Identificador de rodapé FBX inválido.')
    resultado[pos_rodape:pos_rodape + 16] = assinatura
    return bytes(resultado)
