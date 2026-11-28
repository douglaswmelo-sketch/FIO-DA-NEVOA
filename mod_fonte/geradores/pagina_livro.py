# O Fio da Nevoa: pagina do Kuja na Caverna (303) vira um livro no chao + conversa do grupo
import sys;sys.path.insert(0,'.')
from txtlib import vis,put
P='mod/textos_caverna_mod.txt'; t=open(P,encoding='utf-8').read()
def fala(name,lines):
    allL=[name]+lines; w=int(max(vis(l) for l in allL)*6.2)+14
    return '[STRT=%d,%d][MPOS=90,130]%s\n%s'%(w,len(allL),name,'\n'.join(lines))
def narr(lines):
    w=int(max(vis(l) for l in lines)*6.2)+14
    return '[STRT=%d,%d][MPOS=90,140][FLIM]'%(w,len(lines))+'\n'.join(lines)
T={ # ids do Disco 1 (cena do nome da Garnet, 312), sem uso no Ato 1
164:('n',['Um livro aberto, preso no gelo.','Uma página arrancada, com letra elegante[SPED=2]...[SPED=-1]'],['An open book, stuck in the ice.','A torn page, in elegant handwriting[SPED=2]...[SPED=-1]']),
165:('[VIVI]',['Essa letra[SPED=2]...[SPED=-1] é do Kuja.','Ele sabia da Âncora antes de todo mundo.'],['This handwriting[SPED=2]...[SPED=-1] it’s Kuja’s.','He knew about the Anchor before anyone.']),
166:('[EIKO]',['Quebrou em cinco só pra ninguém usar?','Que egoísta!'],['He broke it in five so no one could use it?','How selfish!']),
167:('[QUIN]',['Gelo, chuva, areia, montanha, raiz.','Parece receita. Eu gosto de receita.'],['Ice, rain, sand, mountain, root.','Sounds like recipe. I like recipe.']),
168:('[VIVI]',['Gelo[SPED=2]...[SPED=-1] é aqui. O cristal da Mikoto','brilhou quando a gente entrou.'],['Ice[SPED=2]...[SPED=-1] that’s here. Mikoto’s crystal','glowed when we came in.']),
170:('[EIKO]',['Então um pedaço está nesta caverna,','e os outros quatro pelo mundo.'],['So one piece is in this cavern,','and the other four are out in the world.']),
172:('[VIVI]',['“Se eu precisar de mais tempo”[SPED=2]...[SPED=-1]','Ele também tinha medo de parar.'],['“If someday I need more time”[SPED=2]...[SPED=-1]','He was scared of stopping too.']),
173:('[QUIN]',['Vivi não é igual Kuja.','Vivi divide comida.'],['Vivi not like Kuja.','Vivi shares food.']),
176:('[EIKO]',['Guarda essa página, Vivi.','Aposto que ele deixou mais por aí.'],['Keep that page, Vivi.','I bet he left more of them around.']),
}
for u,(nm,pt,en) in T.items():
    if nm=='n': a,b=narr(pt),narr(en)
    else: a,b=fala(nm,pt),fala(nm,en)
    t=put(t,u,'us',a); t=put(t,u,'en',b)
open(P,'w',encoding='utf-8').write(t)

fn='mod/field_303_mod.txt'; s=open(fn,encoding='utf-8').read()
if 'O Fio da Nevoa: livro' in s: print('ja aplicado'); sys.exit()
i=s.index('Function ChestA_Init'); j=s.index('return',i)
init=s[i:j]
assert 'VARL_GenBool_7268' in init
init2=init.replace('    SetModel( 75, 0 ) // ChestA\n','''    if ( General_ScenarioCounter >= 12000 ) { // O Fio da Nevoa: livro no lugar do bau
        SetModel( 233, 93 ) // Book
    } else {
        SetModel( 75, 0 ) // ChestA
    }
''',1)
init2=init2.replace('''    if ( VARL_GenBool_7268 ) {
        SetStandAnimation( 7338 ) // Dummy Open
    } else {
        SetStandAnimation( 7339 ) // Dummy Close
    }
''','''    if ( General_ScenarioCounter >= 12000 ) {
        SetStandAnimation( 1892 ) // Dummy B
        SetWalkAnimation( 1892 )
        SetRunAnimation( 1892 )
        DisableShadow(  )
    } else {
        if ( VARL_GenBool_7268 ) {
            SetStandAnimation( 7338 ) // Dummy Open
        } else {
            SetStandAnimation( 7339 ) // Dummy Close
        }
    }
''',1)
assert init2.count('233')==1 and '1892' in init2
s=s[:i]+init2+s[j:]
k=s.index('Function ChestA_Range',i)
a=s.index('            SetAnimationFlags( 1, 0 )\n',k)
b=s.index('            RunScriptSync( 2, 250, 52 ) // Player Character',a)
assert 'VARL_GenBool_7268 = 1' in s[a:b]
body=s[a:b]
L='                '
novo=f'''            if ( General_ScenarioCounter >= 12000 ) {{ // O Fio da Nevoa: livro do Kuja no 1 + conversa
{L}set VARL_GenBool_7268 = 1
{L}RunSoundCode3( 53248, 108, 0, -128, 125 ) // Play Sound
{L}WindowSync( 0, 16, 164 ) // livro preso no gelo
{L}WindowSync( 0, 16, 169 ) // A Ancora 1
{L}WindowSync( 0, 16, 174 ) // A Ancora 2
{L}WindowSync( 0, 16, 175 ) // A Ancora 3
{L}WindowSync( 0, 16, 165 ) // Vivi: letra do Kuja
{L}WindowSync( 0, 16, 166 ) // Eiko: egoista
{L}WindowSync( 0, 16, 167 ) // Quina: receita
{L}WindowSync( 0, 16, 168 ) // Vivi: gelo e aqui
{L}WindowSync( 0, 16, 170 ) // Eiko: um pedaco aqui
{L}WindowSync( 0, 16, 172 ) // Vivi: medo de parar
{L}WindowSync( 0, 16, 173 ) // Quina: Vivi divide comida
{L}WindowSync( 0, 16, 176 ) // Eiko: guarda a pagina
{L}set VARL_GenBool_12832 = 1 // livro do Kuja no 1 lido (bits 12832+ = livros)
{L}SetObjectFlags( 14 ) // o livro some (pagina guardada)
{L}set VAR_LocUInt8_0 = 0
            }} else {{
'''+body+'            }\n'
s=s[:a]+novo+s[b:]
open(fn,'w',encoding='utf-8').write(s); print('ok')
