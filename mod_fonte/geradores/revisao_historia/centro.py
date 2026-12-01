"""Revisitas ao cais, carta da Mognet e continuidade da campanha."""

from textwrap import dedent, indent


CARTA = "ConvertKeyItemId(1014)"
RECEBIDA = "VARL_GenBool_13150"
ENTREGUE = "VARL_GenBool_13151"
RESPOSTA_LIDA = "VARL_GenBool_13152"
VISITA_CAIS = "VARL_GenBool_13153"
CAIS_ABERTO = "( VARL_GenBool_13102 != 0 )"
NO_CAIS = f"( ( General_ScenarioCounter >= 12070 ) && {CAIS_ABERTO} && ( {VISITA_CAIS} != 0 ) )"
DESTINOS_PT = ("Voltar a Dali", "Visitar a Vila", "Ver destinos anteriores",
               "Visitar o cais", "Ficar na nave")
DESTINOS_EN = ("Return to Dali", "Visit the village", "See earlier destinations",
               "Visit the docks", "Stay aboard")


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Âncora do campo ausente ou repetida: {old[:100]!r}")
    return text.replace(old, new, 1)


def start(text, function, body):
    marker = f"Function {function}\n"
    return once(text, marker, marker + indent(body, "    ") + "\n")


def say(*ids):
    return "".join(f"WindowSync( 0, 16, {number} )\n" for number in ids)


def conditional(condition, yes, no=""):
    result = f"if ( {condition} ) {{\n" + indent(yes, "    ") + "}"
    if no:
        result += " else {\n" + indent(no, "    ") + "}"
    return result + "\n"


def transfer(field, entrance, sound):
    return f"""set VAR_GlobBool_158 = 0
DisableMove(  )
DisableMenu(  )
SetTriangleFlagMask( 127 )
CalculateExitPosition(  )
ExitField(  )
PreloadField( 5, {field} )
set VAR_GlobInt16_21 = {field}
CalculateScreenPosition( 250 )
FadeFilter( 6, 24, -1, 255, 255, 255 )
Wait( 25 )
RunSoundCode( 265, 65535 )
RunSoundCode1( 20864, {sound}, 0 )
set General_FieldEntrance = {entrance}
Field( {field} )
return
"""


def moogle(source):
    start_at = source.index("\nFunction Moogle_Male_SpeakBTN\n")
    end_at = source.index("\n#HW newfunction", start_at)
    body = source[start_at:end_at]
    body = once(body, "set VAR_LocUInt8_10 = 67", "set VAR_LocUInt8_10 = 71")
    native = "                case +2:\n                    RunAnimation( 4973 )"
    get = say(1230, 1231) + f"if ( GetItemCount({CARTA}) == 0 ) {{\n    AddItem( {CARTA}, 1 )\n}}\n"
    get += f"set {RECEBIDA} = 1\n" + say(1232)
    finish = say(1234) + f"set {RESPOSTA_LIDA} = 1\n"
    known = conditional(f"{ENTREGUE} == 0", say(1233),
                        conditional(f"{RESPOSTA_LIDA} == 0", finish, say(1235)))
    custom = conditional("General_ScenarioCounter >= 12000",
                         "set VAR_LocUInt8_9 = 2\n" + conditional(f"{RECEBIDA} == 0", get, known) + "break\n")
    body = once(body, native, "                case +2:\n" + indent(custom, "                    ")
                + "                    RunAnimation( 4973 )")
    return source[:start_at] + body + source[end_at:]


def ship(source):
    passenger = "&& ( VARL_GenBool_13064 == 0 ) ) {\n                InitObject( 8, 0 )"
    after = f"( ( VARL_GenBool_13077 != 0 ) && ( {RECEBIDA} != 0 ) && ( {ENTREGUE} == 0 ) )"
    source = once(source, passenger, f"&& ( ( VARL_GenBool_13064 == 0 ) || {after} ) ) {{\n                InitObject( 8, 0 )")
    seek = "        if ( VARL_GenBool_13058 == 0 ) {\n            WindowSync( 0, 128, 303 )"
    offer = "EnableDialogChoices( 3, 1 )\n" + say(1252)
    offer += conditional("GetDialogChoice == 0",
                         say(1253, 1254) + f"RemoveItem( {CARTA}, 1 )\nset {ENTREGUE} = 1\n")
    offer += "EnableMenu(  )\nEnableMove(  )\nreturn\n"
    source = once(source, seek, indent(conditional(
        f"( {RECEBIDA} != 0 ) && ( {ENTREGUE} == 0 ) && ( GetItemCount({CARTA}) != 0 )", offer), "        ") + seek)
    menu_start = source.index("                EnableDialogChoices( 15, 3 )\n")
    menu_end = source.index("                if ( GetDialogChoice == 0 ) {\n", menu_start)
    current_menu = source[menu_start:menu_end]
    new_menu = indent(conditional("VARL_GenBool_13102 != 0",
                                  "EnableDialogChoices( 31, 4 )\n" + alexandria_briefing(),
                                  dedent(current_menu)), "                ")
    source = source[:menu_start] + new_menu + source[menu_end:]
    return_track = """                if ( GetDialogChoice != 2 ) {
                    EnableMenu(  )"""
    travel = conditional(f"{CAIS_ABERTO} && ( GetDialogChoice == 3 )",
                         f"set {VISITA_CAIS} = 1\n" + transfer(2458, 751, 2867))
    pos = source.index(return_track, menu_start + len(new_menu))
    return source[:pos] + indent(travel, "                ") + source[pos:]


