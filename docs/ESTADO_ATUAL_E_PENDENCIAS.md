# Estado atual e pendências (28/11/2026)

## 1. A história do Ato 1, cena por cena, e onde está cada coisa

Contador da história (`General_ScenarioCounter`, "SC"). O jogo original termina abaixo de 12000; o mod usa 12000+.

| Fase (SC) | O que acontece | Mapas |
|---|---|---|
| Novo Jogo | Vivi sozinho, nível 12 (Flame Staff, Magus Hat, Leather Shirt, Fire/Blizzard/Thunder/Sleep) | 70 (abertura) |
| 12000 | Vila dos Magos: aula das estrelas (1462), cemitério e Mikoto (1453), vila livre, presentes, recados, minigames | 1450 a 1462 |
| 12000 → 12010 | Sair da vila ("Partir?"), **parada fixa 1** (o corpo trava na trilha), sai no mapa-múndi a pé | 1450 |
| 12010 | Mapa-múndi 9000 (sem transporte), Vivi anda até Conde Petie | mapa-múndi 9000 |
| 12010 → 12005 | Conde Petie: **PROVISÓRIO**, só narração ("escondeu na nave de carga", "Dias depois... Alexandria") | 1500 |
| 12005 | Alexandria em reconstrução, livre; 36 falas novas de NPC; loja ajustada; saída para o mapa bloqueada | 2450 a 2458 |
| 12005 | Ir ao castelo (beco 2453 ou doca 2458) leva à cozinha | 1810 (entrada 501) |
| 12005 | Cozinha (Quina e a pedra brilhante), quarto da Garnet, conselho do Duque, quarto de hóspedes, porto (Quina entra) | 1810, 1802, 1801, 1809, 1819 (entradas 501 a 505) |
| 12005 | Lindblum: Eiko e Cid, Eiko entra; Vivi e Quina entram andando | 2150 (entrada 506) |
| 12005 | Caverna de Gelo: entrada, exploração com o Vivi, Sopa Gelada (Quina aprende Frost), livro do Kuja com conversa | 300 a 307 |
| 12005 | Cascata: soldados + Cavaleiro Sem Rosto, batalha (provisória: Valsa Negra 1 + Sealion, `Battle(1,21)`) | 308 (entrada 508) |
| 12005 → 12060 | Fragmento de gelo, memória do Kuja, **Glin descongelado**, primeira lição com Vivi e entrada no grupo, escolha, "Fim do Ato 1 / Continua..." | 308 (entrada 509) |
| 12060 | Controle livre na caverna; saída para o mapa-múndi **bloqueada** com aviso (texto 177 do bloco 8) | 311 |

Níveis: Vivi 12, Quina entra no 13, Eiko no 14, Glin no 15. Equilíbrio da caverna em `mod_fonte/mod_dados/BattlePatch.txt`.

## 2. Situação dos testes

**Testado e funcionando (até 22/10):** vila, saída, Alexandria, cozinha/castelo, porto, Lindblum, entrada da caverna.

**Importado no HW e gerado no mod, MAS AINDA NÃO TESTADO pelo Douglas** (rodadas de 22/10 e 23/10):
1. Luzes da Névoa (cemitério 1452) não trava mais (faltava `InitObject(13,0)`).
2. Pular corda (2456): o próprio Vivi pula, sem Vivi duplicado.
3. Baú do telhado da vila (1457): Pão de Raiz, Quina aprende White Wind (bit 12849).
4. Cena da Eiko (2150): Vivi e Quina entram andando.
5. Quina com a animação parada certa (3228) nos 6 mapas onde aparece.
6. Caverna: cenas do Disco 1 marcadas como vistas (bits 3458 a 3463); Sopa Gelada (bit 12848); livro do Kuja (bit 12832).
7. Fim do Ato 1: cena do Glin roda (faltava `return` depois do `Field(308)`).
8. Saída da vila → parada fixa → mapa-múndi 9000 → Conde Petie → Alexandria. **Maior risco: o modelo do Vivi
   no mapa-múndi** (nunca foi visto no jogo; pode aparecer com tamanho errado ou como Zidane).
9. Proteção de som ambiente antes de todo `Field()` (erro "Error Env Play() Slot=0").

**Primeira lição do Glin:** depois de derrotar o Cavaleiro na cascata, avançar a conversa até Glin dizer “Eu gosto. Obrigado, Vivi.” A lição vem antes do comentário da Eiko sobre o fragmento. A compilação no Hades foi verificada. O ritmo, a posição dos atores e a retomada da conversa ainda aguardam teste no jogo.

Para gerar os arquivos de importação, execute na raiz do repositório:

```sh
python mod_fonte/geradores/licao_glin.py --scripts mod_fonte/campos/field_308.txt --textos mod_fonte/textos/bloco_8.txt --out build/licao_glin
```

O gerador também aceita os exports completos `ato1_scripts.txt` e `ato1_textos.txt`. Importe primeiro `licao_glin_textos.txt`, depois `licao_glin_campos.txt` no Hades. Para Steam, exporte o campo 308 e o bloco de texto 8 como um mod separado e coloque-o acima de `OFioDaNevoa` no Memoria. As falas novas usam português no idioma US e inglês nos seis restantes. As falas da caverna já instaladas vêm dos mods de base.

**Antes de testar:** fechar e abrir o jogo; carregar um save de antes da Caverna de Gelo (ou um Novo Jogo).

