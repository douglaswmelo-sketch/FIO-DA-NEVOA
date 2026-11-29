"""Acrescenta os equipamentos de meio e fim aos catálogos já ativos do mod."""

import csv
import re
import sys
from pathlib import Path
from textwrap import indent


def _previous_sources() -> Path:
    root = Path(__file__).resolve().parents[1]
    for folder in ("dali_ancora", "dali-ancora"):
        candidate = root / folder
        if (candidate / "itens_exclusivos.py").is_file():
            return candidate
    raise FileNotFoundError("O gerador precisa da etapa anterior do Coração da Âncora.")


sys.path.insert(0, str(_previous_sources()))
from itens_exclusivos import (ABILITIES, HADES_LANGUAGES, ITEMS, MES_LANGUAGES, Outfit, Piece,
                              _line, _piece_row, _rows, _short_help, _text_line)


START, MID, END = 1400, 1420, 1428
MIDDLE = tuple(range(MID, END))
FINAL = tuple(range(END, END + 8))
LAYER_NAME = "OFioDaNevoaFimAto3"


OUTFITS = (
    Outfit("Vivi", 1, "Wrist", ("Magic", "Magia", "Magic", 1),
           Piece("Braçadeira do Caminho", "Wayfarer Cuff", 490, 13, 6, 24, (0, 9, 0, 8), (0, 0, 1, 0)),
           Piece("Nó das Estrelas", "Star Knot", 390, 33, 8, 108, (0, 0, 1, 0), (0, 0, 0, 1))),
    Outfit("Quina", 5, "Armor", ("Defence", "Defesa", "Defence", 1),
           Piece("Avental da Nascente", "Springwater Apron", 690, 18, 9, 113, (14, 0, 1, 0), (0, 1, 0, 0)),
           Piece("Concha de Cobre", "Copper Ladle", 460, 33, 3, 107, (1, 2, 0, 0))),
    Outfit("Eiko", 6, "Wrist", ("MaxMP", "PM máx.", "Max MP", 5),
           Piece("Manguito de Ressonância", "Resonance Cuff", 580, 13, 10, 26, (0, 10, 0, 9), (0, 0, 0, 1)),
           Piece("Sino da Chuva", "Rain Bell", 470, 34, 4, 109, (0, 0, 2, 1))),
    Outfit("Glin", 10, "Wrist", ("MaxMP", "PM máx.", "Max MP", 6),
           Piece("Manguito do Aprendiz", "Apprentice Cuff", 480, 13, 5, 25, (0, 10, 0, 9), (0, 0, 1, 0), "AA:1"),
           Piece("Fio do Compasso", "Steady Thread", 400, 33, 6, 108, (0, 0, 2, 2), (0, 0, 0, 1))),
    Outfit("Vivi", 1, "Wrist", ("MaxHP", "PV máx.", "Max HP", 24),
           Piece("Braçadeira da Aurora", "Dawn Cuff", 860, 13, 6, 27, (0, 12, 0, 10), (0, 0, 0, 1)),
           Piece("Fita do Professor", "Teacher's Ribbon", 650, 33, 8, 113, (0, 2, 1, 1))),
    Outfit("Quina", 5, "Armor", ("MaxHP", "PV máx.", "Max HP", 28),
           Piece("Avental do Regresso", "Homeward Apron", 1020, 18, 9, 120, (17, 0, 2, 0), (0, 1, 0, 0)),
           Piece("Concha da Mesa Cheia", "Full Table Ladle", 640, 33, 3, 113, (0, 2, 0, 2))),
    Outfit("Eiko", 6, "Wrist", ("Magic", "Magia", "Magic", 1),
           Piece("Pulseira da Âncora", "Anchor Bracelet", 880, 13, 10, 28, (0, 12, 0, 11), (0, 0, 1, 0)),
           Piece("Pingente do Último Pulso", "Last Pulse Pendant", 710, 34, 4, 113, (0, 0, 3, 2), (0, 0, 0, 1))),
    Outfit("Glin", 10, "Wrist", ("MaxMP", "PM máx.", "Max MP", 8),
           Piece("Manguito do Desatador", "Threadlooser Cuff", 760, 13, 5, 28, (0, 12, 0, 11), (0, 0, 1, 0), "AA:1"),
           Piece("Fio do Vínculo Próprio", "Thread of One's Own", 650, 33, 6, 112, (0, 0, 3, 3), (0, 0, 0, 1))),
)


