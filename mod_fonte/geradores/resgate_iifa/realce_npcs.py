"""Escreve realces nos diálogos autorais ativos sem copiar os bancos do jogo base."""

import csv
import re
from dataclasses import dataclass
from pathlib import Path


LANGUAGES = ("us", "uk", "jp", "gr", "fr", "it", "es")
TEXT_ROOT = Path("FF9_Data/embeddedasset/text")
YELLOW = "[C8B040][HSHD]"
NORMAL = "[C8C8C8][HSHD]"
RECORD_END = "[ENDN]"
EXPLICIT_ID = re.compile(r"\[TXID=(\d+)\]")
COLOR = re.compile(r"\[([0-9A-F]{6})\]", re.IGNORECASE)

# Cada ID usa trechos conferidos em PT-BR e no texto em inglês já ativo.
HINTS = {
    37: {
        367: (("Pântano Qu", "Qu's Marsh"),),
        368: (("Conde Petie", "Conde Petie"), ("Alexandria", "Alexandria")),
    },
    88: {
        123: (("Pântano Qu", "Qu’s Marsh"),),
        194: (("Âncora", "Anchor"),),
    },
    943: {
        520: (("ao norte daqui", "north of here"),),
        521: (("Caverna de Gelo", "Ice Cavern"),),
    },
    946: {
        278: (("luz de lado", "Side light"),),
        279: (("Vidro de Contraluz", "Angled Glass"),),
    },
    8: {
        114: (("lá no fundo", "deep inside"),),
        121: (("preso no gelo", "in the ice"),),
        148: (("três fragmentos", "Three shards"), ("Genoma", "Genome")),
        149: (("matriz de Dali", "matrix in Dali"),),
        228: (("nave do Cid", "Cid's airship"),),
        280: (("Fragmento de Gelo", "Ice Shard"),),
    },
    77: {
        379: (("escadaria a leste", "east stairs"),),
        383: (("examine o ferido", "Check on the injured man"),),
        384: (("escadaria do lado leste", "stairs on the east side"),),
        402: (("Fragmento da Chuva", "Rain Shard"),),
        405: (("passa pela rua", "through the street"),),
    },
    290: {
        460: (("em direção à vila", "toward town"),),
        479: (("fragmento da montanha", "Mountain Shard"),),
        483: (("Fragmento da Areia", "Sand Shard"),),
        486: (("voltar pra nave", "go back to the ship"),),
    },
    4: {
        260: (("Examine o rio", "Examine the river"),),
        315: (("montar a passarela", "put up the footbridge"),),
        318: (("Por entre essas raízes", "Through these roots"),),
        319: (("ponto de pouso", "landing site"),),
        320: (("Examine o rio", "Check the river"),),
        341: (("Iifa", "Iifa"),),
        346: (("Flauta das Raízes", "Root Flute"),),
        347: (("Fragmento da Raiz", "Root Shard"),),
    },
    32: {
        360: (("mercado", "market"), ("passagem para a nascente", "passage to the spring")),
        361: (("ponta da ponte", "end of the bridge"),),
        362: (("fundo do mercado", "back of the market"),),
        403: (("último carro", "last cart"),),
        426: (("Puxem o barril", "Pull the barrel"),),
        428: (("Voltem pela trilha", "Head back down the path"),),
        435: (("Iifa", "Iifa"),),
    },
    738: {
        373: (("a raiz aqui", "over here"),),
        378: (("raiz que passa junto à pedra", "down past the stone"),),
        379: (("encostá-la na pedra", "touch it to the stone"),),
        398: (("atrás daquela raiz", "behind that root"),),
    },
    50: {
        230: (("Examine o registro", "Examine the record"),),
        234: (("gira o vidro devagar", "turn the glass slowly"),),
        246: (("vidraceiro do cais", "glazier at the dock"),),
        250: (("vidro do cais", "glass from the dock"),),
        262: (("porta adiante", "door ahead"),),
    },
    186: {
        285: (("fragmento de gelo", "ice fragment"),),
        291: (("Burmecia", "Burmecia"),),
        295: (("Conde Petie", "Conde Petie"),),
        296: (("raízes de Iifa", "roots of Iifa"),),
    },
}

# Os outros idiomas dos bancos integrais do Ato 1 ainda incluem IDs retail.
BILINGUAL_BANKS = {37, 88, 943}
BILINGUAL_CAVE_ROWS = {114, 121}
QUINA_ROWS = {32: {421, 430, 433}, 738: {371, 377, 382}, 186: {290}}
COUNCIL_ROW = 141
COUNCIL_REPLY = {
    "us": (
        "“Aqueles soldados eram pessoas,\n Duque Varmont.”",
        "“Aqueles soldados eram pessoas.\n O conselho autoriza a ação.”",
    ),
    "uk": (
        "“Those soldiers were people,\n Duke Varmont.”",
        "“Those soldiers were people.\n The council authorizes action.”",
    ),
}


@dataclass(frozen=True)
class Row:
    body: str
    start: int
    end: int


