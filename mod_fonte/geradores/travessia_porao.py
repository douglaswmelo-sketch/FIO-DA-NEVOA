"""Original cargo hold cutscene inserted into a local Hades Workshop export."""

import re


_CONDITION = '( General_ScenarioCounter == 12010 ) && ( General_FieldEntrance == 510 )'


def _replace_once(script: str, anchor: str, replacement: str) -> str:
    if script.count(anchor) != 1:
        raise ValueError(f'Cargo hold: expected one {anchor.strip()!r}')
    return script.replace(anchor, replacement, 1)


def patch_hold(script: str) -> str:
    """Add the scene without replacing or editing the base route's bytecode source."""
    if re.findall(r'(?m)^#HW fileid (\d+)\b', script) != ['504']:
        raise ValueError('Cargo hold: expected an isolated #HW fileid 504 section')

    main = f'''Function Main_Init
    if ( {_CONDITION} ) {{
        // O Fio da Nevoa: a terceira parada do Vivi.
        set General_LoadedGame = 0
        set VAR_GlobBool_158 = 0
        set VAR_GlobBool_159 = 0
        set Field_AmbientSoundID1 = 65535
        set Field_AmbientSoundID2 = 65535
        set Field_AmbientSoundState1 = 0
        set Field_AmbientSoundState2 = 0
        DisableMove(  )
        DisableMenu(  )
        SetTriangleFlagMask( 127 )
        InitObject( 15, 0 )
        MoveCamera( 240, 136, 1, 0 )
        Wait( 2 )
        FadeFilter( 7, 16, -64, 0, 0, 0 )
        Wait( 18 )
        WindowSync( 0, 16, 327 )
        MoveCamera( 246, 140, 24, 8 )
        RunScriptSync( 2, 15, 19 )
        Wait( 25 )
        FadeFilter( 6, 20, -64, 0, 0, 0 )
        Wait( 22 )
        WindowSync( 0, 16, 328 )
        MoveCamera( 240, 136, 1, 0 )
        RunSoundCode3( 53248, 1361, 0, -128, 90 )
        FadeFilter( 7, 12, -64, 0, 0, 0 )
        Wait( 14 )
        WindowSync( 0, 16, 329 )
        RunScriptSync( 2, 15, 20 )
        WindowSync( 0, 16, 330 )
        RunScriptSync( 2, 15, 21 )
        FadeFilter( 6, 16, -64, 0, 0, 0 )
        Wait( 18 )
        WindowSync( 0, 16, 331 )
        // Entrada 233 do cais espera que o controle ja esteja liberado.
        set VAR_GlobBool_158 = 1
        set General_ScenarioCounter = 12005
        set General_FieldEntrance = 233
        Field( 2458 )
        return
    }}
'''

    player_init = f'''Function Zidane_Init
    if ( {_CONDITION} ) {{
        SetModel( 8, 61 )
        CreateObject( -1000, 1112 )
        MoveInstantXZY( -1000, 0, 1112 )
        TurnInstant( 255 )
        SetStandAnimation( 148 )
        SetWalkAnimation( 571 )
        SetRunAnimation( 419 )
        SetLeftAnimation( 917 )
        SetRightAnimation( 918 )
        SetInactiveAnimation( 148 )
        SetObjectLogicalSize( 8, 8, 30 )
        SetHeadFocusMask( 65, 57 )
        SetObjectSize( 255, 52, 52, 52 )
        SetPathing( 0 )
        DefinePlayerCharacter(  )
        return
    }}
'''

    player_loop = f'''Function Zidane_Loop
    if ( {_CONDITION} ) {{
        return
    }}
'''

    motions = f'''#HW newfunction 19
Function Zidane_19
    if ( {_CONDITION} ) {{
        RunAnimation( 2334 )
        WaitAnimation(  )
        SetAnimationFlags( 2, 0 )
        RunAnimation( 2338 )
    }}
    return


#HW newfunction 20
Function Zidane_20
    if ( {_CONDITION} ) {{
        RunSoundCode3( 53248, 1361, 0, -128, 125 )
        MoveCamera( 254, 143, 4, 8 )
        SetAnimationFlags( 0, 0 )
        SetWalkAnimation( 419 )
        SetWalkSpeed( 60 )
        InitWalk(  )
        WalkXZY( -1000, 0, 820 )
        RunSoundCode3( 53248, 1361, 0, -128, 110 )
        MoveCamera( 240, 136, 10, 8 )
        SetWalkAnimation( 571 )
        TurnInstant( 0 )
        RunAnimation( 912 )
        WaitAnimation(  )
    }}
    return


#HW newfunction 21
Function Zidane_21
    if ( {_CONDITION} ) {{
        SetWalkAnimation( 419 )
        SetWalkSpeed( 60 )
        InitWalk(  )
        WalkXZY( -970, 0, 562 )
    }}
    return


'''

    for addition in (main, player_init, player_loop):
        anchor = addition.splitlines(keepends=True)[0]
        script = _replace_once(script, anchor, addition)
    anchor = '#HW newentry PC1\n'
    return _replace_once(script, anchor, motions + anchor)
