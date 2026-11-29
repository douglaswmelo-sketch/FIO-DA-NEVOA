# Dali · Coração da Âncora

## Caminho de teste

1. Depois de fazer a Unidade Zero baixar a arma, use o controle de emergência para devolver o ar às cápsulas. Examine a passagem de manutenção e escolha **Entrar no Coração da Âncora**.
2. Fale com **Mikoto** e escolha **Aproximar a Raiz**. O registro projeta a última memória de Kuja e revela o que ele tentou fazer por Glin e pelos outros magos.
3. Fale com **Varmont** e escolha **Enfrentar Varmont**. A vitória desarma os quatro encaixes. O confronto é da equipe, com uma pausa disponível para preparar o grupo. O Duque tenta alimentar a armadura pelo dreno, e a Unidade Zero escolhe proteger as crianças.
4. No **Coração da Âncora**, escolha **Encaixar as cinco peças**. O estojo recuperado contém Gelo, Chuva, Areia e Montanha. A Raiz que Vivi levou à sala completa o circuito.
5. Escolha **Luz das Estrelas** para alimentar a matriz. Mikoto fecha o dreno e as últimas cápsulas se abrem. Os alunos ficam acessíveis no campo e também têm falas depois da libertação.

Os alunos ganham tempo para decidir pelo próprio vínculo. O julgamento de Varmont, a aplicação definitiva e o epílogo pertencem às cenas seguintes. O teste pode seguir pela volta ao núcleo e à nave, onde as falas correspondem à fase concluída.

## Estados e validação

| Estado | Efeito na campanha |
| --- | --- |
| `13069` e `13070` | A Unidade Zero baixou a arma e o núcleo devolveu o ar às cápsulas. O acesso ao Coração fica disponível em 400 → 401/738. |
| `13074` | A memória de Kuja foi vista. |
| `13075` | Varmont foi desarmado. Gelo, Chuva, Areia e Montanha estão no estojo de cena. |
| `13076` | As cinco peças estão alinhadas no circuito. |
| `13077` | As cápsulas estão abertas. Os alunos podem ser vistos em campo e as revisitas refletem a libertação. |
| `13085` | Glin recebeu o Manguito de Duas Linhas e o Fio de Mãos Dadas. |

O retorno aceita 400/739. Use um teste que cancele a leitura, um que adie o confronto e um que retorne depois de libertar as crianças. Verifique o prêmio de Glin na Caverna de Gelo e a mudança do estoque do intendente depois de Burmecia, Iifa e do ataque à Vila. Teste o par de Glin com uma e duas peças equipadas para perceber o bônus de PM.

## Montagem

```powershell
python gerar_coracao_ancora.py --stock <scripts_originais> --work <pasta_das_builds_da_campanha> --out <build> --hades <HadesWorkshop.exe> --game <pasta_steam_do_FFIX>
```

Coloque a nova camada acima de `OFioDaNevoaDueloDali` no Memoria. A montagem lê as versões compiláveis de cada etapa anterior, acrescenta os campos e textos e gera as tabelas autorais de itens. O compilador do .NET Framework produz uma DLL contextual para exibir Varmont em batalha e preservar a apresentação do duelo anterior.

O Hades reexportou 15 campos e 10 bancos em sete variantes. A conferência técnica percorreu os estados de campanha desde a abertura, a malha até Mikoto e a matriz, os resultados da batalha e a persistência dos alunos livres. O Memoria leu a formação, os equipamentos, as máscaras, os estoques, os bônus e as duas apresentações de batalha. A partida contínua e a legibilidade na tela ficam para o teste em jogo.
