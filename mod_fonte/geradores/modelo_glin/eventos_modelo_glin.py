"""Troca só o argumento de modelo nos eventos ativos, no ponto conferido pelo Hades."""

from pathlib import Path
import struct

from compilar_campos_glin import EVENTS, FONTES, IDIOMAS, MODELO_GLIN, NOME_GLIN


def instrucao(modelo: int) -> bytes:
    # MODEL (0x2f), flag de operandos literais, modelo UInt16, altura do rosto 61.
    return struct.pack('<BBHB', 0x2F, 0, modelo, 61)


def escrever_eventos(game: Path, prova: Path, pacote: Path, nome_camada: str) -> None:
    from realce_npcs import _active_mods

    layers = [layer for layer in _active_mods(game) if layer.name != nome_camada]
    original, novo = instrucao(662), instrucao(MODELO_GLIN)
    tamanho = sum(len(campos) for campos in FONTES.values())
    arquivo_modelo = f'3DModel {MODELO_GLIN} {NOME_GLIN}'
    if arquivo_modelo not in (prova / 'DictionaryPatch.txt').read_text(encoding='utf-8-sig').splitlines():
        raise ValueError('A prova de Hades usa outro modelo de Glin.')

    nomes_esperados = {arquivo.name for arquivo in (prova / EVENTS / 'us').glob('*.eb.bytes')}
    if len(nomes_esperados) != tamanho:
        raise ValueError('A prova tem uma quantidade inesperada de eventos.')
    for idioma in IDIOMAS:
        idioma_dir = EVENTS / idioma
        if {arquivo.name for arquivo in (prova / idioma_dir).glob('*.eb.bytes')} != nomes_esperados:
            raise ValueError(f'A variante {idioma} está incompleta.')
        for nome in sorted(nomes_esperados):
            relativo = idioma_dir / nome
            ativo = next((layer / relativo for layer in layers if (layer / relativo).is_file()), None)
            if ativo is None:
                raise FileNotFoundError(relativo)
            fonte = ativo.read_bytes()
            conferido = (prova / relativo).read_bytes()
            if (fonte.count(original) != 1 or novo in fonte or conferido.count(novo) != 1 or
                    original in conferido or fonte.index(original) != conferido.index(novo)):
                raise ValueError(f'O modelo ativo diverge da prova em {relativo}.')
            fim = fonte.index(original) + len(original)
            if fonte[fim:fim+13] != conferido[fim:fim+13]:
                raise ValueError(f'A inicialização de Glin mudou em {relativo}.')
            dest = pacote / relativo
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(fonte.replace(original, novo, 1))
    (pacote / 'DictionaryPatch.txt').write_text(arquivo_modelo + '\n', encoding='utf-8')
