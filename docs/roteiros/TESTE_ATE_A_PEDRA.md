# Até a Pedra na Steam

A missão fica na Floresta Petrificada do Ato 2. O pouso de Cid depois de Cleyra dá acesso à margem. Para os marcos da campanha, use o [teste da Floresta](TESTE_FLORESTA_ATO2.md).

## Onde testar

1. Depois de Cleyra, fale com Cid e escolha **Descer na Floresta**.
2. Na Floresta, siga até o rio e examine o ponto com **!**. Aceite resgatar as mudas e escolha ir com Glin até a pedra ou deixar que ele guie da margem. A primeira rota pede que Vivi aguarde Glin firmar a corda. A segunda pede que aguarde a contagem da água.
3. Ao concluir, confira o Guizo de Barro nos acessórios de Glin e Eiko. Ele dá +1 Espírito. A tratadora retém a Corda de Dois Nós para a passarela.
4. Examine o rio para seguir pelo bosque. Para comparar as duas escolhas da missão, use uma gravação anterior ao resgate das mudas.
5. Ao voltar à margem, atravesse a passarela. Vivi caminha sobre as tábuas até o terreno firme. A travessia é guiada pelo evento e devolve o controle depois do desembarque.

O campo usa a margem e a água animada da Floresta. A passarela tem arte própria e aparece na chegada de quem já concluiu o resgate. Os cestos são descritos na narração.

## Gerar o pacote

Use os exports do Ato 1 do projeto ou os arquivos individuais do campo 311 e do texto 8. Exporte o campo 255 e o bloco 4 do seu FFIX Steam no Hades. Na raiz do repositório, execute:

```powershell
python mod_fonte/geradores/ate_a_pedra/ate_a_pedra.py --ato1-scripts CAMPO_311.txt --ato1-textos BLOCO_8.txt --floresta-scripts CAMPO_255.txt --floresta-textos BLOCO_4.txt --out build/ate_a_pedra
```

Importe `ate_a_pedra_textos.txt` e `ate_a_pedra_campos.txt` no Hades e exporte os dois campos e os dois blocos como pasta de mod Steam. Ao construir na linha de comando, deixe `ScriptAPI.txt` ao lado dos comandos para compilar os conversores de itens do Memoria. Adicione os dados de inventário e a camada de arte ao mesmo pacote.

```powershell
python mod_fonte/geradores/ate_a_pedra/itens_glin.py "PASTA DO MOD EXPORTADO"
python mod_fonte/geradores/ate_a_pedra/passarela.py "PASTA DO MOD EXPORTADO"
```

Use a pasta `OFioDaNevoaAteAPedra` na instalação Steam com prioridade acima de `OFioDaNevoa`. A missão usa o campo 255 e uma interação na saída do campo 311. Os textos novos são os IDs 260–297 do bloco 4 e 228 do bloco 8. Português no idioma US e inglês nos demais. A Corda é o item-chave 1000, o Guizo é o acessório 1001 e o progresso usa os bits 13024–13026.

## Arte da passarela

A camada 27 é anexada à margem original com `USE_BASE_SCENE`. O campo 255 decide sua visibilidade antes do fade de entrada, consultando o estado de conclusão da missão. Uma visita em andamento mantém a decisão feita na chegada.

O PNG transparente de 400 × 128 px foi gerado com ImageGen e preparado para ocupar 100 × 32 px na câmera do jogo. A direção da arte pediu uma passarela estreita de tábuas gastas, postes baixos, corda de cânhamo com nó duplo e iluminação fria, vista em três quartos de cima para combinar com o rio. [Arte da passarela](../../artes/ate_a_pedra/passarela.png)

A travessia usa pontos 3D projetados sobre o tablado e duas caminhadas de acesso. O evento suspende a colisão com a malha durante o trecho elevado e a restabelece no ponto de desembarque do terreno original. O limite de cada caminhada permite concluir o evento mesmo se um passo for bloqueado.
