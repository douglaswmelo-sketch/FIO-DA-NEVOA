"""Falas e confirmações da travessia de Vivi e Glin na missão Até a Pedra."""


LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")

_TEXT = {
    "stone_vivi": (
        "[VIVI]\nEntão a gente combina só até a pedra.",
        "[VIVI]\nThen we go as far as the stone together.",
    ),
    "stone_walk": (
        "Na raiz, Glin firma a bota\nantes de passar o peso.",
        "On the root, Glin steadies his boot\nbefore putting his weight on it.",
    ),
    "stone_glin": (
        "Glin\nDaqui eu seguro a corda.\nVocê vai quando eu disser.",
        "Glin\nI'll hold the rope from here.\nGo when I tell you.",
    ),
    "stone_ready": (
        "Glin\nFirmei a bota. Pode ir!",
        "Glin\nMy footing's good. You can go!",
    ),
    "stone_choice": (
        "Glin segura a corda acima da água.\n[CHOO][MOVE=18,0]Seguir pelas lajes\n[MOVE=18,0]Esperar mais um pouco",
        "Glin holds the rope above the water.\n[CHOO][MOVE=18,0]Cross on the flat stones\n[MOVE=18,0]Wait a little longer",
    ),
    "stone_wait": (
        "Glin\nPode esperar. Eu fico firme aqui.",
        "Glin\nTake your time. I'm steady here.",
    ),
    "bank_vivi": (
        "[VIVI]\nQuer cuidar desta ponta? Daqui\ndá pra ver a água baixar.",
        "[VIVI]\nWill you take this end? You can\nsee the water go down from here.",
    ),
    "bank_glin": (
        "Glin\nDá. Quando eu disser ‘já’,\nespera eu dizer ‘já’ de verdade.",
        "Glin\nI can. When I say ‘now’,\nwait until I really say it.",
    ),
    "bank_walk": (
        "Glin firma a ponta da margem.\nVivi cruza a raiz e espera junto às lajes.",
        "Glin braces the end at the bank.\nVivi crosses the root and waits by the stones.",
    ),
    "bank_count": (
        "Glin\nUm, dois… A água baixou. Já!",
        "Glin\nOne, two… The water's down. Now!",
    ),
    "bank_choice": (
        "A água cede entre as lajes.\n[CHOO][MOVE=18,0]Esticar a corda agora\n[MOVE=18,0]Ouvir outra contagem",
        "The water recedes between the stones.\n[CHOO][MOVE=18,0]Pull the rope taut now\n[MOVE=18,0]Listen for another count",
    ),
    "bank_wait": (
        "Glin\nMais uma onda. Um, dois… Já!",
        "Glin\nOne more swell. One, two… Now!",
    ),
    "moor": (
        "Vivi cruza as lajes, amarra a ponta\nao mourão e prende as alças\ndos cestos no cabo.",
        "Vivi crosses the stones, ties the rope\nto the post and clips the basket\nhandles onto it.",
    ),
    "revisit_stone": (
        "Ygg\nGlin, obrigada por avisar\nquando a corda ficou livre.",
        "Ygg\nGlin, thank you for telling me\nwhen the rope was clear.",
    ),
    "revisit_bank": (
        "Ygg\nGlin, eu ouvi sua contagem\naté debaixo d’água.",
        "Ygg\nGlin, I could hear you counting\neven under the water.",
    ),
}


_CHOICES = {"stone_choice", "bank_choice"}


def text_ids(start_id: int) -> dict[str, int]:
    """Reserva os IDs consecutivos usados pelas duas rotas e pelas revisitas."""
    return {name: start_id + offset for offset, name in enumerate(_TEXT)}


def _window(entry: int) -> str:
    return f"WindowSync( 0, 16, {entry} )"


def field_scene(
    start_id: int,
    route: str,
    *,
    approach: tuple[str, ...] = (),
    crossing: tuple[str, ...] = (),
    indent: str = "",
) -> str:
    """Gera o corpo após a escolha. A área cuida da entrada, do estado e do retorno.

    `route` é `pedra` ou `margem`. `approach`, se usado, executa o movimento
    já definido no campo antes de Glin falar da posição escolhida.
    `crossing` roda depois da confirmação de Vivi, antes de amarrar a corda.
    """
    ids = text_ids(start_id)
    if route == "pedra":
        order = (
            _window(ids["stone_vivi"]), _window(ids["stone_walk"]), *approach,
            _window(ids["stone_glin"]), _window(ids["stone_ready"]),
        )
        prompt, wait = ids["stone_choice"], ids["stone_wait"]
    elif route == "margem":
        order = (
            _window(ids["bank_vivi"]), _window(ids["bank_glin"]), *approach,
            _window(ids["bank_walk"]), _window(ids["bank_count"]),
        )
        prompt, wait = ids["bank_choice"], ids["bank_wait"]
    else:
        raise ValueError(f"Rota da travessia inválida: {route!r}")
    lines = (
        *order, _window(prompt), "while ( GetDialogChoice != 0 ) {",
        f"    {_window(wait)}", f"    {_window(prompt)}", "}", *crossing, _window(ids["moor"]),
    )
    return "\n".join(indent + line for line in lines) + "\n"


def revisit_scene(start_id: int, route: str, *, indent: str = "") -> str:
    """Fala de Ygg depois que a área restaurada reconhece a rota salva."""
    name = {"pedra": "revisit_stone", "margem": "revisit_bank"}.get(route)
    if name is None:
        raise ValueError(f"Rota da travessia inválida: {route!r}")
    return indent + _window(text_ids(start_id)[name]) + "\n"


def text_lines(start_id: int) -> list[str]:
    """Linhas #HW para anexar ao bloco de texto, sem cabeçalho de arquivo."""
    lines: list[str] = []
    for name, entry in text_ids(start_id).items():
        lines.append(f"#HW text {entry}")
        for lang in LANGUAGES:
            body = _TEXT[name][0 if lang == "us" else 1]
            body_lines = body.splitlines()
            visible = [line.replace("[VIVI]", "Vivi").replace("[CHOO]", "").replace("[MOVE=18,0]", "")
                       for line in body_lines]
            choice_pad = 18 if name in _CHOICES else 0
            width = min(254, round(max(map(len, visible)) * 6.0) + 18 + choice_pad)
            layout = "[PCHC=2,1][IMME][MPOS=90,140]" if name in _CHOICES else "[MPOS=90,140][FLIM]"
            lines.extend((f"#HW language {lang}", f"[STRT={width},{len(body_lines)}]{layout}{body}", ""))
    return lines
