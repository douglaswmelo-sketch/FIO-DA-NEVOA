"""Reconstrói os bancos Memoria de O Fio da Névoa a partir da Steam."""

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path


PACKAGE = Path(__file__).resolve().parent
TEXT_ROOT = "FF9_Data/embeddedasset/text/"
NATIVE_TEXT = "embeddedasset/text/"
NATIVE_RANGE = re.compile(r"\{\{FF9:(\d+):(\d+)\}\}")


def sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def ler_original(jogo: Path, caminhos: set[str]) -> dict[str, str]:
    """Localiza os bancos no ResourceManager da instalação, sem abrir o jogo."""
    try:
        import UnityPy
    except ImportError as error:
        raise ValueError(
            "Instale a dependência com python -m pip install -r requirements.txt"
        ) from error

    instalacoes = (
        jogo / plataforma / "FF9_Data" / "mainData" for plataforma in ("x64", "x86")
    )
    main_data = next((path for path in instalacoes if path.is_file()), None)
    if main_data is None:
        raise ValueError(f"Pasta FFIX Steam inválida: {jogo}")

    ambiente = UnityPy.load(str(main_data))
    recursos = next(obj for obj in ambiente.objects if obj.type.name == "ResourceManager")
    catalogo = dict(recursos.read().m_Container)
    resultado = {}
    for caminho in sorted(caminhos):
        chave = NATIVE_TEXT + caminho.removeprefix(TEXT_ROOT)
        if chave not in catalogo:
            raise ValueError(f"Banco ausente na edição Steam local: {chave}")
        resultado[caminho] = catalogo[chave].read().m_Script
    return resultado


def aplicar_patch(patch: str, original: str) -> bytes:
    def copiar(match: re.Match[str]) -> str:
        inicio, tamanho = map(int, match.groups())
        if tamanho == 0 or inicio + tamanho > len(original):
            raise ValueError(f"Trecho nativo fora dos limites: {match[0]}")
        return original[inicio : inicio + tamanho]

    return NATIVE_RANGE.sub(copiar, patch).encode("utf-8")


def reconstruir(jogo: Path, permitir_edicoes: bool = False) -> dict[str, bytes]:
    manifesto = json.loads((PACKAGE / "manifesto.json").read_text(encoding="utf-8"))
    hashes_originais = manifesto["bancos_steam"]
    originais = ler_original(jogo, set(hashes_originais))
    for caminho, original in originais.items():
        if sha256(original.encode("utf-8")) != hashes_originais[caminho]:
            raise ValueError(f"Banco Steam incompatível com o patch: {caminho}")

    resultado = {}
    for fonte, camada in manifesto["fontes"].items():
        arquivos = json.loads((PACKAGE / "camadas" / fonte).read_text(encoding="utf-8"))
        for relativo_fonte, linhas in arquivos.items():
            relativo = relativo_fonte.removesuffix(".patch")
            caminho = f"{camada}/{relativo}"
            if camada not in manifesto["camadas"] or not relativo.startswith(TEXT_ROOT):
                raise ValueError(f"Caminho fora dos bancos de texto do mod: {caminho}")
            texto = "".join(linhas)
            if relativo_fonte.endswith(".patch"):
                dados = aplicar_patch(texto, originais[relativo])
            else:
                dados = texto.encode("utf-8")
            if caminho in resultado:
                raise ValueError(f"Banco de texto duplicado: {caminho}")
            esperado = manifesto["arquivos_mes"].get(caminho)
            if not permitir_edicoes and sha256(dados) != esperado:
                raise ValueError(f"Texto reconstruído difere do manifesto: {caminho}")
            resultado[caminho] = dados
    if resultado.keys() != manifesto["arquivos_mes"].keys():
        raise ValueError("A lista de bancos reconstruídos difere do manifesto")
    return resultado


def comparar(pasta: Path, bancos: dict[str, bytes]) -> None:
    divergencias = []
    for caminho, esperado in bancos.items():
        arquivo = pasta / caminho
        if not arquivo.is_file() or arquivo.read_bytes() != esperado:
            divergencias.append(caminho)
    if divergencias:
        lista = "\n".join(divergencias[:12])
        raise ValueError(f"{len(divergencias)} bancos divergentes em {pasta}\n{lista}")

    manifesto = json.loads((PACKAGE / "manifesto.json").read_text(encoding="utf-8"))
    extras = []
    caminhos_previstos = {caminho.casefold() for caminho in bancos}
    for camada in manifesto["camadas"]:
        for banco in (pasta / camada / TEXT_ROOT).rglob("*.mes"):
            if banco.relative_to(pasta).as_posix().casefold() not in caminhos_previstos:
                extras.append(banco.relative_to(pasta).as_posix())
    if extras:
        lista = "\n".join(extras[:12])
        raise ValueError(f"{len(extras)} bancos extras em {pasta}\n{lista}")


def verificar_ordem(pasta: Path) -> None:
    ini = pasta / "Memoria.ini"
    if not ini.is_file():
        return
    source = ini.read_text(encoding="utf-8-sig")
    secao = re.search(r"(?ims)^\[Mod\][ \t]*\n(.*?)(?=^\[|\Z)", source)
    lista = re.search(r"(?im)^\s*FolderNames\s*=([^\n]*)", secao[1]) if secao else None
    if lista is None:
        raise ValueError(f"FolderNames ausente na seção [Mod]: {ini}")
    camadas = [
        nome.strip() for nome in next(csv.reader([lista[1]], skipinitialspace=True))
        if nome.strip().casefold().startswith("ofiodanevoa")
    ]
    manifesto = json.loads((PACKAGE / "manifesto.json").read_text(encoding="utf-8"))
    if camadas != manifesto["camadas"]:
        raise ValueError(f"Ordem das camadas de O Fio da Névoa divergente em {ini}")


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--jogo", type=Path, required=True, help="Pasta do FFIX Steam")
    cli.add_argument("--saida", type=Path, help="Pasta de preparação das camadas")
    cli.add_argument("--verificar", type=Path, help="Compara com uma instalação ou preparação")
    cli.add_argument("--permitir-edicoes", action="store_true", help="Aceita alterações autorais")
    argumentos = cli.parse_args()
    if argumentos.saida is None and argumentos.verificar is None:
        cli.error("Informe --saida e/ou --verificar")

    jogo = argumentos.jogo.resolve()
    saida = argumentos.saida.resolve() if argumentos.saida else None
    if saida is not None and saida.is_relative_to(jogo):
        cli.error("--saida precisa apontar para uma pasta fora da instalação")

    try:
        bancos = reconstruir(jogo, argumentos.permitir_edicoes)
        if argumentos.verificar:
            comparar(argumentos.verificar.resolve(), bancos)
            verificar_ordem(argumentos.verificar.resolve())
            print(f"{len(bancos)} bancos .mes idênticos em {argumentos.verificar}.")
        if saida is not None:
            for caminho, dados in bancos.items():
                destino = saida / caminho
                destino.parent.mkdir(parents=True, exist_ok=True)
                destino.write_bytes(dados)
            comparar(saida, bancos)
            print(f"{len(bancos)} bancos .mes reconstruídos e conferidos em {saida}.")
    except (OSError, ValueError) as error:
        cli.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
