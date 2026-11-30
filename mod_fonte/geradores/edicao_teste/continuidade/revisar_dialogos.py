"""Aplica a revisão de falas da campanha aos bancos de texto ativos."""

from pathlib import Path
import re

from realce_npcs import (
    LANGUAGES,
    NORMAL,
    TEXT_ROOT,
    YELLOW,
    _active_mods,
    _effective_rows,
    _highlight,
    _parse_mes,
    _patch_file,
    _read,
)


def _gold(words: str) -> str:
    return YELLOW + words + NORMAL


# Mantém as falas existentes, incluindo opções de menu e tags de locutor.
HIGHLIGHTS = {
    (8, 1120): ("nave do Cid", "Cid's airship"),
    (50, 273): ("atrás dos dutos", "behind the pipes"),
    (50, 960): ("fale comigo", "speak"),
    (77, 382): ("na rua de baixo", "lower street"),
    (738, 416): ("por onde vocês entraram", "the way you came"),
}

# Somente a passagem indicada muda. As quebras e dimensões das caixas
# continuam limitadas à área das janelas de mapa de FFIX.
REVISIONS = {
    (3, 1104): (
        221,
        (
            "O selo parecia certo. Eu devia ter\nperguntado de quem era a ordem.",
            "O selo autorizava as obras.\nEu devia ter conferido o destino.",
        ),
        (
            "The seal looked right. I should\nhave asked who gave the order.",
            "The seal was for the rebuilding.\nI should've checked the destination.",
        ),
    ),
    (37, 960): (
        228,
        (
            f"A aula vai começar. {_gold('Unidade Zero')}\ntem uma coisa para dizer à turma.",
            f"A aula vai começar. Fale com a\n{_gold('Unidade Zero')}. Quer falar com a turma.",
        ),
        (
            f"Class is about to start. {_gold('Unit Zero')}\nhas something to tell everyone.",
            f"Class is about to start. Speak to\n{_gold('Unit Zero')}. There's something to share.",
        ),
    ),
    (50, 582): (
        230,
        (
            "Vamos ter de desligar por lá.",
            "Podemos desviar o ar por lá.",
        ),
        (
            "We'll have to shut them down there.",
            "We can reroute the air from there.",
        ),
    ),
    (50, 597): (
        238,
        (
            f"Eu vou {_gold('Conversar')}.",
            f"Quando a barra encher, vou {_gold('Conversar')}.",
        ),
        (
            f"I'll {_gold('Talk')}.",
            f"When the gauge fills, I'll use {_gold('Talk')}.",
        ),
    ),
    (50, 598): (
        218,
        (
            "Respira. O sinal ainda vale.\nA gente espera até você chamar.",
            f"Respira. O sinal ainda vale.\nPode usar {_gold('Conversar')} de novo.",
        ),
        (
            "Breathe. The signal still stands.\nWe'll wait until you call.",
            f"Breathe. The signal still stands.\nKeep using {_gold('Talk')}.",
        ),
    ),
    (738, 407): (
        203,
        (
            "O pulso firmou. A árvore vai\ndar tempo pra gente.",
            "O pulso firmou por enquanto.\nA Árvore nos deu tempo.",
        ),
        (
            "The pulse is steady. The tree's\nbought us some time.",
            "The pulse is steady for now.\nThe Tree bought us some time.",
        ),
    ),
}
START_BOX = re.compile(r"^\[STRT=(\d+),(\d+)\]")


def _revise(bank: int, number: int, locale: str, source: str) -> str:
    key = bank, number
    english = locale != "us"
    if key in HIGHLIGHTS:
        terms = HIGHLIGHTS[key]
        term = terms[english]
        amended = _highlight(source, term)
        if amended == source and _gold(term) not in source:
            raise ValueError(f"Realce ausente ou ambíguo no banco {bank}/{number} {locale}: {term}")
        return amended

    min_width, portuguese, translation = REVISIONS[key]
    old, new = translation if english else portuguese
    if new in source:
        return source
    if source.count(old) != 1:
        raise ValueError(f"Fala inesperada no banco {bank}/{number} {locale}.")
    source = source.replace(old, new, 1)
    return START_BOX.sub(
        lambda box: f"[STRT={max(int(box[1]), min_width)},{box[2]}]",
        source,
        count=1,
    )


def write_dialogue(game_root: Path, package: Path) -> tuple[Path, ...]:
    """Gera apenas as linhas autorais alteradas e preserva as demais do pacote."""
    game_root, package = game_root.resolve(), package.resolve()
    if package == game_root or package.is_relative_to(game_root):
        raise ValueError("Use uma pasta de preparação fora da instalação do jogo.")
    active_mods = _active_mods(game_root)
    keys = HIGHLIGHTS.keys() | REVISIONS.keys()
    outputs = {}
    for bank in sorted({bank for bank, _ in keys}):
        wanted = {number for key_bank, number in keys if key_bank == bank}
        for locale in LANGUAGES:
            relative = TEXT_ROOT / locale / "field" / f"{bank}.mes"
            output = package / relative
            content = _read(output)
            rows = _parse_mes(content, output)
            active = _effective_rows(active_mods, relative, wanted - rows.keys())
            authored = {number: row.body for number, (mod, row) in active.items()
                        if mod.name.casefold().startswith("ofiodanevoa")}
            authored.update({number: rows[number].body for number in rows.keys() & wanted})
            if missing := wanted - authored.keys():
                raise ValueError(f"IDs autorais ausentes em {relative}: {sorted(missing)}")
            updates = {number: _revise(bank, number, locale, body) for number, body in authored.items()}
            composed = _patch_file(content, rows, updates)
            _parse_mes(composed, output)
            outputs[output] = composed

    for output, content in outputs.items():
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(content.encode("utf-8"))
    return tuple(outputs)
