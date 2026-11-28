# O Fio da Nevoa - progresso (12/10/2026)

## Pronto e testado
- Memoria canary (11/10/2026) instalado. O Hades Workshop 0.52 exige essa versao.
- Mod em E:\...\FINAL FANTASY IX\OFioDaNevoa, primeiro na lista do Memoria.ini.
- Idioma: English (US) = portugues, English (UK) = ingles (so as falas do mod).
- Novo Jogo -> Vivi sozinho, nivel 30, magias basicas, contador da historia pos-jogo.
- Ato 1: Cena 1 (aula das estrelas, mapa 1462), 1b e 2 (cemiterio + Mikoto, 1453),
  Cena 3 (partida, 1450, entrada 500). Travamento escurece o Vivi.

## Montado, AINDA NAO TESTADO (12/10/2026, enquanto o Douglas estava fora)
- Cena 4a cozinha (1810, entrada 501), 4b quarto da Garnet (1802, entrada 502).
- Cena 5 conselho com o Duque Varmont (1801, entrada 503), 5b quarto de hospedes (1809, 504).
- Cena 6 porto, Quina entra no grupo nivel 30 (1819, entrada 505).
- Cena 7 Lindblum, Eiko e Cid, Eiko entra no grupo nivel 30 (2150, entrada 506).
- Cena 8a Caverna de Gelo, entrada (300, entrada 507). Depois o mapa recarrega e o
  jogador explora a caverna normalmente, controlando o Vivi.
- Em todos os mapas da caverna (300 a 312) o personagem controlado virou o Vivi.
  Se alguma animacao especial do Zidane aparecer quebrada, e por causa disso.
- Ao sair do mapa 307 para a cascata, o jogo vai para o mapa 308 com entrada 508:
  Cena 8b (soldados + Cavaleiro Sem Rosto) e batalha.
- Batalha provisoria: Battle(1,21), a da Valsa Negra 1 + Sealion do jogo original.
  Depois da batalha: mapa 308 entrada 509, Cena 8c (fragmento, memoria do Kuja,
  Glin descongelado) e Cena 9 (a escolha). Termina com "Fim do Ato 1 / Continua...".
- O Glin entra no grupo no fim da Cena 8c (nivel 30). Depois de "Continua..." o jogo
  NAO volta ao titulo: leva para a saida da caverna (311) com controle livre, para testar
  o Glin em batalha e no menu. Contador da historia vira 12010 para a cena nao repetir.

## Glin jogavel (montado, nao testado)
- Usa a vaga do Blank (no script e o personagem 11; nas planilhas e o ID 10).
- Arquivos em OFioDaNevoa\StreamingAssets\Data (copia em mod_fonte\glin_data):
  Characters\CharacterParameters.csv, BaseStats.csv, DefaultEquipment.csv, CommandSets.csv,
  Characters\Abilities\Blank1.csv (lista de magias do Glin), Items\ItemEquipPatch.txt.
- Comandos: Magia Branca (lista da Eiko, sem Holy na lista de aprendizado) e Foco.
  Equipamento: o mesmo da Garnet (bastoes, raquetes, chapeus, robes).
- Em batalha ainda aparece com o modelo do Vivi; no menu ainda aparece o rosto do Blank.
  Proximos: textura de batalha (modelo Battle Vivi recolorido) e retrato do menu.
- Se o Hades Workshop apagar esses arquivos ao gerar o mod, copiar de novo de mod_fonte\glin_data.

## Arquivos-fonte (mod_fonte)
- ato1_scripts.txt / ato1_textos.txt: importar no Hades Workshop
  (Batch > Import Texts, depois Import Field Scripts; carregar World Map e Fields antes).
- O_Fio_da_Nevoa.hws: salvar com File > Save Mod; gerar com Save Steam Mod
  (Spreadsheets Memoria + Raw Assets) na pasta OFioDaNevoa.
- Textos do mod usam o bloco 37 (vila, IDs 291-298, 339-353, 362-371),
  o bloco 88 (castelo, IDs 121-144, 189-200), o bloco 943 (Lindblum, IDs 515-526)
  e o bloco 8 (Caverna de Gelo, IDs 110-158; livres 159-183).
- Codigos de entrada do mod: 500 a 509 (ver lista acima).
- Geradores (pasta mod_fonte\geradores): mkscene.py, txtlib.py, cena8.py,
  cena8_txt.py, cena7_txt.py, bundle.py.

