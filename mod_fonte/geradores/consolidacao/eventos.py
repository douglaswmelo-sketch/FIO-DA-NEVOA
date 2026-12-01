"""Reconstrói os eventos da edição para uma pasta de montagem."""

from argparse import ArgumentParser
import gzip
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath


PREFIXO = PurePosixPath("assets/resources/commonasset/eventengine/eventbinary")
BLOCOS = {"battle", "field", "world"}
RECEITA = Path(__file__).with_name("receita_eventos")


def abrir_originais(steam):
    import UnityPy

    arquivo = steam / "StreamingAssets" / "p0data7.bin"
    if not arquivo.is_file():
        raise ValueError(f"Arquivo original da Steam ausente em {arquivo}")
    return UnityPy.load(str(arquivo)).container


def ler_original(originais, chave):
    asset = originais[chave].read()
    return asset.m_Script.encode("utf-8", "surrogateescape")


def reconstruir(original, instrucoes):
    resultado = bytearray()
    for instrucao in instrucoes:
        if isinstance(instrucao, str):
            resultado.extend(bytes.fromhex(instrucao))
        else:
            inicio, tamanho = instrucao
            if inicio < 0 or tamanho < 1 or inicio + tamanho > len(original):
                raise ValueError(f"Intervalo inválido no evento original: {instrucao}")
            resultado.extend(original[inicio : inicio + tamanho])
    return bytes(resultado)


def destino_evento(saida, camada, chave):
    caminho = PurePosixPath(chave)
    if not caminho.is_relative_to(PREFIXO) or ".." in caminho.parts:
        raise ValueError(f"Caminho de evento inválido: {chave}")
    tipo, idioma, nome = caminho.relative_to(PREFIXO).parts
    if tipo not in BLOCOS or not nome.endswith(".eb.bytes"):
        raise ValueError(f"Tipo de evento inválido: {chave}")
    if not camada.startswith("OFioDaNevoa") or not camada.isalnum():
        raise ValueError(f"Camada do Fio inválida: {camada}")
    destino = (saida / camada / "StreamingAssets" / PREFIXO / tipo / idioma / nome).resolve()
    if not destino.is_relative_to(saida):
        raise ValueError(f"Caminho fora da montagem: {destino}")
    return destino


def preparar_eventos(steam, saida, receita):
    originais = abrir_originais(steam)
    preparados = {}
    for chave, evento in ler_receita(receita):
        original = ler_original(originais, chave)
        if sha256(original).hexdigest() != evento["original"]:
            raise ValueError(f"O evento da instalação base não corresponde à receita: {chave}")
        for hash_final, variante in evento["variantes"].items():
            final = reconstruir(original, variante["instrucoes"])
            if sha256(final).hexdigest() != hash_final:
                raise ValueError(f"O SHA-256 do evento reconstruído divergiu: {chave}")
            for camada in variante["camadas"]:
                destino = destino_evento(saida, camada, chave)
                if destino in preparados:
                    raise ValueError(f"Evento com destino repetido: {destino}")
                preparados[destino] = final
    return preparados


def ler_receita(receita):
    partes = sorted(receita.glob("*.json.gz"))
    if not partes:
        raise ValueError(f"Receita de eventos ausente em {receita}")
    for parte in partes:
        with gzip.open(parte, "rt", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
        if dados["versao"] != 1 or dados["partes"] != len(partes):
            raise ValueError(f"Receita dos eventos incompleta ou incompatível em {parte}")
        yield from dados["eventos"].items()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--steam", required=True, type=Path, help="Pasta de instalação do FFIX na Steam")
    parser.add_argument("--saida", required=True, type=Path, help="Pasta de montagem fora da instalação")
    parser.add_argument("--receita", default=RECEITA, type=Path, help="Pasta da receita dos eventos")
    args = parser.parse_args()
    steam = args.steam.resolve()
    saida = args.saida.resolve()
    if saida.is_relative_to(steam) or steam.is_relative_to(saida):
        parser.error("Use uma pasta de montagem separada da instalação da Steam.")

    preparados = preparar_eventos(steam, saida, args.receita)
    for destino, dados in preparados.items():
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(dados)
    print(f"{len(preparados)} eventos reconstruídos e conferidos por SHA-256.")


if __name__ == "__main__":
    main()
