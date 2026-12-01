"""Recompila os cinco plugins do mod e confere os binários distribuídos."""

import argparse
import os
from pathlib import Path
import re
import struct
import subprocess
import tempfile


RAIZ = Path(__file__).resolve().parent
GERADORES = 'mod_fonte/geradores'
CHEFES = 'edicao_teste/batalhas_loja/ApresentarChefes.cs'
ARTE = 'edicao_teste/glin/ArteBatalhaGlin.cs'
FORMA = 'edicao_teste/glin/FormaGlin.cs'
VESTES = 'f3f7deae993a2feaf3de2acfca7c711287da8a5d'
FONTES = {
    'RevisaoHistoria': (None, (CHEFES, ARTE, FORMA)),
    'VestesGlin': (VESTES, (CHEFES, ARTE, FORMA)),
    'ModeloGlin': ('b9aa71995ae3f02358f47bd6548459437275f5d6', (CHEFES, ARTE, FORMA)),
    'EdicaoTeste': ('0ea9af0c61c2bf84bbff86f355b2c1d8de8ae6ed', (CHEFES, ARTE)),
    'CoracaoAncora': (VESTES, ('dali_ancora/ApresentarVarmont.cs',)),
    'DueloDali': (VESTES, ('dali_duelo/ConversarScript.cs', 'dali_duelo/ZeroRestraintScript.cs')),
}
GUID_IMPLEMENTACAO = re.compile(rb'(?<=<PrivateImplementationDetails>\{)[0-9A-F]{8}(?:-[0-9A-F]{4}){3}-[0-9A-F]{12}(?=\})')


def normalizar_compilacao(dll: bytes) -> bytes:
    """Ignora os identificadores aleatórios da compilação do Framework 4.x."""
    pe, = struct.unpack_from('<I', dll, 0x3C)
    if dll[pe:pe + 4] != b'PE\0\0':
        raise ValueError('Assinatura PE inválida.')
    numero_secoes, = struct.unpack_from('<H', dll, pe + 6)
    tamanho_opcional, = struct.unpack_from('<H', dll, pe + 20)
    opcional = pe + 24
    if struct.unpack_from('<H', dll, opcional)[0] != 0x10B:
        raise ValueError('Esperada biblioteca PE32 do csc do .NET Framework.')
    secoes = [struct.unpack_from('<IIII', dll, opcional + tamanho_opcional + 40 * i + 8)
              for i in range(numero_secoes)]

    def offset(rva: int) -> int:
        for virt, endereco, bruto, pos in secoes:
            if endereco <= rva < endereco + max(virt, bruto):
                return pos + rva - endereco
        raise ValueError('Endereço RVA fora das seções do PE.')

    clr = offset(struct.unpack_from('<I', dll, opcional + 96 + 14 * 8)[0])
    meta = offset(struct.unpack_from('<I', dll, clr + 8)[0])
    if dll[meta:meta + 4] != b'BSJB':
        raise ValueError('Assinatura de metadados CLR inválida.')
    tamanho_versao, = struct.unpack_from('<I', dll, meta + 12)
    tabela = meta + 16 + tamanho_versao
    numero_fluxos, = struct.unpack_from('<H', dll, tabela + 2)
    cursor = tabela + 4
    fluxos = {}
    for _ in range(numero_fluxos):
        pos, tamanho = struct.unpack_from('<II', dll, cursor)
        fim_nome = dll.index(0, cursor + 8)
        fluxos[dll[cursor + 8:fim_nome]] = (meta + pos, tamanho)
        cursor = (fim_nome + 4) & ~3

    guid, tamanho_guid = fluxos[b'#GUID']
    if tamanho_guid != 16:
        raise ValueError('A DLL deve conter apenas um GUID de módulo.')
    strings, tamanho_strings = fluxos[b'#Strings']
    normalizada = bytearray(dll)
    normalizada[pe + 8:pe + 12] = bytes(4)
    normalizada[guid:guid + 16] = bytes(16)
    normalizada[strings:strings + tamanho_strings] = GUID_IMPLEMENTACAO.sub(
        b'0' * 36, dll[strings:strings + tamanho_strings])
    return bytes(normalizada)


def verificar_dlls(repo: Path, jogo: Path, temporario: Path) -> None:
    csc = Path(os.environ['WINDIR']) / 'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
    managed = jogo / 'x64/FF9_Data/Managed'
    dependencias = ('mscorlib.dll', 'System.dll', 'System.Core.dll', 'Assembly-CSharp.dll', 'UnityEngine.dll')
    referencias = [f'/reference:{managed / nome}' for nome in dependencias]
    for nome, (commit, arquivos) in FONTES.items():
        camada = 'OFioDaNevoa' + nome
        pasta = temporario / camada
        pasta.mkdir()
        fontes = []
        for arquivo in arquivos:
            fonte = pasta / Path(arquivo).name
            origem = Path(GERADORES) / arquivo
            dados = (subprocess.check_output(['git', '-C', str(repo), 'show', f'{commit}:{origem.as_posix()}'])
                     if commit else (repo / origem).read_bytes())
            fonte.write_bytes(dados)
            fontes.append(str(fonte))
        flags = []
        if ARTE in arquivos:
            flags.extend(('/codepage:65001', '/define:ARTE_BATALHA_GLIN'))
        if FORMA in arquivos:
            flags.append('/define:FORMA_GLIN')
        dll = f'Memoria.Scripts.{camada}.dll'
        alvo = pasta / dll
        subprocess.run([str(csc), '/nologo', '/noconfig', '/nostdlib', '/target:library', '/optimize+',
                        f'/out:{alvo}', *flags, *referencias, *fontes], check=True)
        versao = RAIZ / 'estaticos' / camada / 'StreamingAssets/Scripts' / dll
        if normalizar_compilacao(alvo.read_bytes()) != normalizar_compilacao(versao.read_bytes()):
            raise ValueError(f'{dll} difere além da data PE e dos GUIDs de compilação.')
        print(f'{dll}: fonte C# verificada.')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True, help='Clone Git com o histórico da edição')
    parser.add_argument('--jogo', type=Path, required=True, help='Instalação Steam com Memoria em x64')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as pasta:
        verificar_dlls(args.repo.resolve(strict=True), args.jogo.resolve(strict=True), Path(pasta))


if __name__ == '__main__':
    main()
