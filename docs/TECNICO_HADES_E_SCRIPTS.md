# Técnico: scripts de mapa do FFIX no Hades Workshop

Tudo aqui foi descoberto na prática entre 12/10 e 23/10/2026. Vale ouro: cada item custou um bug.

## 1. Formato dos arquivos

Scripts de mapa (`mod_fonte/campos/field_N.txt`):
```
#HW filetype FIELDSCRIPT
#HW fileid 1450 // Mage Village/Entrance
#HW newentry 0          <- entrada 0 = Main (o "mapa")
#HW newfunction 0
Function Main_Init
    ...
    return
#HW newentry 1          <- cada objeto, NPC, região ou PC é uma entrada
#HW newfunction 0       <- função 0 = Init, 1 = Loop, 2 = Range/Talk, 3 = SpeakBTN...
```
Ao importar (Batch > Import Field Scripts) o HW substitui o mapa inteiro pelo do arquivo.
Pode juntar vários mapas num arquivo só (é o que o `bundle.py` faz).

Textos (`mod_fonte/textos/bloco_N.txt`): `#HW fileid N`, depois por ID `#HW universal ID`, `#HW language us`
(português no mod), `#HW language en` (inglês), `#HW language jp`... cada texto termina numa linha vazia.
Edite com `mod_fonte/geradores/txtlib.py` (`put`, `vis`, `getblock`).

## 2. Comandos mais usados

| Comando | O que faz |
|---|---|
| `WindowSync( win, flags, textID )` | Mostra texto e espera fechar. flags 16 = narração sem balão; 128 = balão no objeto |
| `WindowAsync( win, flags, textID )` + `Wait(n)` + `CloseWindow( win )` | Texto que fecha sozinho (bom para narração sobre tela escura) |
| `WindowSyncEx( entry, win, flags, id )` | Balão preso a outra entrada |
| `GetDialogChoice` | Escolha do jogador (0 = primeira opção) |
| `Field( N )` | Vai para o mapa N. **Sempre `return` logo depois** (senão o código original continua rodando) |
| `set General_FieldEntrance = N` | Código de entrada do próximo mapa (o mod usa 500 a 509 e 201) |
| `WorldMap( 9000 )` | Mapa-múndi sem transporte (o mod usa só esse no Ato 1) |
| `InitObject( entry, 0 )` / `InitRegion` | Cria a entrada no Main_Init. Entradas novas precisam de InitObject, senão não existem |
| `RunScriptSync( lvl, entry, func )` / `RunScript(...)` | Roda função de outra entrada. **Nunca RunScriptSync na própria entrada** (trava o jogo) |
| `SetModel( model, scale )`, `SetStandAnimation`, `SetWalkAnimation`, `RunAnimation`, `WaitAnimation` | Modelo e animação |
| `SetObjectFlags( 7 )` mostra / `SetObjectFlags( 14 )` esconde | |
| `SetPathing( 0 )` | Anda em linha reta ignorando o chão (útil em cutscene) |
| `MoveInstantXZY`, `Walk`, `TurnTowardObject` | Movimento |
| `DisableMove()` / `EnableMove()`, `DisableMenu()` / `EnableMenu()` | Controle do jogador |
| `FadeFilter( 6, dur, ..., r, g, b )` escurece / `FadeFilter( 7, ... )` clareia | |
| `IsButton( mask )` | 131072 = Confirmar; 655360 = Confirmar ou Moogle; 16 cima, 32 direita, 64 baixo, 128 esquerda, 240 qualquer direção |
| `GetRandom` | 0 a 255 |
| `LearnAbility( char, AA )` | Quina = char 5. Magia azul: AA 77 a 100 na ordem do jogo (Goblin Punch 77 ... White Wind 95, Frost 97) |
| `AddItem( id, qtd )`, `Menu( 2, loja )` | Item, abrir loja |
| `Battle( 1, N )` | Batalha N |
| `IsInParty( char )` | |

Tags de texto: `[VIVI]`, `[QUIN]`, `[EIKO]` viram o nome; **`[ZDNE]` vira "Zidane"** (não usar em fala de NPC).
Narração centralizada: `[STRT=largura,linhas][MPOS=90,140][FLIM]` + texto. Pausa: `[SPED=2]...[SPED=-1]`.
Largura ≈ letras da maior linha × 6,2 + 14 (função em `pagina_livro.py` / `viagem.py`).

## 3. Armadilhas descobertas (não repetir)

