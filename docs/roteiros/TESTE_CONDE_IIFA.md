# Da fonte de Conde Petie à Árvore de Iifa

1. Receba o **Fragmento da Raiz** de Ygg, volte pela margem e embarque na nave. Fale com Cid e escolha **Descer em Conde Petie**.
2. Atravesse o portão e o corredor do mercado em direção à nascente. O anão explica o que aconteceu. Examine o barril rachado para retirá-lo e fechar o canal.
3. Volte pela trilha em direção ao corredor. Vivi desaba quando o grupo sai da nascente. Quina assume o controle e Vivi fica fora do grupo ativo enquanto estiver inconsciente.
4. Volte ao ponto de pouso, confirme o balão da nave e escolha **Descer em Iifa** com Cid. Fale com Eiko junto ao selo para usar a ressonância do Fragmento da Raiz. Atravesse para a trilha entre as raízes. O trecho chega ao começo da busca. Para embarcar de novo, volte ao lado externo de Iifa.

## Reprodução no Hades

O gerador combina a nave da edição da Floresta, o campo e os textos dos guardas da Travessia e os mapas originais de Conde Petie e Iifa. O pacote novo fica acima de **OFioDaNevoaFlorestaAto2** no Memoria.

```powershell
python gerar_conde_iifa.py --stock <scripts_originais> --floresta-campo <campo-2850.txt> --floresta-textos <floresta_ato2_textos.txt> --guardas-campos <guardas_campos.txt> --guardas-textos <guardas_textos.txt> --out <build> --hades <HadesWorkshop.exe> --hades-config <pasta-com-ScriptAPI-e-HadesWorkshop.conf> --game <pasta-do-FFIX-Steam>
```

| Campo | Caminho |
| --- | --- |
| 2850 · Nave | 1500/699 após Ygg. 1650/706 após o colapso. |
| 1500 · Portão | 1501/3 para o mercado. Balão de volta em 2850/694. |
| 1501 · Mercado | 1507/4 para a nascente. Volta a 1500/4. |
| 1507 · Nascente | Limpeza do canal e colapso na saída para 1501/12. |
| 1650 · Selo de Iifa | 1651/4 depois da ressonância ou volta à nave. |
| 1651 · Trilha | Exploração inicial. Volta ao selo em 1650/5. |