TEXT = {
    900: ("Intendente\nSeparei equipamentos para Dali.\nOs antigos ficam na prateleira.",
          "Quartermaster\nI've set aside equipment for Dali.\nThe older pieces are still on the shelf."),
    901: ("Intendente\nChegaram peças da estrada.\nTem um par novo pro Glin também.",
          "Quartermaster\nNew pieces came in from the road.\nThere's a new pair for Glin too."),
    902: ("Intendente\nO colete de Zidane chegou.\nOs pares da estrada continuam aqui.",
          "Quartermaster\nZidane's vest came in.\nThe road sets are still here too."),
    903: ("Intendente\nVivi, reservei a fita do professor.\nEla serve pra aula e pra viagem.",
          "Quartermaster\nVivi, I saved the teacher's ribbon.\nIt'll do for lessons and for travel."),
}


def equipment_text() -> str:
    lines = ["#HW filetype TEXT", "", "#HW fileid 186"]
    for number, (portuguese, english) in TEXT.items():
        lines.append(f"#HW text {number}")
        for lang in HADES_LANGUAGES:
            lines.extend((f"#HW language {lang}",
                          f"[STRT=240,3][FLIM]{portuguese if lang == 'us' else english}", ""))
    return "\n".join(lines)


def patch_equipment_ship(source: str) -> str:
    """Mantenha a primeira oferta e troque os estoques conforme a campanha."""
    source = source.lstrip("\ufeff").replace("\r\n", "\n")
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != ["2850"]:
        raise ValueError("Use a versão ativa da ponte de Cid, campo 2850")

    late = "            WindowSync( 0, 128, 643 )\n"
    revisit = (
        "            if ( VARL_GenBool_13090 != 0 ) {\n"
        "                WindowSync( 0, 128, 903 )\n"
        "            } else {\n"
        "                WindowSync( 0, 128, 900 )\n"
        "            }\n"
    )
    source = _preserve_replace(source, late, revisit)
    source = _preserve_replace(source, "WindowSync( 0, 128, 642 )", "WindowSync( 0, 128, 902 )")
    before_rain = re.search(r"(?ms)^                if \( VARL_GenBool_13038 != 0 \) \{\n.*?^                \}\n", source)
    if before_rain is None or "Menu( 2, 111 )" not in before_rain[0]:
        raise ValueError("O ramo da oferta inicial e de Narel no intendente mudou")
    old = before_rain[0]
    middle = ("                if ( VARL_GenBool_13040 != 0 ) {\n"
              "                    WindowSync( 0, 128, 901 )\n"
              "                    Wait( 3 )\n"
              "                    Menu( 2, 114 )\n"
              "                } else {\n" + indent(old, "    ") +
              "                }\n")
    return _preserve_replace(source, old, middle)


def _preserve_replace(source: str, old: str, new: str) -> str:
    if source.count(old) != 1:
        raise ValueError(f"O ramo esperado do intendente mudou: {old.strip().splitlines()[0]}")
    return source.replace(old, new, 1)


def _tables(game: Path) -> tuple[Path, ...]:
    ini = (game / "Memoria.ini").read_text(encoding="utf-8-sig")
    match = re.search(r"(?m)^FolderNames\s*=\s*(.+)$", ini)
    if not match:
        raise ValueError("FolderNames não foi encontrado no Memoria.ini")
    names = next(csv.reader([match[1]], skipinitialspace=True))
    return (*(game / name.strip() for name in names if name.strip() != LAYER_NAME), game)