def alexandria_briefing():
    briefing = conditional("VARL_GenBool_13070 != 0", say(1255), say(1250))
    briefing = conditional("VARL_GenBool_13077 != 0", say(1256), briefing)
    return conditional("VARL_GenBool_13093 != 0", say(1257), briefing)


def dock(source):
    loaded = """    if ( General_LoadedGame == 1 ) {
        set General_FieldEntrance = 10000
    }
"""
    source = once(source, loaded, f"""    if ( General_LoadedGame == 1 ) {{
        if ( {NO_CAIS} ) {{
            set General_FieldEntrance = 751
        }} else {{
            set General_FieldEntrance = 10000
        }}
    }}
""")
    native = """    InitObject( 6, 0 ) // Canal_Boat
    InitObject( 9, 0 ) // Canal_Boat
    InitObject( 10, 0 ) // Alexandrian_SoldierB
"""
    source = once(source, native, indent(conditional(NO_CAIS, "SetRandomBattleFrequency( 0 )\n",
                                                    native.replace("    InitObject", "InitObject")), "    "))
    launch = "    InitCode( 16, 0 ) // Code16\n"
    source = once(source, launch, indent(conditional(f"!{NO_CAIS}", launch.lstrip()), "    "))
    switch = "    switchex 2 ( General_FieldEntrance ) {\n    case 332:\n"
    source = once(source, switch, """    switchex 3 ( General_FieldEntrance ) {
    case 751:
        set VAR_GlobInt16_0 = 0
        set VAR_GlobInt16_4 = 61812
        set VAR_GlobInt16_6 = 134
        set VAR_GlobInt16_2 = 65254
        DefinePlayerCharacter(  )
        set VAR_GlobBool_158 = 1
        break
    case 332:
""")
    source = start(source, "Vivi_Loop", conditional(NO_CAIS, "return\n").rstrip())
    leave = f"set {VISITA_CAIS} = 0\n" + transfer(2850, 694, 1877)
    region = "Function Region17_Range\n    ifnot ( IsMovementEnabled ) {\n        return\n    }\n"
    source = once(source, region, region + indent(conditional(NO_CAIS, leave), "    "))
    worker_at = source.index("Function Lindblum_WorkerB_SpeakBTN\n")
    worker = source[worker_at:]
    offer = "EnableDialogChoices( 3, 1 )\n" + say(810)
    offer += conditional("GetDialogChoice == 0", leave)
    worker = once(worker, "    set VAR_GlobBool_158 = 1\n",
                  indent(conditional(NO_CAIS, offer), "    ") + "    set VAR_GlobBool_158 = 1\n")
    return source[:worker_at] + worker


def village(source):
    old = "            WindowSync( 0, 16, 562 )\n"
    guard = """        if ( ( VARL_GenBool_13062 != 0 ) && ( VARL_GenBool_13063 == 0 ) ) {
""" + old
    new = """        if ( ( VARL_GenBool_13061 != 0 ) && ( VARL_GenBool_13063 == 0 ) ) {
            if ( VARL_GenBool_13062 != 0 ) {
                WindowSync( 0, 16, 562 )
            } else {
                WindowSync( 0, 16, 1236 )
            }
"""
    return once(source, guard, new)


def village_ending(source):
    reply = conditional(f"( {ENTREGUE} != 0 ) && ( {RESPOSTA_LIDA} == 0 )",
                        say(1237) + f"set {RESPOSTA_LIDA} = 1\n")
    plants = conditional("( VARL_GenBool_13132 != 0 ) && ( VARL_GenBool_13154 == 0 )",
                         say(1238) + "set VARL_GenBool_13154 = 1\n")
    reveal = "        WindowSync( 0, 16, 962 )\n"
    note = conditional("VARL_GenBool_13027 != 0", say(1240))
    source = once(source, reveal, reveal + indent(note + reply + plants, "        "))
    revisita = "            WindowSync( 0, 16, 974 )\n"
    return once(source, revisita, indent(reply + plants, "            ") + revisita)


def patch_fields(fields):
    callbacks = {1450: village, 1458: moogle, 2458: dock, 2850: ship}
    return {number: callback(fields[number]) for number, callback in callbacks.items()}


