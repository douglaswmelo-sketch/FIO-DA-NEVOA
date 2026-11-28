# O Fio da Névoa: conteúdo novo (proposta de 21/10/2026)

Itens exclusivos, cartas e torneio, comidas da Quina, um eidolon novo e livros sobre o que o Kuja fez.
Tudo pensado para encaixar na história que já temos (Vivi travando, a Âncora em fragmentos, o Duque Varmont,
o Glin, a Mikoto e o cristal). Cada parte termina com a viabilidade técnica no Memoria / Hades Workshop.

---

## 1. Itens exclusivos

### 1.1 Armas
| Item | Quem usa | Efeito / habilidade ensinada | Onde consegue |
|---|---|---|---|
| Bastão das Fagulhas | Vivi | Ataque baixo, ensina **Fogo em Cadeia** (Fogo que salta para um 2º inimigo) | Tiro ao Alvo, 300 pontos |
| Cajado do Relógio | Vivi | Ensina **Pausa** (Stop em área pequena). Ironia: o mago que trava aprende a travar os outros | Fábrica de Dali (Ato 3) |
| Garfo do Banquete | Quina | Ensina **Provar** (mostra fraquezas e o que o inimigo deixa cair) | Cozinha de Alexandria, depois de entregar 5 comidas |
| Concha da Rainha | Quina | Ataque alto, chance de Comer funcionar com HP mais alto | Torneio de cartas, 1º lugar |
| Flauta das Raízes | Eiko | Ensina o eidolon novo (seção 4) | Floresta Petrificada restaurada |
| Galho Desperto | Glin | Primeira arma própria do Glin. Ensina **Cura Suave** e **Esna** | Caverna de Gelo, junto do Glin |
| Galho de Ygg | Glin | Ensina **Renascer** (Life em todos com 1 HP) | Arco "A Floresta Que Dorme" |

### 1.2 Armaduras e acessórios
| Item | Tipo | Efeito | Onde consegue |
|---|---|---|---|
| Chapéu Remendado | Chapéu (Vivi) | Defesa mágica boa, ensina **Determinação** (não trava em batalha: imune a Stop) | Presente do Nº 288 no Ato 2 |
| Avental da Quina | Armadura leve | +Espírito, ensina **Gourmet** (cura ao Comer) | Quina, depois do 10º prato |
| Laço de Estrela | Acessório | Ensina **Olhar as Estrelas** (Auto-Regen à noite no mapa-múndi) | Lista de tarefas da vila (já planejado) |
| Medalhão Sem Rosto | Acessório | Ensina **Anti-Névoa** (resiste a Confusão e Berserk) | Chefe Cavaleiro Sem Rosto |
| Lasca da Âncora | Item-chave | Conta quantos fragmentos foram achados; brilha quando um está perto | Cada fragmento |
| Desenho do Vivi | Item-chave | Lembrança das crianças da vila. Volta no epílogo | Vila, ao falar com as crianças |
| Caderno de Anotações | Item-chave | Guarda os escritos do Kuja (seção 5) | Primeiro livro achado |

### 1.3 Consumíveis
| Item | Efeito |
|---|---|
| Lanche da Viagem | Cura 1/2 do HP de todos fora de batalha (presente da hospedaria da vila) |
| Chá de Raiz | Remove Pedra, Lentidão e Stop |
| Gota de Névoa | Recupera MP de um personagem em 300; raro, cai do Cavaleiro Sem Rosto |

**Viabilidade:** o Memoria permite itens novos por planilhas (pasta `StreamingAssets/Data/Items`) e habilidades
novas por `Data/Battle`. O pacote Playable Character Pack, que já usamos de referência, faz exatamente isso.
Primeiro passo: um teste técnico com 1 item novo e 1 habilidade nova, para confirmar os números de ID livres.

---

## 2. Cartas novas e o torneio

### 2.1 Cartas novas (12)
| Carta | Tipo | Onde consegue |
|---|---|---|
| Vivi Travado | Magia | Vila, Tiro ao Alvo |
| Glin | Magia | Caverna de Gelo |
| Mikoto | Magia | Ato 2, cartas da Mikoto |
| Duque Varmont | Física | Ato 3, depois da batalha |
| Cavaleiro Sem Rosto | Física | Chefe da Caverna de Gelo |
| Lasca da Âncora | Flexível | Torneio, rodada final |
| Mago Negro Nº 288 | Magia | Nº 288, depois do recado do livro |
| Quina Chef | Física | Cozinha de Alexandria |
| Lanterna Flamejante | Magia | Tiro ao Alvo, recorde |
| Raiz de Ygg | Flexível | Floresta restaurada |
| Fábrica de Dali | Física | Ato 3 |
| Fio da Névoa | Assault (rara) | Prêmio final do torneio |

