"""Abre as fontes editáveis de campo e mapa-múndi do Fio no Hades Workshop."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re


FONTES = Path(__file__).with_name("fontes_hades")
TIPOS = {"field": "FIELDSCRIPT", "world": "WORLDSCRIPT"}


def ler_lote(caminho, tipo):
    texto = caminho.read_text(encoding="utf-8-sig")
    if not texto.startswith(f"#HW filetype {tipo}"):
        raise ValueError(f"Tipo de script incompatível em {caminho}")
    secos = re.split(r"(?=^#HW fileid \d+)", texto, flags=re.MULTILINE)[1:]
    lotes = {}
    for secao in secos:
        id_mapa = int(re.match(r"#HW fileid (\d+)", secao).group(1))
        if id_mapa in lotes:
            raise ValueError(f"ID de script repetido em {caminho}: {id_mapa}")
        lotes[id_mapa] = secao.rstrip("\n").split("\n")
    return lotes


def checksum(linhas):
    return sha256("\n".join(linhas).encode("utf-8")).hexdigest()


def receitas():
    for arquivo in sorted(FONTES.glob("*.json")):
        yield from json.loads(arquivo.read_text(encoding="utf-8"))


def comandos(steam, saida):
    launcher = steam / "FF9_Launcher.exe"
    if not launcher.is_file():
        raise ValueError(f"Executável do FFIX ausente em {launcher}")
    saida.mkdir(parents=True, exist_ok=True)
    linhas = [
        "config exit_on_stop true",
        "config error_stop true",
        "config warning_stop false",
        "config steam_language 0",
        f'open "{launcher.resolve().as_posix()}"',
        "load field text world",
    ]
    fontes = list(receitas())
    for categoria in TIPOS:
        ids = sorted(item["id"] for item in fontes if item["tipo"] == categoria)
        numeros = " ".join(map(str, ids))
        lote = (saida / f"vanilla_{categoria}.txt").resolve().as_posix()
        linhas.append(f'export script {categoria} "{lote}" {numeros}')
    linhas.append("exit")
    destino = saida / "exportar_hades.txt"
    destino.write_text("\n".join(linhas) + "\n", encoding="utf-8", newline="\n")
    print(destino.resolve())


def aplicar(original, item):
    if checksum(original) != item["original"]:
        raise ValueError(f"O texto de base divergiu no script {item['id']}: {item['nome']}")
    final = original.copy()
    for inicio, fim, novas_linhas in reversed(item["edicoes"]):
        final[inicio:fim] = novas_linhas
    if checksum(final) != item["final"]:
        raise ValueError(f"O texto reconstruído divergiu no script {item['id']}: {item['nome']}")
    return final


def montar(base, saida, campos, mundos):
    fontes = list(receitas())
    selecionados = {("field", campo) for campo in campos} | {("world", mundo) for mundo in mundos}
    conhecidos = {(item["tipo"], item["id"]) for item in fontes}
    if selecionados - conhecidos:
        raise ValueError(f"Scripts fora da edição: {sorted(selecionados - conhecidos)}")
    saida.mkdir(parents=True, exist_ok=True)
    total = 0
    for categoria, tipo in TIPOS.items():
        lotes = {
            item["id"]: item for item in fontes
            if item["tipo"] == categoria
            and (not selecionados or (categoria, item["id"]) in selecionados)
        }
        if not lotes:
            continue
        originais = ler_lote(base / f"vanilla_{categoria}.txt", tipo)
        for id_mapa, item in sorted(lotes.items()):
            final = aplicar(originais[id_mapa], item)
            destino = saida / f"{categoria}-{id_mapa}.txt"
            texto = f"#HW filetype {tipo}\n\n" + "\n".join(final) + "\n"
            destino.write_text(texto, encoding="utf-8", newline="\n")
            total += 1
    print(f"{total} fontes do Hades reconstruídas e conferidas por SHA-256.")


def main():
    parser = ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="acao", required=True)
    exportar = sub.add_parser("comandos", help="Prepara comandos do Hades para exportar os originais")
    exportar.add_argument("--steam", type=Path, required=True)
    exportar.add_argument("--saida", type=Path, required=True)
    montar_fontes = sub.add_parser("montar", help="Reconstrói os scripts que podem ser importados no Hades")
    montar_fontes.add_argument("--base", type=Path, required=True)
    montar_fontes.add_argument("--saida", type=Path, required=True)
    montar_fontes.add_argument("--campo", action="append", default=[], type=int)
    montar_fontes.add_argument("--mundo", action="append", default=[], type=int)
    args = parser.parse_args()
    if args.acao == "comandos":
        comandos(args.steam, args.saida)
    else:
        montar(args.base, args.saida, args.campo, args.mundo)


if __name__ == "__main__":
    main()
