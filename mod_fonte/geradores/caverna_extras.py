# O Fio da Nevoa: Caverna de Gelo - 1o prato da Quina (bau do Ether, 302) e 1a pagina do Kuja (bau da Potion, 303)
import re,sys;sys.path.insert(0,'.')
from txtlib import vis,put
E3='[SPED=2]...[SPED=-1]'
P='mod/textos_caverna_mod.txt'; t=open(P,encoding='utf-8').read()
def narr(lines):
    w=int(max(vis(l) for l in lines)*6.2)+14
    return '[STRT=%d,%d][MPOS=90,140][FLIM]'%(w,len(lines))+'\n'.join(lines)
T={
162:(['Dentro do baú: Sopa Gelada da Caverna!'],['Inside the chest: Frozen Cavern Soup!']),
163:(['[QUIN] provou na hora. “Língua congelou. Delícia!”','[QUIN] aprendeu Frost!'],['[QUIN] tasted it at once. “Tongue froze. Delicious!”','[QUIN] learned Frost!']),
164:(['No fundo do baú, folhas presas no gelo.','Uma página de caderno, com letra elegante'+E3],['At the bottom of the chest, pages stuck in ice.','A notebook page, in elegant handwriting'+E3]),
169:(['“Terra guardava um mecanismo curioso:','uma âncora que prende a alma ao corpo,','mesmo quando o corpo quer se apagar.”'],['“Terra kept a curious mechanism:','an anchor that binds the soul to the body,','even when the body wants to fade.”']),
174:(['“Garland jamais me deixaria tocá-la.','Então eu a levei. E a quebrei em cinco,','para que ninguém a usasse contra mim.”'],['“Garland would never let me touch it.','So I took it. And broke it into five,','so no one could use it against me.”']),
175:(['“Gelo, chuva, areia, montanha e raiz.','Se um dia eu precisar de mais tempo,','saberei onde procurar.”   K.'],['“Ice, rain, sand, mountain and root.','If someday I need more time,','I will know where to look.”   K.']),
}
for u,(pt,en) in T.items():
    t=put(t,u,'us',narr(pt)); t=put(t,u,'en',narr(en))
open(P,'w',encoding='utf-8').write(t)

def patch(fn,bit,item,new_block):
    s=open(fn,encoding='utf-8').read()
    if 'O Fio da Nevoa: bau' in s and f'GenBool_{bit} = 1\n' in s and 'O Fio da Nevoa: bau' in s[s.index(f'set VARL_GenBool_{bit} = 1'):s.index(f'set VARL_GenBool_{bit} = 1')+800]:
        print('ja aplicado',fn); return
    i=s.index(f'set VARL_GenBool_{bit} = 1\n                        SetTextVariable')
    old=f'''                        if ( 1 ) {{
                            AddItem( {item}, 1 )
                            WindowSync( 7, 0, 54 ) // "  Received Item!  "
'''
    j=s.index(old,i); assert j-i<200
    new=f'''                        if ( 1 ) {{
                            if ( General_ScenarioCounter >= 12000 ) {{ // O Fio da Nevoa: bau novo
{new_block}                            }} else {{
                                AddItem( {item}, 1 )
                                WindowSync( 7, 0, 54 ) // "  Received Item!  "
                            }}
'''
    s=s[:j]+new+s[j+len(old):]
    open(fn,'w',encoding='utf-8').write(s)
I='                                '
comida=f'''{I}WindowSync( 0, 16, 162 ) // Sopa Gelada da Caverna
{I}LearnAbility( 5, 97 ) // Quina aprende Frost
{I}WindowSync( 0, 16, 163 ) // Quina provou e aprendeu Frost
'''
pagina=f'''{I}WindowSync( 0, 16, 164 ) // pagina do Kuja presa no gelo
{I}WindowSync( 0, 16, 169 ) // A Ancora 1
{I}WindowSync( 0, 16, 174 ) // A Ancora 2
{I}WindowSync( 0, 16, 175 ) // A Ancora 3
{I}set VARL_GenBool_12832 = 1 // livro do Kuja no 1 lido (bits 12832+ = livros)
'''
patch('mod/field_302_mod.txt',7269,238,comida)
patch('mod/field_303_mod.txt',7268,236,pagina)
print('ok')
