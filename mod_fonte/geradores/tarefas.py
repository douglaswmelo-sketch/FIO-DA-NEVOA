# O Fio da Nevoa: lista de tarefas da vila (3 recados). Bits salvos 12803-12811.
import re,sys;sys.path.insert(0,'.')
from txtlib import vis,put
P='mod/textos_vila_mod.txt'; blk=open(P,encoding='utf-8').read()
def orig(u,lang):
    return re.search(r'#HW universal %d\n(?:.*?\n\n)*?#HW language %s\n(.*?)\n\n'%(u,lang),blk,re.S).group(1)
def make(u,lang,name,lines):
    tags=re.match(r'((?:\[[A-Z]{4}=?[^\]]*\])*)',orig(u,lang)).group(1)
    tags=re.sub(r'\[STRT=\d+,\d+\]','',tags)
    allL=[name]+lines; w=int(max(vis(l) for l in allL)*6.2)+14
    return '[STRT=%d,%d]'%(w,len(allL))+tags+'\n'.join(allL)
N=lambda n:('Mago Negro Nº %d'%n,'Black Mage No. %d'%n)
T={
247:(56,['“Vivi, antes de ir, me ajuda?','O Nº 24 colheu flores lá no sol.','Traz algumas para o cemitério?”'],
        ['“Vivi, before you go, help me?','No. 24 picked flowers out in the sun.','Could you bring some to the cemetery?”']),
385:(24,['“Flores para o cemitério? Leve estas.','Tomaram sol a manhã inteira.”'],
        ['“Flowers for the cemetery? Take these.','They soaked up the sun all morning.”']),
386:(56,['“Ficaram lindas aqui.','Agora todos vão saber que você passou.”'],
        ['“They look lovely here.','Now everyone will know you came by.”']),
248:(288,['“Emprestei meu livro de estrelas ao Nº 123.','Pode buscar para mim antes de partir?”'],
         ['“I lent my star book to No. 123.','Could you fetch it before you leave?”']),
268:(123,['“O livro do Sr. 288? Está aqui.','Li inteiro ouvindo a caixa de música.”'],
         ['“Mr. 288’s book? Here it is.','I read it all while the music box played.”']),
249:(288,['“Obrigado, Vivi. Leve isto também.','Se travar, conte até dez. Sempre volta.”'],
         ['“Thank you, Vivi. Take this as well.','If you freeze, count to ten. It always comes back.”']),
251:(111,['“O chocobo está com fome e a ração acabou.','O Sr. 44 guarda verduras na casa dele.','Pede um pouco para ele?”'],
         ['“The chocobo is hungry and the feed ran out.','Mr. 44 keeps greens at his house.','Could you ask him for some?”']),
137:(44,['“Minhas verduras? '+'[SPED=2]...[SPED=-1]'+'Tá bom.','Eu ia comer, mas o chocobo precisa mais.”'],
        ['“My greens? '+'[SPED=2]...[SPED=-1]'+'Okay.','I was going to eat them, but he needs them more.”']),
253:(111,['“Olha como ele come! Obrigado, Vivi.','Leve isto. Para cair e levantar de novo.”'],
         ['“Look at him eat! Thank you, Vivi.','Take these. For falling down and getting up again.”']),
}
for u,(n,pt,en) in T.items():
    npt,nen=N(n)
    blk=put(blk,u,'us',make(u,'us',npt,pt)); blk=put(blk,u,'en',make(u,'en',nen,en))
open(P,'w',encoding='utf-8').write(blk)

def ws(t,c): return 'WindowSync( 0, 128, %d ) // %s'%(t,c)
def reward(item,qty,p):
    return (f"{p}RunSoundCode3( 53248, 108, 0, -128, 125 )\n{p}SetTextVariable( 0, {item} )\n"
            f"{p}AddItem( {item}, {qty} )\n{p}WindowSync( 7, 0, 56 ) // \"  Received Item!  \"\n")
def giver(a,b,c,req,thx,item,qty,tag,ind):
    p=' '*ind
    return (f"{p}// tarefa da vila: {tag} (quem pede)\n"
            f"{p}if ( VARL_GenBool_{a} == 0 ) {{\n{p}    {ws(req,'pedido')}\n{p}    set VARL_GenBool_{a} = 1\n{p}}} else {{\n"
            f"{p}    if ( VARL_GenBool_{c} == 0 ) {{\n"
            f"{p}        if ( VARL_GenBool_{b} == 1 ) {{\n{p}            {ws(thx,'agradece')}\n{p}            set VARL_GenBool_{c} = 1\n"
            + reward(item,qty,p+'            ') +
            f"{p}        }} else {{\n{p}            {ws(req,'lembra o pedido')}\n{p}        }}\n{p}    }}\n{p}}}\n")
def helper(a,b,txt,tag,ind):
    p=' '*ind
    return (f"{p}// tarefa da vila: {tag} (quem ajuda)\n"
            f"{p}if ( VARL_GenBool_{a} == 1 ) {{\n{p}    if ( VARL_GenBool_{b} == 0 ) {{\n"
            f"{p}        {ws(txt,'entrega')}\n{p}        set VARL_GenBool_{b} = 1\n{p}    }}\n{p}}}\n")
def patch(fn,anchor,add):
    s=open(fn,encoding='utf-8').read()
    key=add.split('\n')[0].strip()
    if key in s: print('ja aplicado',fn,key); return
    assert s.count(anchor)==1,(fn,anchor[:60],s.count(anchor))
    open(fn,'w',encoding='utf-8').write(s.replace(anchor,anchor+add))
A=lambda t:'128, %d ) //'%t
def line(fn,t):
    s=open(fn,encoding='utf-8').read()
    return [l+'\n' for l in s.split('\n') if 'WindowSync( 0, 128, %d )'%t in l][0]
F='mod/field_%d_mod.txt'
patch(F%1452,line(F%1452,481),giver(12803,12804,12805,247,386,237,2,'flores',8))
patch(F%1450,line(F%1450,470),helper(12803,12804,385,'flores',8))
patch(F%1452,line(F%1452,483),giver(12806,12807,12808,248,249,239,1,'livro de estrelas',12))
patch(F%1454,line(F%1454,480),helper(12806,12807,268,'livro de estrelas',12))
patch(F%1459,line(F%1459,467),giver(12809,12810,12811,251,253,240,2,'chocobo',8))
patch(F%1451,line(F%1451,477),helper(12809,12810,137,'chocobo',8))
