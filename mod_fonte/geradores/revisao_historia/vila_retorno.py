"""Cemitério da Vila depois da aula final e falas da Caverna de Gelo."""

import re
from textwrap import indent


POST_EPILOGUE = "( General_ScenarioCounter >= 12070 ) && ( VARL_GenBool_13093 != 0 )"
GRAVE_ENTRANCE = 745
POND_ENTRANCE = 742

TEXTS = {
    (8, 110): (
        "[VIVI]\nFoi aqui que o frio derrubou a gente.\nZidane voltou pra nos buscar.",
        "[VIVI]\nThis is where the cold knocked us out.\nZidane came back for us.",
    ),
    (8, 116): (
        "Soldado do Duque\nA fera guarda o gelo.\nO fragmento pertence ao Duque.",
        "Duke's Soldier\nThe beast guards the ice.\nThe shard belongs to the Duke.",
    ),
    (8, 117): (
        "[EIKO]\nEle pôs uma fera de guarda?\nNem é dono da caverna!",
        "[EIKO]\nHe posted a beast on guard?\nHe doesn't even own the cavern!",
    ),
    (8, 128): (
        "[VIVI]\nPassou por enquanto.\nDesta vez eu voltei mais rápido.",
        "[VIVI]\nIt's passed for now.\nI came back faster this time.",
    ),
    (37, 1180): (
        "Mago Negro Nº 56\nLembra das flores que você trouxe?\nHoje os alunos puseram mais um ramo.",
        "Black Mage No. 56\nRemember the flowers you brought?\nThe students left another bunch today.",
    ),
    (37, 1181): (
        "Mago Negro Nº 56\nO Nº 24 trouxe flores para as pedras.\nDisse que o sol chegou primeiro.",
        "Black Mage No. 56\nNo. 24 brought flowers for the graves.\nHe said the sun got here first.",
    ),
    (37, 1182): (
        "Mago Negro Nº 56\nO chocobo ainda procura você na hora\nda verdura. O Nº 111 perdeu a vez.",
        "Black Mage No. 56\nThe chocobo still looks for you at\nmealtime. No. 111 has lost his turn.",
    ),
    (37, 1183): (
        "Mago Negro Nº 56\nO Nº 111 trouxe o chocobo até a cerca.\nO bicho comeu o ramo que era pra mim.",
        "Black Mage No. 56\nNo. 111 brought the chocobo to the gate.\nIt ate the flowers meant for me.",
    ),
    (37, 1184): (
        "Mago Negro Nº 56\nCaiu o vento. Quer acender uma luz?\n"
        "[CHOO][MOVE=18,0]Acender uma luz\n[MOVE=18,0]Agora não",
        "Black Mage No. 56\nThe wind's dropped. Shall we light one?\n"
        "[CHOO][MOVE=18,0]Light a lantern\n[MOVE=18,0]Not now",
    ),
    (37, 1185): (
        "Glin\nA chama apagou.\nSerá que eu cheguei tarde outra vez?",
        "Glin\nThe flame went out.\nAm I too late again?",
    ),
    (37, 1186): (
        "[VIVI]\nTem brasa no fundo. Faz sombra\ncom as mãos e sopra devagar.",
        "[VIVI]\nThere's an ember at the bottom.\nCup your hands and blow gently.",
    ),
    (37, 1187): (
        "Glin\nAcendeu! Quer que eu segure\na lanterna ou o seu chapéu?",
        "Glin\nIt lit! Want me to hold\nthe lantern or your hat?",
    ),
    (37, 1188): (
        "[VIVI]\nA lanterna. Meu chapéu já sabe\nvoltar sozinho.",
        "[VIVI]\nThe lantern. My hat already knows\nhow to find its way back.",
    ),
    (37, 1189): (
        "Mago Negro Nº 288\nMeu livro de estrelas virou da turma.\nLume desenhou uma que fica quieta.",
        "Black Mage No. 288\nMy star book belongs to the class now.\nLume drew a star that keeps still.",
    ),
    (37, 1190): (
        "Mago Negro Nº 288\nO Nº 123 disse que te deu o livro.\nVamos ler a página que ele marcou?",
        "Black Mage No. 288\nNo. 123 said he gave you the book.\nShall we read the page he marked?",
    ),
    (37, 1191): (
        "Mago Negro Nº 288\nO Nº 123 anda lendo com os alunos.\nQuando acaba uma história, pedem outra.",
        "Black Mage No. 288\nNo. 123's been reading to the students.\nWhen one story ends, they ask for more.",
    ),
}

