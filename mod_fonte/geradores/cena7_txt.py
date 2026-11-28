import sys;sys.path.insert(0,'.');from txtlib import *
L='UPLF';R='UPRF'
pt={515:(R,'[EIKO]',['[VIVI]?! O que você está fazendo em Lindblum?','E por que trouxe a [QUIN]?']),
516:(L,'[QUIN]',['Eu me trouxe sozinha.']),
517:(R,'[EIKO]',['Esquece. Escuta, eu ando tendo uns sonhos','estranhos com a Árvore de Iifa.']),
518:(R,'[EIKO]',['Umas vozes me chamando.','O Cid acha que é cansaço.']),
519:(R,'[EIKO]',['Esse cristal'+E+' eu escuto ele.','Ele está apontando pra algum lugar.']),
520:(R,'[EIKO]',['Frio. Muito frio.','Fica ao norte daqui.']),
521:(L,'[VIVI]',['A Caverna de Gelo'+E]),
522:(R,'[EIKO]',['Ótimo! Quando a gente sai?']),
523:(L,'[VIVI]',['[EIKO], você não precisa'+E]),
524:(R,'[EIKO]',['Já decidi. Sou uma invocadora,','a árvore está me chamando,','e você está com uma cara péssima.']),
525:(L,'Cid',['Se vão mesmo fazer isso, pelo menos vão de nave.','E voltem inteiros!']),
526:narr('Continua'+E)}
en={515:(R,'[EIKO]',['[VIVI]?! What are you doing in Lindblum?','And why did you bring [QUIN]?']),
516:(L,'[QUIN]',['I bring myself.']),
517:(R,'[EIKO]',['Never mind. Listen, I keep having weird','dreams about the Iifa Tree.']),
518:(R,'[EIKO]',['Voices calling me.','Cid thinks I\'m just tired.']),
519:(R,'[EIKO]',['That crystal'+E+' I can hear it.','It\'s pointing somewhere.']),
520:(R,'[EIKO]',['Cold. Really cold.','Somewhere north of here.']),
521:(L,'[VIVI]',['The Ice Cavern'+E]),
522:(R,'[EIKO]',['Great! When do we leave?']),
523:(L,'[VIVI]',['[EIKO], you don\'t have to'+E]),
524:(R,'[EIKO]',['I already decided. I\'m a summoner,','the tree is calling me,','and you look terrible.']),
525:(L,'Cid',['If you\'re really doing this, at least take an airship.','And come back in one piece!']),
526:narr('To be continued'+E)}
open('mod/textos_lindblum_mod.txt','w',encoding='utf-8').write(apply(getblock(943),pt,en))
