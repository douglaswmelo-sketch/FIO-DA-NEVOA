"""Cenas originais da Travessia em Conde Petie, campo 1500."""

import re


_MAIN = """    if ( General_ScenarioCounter == 12010 ) { // Travessia do Vivi: ponte de Conde Petie
        set General_LoadedGame = 0
        set VAR_GlobBool_158 = 0
        set VAR_GlobBool_159 = 0
        DisableMove(  )
        DisableMenu(  )
        SetControlDirection( 8, 0 )
        SetTriangleFlagMask( 127 )
        InitObject( 6, 0 ) // Vivi neste trecho
        InitObject( 12, 0 ) // Jovem anao
        InitObject( 13, 0 ) // Sacerdote
        ShowTile( 5, 0 )
        ShowTile( 6, 0 )
        RunSoundCode( 0, 90 ) // Conde Petie
        set VAR_GlobBool_167 = 0
        Wait( 4 )
        CalculateScreenPosition( 250 )
        FadeFilter( 7, 16, 255, 0, 0, 0 )
        Wait( 18 )
        WindowSync( 0, 16, 396 ) // Travessia: a ponte
        RunScriptSync( 2, 6, 40 ) // O corpo de Vivi para
        Wait( 20 )
        WindowSync( 0, 16, 397 ) // Travessia: o tempo passa
        FadeFilter( 6, 24, 255, 0, 0, 0 )
        Wait( 25 )
        RunScriptSync( 2, 12, 40 ) // O jovem anao se aproxima durante o corte
        RunScriptSync( 2, 13, 40 ) // O sacerdote o acompanha
        FadeFilter( 7, 24, 255, 0, 0, 0 )
        Wait( 25 )
        WindowSync( 0, 16, 398 ) // Travessia: as lanternas ja estao acesas
        WindowSyncEx( 12, 0, 128, 399 ) // Jovem anao
        RunScriptSync( 2, 6, 41 ) // Vivi volta a se mexer
        WindowSyncEx( 6, 0, 128, 400 ) // Vivi
        WindowSync( 0, 16, 401 ) // Travessia: a carga
        WindowSyncEx( 6, 0, 128, 402 ) // Vivi
        WindowSyncEx( 13, 0, 128, 403 ) // Sacerdote
        WindowSyncEx( 6, 0, 128, 404 ) // Vivi
        WindowSyncEx( 13, 0, 128, 405 ) // Sacerdote
        WindowSyncEx( 6, 0, 128, 406 ) // Vivi decide embarcar
        WindowSync( 0, 16, 407 ) // Dois guardas chegam para conferir a carga
        WindowSync( 0, 16, 408 ) // Guarda
        WindowSyncEx( 6, 0, 128, 409 ) // Vivi
        WindowSync( 0, 16, 410 ) // Guarda
        BattleEx( 1, 0, 271 ) // Dois guardas, forma fixa
        Wait( 2 ) // Deixa Main_Reinit devolver os atores à cena
        FadeFilter( 7, 16, 255, 0, 0, 0 )
        Wait( 18 )
        WindowSync( 0, 16, 411 ) // O jovem anao espera com o carro
        WindowSyncEx( 12, 0, 128, 412 ) // Jovem anao
        WindowSyncEx( 6, 0, 128, 413 ) // Vivi
        FadeFilter( 6, 24, 255, 0, 0, 0 )
        Wait( 25 )
        set VAR_GlobBool_167 = 1
        RunSoundCode( 265, 65535 ) // Stop Current Music
        set General_FieldEntrance = 510
        if ( Field_AmbientSoundState1 < 9 ) {
            set Field_AmbientSoundState1 = 3
        }
        if ( Field_AmbientSoundState2 < 9 ) {
            set Field_AmbientSoundState2 = 3
        }
        Field( 504 ) // Cargo Ship/Engine Room
        return
    }
"""


_REINIT = """#HW newfunction 10
Function Main_Reinit
    if ( General_ScenarioCounter == 12010 ) {
        set VAR_GlobBool_158 = 0
        DisableMove(  )
        DisableMenu(  )
        SetTriangleFlagMask( 127 )
    }
    return


"""