MAIN_INIT = f"""\
set General_FieldEntrance = {GRAVE_ENTRANCE}
set General_LoadedGame = 0
set VAR_GenBool_191 = 0
set VAR_GlobBool_155 = 0
set VAR_GlobBool_156 = 0
set VAR_GlobBool_158 = 0
set VAR_GlobBool_159 = 0
set VAR_GlobUInt8_17 = 255
set Field_AmbientSoundID1 = 65535
set Field_AmbientSoundID2 = 65535
set Field_AmbientSoundState1 = 0
set Field_AmbientSoundState2 = 0
DisableMove(  )
DisableMenu(  )
ATE( 0 )
SetRandomBattleFrequency( 0 )
SetControlDirection( -32, -64 )
InitObject( 11, 0 )
InitObject( 7, 0 )
InitObject( 8, 0 )
InitObject( 13, 0 )
InitObject( 14, 0 )
InitRegion( 10, 0 )
SetTriangleFlagMask( 255 )
RunSoundCode( 0, 82 )
set VAR_GlobBool_167 = 1
Wait( 2 )
CalculateScreenPosition( 250 )
FadeFilter( 7, 16, -1, 0, 0, 0 )
Wait( 17 )
set VAR_GlobBool_159 = 1
set VAR_GlobBool_158 = 1
EnableMove(  )
EnableMenu(  )
return
"""

LIGHTS_TALK = """\
DisableMove(  )
DisableMenu(  )
set VAR_GlobBool_158 = 0
if ( VARL_GenBool_12805 != 0 ) {
    WindowSync( 0, 16, 1180 )
} else {
    WindowSync( 0, 16, 1181 )
}
if ( VARL_GenBool_12811 != 0 ) {
    WindowSync( 0, 16, 1182 )
} else {
    WindowSync( 0, 16, 1183 )
}
EnableDialogChoices( 3, 1 )
WindowSync( 0, 16, 1184 )
if ( GetDialogChoice == 0 ) {
    WindowSync( 0, 16, 1185 )
    WindowSync( 0, 16, 1186 )
    set VAR_GlobInt16_44 = ( GetEntryPosX(14) + 100 )
    set VAR_GlobInt16_46 = ( GetEntryPosY(14) - 140 )
    set VAR_GlobInt16_50 = ( GetEntryPosZ(14) - 120 )
    RunScriptSync( 2, 13, 20 )
    RunScriptAsync( 2, 14, 20 )
    Wait( 16 )
    RunSoundCode3( 53248, 2491, 0, -73, 125 )
    set VAR_GlobInt16_52 = 8
    while ( VAR_GlobInt16_52 < 150 ) {
        SetObjectSize( 13, VAR_GlobInt16_52, VAR_GlobInt16_52, VAR_GlobInt16_52 )
        set VAR_GlobInt16_52 += 12
        Wait( 1 )
    }
    WindowSync( 0, 16, 1187 )
    WindowSync( 0, 16, 1188 )
    RunScriptSync( 2, 13, 21 )
}
set VAR_GlobBool_158 = 1
SetTriangleFlagMask( 255 )
EnableMenu(  )
EnableMove(  )
return
"""

BOOK_TALK = """\
DisableMove(  )
DisableMenu(  )
if ( VARL_GenBool_12808 != 0 ) {
    WindowSync( 0, 16, 1189 )
} else {
    if ( VARL_GenBool_12807 != 0 ) {
        WindowSync( 0, 16, 1190 )
    } else {
        WindowSync( 0, 16, 1191 )
    }
}
SetTriangleFlagMask( 255 )
EnableMenu(  )
EnableMove(  )
return
"""

