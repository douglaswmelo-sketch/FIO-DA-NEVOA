# A incursão de Dali e o primeiro aluno

## Caminho de teste

1. Depois do ataque à Vila dos Magos, fale com Mikoto na clareira e ouça Beatrix explicar o registro. Volte à entrada da vila e embarque no balão. Na ponte, fale com Cid e escolha **Descer em Dali**. A primeira partida encena a divisão do grupo entre Dali e Alexandria e retoma o pacto de Iifa.
2. No moinho, aproxime Vivi do **alçapão** e confirme para descer. Siga o corredor e as portas dos depósitos até a oficina. O percurso reserva a Raiz e a Flauta para os eventos que ainda dependem delas.
3. Examine o registro na oficina. Eiko usa a luz de Carbuncle para descobrir a ligação das cápsulas e encontrar uma passagem de manutenção. A cena indispensável funciona sem o **Vidro de Contraluz**. Quem pegou o Vidro no cais pode usá-lo para ler o registro adicional e receber o **Caderno de Contraluz**. Escolha **Descer às cápsulas** no registro para seguir.
4. Na sala das cápsulas, vá até a **válvula auxiliar** ao lado de Eiko e selecione **Isolar a cápsula**. A manutenção mantém o ar das outras cápsulas enquanto o primeiro aluno sai. Ouça o que ele viu sobre o destino dos demais. A etapa termina com a pista para o núcleo.
5. Volte pela oficina e pelos corredores para o moinho. A porta do moinho devolve à nave. Cid permite retornar a Dali, revisitar a vila e acessar os destinos anteriores.

## Estados e rotas

| Campo | Transição na campanha |
| --- | --- |
| 2850 · Ponte | 356/730, depois do ataque e da cena final da vila. |
| 356 · Moinho | Alçapão para 404/11, porta para 2850/694. |
| 404, 406, 407, 408, 403 | Corredores e depósitos até 405/39. A escada no primeiro porão devolve ao moinho. |
| 405 · Oficina | Após a leitura de Eiko, a passagem de manutenção leva a 402/734. A porta física devolve a 403/40. |
| 402 · Cápsulas | Primeiro aluno, com retorno a 405/735. |

`13063` guarda a conclusão do ataque. `13064` marca a primeira partida normal para Dali. `13065` libera a passagem da oficina. `13066` marca o primeiro resgate. Os eventos de campanha usam o modo normal da incursão e deixam a visita de teste da Caverna com seu retorno original.

## Montagem

```powershell
python gerar_dali_resgate.py --stock <scripts_originais> --ataque-build <build_ataque_vila> --incursao-build <build_incursao_dali> --out <build> --hades <HadesWorkshop.exe> --game <pasta-do-FFIX-Steam>
```

O complemento entra acima de `OFioDaNevoaAtaqueVila` no Memoria. Os corredores 404, 406, 407 e 408 continuam na camada `OFioDaNevoaIncursaoDali`. As mudanças de texto usam bancos esparsos mesclados por ID.

## Conferência

O Hades compilou e reexportou cinco campos e três bancos em sete variantes. Os pontos de chegada, as portas e a válvula foram conferidos nas malhas da Steam e do Moguri. Verifique em jogo o trajeto completo, a leitura com e sem o Vidro, o cancelamento na válvula e a volta depois do primeiro resgate. A sala deve continuar com o aluno a salvo e o núcleo fechado. A visita de teste que começa na Caverna de Gelo mantém seu retorno à Caverna.
