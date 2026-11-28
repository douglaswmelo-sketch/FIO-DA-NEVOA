# Da margem até Ygg

1. Termine o confronto em Cleyra e volte à nave pelo ponto de pouso. Fale com Cid e escolha **Descer na Floresta**.
2. Junto ao rio, aceite **Até a Pedra**. Glin pode ir com Vivi pela corda ou dirigir o resgate das mudas da margem. Complete uma rota para liberar a passarela. Um save que já resgatou as mudas pela visita anterior pode seguir a partir daí.
3. No rio, escolha **Seguir pelo bosque**. Vivi cruza a passarela de verdade e chega ao ninho. Suba a trilha e confirme no balão junto às raízes para enfrentar o Coração de Pedra. Ele aparece como **Stroper** na lista de alvos.
4. A vitória abre a cena de Glin com Ygg. Confira o **Fragmento da Raiz** e a **Flauta das Raízes** nos itens-chave. Iifa responde ao fragmento que estava na Floresta.
5. Volte até o balão perto de onde chegou ao ninho. Ao chegar à margem, Vivi atravessa a passarela de volta. A saída da trilha leva à nave de Cid. Reexaminar as raízes após o desfecho mostra uma fala curta de Ygg.

A visita à margem pela Caverna de Gelo continua disponível para comparar as duas rotas de **Até a Pedra**.

## Reprodução no Hades

O gerador combina a nave da edição de Cleyra, o campo 255 e os textos de **Até a Pedra** com travessia, e o campo 257 stock. O complemento usa a arte da passarela que já está no mod **OFioDaNevoaPassarela**. Coloque o novo complemento acima de **OFioDaNevoaCleyra** e **OFioDaNevoaPassarela** no Memoria.

```powershell
python gerar_floresta_ato2.py --stock <scripts_originais> --cleyra-campo <campo-2850.txt> --cleyra-textos <cleyra_textos.txt> --ate-campos <ate_a_pedra_campos.txt> --ate-textos <ate_a_pedra_textos.txt> --out <build> --hades <HadesWorkshop.exe> --hades-config <pasta-com-ScriptAPI-e-HadesWorkshop.conf> --game <pasta-do-FFIX-Steam> --resgate-asset <pasta-OFioDaNevoaResgateBurmecia>
```

| Campo | Caminho |
| --- | --- |
| 2850 · Nave | 255/695 após Cleyra. |
| 255 · Margem | 257/696 após Até a Pedra. Volta à nave em 2850/694 na campanha. A visita da Caverna usa a entrada 681. |
| 257 · Ninho | Coração de Pedra, cena de Ygg e entrega das peças. Volta à margem em 255/698. |
