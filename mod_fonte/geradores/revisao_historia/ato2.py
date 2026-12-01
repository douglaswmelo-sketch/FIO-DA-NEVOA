"""Continuidade e preparação opcional entre a Floresta e Dali."""

from textwrap import indent


WORDS = {
    4: {
        264: (
            "Eiko apoia a mão na raiz e chama Ygg.\nA madeira firma até a primeira pedra.",
            "Eiko presses a hand to the root and\ncalls Ygg. It firms as far as the stone.",
        ),
        351: (
            "Eiko toca a primeira nota.\nO capim se inclina, folha por folha.",
            "Eiko plays the first note.\nThe grass bows, blade by blade.",
        ),
        352: (
            "Ygg\nAinda há mudas cercadas de pedra.\nSe puderem ficar, falem comigo.",
            "Ygg\nSome seedlings are still boxed in\nby stone. Come see me if you can stay.",
        ),
        840: (
            "Ygg\nAs aranhas fizeram ninho sob a pedra.\nAs mudas debaixo ainda respiram.",
            "Ygg\nSpiders nested beneath the stone.\nThe seedlings below are still alive.",
        ),
        841: (
            "Glin\nO primeiro canteiro está livre.\nA gente pode parar e voltar depois.",
            "Glin\nThe first bed is clear.\nWe can stop and come back later.",
        ),
        842: (
            "Ygg\nAntes de irmos, falta a última raiz.\nEla cresceu em volta de uma muda.",
            "Ygg\nThere's one last root to clear.\nIt grew around a seedling.",
        ),
        843: (
            "[PCHC=2,1][IMME]Guardas das Mudas\n[CHOO][MOVE=18,0]Proteger o viveiro\n[MOVE=18,0]Agora não",
            "[PCHC=2,1][IMME]Seedling Watch\n[CHOO][MOVE=18,0]Protect the nursery\n[MOVE=18,0]Not now",
        ),
        844: (
            "Ygg\nVoltem quando estiverem prontos.\nVou guardar as mudas que já saíram.",
            "Ygg\nCome back when you're ready.\nI'll keep the seedlings you've freed.",
        ),
        845: (
            "Glin\nDaqui eu já vejo terra debaixo\nda pedra. Falta o outro canteiro.",
            "Glin\nI can see earth under the stone\nfrom here. One bed to go.",
        ),
        846: (
            "Glin\nA raiz cercou a muda. Pela beirada\na gente chega nela. Devagar.",
            "Glin\nThe root closed around the seedling.\nWe can reach it round the edge. Slowly.",
        ),
        847: (
            "Ygg\nUma folha nova. Glin, segura a terra.\nEu vou soltar a raiz.",
            "Ygg\nA new leaf. Glin, hold the soil.\nI'll loosen the root.",
        ),
        848: (
            "[QUIN]\nQuina vai perguntar de novo\nquando essas mudas derem almoço.",
            "[QUIN]\nQuina ask again when seedlings\ngrow into lunch.",
        ),
        849: (
            "Ygg\nOs pequenos de Dali podem escolher\numa muda. Cuidem dela no seu ritmo.",
            "Ygg\nThe children from Dali can pick a\nseedling and tend it at their own pace.",
        ),
        850: (
            "Ygg\nA pedra cedeu. Ainda deixo sombra\nsobre as folhas novas.",
            "Ygg\nThe stone gave way. I still shade\nthe new leaves.",
        ),
    },
    77: {
        840: (
            "Freya\nO Duque levou a Chuva pra Dali.\nBurmecia ainda tem gente de pé.",
            "Freya\nThe Duke took the Rain to Dali.\nBurmecia still has people standing.",
        ),
    },
    290: {
        479: (
            "[EIKO]\nA Montanha está com o Duque.\nA ordem dele chega até aqui.",
            "[EIKO]\nThe Duke has the Mountain Shard.\nHis order reaches all the way here.",
        ),
    },
}


WATCH_STAGES = (
    (13130, 840, 1, 304, (845,)),
    (13131, 841, 2, 304, (846,)),
    (13132, 842, 0, 309, (847, 848)),
)
WATCH_DONE = "VARL_GenBool_13132"
CHILDREN_FREED = "VARL_GenBool_13077"
RAID = "VARL_GenBool_13063"
RELEASE = "EnableMove(  )\nEnableMenu(  )\nreturn\n"
DEPOSIT = "RemoveItem( ConvertKeyItemId(1004), 1 )\nRemoveItem( ConvertKeyItemId(1005), 1 )\n"