## Mago branco (em andamento)
- Ideia: protótipo com a Ancora verdadeira, so magia branca. Kuja o descartou.
  Regra: fragmento externo = magia negra continua (Varmont, Irmao);
  Ancora fundida = vida longa, sem magia negra (mago branco, Vivi no final).
- Modelo: copia do Vivi com textura branca em
  OFioDaNevoa\StreamingAssets\Assets\Resources\Models\2\662\ (662.fbx + 8_0.png + 8_1.png).
  Usa o numero 662 (variante ViviB, so usada em Memoria e no final original).
- DictionaryPatch.txt: 3DModel 662 GEO_MAIN_F0_WHM
- TESTE pendente: no mapa 1462 o "Aluno 2" passa a usar SetModel(662,61)
  (ato1_scripts.txt ja contem isso). Falta importar e gerar o mod.

## FASES DO CONTADOR DA HISTORIA (ScenarioCounter), definido em 21/10/2026
- 12000: vila dos magos (abertura e vila livre)
- 12005: saiu da vila (hoje vai direto para a cozinha de Alexandria; depois: viagem e Conde Petie)
- 12060: depois da cena do Glin (fim do Ato 1)
- Faixa livre para fases novas: 12001 a 12099 (o jogo original so testa ">12000" nos mapas do final).

## Mudancas de 21/10/2026 (ainda nao importadas no Hades)
- Vivi comeca no nivel 12 (Flame Staff, Magus Hat, Leather Shirt, Fire/Blizzard/Thunder/Sleep).
  Quina entra no 13, Eiko no 14, Glin no 15.
- Depois da Mikoto a vila fica livre. Sair da vila pergunta "Partir?". Vivi controlado em todos os mapas da vila.
- Falas novas dos magos da vila (textos 467 a 483, bloco 37), coerentes com o pos-final.
- Caverna: checagens trocadas de 12000 para 12005 (mapa 307) e fim da cena 9 marca 12060.

## ONDE PARAMOS (15/10/2026)
- Testado pelo Douglas ate a entrada da Caverna de Gelo: vila, Alexandria, porto, Lindblum funcionam.
- Corrigido nos scripts, mas AINDA NAO importado no Hades:
  mapa 300 (entrada da caverna). O contador da historia pos-jogo fechava a caverna.
  Agora a passagem abre (e o Moogle aparece) e a saida para o mapa-mundi fica fechada ate a cena do Glin.
- Para aplicar: tirar a pasta OFioDaNevoa\StreamingAssets\assets\resources\Models da pasta do mod,
  abrir o Hades (sem administrador), abrir FF9_Launcher, carregar World Map e Fields,
  File > Open Mod > mod_fonte\O_Fio_da_Nevoa_v2.hws, Batch > Import Field Scripts > mod_fonte\partes\t_300.txt,
  Save Mod (v2), Save Steam Mod em OFioDaNevoa, depois devolver a pasta Models.
- Proximo teste: caverna inteira, cena do Cavaleiro, cena do Glin, Glin no grupo e no menu.
- Fontes de todos os mapas e textos do mod: mod_fonte\campos. Geradores: mod_fonte\geradores.

## Problemas resolvidos em 12/10/2026 (noite)
- O Hades fechava ao importar scripts por DOIS motivos:
  1. A pasta OFioDaNevoa\StreamingAssets\Assets (modelo do Glin) dentro da pasta do mod.
     Antes de importar scripts no Hades, tirar Assets (e Data) da pasta do mod e devolver depois.
  2. Entradas novas num mapa precisam ter o numero logo depois da ultima entrada existente
     (contando as entradas PC na sequencia). No 1802 eram 10 e 11, e nao 15/16.
- Mod salvo como mod_fonte\O_Fio_da_Nevoa_v2.hws (textos + mapas). O antigo ficou como backup.
- O Hades precisa abrir SEM "executar como administrador", senao o Claude nao consegue clicar nele.

## Problema resolvido
- Hades Workshop fechava ao importar scripts: a pasta HadesWorkshopAssets
  (export do Unity Assets Viewer) estava dentro da pasta do jogo.
  Nunca exportar para dentro da pasta do jogo; ela agora fica em FFIX - PARTE II.

## Proximos passos
1. Reimportar ato1_textos + ato1_scripts, salvar .hws, gerar mod.
   Conferir se o DictionaryPatch.txt continua na pasta OFioDaNevoa depois do Save Steam Mod.
