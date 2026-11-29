"""Gera os conjuntos de O Fio da Névoa e encaixa suas entregas na campanha."""

import argparse
import csv
import re
from dataclasses import dataclass
from pathlib import Path
from textwrap import indent


FIRST_ID = 1400
GLIN_PIECES = (1406, 1407)
GLIN_GIFT = "VARL_GenBool_13085"
ITEMS = Path("StreamingAssets/Data/Items")
ABILITIES = Path("StreamingAssets/Data/Characters/Abilities")
MES_LANGUAGES = ("us", "uk", "jp", "gr", "fr", "it", "es")
HADES_LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")
STOCK = {
    110: tuple(range(1400, 1408)),
    111: (*range(1400, 1408), 1416, 1417),
    112: (*range(1400, 1410), 1416, 1417),
    113: tuple(range(1400, 1420)),
}


@dataclass(frozen=True)
class Piece:
    name: str
    english: str
    price: int
    icon: int
    color: int
    quality: int
    protection: tuple[int, int, int, int]
    stats: tuple[int, int, int, int] = (0, 0, 0, 0)
    ability: str = "0"


@dataclass(frozen=True)
class Outfit:
    character: str
    mask: int
    slot: str
    bonus: tuple[str, str, str, int]
    first: Piece
    second: Piece


# As peças usam ícones nativos e têm IDs, textos e combinações de bônus próprios.
SETS = (
    Outfit("Vivi", 1, "Wrist", ("Spirit", "Espírito", "Spirit", 1),
           Piece("Manguito do Quadro", "Chalkboard Cuff", 90, 13, 6, 21, (0, 6, 0, 4), (0, 0, 1, 0)),
           Piece("Fita da Primeira Aula", "First Lesson Ribbon", 130, 33, 8, 103, (0, 0, 0, 1))),
    Outfit("Quina", 5, "Armor", ("MaxHP", "PV máx.", "Max HP", 16),
           Piece("Avental da Panela", "Shared-Pot Apron", 440, 18, 9, 109, (10, 0, 0, 0), (0, 0, 0, 1)),
           Piece("Colher de Prova", "Tasting Spoon", 260, 33, 3, 104, (0, 2, 0, 1))),
    Outfit("Eiko", 6, "Wrist", ("Magic", "Magia", "Magic", 1),
           Piece("Pulseira do Coro", "Choir Bracelet", 330, 13, 10, 24, (0, 8, 0, 7), (0, 0, 0, 1)),
           Piece("Pingente da Luz Mansa", "Softlight Pendant", 410, 34, 4, 106, (0, 0, 2, 0))),
    Outfit("Glin", 10, "Wrist", ("MaxMP", "PM máx.", "Max MP", 4),
           Piece("Manguito de Duas Linhas", "Two-Thread Cuff", 220, 13, 5, 22, (0, 9, 0, 7), (0, 0, 1, 0), "AA:1"),
           Piece("Fio de Mãos Dadas", "Joined Hands Thread", 270, 33, 6, 106, (0, 0, 1, 2), (0, 0, 0, 1))),
    Outfit("Zidane", 0, "Armor", ("Speed", "Velocidade", "Speed", 1),
           Piece("Colete do Regresso", "Homecoming Vest", 730, 18, 8, 116, (13, 0, 1, 0)),
           Piece("Fivela do Trato", "Pact Buckle", 420, 31, 9, 108, (0, 2, 0, 0), (0, 0, 0, 1))),
    Outfit("Garnet", 2, "Head", ("MaxMP", "PM máx.", "Max MP", 6),
           Piece("Diadema da Testemunha", "Witness Circlet", 620, 29, 4, 110, (0, 0, 10, 0)),
           Piece("Broche do Conselho", "Council Brooch", 470, 35, 9, 107, (0, 0, 1, 0), (0, 0, 0, 1))),
    Outfit("Steiner", 3, "Armor", ("Defence", "Defesa", "Defence", 1),
           Piece("Cota do Sino de Bronze", "Bellguard Mail", 860, 19, 11, 118, (15, 0, 1, 0)),
           Piece("Insígnia de Serviço", "Service Insignia", 440, 20, 2, 109, (0, 1, 0, 0), (0, 1, 0, 0))),
    Outfit("Beatrix", 11, "Wrist", ("Strength", "Força", "Strength", 1),
           Piece("Manopla da Escolha", "Chosen Oath Gauntlet", 590, 13, 2, 28, (0, 10, 0, 10), (0, 0, 1, 0)),
           Piece("Fita dos Nomes", "Rollcall Ribbon", 430, 33, 1, 109, (0, 0, 2, 0), (0, 0, 0, 1))),
    Outfit("Freya", 4, "Armor", ("Spirit", "Espírito", "Spirit", 1),
           Piece("Cota da Chuva Serena", "Soft Rain Mail", 730, 19, 8, 115, (13, 0, 2, 0)),
           Piece("Fivela do Mensageiro", "Courier Buckle", 360, 31, 7, 107, (0, 0, 0, 2), (0, 1, 0, 0))),
    Outfit("Amarant", 7, "Wrist", ("Speed", "Velocidade", "Speed", 1),
           Piece("Faixas do Desvio", "Bypass Wraps", 510, 13, 14, 27, (0, 11, 0, 9)),
           Piece("Nó da Guarda", "Guard Knot", 380, 33, 14, 108, (0, 2, 0, 0), (0, 1, 0, 0))),
)

