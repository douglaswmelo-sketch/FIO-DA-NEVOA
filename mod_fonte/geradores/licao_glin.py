"""Gera a primeira lição do Glin a partir dos exports do Ato 1 para o Hades Workshop."""

import argparse
import re
from pathlib import Path


LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")
# 211–213 já são usados pelo BeatrixMod na instalação Steam com Moguri.
FIRST_TEXT = 214
LESSON = (
    (None,
     "Glin tenta se levantar.\nAs botas deslizam, e ele agarra\n"
     "a aba do próprio chapéu.",
     "Glin tries to stand. His boots slip,\nand he grabs the brim of his hat."),
    ("Glin", "Posso segurar no seu chapéu?", "Can I hold on to your hat?"),
    ("Vivi", "Melhor na minha mão. O chapéu fica\n"
     "comigo por pouco tempo quando venta.",
     "Better hold my hand. The hat doesn't\nstay with me long when it's windy."),
    ("Glin", "Pra onde ele vai?", "Where does it go?"),
    ("Vivi", "Da última vez, pra dentro\nde um arbusto.",
     "Last time, into a bush."),
    (None,
     "Glin aperta a aba do chapéu. Vivi\n"
     "aponta o gelo fosco perto da parede.",
     "Glin grips his brim tighter. Vivi\npoints to dull ice near the wall."),
    ("Vivi", "Põe a ponta da bota ali. Quando\n"
     "sentir que firmou, pode passar\n"
     "o resto do peso.",
     "Put the toe of your boot there.\n"
     "When it feels steady, you can\n"
     "put the rest of your weight on it."),
    (None,
     "A bota escorrega. Glin olha para\no lugar de onde acabou de sair.",
     "His boot slips. Glin looks back\nat where he was just standing."),
    ("Glin", "Se eu cair, eu volto pra lá?", "If I fall, do I go back there?"),
    ("Vivi", "A gente tenta esse passo de novo.\nEu espero.",
     "We try that step again.\nI'll wait."),
    (None,
     "Glin atravessa. O gelo estala, e\nVivi para com um pé no ar.",
     "Glin makes it across. The ice cracks,\nand Vivi stops with one foot in the air."),
    ("Glin", "Quer a minha mão?", "Want my hand?"),
    ("Vivi", "Quero. Espera só um pouquinho.",
     "I do. Just wait a little bit."),
    (None,
     "Glin espera. Quando Vivi dá o passo,\n"
     "ele segura a mão dele com uma mão\n"
     "e o próprio chapéu com a outra.",
     "Glin waits. When Vivi takes the step,\n"
     "he holds Vivi's hand with one hand\n"
     "and his own hat with the other."),
)


def read_section(path: Path, file_id: int) -> str:
    export = path.read_text(encoding="utf-8-sig")
    sections = re.split(r"(?m)(?=^#HW fileid \d+\b)", export)
    matches = [part for part in sections if re.match(rf"#HW fileid {file_id}\b", part)]
    if len(matches) != 1:
        raise ValueError(f"{path}: esperado um bloco #HW fileid {file_id}")
    return matches[0].rstrip() + "\n"


def replace_once(source: str, anchor: str, replacement: str) -> str:
    if source.count(anchor) != 1:
        raise ValueError(f"Campo 308: ponto de inserção alterado: {anchor.strip()!r}")
    return source.replace(anchor, replacement, 1)


def movement(actor: str, tag: int, *steps: tuple[int, int]) -> str:
    lines = [f"#HW newfunction {tag}", f"Function {actor}_{tag}",
             "    SetPathing( 0 )", "    SetWalkSpeed( 8 )"]
    for x, z in steps:
        lines.extend(("    InitWalk(  )", f"    WalkXZY( {x}, GetEntryPosZ(255), {z} )"))
    lines.extend(("    SetWalkSpeed( 20 )", "    SetPathing( 1 )", "    return"))
    return "\n".join(lines) + "\n"


def face(actor: int, target: int) -> str:
    return (f"TimedTurnEx( {actor}, AngleOfVector(( GetEntryPosX({target}) - "
            f"GetEntryPosX({actor}) ), ( GetEntryPosY({target}) - "
            f"GetEntryPosY({actor}) )), 12 )")