2. Testar o Glin no lugar do Aluno 2 e as cenas 4 a 9 seguidas.
3. Batalha propria do Cavaleiro Sem Rosto (hoje e a Valsa Negra 1).
4. Mago branco como personagem jogavel (CharacterParameters, BattleParameters,
   modelo de batalha "Battle Vivi" 5415 recolorido). Referencia: Playable Character Pack.

## Glin (o mago branco) - decidido em 12/10/2026
- Nome: Glin.
- Encontrado congelado na Caverna de Gelo (Ato 1, Cena 8), junto do primeiro fragmento.
- Personalidade: ainda mais bondoso que o Vivi. Nunca teve contato com nada nem ninguem.
  Nao sabe nada do mundo nem da propria historia; so sabe que ficou preso o tempo todo.
  Aprende com o Vivi como tudo funciona (o Vivi vira o "professor" antes do epilogo).

## Ideias futuras (do Douglas)
- Quests na floresta petrificada (Floresta Maligna, Disco 1): salvar a floresta.
- Mini-games simples com o Vivi, no estilo do pular corda de Alexandria.
- Cenas engracadas: o Vivi trava numa cidade e tem os itens roubados;
  o grupo investiga e acha o culpado para recuperar.

## Artes do Glin (pasta artes)
- glin_retratos.png: 3 retratos (usar o grande, da esquerda, para o rosto do menu).
- glin_conceito.png: frente e costas. Paleta: creme, bege, vermelho, marrom, preto.
- Ajustar a textura do modelo para combinar: casaco creme com triangulos vermelhos
  na barra e nas mangas, faixa vermelha no chapeu com flor, luvas e botas marrons.

## CGIs PARA CRIACAO FUTURA (decidido em 21/10/2026)
Os videos ficam para depois: nos planos gratis das IAs nao da para gerar, e mesmo pagando vai exigir
muito teste. Por enquanto o jogo segue sem eles; cada ponto abaixo e onde um video entra no futuro.
Enquanto nao existir o video, a cena acontece normal dentro do jogo.

| CGI | Onde entra | Situacao |
|---|---|---|
| Intro (~30 s) | Ao escolher Novo Jogo, antes do mapa 70 | Roteiro pronto (intro\INTRO_CGI_roteiro_completo.pdf) e prompts do Kling prontos (intro\kling\PROMPTS_KLING.txt + ref_vivi.png + ref_glin.png) |
| O Glin despertando | Fim da Caverna de Gelo (mapa 308) | So ideia, falta roteiro |
| Partida da nave de carga | Conde Petie, embarque para Alexandria | So ideia, falta roteiro |
| Volta do Zidane | Ato 2, Iifa | So ideia, falta roteiro |
| Glin despetrificando a floresta | Ato 2, fim do arco "A Floresta Que Dorme" | Roteiro da cena pronto (ROTEIRO_A_Floresta_Que_Dorme.md, secao 6) |
| Final / epilogo | Ato 3 | So ideia, falta roteiro |

Tecnica: o video vira StreamingAssets\ma\FMVxxx.bytes (como o MoguriVideo) no lugar de um FMV que a
nossa historia nao usa, e o script do mapa chama o video. Versao PT e EN pelo comando por idioma do Hades.
Ferramentas testadas: Runway (recusou o roteiro; o agente pede plano pago), Kling 4.0 (nao testado a fundo).
Melhor caminho quando for fazer: imagem para video, usando ref_vivi.png / ref_glin.png como referencia.
Teste no Kling 4.0 (21/10, Cena 1): saiu com estilo realista/fotografico e cidade europeia comum, nada de FFIX,
e o Glin apareceu indevidamente (imagem dele ficou anexada). Licao: usar um PRINT DO PROPRIO FFIX (cenario
pre-renderizado) como referencia de estilo no Omni reference, escrever "Stylized, not photorealistic" e
"No people, no characters" nas cenas sem personagem.

## Vila: presentes de despedida (21/10/2026, ainda nao importado no Hades)
- No. 24 (mapa 1450): 3 Potions. No. 56 (1452): Phoenix Down. No. 288 (1452): Ether.
  Cada presente sai uma vez so, depois das falas novas de despedida.
