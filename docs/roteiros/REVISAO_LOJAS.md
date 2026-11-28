# Lojas de O Fio da Névoa até Iifa

O percurso oferece três estoques e duas bancadas opcionais no Ato 1. Vivi pode se preparar na vila antes de sair sozinho ou caminhar do cais à praça de Alexandria para se abastecer antes da Caverna de Gelo. A rota principal segue disponível sem compras.

## Onde encontrar cada serviço

| Trecho | Acesso durante a campanha | Estoque ou serviço |
| --- | --- | --- |
| Vila dos Magos Negros, loja de itens | Saída nativa do campo 1450 para 1460 durante a vila livre, em SC 12000. Mago nº 163. | Menu 101. Poção 50 Gil, Pena de Fênix 150, Echo Screen 50, Soft 100, Antídoto 50 e Colírio 50. O catálogo do jogo base usa 28, compartilhado com outras cidades. |
| Vila dos Magos Negros, armas e armaduras | Saída nativa do campo 1450 para 1456. Mago nº 239. | Menu 102. Mage Staff 320, Flame Staff 1100, pulsos e chapéus de 130 a 400 e roupa de 270 a 670 Gil. Vivi já começa com Flame Staff, Magus Hat e Leather Shirt. O menu original é 9. |
| Vila dos Magos Negros, Gato Preto | Campo 1450 → 1451 → 1455 pela região 9. Mago nº 192. | Bancada 104 com quatro receitas. O menu original é 35. |
| Alexandria, praça | Cais 2458 → praça 2452 pela região 17, após sair do porão. Lojista UID 5. | Menu 103. Ice Staff 980 e Lightning Staff 1200 para Vivi, Fork 1100 para Quina, pulsos e roupas para a equipe. Poção 50, Hi-Potion 200, Pena de Fênix 150, tratamentos de 50 a 100 e Tenda 800 Gil. O menu original é 11. |
| Alexandria, beco | Praça 2452 → beco 2453 pela região 14. Artesão UID 3 quando `VARL_GenBool_3966` vale zero, como no save novo. | Bancada 105 com cinco receitas. O menu original é 36. O evento stock pode trocar o artesão pelo ThugB em outros estados de save. |
| Alexandria, campanário | Beco 2453 → 2454 → 2456 em desvio opcional. | Stiltzkin oferece Poção, Hi-Potion e Antídoto juntos por 250 Gil, uma vez na campanha. A compra avulsa custa 300. O cenário original conserva o pacote de Moonstone, Ruby e Elixir por 5555 Gil e seu progresso de compras. O moogle de salvamento fica com a opção Mogshop desativada. |
| Vidraceiro de Alexandria | No caminho normal, cais 2458. | Entrega única do Vidro de Contraluz, encaminhado à cena de Dali. A cena concede o item durante a conversa. |
| Conde Petie, Travessia | A ponte passa pelos guardas e leva à nave, com ramificação da história em SC 12010. | A passagem usa a área de entrada, com os estabelecimentos stock fora do trajeto dessa visita. |
| Lindblum | Trecho do castelo e passagem à Caverna. | A loja e o Chapéu Bordado do planejamento de Ato 2 ainda são conteúdo futuro. |
| Caverna de Gelo | Moogles dos campos 300 e 306. | A inicialização grava `-1` na variável assinada de loja. Os checkpoints preservam salvamento e as opções disponíveis do moogle. |
| Burmecia | Portão 750, ruas 751 e 752, resgate e rota até 754. | O resgate inicializa os atores da missão. A Mogshop de Atla, estoque original 2, fica fora desse trajeto. |
| Cleyra | Nave do Cid → 1101 → 1105 → 1107, nas ruínas. | O vendedor original de Cleyra, estoque 5, pertence à visita stock em outro estado do local. |
| Floresta Maldita | Passarela 255 → ninho 257 e encontro com Ygg. | O moogle com loja após a restauração da floresta consta do roteiro futuro. |
| Conde Petie, fonte | Nave do Cid e campos 1500 → 1501 → 1507. | O mercado é usado como passagem para a nascente. O vendedor original de armas 8 e a mercearia 27 ficam nos interiores stock 1503 e 1509. A síntese do Amuleto de Seiva consta do roteiro futuro. |
| Iifa | Trilha do resgate e cenas do antídoto. | Serviço de loja ausente no percurso autoral verificado. |
| Dali, incursão do Ato 3 | Moinho e descida para a cena de Eiko com Carbuncle. | A loja de armas 0 pertence à visita stock de Dali. O Vidro de Contraluz participa da interação de história. |
| Loja de cartas | Ponto de investigação previsto na missão do chapéu. | A anotação do roteiro descreve pista e conversa. Falta uma ação de comércio definida para a missão. |

