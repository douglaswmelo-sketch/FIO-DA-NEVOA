# O Fio da Névoa (FFIX, Parte II)

O projeto tem três atos e um epílogo montados para teste no FFIX Steam com Memoria. A edição de teste segue do **Novo Jogo** na Vila dos Magos até o resgate em Dali, o julgamento e a cena final de Iifa.

- [Edição de teste da Steam](docs/EDICAO_TESTE_STEAM.md)
- [Fontes vigentes e reconstrução em outro PC](docs/RECONSTRUIR_EDICAO_STEAM.md)
- [Roteiro vigente da primeira partida](docs/roteiros/TESTE_CAMPANHA_COMPLETA.md)
- [Auditoria estrutural da campanha](docs/roteiros/AUDITORIA_CONTINUIDADE.md)

A documentação da primeira passagem de bastão registra a montagem inicial do Ato 1. As fontes finais seguem o manifesto da edição Steam e têm seu próprio guia de reconstrução.

1. **Este arquivo** (visão geral, regras, como trabalhar com o Douglas).
2. `docs/ESTADO_ATUAL_E_PENDENCIAS.md` (o que está pronto, o que falta testar, a fila de tarefas).
3. `docs/TECNICO_HADES_E_SCRIPTS.md` (como os scripts do jogo funcionam, armadilhas já descobertas).
4. `docs/COMO_IMPORTAR_NO_HADES.md` (passo a passo que o Douglas faz no PC dele).
5. `docs/PEDIDOS_DE_ARTE.md` (as artes que faltam, com tamanho, formato e prompt sugerido).
6. `docs/roteiros/` (a história inteira e os arcos já escritos).

---

## 1. O que é o projeto

"O Fio da Névoa" é uma continuação de **Final Fantasy IX** (versão Steam) feita como mod pelo Douglas.
A história é uma continuação alternativa que começa **cerca de um ano após o desaparecimento de Zidane em Iifa**. Vivi está vivo, começa a
"travar" (o corpo para sozinho, como um relógio parando) e descobre que existe a **Âncora**, um artefato
do Kuja que prende a alma ao corpo, quebrado em **cinco fragmentos** (gelo, chuva, areia, montanha, raiz).
O Vivi é o protagonista. Personagens novos: **Glin**, o mago branco (protótipo que o Kuja descartou,
encontrado congelado na Caverna de Gelo) e o **Duque Varmont**, conselheiro que manipula a Garnet e caça os
fragmentos. Também há o **Cavaleiro Sem Rosto**.

- História original completa: `docs/roteiros/Final_Fantasy_IX_O_Fio_da_Nevoa_historia_original.docx`
- Plano de ~20 horas em 3 atos: `docs/roteiros/PLANO_EXPANSAO_20H.md`
- Conteúdo novo (itens, cartas, comidas da Quina, eidolon, livros do Kuja): `docs/roteiros/CONTEUDO_NOVO_itens_cartas_comidas_eidolon_lore.md`

## 2. Ferramentas (no PC do Douglas, Windows)

| Ferramenta | Para quê | Onde |
|---|---|---|
| Final Fantasy IX Steam | O jogo | `E:\SteamLibrary\steamapps\common\FINAL FANTASY IX` |
| Memoria (build canary 2026-10-11) | Engine de mods; carrega a pasta do mod | Pasta do jogo, `Memoria.ini` |
| Hades Workshop 0.52 (HW) | Edita scripts de mapa, textos, mapa-múndi; gera o mod | `C:\Users\Douglas\Desktop\FFIX - PARTE II\HadesWorkshop` |
| Moguri Mod | Fundos em alta resolução (já instalado) | Pasta do jogo |
| Pasta do mod | O que o jogo carrega | `E:\...\FINAL FANTASY IX\OFioDaNevoa` |
| Pasta do projeto | Fontes, docs, .hws | `C:\Users\Douglas\Desktop\FFIX - PARTE II` (subpasta `mod_fonte`) |

O projeto Hades `O_Fio_da_Nevoa_v2.hws` pertence à montagem inicial. A edição vigente usa os insumos da cópia Steam e as fontes indicadas no [guia de reconstrução](docs/RECONSTRUIR_EDICAO_STEAM.md).

