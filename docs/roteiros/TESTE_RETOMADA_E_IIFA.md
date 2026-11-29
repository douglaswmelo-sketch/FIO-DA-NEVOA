# Retomada de Alexandria e cena final de Iifa

## Caminho normal do Ato 3

1. No barco do Cid, a caminho de Dali, o grupo combina a passagem pelo lago e a distração do Tantalus com Baku.
2. Depois da cena de Eiko e Carbuncle, resgate o primeiro aluno na Sala das Cápsulas. Aceite abrir o acesso ao núcleo para mudar o controle para Zidane em Alexandria.
3. Na Torre Oeste, fale com Garnet. No salão do trono, o conferente, Beatrix e o guarda têm falas opcionais. Fale com Garnet para ouvir o depoimento e tocar o sino. Confira a notícia levada a Cid e o retorno de Vivi à porta no mesmo ponto do resgate.
4. Abra a passagem e prossiga para o duelo, o Coração da Âncora e o resgate. Antes da decisão de Vivi sobre a Âncora, Eiko e Glin comentam a chegada do socorro ao moinho. Um jogo que já superou o duelo continua direto para o desfecho.

## Epílogo

1. Conclua o julgamento e fale com Lume no epílogo da Vila dos Magos. Depois do letreiro de fim do ato, a câmera mostra uma raiz ressecada se abrindo em Iifa. A cena termina com o controle de Vivi de volta à Vila.
2. Ao falar novamente com Lume, confira a fala normal do epílogo. Se carregar um jogo no qual o epílogo já tinha acabado antes desta atualização, fale com Lume para ver a cena uma vez.

## Fontes

`gerar_fecho_historia.py` aplica as mudanças aos sete campos usados pelas camadas da Âncora, do final do Ato 3 e da progressão de equipamentos. A Torre Oeste usa a exportação `field_505.txt` do jogo base. Com Hades Workshop, o gerador exporta os eventos e bancos de mensagens do pacote de teste. A fissura e a luz são camadas do cenário de Iifa geradas por `iifa/raiz_pos_epilogo.py`.

```powershell
python gerar_fecho_historia.py --work CAMADAS_LOCAIS --stock SCRIPT_ORIGINAIS --out NOVA_BUILD --hades HadesWorkshop.exe --game PASTA_DO_FFIX
```
