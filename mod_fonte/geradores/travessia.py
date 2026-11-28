"""Gera a Travessia sobre o pacote do Ato 1 e o mapa 504 exportado localmente."""

import argparse
import re
from pathlib import Path

from travessia_ponte import patch_bridge
from travessia_porao import patch_hold


SECTION_HEADER = re.compile(r"(?m)^#HW fileid (\d+)(?=\s|$)")
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")

BRIDGE = {
    396: ("Na ponte de Conde Petie, Vivi apoiou\na mão sobre o parapeito.",
          "Vivi rested his hand on the railing\nof Conde Petie's bridge."),
    397: ("Os dedos pararam. Depois os braços.\nEle já conhecia o que vinha a seguir.",
          "His fingers froze. Then his arms.\nHe already knew what came next."),
    398: ("Quando conseguiu mexer os dedos,\nas lanternas já estavam acesas.",
          "By the time his fingers moved,\nthe lanterns were already lit."),
    399: ("Anão pequeno\nRally-ho! Eu disse que a estátua ia falar.\nCustava responder antes de escurecer?",
          "Little dwarf\nRally-ho! I told you the statue could talk.\nCouldn't you answer before dark?"),
    400: ("[VIVI]\nRally-ho. Desculpa. Eu também achei\nque ia responder antes.",
          "[VIVI]\nRally-ho. Sorry. I thought\nI'd answer sooner too."),
    401: ("Um carregador deixou cair a cunha.\nVivi segurou a roda até a carga ficar firme.",
          "A loader dropped the wheel chock.\nVivi held the cart until it was secure."),
    402: ("[VIVI]\nEssa pedra toda vai pra Alexandria?",
          "[VIVI]\nIs all that stone going to Alexandria?"),
    403: ("Sacerdote\nVai. A nave fecha o porão\nassim que o último carro chegar.",
          "Priest\nAye. They'll close the hold\nas soon as the last cart gets there."),
    404: ("[VIVI]\nPosso ir? Preciso falar com uma amiga\nna cozinha do castelo.",
          "[VIVI]\nCan I go? I need to see a friend\nin the castle kitchen."),
    405: ("Sacerdote\nO Duque lacrou a lista. Nem o capitão\npode pôr outro nome. Só na próxima.",
          "Priest\nThe Duke sealed the list. Not even\nthe captain can add a name. Next ship."),
    406: ("[VIVI]\nSe eu voltar agora, talvez\nnão consiga sair de novo.",
          "[VIVI]\nIf I go back now, I might\nnever make it out again."),
    407: ("Dois guardas chegaram\npara conferir a última carga.",
          "Two guards arrived\nto check the last load."),
    408: ("Guarda\nA pedra passa. Passageiro sem nome, volta.",
          "Guard\nThe stone goes through. No name, no passage."),
    409: ("[VIVI]\nEu só preciso chegar a Alexandria.\nSe baixarem as armas, eu guardo o bastão.",
          "[VIVI]\nI just need to get to Alexandria.\nLower your weapons and I'll put my staff away."),
    410: ("Guarda\nMãos à vista. As duas.",
          "Guard\nHands where I can see them. Both of them."),
    411: ("Quando a passagem abriu, o jovem anão\njá tinha soltado a lona do carro.",
          "When the way cleared, the little dwarf\nhad already loosened the tarp."),
    412: ("Anão pequeno\nRally-ho! Eu seguro o carro.\nVocê só precisa subir.",
          "Little dwarf\nRally-ho! I'll hold the cart.\nAll you have to do is climb in."),
    413: ("[VIVI]\nMinha mão ainda tá tremendo.\nMas ela tá mexendo.",
          "[VIVI]\nMy hand is still shaking.\nBut it's moving."),
}

HOLD = {
    327: ("Vivi seguiu o último carro e entrou com a carga.\nSó precisava ficar quieto até Alexandria.",
          "Vivi followed the last cart into the hold.\nHe just had to keep still until Alexandria."),
    328: ("A nave subiu. Os dedos travaram na madeira.\nDepois disso, Vivi perdeu a noção do tempo.",
          "The ship rose. His fingers froze on the wood.\nAfter that, Vivi lost track of time."),
    329: ("Carregador\nA nave já pousou! Tira a cunha.\nO caixote de cima desce primeiro!",
          "Loader\nWe're down! Pull the chock.\nThe top crate comes down first!"),
    330: ("O caixote deslizou. Vivi agarrou uma corda\ne saiu do vão antes que a caixa batesse.",
          "The crate slid. Vivi grabbed a rope\nand scrambled clear before it struck."),
    331: ("[VIVI]\nCheguei, Quina. Tomara que\nvocê ainda tenha aquela pedra.",
          "[VIVI]\nI made it, Quina. I hope\nyou still have that stone."),
}

CLUE = {
    367: ("Perto da Âncora, ele reage.\nBrilhou junto de uma carga do Pântano Qu.\nA Quina recebeu a entrega no castelo.",
          "It reacts near the Anchor.\nIt lit up by a shipment from Qu's Marsh.\nQuina took the delivery at the castle."),
    368: ("Marquei o caminho até Conde Petie.\nDe lá tem nave pra Alexandria.\nTambém posso falar por este cristal.",
          "I marked the way to Conde Petie.\nThere's a ship to Alexandria from there.\nI can talk to you through the crystal, too."),
}


