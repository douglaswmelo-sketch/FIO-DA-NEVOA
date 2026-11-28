"""Registra a posse do fragmento de gelo e atualiza a escolha de Vivi."""

import re
from pathlib import Path
from textwrap import indent


ITEM = 1004
POSSE_REGISTRADA = "VARL_GenBool_13035"
LANGUAGES = {"us": "us", "en": "uk", "jp": "jp", "de": "gr", "fr": "fr", "it": "it", "sp": "es"}

DIALOGUE = {
    146: ("Perto do fragmento, a Névoa\nfica estável. Isso te dá tempo.",
          "The Mist steadies near the shard.\nThat buys you time."),
    148: ("Com três fragmentos e o padrão\nde um Genoma, dá pra ajudar só você.\nAs peças se danificariam.",
          "Three shards and a Genome pattern\ncould help you alone. The shards\nwould be damaged in the process."),
    149: ("Pra ajudar a vila inteira, precisamos\ndos cinco e da matriz de Dali.",
          "To help the whole village, we need\nall five and the matrix in Dali."),
    151: ("O Duque também está atrás deles.\nVocê tem certeza?", "The duke is after them too.\nAre you sure?"),
    280: ("Vivi guardou o Fragmento de Gelo.", "Vivi took the Ice Shard."),
}
INVENTORY = {
    "imp_name.mes": ("Fragmento de Gelo", "Ice Shard"),
    "imp_help.mes": ("Estabiliza a Névoa por um tempo.", "Helps steady the Mist for a while."),
    "imp_skin.mes": ("Um dos cinco fragmentos da Âncora.\nVivi o retirou da Caverna de Gelo.\nSeu brilho reagiu quando Glin despertou.",
                     "One of the Anchor's five shards.\nVivi took it from the Ice Cavern.\nIt shone when Glin woke."),
}


def _register() -> str:
    return (
        f"if ( {POSSE_REGISTRADA} == 0 ) {{\n"
        f"    if ( GetItemCount(ConvertKeyItemId({ITEM})) == 0 ) {{\n"
        f"        AddItem( ConvertKeyItemId({ITEM}), 1 )\n"
        "    }\n"
        f"    set {POSSE_REGISTRADA} = 1\n"
        "    WindowSync( 0, 16, 280 )\n"
        "}\n"
    )


def after_kuja_memory(source: str) -> str:
    marker = "        WindowSyncEx( 4, 0, 128, 128 ) // Vivi: nao estou travando mais\n"
    if source.count(marker) != 1:
        raise ValueError("Campo 308: não encontrei a fala que encerra a memória de Kuja")
    return source.replace(marker, marker + indent(_register(), "        "), 1)


def recover_before_departure(source: str) -> str:
    """Completa a posse nos saves que já passaram pela memória de Kuja."""
    block = re.search(r"(?ms)^Function Region4_Talk\n.*?(?=^#HW |\Z)", source)
    if not block or "set VARL_GenBool_13034 = 1" not in block[0]:
        raise ValueError("Campo 311: ação de embarque com Cid ausente")
    marker = r"(?m)^([ \t]*)if \( GetDialogChoice == 0 \) \{\n"
    body, count = re.subn(marker, lambda m: m[0] + indent(_register(), m[1] + "    "), block[0])
    if count != 1:
        raise ValueError("Campo 311: escolha de embarque com Cid ausente ou repetida")
    return source[:block.start()] + body + source[block.end():]


def cave_text_rows() -> str:
    out = []
    for index, variations in DIALOGUE.items():
        out.append(f"#HW text {index}")
        for lang in LANGUAGES:
            out.append(f"#HW language {lang}")
            # As falas de Eiko conservam a âncora da personagem.
            placement = "[MPOS=38,130][FLIM]" if index == 280 else ""
            out.extend((f"[STRT=222,{3 if index == 148 else 2}]{placement}{variations[lang != 'us']}", ""))
    return "\n".join(out)


def write_inventory(package: Path, contraluz: Path) -> None:
    for lang in LANGUAGES.values():
        folder = Path("FF9_Data", "EmbeddedAsset", "Text", lang, "KeyItem")
        for name, variations in INVENTORY.items():
            previous = (contraluz / folder / name).read_text(encoding="utf-8-sig")
            if f"[TXID={ITEM}]" in previous:
                raise ValueError(f"ID {ITEM} já ocupado em {folder / name}")
            dest = package / folder / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(f"{previous}[TXID={ITEM}]{variations[lang != 'us']}[ENDN]", encoding="utf-8")