- VARIAVEIS SALVAS DO MOD: VARL_GenBool_12800 em diante (bits 12800 a 12863 reservados para O Fio da Nevoa).
  Varredura dos 817 mapas do jogo: o maior bit usado e 8711, entao essa faixa esta livre.
  12800 = presente No. 24, 12801 = presente No. 56, 12802 = presente No. 288.
- Gerador: mod_fonte\geradores\presentes.py.
- Para testar: importar ato1_scripts.txt (com Models renomeada para Models_off), salvar .hws, gerar mod,
  voltar Models_off para Models.
- Proximo: lista de tarefas e Tiro ao Alvo Flamejante (vao usar os bits 12803 em diante).

## Vila: lista de tarefas (21/10/2026, ainda nao importado no Hades)
Tres recados opcionais. Quem pede, quem ajuda, recompensa, bits salvos:
| Tarefa | Pede | Ajuda | Recompensa | Bits |
|---|---|---|---|---|
| Flores do cemiterio | No. 56 (1452) | No. 24 (1450) | 2 Hi-Potions | 12803 aceito, 12804 pegou, 12805 feito |
| Livro de estrelas | No. 288 (1452) | No. 123 (1454) | 1 Elixir | 12806, 12807, 12808 |
| Comida do chocobo | No. 111 (1459) | No. 44 (1451) | 2 Phoenix Down | 12809, 12810, 12811 |
Textos: reaproveitei falas do Disco 2 que nunca aparecem mais (247, 385, 386, 248, 268, 249, 251, 137, 253).
Gerador: mod_fonte\geradores\tarefas.py. Proximo bit livre: 12812 (Tiro ao Alvo).

## Mapa-mundi: situacao em 21/10/2026
- Nada foi mudado ainda no mapa-mundi. Ao sair da vila o jogo pula direto para Alexandria (fase 12005).
- Depois da Caverna de Gelo (fase 12060) a saida leva ao mapa-mundi ORIGINAL, no estado do fim do jogo. Nao testado.
- Pendente: teste do Vivi andando no mapa (modo Dagger + DictionaryPatch), viagem solo ate Conde Petie,
  e decidir o que fica aberto/fechado no mapa (nave, chocobo, locais) para a nossa historia.

## 21/10/2026 (noite): importado e gerado pelo Claude no Hades (0 erros)
Ja esta no mod (pasta OFioDaNevoa), falta so testar no jogo:
- Presentes de despedida, lista de tarefas e o Tiro ao Alvo Flamejante (vila).
- Vivi no mapa-mundi (TESTE): mapas-mundi 9000 e 9002 trocam o boneco do Zidane/Dagger pelo modelo de campo
  do Vivi (modelo 8, animacoes 148 parado, 419 correndo, 912 pausa) nas fases 12000-12999.
  Fonte: mod_fonte\mundo_vivi.txt (importar em Batch > Import World Map Scripts). Gerador: geradores\vivi_mundo.py.
  Export completo dos mapas-mundi originais: mod_fonte\worldmap_export.txt.
- Mapa 300 (saida da Caverna de Gelo): com fase >= 12000 vai sempre para o mapa-mundi 9000 (a pe),
  em vez do mapa da nave Invincible.
- A pasta Models continua como Models_OFF: renomear para Models antes de jogar.

## Tiro ao Alvo Flamejante (mapa 1459, falar com o Mago Negro No. 33 no estabulo do chocobo)
- Jogar / Regras / Agora nao. 20 lanternas: aparece CIMA, DIREITA, BAIXO ou ESQUERDA, apertar a direcao
  antes do tempo acabar (comeca com 50 quadros e cai 2 por rodada ate 20).
- 10 pontos por acerto + bonus de sequencia (ate +10). Errar ou demorar zera a sequencia.
- Premios uma vez so: 100 pts = 3 Hi-Potions, 200 = 2 Ethers, 300 = 1 Elixir. Recorde salvo (VARL_GenUInt16_1602).
- Acerto: Vivi faz a animacao de Fogo (12598 e 12594) com os sons 2490/2491 (mesmos da Caverna de Gelo).
- A conferir no teste: se as animacoes de Fogo funcionam na vila, se o som de erro (103) e adequado,
  e se a dificuldade esta boa.
- Textos reaproveitados: 250, 252, 254-258, 260, 261.

