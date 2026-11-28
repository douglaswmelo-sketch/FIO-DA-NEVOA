# A Unidade Zero em Cleyra

1. Conclua o resgate em Burmecia e confira o **Fragmento da Chuva** nos itens-chave. Volte pelo pátio e pela rua. A saída sul do portão leva à nave.
2. Fale com Cid e escolha **Descer em Cleyra**. Atravesse a entrada e a vila em direção ao mirante. Para voltar à nave, use o balão de ação no ponto de pouso.
3. Aproxime-se do Cavaleiro no mirante e confirme para iniciar o confronto. O guerreiro aparece como **Iron Man** na lista de alvos.
4. Depois da vitória, o elmo se parte. A Unidade Zero revela o vínculo com Varmont, ouve a proposta de Vivi e foge com o **Fragmento da Areia**. O desfecho fica registrado para as próximas cenas. Volte pela vila e pela entrada até Cid. Na revisita, o mirante fica vazio.

## Reprodução no Hades

O gerador usa os exports locais de Cleyra e o campo da nave da **Ponte de Burmecia**. Com o Hades configurado, exporta os quatro campos, os bancos de texto da nave e de Cleyra e o ajuste da formação 922. Coloque o complemento acima de **OFioDaNevoaPonteBurmecia** no Memoria. A viagem depende do marco do Fragmento da Chuva do **Resgate em Burmecia**.

```powershell
python gerar_cleyra.py --stock <scripts_originais> --ponte-campo <campo-2850.txt> --ponte-textos <ponte_burmecia_textos.txt> --out <build> --hades <HadesWorkshop.exe> --hades-config <pasta-com-ScriptAPI-e-HadesWorkshop.conf> --game <pasta-do-FFIX-Steam>
```

| Campo | Caminho |
| --- | --- |
| 2850 · Nave de Cid | Desembarque em 1101/697 após a obtenção da chuva. |
| 1101 · Entrada de Cleyra | Avança para a vila em 1105/801. Volta à nave em 2850/694. |
| 1105 · Vila | Avança para o mirante em 1107/811. Volta à entrada em 1101/811. |
| 1107 · Mirante | Confronto e desfecho da areia. Volta à vila em 1105/816. |
