# O Fio da Nevoa: Alexandria refeita com o motivo da Quina (pedra brilhante = lasca da Ancora)
import sys;sys.path.insert(0,'.')
from txtlib import vis,put
E3='[SPED=2]...[SPED=-1]'
P='mod/textos_castelo_mod.txt'; t=open(P,encoding='utf-8').read()
L='UPLF';R='UPRF'
def b(tail,name,lines):
    body=['“'+lines[0]]+[' '+l for l in lines[1:]]; body[-1]+='”'
    w=int(max(vis(x) for x in [name]+body)*6.2)+10
    return '[STRT=%d,%d][TAIL=%s]%s\n%s'%(w,len(body)+1,tail,name,'\n'.join(body))
Q,V,G,D,DE='[QUIN]','[VIVI]','Garnet','Duque Varmont','Duke Varmont'
T={
121:((L,Q,['[VIVI]! Você chegou bem na hora!','Prova isto. Ensopado de sapo','com tempero novo.']),
     (L,Q,['[VIVI]! You came just in time!','Taste this. Frog stew','with a new seasoning.'])),
122:((R,V,['Oi, [QUIN]'+E3,'Por que a panela está brilhando?']),
     (R,V,['Hi, [QUIN]'+E3,'Why is the pot glowing?'])),
123:((L,Q,['Pedra nova! Veio na entrega','do Pântano Qu. Eu ponho na panela','e a comida fica com gosto de estrela.']),
     (L,Q,['New stone! It came in the delivery','from Qu’s Marsh. I put it in the pot','and the food tastes like stars.'])),
124:((L,Q,['Língua de Qu sente magia, sabia?','Essa pedra tem gosto de muita magia.','Gosto de coisa muito antiga.']),
     (L,Q,['Qu tongue can taste magic, you know?','This stone tastes of so much magic.','It tastes very, very old.'])),
125:((R,V,['(O cristal da Mikoto esquentou','no meu bolso'+E3+')','[QUIN], posso ver essa pedra?']),
     (R,V,['(Mikoto’s crystal just got warm','in my pocket'+E3+')','[QUIN], can I see that stone?'])),
126:((L,Q,['Depois! A rainha quer ver você.','Pedra fica aqui. Ninguém mexe','na panela da [QUIN].']),
     (L,Q,['Later! The queen wants to see you.','Stone stays here. Nobody touches','[QUIN]’s pot.'])),
127:((L,G,['[VIVI]! Que bom ver você.','A vila está bem?']),
     (L,G,['[VIVI]! It’s so good to see you.','Is the village well?'])),
128:((R,V,['Está, sim. E você'+E3,'parece cansada.']),
     (R,V,['It is. And you'+E3,'you look tired.'])),
129:((L,G,['Estou. O conselho marca audiências','do nascer ao pôr do sol.','O Duque Varmont diz que a cidade','ainda corre perigo.']),
     (L,G,['I am. The council holds audiences','from sunrise to sunset.','Duke Varmont says the city','is still in danger.'])),
130:((L,G,['Eu queria viajar com vocês, como antes.','Mas uma rainha não pode sumir','enquanto o povo reconstrói as casas.']),
     (L,G,['I wish I could travel with you, like before.','But a queen can’t disappear','while her people rebuild their homes.'])),
131:((L,G,['Às vezes eu olho pela janela','e acho que vou ver ele','chegando pela ponte.']),
     (L,G,['Sometimes I look out the window','and think I’ll see him','coming across the bridge.'])),
133:((L,G,['Você veio aqui por algum','motivo especial, [VIVI]?']),
     (L,G,['Did you come here for some','special reason, [VIVI]?'])),
134:((R,V,['Não. Só queria ver você.','(Não posso contar. Ela já carrega','o reino inteiro nas costas.)']),
     (R,V,['No. I just wanted to see you.','(I can’t tell her. She already carries','the whole kingdom on her back.)'])),
142:((L,D,['Claro, Majestade. Modo de falar.','Aliás, soube que a cozinha recebeu','uma pedra curiosa do Pântano Qu.','Mandarei buscá-la para estudo.']),
     (L,DE,['Of course, Majesty. A figure of speech.','By the way, I hear the kitchen received','a curious stone from Qu’s Marsh.','I shall have it brought in for study.'])),
189:((L,D,['A primeira lasca está numa panela.','Logo teremos um exército que nunca para.']),
     (L,DE,['The first shard sits in a cooking pot.','Soon we will have an army that never stops.'])),
191:((L,Q,['[VIVI]! Soldados do Duque vieram','buscar minha pedra! Mas [QUIN]','escondeu antes. Olha.']),
     (L,Q,['[VIVI]! The Duke’s soldiers came','for my stone! But [QUIN]','hid it first. Look.'])),
192:((R,V,['O cristal está brilhando'+E3,'[QUIN], eu preciso te contar','uma coisa.']),
     (R,V,['The crystal is glowing'+E3,'[QUIN], I need to tell you','something.'])),
193:((L,Q,['Você trava às vezes. Eu vi na cozinha.',E3+'Então você está parando.','Igual os outros.']),
     (L,Q,['You freeze sometimes. I saw in the kitchen.',E3+'So you are stopping.','Like the others.'])),
194:((R,V,['Estou procurando um jeito de não parar.','A Mikoto acha que pedras como a sua','são pedaços de uma coisa chamada Âncora.']),
     (R,V,['I’m looking for a way not to stop.','Mikoto thinks stones like yours','are pieces of something called the Anchor.'])),
195:((L,Q,['Então eu vou junto. Língua de Qu','sente gosto de magia de longe.','Eu acho as outras pedras pra você.']),
     (L,Q,['Then I go with you. Qu tongue','tastes magic from far away.','I find the other stones for you.'])),
196:((R,V,['Mas é perigoso, [QUIN].','E a cozinha do castelo?']),
     (R,V,['But it’s dangerous, [QUIN].','And the castle kitchen?'])),
197:((L,Q,['O Duque quer a pedra. Pedra segura','é pedra que vai com a gente.','E o mundo tem muita comida','que você ainda não provou.']),
     (L,Q,['The Duke wants the stone. Safe stone','is stone that goes with us.','And the world has lots of food','you never tasted yet.'])),
198:((L,Q,['Então você não tem','permissão de parar. Fim.']),
     (L,Q,['So you don’t have','permission to stop. The end.'])),
}
for u,(pt,en) in T.items():
    t=put(t,u,'us',b(*pt)); t=put(t,u,'en',b(*en))
open(P,'w',encoding='utf-8').write(t)
print('ok',len(T))