### 2.2 Torneio: Copa da Reconstrução
- Organizado em Alexandria pela própria Garnet, para trazer gente à cidade (e é uma das poucas coisas que ela consegue
  fazer fora do conselho). Ela aparece na arquibancada.
- 4 rodadas, oponentes com nome e baralho temático: o Mago Negro Nº 192 (só cartas de magia), a Ruby (cartas do teatro),
  um soldado do Duque (cartas físicas fortes) e, na final, o próprio Duque Varmont, que joga sujo (cartas que mudam
  de dono com mais facilidade).
- Volta em cada ato com prêmios melhores: Ato 1 (Concha da Rainha), Ato 2 (Lasca da Âncora em carta), Ato 3 (Fio da Névoa).
- Reaproveita a estrutura do torneio de cartas de Treno do jogo original (chaves, rodadas, prêmios).

**Viabilidade:** o jogo tem 100 tipos de carta fixos. Duas saídas, a confirmar no teste técnico:
(a) o Memoria aceitar cartas novas; (b) trocar nome, números e arte de cartas pouco usadas do original.
A arte das cartas é uma imagem pequena, dá para fazer com as artes que você já gera.

---

## 3. Culinária da Quina: aprender magias comendo

Hoje a Quina aprende magia azul comendo inimigos. Na expansão ganha um segundo caminho: **pratos especiais escondidos
em baús pelo mundo**. Ao abrir o baú, a Quina come na hora, comenta o gosto e aprende a magia.
Combina com a história: a língua de Qu sente magia, então comida rara tem magia rara.

| Prato | Onde (baú escondido) | Magia aprendida | Fala da Quina |
|---|---|---|---|
| Sopa Gelada da Caverna | Caverna de Gelo, atrás da cachoeira congelada | Frost | "Língua congelou. Delícia." |
| Pão de Raiz | Vila dos Magos Negros, atrás do cemitério | White Wind | "Gosto de floresta acordando." |
| Ensopado de Sapo Dourado | Pântano Qu | Frog Drop | "Sapo dourado tem gosto de sapo. Mais caro." |
| Cogumelo da Névoa | Floresta Petrificada | Night | "Fiquei com sono. Comida boa faz isso." |
| Picles de Cleyra | Cleyra, no moinho | Twister | "Barriga girou junto com o vento." |
| Torta de Abóbora de Treno | Treno, no porão do leilão | Pumpkin Head | "Abóbora brava. Gostei." |
| Doce de Lindblum | Lindblum, vagão do trem | Angel's Snack | "Doce que cura. Comida perfeita." |
| Carne Seca de Burmecia | Burmecia, sob a chuva | Aqua Breath | "Molhada. Mas boa." |
| Mostarda de Conde Petie | Conde Petie, cozinha dos anões | Mustard Bomb | "Arde. Rally-ho!" |
| Fruta da Árvore de Iifa | Iifa, numa raiz alta | Auto-Life | "Gosto de começar de novo." |
| Prato Sem Nome | Fábrica de Dali | Magic Hammer | "Não sei o que é. Comi mesmo assim." |
| Banquete da Âncora | Último fragmento | **Sabor Antigo** (magia nova: cura e dá Regen e Shell no grupo) | "Isto tem gosto de muito tempo." |

- Bônus: a cada 5 pratos a Cozinha de Alexandria dá um prêmio (Garfo do Banquete, Avental da Quina).
- Se a Quina não estiver no grupo, o prato vai para a mochila e ela come quando voltar.

**Viabilidade: alta.** O script dos mapas tem o comando `LearnAbility(personagem, habilidade)`, o mesmo que o jogo usa
para a Dagger recuperar os eidolons. Os baús escondidos usam o mesmo esquema dos baús comuns e um bit salvo da nossa faixa (12800+).
A magia nova "Sabor Antigo" depende do mesmo teste técnico de habilidades novas da seção 1.

---

## 4. Eidolon novo: Ygg, a Guardiã das Raízes

- **Quem:** um eidolon antigo da Árvore de Iifa, de antes da Névoa. Uma figura feita de raízes e luz verde.
- **Quem invoca:** a Eiko (é invocadora e já tem ligação com Iifa nos sonhos do Ato 1).
- **Como ganha:** no fim do arco "A Floresta Que Dorme", quando o Glin restaura a Floresta Petrificada, a raiz central
  acorda e entrega a Flauta das Raízes. Cena com a Eiko e o Glin juntos (ele cura, ela escuta a voz da floresta).
