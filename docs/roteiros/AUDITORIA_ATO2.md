# Resquícios do jogo original no Ato 2

Auditoria estática da rota jogável e das revisitas previstas, com `MergeScripts = 0`. A primeira camada ativa do Memoria foi identificada pelo arquivo de cada evento. Comparei por SHA-256 os 21 eventos da tabela nas sete variantes com as builds locais que forneceram as fontes auditadas. A conferência seguiu os atores e as regiões inicializados nos estados da campanha, bem como os eventos de conversa, os desvios, os retornos e as buscas de nome em batalha. O teste em jogo permanece pendente.

| Trecho | Campos e camada ativa | O que a campanha carrega |
| --- | --- | --- |
| Ponte da Hilda Garde | 2850 · FechoHistoria | Cid, Vivi ou Quina, Glin, Eiko e tripulantes da campanha. Zidane aparece após ser resgatado. Entradas 693 e 694 pulam a sequência da Hilda Garde e a saída original para a casa de máquinas. |
| Burmecia | 750 e 754 · ResgateBurmecia. 751 e 752 · CoracaoAncora. | Freya acompanha Vivi. O pátio substitui o elenco original por Narel, Glin e Freya. Os dois slots de baú do 754 são usados pelo engenheiro e por Freya, com as rotinas de abertura e do baú-armadilha encerradas antes de rodar. As saídas antigas em 752 e 754 para 755 e 753 ficam inativas. |
| Cleyra | 1101 e 1107 · Cleyra. 1105 · CoracaoAncora. | A entrada, a vila e o mirante carregam Vivi, o cuidador e o Cavaleiro conforme o estado. A campanha mantém o retorno a Cid e exclui as transições do original para o poço, tronco, moinho, albergue e catedral. |
| Floresta Petrificada | 255 · RevisaoArte. 257 · CoracaoAncora. | Na margem, Vivi, Glin, Eiko, Quina e as duas interações da missão substituem os eventos da Prima Vista e a saída para 252. O ninho apresenta Vivi, Glin e Ygg; as duas saídas da trilha original para 256 e 258 dão lugar às interações da missão. |
| Conde Petie | 1500 e 1501 · CondeIifa. 1507 · CoracaoAncora. | A rota da fonte liga o portão, o corredor e o barril, com Vivi ou Quina conforme o colapso. Lojas, hospedaria, santuário e cerimônia do original permanecem fora do percurso, pois as regiões laterais e os eventos correspondentes não são inicializados. O cais do embarque da Travessia permanece reservado ao Ato 1. |
| Iifa | 1650, 1651 e 1653 · ResgateIifa. 1652 · FechoHistoria. | Quina conduz antes de Vivi acordar. A rota ativa vai do selo à galeria e ao resgate; o elevador, a sequência original e o moogle de 1652 ficam no ramo anterior ao mod. O Zidane do resgate é um personagem da cena. |
| Investigação depois de Iifa | 1803 · AtaqueVila. 151 · FechoHistoria. | Garnet, Beatrix, Steiner e o conferente atuam conforme as flags da investigação. O moogle do posto da guarda fica no ramo do original. As entradas do salão separam o interrogatório da retomada posterior de Alexandria e do julgamento. |
| Volta à Vila e ataque | 1450 · ProgressaoElenco. 1451 · FechoHistoria. | O ataque inicializa as áreas, seus NPCs e a saída de Cid. A sequência antiga da aldeia fica fora do ramo do ataque. O epílogo tem condições próprias e reabre as lojas quando a história chega à fase indicada. |

Os menus com texto de desenvolvimento em 1652 e 1803 só existem nos blocos dos moogles originais, que a campanha não cria. A máscara das escolhas desses blocos também exclui a entrada de depuração.

## Nomes encontrados antes da edição de teste

| Local e campo | Formação | Nome na lista do jogo em inglês | Nome da campanha |
| --- | --- | --- | --- |
| Oficina de Burmecia, 754 | 26 | Armstrong | Escavador Corrompido |
| Mirante de Cleyra, 1107 | 922 | Iron Man | Cavaleiro Sem Rosto |
| Ninho da Floresta Petrificada, 257 | 119 | Stroper | Coração de Pedra |
| Sala do resgate de Iifa, 1652 | 116 | Soulcage | Guardião de Iifa |

Os ajustes de batalha já selecionam campo e fase para atributos, recompensas e ataques. O nome mostrado vem do banco de texto associado à formação. A troca deve ser aplicada somente aos encontros da campanha para preservar o nome dos inimigos nas demais utilizações da mesma formação. [Aplicação do BattlePatch no Memoria](https://github.com/Albeoris/Memoria/blob/main/Assembly-CSharp/Memoria/Configuration/DataPatchers.cs) · [Carregamento dos nomes na batalha](https://github.com/Albeoris/Memoria/blob/main/Assembly-CSharp/Global/btl_init.cs)

A edição de teste apresenta os nomes acima pelo gancho de inicialização em campo, formação e fase da campanha. A formação 922 continua apresentando a Unidade Zero no duelo de Dali.