## 3. Bugs conhecidos ainda abertos

- Mapa-múndi: se o Vivi aparecer como Zidane, a troca de modelo em `mundo_vivi.txt` (mapas 9000/9002) não pegou.
  Plano B: `DictionaryPatch` trocando o modelo 310 (World Zidane), mas isso é global (atrapalha quando o Zidane voltar).
- Mapas que não foram "vivificados" mostram o modelo original do jogador (Zidane/Garnet). Ex.: Dali, Conde Petie.
  Por isso a saída da caverna no fim do Ato 1 está bloqueada.
- `luzes.py` está desatualizado: o 1452 recebeu edições à mão depois (InitObject e ordem da narração).
  Não rodar o luzes.py de novo sem conferir.
- Glin em batalha usa o modelo do Vivi; no menu aparece o rosto do Blank (faltam artes, ver PEDIDOS_DE_ARTE.md).
- Falas da Ruby em Alexandria (bloco 946, IDs 241+) não foram reescritas: a numeração do bloco muda ali (IDs só do japonês).

## 4. Fila de tarefas (em ordem)

1. **Esperar o teste do Douglas** da rodada atual e corrigir o que aparecer.
2. **A Travessia do Vivi** (`docs/roteiros/ROTEIRO_A_Travessia_do_Vivi.md`), decisões já tomadas pelo Douglas:
   travessia escondido numa nave de carga dos anões (só cutscene, o jogador não pilota), e as paradas do Vivi
   são **cenas fixas** (não aleatórias). Falta:
   - Conde Petie com o Vivi como jogador (no 1500 o jogador ainda é o Zidane; copiar o método dos mapas da vila:
     `SetModel(8, ...)` e animações do Vivi no lugar do Zidane quando SC está na fase da viagem).
   - Parada 2: Vivi trava na ponte de Conde Petie, acorda à noite cercado de anões achando que é estátua ("Rally-ho!").
   - Parada 3: porão da nave de carga (usar os mapas Cargo Ship 500 a 507, bloco de texto 63): ele trava escondido,
     acorda com a nave pousada, operários descarregando, quase é esmagado, foge pelo cais.
   - Trocar a narração provisória do 1500 pela sequência real e terminar em `Field(2450)` com SC = 12005 e entrada 201.
3. Batalha própria do **Cavaleiro Sem Rosto** (hoje é a Valsa Negra 1).
4. Glin completo: retrato do menu e textura de batalha (depende das artes).
5. Conteúdo do Ato 1 que ainda cabe: mais comidas da Quina, livros do Kuja (nº 2 e nº 3 na vila/Alexandria),
   cadeia de cartas dos moogles (Mognet), lojas de itens/síntese de Alexandria.
6. **Ato 2**: arco "A Floresta Que Dorme" (`docs/roteiros/ROTEIRO_A_Floresta_Que_Dorme.md`), quest do teatro com
   o Vivi (`REMASTER_mapas_modelos_e_quest_do_teatro.md`), arco do Glin (`ROTEIRO_Glin_Ato2_e_SQ3.md`).
7. Remaster visual: repintura dos mapas, baús novos, texturas em alta.
8. CGIs (lista em `PROGRESSO_historico.md`, seção "CGIs PARA CRIACAO FUTURA"). Ficam para o fim.

## 5. Variáveis salvas do mod (não reutilizar)

Faixa reservada: `VARL_GenBool_12800` a `12863` (o jogo original usa no máximo o bit 8711).

| Bits | Uso |
|---|---|
| 12800 a 12802 | Presentes de despedida (Nº 24, Nº 56, Nº 288) |
| 12803 a 12811 | Três recados da vila (aceito / pegou / feito) |
| 12812 a 12814 | Prêmios do minigame Luzes da Névoa |
| 12816 a 12831 | Recorde do minigame (`VARL_GenUInt16_1602`) |
| 12832 a 12847 | Livros/páginas do Kuja (12832 = página 1 "A Âncora", lida) |
| 12848 a 12863 | Pratos da Quina (12848 = Sopa Gelada/Frost, 12849 = Pão de Raiz/White Wind) |

Bits do jogo original que o mod liga de propósito: 3458 a 3463 (eventos do Disco 1 na caverna já vistos).

## 6. Textos do mod (blocos e IDs usados)

| Bloco | Lugar | IDs do mod |
|---|---|---|
| 37 | Vila dos Magos | 52, 53, 137, 247 a 261, 268, 291 a 298, 339 a 353, 362 a 371, 385, 386, 467 a 487 |
| 88 | Castelo de Alexandria | 121 a 144, 189 a 200 |
| 943 | Lindblum | 515 a 526 |
| 8 | Caverna de Gelo | 110 a 177 (164 a 176 = livro do Kuja e conversa; 177 = aviso de fim do ato) e 214 a 227 (primeira lição de Glin) |
| 32 | Conde Petie | 9, 54, 55 (narração provisória da viagem) |
| 946 | Alexandria Disco 4 | 123 a 237 (falas de NPC) |

IDs que ainda dá para reaproveitar: bloco 8, 178 a 182 (cena do nome da Garnet, Disco 1, que não toca no Ato 1);
bloco 32, 0 a 2 e 49 a 53 (Stiltzkin, só se ele não aparecer); bloco 37, poucos (conferir antes).
Para achar IDs livres: listar os IDs do bloco que nenhum `Window...( x, y, ID )` dos mapas daquele bloco usa.
