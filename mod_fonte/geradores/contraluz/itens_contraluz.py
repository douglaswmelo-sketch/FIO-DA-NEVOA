"""Prepara os textos de inventário do Vidro e do Caderno para o Memoria."""

import argparse
from pathlib import Path


MEDIAS = {
    "imp_name.mes": (
        ("Vidro de Contraluz", "Caderno de Anotações"),
        ("Angled Glass", "Notebook"),
    ),
    "imp_help.mes": (
        ("Lasca de uma janela de Alexandria.", "Guarda o primeiro registro de Dali."),
        ("A piece of an Alexandria window.", "Holds the first record from Dali."),
    ),
    "imp_skin.mes": (
        (
            "Vidro polido do cais de Alexandria.\nDesvia a luz sobre o papel.",
            "Registro sem assinatura\n\nNa entrega, perguntar o nome.\n"
            "Quem ainda estiver pensando\npode deixar em branco.",
        ),
        (
            "Polished glass from Alexandria's dock.\nIt guides light across the paper.",
            "Unsigned Record\n\nOn delivery, ask their name.\n"
            "Anyone still deciding may\nleave it blank.",
        ),
    ),
}
LANGUAGES = ("us", "uk", "jp", "gr", "fr", "it", "es")


def write_items(mod: Path) -> list[Path]:
    text = mod / "FF9_Data" / "EmbeddedAsset" / "Text"
    paths = {}
    for lang in LANGUAGES:
        for name, variations in MEDIAS.items():
            first, second = variations[0 if lang == "us" else 1]
            paths[text / lang / "KeyItem" / name] = (
                f"[TXID=1002]{first}[ENDN][TXID=1003]{second}[ENDN]"
            ).encode("utf-8")
    for path, contents in paths.items():
        if path.exists() and path.read_bytes() != contents:
            raise ValueError(f"Arquivo conflitante no pacote: {path}")
    for path, contents in paths.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(contents)
    return list(paths)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mod", type=Path, help="Pasta do complemento Steam")
    args = parser.parse_args()
    print(f"{len(write_items(args.mod))} arquivos do Vidro e do Caderno preparados.")


if __name__ == "__main__":
    main()