def _existing_items(layers: tuple[Path, ...]) -> tuple[dict[int, tuple[str, ...]], dict[int, tuple[int, ...]]]:
    compatible: dict[int, tuple[str, ...]] = {}
    shops: dict[int, tuple[int, ...]] = {}
    ids = set(range(MID, END + len(FINAL)))
    for layer in layers:
        for name, key in (("Items.csv", 0), ("Armors.csv", 1), ("Stats.csv", 1), ("ShopItems.csv", 1)):
            table = layer / ITEMS / name
            if not table.is_file():
                continue
            if name == "Items.csv" and "#! IncludeId" not in table.read_text(encoding="utf-8-sig", errors="replace"):
                continue
            for row in _rows(table):
                item_id = int(row[key])
                if name == "ShopItems.csv":
                    if item_id == 114:
                        raise ValueError(f"A loja 114 já é usada em {table}")
                    if item_id in (111, 112, 113):
                        shops.setdefault(item_id, tuple(map(int, row[2].split(","))))
                elif item_id in ids:
                    raise ValueError(f"Equipamento {item_id} já é usado em {table}")
                elif name == "Items.csv" and START <= item_id < MID:
                    compatible.setdefault(item_id, row)
    if set(compatible) != set(range(START, MID)) or shops.keys() != {111, 112, 113}:
        raise ValueError("Os conjuntos e catálogos da etapa Coração da Âncora precisam estar ativos")
    return compatible, shops


def _with_icon(values: tuple[str, ...], item_id: int) -> str:
    return _line(*values[:6], item_id, 0, *values[8:])


def write_equipment_tiers(package: Path, game: Path) -> tuple[Path, ...]:
    """Grava uma camada com os 16 itens novos, bônus e estoques progressivos."""
    package, game = package.resolve(), game.resolve()
    if package.is_relative_to(game):
        raise ValueError("Monte o equipamento fora da instalação do jogo")
    old_items, old_stock = _existing_items(_tables(game))
    items = ["#! IncludeId\n#! IncludeAuxiliaryIds\n#! IncludeSellingPrice\n"]
    items.extend(_with_icon(row, item_id) for item_id, row in sorted(old_items.items()))
    defenses: list[str] = []
    stats: list[str] = []
    bonuses = [">SA Global+ O Fio da Nevoa - equipamentos de meio e fim\n"]
    text = {language: ([], [], []) for language in MES_LANGUAGES}
    for index, outfit in enumerate(OUTFITS):
        first_id = MID + index * 2
        stat, _, _, amount = outfit.bonus
        bonuses.append(f"Permanent\n[code=Condition] {outfit.slot}Id == {first_id} && AccessoryId == {first_id + 1} [/code]\n"
                       f"[code={stat}] {stat} + {amount} [/code]\n")
        tier = "Meio" if first_id < END else "Fim"
        for item_id, slot, piece in ((first_id, outfit.slot, outfit.first), (first_id + 1, "Accessory", outfit.second)):
            row = _piece_row(item_id, piece, slot, outfit.mask)
            items.append(_with_icon(tuple(row.rstrip("\n").split(";")), item_id))
            defenses.append(_line(piece.name, item_id, *piece.protection))
            stats.append(_line(piece.name, item_id, *piece.stats, 0, 0, 0, 0, 0))
            for language, (names, help_texts, battle_help) in text.items():
                pt = language == "us"
                names.append(_text_line(item_id, piece.name if pt else piece.english))
                help_texts.append(_text_line(item_id, _short_help(piece, outfit, pt)))
                phase = tier if pt else ("Mid" if tier == "Meio" else "Late")
                battle_help.append(_text_line(item_id, f"{outfit.character}. {phase}."))
    catalogs = {114: (*old_stock[111], *MIDDLE), 112: (*old_stock[112], *MIDDLE),
                113: (*old_stock[113], *MIDDLE, *FINAL)}
    payload = {
        ITEMS / "Items.csv": "".join(items),
        ITEMS / "Armors.csv": "".join(defenses),
        ITEMS / "Stats.csv": "".join(stats),
        ITEMS / "ShopItems.csv": "".join(_line("Equipamentos do Fio", key, ", ".join(map(str, value)))
                                        for key, value in sorted(catalogs.items())),
        ABILITIES / "AbilityFeatures.txt": "\n".join(bonuses),
    }
    for language, columns in text.items():
        for name, values in zip(("itm_name", "itm_help", "itm_btl"), columns):
            payload[Path(f"FF9_Data/embeddedasset/text/{language}/Item/{name}.mes")] = "".join(values)
    for relative, content in payload.items():
        destination = package / relative
        if destination.is_file() and destination.read_text(encoding="utf-8-sig") != content:
            raise ValueError(f"O pacote já contém outra versão de {relative}")
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding="utf-8", newline="")
    return tuple(package / filename for filename in payload)
