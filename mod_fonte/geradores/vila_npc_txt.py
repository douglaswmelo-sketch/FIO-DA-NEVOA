import sys,re;sys.path.insert(0,'.')
from txtlib import vis,put
E='[SPED=2]...[SPED=-1]'
P='mod/textos_vila_mod.txt'
blk=open(P,encoding='utf-8').read()
def orig(u,lang):
    m=re.search(r'#HW universal %d\n(?:.*?\n\n)*?#HW language %s\n(.*?)\n\n'%(u,lang),blk,re.S); return m.group(1)
def make(u,lang,name,lines,choices=None):
    o=orig(u,lang)
    tags=re.match(r'((?:\[[A-Z]{4}=?[^\]]*\])*)',o).group(1)
    tags=re.sub(r'\[STRT=\d+,\d+\]','',tags)
    body=[name]+lines
    alll=body+([c for c in choices] if choices else [])
    w=int(max(vis(l) for l in alll)*6.2)+14
    if choices: w+=18
    t='[STRT=%d,%d]'%(w,len(alll))+tags+'\n'.join(body)
    if choices:
        t+='\n[CHOO][MOVE=18,0]'+choices[0]+''.join('\n[MOVE=18,0]'+c for c in choices[1:])
    return t
D={ # u: (nome_pt, nome_en, linhas_pt, linhas_en, choices_pt, choices_en)
467:('Mago Negro Nº 111','Black Mage No. 111',['“O chocobo cresceu tanto'+E,' Já até me reconhece.”'],['“The chocobo grew so much'+E,' He even knows me now.”']),
468:('Mago Negro Nº 33','Black Mage No. 33',['“Vai viajar, Vivi? Traz uma pena','bonita pra ele, tá?”'],['“Going on a trip, Vivi? Bring him','a pretty feather, okay?”']),
469:('Mago Negro Nº 24','Black Mage No. 24',['“Faz um ano que o Zidane sumiu, né?','Você ainda olha pro céu esperando.”'],['“It’s been a year since Zidane vanished,','huh? You still look at the sky, waiting.”']),
470:('Mago Negro Nº 24','Black Mage No. 24',['“Eu também olho. O sol parece mais','quente quando a gente espera alguém.”'],['“I look too. The sun feels warmer','when you’re waiting for someone.”']),
471:('Mago Negro Nº 239','Black Mage No. 239',['“Bem-vindo'+E+' Vai precisar de algo','para a viagem?”'],['“Welcome'+E+' Need anything','for your journey?”']),
472:('Mago Negro Nº 78','Black Mage No. 78',['“Dizem que a rainha Garnet foi coroada de','novo, agora com festa de verdade.','Pena que o Zidane não estava lá.”'],['“They say Queen Garnet was crowned again,','with a real celebration this time.','Too bad Zidane wasn’t there.”']),
473:('Mago Negro Nº 55','Black Mage No. 55',['“Alexandria está sendo reconstruída.','Quando ficar pronta, será que ainda','vão precisar de armas?”'],['“Alexandria is being rebuilt.','When it’s done, will they still','need weapons?”']),
474:('Mago Negro Nº 192','Black Mage No. 192',['“'+E+'Bem-vindo. Posso combinar','coisas para você levar.”'],['“'+E+'Welcome. I can combine','things for you to take along.”']),
476:('Mago Negro Nº 55','Black Mage No. 55',['“O chocobo come mais que o Sr. 44.','Será que é normal?”'],['“The chocobo eats more than Mr. 44.','Is that normal?”']),
477:('Mago Negro Nº 44','Black Mage No. 44',['“Engordei de novo'+E,' O Sr. 288 diz que é porque estou feliz.”'],['“I gained weight again'+E,' Mr. 288 says it’s because I’m happy.”']),
480:('Mago Negro Nº 123','Black Mage No. 123',['“Escuto a caixa de música todo dia.','Se um dia eu parar, quero que seja','ouvindo essa melodia.”'],['“I listen to the music box every day.','If I ever stop, I want it to be','while hearing this melody.”']),
481:('Mago Negro Nº 56','Black Mage No. 56',['“Coloquei flores novas no cemitério.','Você volta para contar histórias,','não volta?”'],['“I put new flowers in the cemetery.','You’ll come back to tell us stories,','won’t you?”']),
482:('Mago Negro Nº 288','Black Mage No. 288',['“Ouvi dizer que você vai viajar.','Sozinho, Vivi?”'],['“I hear you’re going on a journey.','Alone, Vivi?”']),
483:('Mago Negro Nº 288','Black Mage No. 288',['“Então lembre: aqui sempre vai','ter lugar para você. Volte inteiro.”'],['“Then remember: there will always be','a place for you here. Come back safe.”']),
475:('Mago Negro Nº 163','Black Mage No. 163',['“'+E+'Bem-vindo. Leve poções, Vivi.','Muitas.”'],['“'+E+'Welcome. Take potions, Vivi.','Lots of them.”'],['Comprar/Vender','O de sempre','Nada'],['Buy/Sell','Give me the usual','Cancel']),
479:('Mago Negro Nº 234','Black Mage No. 234',['“Vai descansar antes de partir?”'],['“Will you rest before you leave?”'],['Sim','Não'],['Yes','No']),
}
for u,v in D.items():
    npt,nen,lpt,len_=v[:4]; cpt=v[4] if len(v)>4 else None; cen=v[5] if len(v)>5 else None
    blk=put(blk,u,'us',make(u,'us',npt,lpt,cpt))
    blk=put(blk,u,'en',make(u,'en',nen,len_,cen))
open(P,'w',encoding='utf-8').write(blk)
i=blk.index('#HW universal 475\n');print(blk[i:i+400])
