# Continuidade da campanha

A auditoria seguiu os eventos de campo que o Memoria dá prioridade na Steam, com `MergeScripts = 0`. A conferência distinguiu os personagens definidos no arquivo dos personagens efetivamente criados em cada fase. Nos baús, `250` é a referência ao personagem controlado. Na Caverna, o ator jogável herdou um nome interno de Zidane, mas usa o modelo de Vivi.

| Trecho | Resultado da revisão |
| --- | --- |
| Vila e Travessia | O baú da síntese continua com 250 gil e usa Vivi. As falas de descanso da hospedaria foram adaptadas. A Travessia registra as entradas da Vila e de Conde Petie no mapa-múndi e mantém os encontros aleatórios a pé. Voltar à Vila preserva a etapa da viagem. |
| Alexandria, Lindblum e Caverna de Gelo | A rota por Lindblum já abre as passagens congeladas antes da entrada. Se os eventos de degelo estiverem ativos, os campos 302, 303, 304 e 306 usam Vivi para fazer a magia em vez do elenco original. Os baús, o atalho da ponte e o moogle continuam acessíveis. A saída 311 oferece a nave de Cid e mantém a progressão registrada se o grupo voltar à Caverna. Na Vila, no campanário e na Caverna, o menu dos moogles mantém salvar e usar tenda. A cadeia de cartas original fica fora do menu da campanha. |
| Burmecia, Cleyra, Floresta, Conde Petie e Iifa | As regiões e os personagens usados pelas cenas antigas não são iniciados na rota auditada. Os quatro nomes antigos que ainda aparecem na lista de alvos de batalha estão na [matriz do Ato 2](AUDITORIA_ATO2.md). |
| Alexandria e Dali no Ato 3 | A retomada mantém Zidane como personagem controlado em Alexandria. Em Dali, recarregar o autosave da primeira entrada da Sala das Cápsulas repõe a entrada de Vivi, inclusive antes de a conversa inicial registrar o acesso. A volta da retomada de Alexandria conserva a conversa de Eiko. |
| Epílogo | A loja de armas e os moradores reabertos respondem ao estado da Vila. As interações herdadas de cartas no lago e na síntese deixam de apresentar as respostas antigas nesses estados. A cena final de Iifa permanece ligada ao epílogo. |

## Teste na Steam

1. Comece uma partida e visite a hospedaria, a síntese e o moogle da Vila. Confira o baú de síntese, o descanso e as opções de salvar e de tenda. No mapa-múndi, confira que Vivi pode retornar à Vila, partir novamente e entrar em Conde Petie. Os encontros continuam no trajeto.
2. Na Caverna de Gelo, abra os baús, examine o atalho da ponte e fale com o moogle. Na saída, confira as opções de ficar na Caverna e partir com Cid. Se algum ponto de degelo estiver disponível, confira que Vivi faz a magia e recupera o controle.
3. No Ato 2, confira o personagem controlado ao trocar de campos, inclusive ao voltar à Floresta e depois do colapso de Vivi em Conde Petie. A lista de alvos ainda pode usar os nomes antigos nos quatro encontros registrados.
4. Ao entrar pela primeira vez na Sala das Cápsulas, recarregue o salvamento automático. O controle deve voltar a Vivi na campanha. Depois da retomada de Alexandria, confira que o grupo volta à porta do núcleo e que a missão pode continuar.
5. No epílogo, fale com o mago da loja de armas e com Lume. O retorno de Iifa deve devolver o controle a Vivi.

## Compilação

Execute `gerar_revisao_campanha.py` com `--base` apontando para `mod_fonte/campos` e `--work` para as builds anteriores de PonteBurmecia, ProgressaoElenco, ResgateIifa, FechoHistoria e Travessia. `--hades` e `--game` fazem o Hades Workshop montar e validar o pacote em `--out`.
