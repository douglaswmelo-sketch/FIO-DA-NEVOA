# Balanceamento até o resgate de Iifa

## Como a versão foi conferida

Comparei a ordem ativa de `FolderNames` com os campos e o mapa-múndi instalados na Steam. Usei hashes dos eventos em inglês dos pacotes gerados pelo Hades, as tabelas de batalha nativas e os `BattlePatch.txt` das camadas ativas. A conferência alcança o código e os dados carregáveis. Duração das lutas, número de encontros por rota e consumo médio de itens ainda precisam de uma partida.

`MergeScripts = 0` dá precedência à primeira versão ativa de cada campo. Na DLL instalada, `DataPatchers.Initialize` lê os `BattlePatch.txt` na ordem inversa de `FolderNames` e aplica as mudanças nessa sequência. Com o resgate no início da lista, seu ajuste da Caverna tem precedência sobre o ajuste geral da mesma formação na base. `NoRandomEncounter = 0` deixa os encontros habilitados globalmente. As rotas da campanha desarmam ou substituem os encontros campo a campo. O cenário, o mapa e a formação delimitam os ajustes dos chefes.

## Progressão e recursos por trecho

| Trecho | Progressão confirmada e impacto no balanço |
| --- | --- |
| Abertura e Vila | Vivi começa no nível 12, com HP e MP restaurados. A abertura equipa Flame Staff, Magus Hat e Leather Shirt e ensina Fire, Blizzard, Thunder e Sleep. A bolsa é reposta até 8 poções, 2 superpoções e 2 éteres. A loja de síntese rende 250 gil no universo do mod. |
| Travessia solo e porão | O mapa-múndi ativo corresponde à versão que acumula deslocamento a pé de Vivi sozinho no marco 12010. As duas formações são Clipper 185/0, um inimigo de 294 HP com 190 XP e 80 gil brutos, e Skeleton 201/2, um inimigo de 400 HP com 209 XP e 104 gil. O sorteio favorece Clipper em cerca de 64%. A ponte de Conde Petie usa duas unidades de 240 HP, no total 180 XP e 180 gil brutos com o patch ativo. O gatilho da ponte foi preservado no campo da visita posterior do Ato 2. |
| Alexandria, Lindblum e gelo | O item-chave do vidraceiro está no cais, onde também há um tesouro de 400 gil. Os eventos de entrada ativos fixam Quina no nível 13, com mais 5 poções, e Eiko no nível 14. O gelo usa a formação 21 antes de recrutar Glin. As salas intermediárias com frequência 40, 24 ou 22 alimentam as formações 22 e 27, sujeitas aos ajustes da base. O campo 308 ativo confirma o Fragmento de Gelo e Glin no nível 15. A magia branca usa o conjunto 120 com `LearnAbility` para Cure, custo 6 MP. |
| Burmecia | A passagem pelo portão, pelas ruas e pela escavação está ligada por eventos com encontros aleatórios desligados no modo de história. Glin realiza Cura narrativa. Freya acompanha o resgate e o combate obrigatório preserva os quatro integrantes ativos. O Escavador usa Armstrong 26/0 no campo 754, com 1.400 HP, limite de 120 de dano, 4 AP, 840 XP e 390 gil brutos, além de uma superpoção. A chuva entra como item-chave 1005. |
| Cleyra | O combate obrigatório usa Iron Man 922/0 no posto de observação. O patch condiciona ao campo 1107, nivela o chefe em 17, dá 1.900 HP e limita seus golpes a 150 de dano. São 5 AP, 960 XP e 450 gil brutos, além de uma superpoção. A fuga do Cavaleiro registra a posse da areia por Varmont. A areia fica fora do inventário do grupo. |
| Floresta Petrificada | O Coração de Pedra no ninho 257 usa Stroper 119/0, 2.200 HP, teto de 140 de dano, fraqueza opcional a fogo e golpes sem petrificação. São 5 AP, 1.050 XP e 480 gil brutos, além de uma superpoção. A libertação produz Fragmento da Raiz 1006 e Flauta das Raízes 1007. A Flauta está registrada como item-chave. A distribuição de itens dos testes laterais da passarela e de Dali fica fora das contas da rota principal. |
| Conde Petie e entrada de Iifa | O retorno aos campos de Conde Petie e a abordagem de Iifa mantêm o combate aleatório desativado no modo da campanha. A fonte é resolvida por interação e Vivi sai da formação no colapso. A instalação conferida cobre a chegada a 1650 e 1651. A passagem nova estende o percurso até 1652 com Quina, Eiko e Glin. |
| Resgate de Iifa nesta entrega | O Guardião é a formação Soulcage 116/0 de um inimigo, na arena BBG_B077 usada pelos encontros originais de 1652. O ajuste dá 1.550 HP, defesa física e mágica 8, velocidade 16 e limite de 95 de dano por alvo. O ataque que matava por nível e o golpe que aplicava Heat passam a causar dano sem status. A classificação normal impede derrotar o Guardião instantaneamente com efeitos de recuperação. A vitória rende 5 AP, 1.050 XP e 500 gil brutos e um éter. O resgate e a volta de Vivi ficam no evento de campo. |

