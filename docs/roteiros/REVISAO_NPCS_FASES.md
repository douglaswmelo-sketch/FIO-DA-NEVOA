# Vozes da campanha por fase

Os diálogos de revisita leem o progresso da história. Glin lembra quem foi curado. A sentinela muda o jeito de enviar mensageiros depois do ataque. A água de Conde Petie já chegou à feira quando o grupo volta de Iifa. Um cuidador aparece no caminho do mirante de Cleyra. Depois da libertação, Vila, nave e aliados falam dos alunos como pessoas a acolher.

O texto fica em português na variante usada pelo mod e em inglês nas outras variantes. Os pontos de ação aparecem em amarelo, com retorno à cor normal no fim da pista.

## Percurso desde o jogo novo

| Trecho conferido | Quem fala e em que momento | Revisão entregue |
| --- | --- | --- |
| Abertura na Vila dos Magos Negros | A aula, o cemitério e o cristal já dão ao Vivi um motivo para sair. O mago do chocobo o encontra quando está prestes a partir. | Corrige a despedida na entrada e acrescenta uma orientação sobre o cristal na circulação livre antes da viagem. |
| Travessia, Conde Petie e porão | O sacerdote indica o último carro, os guardas barram a passagem e o carregador reage à carga na chegada. | Auditados como eventos de passagem, com as falas vinculadas à fase da travessia. |
| Cais de Alexandria, praça e beco | O vidraceiro explica a luz de lado e entrega o Vidro de Contraluz uma vez. Lojista, artesão e Stiltzkin têm os atendimentos da etapa. | O vidraceiro fala da técnica na primeira volta, das ordens seladas na investigação, da vigilância após o ataque, do registro revelado e dos lampiões para os alunos livres. |
| Quartos, cozinha e conselho do Ato 1 | Quina explica a amostra de pedra. Garnet, Steiner e Varmont se posicionam na reconstrução. | Acompanhamento pela história encenada. O conselho e os quartos existem na rota como cenas com entrada e saída próprias. |
| Lindblum e Caverna de Gelo | Eiko identifica o sinal, Cid providencia transporte, Glin escolhe seu nome e aprende Cura. | A nova fala de Glin a bordo começa pela experiência da caverna. |
| Nave de Cid | Cid, Glin, Eiko e Quina ocupam a ponte. Quina assume o controle quando Vivi desaba. A ida normal a Dali separa Zidane do grupo. | Glin, Eiko e Quina ficam interativos. Suas falas cobrem a primeira viagem, o avanço em Burmecia e Cleyra, a Raiz, Iifa, o ataque, o primeiro aluno, o ar das cápsulas e a libertação final, conforme o que cada um viu. Cid muda a orientação enquanto a equipe volta a Dali para cada etapa. |
| Ruas de Burmecia | A sentinela e Freya encaminham à escada. Glin usa Cura em Narel e o escavador deixa a Chuva na rota. | Sentinela e Narel mudam a fala depois da cura, da parada do escavador, da obtenção da Chuva, do ataque à vila e da libertação. |
| Cleyra | A equipe passa pela vila a caminho do Cavaleiro. A Unidade Zero leva a areia. | Ativa um cuidador no caminho do mirante, no ponto usado por um ator nativo. Ele comenta as marcas da armadura antes da luta e passa a organizar o local de acordo com a fuga, o ataque à vila ou a libertação dos alunos. |
| Floresta Petrificada | A tratadora pede ajuda no rio, as mudas voltam a crescer e Ygg entrega a Raiz. | A tratadora reconhece o trabalho no rio depois de Ygg e reserva mudas para as crianças depois do resgate. Ygg reage ao despertar de Vivi, ao ataque e à libertação. |
| Conde Petie | O sacerdote aponta a nascente e o grupo fecha a passagem do barril contaminado. | A fala posterior passa de água limpa após Iifa a baldes para a vila e provisão para os que voltam de Dali. |
| Iifa | Quina chega com Vivi, Eiko lê o pulso e Zidane é encontrado nas raízes. | Eiko vira ponto de diálogo na área das raízes. Ela distingue a busca, o despertar, a vila atacada e o fim do resgate. Quando começa a investigação em Alexandria, Eiko passa a ser o contato do grupo nas raízes. |
| Investigação de Garnet e ataque à Vila | O conferente confirma as ordens, Beatrix salva a cópia e o mensageiro conduz ao alerta. Mikoto orienta o retorno a Dali. | Os alunos falam de modo diferente antes e depois da bancada. A ausência na clareira acompanha o ataque. Em revisitas, Mikoto passa de indicar Dali a reconhecer o primeiro aluno, o restabelecimento do ar e o retorno das crianças. |
| Moinho, oficina e cápsulas de Dali | A descida é investigativa. Eiko e Carbuncle revelam a ventilação. O primeiro aluno indica o núcleo. | Acompanhados através dos estados da oficina, da válvula, do duelista e da circulação de ar. As conversas a bordo e na vila passam a reconhecer cada avanço. |
| Duelo, memória e Coração da Âncora | Vivi conversa com a Unidade Zero, o controle devolve ar e o confronto com Varmont permite chegar às cápsulas. | Os ganchos autorais da etapa do Coração alimentam as revisitas. O novo estado de alunos livres é a condição mais avançada nas falas do complemento. |

## Integração e prova

`npcs_fases.py` acrescenta 65 entradas de diálogo e menus em oito bancos. Parte de 11 exports de campo cujo binário anterior coincidiu, nas sete variantes, com a camada ativa correspondente. O Hades compilou os 11 campos e os oito bancos juntos. A malha de Cleyra na Steam e no Moguri coloca o cuidador entre as entradas da vila e do mirante em faces conectadas.

Na primeira viagem, ouça o mago do chocobo e volte a falar com o vidraceiro depois de receber o vidro. Na primeira passagem de Cid, procure Glin, Eiko e Quina na ponte. Volte então a pelo menos um lugar após cada avanço importante. Depois de Ygg, a Floresta e Conde Petie devem reconhecer os resultados. Depois de Iifa, a sentinela ainda lembra Narel. Depois do ataque, a vila está sem alunos e a nave fala do moinho. Com a ventilação restabelecida ou os alunos livres, compare as falas da nave, da vila e de um aliado de outra região. O percurso contínuo e o encaixe das janelas de texto ainda dependem de teste em jogo.
