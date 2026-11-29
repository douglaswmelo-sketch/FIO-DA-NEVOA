# Comércio da Vila depois do epílogo

As lojas voltam a abrir quando termina a conversa com a Unidade Zero, que passa a usar o nome que escolheu. O estoque e as saudações passam a refletir a volta dos alunos. A música da Vila volta na entrada.

| Loja | Acesso | Atendimento pós-epílogo |
| --- | --- | --- |
| Provisões | Entrada ou clareira | O mago nº 163 mantém os itens de recuperação da primeira viagem e acrescenta Superpoção, Éter, Panaceia e Tenda. |
| Equipamentos | Entrada | O mago nº 239 reúne os pares de Vivi, Quina, Eiko e Glin de início, meio e fim. O catálogo inclui as peças da primeira viagem. |
| Gato Preto | Clareira | O mago nº 192 volta a receber materiais na bancada de síntese da Vila. |

## Conferência em jogo

1. Chegue à Vila pelo epílogo e converse com a Unidade Zero na clareira. Vá direto à loja de provisões ou ao Gato Preto na mesma visita.
2. Abra uma loja por vez. Cancele o menu, volte pela porta usada e confira o controle de Vivi e a posição de retorno. A loja de provisões tem passagens para a entrada e para a clareira.
3. Volte à entrada para ouvir a música da Vila e visitar a loja de equipamentos. Confira o preço das peças e o bônus com um par completo.
4. Em Novo Jogo, verifique os catálogos de início antes de sair da Vila.

## Equipamentos dos aliados

Os pares de meio e fim de Garnet, Steiner, Beatrix, Freya, Zidane e Amarant têm dados, arte e bônus. Na rota atual, esses aliados aparecem em cenas e ainda aguardam recrutamento jogável. A distribuição dos 24 itens depende dessa etapa. O catálogo de produção registra os pares, os bônus e os marcos projetados.

## Montagem

Use `gerar_progressao_elenco.py` com a pasta das builds anteriores, o Hades Workshop e a instalação Steam. O gerador lê os mapas ativos da Vila e os catálogos 101 e 102, acrescenta os estoques pós-epílogo 115 e 116 e escreve o atlas cumulativo. A camada `OFioDaNevoaProgressaoElenco` entra acima de `OFioDaNevoaFimAto3`.

```powershell
python mod_fonte/geradores/progressao_elenco/gerar_progressao_elenco.py --work <builds_anteriores> --out <build> --hades <HadesWorkshop.exe> --game <pasta_Steam_FFIX>
```

O Hades compilou cinco campos e um banco de texto em sete variantes. A conferência da malha cobre os quatro acessos de loja e seus retornos. O Memoria leu os dois estoques, os 24 itens e os 12 efeitos de conjunto. Uma partida completa ainda é necessária para conferir as compras e a transição na instalação.