def read_sections(path, filetype):
    text = path.read_text(encoding="utf-8-sig")
    starts = list(SECTION_HEADER.finditer(text))
    header = f"#HW filetype {filetype}"
    if not starts or text[:starts[0].start()].strip() not in (header, ""):
        raise ValueError(f"{path.name}: esperado um arquivo {filetype} do Hades Workshop")
    fields = {}
    for i, start in enumerate(starts):
        field_id = int(start[1])
        end = starts[i + 1].start() if i + 1 < len(starts) else len(text)
        if field_id in fields:
            raise ValueError(f"{path.name}: identificador {field_id} duplicado")
        fields[field_id] = text[start.start():end].strip("\n")
    return fields


def format_text(text, tail=None):
    rendered = re.sub(r"\[VIVI\]", "Vivi", text)
    width = min(298, int(max(map(len, rendered.splitlines())) * 6.2) + 14)
    layout = "[MPOS=90,140][FLIM]" if tail is None else f"[TAIL={tail}]"
    return f"[STRT={width},{len(text.splitlines())}]{layout}{text}"


def replace_clue(block):
    for entry, words in CLUE.items():
        for language, text in zip(("us", "en"), words):
            pattern = re.compile(
                rf"(?m)(^#HW universal {entry}\n(?:(?!^#HW universal ).)*?^#HW language {language}\n)"
                r".*?(?=^#HW |\Z)",
                re.DOTALL,
            )
            block, count = pattern.subn(
                lambda match: match[1] + format_text(f"Mikoto\n{text}", tail="UPLF") + "\n\n",
                block,
            )
            if count != 1:
                raise ValueError(f"Bloco 37: texto {entry} em {language} não localizado")
    return block


def assert_text_slots(block, expected):
    chunks = re.split(r"(?m)^#HW universal (\d+)\n", block)
    ids = list(map(int, chunks[1::2]))
    if ids != list(range(expected)) or any(
        sorted(re.findall(r"(?m)^#HW language (\w+)\n", chunk)) != sorted(LANGUAGES)
        for chunk in chunks[2::2]
    ):
        raise ValueError(f"{block.splitlines()[0]}: esperado um bloco contínuo de {expected} textos nos sete idiomas")


def new_texts(dialogue):
    entries = []
    for entry_id, (portuguese, english) in dialogue.items():
        lines = [f"#HW text {entry_id}\n"]
        for language in LANGUAGES:
            text = portuguese if language == "us" else english
            anchored = (399 <= entry_id <= 406 and entry_id != 401) or entry_id in (409, 412, 413)
            tail = "UPLF" if anchored else None
            lines.append(f"#HW language {language}\n{format_text(text, tail)}\n\n")
        entries.append("".join(lines))
    return "".join(entries).rstrip("\n")


def clue_patch(header):
    parts = [header]
    for entry, (portuguese, english) in CLUE.items():
        parts.append(f"#HW universal {entry}")
        for language, text in (("us", portuguese), ("en", english)):
            parts.append(f"#HW language {language}")
            parts.append(format_text("Mikoto\n" + text, tail="UPLF"))
            parts.append("")
    return "\n".join(parts).rstrip("\n")


def pack(sections, filetype):
    return f"#HW filetype {filetype}\n\n" + "\n\n\n".join(sections.values()) + "\n\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scripts", required=True, type=Path, help="ato1_scripts.txt da rodada de base")
    parser.add_argument("--textos", required=True, type=Path, help="ato1_textos.txt da rodada de base")
    parser.add_argument("--porao", required=True, type=Path, help="exportação do mapa 504 no Hades")
    parser.add_argument("--textos-originais", required=True, type=Path, help="exportação do bloco de texto 63 no Hades")
    parser.add_argument("--saida", required=True, type=Path, help="nova pasta de trabalho")
    parser.add_argument("--somente-travessia", action="store_true", help="gera apenas os campos e textos desta revisão")
    args = parser.parse_args()

    try:
        scripts = read_sections(args.scripts, "FIELDSCRIPT")
        texts = read_sections(args.textos, "TEXT")
        cargo = read_sections(args.porao, "FIELDSCRIPT")
        original_texts = read_sections(args.textos_originais, "TEXT")
        if 504 in scripts or 63 in texts:
            raise ValueError("o pacote de base já contém o mapa 504 ou o bloco 63")
        assert_text_slots(texts[32], 396)
        assert_text_slots(original_texts[63], 327)
        scripts[1500] = patch_bridge(scripts[1500])
        scripts[504] = patch_hold(cargo[504])
        prefix = "ato1"
        if args.somente_travessia:
            prefix = "travessia"
            scripts = {field_id: scripts[field_id] for field_id in (1500, 504)}
            texts = {
                37: clue_patch(texts[37].splitlines()[0]),
                32: texts[32].splitlines()[0] + "\n" + new_texts(BRIDGE),
            }
        else:
            texts[37] = replace_clue(texts[37])
            texts[32] += "\n\n" + new_texts(BRIDGE)
        texts[63] = original_texts[63].splitlines()[0] + "\n" + new_texts(HOLD)

        args.saida.mkdir(parents=True, exist_ok=False)
        (args.saida / f"{prefix}_scripts.txt").write_text(pack(scripts, "FIELDSCRIPT"), encoding="utf-8", newline="\n")
        (args.saida / f"{prefix}_textos.txt").write_text(pack(texts, "TEXT"), encoding="utf-8", newline="\n")
    except (KeyError, OSError, ValueError) as error:
        parser.exit(1, f"Travessia: {error}\n")
    print(f"Travessia gerada em {args.saida}: {len(scripts)} mapas, {len(texts)} blocos de texto")


if __name__ == "__main__":
    main()