def menu(question, *choices):
    return f"[PCHC={len(choices)},{len(choices) - 1}][IMME]{question}\n[CHOO]" + "\n".join(
        f"[MOVE=18,0]{option}" for option in choices)


WORDS = {
    37: {
        1230: ("Moogle\nGuardei esta carta desde Iifa.\nO endereço é só «com a turma».",
               "Moogle\nI've kept this letter since Iifa.\nThe address just says 'with the gang'."),
        1231: ("[VIVI]\nÉ pra Zidane. Se eu achar ele,\nlevo a carta até lá.",
               "[VIVI]\nIt's for Zidane. If I find him,\nI'll bring it to him."),
        1232: ("Você recebeu a [C8B040]Carta Atrasada[C8C8C8].",
               "You received the [C8B040]Late Letter[C8C8C8]."),
        1233: ("Moogle\nCarta parada sempre acha caminho.\nPode esperar mais um pouco, kupo.",
               "Moogle\nA lost letter can still find its way.\nIt can wait a little longer, kupo."),
        1234: ("Moogle\nO Zidane mandou resposta. Disse\nque o carteiro acertou o endereço.",
               "Moogle\nZidane sent a reply. He said\nthe mail carrier got the address right."),
        1235: ("Moogle\nAgora ele sabe onde escrever, kupo.\nE eu sei onde cobrar a resposta.",
               "Moogle\nNow he knows where to write, kupo.\nAnd I know where to chase his reply."),
        1236: ("[VIVI]\nO Gelo e a Chuva estão na bancada.\nVou ouvir o [C8B040]mensageiro[C8C8C8] antes de ir.",
               "[VIVI]\nIce and Rain are on the workbench.\nI'll hear the [C8B040]messenger[C8C8C8] before we go."),
        1237: ("Lume\nO moogle deixou uma resposta.\nZidane disse que o endereço estava certo.",
               "Lume\nThe moogle left a reply.\nZidane said the address was right."),
        1238: ("Aluno\nTrouxemos mudas da Floresta.\nA minha vai crescer junto da mesa.",
               "Student\nWe brought seedlings from the Forest.\nMine's going beside the table."),
    },
    88: {
        736: ("Conferente\nO número é da licença do cais.\nUsaram o mesmo número pra Dali.",
              "Cargo clerk\nIt's the dock permit number.\nThey reused it on a shipment to Dali."),
        737: ("Conferente\nGuardei a via dos carregadores.\nDá pra comparar os destinos.",
              "Cargo clerk\nI kept the dockhands' copy.\nYou can compare the destinations."),
    },
    186: {
        1250: (menu("Cid\nA guarda reabriu o cais.\nO núcleo de Dali espera por vocês.", *DESTINOS_PT),
               menu("Cid\nThe guard reopened the docks.\nDali's core is waiting for you.", *DESTINOS_EN)),
        1252: (menu("A carta ainda está com Vivi.", "Entregar a carta", "Guardar por enquanto"),
               menu("Vivi is still carrying the letter.", "Deliver the letter", "Keep it for now")),
        1253: ("[ZDNE]\n«Com a turma». Parece que o\ncarteiro sabia mais do que eu.",
               "[ZDNE]\n'With the gang'. Guess the mail\ncarrier knew more than I did."),
        1254: ("[ZDNE]\nVou responder. Se demorar, manda\no moogle bater na minha porta.",
               "[ZDNE]\nI'll write back. If I'm late, tell\nthe moogle to knock on my door."),
        1255: (menu("Cid\nO ar voltou às cápsulas.\nO próximo passo é o Coração.", *DESTINOS_PT),
               menu("Cid\nThe capsules have air again.\nNext stop is the Heart.", *DESTINOS_EN)),
        1256: (menu("Cid\nOs alunos saíram. Guardei lugar\nna nave pra quem quiser voltar.", *DESTINOS_PT),
               menu("Cid\nThe children are out. There's room\naboard for anyone heading home.", *DESTINOS_EN)),
        1257: (menu("Cid\nA aula acabou. Agora eu posso\npousar sem atrapalhar a turma.", *DESTINOS_PT),
               menu("Cid\nClass is out. Now I can land\nwithout interrupting the lesson.", *DESTINOS_EN)),
    },
    946: {
        810: (menu("Vidraceiro\nO barco espera do outro lado.", "Voltar para a nave", "Ficar no cais"),
              menu("Glazier\nThe boat's waiting across the dock.", "Return to the airship", "Stay at the docks")),
    },
}


ITEM_TEXT = {
    "imp_name.mes": ("Carta Atrasada", "Late Letter"),
    "imp_help.mes": ("Da Vila dos Magos para Zidane.", "From the Black Mage Village to Zidane."),
    "imp_skin.mes": ("Para Zidane\nEntregar junto de alguém da turma.",
                     "For Zidane\nDeliver care of someone in the gang."),
}
