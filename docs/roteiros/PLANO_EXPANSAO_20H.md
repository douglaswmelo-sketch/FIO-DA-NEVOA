# O Fio da Névoa: plano da expansão (meta de ~20 horas)

Versão de 21/10/2026, a partir das decisões do Douglas:
- Vivi sai sozinho da vila e viaja de verdade, com ele mesmo andando pelo mapa-múndi.
- Recrutamento dos personagens com motivo e com jogo no meio, nada de "corte e pronto".
- Dagger fora do grupo por causa dos compromissos do reino.
- Glin restaurando a Floresta Petrificada, side quests, mini-jogos, mapas e modelos novos.

---

## 1. Decisões de história

### Por que a Dagger não vem
A rainha está presa à agenda do reino: o conselho de reconstrução, liderado pelo Duque Varmont, marca
audiências todos os dias e não a deixa sair "enquanto a cidade ainda corre perigo". Ela quer ajudar, mas
não pode. Isso já aparece na Cena 4b e vira ponto da trama: no Ato 2 o conselho é o instrumento do golpe.
A Dagger ajuda de longe: manda cartas pela Mognet, libera passagem nas naves, e manda o Steiner ficar de olho.

### Por que o Vivi precisa da Quina
- A Quina virou cozinheira do castelo. Numa entrega de ingredientes de Qu's Marsh veio uma "pedra que
  deixa a comida brilhando". Ela cozinha com a pedra há semanas.
- A pedra é uma lasca de fragmento da Âncora. O cristal da Mikoto reage a ela.
- Os Qu sentem magia pelo paladar. A Quina consegue "provar" a energia dos fragmentos e dizer para que lado
  eles estão. Ela vira o radar do grupo até a Eiko entrar (e continua útil depois, nas side quests).
- O Duque Varmont também quer a pedra. Isso gera a primeira tensão com ele e explica a Cena 5.

### Como o Vivi chega a Alexandria
1. Sai da vila pela floresta, sozinho, e anda no mapa-múndi do Continente Exterior até Conde Petie.
2. Em Conde Petie, os anões mandam pedra para a reconstrução de Alexandria numa nave de carga de Lindblum.
   O Vivi precisa ajudar os anões para ganhar a passagem (mini side quest local).
3. A nave pousa no porto de Alexandria. O Vivi anda pela cidade em reconstrução até o castelo.

---

## 2. Estrutura e duração estimada

### Ato 1: O Relógio Parado (~6 h)
| Parte | Conteúdo | Tempo |
|---|---|---|
| 1.1 Vila dos Magos Negros | Cenas de abertura, vila livre, despedidas, lista de tarefas, loja e hospedaria, Tiro ao Alvo Flamejante | 1 h |
| 1.2 Viagem solo | Floresta da vila, mapa-múndi com o Vivi, batalhas pensadas para um mago sozinho | 45 min |
| 1.3 Conde Petie | Anões, "Rally-ho!", ajudar a carregar a nave, embarque | 45 min |
| 1.4 Alexandria | Porto, cidade em reconstrução, Ruby e o Mini-Teatro, guardas novos do Duque, cozinha, Quina e a pedra brilhante, Dagger ocupada, conselho, Quina entra | 1 h 30 |
| 1.5 Lindblum | Nave, Eiko, Cid | 45 min |
| 1.6 Caverna de Gelo | Masmorra, Cavaleiro Sem Rosto (chefe próprio), Glin, a escolha | 1 h 15 |

### Ato 2: Os Fragmentos do Continente (~8 h)
Burmecia, Cleyra, Conde Petie, Iifa e a volta do Zidane, como no roteiro, com o Glin aprendendo o mundo.
Arco paralelo grande: **A Floresta Que Dorme** (Glin restaurando a Floresta Petrificada, ~2 h).
Side quests do documento EXPANSAO (Treno, cemitério, cozinha, cartas da Mikoto, ecos do Kuja).

### Ato 3: Aquilo que Começou em Dali (~6 h)
Infiltração em Alexandria, fábrica de Dali, Varmont, a escolha do Vivi, epílogo, conteúdo pós-final.

---

## 3. Parte 1.1 em detalhe: a vila antes de partir

Depois da cena da Mikoto, o jogador ganha controle do Vivi na vila. A saída para a floresta só libera depois
de falar com a Mikoto uma segunda vez ("Está pronto?"), assim o jogador pode explorar à vontade.

### Despedidas
Cada mago negro da vila ganha fala nova de despedida. Alguns dão itens:
- Mago da hospedaria: "Lanche da Viagem" (item de cura único).
- Mago da loja: 3 Poções.
- Mago nº 288: Éter e um conselho ("Se travar, conte até dez. Sempre volta.").
- As crianças: um desenho do Vivi (item-chave decorativo, aparece de novo no epílogo).

