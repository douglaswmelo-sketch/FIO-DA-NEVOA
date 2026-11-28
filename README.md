# O Fio da Névoa (FFIX, Parte II): passagem de bastão para o GPT

Este repositório é tudo que existe do projeto até 28/11/2026. Foi montado pelo Claude para que o
ChatGPT (ou o Codex) continue o trabalho do ponto exato onde parou. Leia nesta ordem:

1. **Este arquivo** (visão geral, regras, como trabalhar com o Douglas).
2. `docs/ESTADO_ATUAL_E_PENDENCIAS.md` (o que está pronto, o que falta testar, a fila de tarefas).
3. `docs/TECNICO_HADES_E_SCRIPTS.md` (como os scripts do jogo funcionam, armadilhas já descobertas).
4. `docs/COMO_IMPORTAR_NO_HADES.md` (passo a passo que o Douglas faz no PC dele).
5. `docs/PEDIDOS_DE_ARTE.md` (as artes que faltam, com tamanho, formato e prompt sugerido).
6. `docs/roteiros/` (a história inteira e os arcos já escritos).

---

## 1. O que é o projeto

"O Fio da Névoa" é uma continuação de **Final Fantasy IX** (versão Steam) feita como mod pelo Douglas.
A história se passa **um ano depois do final do jogo**: o Zidane sumiu, o Vivi está vivo mas começa a
"travar" (o corpo para sozinho, como um relógio parando), e descobre que existe a **Âncora**, um artefato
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

O arquivo de projeto do HW é `mod_fonte\O_Fio_da_Nevoa_v2.hws` (textos + mapas-múndi + mapas). Ele **não está
neste repositório** (é binário e grande); fica no PC do Douglas. Os textos e scripts dele estão aqui em texto puro.

## 3. Como o trabalho funciona (o fluxo)

O Claude trabalhava assim, e o GPT deve seguir igual:

1. Editar os **scripts de mapa** (`mod_fonte/campos/field_N.txt`) e os **blocos de texto** (`mod_fonte/textos/bloco_N.txt`).
   Sempre por script Python (pasta `mod_fonte/geradores`), para dar para refazer.
2. Juntar tudo em dois arquivos com `mod_fonte/geradores/bundle.py`: `ato1_scripts.txt` e `ato1_textos.txt`
   (o bundle original lia de `mod/field_N_mod.txt`; ajuste os caminhos para `mod_fonte/campos/field_N.txt`).
3. O **Douglas** importa esses dois arquivos no Hades Workshop, salva o mod e testa no jogo
   (passo a passo em `docs/COMO_IMPORTAR_NO_HADES.md`). O Claude fazia isso controlando o PC dele; o GPT não consegue,
   então o Douglas faz. Peça para ele mandar o **log de erros** do HW e **prints** do jogo.
4. Depois do teste, o Douglas manda prints e descreve os bugs. Corrigir e repetir.

Regra de ouro: **toda mudança só vale com a história nova**, ou seja, protegida por
`if ( General_ScenarioCounter >= 12000 )` (ou a fase certa). O jogo original tem que continuar funcionando.

## 4. Regras do Douglas (importante)

- Responder **sempre em português**.
- **Nunca usar travessão (—)** em textos escritos; usar vírgula ou pontuação comum. Vale também para as falas do jogo.
- Falas do jogo: português na língua "English (US)" do jogo, inglês na "English (UK)" (`#HW language us` = PT, `#HW language en` = EN).
- Ele testa quando tem tempo; quer o máximo adiantado entre um teste e outro, e um resumo curto do que testar.
- Ele não é programador: explicar em linguagem simples, sem jargão.
- Personagens não podem ser "descaracterizados" (estilo FFIX: aquarela pré-renderizada, personagens chibi).

### Tom da história de Vivi

- Os travamentos têm consequências concretas. Uma cena pode tomar tempo de Vivi, outra pode colocá-lo em perigo e outra pode fazê-lo depender de alguém.
- O humor vem dos personagens, do cotidiano e das situações em que eles se metem. O grupo trata o medo de Vivi com cuidado.
- Em diálogos e missões reflexivas, dê ao jogador algo para observar, decidir ou fazer. Vivi ensina Glin a observar e a escolher. Com o tempo, Glin toma suas próprias decisões e Vivi aceita aprender com ele.

## 5. Estado em uma frase

O **Ato 1** está quase inteiro montado e importado (vila dos magos, Alexandria, Lindblum, Caverna de Gelo, Glin,
fim do ato). Falta o Douglas testar a última rodada de correções e a **viagem solo do Vivi até Alexandria**
(vila, mapa-múndi, Conde Petie, nave de carga e cais), já compilada para o teste em jogo.
Detalhes em `docs/ESTADO_ATUAL_E_PENDENCIAS.md`.

## 6. Mapa do repositório

```
README.md                         este arquivo
docs/
  ESTADO_ATUAL_E_PENDENCIAS.md    o que está pronto, testado, pendente; fila de tarefas
  TECNICO_HADES_E_SCRIPTS.md      sintaxe dos scripts, variáveis, IDs, armadilhas
  COMO_IMPORTAR_NO_HADES.md       passo a passo do Douglas no HW
  PEDIDOS_DE_ARTE.md              artes que faltam (para o GPT gerar)
  PROGRESSO_historico.md          diário antigo do projeto (12/10 a 22/10)
  roteiros/                       história, plano de 20h, arcos, conteúdo novo, intro CGI
mod_fonte/
  ato1_scripts.txt / ato1_textos.txt   pacote ATUAL importado no HW (23/10/2026)
  campos/field_N.txt              os 43 mapas do mod, um por arquivo (divididos do pacote)
  textos/bloco_N.txt              os 6 blocos de texto do mod
  geradores/*.py                  scripts Python que geraram as mudanças (txtlib.py foi reconstruído)
  mod_dados/                      BattlePatch.txt, ShopItems.csv, DictionaryPatch.txt
  mapa_mundi/mundo_vivi.txt       scripts do mapa-múndi 9000/9002 (Vivi como modelo)
glin_jogavel/StreamingAssets/     planilhas do Glin como personagem jogável (vaga do Blank)
artes/                            artes do Glin, referências do Vivi, prompts do Kling
mapas/250/                        teste de repintura do mapa 250 (Floresta Petrificada)
```
