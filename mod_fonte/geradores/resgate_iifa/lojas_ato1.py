"""Revisa os comerciantes alcançáveis na Vila dos Magos Negros e em Alexandria."""

import argparse
from pathlib import Path
import re


LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")
BANKS = {37: "Black Mage Village (1)", 946: "Alexandria (Ruin)"}

# field, merchant function, original menu, campaign menu, bank, greeting
MERCHANTS = (
    (1455, "Black_MageA_SpeakBTN", 35, 104, 37, 492),
    (1456, "Black_MageB_SpeakBTN", 9, 102, 37, 491),
    (1460, "Black_MageA_SpeakBTN", 28, 101, 37, 490),
    (2452, "LibrarianA_SpeakBTN", 11, 103, 946, 320),
    (2453, "GrandpaC_SpeakBTN", 36, 105, 946, 321),
    (2456, "Stiltzkin_SpeakBTN", None, None, 946, 322),
)

STOCKS = {
    101: ("Vila dos Magos Negros - provisoes", (236, 240, 241, 242, 243, 244)),
    102: ("Vila dos Magos Negros - equipamentos", (
        70, 71, 88, 89, 90, 112, 114, 115, 116, 117, 149, 150, 152,
    )),
    103: ("Alexandria - provisoes e equipamentos", (
        72, 73, 79, 88, 89, 90, 91, 92, 112, 114, 115, 116, 117, 118,
        149, 150, 152, 236, 237, 240, 241, 242, 243, 244, 253,
    )),
}

# Copia ingredientes e resultados de receitas existentes para as novas bancadas.
RECIPE_SHOPS = {16: (104, 105), 17: (105,), 26: (104, 105), 27: (104, 105), 28: (104, 105)}
RECIPE_FEES = {16: 1700, 26: 350, 27: 500}

GREETINGS = {
    490: (
        "Mago Negro Nº 163\nLeve umas {poções}.\nÉ bom ter com que contar.",
        "Black Mage No. 163\nTake a few {potions}.\nIt helps to have something to count on.",
    ),
    491: (
        "Mago Negro Nº 239\nTemos {cajados} e roupas de viagem.\nDá para experimentar antes.",
        "Black Mage No. 239\nWe have {staves} and travelling clothes.\nGo ahead and try them on.",
    ),
    492: (
        "Mago Negro Nº 192\nTraga seus materiais.\nO Gato Preto ainda faz {síntese}.",
        "Black Mage No. 192\nBring your materials.\nThe Black Cat still offers {synthesis}.",
    ),
    320: (
        "Lojista\nSeparei {provisões} e equipamento\npara quem vai pegar a estrada.",
        "Shopkeeper\nI've set aside {supplies} and gear\nfor anyone taking to the road.",
    ),
    321: (
        "Artesão\nA bancada de {síntese} voltou a funcionar.\nPosso aproveitar o que você trouxer.",
        "Artisan\nThe {synthesis} bench is running again.\nI can work with what you bring.",
    ),
    322: (
        "Stiltzkin\n{Poção}, {Superpoção} e {Antídoto}.\nO pacote sai por {250 Gil}.",
        "Stiltzkin\nA {Potion}, a {Hi-Potion}, and an {Antidote}.\nThe bundle goes for {250 gil}.",
    ),
    323: (
        "Stiltzkin\nAqui estão suas provisões, kupo!",
        "Stiltzkin\nHere are your supplies, kupo!",
    ),
    324: (
        "Stiltzkin\nFaltou Gil. Posso guardar o pacote.",
        "Stiltzkin\nYou're short on gil. I can hold the bundle.",
    ),
    325: (
        "Stiltzkin\nVocê já levou o pacote que eu trouxe.",
        "Stiltzkin\nYou've already got the bundle I brought.",
    ),
    326: (
        "Stiltzkin\nPrecisa de espaço para cada item\ndo pacote, kupo.",
        "Stiltzkin\nYou need room for every item\nin the bundle, kupo.",
    ),
}

MOVEMENT_GUARD = """    ifnot ( IsMovementEnabled ) {
        return
    }
"""

