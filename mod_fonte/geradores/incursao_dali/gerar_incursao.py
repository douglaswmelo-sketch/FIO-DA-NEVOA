"""Gera os campos Hades da descida de Dali a partir dos exports locais do projeto."""

import argparse
import re
from pathlib import Path

from depositos_dali import patch_depositos
from moinho_dali import INCURSAO, LANGUAGES, _guard, _replace, _routine, patch_field_311, patch_field_356, text_patch
from rotas_intermedias import patch_route, patch_workshop


STOCK_FIELDS = {356: 99, 404: 107, 406: 109, 407: 110, 408: 111}
LINES = {
    47: {
        260: ("[VIVI]\nLá embaixo eu descobri de onde vim.\nJurei que nunca ia voltar.",
              "[VIVI]\nI found out where I came from down there.\nI swore I'd never go back."),
        261: ("Quina\nAgora volta com amigos.\nÉ diferente. Alçapão é o mesmo.",
              "Quina\nNow you come back with friends.\nDifferent. Trapdoor still same."),
    },
    50: {
        260: ("Mikoto\nA máquina ainda empurra energia\npara o segundo subsolo.",
              "Mikoto\nThe machine is still sending power\nto the second basement."),
        261: ("[EIKO]\nSe ainda tem alguém nas cápsulas,\nabrir na marra pode machucar.",
              "[EIKO]\nIf anyone's still in those pods,\nforcing them open could hurt them."),
        262: ("[EIKO]\nA porta adiante dá na oficina.\nTalvez o registro diga o que fazer.",
              "[EIKO]\nThe door ahead leads to the workshop.\nMaybe the record tells us what to do."),
    },
}


def section(path: Path, field_id: int) -> str:
    source = path.read_text(encoding="utf-8-sig")
    matches = re.findall(rf"(?ms)^#HW fileid {field_id}\b.*?(?=^#HW fileid |\Z)", source)
    if len(matches) != 1:
        raise ValueError(f"Esperava exatamente um bloco {field_id} em {path}")
    return matches[0].rstrip() + "\n"


def dialogue_text(bank: int) -> str:
    out = []
    for index, (portuguese, english) in LINES[bank].items():
        out.append(f"#HW text {index}")
        for lang in LANGUAGES:
            body = portuguese if lang == "us" else english
            out.extend((f"#HW language {lang}", f"[STRT=230,3][MPOS=35,126][FLIM]{body}", ""))
    return "\n".join(out)


def mill_dialogue(text: str) -> str:
    routine = _routine(text, "Main_Init")
    cue = "    FadeFilter( 7, 16, VAR_GlobUInt8_17, 0, 0, 0 )\n"
    intro = (
        "DisableMove(  )\nDisableMenu(  )\nWait( 17 )\n"
        "WindowSync( 0, 16, 260 )\nWindowSync( 0, 16, 261 )\n"
        "EnableMenu(  )\nEnableMove(  )\n"
    )
    condition = f"( {INCURSAO} ) && ( ( General_FieldEntrance == 1 ) || ( General_FieldEntrance == 11 ) || ( General_FieldEntrance == 691 ) )"
    return _replace(text, routine, _replace(routine, cue, cue + _guard(condition, intro)))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True, help="diretório scripts_originais")
    parser.add_argument("--contraluz", type=Path, required=True, help="contraluz_campos.txt gerado pela etapa anterior")
    parser.add_argument("--contraluz-textos", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    stock = {field: section(args.stock / f"field_{ordinal}.txt", field) for field, ordinal in STOCK_FIELDS.items()}
    fields = {
        311: patch_field_311(section(args.contraluz, 311)),
        356: mill_dialogue(patch_field_356(stock[356])),
        404: patch_route(stock[404], 404),
        406: patch_route(stock[406], 406),
        407: patch_depositos(stock[407], 407),
        408: patch_depositos(stock[408], 408),
        403: patch_route(section(args.contraluz, 403), 403),
        405: patch_workshop(section(args.contraluz, 405)),
    }
    dali = section(args.contraluz_textos, 50)
    for bank, existing in ((47, section(args.stock / "textos_mapas.txt", 47)), (50, dali)):
        used = {int(number) for number in re.findall(r"(?m)^#HW text (\d+)\b", existing)}
        if used.intersection(LINES[bank]):
            raise ValueError(f"O bloco de texto {bank} já usa um dos IDs da incursão")

    for field, source in fields.items():
        (args.out / f"campo-{field}.txt").write_text("#HW filetype FIELDSCRIPT\n\n" + source, encoding="utf-8")

    texts = (
        text_patch().rstrip() + "\n\n#HW fileid 47 // Dali\n" + dialogue_text(47)
        + "\n" + dali + "\n" + dialogue_text(50)
    )
    (args.out / "incursao_textos.txt").write_text(texts, encoding="utf-8")


if __name__ == "__main__":
    main()
