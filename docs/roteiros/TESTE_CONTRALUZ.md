# Vidro de Contraluz no cais e em Dali

Na primeira chegada a Alexandria, Vivi pode conversar com o **vidraceiro no cais**. Ele entrega uma lasca de uma janela da reconstrução, embrulhada num pano. Vivi guarda o Vidro de Contraluz até encontrar o registro raspado da fábrica. Na descida a Dali do Ato 3, Eiko pede luz a Carbuncle para revelar a anotação.

## Teste na Steam

1. Chegue ao cais de Alexandria no Ato 1. Vivi desembarca no patamar visível do cais, onde pode procurar o vidraceiro na lateral direita. Converse e confira o Vidro de Contraluz entre os itens-chave. Conversar de novo rende uma fala curta.
2. Depois que Glin entrar no grupo, use **Prévia de Dali** na saída da Caverna de Gelo para experimentar o reflexo. **Para o teto** espalha a luz e permite tentar de novo. **Rente ao papel** revela a anotação. Eiko usa uma lasca emprestada na prévia caso o Vidro ainda esteja no cais.
3. A prévia permite conhecer o registro. A entrada de história exige o vidro do vidraceiro e registra a página no Caderno quando o jogador resolve a rasura. A página encontrada na versão anterior continua disponível.

## Encaixe na incursão do Ato 3

A incursão do Ato 3 ainda depende da montagem do capítulo principal. O encaixe usa a escada lateral da Área de Produção, no campo 403. Na incursão, a passagem abre o campo 405 pela entrada 39. A saída da sala volta à Área de Produção pela entrada 40.

O roteiro da descida pelo moinho deve ligar `VARL_GenBool_13029` quando o grupo de Vivi, Eiko, Glin e Quina iniciar a incursão e limpá-lo quando o capítulo sair da fábrica. A entrada 683 da prévia usa o marcador separado `VARL_GenBool_13030`. Em ambos os modos, uma recarga recupera a origem da visita. A página extra usa o bit 13027. A entrega única do Vidro usa o bit 13028. O Vidro é o item-chave 1002, e o Caderno é o 1003.

## Gerar o mod

Use o export do campo 2458 da revisão do balanceamento da Travessia, com o tesouro de 400 gil. Use o texto 946 do Ato 1, os exports originais dos campos 403 e 405 e o bloco de texto 50. Para a Caverna, use o arquivo `ate_a_pedra_campos.txt` gerado por Até a Pedra. Na raiz do repositório, execute:

```powershell
python mod_fonte/geradores/contraluz/contraluz.py --caverna build/ate_a_pedra/ate_a_pedra_campos.txt --dali-scripts CAMPO_405.txt --dali-textos BLOCO_50.txt --producao CAMPO_403.txt --cais-scripts CAMPO_2458_BALANCEADO.txt --cais-textos BLOCO_946.txt --out build/contraluz
```

Importe `contraluz_textos.txt` no Hades. Depois importe separadamente os quatro arquivos `contraluz_campo_*.txt` e exporte os campos para uma pasta de mod Steam. Na linha de comando, deixe `ScriptAPI.txt` na pasta de trabalho do Hades. Em um pacote independente, adicione os textos dos itens com `itens_contraluz.py`.

```powershell
python mod_fonte/geradores/contraluz/itens_contraluz.py "PASTA DO MOD EXPORTADO"
```

Use o pacote para atualizar `OFioDaNevoaContraluz`, acima de Até a Pedra e da Travessia no Memoria. Os textos do vidraceiro ocupam os IDs 277–280 do bloco 946. O portal da Caverna usa o ID 228 do bloco 8. Os diálogos de Dali usam a faixa 230–250 do bloco 50. O português usa o idioma US, e os demais recebem o inglês.