## Receitas do Gato Preto e do artesão

| Receita | Ingredientes | Taxa da bancada | Custo integral | Revenda |
| --- | --- | ---: | ---: | ---: |
| Cotton Robe | Wrist e Steepled Hat | 1700 | 2090 | 2000 |
| Desert Boots | Leather Hat e Leather Shirt | 350 | 770 | 750 |
| Yellow Scarf | Feather Hat e Steepled Hat | 500 | 960 | 900 |
| Glass Buckle | Glass Armlet e Leather Wrist | 500 | 950 | 800 |
| Silk Robe, só em Alexandria | Silk Shirt e Bandana | 2000 | 2900 | 2900 |

Os ingredientes estão nas lojas próximas. O custo integral inclui a compra de todos os ingredientes. Os ajustes nas três primeiras taxas fecham a revenda lucrativa de itens fabricados em série. Itens achados e sobras de inventário ainda podem ter valor de revenda. As duas bancadas stock seguem com custos e listas originais.

As peças da vila atendem Vivi, cujas Poções e Éteres do início continuam disponíveis. O abastecimento posterior acrescenta Hi-Potion em Alexandria e mantém Éter e Elixir fora dos três catálogos. Os cajados equipam Vivi, o Fork equipa Quina e as peças comuns usam as máscaras do jogo para Vivi, Quina, Eiko e Blank/Glin. As duas túnicas atendem Vivi, Quina e Eiko. Os acessórios de síntese atendem também Blank/Glin.

## Implementação e conferência

- `lojas_ato1.py` injeta o atendimento após a guarda de movimento do NPC, em `General_ScenarioCounter >= 12000`. Fecha a janela de atendimento antes de abrir a loja e devolve movimento, foco e menu ao sair. Mantém as rotinas stock de compra, ATE e Card no campo.
- A bancada da vila parte do campo da Travessia balanceada. O baú de 250 gil continua nessa camada do comércio.
- Stiltzkin verifica o espaço para cada uma das três pilhas e o saldo antes de cobrar. A compra bem-sucedida grava a flag de campanha 13055. O diálogo abre com a opção de recusar selecionada.
- O Memoria instalado mescla as tabelas CSV por ID. Entradas 101–103 ficam em `ShopItems.csv` e as receitas 1016/1017/1026–1028 usam bancadas 104 e 105 em `Synthesis.csv`. O runtime identifica essas bancadas pelo ID de associação de cada receita. Os IDs públicos de catálogo e as receitas originais seguem disponíveis para seus outros usuários.
- Os preços de compra foram conferidos na tabela instalada e no overlay ativo BeatrixMod. O overlay de itens de Até a Pedra acrescenta dados em outro ID. A revisão usa preços globais do jogo e taxas locais de síntese.
- Os comerciantes e interiores usam os modelos e cenários já ativos. A pasta local de artes contém as imagens e a textura de Glin. O plano não identifica arte nova necessária para estas lojas.
- O Hades compilou e reexportou os seis campos, com sete variantes por campo e por banco de texto. O leitor CSV da DLL instalada abriu os três estoques e as cinco receitas. O português está na variante `us`, com texto de apoio em inglês nas demais variantes.
- Em teste de jogo, conferir uma compra e um cancelamento em cada tipo de serviço, a volta da praça para o cais e a síntese de uma peça com os materiais corretos. Testar também o Stiltzkin com saldo insuficiente, uma pilha cheia, pagamento e nova conversa após a compra.
