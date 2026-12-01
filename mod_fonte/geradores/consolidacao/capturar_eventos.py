"""Gera a receita textual de montagem a partir de um perfil local conferido."""

from argparse import ArgumentParser
from collections import defaultdict
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re

from eventos import BLOCOS, PREFIXO, abrir_originais, ler_original, reconstruir


TAMANHO_ANCORA = 8
TOTAL_PARTES = 3


def localizar_ancoras(original):
    ancoras = defaultdict(list)
    for inicio in range(len(original) - TAMANHO_ANCORA + 1):
        ancoras[original[inicio : inicio + TAMANHO_ANCORA]].append(inicio)
    return ancoras


def localizar_copia(original, final, posicao, ancoras):
    chave = final[posicao : posicao + TAMANHO_ANCORA]
    pontos = ancoras.get(chave, ())
    melhor_inicio = 0
    melhor_tamanho = 0
    for inicio in pontos:
        limite = min(len(original) - inicio, len(final) - posicao)
        if limite <= melhor_tamanho:
            continue
        if melhor_tamanho and original[inicio + melhor_tamanho] != final[posicao + melhor_tamanho]:
            continue
        tamanho = TAMANHO_ANCORA
        while tamanho < limite and original[inicio + tamanho] == final[posicao + tamanho]:
            tamanho += 1
        if tamanho > melhor_tamanho:
            melhor_inicio, melhor_tamanho = inicio, tamanho
            if tamanho == len(final) - posicao:
                break
    return melhor_inicio, melhor_tamanho


def diferenca(original, final):
    ancoras = localizar_ancoras(original)
    instrucoes = []
    posicao = 0
    inicio_literal = 0
    while posicao < len(final):
        inicio, tamanho = localizar_copia(original, final, posicao, ancoras)
        if tamanho == 0:
            posicao += 1
            continue
        if inicio_literal < posicao:
            instrucoes.append(final[inicio_literal:posicao].hex())
        instrucoes.append([inicio, tamanho])
        posicao += tamanho
        inicio_literal = posicao
    if inicio_literal < posicao:
        instrucoes.append(final[inicio_literal:posicao].hex())
    return instrucoes


def camadas_do_perfil(perfil):
    ini = perfil / "Memoria.ini"
    if not ini.is_file():
        return sorted(p for p in perfil.glob("OFioDaNevoa*") if p.is_dir())
    texto = ini.read_text(encoding="utf-8-sig")
    lista = re.search(r"^FolderNames\s*=\s*(.+)", texto, re.MULTILINE)
    if lista is None:
        raise ValueError(f"FolderNames ausente em {ini}")
    camadas = re.findall(r'"(OFioDaNevoa\w*)"', lista.group(1))
    return [perfil / nome for nome in camadas]


def capturar(steam, perfil):
    originais = abrir_originais(steam)
    eventos = {}
    cache = {}
    for mod in camadas_do_perfil(perfil):
        if not mod.is_dir():
            raise ValueError(f"Camada ativa ausente em {mod}")
        assets = mod / "StreamingAssets"
        for tipo in sorted(BLOCOS):
            for arquivo in sorted((assets / PREFIXO / tipo).glob("*/*.eb.bytes")):
                chave = arquivo.relative_to(assets).as_posix()
                final = arquivo.read_bytes()
                hash_final = sha256(final).hexdigest()
                if chave not in eventos:
                    original = ler_original(originais, chave)
                    eventos[chave] = {"original": sha256(original).hexdigest(), "variantes": {}}
                evento = eventos[chave]
                if hash_final not in evento["variantes"]:
                    par = (evento["original"], hash_final)
                    if par not in cache:
                        original = ler_original(originais, chave)
                        instrucoes = diferenca(original, final)
                        if reconstruir(original, instrucoes) != final:
                            raise ValueError(f"A receita gerada divergiu em {arquivo}")
                        cache[par] = instrucoes
                    evento["variantes"][hash_final] = {"camadas": [], "instrucoes": cache[par]}
                evento["variantes"][hash_final]["camadas"].append(mod.name)
    return eventos


def gravar_receita(pasta, eventos):
    partes = [{} for _ in range(TOTAL_PARTES)]
    grupos = defaultdict(dict)
    for chave, evento in sorted(eventos.items()):
        caminho = Path(chave)
        grupos[(caminho.parent.parent, caminho.name)][chave] = evento
    for numero, grupo in enumerate(grupos.values()):
        partes[numero % TOTAL_PARTES].update(grupo)

    pasta.mkdir(parents=True, exist_ok=True)
    for numero, parte in enumerate(partes, start=1):
        dados = {"versao": 1, "partes": TOTAL_PARTES, "eventos": parte}
        texto = json.dumps(dados, separators=(",", ":"), ensure_ascii=False)
        comprimido = gzip.compress(texto.encode("utf-8"), mtime=0)
        (pasta / f"{numero:02d}.json.gz").write_bytes(comprimido)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--steam", required=True, type=Path)
    parser.add_argument("--perfil", required=True, type=Path)
    parser.add_argument("--receita", required=True, type=Path)
    args = parser.parse_args()
    eventos = capturar(args.steam, args.perfil)
    if not eventos:
        parser.error("O perfil indicado não contém eventos do Fio.")
    gravar_receita(args.receita, eventos)


if __name__ == "__main__":
    main()
