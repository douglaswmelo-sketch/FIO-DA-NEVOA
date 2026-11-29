# Dali · o duelo com a Unidade Zero

## Caminho de teste

1. Siga o caminho pelo moinho, examine o registro com Eiko na oficina e desça às cápsulas. Use a válvula auxiliar para tirar o primeiro aluno.
2. Examine a porta no fim do corredor, escolha **Entrar no núcleo** e depois **Falar com a Unidade Zero**. Vivi combina um sinal com o grupo antes de entrar no duelo sozinho.
3. Use **Conversar** quando a barra de Vivi encher. A conversa passa pela aula das estrelas, pela sopa de Quina e por que Vivi se importa com os outros. O terceiro **Conversar** faz a Unidade Zero baixar a arma.
4. De volta ao campo, o quarteto se reúne. No **controle de emergência**, escolha **Desviar o ar para as cápsulas**. A cena mostra os alunos respondendo e indica o Coração da Âncora como próximo passo. A passagem de volta para a primeira sala continua acessível.

O duelo usa o curso normal do ATB. A opção **Conversar** ocupa a vaga de **Foco** no conjunto temporário de Vivi. A progressão de história depende da rendição da Unidade Zero. Se Vivi recuar ou perder, ele pode falar de novo com a Unidade Zero e tentar outra vez.

## Campos e estados

| Estado | Efeito |
| --- | --- |
| `13066` | Primeiro aluno livre na sala 402. Permite abrir a porta do fundo. |
| `13068` | Passagem para Dali 400 aberta. |
| `13069` | Unidade Zero deixou o grupo passar. |
| `13070` | O grupo estabilizou a linha dos alunos restantes. |
| `13071` | Resultado do comando no duelo atual. Zera a cada tentativa. |
| `13072` e `13073` | Primeiro e segundo assuntos de **Conversar**. Zeram a cada tentativa. |

A sala de produção entra em 400/736. O caminho de volta reentra em 402/737 junto da porta aberta. A formação 922 usa o padrão 0 da Unidade Zero. A definição de combate, a tabela de comandos e o script Memoria são partes do mesmo complemento.

## Montagem

```powershell
python gerar_duelo_dali.py --stock <scripts_originais> --dali-build <build_primeiro_resgate_dali> --out <build> --hades <HadesWorkshop.exe> --game <pasta_do_FFIX_Steam>
```

Ative o complemento acima de `OFioDaNevoaResgateDali` no Memoria. O gerador usa o Hades e o compilador do .NET Framework instalado no Windows. A DLL de diálogo fica na pasta do complemento e carrega com o nome `Memoria.Scripts.OFioDaNevoaDueloDali.dll`.

## Conferência

O Hades reexportou os dois campos e 29 caixas de texto em sete variantes. A malha foi conferida da entrada à Unidade Zero, ao controle e à saída. Os leitores do Memoria instalado aceitaram as tabelas, os textos do comando e o registro dos dois scripts de combate. O teste em jogo deve conferir as três trocas, a volta do menu normal e do quarteto, e o estado da porta e do controle nas revisitas.