SLOT = {"Wrist": 1, "Head": 2, "Armor": 3, "Accessory": 4}
ATTR_PT = ("Velocidade", "Força", "Magia", "Espírito")
ATTR_EN = ("Speed", "Strength", "Magic", "Spirit")
SHIPPING_STORY = (
    "( General_ScenarioCounter >= 12060 ) && ( VARL_GenBool_13034 != 0 )"
    " && ( ( General_FieldEntrance == 693 ) || ( General_FieldEntrance == 694 ) )"
)


def _rows(path: Path):
    for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        if line and not line.lstrip().startswith("#"):
            yield tuple(col.strip() for col in line.split(";"))


def _active(game: Path, package: Path) -> tuple[Path, ...]:
    ini = (game / "Memoria.ini").read_text(encoding="utf-8-sig")
    match = re.search(r"(?m)^FolderNames\s*=\s*(.+)$", ini)
    if not match:
        raise ValueError("A instalação deve informar os mods em FolderNames")
    layers = []
    for name in next(csv.reader([match[1]], skipinitialspace=True)):
        root = (game / name.strip()).resolve()
        if root.is_dir() and root not in (package, (game / "OFioDaNevoaCoracaoAncora").resolve()):
            layers.append(root)
    return (*layers, game)


def _shop_102(layers: tuple[Path, ...]) -> tuple[int, ...]:
    for layer in layers:
        path = layer / ITEMS / "ShopItems.csv"
        if path.is_file():
            for row in _rows(path):
                if int(row[1]) == 102:
                    old = tuple(map(int, row[2].split(",")))
                    return tuple(dict.fromkeys((*old, FIRST_ID, FIRST_ID + 1)))
    raise ValueError("O catálogo da Vila da etapa Iifa é necessário")


def _check_ids(layers: tuple[Path, ...]) -> None:
    planned = set(range(FIRST_ID, FIRST_ID + len(SETS) * 2))
    for root in layers:
        for name, reserved in (("Items.csv", planned), ("Armors.csv", planned),
                               ("Stats.csv", planned), ("ShopItems.csv", set(STOCK))):
            table = root / ITEMS / name
            if not table.is_file():
                continue
            explicit = name != "Items.csv" or "#! IncludeId" in table.read_text(encoding="utf-8-sig", errors="replace")
            index = int(name != "Items.csv")
            existing = {int(row[index]) if explicit else n for n, row in enumerate(_rows(table))}
            if collision := reserved.intersection(existing):
                raise ValueError(f"IDs já presentes em {table}: {sorted(collision)}")


def _line(*values) -> str:
    return ";".join(map(str, values)) + "\n"


def _piece_row(identifier: int, piece: Piece, slot: str, mask: int) -> str:
    item_type = tuple(int(index == SLOT[slot]) for index in range(8))
    character_mask = tuple(int(index == mask) for index in range(12))
    order = (107 if slot == "Wrist" else 131 if slot == "Head" else 174 if slot == "Armor" else 228)
    return _line(identifier, -1, identifier, -1, piece.price, piece.price // 2,
                 piece.icon, piece.color, piece.quality, identifier, piece.ability,
                 *item_type, order, *character_mask, f"# {piece.name}")


def _text_line(identifier: int, text: str) -> str:
    return f"[TXID={identifier}]{text}[ENDN]"


def _short_help(piece: Piece, outfit: Outfit, pt: bool) -> str:
    attributes = ATTR_PT if pt else ATTR_EN
    modifiers = [f"{name} +{value}." for name, value in zip(attributes, piece.stats) if value]
    base = (" ".join(modifiers) + "\n") if modifiers else ""
    _, bonus_pt, bonus_en, power = outfit.bonus
    return base + (f"{outfit.character}. Par: {bonus_pt} +{power}." if pt else
                   f"{outfit.character}. Pair: {bonus_en} +{power}.")


