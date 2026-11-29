"""Gera os equipamentos dos seis aliados que ainda aguardam recrutamento."""

import argparse
import csv
import re
import sys
from pathlib import Path


def _shared_generator() -> Path:
    for parent in Path(__file__).resolve().parents:
        for folder in ("dali_ancora", "dali-ancora"):
            path = parent / folder
            if (path / "itens_exclusivos.py").is_file():
                return path
    raise FileNotFoundError("Falta o gerador de equipamentos do Coração da Âncora.")


sys.path.insert(0, str(_shared_generator()))
from itens_exclusivos import (ABILITIES, ITEMS, MES_LANGUAGES, Outfit, Piece,
                             _line, _piece_row, _rows, _short_help, _text_line)


FIRST_ID = 1436
FINAL_ID = 1448
MOD = "OFioDaNevoaProgressaoElenco"
PREDECESSOR = "OFioDaNevoaFimAto3"

OUTFITS = (
    Outfit("Garnet", 2, "Head", ("MaxMP", "PM máx.", "Max MP", 8),
           Piece("Diadema da Vigília", "Vigil Circlet", 760, 29, 4, 113, (0, 0, 13, 1), (0, 0, 1, 0)),
           Piece("Broche da Bandeira", "Banner Brooch", 570, 35, 9, 110, (0, 0, 2, 1), (0, 0, 0, 1))),
    Outfit("Steiner", 3, "Armor", ("Defence", "Defesa", "Defence", 2),
           Piece("Cota do Bastião", "Bastion Mail", 1020, 19, 11, 122, (17, 0, 2, 0)),
           Piece("Selo do Escudeiro", "Squire Seal", 560, 20, 2, 112, (0, 2, 1, 0), (0, 1, 0, 0))),
    Outfit("Beatrix", 11, "Wrist", ("Strength", "Força", "Strength", 1),
           Piece("Manopla da Guarda Rosa", "Roseguard Gauntlet", 740, 13, 2, 30, (0, 12, 0, 11), (0, 0, 1, 0)),
           Piece("Fita da Vigília", "Night Watch Ribbon", 540, 33, 1, 113, (0, 0, 3, 1), (0, 0, 0, 1))),
    Outfit("Freya", 4, "Armor", ("Spirit", "Espírito", "Spirit", 1),
           Piece("Cota das Pontes", "Bridgeguard Mail", 850, 19, 8, 118, (16, 0, 3, 0), (0, 0, 0, 1)),
           Piece("Fivela do Abrigo", "Shelter Buckle", 470, 31, 7, 110, (0, 1, 0, 2), (0, 1, 0, 0))),
    Outfit("Zidane", 0, "Armor", ("Speed", "Velocidade", "Speed", 1),
           Piece("Colete dos Cabos", "Rigging Vest", 900, 18, 8, 119, (16, 0, 2, 0), (0, 1, 0, 0)),
           Piece("Fivela do Contrapeso", "Counterweight Buckle", 540, 31, 9, 111, (0, 3, 0, 1), (0, 0, 0, 1))),
    Outfit("Amarant", 7, "Wrist", ("Speed", "Velocidade", "Speed", 1),
           Piece("Faixas da Travessia", "Crossing Wraps", 670, 13, 14, 29, (0, 13, 0, 10)),
           Piece("Nó da Escolta", "Escort Knot", 480, 33, 14, 111, (0, 3, 0, 1), (0, 1, 0, 0))),
    Outfit("Garnet", 2, "Head", ("MaxMP", "PM máx.", "Max MP", 10),
           Piece("Diadema das Quatro Vozes", "Four Voices Circlet", 1050, 29, 4, 118, (0, 0, 16, 2), (0, 0, 1, 1)),
           Piece("Broche da Trégua", "Truce Brooch", 700, 35, 9, 115, (0, 0, 3, 2), (0, 0, 0, 1))),
    Outfit("Steiner", 3, "Armor", ("MaxHP", "PV máx.", "Max HP", 32),
           Piece("Cota da Guarda Unida", "Unified Guard Mail", 1280, 19, 11, 126, (20, 0, 4, 0), (0, 0, 0, 1)),
           Piece("Selo do Juramento", "Oath Seal", 740, 20, 2, 117, (0, 3, 1, 1), (0, 1, 0, 0))),
    Outfit("Beatrix", 11, "Wrist", ("Strength", "Força", "Strength", 2),
           Piece("Manopla da Aurora Real", "Royal Dawn Gauntlet", 980, 13, 2, 34, (0, 14, 0, 12), (0, 0, 1, 1)),
           Piece("Fita dos Dois Estandartes", "Two Banners Ribbon", 690, 33, 1, 117, (0, 0, 4, 2), (0, 0, 0, 1))),
    Outfit("Freya", 4, "Armor", ("MaxHP", "PV máx.", "Max HP", 28),
           Piece("Cota da Cidade Reerguida", "Rebuilt City Mail", 1120, 19, 8, 123, (19, 0, 4, 1), (0, 0, 0, 1)),
           Piece("Fivela dos Reencontros", "Reunion Buckle", 670, 31, 7, 116, (0, 2, 1, 3), (0, 1, 0, 0))),
    Outfit("Zidane", 0, "Armor", ("Speed", "Velocidade", "Speed", 2),
           Piece("Colete do Vento Livre", "Free Wind Vest", 1140, 18, 8, 124, (19, 0, 3, 1), (1, 0, 0, 0)),
           Piece("Fivela do Horizonte", "Horizon Buckle", 710, 31, 9, 116, (0, 4, 0, 2), (0, 0, 0, 1))),
    Outfit("Amarant", 7, "Wrist", ("Strength", "Força", "Strength", 2),
           Piece("Faixas da Guarda Silenciosa", "Silent Guard Wraps", 910, 13, 14, 33, (0, 15, 0, 12), (0, 1, 0, 0)),
           Piece("Nó do Último Passo", "Final Step Knot", 650, 33, 14, 115, (0, 4, 1, 2), (0, 0, 0, 1))),
)


