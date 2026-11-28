# O Fio da Névoa: remaster visual, mapas novos e a quest do teatro (22/10/2026)

## 1. O que já temos
- O **Moguri Mod** já está instalado no seu jogo (aparece na lista de mods do Memoria): os fundos originais já são
  as versões redesenhadas/ampliadas por IA do Moguri. Então o "remaster" que falta é: **nossos mapas** (novos ou
  repintados), **modelos** e **objetos** (baús, lanternas etc.).
- Pipeline de modelo próprio já funciona: o Glin é um FBX nosso carregado pelo Memoria
  (`OFioDaNevoa\StreamingAssets\Assets\Resources\Models\2\662\`).
- O Hades Workshop tem três ferramentas que vamos usar: **Unity Assets Viewer** (exporta modelos/texturas do jogo),
  **Background Editor** (camadas dos fundos) e **Import/Export Geometry** (o chão invisível dos mapas).

## 2. Mapas
| Nível | O que é | Trabalho |
|---|---|---|
| Repintura | Mesmo chão e câmera, pintura nova (ex.: Floresta Petrificada restaurada) | Baixo: exportar camadas, repintar com IA, reimportar |
| Mapa modificado | Repintura + chão editado no Blender (passagens, áreas novas) | Médio |
| Mapa 100% novo | Cena 3D no Blender, fundo renderizado no ângulo da câmera, chão tirado do mesmo 3D, ID novo pelo Memoria (`FieldScene` no DictionaryPatch) | Alto |

**Primeiros candidatos:**
1. Floresta Petrificada restaurada (repintura) para o arco do Glin.
2. Vila dos Magos à noite com lanternas (repintura) para as Luzes da Névoa.
3. Cais de carga de Conde Petie (mapa novo) para a viagem do Vivi.
4. Porão da nave de carga (mapa novo, pequeno: bom primeiro teste de mapa 100% novo).

**Estilo:** pintura no traço do FFIX (aquarela/gouache pré-renderizada, cores quentes), em alta resolução como o Moguri.
A IA gera a pintura a partir de um render "cinza" do nosso 3D (mesma perspectiva), assim o fundo bate com o chão.

## 3. Modelos ("menos quadrados")
O jogo usa modelos de poucos polígonos com texturas pequenas. Caminho por etapas, sempre testando no jogo:
1. **Texturas em alta resolução** (ampliar por IA e repintar detalhes). Barato e já melhora muito.
2. **Suavizar a malha** no Blender (subdivisão + ajuste de pesos dos ossos), mantendo o esqueleto original
   para as animações continuarem funcionando. Teste em 1 modelo antes de fazer o resto.
3. **Modelos refeitos** só para os principais do nosso enredo (Vivi, Glin, Quina, Eiko, Varmont, Cavaleiro Sem Rosto).

**Baús novos:** o baú precisa manter os ossos da animação de abrir. Plano: exportar o baú original pelo
Unity Assets Viewer (arquivos `models/1/...`, "accessory model"), refazer a malha e a textura no Blender
em cima do mesmo esqueleto, e colocar como modelo do mod. Três temas: baú de madeira dos magos (vila),
baú de gelo (Caverna), baú de cozinha da Quina (comidas especiais).

**Risco:** modelos com muitos polígonos e texturas grandes podem pesar no jogo; vamos medir em cada teste.

## 4. Quest do teatro: "O Grande Mago" (Mini-Teatro de Alexandria)
- **Gancho:** a Ruby está montando uma peça nova, mas o Lowell largou o papel principal ("este teatro é pequeno demais
  para o meu talento"). A Ashley vê o Vivi passando: "O mago de verdade do maior herói de Alexandria!"
- **A peça:** paródia de "Eu Quero Ser Seu Canário" com magos: o Vivi faz o papel do Grande Mago que tem que
  salvar a princesa (a Ruby, exagerada como sempre) do terrível Rei Dragão (o Lowell, que volta com ciúme no meio da peça).
- **Como se joga:** como a peça do começo do FFIX, mas com o Vivi:
  - **Escolha das falas:** em cada cena, 3 opções (heroica, tímida, engraçada). A plateia reage, um "medidor de aplausos"
    sobe ou desce.
  - **Momento do Fogo:** no clímax, o Vivi tem que lançar Fogo "de mentira" (só faíscas) no tempo certo,
    usando o mesmo sistema das Luzes da Névoa. Se exagerar, queima o cenário (final cômico alternativo).
  - **O Vivi trava no palco:** uma cena em que ele trava de verdade no meio da fala; a Ruby improvisa
    ("O Grande Mago está... meditando!") e a plateia acha que é parte da peça. Momento engraçado e triste ao mesmo tempo.
- **Finais:** aplauso total (prêmio melhor), plateia rindo (prêmio médio), cenário pegando fogo (prêmio de consolação + fala da Ruby).
- **Prêmios:** carta nova "Vivi no Palco", acessório "Capa de Cena" (ensina uma habilidade de distração), e o Mini-Teatro
  passa a ter a peça em cartaz: os NPCs de Alexandria comentam a apresentação do Vivi.
- **Técnico:** Mini-Teatro de Alexandria (mapa 2457). Usa escolhas de diálogo (já usamos), animações do Vivi e da Ruby
  que existem no jogo, contador de aplausos em variável e os bits salvos da nossa faixa. A Ruby tem textos de numeração
  diferente no bloco de Alexandria; antes vou mapear esses IDs.

## 5. Ordem sugerida
1. Teste de repintura (Floresta Petrificada) e teste de mapa novo pequeno (porão da nave).
2. Teste de modelo: exportar o baú, refazer e ver no jogo.
3. Quest do teatro.
4. Texturas em alta resolução dos personagens do grupo.
