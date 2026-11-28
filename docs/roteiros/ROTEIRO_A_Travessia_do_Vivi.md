# A Travessia do Vivi

Vivi sai sozinho da Vila dos Magos Negros. Mikoto lhe entrega um cristal que reagiu a um carregamento do Pântano Qu recebido por Quina. A pista leva ao castelo de Alexandria. Mikoto marca a rota até Conde Petie, de onde partem as naves de carga.

## As três paradas

1. **A trilha.** Vivi trava ao sair da vila. Quando volta a se mover, percebe que ninguém passou. Segue sozinho a pé pelo mapa-múndi.
2. **A ponte de Conde Petie.** Vivi trava apoiado no parapeito. Quando a noite chega, um jovem anão e o sacerdote se aproximam. Vivi ajuda com a roda de um carro de pedra e descobre que o Duque lacrou a lista de passageiros da cargueira. Dois guardas chegam para conferir a carga e impedem Vivi de passar. Vivi tenta conversar e luta quando encurralado. Assim que a passagem abre, o jovem anão segura o carro e ajuda Vivi a entrar escondido. Vivi repara que sua mão está tremendo e ainda se mexe.
3. **O porão.** Vivi trava com a nave em movimento e volta a si quando os carregadores começam a descarregar. Um caixote escorrega. Ele se esquiva e foge para o cais em Alexandria. Dali, o jogador volta a controlar Vivi e pode seguir para a cozinha do castelo.

O embarque e o porão são cenas fixas. O caixote fica fora de quadro e é sugerido pelo som, pela câmera e pela reação de Vivi.

## Montagem

| Trecho | Campo e condição | Textos |
|---|---|---|
| Pista de Mikoto | Conversa já existente na Vila dos Magos | Bloco 37, IDs 367 e 368 |
| Trilha e mapa-múndi | Campo 1450, cenário 12010, mapa-múndi 9000 | Textos existentes |
| Ponte e guardas | Campo 1500, cenário 12010. Batalha 271, grupo 0. | Bloco 32, IDs 396 a 413 |
| Porão | Campo 504, cenário 12010, entrada 510 | Bloco 63, IDs 327 a 331 |
| Desembarque | Campo 2458, cenário 12005, entrada 233 | Acesso existente à cozinha do castelo |

A sequência foi aceita pelo Hades Workshop e exportada para teste na versão Steam. O teste da cena no jogo ainda está pendente. Para gerar a Travessia a partir da base do Ato 1, veja [Como importar no Hades Workshop](../COMO_IMPORTAR_NO_HADES.md#gerar-a-travessia-do-vivi).

## Balanceamento da rota solo

Vivi começa no nível 12 com HP e MP cheios. A abertura completa o inventário até 8 Poções, 2 Hi-Potions e 2 Éteres. O estoque inicial do jogo fornece os demais itens de base. O baú da loja de síntese da vila rende 250 gil e o tesouro do cais, 400 gil durante a história do mod.

No mapa-múndi 9000, a fase 12010 com Vivi sozinho e a pé tem uma seleção própria de encontros aleatórios. A distância até o próximo encontro varia a cada sorteio. Só o movimento do jogador conta, e saltos de posição reiniciam a medição. Um único monstro é sorteado por batalha. Fora dessa condição, o mapa segue as regras de encontros do jogo-base.

| Encontro | Nível | HP | Fraqueza | EXP | Gil |
|---|---:|---:|---|---:|---:|
| Clipper (185, grupo 0) | 7 | 294 | Raio | 80 | 190 |
| Skeleton (201, grupo 2) | 8 | 400 | Fogo e Sagrado | 104 | 209 |

O Hades importou e reexportou o mapa-múndi revisado. O teste em jogo deve verificar o ritmo dos encontros e com quanto HP, MP e itens Vivi chega ao cais.

## Combate antes do embarque

A patrulha tem dois soldados de nível 8 e 240 HP cada. O confronto começa em condição neutra e Vivi pode usar Sono para reduzir a pressão de dois adversários. Os soldados defendem a ordem de inspeção do Duque. O jovem anão usa o tempo ganho no confronto para preparar a carga.

O combate foi compilado no Hades com retorno para a cena da ponte. Teste a transição de volta aos diálogos, o avanço para o porão e o controle no cais. A configuração de combate fica em `mod_fonte/mod_dados/travessia/BattlePatch.txt`.