def _parse_mes(text: str, origin: Path) -> dict[int, Row]:
    """Mapeia os IDs sem reserializar faixas do Hades ou espaços entre registros."""
    rows = {}
    cursor = 0
    index = 0
    while (end := text.find(RECORD_END, cursor)) >= 0:
        start = cursor
        while start < end and text[start].isspace():
            start += 1
        if tag := EXPLICIT_ID.match(text, start, end):
            index = int(tag[1])
            start = tag.end()
        if index in rows:
            raise ValueError(f"{origin}: ID de mensagem repetido {index}")
        rows[index] = Row(text[start:end], start, end)
        index += 1
        cursor = end + len(RECORD_END)
    if text[cursor:].strip():
        raise ValueError(f"{origin}: mensagem sem [ENDN] ao fim do arquivo")
    return rows


def _active_mods(game_root: Path) -> tuple[Path, ...]:
    # A ordem usada pelo jogo é FolderNames. Priorities inclui mods desativados.
    ini = game_root / "Memoria.ini"
    source = ini.read_text(encoding="utf-8-sig")
    mod = re.search(r"(?ims)^\[Mod\][ \t]*\n(.*?)(?=^\[|\Z)", source)
    folders = re.search(r"(?im)^[ \t]*FolderNames[ \t]*=[ \t]*(.+)$", mod[1]) if mod else None
    if folders is None:
        raise ValueError(f"{ini}: lista FolderNames ausente na seção Mod")
    names = next(csv.reader([folders[1]], skipinitialspace=True))
    resolved = tuple((game_root / name.strip()).resolve() for name in names if name.strip())
    if any(path == game_root or not path.is_relative_to(game_root) for path in resolved):
        raise ValueError(f"{ini}: FolderNames aponta para fora da instalação")
    return tuple(dict.fromkeys(resolved))


def _read(path: Path) -> str:
    if not path.is_file():
        return ""
    return path.read_bytes().decode("utf-8-sig")


def _highlight(body: str, phrase: str) -> str:
    # As opções de diálogo, seus controles e a cor do apontador ficam intactos.
    prose = body.partition("[CHOO]")[0]
    if prose.count(phrase) != 1:
        return body
    start = prose.index(phrase)
    colors = list(COLOR.finditer(prose[:start]))
    if colors and colors[-1][1].upper() != "C8C8C8":
        return body
    return body[:start] + YELLOW + phrase + NORMAL + body[start + len(phrase):]


def _author_row(bank: int, number: int, locale: str, original: str) -> str:
    body = original
    if bank == 88 and number == COUNCIL_ROW and locale in COUNCIL_REPLY:
        old, new = COUNCIL_REPLY[locale]
        body = body.replace(old, new, 1)
    if number in QUINA_ROWS.get(bank, ()):
        body = body.replace("[QUINA]", "[QUIN]")
    bilingual = bank in BILINGUAL_BANKS or bank == 8 and number in BILINGUAL_CAVE_ROWS
    if not bilingual or locale in {"us", "uk"}:
        for pair in HINTS.get(bank, {}).get(number, ()):
            body = _highlight(body, pair[int(locale != "us")])
    return body


def _effective_rows(mods: tuple[Path, ...], relative: Path, wanted: set[int]) -> dict[int, tuple[Path, Row]]:
    if not wanted:
        return {}
    effective = {}
    for mod in mods:
        path = mod / relative
        if not path.is_file():
            continue
        for number, row in _parse_mes(_read(path), path).items():
            if number in wanted:
                effective.setdefault(number, (mod, row))
        if len(effective) == len(wanted):
            break
    return effective


def _patch_file(content: str, existing: dict[int, Row], updates: dict[int, str]) -> str:
    replacements = ((existing[number], body) for number, body in updates.items() if number in existing)
    for row, body in sorted(replacements, key=lambda change: change[0].start, reverse=True):
        content = content[:row.start] + body + content[row.end:]
    additions = sorted((number, body) for number, body in updates.items() if number not in existing)
    if additions:
        newline = "\r\n" if "\r\n" in content else "\n"
        if content and not content.endswith(("\n", "\r")):
            content += newline
        content += newline.join(f"[TXID={number}]{body}{RECORD_END}" for number, body in additions) + newline
    return content


def write_npc_text(package: Path, game_root: Path) -> tuple[Path, ...]:
    """Adiciona ao pacote só os textos autorais que ganharam realce ou tag corrigida."""
    package = package.resolve()
    game_root = game_root.resolve()
    if package == game_root or package.is_relative_to(game_root):
        raise ValueError("Use uma pasta de preparação fora da instalação do jogo")
    mods = _active_mods(game_root)
    pending = {}
    for bank in sorted(HINTS.keys() | QUINA_ROWS.keys()):
        wanted = HINTS.get(bank, {}).keys() | QUINA_ROWS.get(bank, set())
        if bank == 88:
            wanted.add(COUNCIL_ROW)
        for locale in LANGUAGES:
            relative = TEXT_ROOT / locale / "field" / f"{bank}.mes"
            output = package / relative
            content = _read(output)
            existing = _parse_mes(content, output)
            active = _effective_rows(mods, relative, wanted - existing.keys())
            authored = {
                number: row.body for number, (mod, row) in active.items()
                if mod.name.casefold().startswith("ofiodanevoa")
            }
            authored.update((number, existing[number].body) for number in wanted & existing.keys())
            updates = {}
            for number, body in authored.items():
                if (revised := _author_row(bank, number, locale, body)) != body:
                    updates[number] = revised
            if updates:
                composed = _patch_file(content, existing, updates)
                _parse_mes(composed, output)
                pending[output] = composed

    for output, composed in pending.items():
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(composed.encode("utf-8"))
    return tuple(pending)