### Lista de tarefas (opcional, com recompensa)
| Tarefa | Onde | Recompensa |
|---|---|---|
| Buscar o lanche na hospedaria | Hospedaria | Lanche da Viagem |
| Alimentar o chocobo | Estábulo do chocobo | Pena de Fênix |
| Devolver o livro de estrelas ao 288 | Casa do 288 | Éter |
| Regar as flores do cemitério | Cemitério | Laço de Estrela (acessório) |
| Ganhar 100 pontos no Tiro ao Alvo | Clareira | Bastão das Fagulhas |

### Loja e hospedaria
Loja de itens e de armas da vila funcionando com a lista do Disco 2, hospedaria para descansar e salvar
(o Moogle da vila também).

### Mini-jogo: Tiro ao Alvo Flamejante
- Lanternas apagadas aparecem em 3 a 5 posições da clareira (onde foi a aula de estrelas).
- Uma lanterna "pisca" por vez. O jogador aperta a direção dela e o botão de ação dentro do tempo.
- Acerto: efeito de Fogo do Vivi e a lanterna acende. Erro: a lanterna some e ele perde a combo.
- A janela de tempo fica menor a cada rodada. 60 segundos por partida.
- Pontos: 10 por acerto, bônus de combo. Prêmios em 50, 100 e 150 pontos.
- Técnico: feito com script de campo (lanternas são objetos, o fogo é um efeito visual do jogo),
  contador de tempo e de pontos em variáveis. Viável no Hades Workshop.

---

## 4. Trilhas técnicas (o que precisa ser criado)

### 4.1 Vivi andando no mapa-múndi
- No mapa-múndi o jogo só tem bonecos do Zidane e da Dagger. Quando o Zidane não está no grupo, o jogo já
  usa o "modo Dagger".
- Plano: usar o modo Dagger e redirecionar o modelo e as animações de mapa-múndi da Dagger para o Vivi
  (o Memoria permite isso pelo DictionaryPatch, como o Playable Character Pack faz com o Zidane).
  A Dagger nunca anda no mapa na nossa história, então não quebra nada.
- Risco: escala e animações. Primeiro faço um teste só com isso antes de construir a viagem.

### 4.2 Equilíbrio
- Hoje o Vivi começa no nível 30. Para durar 20 horas, o ideal é começar mais baixo (sugestão: nível 12)
  e subir até ~60 no fim, com inimigos ajustados por trecho.

### 4.3 Modelos
| Modelo | Situação |
|---|---|
| Glin (campo) | Feito (textura nova sobre o modelo do Vivi) |
| Glin (batalha) | Falta: recolorir o modelo de batalha do Vivi |
| Vivi no mapa-múndi | Falta: teste da seção 4.1 |
| Duque Varmont | Hoje usa um nobre do jogo. Ideal: textura nova |
| Cavaleiro Sem Rosto | Hoje usa a Valsa Negra 1. Ideal: textura escura de armadura |
| O Irmão | Falta |
| Lanternas do tiro ao alvo | Reaproveitar objetos do jogo |

### 4.4 Mapas novos
O FFIX usa cenários pintados com um "chão invisível" (walkmesh) e câmera fixa. O Hades permite trocar o
desenho do fundo e importar o chão. O caminho mais seguro: pegar um mapa existente com o formato
certo e repintar o fundo (as artes que você gera no ChatGPT entram aqui). Candidatos:
- Cais de carga de Conde Petie.
- Porão da nave de carga.
- Clareira da Floresta Petrificada restaurada.

### 4.5 Batalhas próprias
Cavaleiro Sem Rosto, Escavador Corrompido, Guardião das Raízes, Coração de Pedra, Varmont (3 fases).

### 4.6 CGIs (para depois)
Ficam marcadas para criacao futura (lista completa no PROGRESSO.md, secao "CGIs PARA CRIACAO FUTURA").
Enquanto isso cada momento acontece como cena normal dentro do jogo, e o video entra depois sem mudar a historia.

---

## 5. Ordem de trabalho proposta
1. Aplicar a correção pendente da Caverna de Gelo (mapa 300).
2. Parte 1.1: vila livre, despedidas, tarefas, loja, hospedaria.
3. Mini-jogo Tiro ao Alvo Flamejante.
4. Teste técnico do Vivi no mapa-múndi.
5. Parte 1.2 e 1.3: viagem e Conde Petie.
6. Parte 1.4: Alexandria refeita com o motivo da Quina.
7. Reequilíbrio do Ato 1 (nível inicial e inimigos).
8. Chefe próprio da Caverna de Gelo e modelo de batalha do Glin.
9. Ato 2.
