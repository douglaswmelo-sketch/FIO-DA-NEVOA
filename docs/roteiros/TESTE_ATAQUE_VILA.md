# Depois de Iifa · a investigação e o ataque à Vila

## Caminho de teste

1. Termine o resgate em Iifa e ouça o pacto de Vivi e Zidane. Volte pelo selo e embarque. Zidane aparece na ponte como passageiro. O grupo ativo continua com Vivi, Quina, Eiko e Glin.
2. Fale com Cid e escolha **Ver Alexandria**. Você passa a controlar Garnet no quartel. Fale com o **conferente de cargas** para confirmar quem trocou as etiquetas, por que a ordem tinha o selo da rainha e onde o minério foi parar.
3. Com a cópia em segurança, fale com **Beatrix**. No salão do trono, Varmont assume a guarda e manda deter Garnet. Ela dá a Beatrix e Steiner a ordem de sair com a prova e proteger o conferente. A próxima cena volta à ponte da nave.
4. Com Vivi, escolha **Voltar à Vila dos Magos** com Cid. Fale com Mikoto na clareira e retorne pelo mesmo caminho até o **mensageiro de Freya**, na entrada da vila. O risco de giz na carroça explica como o batedor encontrou o caminho. Quando o cristal receber o alerta, volte à clareira e fale com Mikoto de novo.
5. Após o ataque, confira que a **Raiz** e a **Flauta das Raízes** continuam no inventário e que **Gelo** e **Chuva** saíram. Beatrix mostra o registro que liga os raptos a Dali. O balão na entrada leva de volta à nave. Em revisitas, a vila mantém o estado do ataque e o roubo acontece uma vez. O trecho termina com o grupo preparando a resposta.

O jogador pode cancelar a escolha de Cid e acessar os destinos anteriores. Na primeira visita à vila, a luz na bancada é só um eco do pulso de Iifa. A raiz ajuda Vivi a ganhar tempo. Para acordá-lo, Eiko precisou também da Chuva, da Árvore e do contato de Zidane.

## Montagem

```powershell
python gerar_ataque_vila.py --stock <scripts_originais> --ato1-scripts <ato1_scripts.txt> --conde-build <build_conde_iifa> --out <build> --hades <HadesWorkshop.exe> --game <pasta-do-FFIX-Steam>
```

Coloque o complemento acima de `OFioDaNevoaResgateIifa` no Memoria. Ele usa a ponte da build de Conde Petie e preserva os catálogos, o combate e os textos das camadas anteriores. Os bancos esparsos são mesclados por ID pelo Memoria.

| Estado persistente | Efeito |
| --- | --- |
| `13045` e `13049` | Vivi acordou e viu a conversa que conclui Iifa. Cid abre a investigação. |
| `13056`, `13057`, `13058` | Entrada em Alexandria, cópia de Beatrix e detenção de Garnet. |
| `13060`, `13061`, `13062`, `13063` | Visita à vila, bancada, alerta do ataque e consequências registradas uma vez. |

| Campo | Transição principal |
| --- | --- |
| 2850 · Ponte | 1803/710 para a investigação ou 1450/720 para a vila. |
| 1803 · Quartel | 151/711 após obter a cópia e falar com Beatrix. |
| 151 · Trono | 2850/694 após a detenção. |
| 1450 e 1451 · Entrada e clareira | 1450/720 → 1451/722 para encontrar Mikoto. O caminho de volta pela 1450/721 passa pelo mensageiro. Após falar com Mikoto no retorno à clareira, a entrada permite voltar à ponte em 2850/694. |

## Conferência

O Hades compilou e reexportou cinco campos e quatro bancos de texto em sete variantes. O português fica na variante US e as demais recebem inglês. A conferência cruzou as entradas de cada transição, o caminho entre os pontos na malha da Steam e do Moguri, o bloqueio da cena do trono até a cópia e a retirada exclusiva de Gelo e Chuva. No jogo, falta conferir o percurso contínuo, a aceitação dos comandos e o enquadramento das cenas.