Os valores de XP da tabela são recompensas brutas da formação. A distribuição entre personagens depende dos integrantes elegíveis no momento da vitória. O cálculo de cada luta considera as condições de mapa e cenário da rota da campanha.

## Correção desta entrega e próximos testes

1. **Caverna de Gelo.** O patch anteriormente instalado aumentou o par do gelo para 4.200 HP de Black Waltz 1 e 2.200 HP de Sealion, além de 2.500 XP e 1.400 gil brutos. É o maior salto antes de Burmecia. No campo 308 e somente no marco 12005, esta entrega reduz o par a 1.300 + 800 HP, limites de dano de 100 e 90 e recompensa de 980 XP e 680 gil. As fases de Sealion continuam a ler frações do HP máximo. A versão retail e os demais mapas mantêm suas configurações.
2. **Entrada de Iifa.** A primeira conversa com Zidane já eleva Quina, Eiko e Glin até os níveis 13, 14 e 15 conforme necessário. O evento conserva níveis superiores e recompõe até metade do HP e um terço do MP de quem estiver abaixo desses valores. Validar o preparo com a bolsa quase vazia e algum integrante ferido ou em KO.
3. **Travessia.** Testar uma ida direta e outra explorando o mapa. Registrar quantidade de encontros, os dois primeiros níveis e saldo de poções ao pé da ponte. O contador por deslocamento pode produzir percursos diferentes. A caixa de 250 gil e os guardas já oferecem uma margem antes das lojas.
4. **Cura e recompensas.** Conferir que Glin conserva o AP de Cure ao voltar de Iifa, que o éter do Guardião entra na bolsa e que o Fragmento da Chuva e da Raiz permanecem entre os itens-chave após salvar e recarregar. Verificar a composição ativa após o resgate com limite de quatro integrantes e sem ganhar o fragmento de areia em Cleyra.

## Referências locais de conferência

- `work/travessia-random/build-01/checked_mundo.txt` e `work/travessia-balance/build-02/checked_campos.txt` para as duas camadas da Travessia.
- `work/resgate-iifa/probe-niveis/hades-parse-both.log` para a compilação dos campos 1819 e 2150 em duas versões. Os binários instalados são idênticos aos que mantêm `SetCharacterLevel` nos recrutamentos de Quina e Eiko.
- `work/ponte-burmecia/build-04/checked_campos.txt`, `work/resgate-burmecia/build-01/checked_campos.txt`, `work/cleyra/build-01/checked_campos.txt`, `work/floresta-ato2/build-02/checked_campos.txt` e `work/conde-iifa/build-01/checked_campos.txt` para os campos cruzados.
- `work/resgate-burmecia/probe-escavador/stock_battles.txt` para as formações originais e `guardiao_batalha.py` para os dois ajustes da entrega.
