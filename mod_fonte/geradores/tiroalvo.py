# O Fio da Nevoa: mini-jogo Tiro ao Alvo Flamejante (mapa 1459, anfitriao Mago Negro No. 33)
# Bits salvos: 12812-12814 premios, recorde em VARL_GenUInt16_1602 (bits 12816-12831).
# Variaveis do mapa (livres no 1459): Int16_40 pontos, UInt8_42 rodada, _43 alvo, _44 combo,
# _45 janela, _46 tempo, _47 resultado, _48 escolha.
import re,sys;sys.path.insert(0,'.')
from txtlib import vis,put
E='[SPED=2]...[SPED=-1]'
P='mod/textos_vila_mod.txt'; blk=open(P,encoding='utf-8').read()
def orig(u,lang):
    return re.search(r'#HW universal %d\n(?:.*?\n\n)*?#HW language %s\n(.*?)\n\n'%(u,lang),blk,re.S).group(1)
def make(u,lang,name,lines,choices=None):
    tags=re.match(r'((?:\[[A-Z]{4}=?[^\]]*\])*)',orig(u,lang)).group(1)
    tags=re.sub(r'\[STRT=\d+,\d+\]','',tags)
    body=[name]+lines; alll=body+(choices or [])
    w=int(max(vis(l) for l in alll)*6.2)+14+(18 if choices else 0)
    t='[STRT=%d,%d]'%(w,len(alll))+tags+'\n'.join(body)
    if choices: t+='\n[CHOO][MOVE=18,0]'+choices[0]+''.join('\n[MOVE=18,0]'+c for c in choices[1:])
    return t
def narr(line): return '[STRT=%d,1][MPOS=90,140][FLIM]%s'%(int(vis(line)*6.2)+14,line)
NPT,NEN='Mago Negro Nº 33','Black Mage No. 33'
S={
250:(['“Quer jogar Tiro ao Alvo Flamejante?','Acenda as lanternas com Fogo!”'],['“Want to play Flaming Target Practice?','Light the lanterns with Fire!”'],
     ['Jogar','Regras','Agora não'],['Play','Rules','Not now']),
252:(['“É assim: aparece uma direção na tela.','Aperte essa direção bem rápido e o Fogo','acende a lanterna. Errou a direção, apaga.','São 20 lanternas, cada vez mais rápido.','Acertos seguidos valem mais. Prêmios em','100, 200 e 300 pontos!”'],
     ['“Here’s how: a direction shows on screen.','Press that direction fast and your Fire','lights the lantern. Wrong way, it goes out.','20 lanterns, each one faster.','Streaks are worth more. Prizes at','100, 200 and 300 points!”']),
260:(['“Acabou! Você fez [NUMB=3] pontos.”'],['“That’s it! You scored [NUMB=3] points.”']),
261:(['“É um novo recorde! Vou anotar','na parede do estábulo.”'],['“That’s a new record! I’ll write it','on the stable wall.”']),
}
for u,v in S.items():
    blk=put(blk,u,'us',make(u,'us',NPT,v[0],v[2] if len(v)>2 else None))
    blk=put(blk,u,'en',make(u,'en',NEN,v[1],v[3] if len(v)>3 else None))
N={254:('Prepare o cajado'+E+' Já!','Ready your staff'+E+' Go!'),
   255:('-- CIMA --','-- UP --'),256:('-- DIREITA --','-- RIGHT --'),
   257:('-- BAIXO --','-- DOWN --'),258:('-- ESQUERDA --','-- LEFT --')}
for u,(pt,en) in N.items():
    blk=put(blk,u,'us',narr(pt)); blk=put(blk,u,'en',narr(en))
open(P,'w',encoding='utf-8').write(blk)

