# O Fio da Nevoa: baus do jogo original usados no Ato 1 passam a usar bits nossos (o save de quem zerou ja tem os baus abertos)
import re,sys;sys.path.insert(0,'.')
from txtlib import vis,put
SC='General_ScenarioCounter'
def init_fix(s,B,N,livro=False):
    i=s.index(f'    if ( VARL_GenBool_{B} ) {{\n        SetStandAnimation( 7338 )') if not livro else None
    if livro: return s
    j=s.index('    SetObjectFlags( 49 )\n',i)
    add=f'''    if ( {SC} >= 12000 ) {{ // O Fio da Nevoa: bau do Ato 1 usa bit proprio
        if ( VARL_GenBool_{N} ) {{
            SetStandAnimation( 7338 ) // Dummy Open
        }} else {{
            SetStandAnimation( 7339 ) // Dummy Close
        }}
    }}
'''
    return s[:j]+add+s[j:]
def cond_fix(s,B,N):
    old=f'    if ( ( !VARL_GenBool_{B} ) && VAR_LocUInt8_0 ) {{\n'
    new=f'    if ( ( ( ( {SC} < 12000 ) && ( !VARL_GenBool_{B} ) ) || ( ( {SC} >= 12000 ) && ( !VARL_GenBool_{N} ) ) ) && VAR_LocUInt8_0 ) {{ // O Fio da Nevoa\n'
    assert s.count(old)==1,(B,s.count(old)); return s.replace(old,new)
def branch(s,B,body):
    k=s.index(f'    if ( ( ( ( {SC} < 12000 ) && ( !VARL_GenBool_{B} )')
    a0='            RunAnimation( 7336 ) // To_Open\n            WaitAnimation(  )\n'
    a=s.index(a0,k)+len(a0)
    b=re.compile(r'            RunScriptSync\( 2, 250, \d+ \) // Player Character\n').search(s,a).start()
    old=s[a:b]
    return s[:a]+f'            if ( {SC} >= 12000 ) {{ // O Fio da Nevoa: conteudo do Ato 1\n                Wait( 2 )\n                RunSoundCode3( 53248, 108, 0, -128, 125 ) // Play Sound\n'+body+'            } else {\n'+old+'            }\n'+s[b:]
def strip_old(s,B):
    # remove o desvio antigo (caverna_extras) que ficou dentro do ramo original
    return re.sub(r'                            if \( General_ScenarioCounter >= 12000 \) \{ // O Fio da Nevoa: bau novo\n.*?                            \} else \{\n(.*?)                            \}\n',
                  lambda m: re.sub(r'(?m)^    ','',m.group(1)), s, flags=re.S)
L='                '
# 302: Sopa Gelada (bit proprio 12848)
fn='mod/field_302_mod.txt'; s=open(fn,encoding='utf-8').read()
if 'bau do Ato 1 usa bit proprio' not in s:
    s=strip_old(s,7269); s=init_fix(s,7269,12848); s=cond_fix(s,7269,12848)
    s=branch(s,7269,f'''{L}WindowSync( 0, 16, 162 ) // Sopa Gelada da Caverna
{L}LearnAbility( 5, 97 ) // Quina aprende Frost
{L}WindowSync( 0, 16, 163 ) // Quina provou e aprendeu Frost
{L}set VARL_GenBool_12848 = 1 // prato 1 da Quina
''')
    open(fn,'w',encoding='utf-8').write(s); print('302 ok')
# 303: livro do Kuja (bit 12832)
fn='mod/field_303_mod.txt'; s=open(fn,encoding='utf-8').read()
if 'O Fio da Nevoa: livro ja lido' in s and 'VARL_GenBool_12832 ) { // O Fio da Nevoa: livro ja lido' not in s:
    s=s.replace('( General_ScenarioCounter >= 12000 ) && VARL_GenBool_7268 ) { // O Fio da Nevoa: livro ja lido','( General_ScenarioCounter >= 12000 ) && VARL_GenBool_12832 ) { // O Fio da Nevoa: livro ja lido')
    s=cond_fix(s,7268,12832)
    s=s.replace('                set VARL_GenBool_7268 = 1\n                RunSoundCode3( 53248, 108, 0, -128, 125 ) // Play Sound\n                WindowSync( 0, 16, 164 )','                RunSoundCode3( 53248, 108, 0, -128, 125 ) // Play Sound\n                WindowSync( 0, 16, 164 )')
    s=strip_old(s,7268)
    assert 'set VARL_GenBool_7268 = 1\n                RunSound' not in s
    open(fn,'w',encoding='utf-8').write(s); print('303 ok')
# 1457: Pao de Raiz no telhado (bit 12849), Quina aprende White Wind (AA 95)
P='mod/textos_vila_mod.txt'; t=open(P,encoding='utf-8').read()
def narr(lines):
    w=int(max(vis(l) for l in lines)*6.2)+14
    return '[STRT=%d,%d][MPOS=90,140][FLIM]'%(w,len(lines))+'\n'.join(lines)
t=put(t,485,'us',narr(['Dentro do baú: Pão de Raiz dos magos!']));t=put(t,485,'en',narr(['Inside the chest: the mages’ Root Bread!']))
t=put(t,486,'us',narr(['[QUIN] comeu na hora. “Gosto de floresta acordando.”','[QUIN] aprendeu White Wind!']))
t=put(t,486,'en',narr(['[QUIN] ate it at once. “Tastes like forest waking up.”','[QUIN] learned White Wind!']))
open(P,'w',encoding='utf-8').write(t)
fn='mod/field_1457_mod.txt'; s=open(fn,encoding='utf-8').read()
if 'bau do Ato 1 usa bit proprio' not in s:
    s=init_fix(s,7415,12849); s=cond_fix(s,7415,12849)
    s=branch(s,7415,f'''{L}WindowSync( 0, 16, 485 ) // Pao de Raiz
{L}LearnAbility( 5, 95 ) // Quina aprende White Wind
{L}WindowSync( 0, 16, 486 ) // Quina comeu e aprendeu White Wind
{L}set VARL_GenBool_12849 = 1 // prato 2 da Quina
''')
    open(fn,'w',encoding='utf-8').write(s); print('1457 ok')
