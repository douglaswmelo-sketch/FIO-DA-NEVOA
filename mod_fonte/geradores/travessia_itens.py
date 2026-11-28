"""Source transformations for the Act 1 opening supplies and inherited Gil rewards."""

from collections.abc import MutableMapping


def _replace_once(text: str, old: str, new: str, label: str) -> str:
    if "\n" in text:
        old = old.replace("\n", "\n")
        new = new.replace("\n", "\n")
    # Match a whole indentation level, including the line boundary.
    anchor = "\n" + old
    if text.count(anchor) != 1:
        raise ValueError(f"Trecho de {label} não encontrado de forma inequívoca")
    return text.replace(anchor, "\n" + new, 1)


def patch_opening(text: str) -> str:
    """Give Vivi a full bar after leveling, and top up only missing consumables."""
    if "#HW fileid 70 " not in text or "SetCharacterLevel( 1, 12 )" not in text:
        raise ValueError("A abertura esperada é o campo 70 com Vivi no nível 12")
    return _replace_once(
        text,
        "        AddItem( 236, 8 ) // Potion\n"
        "        AddItem( 238, 2 ) // Ether\n"
        "        AddItem( 240, 2 ) // Phoenix Down\n",
        "        SetHP( 1, 9999 ) // Recupera o HP depois de ajustar o nivel\n"
        "        SetMP( 1, 999 ) // Recupera o MP depois de ajustar o nivel\n"
        "        if ( GetItemCount(236) < 8 ) {\n"
        "            AddItem( 236, ( 8 - GetItemCount(236) ) ) // Potion\n"
        "        }\n"
        "        if ( GetItemCount(237) < 2 ) {\n"
        "            AddItem( 237, ( 2 - GetItemCount(237) ) ) // Hi-Potion\n"
        "        }\n"
        "        if ( GetItemCount(238) < 2 ) {\n"
        "            AddItem( 238, ( 2 - GetItemCount(238) ) ) // Ether\n"
        "        }\n",
        "suprimentos da abertura",
    )


def patch_village_treasure(text: str) -> str:
    """Limit the synthesis shop chest to 250 Gil in the mod timeline."""
    if "#HW fileid 1455 " not in text:
        raise ValueError("O baú esperado é o da loja de síntese no campo 1455")
    return _replace_once(
        text,
        "                set Treasure_Gil = 2000\n",
        "                if ( General_ScenarioCounter >= 12000 ) {\n"
        "                    set Treasure_Gil = 250\n"
        "                } else {\n"
        "                    set Treasure_Gil = 2000\n"
        "                }\n",
        "baú da Vila dos Magos",
    )


def patch_dock_treasure(text: str) -> str:
    """Limit the dock pickup to 400 Gil in the mod timeline."""
    if "#HW fileid 2458 " not in text:
        raise ValueError("O tesouro esperado é o do cais no campo 2458")
    return _replace_once(
        text,
        "                set Treasure_Item = 5832\n"
        "                SetTextVariable( 0, 5832 )\n",
        "                if ( General_ScenarioCounter >= 12000 ) {\n"
        "                    set Treasure_Item = 1400\n"
        "                    SetTextVariable( 0, 1400 )\n"
        "                } else {\n"
        "                    set Treasure_Item = 5832\n"
        "                    SetTextVariable( 0, 5832 )\n"
        "                }\n",
        "tesouro do cais de Alexandria",
    )


def apply_items_balance(scripts: MutableMapping[int, str]) -> None:
    changes = {
        70: patch_opening(scripts[70]),
        1455: patch_village_treasure(scripts[1455]),
        2458: patch_dock_treasure(scripts[2458]),
    }
    scripts.update(changes)