F='mod/field_1459_mod.txt'; s=open(F,encoding='utf-8').read()
if 'Tiro ao Alvo Flamejante' in s: sys.exit('ja aplicado')
def prize(bit,pts,item,qty):
    return f'''    if ( VAR_GlobInt16_40 >= {pts} ) {{
        if ( VARL_GenBool_{bit} == 0 ) {{
            set VARL_GenBool_{bit} = 1
            RunSoundCode3( 53248, 108, 0, -128, 125 )
            SetTextVariable( 0, {item} )
            AddItem( {item}, {qty} )
            WindowSync( 7, 0, 56 ) // premio de {pts} pontos
        }}
    }}
'''
dirs=[(0,16,255),(1,32,256),(2,64,257),(3,128,258)]
show=''.join(f'''        if ( VAR_GlobUInt8_43 == {d} ) {{
            WindowAsync( 5, 0, {t} )
        }}
''' for d,m,t in dirs)
check=''.join(f'''                if ( ( VAR_GlobUInt8_43 == {d} ) && IsButton({m}) ) {{
                    set VAR_GlobUInt8_47 = 1
                }}
''' for d,m,t in dirs)
game=f'''

#HW newfunction 40
Function Black_MageD_40
    // Tiro ao Alvo Flamejante: o jogo
    set VAR_GlobInt16_40 = 0
    set VAR_GlobUInt8_42 = 0
    set VAR_GlobUInt8_44 = 0
    set VAR_GlobUInt8_45 = 50
    WindowSync( 5, 0, 254 ) // Prepare o cajado... Ja!
    Wait( 15 )
    while ( VAR_GlobUInt8_42 < 20 ) {{
        set VAR_GlobUInt8_43 = ( GetRandom % 4 )
        set VAR_GlobUInt8_46 = 0
        set VAR_GlobUInt8_47 = 0
{show}        while ( ( VAR_GlobUInt8_47 == 0 ) && ( VAR_GlobUInt8_46 < VAR_GlobUInt8_45 ) ) {{
            Wait( 1 )
            set VAR_GlobUInt8_46 += 1
            if ( IsButton(240) ) {{
                set VAR_GlobUInt8_47 = 2
{check}            }}
        }}
        CloseWindow( 5 )
        if ( VAR_GlobUInt8_47 == 1 ) {{
            if ( VAR_GlobUInt8_44 < 5 ) {{
                set VAR_GlobUInt8_44 += 1
            }}
            set VAR_GlobInt16_40 += ( 10 + ( VAR_GlobUInt8_44 * 2 ) )
            RunScriptAsync( 2, 250, 40 ) // Vivi lanca Fogo
        }} else {{
            set VAR_GlobUInt8_44 = 0
            RunSoundCode3( 53248, 103, 0, -128, 125 )
        }}
        set VAR_GlobUInt8_42 += 1
        if ( VAR_GlobUInt8_45 > 20 ) {{
            set VAR_GlobUInt8_45 -= 2
        }}
        Wait( 25 )
    }}
    Wait( 15 )
    SetTextVariable( 3, VAR_GlobInt16_40 )
    WindowSync( 0, 128, 260 ) // resultado
    if ( VAR_GlobInt16_40 > VARL_GenUInt16_1602 ) {{
        set VARL_GenUInt16_1602 = VAR_GlobInt16_40
        WindowSync( 0, 128, 261 ) // novo recorde
    }}
{prize(12812,100,237,3)}{prize(12813,200,238,2)}{prize(12814,300,239,1)}    return
'''
viviani='''

#HW newfunction 40
Function Zidane_40
    // Tiro ao Alvo Flamejante: Vivi lanca Fogo
    RunAnimation( 12598 ) // Magic_Fire_M_1
    RunSoundCode3( 53248, 2490, 0, -73, 125 )
    WaitAnimation(  )
    RunAnimation( 12594 ) // Magic_Fire_M_3
    RunSoundCode3( 53248, 2491, 0, -73, 125 )
    WaitAnimation(  )
    return
'''
host='''        // Tiro ao Alvo Flamejante (mini-jogo da vila)
        WindowSync( 0, 128, 250 ) // convite: Jogar / Regras / Agora nao
        set VAR_GlobUInt8_48 = GetDialogChoice
        if ( VAR_GlobUInt8_48 == 1 ) {
            WindowSync( 0, 128, 252 ) // regras
            WindowSync( 0, 128, 250 ) // convite de novo
            set VAR_GlobUInt8_48 = GetDialogChoice
        }
        if ( VAR_GlobUInt8_48 == 0 ) {
            RunScriptSync( 2, 3, 40 ) // Black_MageD: o jogo
        }
'''
a=[l+'\n' for l in s.split('\n') if 'WindowSync( 0, 128, 468 )' in l][0]
assert s.count(a)==1; s=s.replace(a,a+host)
# funcoes novas no fim das entradas Black_MageD (entry 3) e PC0 (jogador)
i=s.index('#HW newentry 4\n'); s=s[:i].rstrip('\n')+game+'\n\n'+s[i:]
i=s.index('#HW newentry PC1\n'); s=s[:i].rstrip('\n')+viviani+'\n\n'+s[i:]
open(F,'w',encoding='utf-8').write(s)
print('ok')
