# Revisão visual do menu e da Floresta

## Ícones dos equipamentos

A referência foi o **Icon Atlas** nativo da versão Steam. Os 184 sprites `itemNN` têm retângulos recortados e margens que somam 64 × 64. O inventário e as lojas usam a caixa do menu, e a batalha usa uma caixa menor. No tamanho reduzido, os símbolos do jogo têm contornos escuros fortes, poucos planos de luz e sombras que separam as partes da peça. Os ícones anteriores do mod tinham escala semelhante e linhas mais suaves.

Os 60 equipamentos receberam desenhos com essas características. Cada célula conserva o ID entre 1400 e 1459 e tem a versão em cores `00` e a versão cinza `15`. As quatro folhas foram preparadas com a ferramenta de imagem integrada usando as artes conceituais dos próprios equipamentos como referência. A prova visual a 32 px é uma comparação de escala reduzida.

## Retrato do Glin

O jogo carrega o PNG aprovado com transparência de 132 × 190 pelo sprite `face_glin`. O desenho tem uma janela de rosto menor e mostra uma porção maior do chapéu que os retratos de Vivi e Eiko. O enquadramento mais aberto faz parte do retrato aprovado e permite reconhecer a faixa e a forma do chapéu de Glin.

## Passarela da Floresta Petrificada

A perspectiva e a luz fria da pintura acompanham a margem do rio. Na travessia, os pés de Vivi passam entre dois níveis da arte. O tablado e a corda de trás ocupam o nível do fundo, e a corda dianteira e seus postes passam à frente. A composição das duas imagens acompanha a transparência da pintura da passarela. O evento muda a visibilidade das duas camadas em conjunto, conforme o resgate das mudas.

## Montagem e prova

`montar_icones.py` recebe quatro folhas em ordem `base.png` (5 × 4), `quarteto.png` (4 × 4), `aliados_meio.png` e `aliados_fim.png` (4 × 3 cada). Os pedidos e o atlas estão junto às fontes dos ícones.

`gerar_revisao_arte.py` recebe o campo 255 da build do Coração da Âncora, a arte aprovada da ponte, o atlas, o Hades e a pasta Steam. A camada resultante `OFioDaNevoaRevisaoArte` entra acima de `OFioDaNevoaProgressaoElenco`.

```powershell
$g = 'mod_fonte/geradores/revisao_arte'
python "$g/icones/montar_icones.py" --folhas artes/revisao_menu/folhas --saida icones_revisados.png
python "$g/gerar_revisao_arte.py" --base <build_dali_ancora> --game <pasta_Steam_FFIX> --hades <HadesWorkshop.exe> --out <build> --atlas icones_revisados.png --ponte artes/ate_a_pedra/passarela.png
```

Para ver no jogo, abra o equipamento de Vivi ou Glin. Na Floresta, volte à margem após resgatar as mudas e atravesse a passarela. O contorno da corda dianteira deve passar à frente das botas ao longo do trecho central.
