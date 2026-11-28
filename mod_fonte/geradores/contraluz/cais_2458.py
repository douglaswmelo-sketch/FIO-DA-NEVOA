"""Adiciona o vidraceiro ao cais preservando a Travessia e seu balanceamento."""

import re
from textwrap import dedent


FIELD_ID = 2458
TEXT_BLOCK = 946
ITEM_ID = 1002
DELIVERED_FLAG = "VARL_GenBool_13028"
NPC_SID = 19
LANGUAGES = ("us", "en", "jp", "de", "fr", "it", "sp")


TEXTS = {
    277: (
        "Vidraceiro\nEsta lasca sobrou de uma janela\nque estamos refazendo aqui no cais.",
        "Glazier\nThis shard is all that remains of\na window we're rebuilding here.",
    ),
    278: (
        "Vidraceiro\nCom luz de lado, até risco\napagado aparece. Leva o vidro.\nJá embrulhei a beirada.",
        "Glazier\nSide light shows old scratches.\nTake it. I've wrapped the edge.",
    ),
    279: ("Recebeu o Vidro de Contraluz.", "Received the Angled Glass."),
    280: (
        "Vidraceiro\nSegura pelo pano, viu?\nA outra ponta ainda corta.",
        "Glazier\nHold it by the cloth, all right?\nThe other end is still sharp.",
    ),
}


def _replace_once(text: str, old: str, new: str) -> str:
    if text.count(old) != 1:
        raise ValueError(f"Campo {FIELD_ID}: trecho inesperado em {old.splitlines()[0]!r}")
    return text.replace(old, new, 1)


def patch_field_2458(source: str) -> str:
    """Recebe somente o bloco do cais já balanceado, sem reconstruir suas rotas."""
    field_ids = re.findall(r"(?m)^#HW fileid (\d+)\b", source)
    if field_ids != [str(FIELD_ID)]:
        raise ValueError(f"Esperado um único bloco de script do campo {FIELD_ID}")
    newline = "\r\n" if "\r\n" in source else "\n"
    text = source.replace("\r\n", "\n")
    if "set Treasure_Item = 1400" not in text or "set Treasure_Item = 5832" not in text:
        raise ValueError("Faça o patch sobre a versão do cais com o tesouro de 400 gil")

    region = "    InitRegion( 17, 0 ) // Region17\n"
    text = _replace_once(
        text,
        region,
        region + f"    if ( General_ScenarioCounter >= 12005 ) {{\n"
        f"        InitObject( {NPC_SID}, 0 ) // Vidraceiro\n"
        "    }\n",
    )

    old_spawn = """\
    case 233:
        set VAR_GlobInt16_0 = 0
        set VAR_GlobInt16_4 = 60989
        set VAR_GlobInt16_6 = 143
        set VAR_GlobInt16_2 = 65254
"""
    new_spawn = """\
    case 233:
        set VAR_GlobInt16_0 = 0
        if ( General_ScenarioCounter == 12005 ) {
            set VAR_GlobInt16_4 = 61812
            set VAR_GlobInt16_6 = 134
        } else {
            set VAR_GlobInt16_4 = 60989
            set VAR_GlobInt16_6 = 143
        }
        set VAR_GlobInt16_2 = 65254
"""
    text = _replace_once(text, old_spawn, new_spawn)

    npc = dedent(
        f"""\
        #HW newentry PC1
        #HW newfunction 0
        Function Vidraceiro_Init
            SetModel( 600, 100 ) // Lindblum WorkerB
            CreateObject( 650, -3350 )
            TurnInstant( 64 )
            SetStandAnimation( 2506 )
            SetWalkAnimation( 2515 )
            SetRunAnimation( 2508 )
            SetLeftAnimation( 2513 )
            SetRightAnimation( 2511 )
            SetObjectLogicalSize( 13, 0, 52 )
            SetAnimationStandSpeed( 14, 16, 18, 20 )
            SetHeadFocusMask( 64, 1 )
            SetObjectFlags( 5 )
            SetPathing( 1 )
            return


        #HW newfunction 3
        Function Vidraceiro_SpeakBTN
            ifnot ( IsMovementEnabled ) {{
                return
            }}
            set VAR_GlobBool_158 = 0
            DisableMove(  )
            DisableMenu(  )
            SetTriangleFlagMask( 127 )
            TimedTurn( Angle(GetEntryPosX(250), GetEntryPosY(250)), 16 )
            WaitTurn(  )
            if ( {DELIVERED_FLAG} == 0 ) {{
                WindowSync( 4, 128, 277 )
                WindowSync( 4, 128, 278 )
                if ( GetItemCount(ConvertKeyItemId({ITEM_ID})) == 0 ) {{
                    AddItem( ConvertKeyItemId({ITEM_ID}), 1 )
                    WindowSync( 0, 16, 279 )
                }}
                set {DELIVERED_FLAG} = 1
            }} else {{
                WindowSync( 4, 128, 280 )
            }}
            set VAR_GlobBool_158 = 1
            SetTriangleFlagMask( 255 )
            EnableMenu(  )
            EnableMove(  )
            return
        """
    )
    return (text.rstrip() + "\n\n\n" + npc + "\n").replace("\n", newline)


def text_patch(source: str) -> str:
    """Gera só as falas do vidraceiro, com fallback em inglês."""
    text_ids = re.findall(r"(?m)^#HW fileid (\d+)\b", source)
    if text_ids != [str(TEXT_BLOCK)]:
        raise ValueError(f"Esperado um único bloco de texto {TEXT_BLOCK}")
    existing = {int(value) for value in re.findall(r"(?m)^#HW (?:universal|text) (\d+)", source)}
    if existing & TEXTS.keys():
        raise ValueError("A faixa de texto reservada ao vidraceiro não está livre")
    lines = ["#HW fileid 946 // Alexandria (Ruin)"]
    for index, (portuguese, english) in TEXTS.items():
        lines.append(f"#HW text {index}")
        for language in LANGUAGES:
            message = portuguese if language == "us" else english
            height = message.count("\n") + 1
            lines.extend((f"#HW language {language}", f"[STRT=200,{height}]{message}", ""))
    return "\n".join(lines)