CAMPAIGN_SHOP = """    if ( General_ScenarioCounter >= 12000 ) {{
        set VAR_GlobBool_158 = 0
        DisableMove(  )
        if ( VAR_GlobBool_144 == 0 ) {{
            DisableMenu(  )
        }}
        SetTriangleFlagMask( 127 )
        WaitTurn(  )
        set VAR_GlobUInt8_16 = GetEntryAngle(255)
        TurnTowardObject( 250, 32 )
        WaitTurn(  )
{service}        set VAR_GlobBool_158 = 1
        SetTriangleFlagMask( 255 )
        if ( VAR_GlobBool_144 == 0 ) {{
            EnableMenu(  )
        }}
        EnableMove(  )
        TimedTurn( VAR_GlobUInt8_16, 16 )
        WaitTurn(  )
        return
    }}
"""

STANDARD_SERVICE = """        WindowSync( 0, 128, {greeting} )
        Wait( 3 )
        Menu( 2, {shop_id} )
        Wait( 3 )
"""

STILTZKIN_SERVICE = """        if ( VARL_GenBool_13055 != 0 ) {
            WindowSync( 0, 128, 325 )
        } else {
            WindowSync( 1, 128, 322 )
            if ( GetDialogChoice == 0 ) {
                if ( ( ( GetItemCount(236) >= 99 ) || ( GetItemCount(237) >= 99 ) ) || ( GetItemCount(243) >= 99 ) ) {
                    WindowSync( 0, 128, 326 )
                } else {
                    if ( GetGil < 250 ) {
                        WindowSync( 0, 128, 324 )
                    } else {
                        RemoveGil( 250 )
                        AddItem( 236, 1 )
                        AddItem( 237, 1 )
                        AddItem( 243, 1 )
                        set VARL_GenBool_13055 = 1
                        RunSoundCode3( 53248, 108, 0, -128, 125 )
                        WindowSync( 0, 128, 323 )
                    }
                }
            }
        }
"""


def patch_fields(ato1_source: str, synthesis_source: str) -> dict[int, str]:
    """Extrai os campos instalados e insere o atendimento de campanha."""
    source = ato1_source.lstrip("\ufeff").replace("\r\n", "\n")
    marker = re.compile(r"(?m)^#HW fileid (\d+)\b")
    matches = list(marker.finditer(source))
    fields = {
        int(current[1]): source[current.start():next_field.start()]
        for current, next_field in zip(matches, matches[1:])
    }
    if matches:
        fields[int(matches[-1][1])] = source[matches[-1].start():]
    synthesis = synthesis_source.lstrip("\ufeff").replace("\r\n", "\n")
    sections = re.findall(r"(?ms)^#HW fileid 1455\b.*?(?=^#HW fileid |\Z)", synthesis)
    if len(sections) != 1 or "set Treasure_Gil = 250" not in sections[0]:
        raise ValueError("A loja de síntese precisa do campo 1455 da Travessia balanceada.")
    fields[1455] = sections[0]
    patched = {}
    for field, function, old, new, _, greeting in MERCHANTS:
        body = fields[field]
        choices = [
            match for match in re.finditer(
                rf"(?ms)^Function {function}\n.*?(?=^Function |^#HW|\Z)",
                body,
            )
            if old is None or f"Menu( 2, {old} )" in match[0]
        ]
        if len(choices) != 1:
            raise ValueError(f"Comerciante {function} ambíguo/ausente em {field}.")
        entry = choices[0]
        anchor = f"Function {function}\n{MOVEMENT_GUARD}"
        if not entry[0].startswith(anchor) or "General_ScenarioCounter >= 12000" in entry[0]:
            raise ValueError(f"Verifique o bloqueio de interação original em {field}.")
        offset = entry.start() + len(anchor)
        service = (
            STILTZKIN_SERVICE if new is None
            else STANDARD_SERVICE.format(greeting=greeting, shop_id=new)
        )
        branch = CAMPAIGN_SHOP.format(service=service)
        patched[field] = (
            "#HW filetype FIELDSCRIPT\n\n" + body[:offset] + branch + body[offset:]
        )
    return patched


def shop_text() -> str:
    """Devolve as saudações esparsas no formato de importação do Hades."""
    out = ["#HW filetype TEXT", ""]
    for bank, name in BANKS.items():
        out.append(f"#HW fileid {bank} // {name}")
        greetings = sorted(entry[5] for entry in MERCHANTS if entry[4] == bank)
        if bank == 946:
            greetings.extend((323, 324, 325, 326))
        for greeting in greetings:
            out.append(f"#HW text {greeting}")
            portuguese, english = GREETINGS[greeting]
            for language in LANGUAGES:
                body = portuguese if language == "us" else english
                lines = len(body.splitlines())
                body = body.replace("{", "[C8B040][HSHD]").replace("}", "[C8C8C8][HSHD]")
                if greeting == 322:
                    options = "Comprar\n[MOVE=18,0]Agora não" if language == "us" else "Buy\n[MOVE=18,0]Not now"
                    message = f"[STRT=244,{lines + 2}][PCHC=2,1][IMME]{body}\n[CHOO][MOVE=18,0]{options}"
                else:
                    message = f"[STRT=244,{lines}][FLIM]{body}"
                out.extend((f"#HW language {language}", message, ""))
    return "\n".join(out)


