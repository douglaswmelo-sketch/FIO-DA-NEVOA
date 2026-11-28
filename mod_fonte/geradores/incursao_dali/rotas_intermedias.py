"""Abre a passagem do porão do moinho até a oficina de Contraluz."""

from textwrap import dedent

from depositos_dali import LIBERAR_CONTROLE, VIVI
from moinho_dali import INCURSAO, TESTE, _field, _guard, _replace, _routine


# PC0, portas, entrada de recarga, direção da câmera, som ambiente.
FIELDS = {
    404: (9, (5, 6), 11, (64, 30), 1492),
    406: (12, (8, 9), 35, (32, 32), 1492),
    403: (15, (10, 11), 38, (-12, -12), 1493),
}


def _add_to_routine(source: str, name: str, body: str) -> str:
    anchor = f"Function {name}\n"
    return _replace(source, anchor, anchor + _guard(INCURSAO, body))


def patch_route(source: str, field_id: int) -> str:
    text, newline = _field(source, field_id)
    player, exits, reload, (control_x, control_y), ambient = FIELDS[field_id]
    init = _routine(text, "Main_Init")
    common_setup = f"    SetControlDirection( {control_x}, {control_y} )\n"
    regions = "".join(f"InitRegion( {region}, 0 )\n" for region in exits)
    scene = ""
    if field_id == 403:
        scene = (
            "if ( General_FieldEntrance == 38 ) {\n"
            "    WindowSync( 0, 16, 260 )\n"
            "    WindowSync( 0, 16, 261 )\n"
            "    WindowSync( 0, 16, 262 )\n"
            "}\n"
        )
    release = dedent(LIBERAR_CONTROLE).replace("EnableMove(  )\n", scene + "EnableMove(  )\n", 1)
    custom = (
        "if ( General_FieldEntrance == 10000 ) {\n"
        f"    set General_FieldEntrance = {reload}\n"
        "}\n"
        "DisableMove(  )\nDisableMenu(  )\n"
        + dedent(common_setup)
        + "SetRandomBattleFrequency( 0 )\n"
        + f"InitObject( {player}, 0 ) // Vivi\n"
        + regions
        + "RunSoundCode( 0, 30 ) // The Evil Within\n"
        + "while ( SyncSounds != 0 ) {\n    Wait( 1 )\n}\n"
        + "set Field_MusicVolume = 125\nRunSoundCode1( 16897, 30, Field_MusicVolume )\n"
        + "set VAR_GlobBool_167 = 0\nset VAR_GlobBool_155 = 0\n"
        + f"set Field_AmbientSoundState1 = 2\nRunSoundCode3( 53376, {ambient}, 0, -128, 87 )\n"
        + f"RunSoundCode3( 54145, {ambient}, 0, -128, 87 )\nWait( 2 )\n"
        + release
    )
    text = _replace(text, init, _replace(init, common_setup, _guard(INCURSAO, custom) + common_setup))

    actor = "    SetModel( 98, 93 ) // Zidane\n"
    actor_init = _routine(text, "Zidane_Init")
    vivi = dedent(VIVI)
    if field_id == 404:
        # A chegada original no alto da escada usa o salto roteirizado de Zidane.
        vivi = (
            "if ( General_FieldEntrance != 36 ) {\n"
            "    set VAR_GlobInt16_0 = 63429 // -2107\n"
            "    set VAR_GlobInt16_4 = 459\n"
            "    set VAR_GlobInt16_6 = 32\n"
            "}\n" + vivi
        )
    text = _replace(text, actor_init, _replace(actor_init, actor, _guard(INCURSAO, vivi) + actor))
    for name in ("Main_Loop", "Zidane_Loop"):
        text = _add_to_routine(text, name, "return\n")
    if "Function Main_Reinit\n" in text:
        text = _add_to_routine(text, "Main_Reinit", "SetRandomBattleFrequency( 0 )\n" + dedent(LIBERAR_CONTROLE))

    if field_id == 404:
        text = _patch_ladder(text)
    return text.replace("\n", newline)


def _patch_ladder(text: str) -> str:
    # A escada chama a mesma transição original, com Vivi no lugar de Zidane.
    action = _routine(text, "Region5_SpeakBTN")
    check = "    ifnot ( IsMovementEnabled ) {\n        return\n    }\n"
    ladder = "DisableMove(  )\nDisableMenu(  )\nInitCode( 3, 0 )\nreturn\n"
    return _replace(text, action, _replace(action, check, check + _guard(INCURSAO, ladder)))


def patch_workshop(source: str) -> str:
    """Dá acesso à solução no teste de campo, com a volta física e sem registrar o ensaio."""
    text, newline = _field(source, 405)
    interaction = _routine(text, "Region3_SpeakBTN")
    normal = f"( {INCURSAO} ) && ( General_FieldEntrance == 39 )"
    guarded = f"( {normal} ) && !( {TESTE} )"
    updated = _replace(
        interaction,
        "        if ( VARL_GenBool_13027 == 0 ) {\n",
        f"        if ( ( VARL_GenBool_13027 == 0 ) || ( {TESTE} ) ) {{\n",
    )
    # O projeto de Contraluz separa a entrada direta 683 da porta física 39.
    # Somente a exigência de vidro e a gravação consultam a origem do teste.
    old = f"                if ( {INCURSAO} && ( General_FieldEntrance == 39 ) ) {{\n"
    updated = _replace(updated, old, f"                if ( {guarded} ) {{\n")
    original_reward = (
        f"                if ( ( {INCURSAO} && ( General_FieldEntrance == 39 ) )"
        " && ( GetItemCount(ConvertKeyItemId(1002)) != 0 ) ) {\n"
    )
    old_condition = f"                if ( ( {guarded} ) && ( GetItemCount(ConvertKeyItemId(1002)) != 0 ) ) {{\n"
    updated = _replace(updated, original_reward, old_condition)
    return _replace(text, interaction, updated).replace("\n", newline)