## Correcoes depois do teste de 21/10/2026 (importado e gerado, 0 erros)
- Travamento no Mago No. 33 (estabulo): o jogo chamava o mini-jogo na propria entrada do mago com
  RunScriptSync (ele ficava esperando a si mesmo). Agora o jogo roda direto na fala dele.
  Tambem tirei um [ZDNE] que fazia aparecer "Zidane" antes do nome do mago.
- Vivi abrindo portas com os pes, baus e escadas de ponta-cabeca: o jogador e o Vivi, mas as animacoes
  eram do Zidane. Troquei pelas do Vivi em todos os mapas da vila e da Caverna de Gelo
  (Open_Door, Hiza dos baus, Ladder, Talk, Think, Yes/No etc.; as que o Vivi nao tem viram Idle).
  Gerador: geradores\fix_anims.py (pode rodar de novo, so troca o que ainda for do Zidane).
- Cozinha de Alexandria (1810): o Vivi nascia num canto fora do chao e a Quina ficava em cima do cozinheiro.
  Agora o Vivi entra pela porta do quarto (2477, 1078), anda ate (1773, 1400) e a Quina fica em (1319, 1495).
- Descoberta: o Hades importou os scripts com a pasta Models no lugar, sem fechar. Talvez nao precise mais renomear.

## 21/10/2026 (22h30): feito, FALTA IMPORTAR no Hades (textos + scripts) e gerar o mod
- Alexandria com o motivo da Quina (textos 121-134, 142, 189, 191-198 do bloco 88):
  * Cozinha: a panela brilha por causa de uma pedra que veio do Pantano Qu; a Quina "prova" magia;
    o cristal da Mikoto esquenta; o Vivi trava na frente dela (olhos fechados) e volta.
  * Quarto da Garnet: ela explica que o conselho do Duque nao a deixa sair (motivo da Dagger nao vir);
    o Vivi esconde a doenca para nao pesar mais nela.
  * Conselho: o Duque diz que vai mandar buscar a pedra da cozinha "para estudo".
  * Varmont sozinho: "A primeira lasca esta numa panela."
  * Quina entra no grupo: os soldados do Duque vieram buscar a pedra, ela escondeu; ela viu o Vivi travar;
    lingua de Qu sente magia de longe, entao ela vira o "radar" dos fragmentos.
  Gerador: geradores\alex_quina_txt.py.
- Textura do Glin corrigida e JA COPIADA para o mod (Models\2\662 e Models\2\10500, 8_0.png e 8_1.png):
  olhos amarelos sem o contorno branco e sem a faixa vermelha na ponta do chapeu. Gerador: geradores\glin_tex.py.

## 22/10/2026
- Mini-jogo novo "Luzes da Nevoa" (substitui o Tiro ao Alvo, que foi removido):
  cemiterio (1452), com o Mago Negro No. 56, liberado depois do recado das flores.
  A tela escurece (noite), uma luz azul (modelo 395 BlueMagicLight, entrada nova 13) aparece perto do Vivi
  e cresce; apertar Confirmar quando ela estiver no maximo: o Vivi vira, lanca Fogo e a luz estoura.
  Cedo ou tarde demais ela encolhe e some. 10 luzes, cada vez mais rapidas.
  Premios: 5 luzes = 2 Hi-Potions, 8 = 2 Ethers, 10 = 1 Elixir (bits 12812-12814). Recorde em VARL_GenUInt16_1602.
  A CONFERIR NO TESTE: posicao das luzes (calculada em volta do Vivi), tamanho, se a noite fica boa.
  Gerador: geradores\luzes.py. Textos 250, 252, 254, 260, 261 (bloco 37).
- Caverna de Gelo: bau do Ether (302) agora tem a Sopa Gelada da Caverna: a Quina aprende Frost (LearnAbility(5, 97)).
  Bau da Potion (303) tem a 1a pagina do Kuja, "A Ancora" (bit 12832). Textos 162-175 do bloco 8.
  So muda com a historia nova (fase >= 12000); no jogo original o bau continua igual.
  Gerador: geradores\caverna_extras.py.
- Bits salvos do mod ate agora: 12800-12811 presentes/tarefas, 12812-12814 premios do mini-jogo,
  12816-12831 recorde (UInt16 1602), 12832+ paginas do Kuja, proximos pratos da Quina a partir de 12848.