1. **Fall-through depois de `Field()`**: sem `return`, o script original continua e roda cenas antigas.
2. **Som ambiente**: estado 9 causa a janela "Error Env Play() Slot=0". Antes de cada `Field()` do mod:
   ```
   if ( Field_AmbientSoundState1 < 9 ) { set Field_AmbientSoundState1 = 3 }
   if ( Field_AmbientSoundState2 < 9 ) { set Field_AmbientSoundState2 = 3 }
   ```
3. **Entradas novas** num mapa: o número tem que vir logo depois da última entrada existente (contando as PC).
4. **Animações**: o jogador nos mapas do mod é a entrada do Zidane com o modelo do Vivi (modelo 8). Animações do Zidane
   no Vivi saem quebradas (porta com o pé, escada de ponta-cabeça). `geradores/fix_anims.py` troca pelas do Vivi.
   Cada modelo só aceita as animações dele (a Quina com idle 148 do Vivi ficou "bugada"; o certo é 3228).
5. **Baús do jogo original**: quem zerou já abriu tudo. Conteúdo novo em baú antigo tem que usar **bit próprio**
   do mod quando SC >= 12000 (`geradores/bau_ato.py` faz isso).
6. Saídas para o mapa-múndi: o jogo escolhe o mapa pela fase (com SC alto vai para o mapa da nave e mostra o Zidane).
   O mod força `WorldMap( 9000 )` quando SC >= 12000, antes do `if ( General_ScenarioCounter < 5990 )`.
7. Cenas do jogo original que disparam por bits: ligar os bits como "já visto" antes de entrar (ex.: caverna 3458-3463).
8. IDs de texto: o "universal" do HW pode não bater com a posição quando há textos só em japonês (bloco 946 a partir do 241).

## 4. Animações úteis

Vivi (modelo 8): Idle 148, Walk 571, Run 419, Turn 917/918, pausa (Break1) 912, No 910, Fogo 12598 / 12594, Jump 11670.
Troca Zidane → Vivi: Hiza (baú) 2606/2605/2590 → 7020/7024/7022; Open_Door 1071/1070 → 2157/2155;
Ladder 10539 → 10277, 10687 → 10281, 10685 → 10279, 11455 → 10437, 11453 → 10435.
Quina (modelo 273): Idle 3228. Livro (modelo 233): Dummy 1892. Luz azul (modelo 395 BlueMagicLight).
Baú (modelo 75): To_Open 7336, Dummy Open 7338, Dummy Close 7339.

## 5. Memoria (arquivos na pasta do mod)

- `BattlePatch.txt` (raiz do mod): `== Battle: N ==` / `= EnemyByName: X =` / `Level:` / `MaxHP:`... Sem comentários.
- `StreamingAssets/Data/Items/ShopItems.csv`: lojas (loja 11 = armas de Alexandria).
- `DictionaryPatch.txt`: `3DModel 662 GEO_MAIN_F0_WHM` (modelo do Glin); também aceita `3DModelAnimation`, `FieldScene`.
- Glin jogável: planilhas em `glin_jogavel/StreamingAssets/Data` (vaga do Blank; no script é o personagem 11).
  Se o HW apagar esses arquivos ao gerar o mod, copiar de novo.
- Modelo do Glin: `OFioDaNevoa\StreamingAssets\Assets\Resources\Models\2\662\` e `...\2\10500\` (fbx + 8_0.png + 8_1.png).

## 6. Fundos de mapa (repintura)

Fields > Background > Manage > Export dá um TIFF de várias camadas (com nome .png), alfa pré-multiplicado.
Mapa 250 (Evil Forest/Trail): 20 camadas de 960x512; 0-4 sobreposições, 5 fundo, 6-19 título do local por idioma.
Para voltar: salvar as camadas como PNG numerados `0.png` a `19.png` (alfa normal) numa pasta, abrir
Tools > Background Editor > Converter, Background Image = caminho do `0.png`, "Use Game Tiling" = Evil Forest/Trail,
Resolution 32, Apply. Sai `FBG_N04_EVFT_MAP072_EF_ENT_0.tex`; copiar como
`OFioDaNevoa\StreamingAssets\Assets\Resources\FieldMaps\FBG_N04_EVFT_MAP072_EF_ENT_0\atlas.tex`. **Ainda não testado no jogo.**
TIFF gerado por fora não abre no HW; usar sempre os PNG numerados.

## 7. Mapa-múndi

`mod_fonte/mapa_mundi/mundo_vivi.txt` (Batch > Import World Map Scripts): nos mapas 9000 e 9002, fase 12000-12999,
troca o boneco pelo modelo 8 (Vivi de campo) com animações do Vivi. Não confirmado no jogo.