- **Efeito:** dano de terra em todos os inimigos + Regen no grupo. Versão curta (só o golpe) quando a animação for desligada.
- **Ligação com a história:** a Ygg sabe o que é a Âncora (foi "plantada" na raiz da árvore), e é ela que revela
  que o quinto fragmento, o de "raiz", está em Iifa.

**Viabilidade: média, é a parte mais difícil.** A habilidade nova é simples, a animação é o desafio.
Plano seguro: reaproveitar efeitos visuais de invocações existentes (por exemplo a de Madeen ou de Carbuncle)
com cores trocadas e trechos combinados. O Memoria aceita efeitos personalizados (pasta `SpecialEffects`, usada pelo
Playable Character Pack). Um modelo 3D novo do eidolon ficaria para uma segunda versão.

---

## 5. Livros e anotações: o que o Kuja fez

Páginas espalhadas pelos mapas (livros abertos, cartas, plantas de máquinas, anotações na parede). Ao ler, a página
vai para o **Caderno de Anotações**. Juntar todas destrava uma cena no epílogo e um item (Cajado do Relógio ou Chapéu Remendado).
São a nossa versão dos "buracos" que o FFIX deixou abertos, contados pelo próprio Kuja, por cientistas de Dali,
pelo Garland e por magos negros.

| # | Título | Onde | O que revela |
|---|---|---|---|
| 1 | "Encomenda nº 1 de Alexandria" | Fábrica de Dali | Como a Brahne pagou pelos primeiros magos negros e o que o Kuja pediu em troca |
| 2 | "Sobre a duração" | Fábrica de Dali | Por que os magos negros param: o Kuja deu a eles um tempo curto de propósito, para não ficarem livres |
| 3 | "O número 288" | Vila dos Magos Negros, casa do 288 | Como o 288 acordou antes dos outros, e o que isso tem de diferente |
| 4 | "A Âncora" | Caverna de Gelo | O Kuja descobriu em Terra um mecanismo que segura uma alma no corpo. Ele quebrou em cinco para ninguém usar contra ele |
| 5 | "Gelo, chuva, areia, montanha e raiz" | Cleyra | O mapa dos cinco esconderijos dos fragmentos (é a frase que o Duque Varmont repete) |
| 6 | "Carta para Garland, não enviada" | Iifa | O Kuja admitindo medo de morrer, antes de saber do próprio limite |
| 7 | "Relatório da cargueira" | Conde Petie / doca | Para onde iam os magos negros que saíam de Dali e quantos nunca voltaram |
| 8 | "O menino de olhos amarelos" | Treno | Anotação de um cientista sobre o Vivi: o protótipo que escapou da fábrica |
| 9 | "Névoa engarrafada" | Burmecia | Como a Névoa era usada como combustível e por que um pouco ainda existe guardada |
| 10 | "Sobre a Mikoto" | Bran Bal (Ato 2) | Por que a Mikoto ficou com o cristal e o que ele tem a ver com a Âncora |
| 11 | "O soldado sem rosto" | Alexandria, sala do Duque | O Duque achou um protótipo de Dali: um mago negro de armadura que nunca para |
| 12 | "Última página" | Fim do Ato 3 | Uma página deixada pelo Kuja antes de Iifa, sobre o Zidane, o que aconteceu com os dois na árvore e por que o Zidane sumiu |

- O tom: nada de explicar demais. Cada página tem 3 a 5 janelas de texto, curtas, no estilo das cartas do jogo.
- Algumas páginas só aparecem depois de certos acontecimentos (por exemplo, a 11 só depois de o Duque se revelar).

**Viabilidade: alta.** É só texto e objetos de mapa para ler (como as placas e livros do jogo original) e um bit salvo por página.
O desafio é achar textos livres em cada bloco de texto, como já fizemos na vila (reaproveitar falas que não aparecem mais).

---

## 6. Ordem sugerida
1. **Teste técnico** (1 sessão): 1 item novo, 1 habilidade nova e 1 carta nova pelo Memoria. Decide o caminho das seções 1, 2 e 4.
2. **Culinária da Quina** e **livros do Kuja**: são as partes mais seguras e já dá para espalhar pelo Ato 1 (Caverna de Gelo, vila).
3. **Itens exclusivos** junto de cada lugar novo da história.
4. **Torneio** quando Alexandria estiver completa.
5. **Eidolon Ygg** junto do arco da Floresta Petrificada (Ato 2).
