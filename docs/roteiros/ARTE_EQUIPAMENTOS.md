# Arte dos equipamentos

Foram ilustradas as 36 peças da campanha. Os conjuntos anteriores receberam arte para cada peça e os equipamentos de meio e fim receberam silhuetas próprias. Os conjuntos de Vivi, Quina, Eiko e Glin repetem materiais e formas de uma etapa para outra. No fim, os padrões das estrelas, a metalurgia e as referências à Âncora ficam mais visíveis.

## Integração no menu

O módulo `equipamento_arte.py` acrescenta uma folha PNG RGBA de 512 × 576 pixels ao **Icon Atlas** nativo com `:append=true`. A arte é selecionada com `shape` igual ao ID do item, entre 1400 e 1435. Cada peça tem o sprite normal de cor 00 e o correspondente em cinza de cor 15 para quando o menu marca o equipamento como indisponível. Os sprites usam coordenadas da borda superior do arquivo, conforme o carregamento do atlas do Memoria. As 72 entradas acrescentadas têm nomes próprios e margem em torno da silhueta.

## Ilustrações e preparação

As duas folhas autorais foram produzidas com a ferramenta de imagem integrada. A primeira solicitação foi um atlas transparente de 5 × 4 com as 20 peças anteriores. A segunda foi um atlas transparente de 4 × 4 com as 16 peças de meio e fim. As duas usaram objetos isolados, material pintado, brilho suave a partir do alto à esquerda e silhuetas pensadas para o tamanho de um ícone. Os nomes e a ordem das peças estão em `preparar_ilustracoes.py`. O derivado de jogo é `icones_equipamento.png`.

A folha de conferência mostra as ilustrações com seus nomes e faixas de campanha. As imagens de jogo foram recortadas, ajustadas a células de 64 pixels e inspecionadas sobre fundo escuro. A prova comparou a folha com os sprites nativos e confirmou que os IDs acrescentados são novos. A prévia em jogo ainda depende de abrir a loja ou o menu de equipamentos.