def patch_field(source: str) -> str:
    acceptance = re.search(
        r"(?m)^        WindowSyncEx\( 10, 0, 128, 141 \)[^\n]*\n"
        r"        Wait\( 15 \)\n(?=        WindowSyncEx\( 6, 0, 128, 142 \))", source
    )
    if not acceptance or "if ( General_FieldEntrance == 509 ) {" not in source:
        raise ValueError("Campo 308: resposta de Glin na entrada 509 não encontrada")
    for actor, tag in (("Glin", 22), ("Glin", 23), ("Vivi", 24)):
        if f"Function {actor}_{tag}\n" in source:
            raise ValueError(f"Campo 308: função {actor}_{tag} já usada")

    # Passos curtos contidos entre as marcas existentes de Vivi e Glin.
    # As mãos e o chapéu são descritos nas caixas de ação.
    before = {
        7: ("RunScriptSync( 2, 10, 22 )", face(10, 4)),
        10: ("RunScriptSync( 2, 10, 23 )", face(10, 4), face(4, 10), "Wait( 12 )"),
        13: ("Wait( 12 )", "RunScriptSync( 2, 4, 24 )", face(4, 10)),
    }
    lines = ["        // O Fio da Nevoa: a primeira licao do Glin.",
             "        if ( General_ScenarioCounter == 12005 ) {"]
    actor_ids = {"Vivi": 4, "Glin": 10}
    for offset, (speaker, _, _) in enumerate(LESSON):
        lines.extend("            " + command for command in before.get(offset, ()))
        text_id = FIRST_TEXT + offset
        if speaker is None:
            window = f"WindowSync( 0, 16, {text_id} )"
        else:
            window = f"WindowSyncEx( {actor_ids[speaker]}, 0, 128, {text_id} )"
        lines.append("            " + window)
    lines.extend(("            Wait( 10 )", "        }", ""))
    anchor = acceptance.group()
    source = replace_once(source, anchor, anchor + "\n".join(lines))
    source = replace_once(
        source, "#HW newentry 5\n",
        movement("Vivi", 24, (496, 2430)) + "\n\n#HW newentry 5\n",
    )
    return (
        "#HW filetype FIELDSCRIPT\n\n" + source + "\n\n"
        + movement("Glin", 22, (548, 2200), (560, 2150)) + "\n\n"
        + movement("Glin", 23, (528, 2290))
    )


def text_patch(base: str) -> str:
    used = {int(value) for value in re.findall(r"(?m)^#HW (?:universal|text) (\d+)\b", base)}
    new_ids = range(FIRST_TEXT, FIRST_TEXT + len(LESSON))
    if collision := used.intersection(new_ids):
        raise ValueError(f"Bloco 8: IDs de texto ocupados: {sorted(collision)}")

    lines = ["#HW filetype TEXT", "", "#HW fileid 8 // Ice Cavern"]
    for text_id, (speaker, portuguese, english) in zip(new_ids, LESSON):
        lines.append(f"#HW text {text_id}")
        for language in LANGUAGES:
            body = portuguese if language == "us" else english
            if speaker is None:
                placement = "[MPOS=90,140][FLIM]"
            else:
                placement = "[TAIL=UPLF]"
                label = "[VIVI]" if speaker == "Vivi" else "Glin"
                body = f"{label}\n{body}"
            body_lines = body.splitlines()
            width = min(254, round(max(map(len, body_lines)) * 6.1) + 18)
            lines.extend((f"#HW language {language}",
                          f"[STRT={width},{len(body_lines)}]{placement}{body}", ""))
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scripts", type=Path, required=True)
    parser.add_argument("--textos", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    field = patch_field(read_section(args.scripts, 308))
    texts = text_patch(read_section(args.textos, 8))
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "licao_glin_campos.txt").write_text(field, encoding="utf-8")
    (args.out / "licao_glin_textos.txt").write_text(texts, encoding="utf-8")


if __name__ == "__main__":
    main()
