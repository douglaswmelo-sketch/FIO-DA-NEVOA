# A Travessia do Vivi

Vivi sai sozinho da Vila dos Magos Negros. Mikoto lhe entrega um cristal que reagiu a um carregamento do Pântano Qu recebido por Quina. A pista leva ao castelo de Alexandria. Mikoto marca a rota até Conde Petie, de onde partem as naves de carga.

## As três paradas

1. **A trilha.** Vivi trava ao sair da vila. Quando volta a se mover, percebe que ninguém passou. Segue sozinho a pé pelo mapa-múndi.
2. **A ponte de Conde Petie.** Vivi trava apoiado no parapeito. Quando a noite chega, um jovem anão e o sacerdote se aproximam. Vivi ajuda com a roda de um carro de pedra e descobre que o Duque lacrou a lista de passageiros da cargueira. Ele segue o último carro para embarcar escondido.
3. **O porão.** Vivi trava com a nave em movimento e volta a si quando os carregadores começam a descarregar. Um caixote escorrega. Ele se esquiva e foge para o cais em Alexandria. Dali, o jogador volta a controlar Vivi e pode seguir para a cozinha do castelo.

O embarque e o porão são cenas fixas. O caixote fica fora de quadro e é sugerido pelo som, pela câmera e pela reação de Vivi.

## Montagem

| Trecho | Campo e condição | Textos |
|---|---|---|
| Pista de Mikoto | Conversa já existente na Vila dos Magos | Bloco 37, IDs 367 e 368 |
| Trilha e mapa-múndi | Campo 1450, cenário 12010, mapa-múndi 9000 | Textos existentes |
| Ponte | Campo 1500, cenário 12010 | Bloco 32, IDs 396 a 406 |
| Porão | Campo 504, cenário 12010, entrada 510 | Bloco 63, IDs 327 a 331 |
| Desembarque | Campo 2458, cenário 12005, entrada 233 | Acesso existente à cozinha do castelo |

A sequência foi aceita pelo Hades Workshop e exportada para teste na versão Steam. O teste da cena no jogo ainda está pendente. Para gerar a Travessia a partir da base do Ato 1, veja [Como importar no Hades Workshop](../COMO_IMPORTAR_NO_HADES.md#gerar-a-travessia-do-vivi).

## Balanceamento da rota solo

Vivi começa no nível 12 com HP e MP cheios. A abertura completa o inventário até 8 Poções, 2 Hi-Potions e 2 Éteres. O estoque inicial do jogo fornece os demais itens de base. O baú da loja de síntese da vila rende 250 gil e o tesouro do cais, 400 gil durante a história do mod.

No mapa-múndi 9000, a fase 12010 com Vivi sozinho e a pé usa dois encontros de formação fixa nas proximidades da rota direta. Os bits 12850 e 12851 evitam reapresentar a mesma luta após uma fuga. A frequência herdada e os encontros com ratos são suspensos nessa condição.

| Encontro | Nível | HP | Fraqueza | EXP | Gil |
|---|---:|---:|---|---:|---:|
| Clipper (185, grupo 0) | 7 | 294 | Raio | 80 | 190 |
| Lizard Man (201, grupo 0) | 10 | 589 | Gelo e Raio | 173 | 218 |

As duas vitórias rendem 253 EXP, 408 gil e 2 AP antes de bônus. O Hades importou e reexportou os mapas e o mapa-múndi. O primeiro teste em jogo deve confirmar a posição dos dois encontros e como os recursos de Vivi variam até o cais.