GLIN = """\
#HW newentry 14
#HW newfunction 0
Function Glin_Init
    SetModel( 14950, 61 )
    CreateObject( -1001, 728 )
    MoveInstantXZY( -1001, 50, 728 )
    TurnInstant( 32 )
    SetStandAnimation( 148 )
    SetWalkAnimation( 571 )
    SetRunAnimation( 419 )
    SetLeftAnimation( 917 )
    SetRightAnimation( 918 )
    SetInactiveAnimation( 912 )
    SetObjectLogicalSize( 20, 24, 37 )
    SetObjectFlags( 7 )
    SetHeadFocusMask( 65, 57 )
    SetPathing( 1 )
    return

#HW newfunction 20
Function Glin_20
    TurnTowardObject( 13, 16 )
    WaitTurn(  )
    return
"""


def _replace_once(source: str, before: str, after: str) -> str:
    if source.count(before) != 1:
        raise ValueError(f"Âncora ausente ou repetida: {before.strip()}")
    return source.replace(before, after, 1)


def _function(source: str, name: str, before: str, after: str) -> str:
    blocks = list(re.finditer(rf"(?ms)^Function {name}\n.*?(?=^#HW |\Z)", source))
    if len(blocks) != 1:
        raise ValueError(f"Esperava uma função {name}")
    block = blocks[0]
    return source[:block.start()] + _replace_once(block[0], before, after) + source[block.end():]


def _branch(body: str) -> str:
    return f"    if ( {POST_EPILOGUE} ) {{\n{indent(body, '        ')}    }}\n"


def _inject(source: str, name: str, body: str, *, movement=False) -> str:
    anchor = f"Function {name}\n"
    if movement:
        anchor += "    ifnot ( IsMovementEnabled ) {\n        return\n    }\n"
    return _function(source, name, anchor, anchor + _branch(body))


def _transfer(field: int, entrance: int) -> str:
    return f"""\
set VAR_GlobBool_162 = 1
set VAR_GlobBool_163 = 1
CalculateExitPosition(  )
ExitField(  )
DisableMenu(  )
DisableMove(  )
set VAR_GlobBool_158 = 0
SetTriangleFlagMask( 127 )
PreloadField( 5, {field} )
set VAR_GlobInt16_21 = {field}
CalculateScreenPosition( 250 )
FadeFilter( 6, 24, -1, 255, 255, 255 )
Wait( 25 )
set General_FieldEntrance = {entrance}
Field( {field} )
return
"""


def patch_cemetery(source: str) -> str:
    source = _inject(source, "Main_Init", MAIN_INIT)
    source = _inject(source, "Main_Loop", "return\n")
    source = _inject(source, "Region10_Range", _transfer(1451, POND_ENTRANCE), movement=True)
    source = _inject(source, "Black_MageD_SpeakBTN", LIGHTS_TALK, movement=True)
    source = _inject(source, "Black_MageB_SpeakBTN", BOOK_TALK, movement=True)
    if re.search(r"(?m)^#HW newentry 14\b", source):
        raise ValueError("Entrada de Glin já usada no cemitério")
    return source.rstrip() + "\n\n" + GLIN


def patch_pond_gate(source: str) -> str:
    """Aplique no campo do lago após a edição do epílogo."""
    door_load = "            InitRegion( 8, 0 ) // Region8\n"
    after_lesson = "        InitRegion( 8, 0 ) // Region8\n"
    source = _function(source, "Main_Init", door_load, "            InitRegion( 7, 0 )\n" + door_load)
    source = _function(source, "Code2_SpeakBTN", after_lesson, "        InitRegion( 7, 0 )\n" + after_lesson)
    return _inject(source, "Region7_Range", _transfer(1452, GRAVE_ENTRANCE), movement=True)


PATCHES = {1452: patch_cemetery}