def write_shop_items(mod_root: Path, game_root: Path) -> Path:
    """Grava três catálogos do mod sem substituir os outros IDs do Memoria."""
    subdir = Path("StreamingAssets/Data/Items")
    retail = game_root / subdir
    shop_ids = {
        int(columns[1])
        for line in (retail / "ShopItems.csv").read_text(encoding="utf-8-sig").splitlines()
        if not line.startswith("#") and len(columns := line.split(";")) > 1 and columns[1].isdigit()
    }
    all_items = {
        int(identifier)
        for line in (retail / "Items.csv").read_text(encoding="utf-8-sig").splitlines()
        if (identifier := line.split(";", 1)[0]).isdigit()
    }
    campaign_ids = set(STOCKS).union(*(set(shops) for shops in RECIPE_SHOPS.values()))
    if shared := shop_ids.intersection(campaign_ids):
        raise ValueError(f"O jogo base já usa os IDs {sorted(shared)}.")
    rows = ["# Comment;Id;Items", "# ;Int32;Int32[]"]
    for shop_id, (name, items) in STOCKS.items():
        if not items or len(set(items)) != len(items) or not set(items) <= all_items:
            raise ValueError(f"Estoque inválido para a loja {shop_id}.")
        rows.append(f"{name};{shop_id};" + ", ".join(str(item) for item in items))
    output = mod_root / subdir / "ShopItems.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(rows) + "\n", encoding="utf-8")
    return output


def write_synthesis(mod_root: Path, game_root: Path) -> Path:
    """Grava as receitas das duas novas bancadas e suas taxas de campanha."""
    subdir = Path("StreamingAssets/Data/Items")
    retail = game_root / subdir / "Synthesis.csv"
    original = {
        int(columns[1]): columns
        for line in retail.read_text(encoding="cp1252").splitlines()
        if line and not line.startswith("#") and (columns := line.split(";"))[1].isdigit()
    }
    active_shops = {
        int(shop) for recipe in original.values() for shop in recipe[2].split(",")
    }
    if overlap := active_shops.intersection(shop for shops in RECIPE_SHOPS.values() for shop in shops):
        raise ValueError(f"O jogo base já usa as bancadas {sorted(overlap)}.")
    rows = ["#! UseShopList", "# Comment;Id;Shops;Price;Result;Ingredients"]
    for recipe_id, shops in RECIPE_SHOPS.items():
        new_id = 1000 + recipe_id
        if new_id in original:
            raise ValueError(f"O jogo base já usa a receita {new_id}.")
        name, _, retail_shops, price, result, ingredients = original[recipe_id][:6]
        required_shops = {35 if shop == 104 else 36 for shop in shops}
        if not required_shops <= {int(shop) for shop in retail_shops.split(",")}:
            raise ValueError(f"A receita {recipe_id} não pertence às bancadas originais.")
        fee = RECIPE_FEES.get(recipe_id, int(price))
        destinations = ", ".join(str(shop) for shop in shops)
        rows.append(f"{name};{new_id};{destinations};{fee};{result};{ingredients}")
    output = mod_root / subdir / "Synthesis.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(rows) + "\n", encoding="utf-8")
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ato1", type=Path, required=True)
    parser.add_argument("--travessia-fields", type=Path, required=True)
    parser.add_argument("--game", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    options = parser.parse_args()
    fields = patch_fields(options.ato1.read_text(encoding="utf-8-sig"),
                          options.travessia_fields.read_text(encoding="utf-8-sig"))
    options.out.mkdir(parents=True, exist_ok=True)
    for field, source in fields.items():
        (options.out / f"campo-{field}.txt").write_text(source, encoding="utf-8")
    (options.out / "lojas_textos.txt").write_text(shop_text(), encoding="utf-8")
    write_shop_items(options.out / "steam", options.game)
    write_synthesis(options.out / "steam", options.game)


if __name__ == "__main__":
    main()