## 22/10/2026 (noite): importado e gerado (0 erros)
- Luzes da Nevoa (cemiterio), sopa da Quina e pagina do Kuja na Caverna de Gelo (ver acima).
- ALEXANDRIA LIVRE: ao sair da vila, narracao ("atravessou a floresta e pegou carona numa nave de carga
  de Lindblum" / "Dias depois... Alexandria") e o Vivi chega a pe na rua principal (2450, entrada 201).
  Cidade em reconstrucao (mapas 2450-2458, versao pos-ataque do jogo), com o Vivi como jogador.
  Saida para o mapa-mundi bloqueada na fase 12005. Ir ao castelo (beco 2453 ou doca 2458, destino 2404)
  leva para a cena da cozinha (1810, entrada 501), que segue igual.
  36 falas de NPC reescritas (bloco 946): um ano depois, coroacao, comite da reconstrucao,
  guardas do Duque, espada nova "de aco e cristal", torneio prometido pela rainha, etc.
  Gerador: geradores\alex4_npc_txt.py. Falas da Ruby (IDs 241+) ainda nao, porque a numeracao do bloco muda ali.
  PROVISORIO: a viagem de verdade (mapa-mundi, Conde Petie, nave de carga) substitui a narracao depois.
- EQUILIBRIO: OFioDaNevoa\BattlePatch.txt (copia em mod_fonte). Caverna de Gelo para grupo nivel 12-15:
  Cave Imp 620 HP, Flan 700, Wyerd 760 (nivel 13-14, mais EXP e gil); chefe (Valsa Negra 1) 4200 HP nivel 18,
  Sealion 2200. Batalhas 21-29. Ajustar depois do teste.

## 22/10/2026 (20h): Floresta Que Dorme + loja + primeiro teste de mapa
- Roteiro completo do arco: ROTEIRO_A_Floresta_Que_Dorme.md (motivo da pedra = fragmento "raiz" da Ancora
  "segurando" tudo; Amuleto de Seiva para entrar; Glin descobre que "desperta" o que esta preso; chefe Coracao de Pedra;
  final com a Ygg). Lista de fragmentos: gelo, chuva, areia, montanha, RAIZ (floresta). Iifa fica para o final.
- Loja de armas de Alexandria (loja 11) ajustada para nivel 12-15: OFioDaNevoa\StreamingAssets\Data\Items\ShopItems.csv
  (copia em mod_fonte\data). Loja da vila (9) mantida.
- MAPAS: o Hades exporta o fundo pelo Fields > Background > Manage > Export. Sai um TIFF de varias camadas
  (com extensao .png). Mapa 250 (Evil Forest/Trail): 20 camadas, 0-4 = sobreposicoes, 5 = fundo, 6-19 = titulo do local
  em cada idioma. Exportado em mapas\250\250.png; camadas em mapas\250\camadas; teste de pedra (filtro, nao IA)
  em mapas\250\antes_e_depois_pedra.png.
- PROXIMO: repintura de verdade com IA (pedra e restaurada) e reimportar no Hades (descobrir o caminho de importacao
  do fundo: mesmo dialogo Manage ou Tools > Background Editor). Baus: modelos de objetos ficam em models/1 no p0data4.

## 22/10/2026 (noite): correções do teste da Caverna, importadas (0 erros) e salvas no mod
- Luzes da Névoa: InitObject da luz + narração antes do escurecer (não trava mais).
- "Error Env Play() Slot=0": proteção do som ambiente antes de todo Field() do mod.
- Cena da Eiko (2150): Vivi e Quina entram caminhando pelo mapa.
- Caverna: cenas do Disco 1 (Zidane/Steiner/Garnet, tutorial do moogle Mois) marcadas como já vistas.
- Fim do Ato 1: faltava "return" depois de Field(308); agora a cena do Glin roda e o ato fecha.
- Pular corda (2456): o próprio Vivi pula, o jogador fica escondido (sem Vivi duplicado).
- Quina: animação parada era a do Vivi (148), trocada pela da Quina (3228) em 6 mapas. Era o "modelo bugado".
- Página do Kuja (303): agora é um livro no chão (modelo 233), não baú. Depois da leitura, conversa Vivi/Eiko/Quina (textos 165-168, 170, 172, 173, 176 do bloco 8). Gerador: geradores\pagina_livro.py.
- Saída da caverna (311) para o mapa-múndi bloqueada depois do Ato 1, com aviso (texto 177). Evita Zidane no mapa-múndi e Garnet em Dali até o Ato 2 existir.
- Pendente: luzes.py desatualizado em relação às edições manuais do 1452.
