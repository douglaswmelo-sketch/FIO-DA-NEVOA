# O Fio da Nevoa: viagem solo do Vivi, parte 1 (vila -> parada fixa -> mapa-mundi a pe -> Conde Petie -> provisorio ate Alexandria)
import re,sys;sys.path.insert(0,'.')
from txtlib import vis,put,getblock
E3='[SPED=2]...[SPED=-1]'
def narr(lines):
    w=int(max(vis(l) for l in lines)*6.2)+14
    return '[STRT=%d,%d][MPOS=90,140][FLIM]'%(w,len(lines))+'\n'.join(lines)
# textos da vila (bloco 37)
P='mod/textos_vila_mod.txt'; t=open(P,encoding='utf-8').read()
V={255:(['[VIVI] deu os primeiros passos para fora da vila.','Sozinho, pela primeira vez.'],['[VIVI] took his first steps out of the village.','Alone, for the first time.']),
487:(['No meio da trilha, as pernas dele pararam.','Depois os braços. Depois tudo.'],['Halfway down the trail, his legs stopped.','Then his arms. Then everything.']),
52:([E3],[E3]),
53:(['Quando voltou a si, o sol já tinha mudado de lugar.','Ninguém viu. Ninguém esperou.'],['When he came back, the sun had moved across the sky.','No one saw. No one waited.']),
256:(['“Tudo bem'+E3+' Eu continuo.”'],['“It’s okay'+E3+' I’ll keep going.”'])}
for u,(pt,en) in V.items(): t=put(t,u,'us',narr(pt)); t=put(t,u,'en',narr(en))
open(P,'w',encoding='utf-8').write(t)
# textos de Conde Petie (bloco 32)
P='mod/textos_condepetie_mod.txt'
import os
t=open(P,encoding='utf-8').read() if os.path.exists(P) else '#HW filetype TEXT\n\n'+getblock(32)
C={54:(['Conde Petie. Os anões carregavam pedra','numa nave de carga para Alexandria.'],['Conde Petie. The dwarves were loading stone','onto a cargo ship bound for Alexandria.']),
55:(['[VIVI] se escondeu entre as caixas'+E3,'e esperou a nave subir.'],['[VIVI] hid among the crates'+E3,'and waited for the ship to lift off.']),
9:(['Dias depois'+E3+' Alexandria.'],['Days later'+E3+' Alexandria.'])}
for u,(pt,en) in C.items(): t=put(t,u,'us',narr(pt)); t=put(t,u,'en',narr(en))
open(P,'w',encoding='utf-8').write(t)
# 1450: saida da vila
fn='mod/field_1450_mod.txt'; s=open(fn,encoding='utf-8').read()
a=s.index('            set General_ScenarioCounter = 12005 // viagem (provisorio')
b=s.index('            Field( 2450 ) // Alexandria/Main Street (cidade em reconstrucao)\n',a)+len('            Field( 2450 ) // Alexandria/Main Street (cidade em reconstrucao)\n')
L='            '
novo=f'''{L}set General_ScenarioCounter = 12010 // O Fio da Nevoa: viagem a pe ate Conde Petie
{L}WindowAsync( 0, 16, 255 ) // primeiros passos, sozinho
{L}Wait( 110 )
{L}CloseWindow( 0 )
{L}Wait( 20 )
{L}WindowAsync( 0, 16, 487 ) // parada fixa 1: o corpo para
{L}Wait( 120 )
{L}CloseWindow( 0 )
{L}Wait( 40 )
{L}WindowAsync( 0, 16, 52 ) // silencio
{L}Wait( 150 )
{L}CloseWindow( 0 )
{L}Wait( 40 )
{L}WindowAsync( 0, 16, 53 ) // o sol mudou de lugar
{L}Wait( 120 )
{L}CloseWindow( 0 )
{L}Wait( 20 )
{L}WindowAsync( 0, 16, 256 ) // Tudo bem, eu continuo
{L}Wait( 90 )
{L}CloseWindow( 0 )
{L}Wait( 10 )
{L}set VAR_GenInt24_64 = 245484L // posicao no mapa-mundi: saida da floresta da vila
{L}set VAR_GenInt16_67 = 64424
{L}set VAR_GenInt24_69 = 4294866212L
{L}set World_PlayerAngle = 226
{L}set General_FieldEntrance = 25
{L}set VARL_GenBool_766 = 1
{L}if ( Field_AmbientSoundState1 < 9 ) {{ // O Fio da Nevoa: evita "Error Env Play" no proximo mapa
{L}    set Field_AmbientSoundState1 = 3
{L}}}
{L}if ( Field_AmbientSoundState2 < 9 ) {{
{L}    set Field_AmbientSoundState2 = 3
{L}}}
{L}set World_MusicVolume = 125
{L}set World_WhiteTransition = 0
{L}WorldMap( 9000 ) // a pe, sem nave (O Fio da Nevoa)
'''
s=s[:a]+novo+s[b:]; open(fn,'w',encoding='utf-8').write(s)
# 1500: chegada em Conde Petie (provisorio ate a cena dos anoes e o porao da nave)
fn='mod/field_1500_mod.txt'; s=open(fn,encoding='utf-8').read()
if 'O Fio da Nevoa' not in s:
    old='Function Main_Init\n'
    L='        '
    new=old+f'''    if ( General_ScenarioCounter == 12010 ) {{ // O Fio da Nevoa: Vivi chega a Conde Petie (provisorio)
{L}set VAR_GlobBool_167 = 1
{L}WindowAsync( 0, 16, 54 ) // anoes carregando a nave
{L}Wait( 120 )
{L}CloseWindow( 0 )
{L}Wait( 20 )
{L}WindowAsync( 0, 16, 55 ) // escondido entre as caixas
{L}Wait( 110 )
{L}CloseWindow( 0 )
{L}Wait( 20 )
{L}WindowAsync( 0, 16, 9 ) // Dias depois... Alexandria
{L}Wait( 90 )
{L}CloseWindow( 0 )
{L}Wait( 10 )
{L}set General_ScenarioCounter = 12005
{L}set General_FieldEntrance = 201
{L}if ( Field_AmbientSoundState1 < 9 ) {{
{L}    set Field_AmbientSoundState1 = 3
{L}}}
{L}if ( Field_AmbientSoundState2 < 9 ) {{
{L}    set Field_AmbientSoundState2 = 3
{L}}}
{L}Field( 2450 ) // Alexandria/Main Street (cidade em reconstrucao)
{L}return
    }}
'''
    assert s.count(old)==1; s=s.replace(old,new); open(fn,'w',encoding='utf-8').write(s)
print('ok')
