"""Gera os dados do inventário da missão Até a Pedra no formato Memoria."""

import argparse
from pathlib import Path


CORDA_ID = 1000
GUIZO_ID = 1001
IDIOMAS = ("us", "uk", "jp", "gr", "fr", "it", "es")

# Máscara de equipamento na ordem do CSV do Memoria. Glin usa a vaga de Blank.
PERSONAGENS_GUIZO = (0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0)

TEXTOS = {
    "us": {
        "KeyItem/imp_name.mes": (CORDA_ID, "Corda de Dois Nós"),
        "KeyItem/imp_help.mes": (CORDA_ID, "Corda para atravessar o rio."),
        "KeyItem/imp_skin.mes": (CORDA_ID, "Uma corda firme, comprida o bastante para esticar entre as margens."),
        "Item/itm_name.mes": (GUIZO_ID, "Guizo de Barro"),
        "Item/itm_help.mes": (GUIZO_ID, "Acessório de Glin ou Eiko. Espírito +1."),
        "Item/itm_btl.mes": (GUIZO_ID, "Espírito +1."),
    },
    "uk": {
        "KeyItem/imp_name.mes": (CORDA_ID, "Two-Knot Rope"),
        "KeyItem/imp_help.mes": (CORDA_ID, "A rope for crossing the river."),
        "KeyItem/imp_skin.mes": (CORDA_ID, "A sturdy rope long enough to stretch between the banks."),
        "Item/itm_name.mes": (GUIZO_ID, "Clay Bell"),
        "Item/itm_help.mes": (GUIZO_ID, "An accessory for Glin or Eiko. Spirit +1."),
        "Item/itm_btl.mes": (GUIZO_ID, "Spirit +1."),
    },
}


def write_items(mod_root: Path | str) -> list[Path]:
    mod_root = Path(mod_root)
    data = mod_root / "StreamingAssets" / "Data" / "Items"
    text = mod_root / "FF9_Data" / "EmbeddedAsset" / "Text"

    # Id, referências de arma/armadura/efeito, compra/venda, ícone,
    # qualidade, referência de bônus, habilidades, tipo, ordem e equipamento.
    row = (
        GUIZO_ID, -1, GUIZO_ID, -1, 0, -1, 23, 5, 0, GUIZO_ID, 0,
        0, 0, 0, 0, 1, 0, 0, 0, 215, *PERSONAGENS_GUIZO,
    )
    payload = {
        data / "Items.csv": (
            "#! IncludeId\n#! IncludeAuxiliaryIds\n#! IncludeSellingPrice\n"
            + ";".join(map(str, row)) + ";# Guizo\n"
        ),
        data / "Armors.csv": f"Guizo;{GUIZO_ID};0;0;0;0\n",
        data / "Stats.csv": f"Guizo;{GUIZO_ID};0;0;0;1;0;0;0;0;0\n",
    }

    for idioma in IDIOMAS:
        for nome, (identificador, frase) in TEXTOS.get(idioma, TEXTOS["uk"]).items():
            payload[text / idioma / nome] = f"[TXID={identificador}]{frase}[ENDN]"

    for path, content in payload.items():
        if path.exists() and path.read_bytes() != content.encode("utf-8"):
            raise ValueError(f"Arquivo existente difere do pacote Até a Pedra: {path}")

    for path, content in payload.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="")

    return list(payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mod_root", type=Path, help="Pasta do mod Steam da missão")
    args = parser.parse_args()
    try:
        files = write_items(args.mod_root)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Itens da missão: {error}\n")
    print(f"{len(files)} arquivos de itens em {args.mod_root}")


if __name__ == "__main__":
    main()
