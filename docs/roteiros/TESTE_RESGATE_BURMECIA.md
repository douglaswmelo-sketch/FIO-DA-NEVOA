# Resgate em Burmecia

## Teste na Steam

1. Na saída da Caverna de Gelo, embarque com Cid e escolha **Descer em Burmecia**. Em um save que já está na cidade, comece no portão.
2. Após a conversa no portão, aproxime-se da passagem norte e confirme. Siga Freya pela rua principal até o pátio.
3. Aproxime-se do ferido, Narel, e confirme para ver Glin usar Cura. Depois, suba a escadaria leste indicada por Freya.
4. Entre pela passagem que Freya indicou e fale com o engenheiro. Confira o nome **Escavador Corrompido** na lista de alvos. A vitória dá acesso à memória do fragmento. Depois da cena, confira o **Fragmento da Chuva** nos itens-chave, junto do **Fragmento de Gelo**.
5. Volte pelo pátio e pela rua até o portão. A cena de Cura e a aquisição do fragmento ficam registradas para as revisitas. A saída sul volta para a nave de Cid.

A Cura da cena faz parte do resgate. O feitiço do menu e de batalha continua usando os MP de Glin. Freya guia o grupo em campo e permanece na cidade após o resgate.

## Compilação

O gerador usa os exports locais do jogo e os campos e textos da **Ponte de Burmecia**. O resultado para Steam inclui os campos 750, 751, 752 e 754, o banco 77, o Fragmento da Chuva e os ajustes de batalha. Dê ao novo complemento prioridade acima de **OFioDaNevoaPonteBurmecia**.

```powershell
python gerar_resgate.py --stock <scripts_originais> --ponte-campo <campo-750.txt> --ponte-textos <ponte_burmecia_textos.txt> --out <build> --hades <HadesWorkshop.exe> --hades-config <pasta-com-ScriptAPI-e-HadesWorkshop.conf> --game <pasta-do-FFIX-Steam> --ponte-asset <pasta-OFioDaNevoaPonteBurmecia>
```

| Campo | Caminho da missão |
| --- | --- |
| 750 · Portão | Passagem norte para 751/600. Saída sul para a nave. |
| 751 · Rua | Avança para 752/602. Volta a 750/602. |
| 752 · Pátio | Cena de Cura. Abre 754/603 e retorna à rua em 751/603. |
| 754 · Escavação | Batalha, memória e Fragmento da Chuva. Volta ao pátio em 752/605. |