def _say(*ids):
    return "".join(f"WindowSync( 0, 16, {id} )\n" for id in ids)


def _branch(condition, body):
    return f"if ( {condition} ) {{\n{indent(body, '    ')}}}\n"


def _once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Trecho ausente ou repetido: {old.splitlines()[0]}")
    return text.replace(old, new, 1)


def _watch():
    done = _branch(f"{CHILDREN_FREED} != 0", _say(849) + RELEASE)
    done += _say(850) + RELEASE
    body = _branch(f"{WATCH_DONE} != 0", done)
    spared = _branch(
        "( GetHP(1) == 0 ) && ( GetHP(5) == 0 ) && ( GetHP(6) == 0 ) && ( GetHP(11) == 0 )",
        "CureStatus( 1, 127 )\nSetHP( 1, 1 )\n",
    )
    retry = _branch(
        "( GetBattleResult != 1 ) && ( GetBattleResult != 2 )",
        spared + _say(844) + RELEASE,
    )
    for flag, cue, pattern, scene, replies in WATCH_STAGES:
        check = _say(cue) + "EnableDialogChoices( 3, 1 )\n" + _say(843)
        check += _branch("GetDialogChoice != 0", RELEASE)
        battle = (
            f"BattleEx( 1, {pattern}, {scene} )\n"
            "Wait( 2 )\nSetTriangleFlagMask( 255 )\n"
            "FadeFilter( 7, 16, -1, 0, 0, 0 )\nWait( 16 )\n"
        )
        win = f"set VARL_GenBool_{flag} = 1\n" + _say(*replies) + RELEASE
        body += _branch(f"VARL_GenBool_{flag} == 0", check + battle + retry + win)
    return body


def _river(text):
    old = indent(_branch("GetItemFullCount(1001) > 0", _say(294)), "                    ")
    memory = _branch(f"( {CHILDREN_FREED} != 0 ) && ( {WATCH_DONE} != 0 )", _say(849))
    return _once(text, old, old + indent(memory, "                    "))


def _nest(text):
    start = text.index("Function Region14_SpeakBTN\n")
    end = text.index("\n#HW ", start)
    routine = text[start:end]
    begin = routine.index("        if ( VARL_GenBool_13043 != 0 ) {\n")
    fight = routine.index("        WindowSync( 0, 16, 330 )\n", begin)
    phase = _branch(
        f"( {CHILDREN_FREED} != 0 ) && ( {WATCH_DONE} == 0 )",
        _say(804),
    )
    phase += _branch(
        f"( {CHILDREN_FREED} == 0 ) && ( {RAID} != 0 )",
        _say(803),
    )
    phase += _branch(
        f"( {CHILDREN_FREED} == 0 ) && ( {RAID} == 0 ) && ( VARL_GenBool_13045 != 0 )",
        _say(802),
    )
    unlocked = indent(_branch("VARL_GenBool_13043 != 0", phase + _watch()), "        ")
    routine = routine[:begin] + unlocked + routine[fight:]
    gifts = indent(_say(348, 349), "        ")
    after_gifts = indent(
        _say(348)
        + "FadeFilter( 4, 8, -1, 123, 154, 124 )\nWait( 9 )\n"
        + "FadeFilter( 4, 12, -1, 0, 0, 0 )\nWait( 13 )\n"
        + _say(351, 349, 352),
        "        ",
    )
    routine = _once(routine, gifts, after_gifts)
    return text[:start] + routine + text[end:]


def _rain(text):
    old = "        } else {\n            WindowSync( 0, 16, 405 )\n        }\n"
    words = _branch(f"{RAID} != 0", _say(840) + RELEASE) + _say(405)
    return _once(text, old, "        } else {\n" + indent(words, "            ") + "        }\n")


def _bench(text):
    past_saves = "".join(
        _branch(
            f"GetItemCount(ConvertKeyItemId({id})) != 0",
            f"RemoveItem( ConvertKeyItemId({id}), 1 )\n",
        )
        for id in (1004, 1005)
    )
    text = _once(text, indent(DEPOSIT, "            "), indent(past_saves, "            "))
    place = indent(_say(533), "        ")
    return _once(text, place, place + indent(DEPOSIT, "        "))


def patch_fields(fields: dict[int, str]) -> dict[int, str]:
    patches = {255: _river, 257: _nest, 754: _rain, 1451: _bench}
    return {field: patch(fields[field].replace("\r\n", "\n"))
            for field, patch in patches.items()}