_VIVI_INIT = """    if ( General_ScenarioCounter == 12010 ) { // Travessia do Vivi
        SetModel( 8, 61 )
        CreateObject( -1566, -2963 )
        TurnInstant( 128 )
        SetStandAnimation( 148 )
        SetWalkAnimation( 571 )
        SetRunAnimation( 419 )
        SetLeftAnimation( 917 )
        SetRightAnimation( 918 )
        SetInactiveAnimation( 912 )
        SetObjectLogicalSize( 20, 30, 44 )
        SetObjectFlags( 7 )
        DefinePlayerCharacter(  )
        return
    }
"""


_VIVI_ACTIONS = """#HW newfunction 40
Function Vivi_Travessia_Parar
    SetAnimationFlags( 1, 0 )
    SetAnimationInOut( 5, 5 )
    RunAnimation( 571 )
    return


#HW newfunction 41
Function Vivi_Travessia_Voltar
    StopAnimation(  )
    SetAnimationFlags( 0, 0 )
    SetAnimationInOut( 0, 255 )
    SetStandAnimation( 148 )
    TurnInstant( Angle(GetEntryPosX(12), GetEntryPosY(12)) )
    return


"""


_DWARFS = """#HW newentry 12
#HW newfunction 0
Function Jovem_Anao_Init
    if ( General_ScenarioCounter == 12010 ) {
        SetModel( 422, 62 )
        CreateObject( -1918, -2927 )
        SetStandAnimation( 7275 )
        TurnInstant( Angle(GetEntryPosX(6), GetEntryPosY(6)) )
        SetObjectFlags( 14 )
    }
    return


#HW newfunction 40
Function Jovem_Anao_Revelar
    SetObjectFlags( 7 )
    return


#HW newentry 13
#HW newfunction 0
Function Sacerdote_Init
    if ( General_ScenarioCounter == 12010 ) {
        SetModel( 268, 75 )
        CreateObject( -1808, -2803 )
        SetStandAnimation( 4459 )
        TurnInstant( Angle(GetEntryPosX(6), GetEntryPosY(6)) )
        SetObjectFlags( 14 )
    }
    return


#HW newfunction 40
Function Sacerdote_Revelar
    SetObjectFlags( 7 )
    return
"""


def patch_bridge(script: str) -> str:
    """Troca só a entrada do mod e acrescenta a encenação ao mapa existente."""
    if re.findall(r"(?m)^#HW fileid ([0-9]+)\b", script) != ["1500"]:
        raise ValueError("A Travessia precisa do script do campo 1500 isolado.")

    marker = "// Travessia do Vivi: ponte de Conde Petie"
    if marker in script:
        if not all(fragment in script for fragment in (_MAIN, _REINIT, _VIVI_INIT, _VIVI_ACTIONS, _DWARFS)):
            raise ValueError("A cena da ponte está modificada ou incompleta.")
        return script

    provisional = re.compile(
        r"(?m)^    if \( General_ScenarioCounter == 12010 \) \{ // [^\n]*\(provisorio\)\n"
        r"(?:[^\n]*\n)*?^    \}\n"
    )
    main = "Function Main_Init\n"
    first_entry = "#HW newentry 1\n"
    player = "Function Zidane_Init\n"
    next_entry = "#HW newentry PC1\n"
    original_branch = provisional.search(script)
    if (
        any(script.count(anchor) != 1 for anchor in (main, first_entry, player, next_entry))
        or original_branch is None
        or original_branch.start() != script.index(main) + len(main)
        or "#HW newfunction 10\n" in script[:script.index(first_entry)]
        or re.search(r"(?m)^#HW newentry (12|13)$", script)
    ):
        raise ValueError("A estrutura do campo 1500 diverge da cena provisória registrada.")

    script = provisional.sub(lambda _: _MAIN, script, count=1)
    script = script.replace(first_entry, _REINIT + first_entry, 1)
    script = script.replace(player, player + _VIVI_INIT, 1)
    script = script.replace(next_entry, _VIVI_ACTIONS + next_entry, 1)
    return script.rstrip("\n") + "\n\n\n" + _DWARFS