## 3. Como o trabalho funciona (o fluxo)

O Claude trabalhava assim, e o GPT deve seguir igual:

1. Editar os **scripts de mapa** (`mod_fonte/campos/field_N.txt`) e os **blocos de texto** (`mod_fonte/textos/bloco_N.txt`).
   Sempre por script Python (pasta `mod_fonte/geradores`), para dar para refazer.
2. Juntar tudo em dois arquivos com `mod_fonte/geradores/bundle.py`: `ato1_scripts.txt` e `ato1_textos.txt`
   (o bundle original lia de `mod/field_N_mod.txt`; ajuste os caminhos para `mod_fonte/campos/field_N.txt`).
3. Os geradores de cada etapa chamam o Hades Workshop para importar e conferir os campos e textos. Use `docs/COMO_IMPORTAR_NO_HADES.md` quando precisar reconstruir os arquivos iniciais manualmente.
4. A edição de teste conserva a ordem das camadas do Memoria. Depois da instalação, Douglas joga a rota e pode registrar o mapa, a última ação e o que aconteceu, com o log ou uma imagem quando ajudar.

Regra de ouro: **toda mudança só vale com a história nova**, ou seja, protegida por
`if ( General_ScenarioCounter >= 12000 )` (ou a fase certa). O jogo original tem que continuar funcionando.

## 4. Regras do Douglas (importante)

- Responder **sempre em português**.
- **Nunca usar travessão (—)** em textos escritos; usar vírgula ou pontuação comum. Vale também para as falas do jogo.
- Falas do jogo: português na língua "English (US)" do jogo, inglês na "English (UK)" (`#HW language us` = PT, `#HW language en` = EN).
- Ele testa quando tem tempo; quer o máximo adiantado entre um teste e outro, e um resumo curto do que testar.
- Ele não é programador: explicar em linguagem simples, sem jargão.
- Personagens não podem ser "descaracterizados" (estilo FFIX: aquarela pré-renderizada, personagens chibi).

## 5. Estado da campanha

O Ato 1 começa com Vivi sozinho no nível 12 e segue pela Travessia a Alexandria e ao despertar de Glin. O Ato 2 segue pelos fragmentos, pelo resgate em Iifa e pelo ataque à Vila. O Ato 3 fecha a operação em Alexandria, a libertação dos alunos de Dali e a escolha de Vivi. A campanha aguarda uma partida contínua para validar estados de save, dificuldade e legibilidade.

## 6. Mapa do repositório

```
README.md                         este arquivo
docs/
  EDICAO_TESTE_STEAM.md          guia da versão instalada e do pacote
  ESTADO_ATUAL_E_PENDENCIAS.md    registros históricos iniciais
  TECNICO_HADES_E_SCRIPTS.md      sintaxe dos scripts, variáveis, IDs, armadilhas
  COMO_IMPORTAR_NO_HADES.md       passo a passo do Douglas no HW
  PEDIDOS_DE_ARTE.md              artes que faltam (para o GPT gerar)
  PROGRESSO_historico.md          diário antigo do projeto (12/10 a 22/10)
  roteiros/                       história, plano de 20h, arcos, conteúdo novo, intro CGI
mod_fonte/
  edicao_vigente/                 manifesto das camadas e recursos finais
  textos/finais/                  diferenças dos textos finais por ID e camada
  geradores/consolidacao/         reconstrução e conferência da edição Steam
  ato1_scripts.txt / ato1_textos.txt   base do Ato 1 para o Hades
  campos/field_N.txt              campos de base, um por arquivo
  textos/bloco_N.txt              os 6 blocos de texto do mod
  geradores/*.py                  scripts Python que geraram as mudanças (txtlib.py foi reconstruído)
  mod_dados/                      BattlePatch.txt, ShopItems.csv, DictionaryPatch.txt
  mapa_mundi/mundo_vivi.txt       scripts do mapa-múndi 9000/9002 (Vivi como modelo)
glin_jogavel/StreamingAssets/     planilhas do Glin como personagem jogável (vaga do Blank)
artes/                            artes do Glin, referências do Vivi, prompts do Kling
mapas/250/                        teste de repintura do mapa 250 (Floresta Petrificada)
```