def write_exclusive_items(package: Path, game: Path) -> tuple[Path, ...]:
    """Junte as tabelas, catálogos e bônus aos outros dados deste complemento."""
    package, game = package.resolve(), game.resolve()
    if package.is_relative_to(game):
        raise ValueError("Gere o pacote fora da biblioteca Steam")
    layers = _active(game, package)
    _check_ids(layers)
    inventory = ["#! IncludeId\n#! IncludeAuxiliaryIds\n#! IncludeSellingPrice\n"]
    armor, stats = ([] for _ in range(2))
    features = [">SA Global+ O Fio da Nevoa - pares de viagem\n"]
    localizations = {locale: ([], [], []) for locale in MES_LANGUAGES}
    for offset, outfit in enumerate(SETS):
        first_id = FIRST_ID + offset * 2
        stat, _, _, amount = outfit.bonus
        features.append(f"Permanent\n[code=Condition] {outfit.slot}Id == {first_id} && AccessoryId == {first_id + 1} [/code]\n"
                        f"[code={stat}] {stat} + {amount} [/code]\n")
        for identifier, slot, piece in ((first_id, outfit.slot, outfit.first), (first_id + 1, "Accessory", outfit.second)):
            inventory.append(_piece_row(identifier, piece, slot, outfit.mask))
            armor.append(_line(piece.name, identifier, *piece.protection))
            stats.append(_line(piece.name, identifier, *piece.stats, 0, 0, 0, 0, 0))
            for locale, (names, helps, battle_helps) in localizations.items():
                pt = locale == "us"
                names.append(_text_line(identifier, piece.name if pt else piece.english))
                helps.append(_text_line(identifier, _short_help(piece, outfit, pt)))
                battle_helps.append(_text_line(identifier, f"Equipamento de {outfit.character}." if pt else
                                               f"{outfit.character}'s equipment."))

    stocks = {102: _shop_102(layers), **STOCK}
    payload = {
        ITEMS / "Items.csv": "".join(inventory),
        ITEMS / "Armors.csv": "".join(armor),
        ITEMS / "Stats.csv": "".join(stats),
        ITEMS / "ShopItems.csv": "".join(_line("Equipamentos do Fio", key, ", ".join(map(str, products)))
                                        for key, products in stocks.items()),
        ABILITIES / "AbilityFeatures.txt": "\n".join(features),
    }
    for locale, columns in localizations.items():
        for filename, entries in zip(("itm_name", "itm_help", "itm_btl"), columns):
            payload[Path(f"FF9_Data/embeddedasset/text/{locale}/Item/{filename}.mes")] = "".join(entries)
    for relative, value in payload.items():
        path = package / relative
        if path.exists() and path.read_text(encoding="utf-8-sig") != value:
            raise ValueError(f"O complemento já contém dados diferentes em {relative}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value, encoding="utf-8", newline="")
    return tuple(package / relative for relative in payload)


def _replace(source: str, old: str, new: str) -> str:
    if source.count(old) != 1:
        raise ValueError(f"Âncora de equipamento ausente ou repetida: {old.splitlines()[0]}")
    return source.replace(old, new, 1)


def _gift(message: int) -> str:
    entries = "".join(f"    if ( GetItemFullCount({item}) == 0 ) {{\n"
                      f"        AddItem( ConvertRegularItemId({item}), 1 )\n    }}\n" for item in GLIN_PIECES)
    return (f"if ( ( VARL_GenBool_13037 != 0 ) && ( {GLIN_GIFT} == 0 ) ) {{\n{entries}"
            f"    set {GLIN_GIFT} = 1\n    WindowSync( 0, 16, {message} )\n}}\n")


def patch_glin_gift(source: str) -> str:
    """Encaixe o presente na entrada de Glin, depois de Cura e do nível inicial."""
    text = source.lstrip("\ufeff").replace("\r\n", "\n")
    if re.findall(r"(?m)^#HW fileid (\d+)\b", text) != ["308"]:
        raise ValueError("Use só o campo 308 com a saída de Burmecia")
    anchor = "        WindowSync( 0, 16, 160 ) // Glin entrou para o grupo!\n"
    return _replace(text, anchor, anchor + indent(_gift(660), "        "))


def _guard(body: str) -> str:
    return f"    if ( {SHIPPING_STORY} ) {{\n{indent(body, '        ')}    }}\n"


def _shop_talk() -> str:
    return """\
ifnot ( IsMovementEnabled ) {
    return
}
DisableMove(  )
DisableMenu(  )
TurnTowardObject( 250, 12 )
WaitTurn(  )
""" + _gift(644) + """\
if ( VARL_GenBool_13063 != 0 ) {
    WindowSync( 0, 128, 643 )
    Wait( 3 )
    Menu( 2, 113 )
} else {
    if ( VARL_GenBool_13045 != 0 ) {
        WindowSync( 0, 128, 642 )
        Wait( 3 )
        Menu( 2, 112 )
    } else {
        if ( VARL_GenBool_13038 != 0 ) {
            WindowSync( 0, 128, 641 )
            Wait( 3 )
            Menu( 2, 111 )
        } else {
            WindowSync( 0, 128, 640 )
            Wait( 3 )
            Menu( 2, 110 )
        }
    }
}
Wait( 3 )
EnableMenu(  )
EnableMove(  )
return
"""


def patch_cid_equipment(source: str) -> str:
    """Crie um fornecedor à esquerda de Cid sem alterar a navegação da ponte."""
    source = source.lstrip("\ufeff").replace("\r\n", "\n")
    if re.findall(r"(?m)^#HW fileid (\d+)\b", source) != ["2850"]:
        raise ValueError("Use apenas a ponte atual de Cid, campo 2850")
    cid = "            InitObject( 2, 0 ) // Cid\n"
    source = _replace(source, cid, cid + "            InitObject( 4, 0 ) // Intendente\n")
    actor = """\
SetModel( 73, 100 )
CreateObject( -770, -688 )
MoveInstantXZY( -770, -188, -688 )
TurnInstant( 144 )
SetStandAnimation( 2241 )
SetWalkAnimation( 2250 )
SetRunAnimation( 2243 )
SetLeftAnimation( 2248 )
SetRightAnimation( 2246 )
SetObjectLogicalSize( 18, 20, 36 )
SetAnimationStandSpeed( 14, 16, 18, 20 )
SetHeadFocusMask( 64, 1 )
SetObjectFlags( 5 )
SetPathing( 1 )
return
"""
    init, loop = "Function Region4_Init\n", "Function Region4_Loop\n"
    source = _replace(source, init, init + _guard(actor))
    source = _replace(source, loop, loop + _guard("return\n"))
    function = "#HW newfunction 3\nFunction Region4_SpeakBTN\n" + _guard(_shop_talk()) + "    return\n\n\n"
    return _replace(source, "#HW newentry PC0\n", function + "#HW newentry PC0\n")


def exclusive_items_text() -> str:
    rows = {
        186: {
            640: ("Intendente\nSeparei os pares de viagem\nque pediram para levar na nave.",
                  "Quartermaster\nThese travel sets were ordered\nfor the airship crew."),
            641: ("Intendente\nFreya deixou o seu par de viagem\ncom a gente depois de Burmecia.",
                  "Quartermaster\nFreya left her travel set with us\nafter Burmecia."),
            642: ("Intendente\nZidane voltou. Separei o colete\ne a fivela dele junto dos outros.",
                  "Quartermaster\nZidane's back. His vest and buckle\nare with the other kits."),
            643: ("Intendente\nBeatrix deixou o estoque pronto\npara as duas equipes.",
                  "Quartermaster\nBeatrix readied the supplies\nfor both teams."),
            644: ("Intendente\nGlin, o manguito e o fio são seus.\nEiko pediu que eu guardasse.",
                  "Quartermaster\nGlin, this cuff and thread are yours.\nEiko asked me to save them."),
        },
        8: {
            660: ("[EIKO]\nGlin, o manguito e o fio são seus.\nJuntos, dão um pouco mais de PM.",
                  "[EIKO]\nGlin, the cuff and thread are yours.\nTogether they give a little more MP."),
        },
    }
    lines = ["#HW filetype TEXT", ""]
    for bank, text_ids in rows.items():
        lines.append(f"#HW fileid {bank}")
        for number, (pt, en) in text_ids.items():
            lines.append(f"#HW text {number}")
            for locale in HADES_LANGUAGES:
                lines.extend((f"#HW language {locale}", f"[STRT=235,3][FLIM]{pt if locale == 'us' else en}", ""))
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("game", type=Path)
    args = parser.parse_args()
    result = write_exclusive_items(args.package, args.game)
    print(f"{len(result)} arquivos gerados para os dez conjuntos.")
