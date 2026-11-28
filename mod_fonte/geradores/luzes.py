# O Fio da Nevoa: mini-jogo "Luzes da Nevoa" no cemiterio (mapa 1452), com o Mago Negro No. 56.
# Liberado depois do recado das flores (bit 12805). Premios 12812-12814, recorde VARL_GenUInt16_1602.
# Entrada nova 13 = a luz (modelo 395 BlueMagicLight). Variaveis do mapa livres: bytes 40-53.
import re,sys;sys.path.insert(0,'.')
from txtlib import vis,put
E3='[SPED=2]...[SPED=-1]'
P='mod/textos_vila_mod.txt'; blk=open(P,encoding='utf-8').read()
def orig(u,lang):
    return re.search(r'#HW universal %d\n(?:.*?\n\n)*?#HW language %s\n(.*?)\n\n'%(u,lang),blk,re.S).group(1)
def make(name,lines,choices=None):
    body=[name]+lines; alll=body+(choices or [])
    w=int(max(vis(l) for l in alll)*6.2)+14+(18 if choices else 0)
    t='[STRT=%d,%d][TAIL=UPLF]'%(w,len(alll))+'\n'.join(body)
    if choices: t+='\n[CHOO][MOVE=18,0]'+choices[0]+''.join('\n[MOVE=18,0]'+c for c in choices[1:])
    return t
def narr(lines): 
    w=int(max(vis(l) for l in lines)*6.2)+14
    return '[STRT=%d,%d][MPOS=90,140][FLIM]'%(w,len(lines))+'\n'.join(lines)
NP,NE='Mago Negro Nº 56','Black Mage No. 56'
T={
250:(make(NP,['“Hoje à noite as luzes azuis vão aparecer','no cemitério. Sobra da Névoa, dizem.','Me ajuda a acendê-las, como sempre?”'],['Vamos','Como é mesmo?','Agora não']),
     make(NE,['“Tonight the blue lights will appear','in the cemetery. Leftover Mist, they say.','Help me light them, like always?”'],['Let’s go','How does it go?','Not now'])),
252:(make(NP,['“Cada luz aparece num túmulo e cresce.','Quando ela brilhar mais forte, aperte','o botão de confirmar e lance o Fogo.','Cedo ou tarde demais, ela se apaga.','São dez luzes, cada vez mais rápidas.”']),
     make(NE,['“Each light appears over a grave and grows.','When it shines brightest, press the','confirm button and cast your Fire.','Too early or too late, and it fades.','Ten lights, each one faster.”'])),
254:(narr(['Naquela noite, no cemitério'+E3]),narr(['That night, at the cemetery'+E3])),
260:(make(NP,['“Você acendeu [NUMB=3] de 10 luzes.','Elas sobem bonitas, não sobem?”']),
     make(NE,['“You lit [NUMB=3] of 10 lights.','They rise so beautifully, don’t they?”'])),
261:(make(NP,['“É o máximo que você já acendeu!','Vou contar para os outros.”']),
     make(NE,['“That’s the most you’ve ever lit!','I’ll tell the others.”'])),
}
for u,(pt,en) in T.items():
    blk=put(blk,u,'us',pt); blk=put(blk,u,'en',en)
open(P,'w',encoding='utf-8').write(blk)

