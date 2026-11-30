# O resgate de Zidane em Iifa

1. Após o colapso em Conde Petie, fale com Cid e escolha **Descer em Iifa**. No selo, fale com Eiko para ouvir a ressonância da Raiz.
2. Atravesse a trilha e desça pela galeria que se abriu. Quina leva Vivi e controla o percurso. Na sala do resgate, vá até a plataforma no fim do caminho e fale com Zidane.
3. Depois de encontrar Zidane, escolha **Enfrentar o Guardião**. É possível escolher **Preparar o grupo** e usar o menu antes da luta. O descanso do encontro repõe um mínimo de PV e PM uma vez. O alvo aparece como **Guardião de Iifa** na lista de batalha.
4. Após a vitória, Zidane segura a mão de Vivi enquanto Eiko aproxima o **Fragmento da Chuva** e o **Fragmento da Raiz**. Vivi acorda, volta ao grupo e assume o controle. A estabilização dá tempo a Vivi e mantém as peças no inventário.
5. Depois do pacto e da descoberta do padrão de Genoma, volte pelo mesmo caminho até a nave. Zidane está a salvo e fica fora do quarteto ativo enquanto recupera forças. Em revisitas, o Guardião fica vencido e a recuperação acontece uma vez.

O estado da fonte e do selo segue a edição de Conde Petie. O valor `13050` marca o preparo, `13045` a recuperação e `13049` a conversa que encerra o resgate. Antes de acordar, Vivi fica fora da batalha. Depois de acordar, o campo devolve o controle a ele e recompõe o quarteto com Quina, Eiko e Glin.

## Reprodução

Passe ao gerador o export stock de Iifa, a build anterior de Conde Petie, o `ato1_scripts.txt` do projeto e o `balanceamento_campos.txt` da Travessia. O complemento é carregado antes da edição de Conde Petie e das camadas do Ato 1. A loja de síntese recebe o comércio novo sobre o campo balanceado, com o baú de 250 gil. A revisão de texto lê a prioridade real do Memoria para copiar somente as frases que receberam alterações. As lojas da campanha usam catálogos próprios.

```powershell
python gerar_resgate_iifa.py --stock <scripts_originais> --conde-build <build_conde_iifa> --ato1-scripts <ato1_scripts.txt> --travessia-fields <balanceamento_campos.txt> --out <build> --hades <HadesWorkshop.exe> --hades-config <pasta-com-ScriptAPI-e-HadesWorkshop.conf> --game <pasta-do-FFIX-Steam>
```

O Hades reexporta dez campos e três bancos em sete idiomas. Os quatro campos de Iifa cobrem a ida e a volta. Os outros seis guardam os novos atendimentos de comércio. Os patches finais usam os complementos de batalha, os dois CSVs de comércio e os textos esparsos dos NPCs.