def _layers(game: Path) -> tuple[Path, ...]:
    ini = (game / "Memoria.ini").read_text(encoding="utf-8-sig")
    folders = re.search(r"(?m)^FolderNames\s*=\s*(.+)$", ini)
    if not folders:
        raise ValueError("O Memoria.ini precisa listar FolderNames.")
    active = [name.strip() for name in next(csv.reader([folders[1]], skipinitialspace=True))]
    prior_catalog = game / PREDECESSOR / ITEMS / "Items.csv"
    if PREDECESSOR not in active or not prior_catalog.is_file():
        raise ValueError("A camada de equipamento do Fim do Ato 3 precisa estar ativa.")
    prior = {int(row[0]) for row in _rows(prior_catalog)}
    if prior != set(range(1400, FIRST_ID)):
        raise ValueError(f"O catálogo anterior divergiu em {prior_catalog}.")
    return (*(game / name for name in active if name and name != MOD), game)


def _verify_free_ids(layers: tuple[Path, ...]) -> None:
    planned = set(range(FIRST_ID, FIRST_ID + len(OUTFITS) * 2))
    for layer in layers:
        for name, key in (("Items.csv", 0), ("Armors.csv", 1), ("Stats.csv", 1)):
            table = layer / ITEMS / name
            if not table.is_file():
                continue
            explicit = name != "Items.csv" or "#! IncludeId" in table.read_text(encoding="utf-8-sig", errors="replace")
            ids = {int(row[key]) if explicit else index for index, row in enumerate(_rows(table))}
            if conflicts := ids & planned:
                raise ValueError(f"IDs usados em {table}: {sorted(conflicts)}")

        for locale in MES_LANGUAGES:
            text_dir = layer / f"FF9_Data/embeddedasset/text/{locale}/Item"
            for name in ("itm_name", "itm_help", "itm_btl"):
                messages = text_dir / f"{name}.mes"
                if not messages.is_file():
                    continue
                text = messages.read_text(encoding="utf-8-sig", errors="replace")
                ids = {int(number) for number in re.findall(r"\[TXID=(\d+)\]", text)}
                if conflicts := ids & planned:
                    raise ValueError(f"Textos usados em {messages}: {sorted(conflicts)}")


def write_equipment_tiers(package: Path, game: Path) -> tuple[Path, ...]:
    """Grave apenas os 24 novos equipamentos, sem alterar estoques ou itens antigos."""
    package, game = package.resolve(), game.resolve()
    if package.is_relative_to(game):
        raise ValueError("Monte o equipamento fora da instalação do jogo.")
    _verify_free_ids(_layers(game))

    items = ["#! IncludeId\n#! IncludeAuxiliaryIds\n#! IncludeSellingPrice\n"]
    defenses, stats = [], []
    bonuses = [">SA Global+ O Fio da Nevoa - equipamentos dos aliados\n"]
    text = {language: ([], [], []) for language in MES_LANGUAGES}
    for index, outfit in enumerate(OUTFITS):
        first_id = FIRST_ID + index * 2
        stat, _, _, amount = outfit.bonus
        bonuses.append(f"Permanent\n[code=Condition] {outfit.slot}Id == {first_id} && AccessoryId == {first_id + 1} [/code]\n"
                       f"[code={stat}] {stat} + {amount} [/code]\n")
        is_mid = first_id < FINAL_ID
        for item_id, slot, piece in ((first_id, outfit.slot, outfit.first), (first_id + 1, "Accessory", outfit.second)):
            row = tuple(_piece_row(item_id, piece, slot, outfit.mask).rstrip("\n").split(";"))
            items.append(_line(*row[:6], item_id, 0, *row[8:]))
            defenses.append(_line(piece.name, item_id, *piece.protection))
            stats.append(_line(piece.name, item_id, *piece.stats, 0, 0, 0, 0, 0))
            for language, (names, helps, battle) in text.items():
                pt = language == "us"
                phase = ("Meio" if is_mid else "Fim") if pt else ("Mid" if is_mid else "Late")
                names.append(_text_line(item_id, piece.name if pt else piece.english))
                helps.append(_text_line(item_id, _short_help(piece, outfit, pt)))
                battle.append(_text_line(item_id, f"{outfit.character}. {phase}."))

    payload = {
        ITEMS / "Items.csv": "".join(items),
        ITEMS / "Armors.csv": "".join(defenses),
        ITEMS / "Stats.csv": "".join(stats),
        ABILITIES / "AbilityFeatures.txt": "\n".join(bonuses),
    }
    for language, columns in text.items():
        for name, values in zip(("itm_name", "itm_help", "itm_btl"), columns):
            payload[Path(f"FF9_Data/embeddedasset/text/{language}/Item/{name}.mes")] = "".join(values)
    for relative, content in payload.items():
        destination = package / relative
        if destination.is_file() and destination.read_text(encoding="utf-8-sig") != content:
            raise ValueError(f"O pacote já contém outra versão de {relative}.")
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding="utf-8", newline="")
    return tuple(package / filename for filename in payload)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("game", type=Path)
    args = parser.parse_args()
    written = write_equipment_tiers(args.package, args.game)
    print(f"{len(written)} arquivos de equipamento gerados, sem alteração de lojas.")