F='mod/field_1452_mod.txt'; s=open(F,encoding='utf-8').read()
if 'Luzes da Nevoa' in s: sys.exit('ja aplicado')
fade=lambda r,g,b,ind:(f'''{ind}if ( VAR_GlobUInt8_17 == 255 ) {{
{ind}    set AngleOfVector(( GetScreenCalculatedX - 160 ), ( GetScreenCalculatedY - 112 ))
{ind}}}
{ind}CalculateScreenPosition( 250 ) // Player Character
{ind}FadeFilter( 6, 30, VAR_GlobUInt8_17, {r}, {g}, {b} )
{ind}Wait( 30 )
''')
def prize(bit,minimo,item,qty,ind):
    return f'''{ind}if ( VAR_GlobUInt8_40 >= {minimo} ) {{
{ind}    if ( VARL_GenBool_{bit} == 0 ) {{
{ind}        set VARL_GenBool_{bit} = 1
{ind}        RunSoundCode3( 53248, 108, 0, -128, 125 )
{ind}        SetTextVariable( 0, {item} )
{ind}        AddItem( {item}, {qty} )
{ind}        WindowSync( 7, 0, 56 ) // premio por {minimo} luzes
{ind}    }}
{ind}}}
'''
I='                '
game=f'''        // Luzes da Nevoa (mini-jogo): liberado depois do recado das flores
        if ( VARL_GenBool_12805 == 1 ) {{
            WindowSync( 0, 128, 250 ) // convite
            set VAR_GlobUInt8_48 = GetDialogChoice
            if ( VAR_GlobUInt8_48 == 1 ) {{
                WindowSync( 0, 128, 252 ) // regras
                WindowSync( 0, 128, 250 ) // convite de novo
                set VAR_GlobUInt8_48 = GetDialogChoice
            }}
            if ( VAR_GlobUInt8_48 == 0 ) {{
{fade(100,100,40,I)}                WindowSync( 5, 0, 254 ) // Naquela noite...
                set VAR_GlobUInt8_40 = 0
                set VAR_GlobUInt8_41 = 0
                set VAR_GlobUInt8_42 = 6
                while ( VAR_GlobUInt8_41 < 10 ) {{
                    Wait( 20 )
                    set VAR_GlobUInt8_43 = ( GetRandom % 4 )
                    set VAR_GlobInt16_44 = ( GetEntryPosX(250) - 320 )
                    set VAR_GlobInt16_46 = ( GetEntryPosY(250) + 260 )
                    set VAR_GlobInt16_50 = ( GetEntryPosZ(250) - 280 )
                    if ( ( VAR_GlobUInt8_43 & 1 ) != 0 ) {{
                        set VAR_GlobInt16_44 += 640
                    }}
                    if ( VAR_GlobUInt8_43 >= 2 ) {{
                        set VAR_GlobInt16_46 -= 420
                    }}
                    RunScriptSync( 2, 13, 20 ) // a luz aparece
                    RunScriptAsync( 2, 250, 41 ) // Vivi olha para a luz
                    set VAR_GlobInt16_52 = 1
                    set VAR_GlobUInt8_49 = 0
                    set VAR_GlobUInt8_48 = 0
                    while ( VAR_GlobUInt8_48 == 0 ) {{
                        SetObjectSize( 13, VAR_GlobInt16_52, VAR_GlobInt16_52, VAR_GlobInt16_52 )
                        Wait( 1 )
                        if ( IsButton(131072L) ) {{
                            if ( VAR_GlobInt16_52 >= 96 ) {{
                                set VAR_GlobUInt8_48 = 1
                            }} else {{
                                set VAR_GlobUInt8_48 = 2
                            }}
                        }}
                        if ( VAR_GlobUInt8_49 == 0 ) {{
                            set VAR_GlobInt16_52 += VAR_GlobUInt8_42
                            if ( VAR_GlobInt16_52 >= 127 ) {{
                                set VAR_GlobUInt8_49 = 1
                            }}
                        }} else {{
                            set VAR_GlobInt16_52 -= VAR_GlobUInt8_42
                            if ( VAR_GlobInt16_52 <= 4 ) {{
                                set VAR_GlobUInt8_48 = 2
                            }}
                        }}
                    }}
                    if ( VAR_GlobUInt8_48 == 1 ) {{
                        RunScriptAsync( 2, 250, 40 ) // Vivi lanca Fogo
                        RunSoundCode3( 53248, 2490, 0, -73, 125 )
                        Wait( 12 )
                        RunSoundCode3( 53248, 2491, 0, -73, 125 )
                        while ( VAR_GlobInt16_52 < 220 ) {{
                            set VAR_GlobInt16_52 += 12
                            SetObjectSize( 13, VAR_GlobInt16_52, VAR_GlobInt16_52, VAR_GlobInt16_52 )
                            Wait( 1 )
                        }}
                        set VAR_GlobUInt8_40 += 1
                    }} else {{
                        RunSoundCode3( 53248, 103, 0, -128, 125 )
                        while ( VAR_GlobInt16_52 > 4 ) {{
                            set VAR_GlobInt16_52 -= 8
                            SetObjectSize( 13, VAR_GlobInt16_52, VAR_GlobInt16_52, VAR_GlobInt16_52 )
                            Wait( 1 )
                        }}
                    }}
                    RunScriptSync( 2, 13, 21 ) // a luz some
                    set VAR_GlobUInt8_41 += 1
                    if ( VAR_GlobUInt8_42 < 14 ) {{
                        set VAR_GlobUInt8_42 += 1
                    }}
                }}
                Wait( 20 )
{fade(0,0,0,I)}                SetTextVariable( 3, VAR_GlobUInt8_40 )
                WindowSync( 0, 128, 260 ) // resultado
                if ( VAR_GlobUInt8_40 > VARL_GenUInt16_1602 ) {{
                    set VARL_GenUInt16_1602 = VAR_GlobUInt8_40
                    WindowSync( 0, 128, 261 ) // recorde
                }}
{prize(12812,5,237,2,I)}{prize(12813,8,238,2,I)}{prize(12814,10,239,1,I)}            }}
        }}
'''
a='''            WindowSync( 7, 0, 56 ) // "  Received Item!  "
        }
    }
    set VAR_GlobBool_158 = 1'''
i=s.index('presente de despedida: No 56'); j=s.index(a,i)
cut=j+len('            WindowSync( 7, 0, 56 ) // "  Received Item!  "\n        }\n')
s=s[:cut]+game+s[cut:]
# Vivi: funcoes 40 (Fogo) e 41 (olhar para a luz) na entrada do jogador
vivi='''

#HW newfunction 40
Function Zidane_40
    // Luzes da Nevoa: Vivi lanca Fogo
    TurnTowardObject( 13, 4 )
    RunAnimation( 12598 ) // Magic_Fire_M_1
    WaitAnimation(  )
    RunAnimation( 12594 ) // Magic_Fire_M_3
    WaitAnimation(  )
    return


#HW newfunction 41
Function Zidane_41
    // Luzes da Nevoa: Vivi olha para a luz
    TurnTowardObject( 13, 8 )
    return
'''
k=s.index('#HW newentry PC1\n'); s=s[:k].rstrip('\n')+vivi+'\n\n'+s[k:]
luz='''

#HW newentry 13
#HW newfunction 0
Function Luz_Init
    SetModel( 395, 93 ) // BlueMagicLight
    CreateObject( 0, 0 )
    SetStandAnimation( 2311 ) // Dummy B
    DisableShadow(  )
    SetObjectFlags( 14 )
    return


#HW newfunction 1
Function Luz_Loop
    DisableShadow(  )
    Wait( 1 )
    loop


#HW newfunction 20
Function Luz_20
    MoveInstantXZY( VAR_GlobInt16_44, VAR_GlobInt16_50, VAR_GlobInt16_46 )
    SetObjectSize( 255, 1, 1, 1 ) // This
    SetObjectFlags( 7 )
    return


#HW newfunction 21
Function Luz_21
    SetObjectFlags( 14 )
    return
'''
s=s.rstrip('\n')+luz
open(F,'w',encoding='utf-8').write(s)
print('ok')
