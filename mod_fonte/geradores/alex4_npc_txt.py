# O Fio da Nevoa: NPCs de Alexandria (bloco 946, cidade em reconstrucao) um ano depois do fim do jogo
import re,sys;sys.path.insert(0,'.')
from txtlib import vis,put
E3='[SPED=2]...[SPED=-1]'
P='mod/textos_alex4_mod.txt'; blk=open(P,encoding='utf-8').read()
def orig(u,lang):
    return re.search(r'#HW universal %d\n(?:.*?\n\n)*?#HW language %s\n(.*?)\n\n'%(u,lang),blk,re.S).group(1)
def make(u,lang,name,lines):
    o=orig(u,lang)
    tags=re.match(r'((?:\[[A-Z]{4}=?[^\]]*\])*)',o).group(1); tags=re.sub(r'\[STRT=\d+,\d+\]','',tags)
    if name:
        body=['“'+lines[0]]+[' '+l for l in lines[1:]]; body[-1]+='”'; body=[name]+body
    else: body=lines
    w=int(max(vis(l) for l in body)*6.2)+10
    return '[STRT=%d,%d]'%(w,len(body))+tags+'\n'.join(body)
D={ # id: (nome_pt, nome_en, pt, en, checagem do texto original)
123:('Imigrante de Lindblum','Immigrant From Lindblum',['Faz um ano que me mudei para cá.','Ainda tem andaime em todo canto,','mas já parece a minha casa.'],['It’s been a year since I moved here.','There’s still scaffolding everywhere,','but it already feels like home.'],'Such bad luck'),
135:(None,None,['O chuveiro lá de casa voltou!','Levou um ano, mas voltou!'],['Our shower works again!','Took a year, but it’s back!'],'Our shower'),
136:(None,None,['Me espera!'],['Wait for me!'],'Wait for me'),
132:('Senhora','Old Woman',['Terminei o vestido da Ilia a tempo','da coroação da rainha.','Ficou uma beleza.'],['I finished Ilia’s dress just in time','for the queen’s coronation.','It turned out lovely.'],'I was almost finished'),
129:('Senhor','Old Man',['Na coroação, a rainha passou bem aqui','e acenou para a gente.','Chorei feito criança.'],['At the coronation, the queen passed right here','and waved at us.','I cried like a child.'],'Maybe Grandma'),
126:('Ilia','Ilia',['Eu usei meu vestido novo na festa','da wainha! Todo mundo dançou!'],['I wowe my new dwess at the','queen’s pawty! Evewyone danced!'],'Who cares'),
143:('Ovenmeister','Ovenmeister',['Faz um ano que eu prego tábua','com a minha frigideira!'],['I’ve been hammering nails with my','frying pan for a whole year!'],'I can hammer'),
145:('Ovenmeister','Ovenmeister',['E agora os guardas do Duque','querem obra até de noite.'],['And now the Duke’s guards','want us working through the night.'],'But the city'),
148:('Ovenmeister','Ovenmeister',['Hmm, nisso ele tem razão!'],['Hmm, he has a point!'],'Hmm, he has'),
137:('Nikolai','Nikolai',['Adiamos a lua de mel por um ano.','Agora a cidade está bonita de novo!'],['We put our honeymoon off for a year.','Now the city’s beautiful again!'],'I can’t believe'),
140:('Michelle','Michelle',['E ele ainda não decidiu','para onde a gente vai.'],['And he still hasn’t decided','where we’re going.'],'He always has'),
167:('Guia','Tour Guide',['Atenção, pessoal! Reunião do comitê','da reconstrução! O Duque Varmont','mandou ordens novas!'],['Everybody gather ’round! Reconstruction','committee meeting! Duke Varmont','has sent new orders!'],'Everybody gather'),
168:('Guia','Tour Guide',['O Duque quer muralhas e soldados.','A rainha quer casas e escolas.'],['The Duke wants walls and soldiers.','The queen wants homes and schools.'],'We will decide'),
169:('Guia','Tour Guide',['Vamos votar o que levar ao conselho!'],['Let’s vote on what to bring to the council!'],'A majority vote'),
176:('Guia','Tour Guide',['Puxa'+E3+' ninguém concorda com nada.'],['Boy'+E3+' nobody agrees on anything.'],'Boy'),
177:('Guia','Tour Guide',['Votamos amanhã! De novo!'],['We vote tomorrow! Again!'],'Let us take'),
157:('Mãe do Tom','Tom’s Mother',['A rainha Garnet foi coroada de novo,','mas quase não sai do castelo.','Dizem que o conselho não deixa.'],['Queen Garnet was crowned again,','but she hardly ever leaves the castle.','They say the council won’t let her.'],'I wonder if Princess'),
154:('Homem','Man',['Trabalho não falta. Agora tem até','soldado novo vigiando a obra.'],['There’s no shortage of work. Now there are','even new soldiers watching over the site.'],'I don’t mind'),
160:('Lojista','Shopkeeper',['A loja está cheia de novo.','Os mercadores de Lindblum voltaram.'],['The shop is full again.','The Lindblum merchants are back.'],'I stocked up'),
163:('Menino','Boy',['Jogo cartas todo dia. Quero ganhar','o torneio que a rainha prometeu!'],['I play cards every day. I want to win','the tournament the queen promised!'],'Card games are hard'),
164:('Menina','Girl',['Achei esta carta numa obra.','Pode ficar com ela!'],['I found this card at a building site.','You can have it!'],'I found a card'),
165:('Menina','Girl',['Jogo de cartas é tão','divertido assim?'],['Are card games really','that fun to play?'],'Are card games'),
151:('Ryan','Ryan',['Entrei para os Cavaleiros de Plutão!','Mas agora quem manda nos guardas','é o Duque Varmont'+E3],['I joined the Knights of Pluto!','But now the one giving the guards','orders is Duke Varmont'+E3],'I’d endure'),
166:('Soldado de Alexandria','Alexandrian Soldier',['Reconstruímos quase tudo juntos.','Só falta a espada do castelo.'],['We rebuilt almost everything together.','Only the castle’s sword is missing.'],'I know that we'),
213:('Sintetista','Synthesist',['A espada do castelo era o símbolo','da cidade. O Duque quer erguer','uma nova, de aço e cristal.'],['The castle’s sword was the symbol','of this city. The Duke wants to raise','a new one, of steel and crystal.'],'Alexandria Castle’s'),
217:('Ashley','Ashley',['O Mini-Teatro voltou a lotar!','Só falta um ator principal'+E3],['The mini-theater is packed again!','We just need a leading man'+E3],'I’m sure the town'),
237:('Florista','Flower Girl',['O cavaleiro Weimar me traz flores','toda semana. Ainda não decidi.'],['Sir Weimar brings me flowers','every week. I haven’t decided yet.'],'He’s handsome'),
234:('Weimar, Cavaleiro de Plutão VII','Weimar, Pluto Knight VII',['Achar uma flor tão linda numa cidade','em obras'+E3+' Ah! Perdão, falei alto?'],['To find such a lovely flower in a city','under construction'+E3+' Oh! Did I say that out loud?'],'To have the chance'),
223:('Barqueiro','Boatman',['Um ano de obras e o canal','finalmente voltou a ter barcos.'],['A year of work, and the canal','finally has boats again.'],'The city was completely'),
224:('Barqueiro','Boatman',['Eu é que não saio mais daqui!'],['I’m never leaving again!'],'They must’ve known'),
227:('Barqueiro Aposentado','Retired Boatman',['A água ainda está shuja,','mas já vi uns peixinhos voltando.'],['The water’sh shtill dirty,','but I’ve sheen shome fishies coming back.'],'The water ish'),
228:('Barqueiro Aposentado','Retired Boatman',['Dar comida aos peixes é o','meu passhatempo favorito.'],['Feeding the fish ish my','favorite pashtime.'],'Feeding the fish'),
231:('Tom','Tom',['O Mittens fugiu de novo.','Alguém viu um gatinho por aí?'],['Mittens ran off again.','Has anyone seen a kitty around?'],'Can someone tell'),
220:('Senhora','Old Lady',['Faz um ano do ataque e eu ainda','acordo assustada. Mas a cidade','está ficando bonita.'],['It’s been a year since the attack and I still','wake up frightened. But the city','is getting beautiful.'],'I can’t sleep'),
205:('Hippolady','Hippolady',['O Hippaul cresceu tanto este ano!'],['Hippaul grew so much this year!'],'Hippaul is growing'),
199:('Mago Vermelho','Red Mage',['Mal posso esperar para ver esse menino','virar o dono da hospedaria!'],['I can’t wait to see that boy grow up','and become the master of this inn!'],'I can’t wait'),
}
bad=[]
for u,(npt,nen,pt,en,chk) in D.items():
    o=orig(u,'us')
    if chk not in o: bad.append((u,o[:80])); continue
    blk=put(blk,u,'us',make(u,'us',npt,pt)); blk=put(blk,u,'en',make(u,'en',nen,en))
open(P,'w',encoding='utf-8').write(blk)
print('ok',len(D)-len(bad),'falhas',bad)
