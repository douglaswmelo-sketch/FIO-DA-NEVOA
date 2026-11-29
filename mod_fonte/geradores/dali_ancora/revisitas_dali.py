"""Atualiza o primeiro aluno e a válvula depois da libertação em Dali."""

from textwrap import indent


ROWS = {
    720: ("A válvula continua aberta.\nOs tubos agora estão vazios.",
          "The valve is still open.\nThe pipes are empty now."),
    721: ("Aluno\nProfessor, contei todos na saída.\nDesta vez ninguém ficou pra trás.",
          "Student\nI counted everyone on the way out.\nNobody got left behind this time."),
    722: ("[VIVI]\nNa próxima aula, a gente pode\ncontar olhando pro céu de verdade.",
          "[VIVI]\nNext lesson, we can count them\nunder the real sky."),
}


def _replace_rows(source: str, original: tuple[int, ...], final: tuple[int, ...], depth: int) -> str:
    def lines(ids: tuple[int, ...]) -> str:
        return "".join(f"WindowSync( 0, 16, {number} )\n" for number in ids)

    pad = " " * depth
    anchor = indent(lines(original), pad)
    if source.count(anchor) != 1:
        raise ValueError(f"Campo 402: a fala {original} mudou")
    revised = ("if ( VARL_GenBool_13077 != 0 ) {\n" + indent(lines(final), "    ")
               + "} else {\n" + indent(lines(original), "    ") + "}\n")
    return source.replace(anchor, indent(revised, pad), 1)


def patch_capsule_revisit(source: str) -> str:
    source = source.replace("\r\n", "\n")
    source = _replace_rows(source, (583,), (720,), 12)
    return _replace_rows(source, (586, 587), (721, 722), 8)


def revisit_text() -> str:
    result = ["#HW filetype TEXT", "", "#HW fileid 50 // Dali Underground"]
    for number, (portuguese, english) in ROWS.items():
        result.append(f"#HW text {number}")
        for lang in ("us", "en", "jp", "de", "fr", "it", "sp"):
            result.extend((f"#HW language {lang}",
                           f"[STRT=240,3][FLIM]{portuguese if lang == 'us' else english}", ""))
    return "\n".join(result)
