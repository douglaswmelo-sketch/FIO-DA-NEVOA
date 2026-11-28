import re
def u16(v): return v & 0xFFFF
def actor_vivi(idx,x,z,ang,player=True):
    return f'''#HW newentry {idx}
#HW newfunction 0
Function Vivi_Init
    set VAR_GlobInt16_0 = {u16(x)}
    set VAR_GlobInt16_4 = {u16(z)}
    set VAR_GlobInt16_6 = {ang}
    SetModel( 8, 61 ) // Vivi
    CreateObject( VAR_GlobInt16_0, VAR_GlobInt16_4 )
    TurnInstant( VAR_GlobInt16_6 )
    SetStandAnimation( 148 ) // Idle
    SetWalkAnimation( 571 ) // Walk
    SetRunAnimation( 419 ) // Run
    SetLeftAnimation( 917 ) // Turn_L
    SetRightAnimation( 918 ) // Turn_R
    SetObjectLogicalSize( 20, 30, 44 )
    SetAnimationStandSpeed( 14, 16, 18, 20 )
    SetHeadFocusMask( 65, 57 )
    SetWalkSpeed( 20 )
{"    DefinePlayerCharacter(  )" if player else ""}
    return
'''
def actor(idx,name,model,anims,size,head,x,z,ang):
    i,w,r,l,rt=anims
    return f'''#HW newentry {idx}
#HW newfunction 0
Function {name}_Init
    set VAR_GlobInt16_0 = {u16(x)}
    set VAR_GlobInt16_4 = {u16(z)}
    set VAR_GlobInt16_6 = {ang}
    SetModel( {model} ) // {name}
    CreateObject( VAR_GlobInt16_0, VAR_GlobInt16_4 )
    TurnInstant( VAR_GlobInt16_6 )
    SetStandAnimation( {i} ) // Idle
    SetWalkAnimation( {w} ) // Walk
    SetRunAnimation( {r} ) // Run
    SetLeftAnimation( {l} ) // Turn_L
    SetRightAnimation( {rt} ) // Turn_R
    SetObjectLogicalSize( {size} )
    SetAnimationStandSpeed( 14, 16, 18, 20 )
    SetHeadFocusMask( {head} )
    SetWalkSpeed( 20 )
    return
'''
QUINA=dict(name='Quina',model='273, 92',anims=(3228,3237,3230,3235,3227),size='40, 48, 60',head='65, 45')
GARNET=dict(name='Garnet',model='419, 91',anims=(3602,3606,3606,3606,3606),size='20, 26, 42',head='89, 4')
MIKOTO=dict(name='Mikoto',model='539, 87',anims=(1717,1738,1726,1730,1734),size='20, 20, 30',head='0, 65')
def music(mid):
    return f'''        RunSoundCode( 0, {mid} ) // Play Music
        while ( SyncSounds != 0 ) {{
            Wait( 1 )
        }}
        set Field_MusicVolume = 125
        RunSoundCode1( 16897, {mid}, Field_MusicVolume ) // Music Volume
        set VAR_GlobBool_167 = 0
'''
FADEIN='''        if ( VAR_GlobUInt8_17 == 255 ) {
            set AngleOfVector(( GetScreenCalculatedX - 160 ), ( GetScreenCalculatedY - 112 ))
        }
        CalculateScreenPosition( 250 ) // Player Character
        FadeFilter( 7, 24, VAR_GlobUInt8_17, 0, 0, 0 )
'''
def fadeout_go(field,entrance,comment=''):
    return f'''        if ( VAR_GlobUInt8_17 == 255 ) {{
            set AngleOfVector(( GetScreenCalculatedX - 160 ), ( GetScreenCalculatedY - 112 ))
        }}
        CalculateScreenPosition( 250 ) // Player Character
        FadeFilter( 6, 32, VAR_GlobUInt8_17, 255, 255, 255 )
        Wait( 40 )
        set VAR_GlobBool_167 = 1
        RunSoundCode( 265, 65535 ) // Stop Current Music
        set General_FieldEntrance = {entrance}
        Field( {field} ) // {comment}
'''
def inject(src, entrance, init_body, loop_body, new_entries):
    s=src
    # bloco no Main_Init antes do SetControlDirection
    m=re.search(r'(Function Main_Init\n(?:.*\n)*?)(    SetControlDirection\()',s)
    assert m
    blk=f'''    if ( General_FieldEntrance == {entrance} ) {{
        // O FIO DA NEVOA
        DisableMove(  )
        DisableMenu(  )
{init_body}        Wait( 2 )
{FADEIN}        return
    }}
'''
    s=s[:m.end(1)]+blk+s[m.end(1):]
    loopfn=f'''#HW newfunction 1
Function Main_Loop
    if ( General_FieldEntrance == {entrance} ) {{
{loop_body}    }}
    return


'''
    if 'Function Main_Loop\n' in s:
        a=s.index('Function Main_Loop\n')+len('Function Main_Loop\n')
        s=s[:a]+loopfn.split('Function Main_Loop\n',1)[1].rsplit('    return\n',1)[0]+s[a:]
    else:
        b=s.index('#HW newentry 1\n')
        s=s[:b]+loopfn+s[b:]
    s=s.rstrip('\n')+'\n\n\n'+'\n\n'.join(e.rstrip('\n') for e in new_entries)+'\n'
    return s


ZID2VIVI = {200: (148, 'Idle'), 25: (571, 'Walk'), 38: (419, 'Run'), 40: (917, 'Turn_L'), 41: (918, 'Turn_R'), 55: (912, 'Break1')}

def vivify(src):
    """Faz o personagem controlado (entrada PC0 Zidane) usar o modelo e animacoes do Vivi."""
    m = re.search(r'#HW newentry PC0\n(?:.*\n)*?(?=#HW newentry |\Z)', src)
    if not m or 'SetModel( 98, 93 )' not in m.group(0):
        return src, False
    e = m.group(0)
    e = e.replace('SetModel( 98, 93 ) // Zidane', 'SetModel( 8, 61 ) // Vivi (O Fio da Nevoa)')
    def anim(mm):
        a = int(mm.group(2))
        if a in ZID2VIVI:
            return f'{mm.group(1)}{ZID2VIVI[a][0]} ) // {ZID2VIVI[a][1]}'
        return mm.group(0)
    e = re.sub(r'(Set(?:Stand|Walk|Run|Left|Right|Inactive)Animation\( )(\d+) \)(?: // \S+)?', anim, e)
    e = re.sub(r'RunModelCode\( (1[678]), (25|38), ', lambda mm: f'RunModelCode( {mm.group(1)}, {ZID2VIVI[int(mm.group(2))][0]}, ', e)
    e = e.replace('SetObjectLogicalSize( 20, 24, 40 )', 'SetObjectLogicalSize( 20, 30, 44 )')
    e = e.replace('SetHeadFocusMask( 97, 61 )', 'SetHeadFocusMask( 65, 57 )')
    return src[:m.start()] + e + src[m.end():], True

