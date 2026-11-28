# O Fio da Névoa: roteiro completo da intro CGI (para gerar em IA de vídeo)

Duração final: cerca de 33 segundos (7 cenas + título).
Formato: 16:9, 1920x1080, 24 ou 30 quadros por segundo.
Você gera as cenas 1 a 7. O título (cena 8), as frases na tela, a música e as transições eu faço na montagem.

---

## PARTE 1. Como usar este documento

1. Leia a **Bíblia de estilo** (Parte 2) e a **Bíblia de personagens** (Parte 3). Elas garantem que todas as
   cenas pareçam o mesmo filme.
2. Para cada cena (Parte 4) há:
   - o que acontece, segundo a segundo;
   - câmera, luz, cores e som de referência;
   - o **PROMPT FINAL** pronto para copiar e colar (em inglês, que as IAs entendem melhor);
   - o **PROMPT NEGATIVO** (o que a IA deve evitar), para ferramentas que aceitam;
   - um **plano B** caso a IA recuse ou erre.
3. Gere **3 a 4 versões de cada cena** e escolha a melhor. É normal a primeira sair estranha.
4. Salve como `cena1.mp4` ... `cena7.mp4` em `FFIX - PARTE II\intro\`. Se gerar várias versões, salve todas
   (`cena1_a.mp4`, `cena1_b.mp4`...) que eu escolho junto com você.

### Qual IA usar
| Ferramenta | Bom para | Configuração |
|---|---|---|
| Sora (ChatGPT) | Cenas de paisagem e atmosfera (1, 4, 5, 7) | 16:9, 1080p, 5 s, estilo "cinematic" |
| Runway Gen-4 / Gen-4 References | Manter o mesmo personagem entre cenas (2, 3, 6) | 16:9, 5 s, use "References" com as imagens do Glin e do Vivi |
| Kling 2.x | Movimentos de câmera suaves e close-ups (3, 6) | 16:9, 5 s, modo Professional, "creativity" baixa |

### Truque mais importante: gerar primeiro uma IMAGEM e depois animar
As IAs de vídeo erram menos quando partem de uma imagem pronta.

1. Gere a imagem da cena no ChatGPT (gerador de imagens) com o mesmo prompt.
2. Ajuste até o personagem ficar certo.
3. Use essa imagem como "primeiro quadro" (image to video) no Sora, Runway ou Kling, e cole o prompt de movimento.

Para o Glin, use as artes que você já tem (`artes\glin_conceito.png` e `artes\glin_retratos.png`) como referência.

### Se a IA recusar
Algumas IAs bloqueiam personagens conhecidos. Por isso os prompts **não usam** "Vivi", "Final Fantasy",
"Square" nem nomes de personagens. Eles descrevem só a aparência. Se ainda assim recusar, troque
"black mage" por "little wizard" e tire a palavra "PlayStation".

---

## PARTE 2. Bíblia de estilo (vale para todas as cenas)

**Visual geral:** CGI pré-renderizada do fim dos anos 90 e começo dos 2000, como as cenas de abertura dos RPGs
de fantasia de PlayStation. Mundo de conto de fadas medieval, com mistura de magia e máquinas a vapor
(naves de madeira com hélices, engrenagens). Nada de visual moderno, nada de anime chapado, nada de realismo
fotográfico frio.

**Luz:** quente e suave, como pintura. Muita luz dourada de pôr do sol, contraluz, raios de luz atravessando
névoa e poeira. Sombras azuladas e macias.

**Paleta principal:**

- Dourado e âmbar (luz, esperança)
- Azul profundo e azul gelo (noite, frio, magia, fragmentos)
- Creme e vermelho (Glin)
- Verde musgo e marrom madeira (vila, floresta)

**Câmera:** sempre lenta e elegante. Movimentos permitidos: aproximação lenta (push-in), afastamento lento
(pull-out), órbita lenta ao redor do personagem, travelling lateral, grua subindo. Nada de câmera tremida,
cortes rápidos ou zoom brusco.

**Textura:** leve granulação de filme, leve brilho nas luzes (bloom), profundidade de campo (fundo desfocado
nos close-ups).

**Bloco de estilo para colar no início de TODOS os prompts:**
```
Pre-rendered CGI cinematic in the style of late 1990s and early 2000s fantasy RPG opening movies, storybook medieval fantasy world with steampunk airships, painterly warm lighting, soft volumetric light rays through mist, gentle film grain, subtle bloom, shallow depth of field, slow elegant camera movement, 16:9, highly detailed, no text, no subtitles, no logos
```

**Bloco negativo para colar em todos (quando a ferramenta aceitar):**
```
text, letters, subtitles, watermark, logo, modern clothes, modern buildings, cars, guns, realistic human face on the mage, visible mouth or nose on the mage, anime flat shading, cartoon, low poly, shaky camera, fast cuts, extra limbs, distorted hands, blurry face, oversaturated colors
```

---

## PARTE 3. Bíblia de personagens (descrição fixa, sempre igual)

Copie a descrição do personagem **exatamente igual** em toda cena em que ele aparece. Isso ajuda a IA a manter
a aparência.

### O pequeno mago negro (Vivi)
```
a small child-sized black mage about 1 meter tall, wearing a huge worn pointed straw-colored hat with a thick red cloth band and a few stitched patches, a blue coat with a very tall high collar and red criss-cross laces on the chest, huge white cuffs with red trim on the sleeves, red gloves, a red belt with a square buckle, very baggy pants with wide cream and green vertical stripes, and chunky round red shoes; his face is completely hidden in deep black shadow under the hat brim, only two big oval glowing yellow eyes are visible, no mouth, no nose
```
![Vivi, referência](IMG_VIVI)

Notas:

- Chapéu **cor de palha**, enorme e pontudo, com **faixa vermelha grossa** e remendos costurados.
- Casaco **azul** de **gola muito alta**, com **cordões vermelhos cruzados** no peito.
- **Punhos brancos enormes com borda vermelha** nas mangas e **luvas vermelhas**.
- Cinto vermelho com fivela quadrada.
- Calça bem larga com **listras verticais creme e verdes**. **Sapatos vermelhos** redondos.
- O rosto é **só escuridão com dois olhos amarelos ovais e brilhantes**. Isso é o mais importante.

### O pequeno mago branco (Glin)
```
a small child-sized white mage about 1 meter tall, wearing a cream-colored pointed hat with a wide brim, a red cloth band and a small white flower on the band, a long cream coat with a high collar and red zigzag triangle patterns on the hem and sleeves, brown gloves and brown boots; his face is completely hidden in deep black shadow under the hat brim, only two round glowing yellow eyes are visible, no mouth, no nose
```
![Glin, folha de conceito](IMG_GLIN_CONCEITO)

![Glin, retratos](IMG_GLIN_RETRATOS)

Notas:

- Igual ao Vivi no formato, mas **todo creme** com **triângulos vermelhos** na barra e nas mangas.
- Use estas artes como imagem de referência sempre que puder (salve as imagens deste documento e envie para a IA).

### A jovem do cristal (Mikoto)
```
a slender pale young woman with straight light blond hair to the shoulders, calm serious expression, a thin blond tail, simple light grey sleeveless outfit
```

### O nobre (Duque Varmont)
```
a tall middle-aged nobleman with short grey hair and a trimmed beard, wearing ornate ceremonial red and gold plate armor and a long deep red cape, tired but determined posture
```

### O cavaleiro sem rosto
```
a tall knight in dark charcoal-black plate armor with a fully closed featureless helmet, no face opening, glowing pale blue crystals embedded in both shoulders and in the chest
```

### A menina com chifre (Eiko, só em silhueta)
```
a small girl about six years old with short purple hair, a small single horn on her forehead, a white dress with a short yellow overskirt and a large bow on her back
```

### A criatura grande (Quina, só em silhueta)
```
a large round friendly creature about 1.5 meters tall with pale skin, a huge wide mouth with a long tongue, a white chef-like hat, round belly, short legs, carrying a big fork
```

---

## PARTE 4. As cenas, uma por uma

---

### CENA 1: "A Névoa se foi" (0 a 4 s)

**Função na história:** mostrar que o mundo está em paz depois do fim do jogo, mas com uma cicatriz
(a árvore gigante morta).

**O que acontece, segundo a segundo:**

- 0 a 1 s: tudo coberto por uma névoa branca e densa, levemente iluminada por trás pelo sol nascendo.
- 1 a 3 s: a névoa se abre devagar, como cortinas, revelando de cima um vale verde com rios brilhando,
  florestas e pequenas vilas.
- 3 a 4 s: lá no horizonte aparece uma **árvore colossal, seca e cinzenta**, do tamanho de uma montanha,
  com galhos retorcidos. O sol nasce atrás dela.

**Câmera:** plano aéreo bem alto, câmera avançando lentamente para frente e descendo um pouco (push-in aéreo).
**Luz:** amanhecer dourado e rosado, raios de sol atravessando a névoa.
**Cores:** branco, dourado, verde suave, cinza na árvore.
**Som de referência (eu coloco):** primeira nota de piano + vento suave.

**PROMPT FINAL:**
```
Pre-rendered CGI cinematic in the style of late 1990s and early 2000s fantasy RPG opening movies, storybook medieval fantasy world with steampunk airships, painterly warm lighting, soft volumetric light rays through mist, gentle film grain, subtle bloom, shallow depth of field, slow elegant camera movement, 16:9, highly detailed, no text, no subtitles, no logos. High aerial shot at dawn. A thick glowing white mist covers everything, then slowly parts like curtains, revealing a lush green valley with shining rivers, forests and tiny medieval villages below. On the far horizon stands a colossal withered grey tree as big as a mountain, with twisted dead branches; the rising sun glows golden behind it. The camera glides slowly forward and slightly down over the clouds.
```
**PROMPT NEGATIVO:** use o bloco negativo da Parte 2.
**Plano B:** se a árvore sair pequena, escreva "a gigantic dead tree that reaches the clouds, dominating the horizon".

---

### CENA 2: "Mas para os magos negros, o tempo ainda corre" (4 a 9 s)

**Função na história:** apresentar o Vivi sozinho, pensativo, na vila dele.

**O que acontece, segundo a segundo:**

- 0 a 2 s: noite estrelada. Colina de grama alta balançando ao vento. De costas para a câmera, sentado na
  beira da colina, o pequeno mago negro olha para cima.
- 2 a 4 s: a câmera gira devagar para o lado, mostrando o perfil dele. Abaixo da colina, uma vila de cabanas
  redondas de madeira com telhados de palha e janelas com luz laranja. Vagalumes sobem.
- 4 a 5 s: ele levanta um pouco o rosto. Os dois olhos amarelos refletem as estrelas.

**Câmera:** começa atrás dele, um pouco acima, e faz meia órbita lenta para a lateral.
**Luz:** azul noturno, luar frio vindo de cima, luz laranja quente das janelas da vila.
**Cores:** azul escuro, preto, laranja nas janelas, amarelo nos olhos.
**Som de referência:** grilos, vento, piano do tema começando.

**PROMPT FINAL:**
```
Pre-rendered CGI cinematic in the style of late 1990s and early 2000s fantasy RPG opening movies, storybook medieval fantasy world with steampunk airships, painterly warm lighting, soft volumetric light rays through mist, gentle film grain, subtle bloom, shallow depth of field, slow elegant camera movement, 16:9, highly detailed, no text, no subtitles, no logos. Night, a sky full of bright stars. On top of a grassy hill with tall grass swaying in the wind sits a small child-sized black mage about 1 meter tall, wearing a huge worn pointed straw-colored hat with a thick red cloth band and a few stitched patches, a blue coat with a very tall high collar and red criss-cross laces on the chest, huge white cuffs with red trim on the sleeves, red gloves, a red belt with a square buckle, very baggy pants with wide cream and green vertical stripes, and chunky round red shoes; his face is completely hidden in deep black shadow under the hat brim, only two big oval glowing yellow eyes are visible, no mouth, no nose. He sits alone with his knees up, looking at the stars. Below the hill is a quiet village of round wooden huts with straw roofs and warm orange glowing windows, fireflies floating up. The camera starts behind him and slowly orbits to his side profile; he slowly raises his head and his yellow eyes reflect the stars.
```
**Plano B:** se o rosto aparecer com boca ou nariz, gere primeiro uma imagem no ChatGPT, corrija até ficar só
escuridão com dois olhos, e use essa imagem como primeiro quadro.

---

### CENA 3: "O travamento" (9 a 13 s)

**Função na história:** mostrar o problema do Vivi: ele trava (o "relógio" dele está parando).

**O que acontece, segundo a segundo:**

- 0 a 1,5 s: close extremo na mão enluvada (luva vermelha) dele, apoiada na grama. A mão começa a tremer.
- 1,5 a 2,5 s: cristais de geada se espalham pela luva, devagar, como se o frio viesse de dentro.
- 2,5 a 4 s: corte suave (ou a câmera sobe) para o rosto escuro sob o chapéu. Os dois olhos amarelos
  piscam, ficam fracos e **apagam**, deixando só escuridão por meio segundo.
- 4 a 5 s: os olhos **acendem de novo**, fracos, como quem acorda.

**Câmera:** macro, foco bem raso, quase parada; no fim sobe lentamente da mão para o rosto.
**Luz:** azul fria e dramática, com um brilho branco de geada.
**Cores:** vermelho da luva, branco da geada, preto do rosto, amarelo dos olhos.
**Som de referência:** som de gelo estalando, o piano para por um instante (silêncio), depois volta.

Se a IA não fizer tudo num clipe só, gere **dois clipes curtos**: `cena3_mao.mp4` e `cena3_olhos.mp4`.

**PROMPT FINAL (clipe único):**
```
Pre-rendered CGI cinematic in the style of late 1990s and early 2000s fantasy RPG opening movies, storybook medieval fantasy world, painterly lighting, gentle film grain, very shallow depth of field, 16:9, highly detailed, no text. Extreme macro close-up of a small hand in a worn red glove resting on grass at night. The hand begins to tremble and white frost crystals slowly spread across the glove. The camera slowly tilts up to the face of a small child-sized black mage under a huge pointed straw-colored hat: his face is pure black shadow with only two round glowing yellow eyes. The yellow eyes flicker, dim and go completely dark for a moment, then slowly light up again, weak and tired. Cold blue moonlight, dramatic and quiet mood.
```
**PROMPT (só a mão):**
```
[bloco de estilo] Extreme macro close-up of a small hand in a worn red glove resting on dark grass at night; the hand trembles and white frost crystals slowly creep across the glove from the fingertips. Cold blue moonlight, very shallow depth of field, static camera.
```
**PROMPT (só os olhos):**
```
[bloco de estilo] Close-up of a small mage's face hidden in pure black shadow under a huge pointed straw-colored hat brim, only two round glowing yellow eyes visible. The eyes flicker, dim and go completely dark for one second, then slowly glow again, weak and tired. Night, cold blue rim light, static camera with a very slow push-in.
```

---

### CENA 4: "Fragmentos de uma esperança esquecida..." (13 a 17 s)

**Função na história:** apresentar a Mikoto e os fragmentos (a busca do jogo).

**O que acontece, segundo a segundo:**

- 0 a 1,5 s: sala escura de pedra, com estantes de livros antigos e máquinas de vidro. A jovem loira segura um
  cristal azul do tamanho de um punho nas duas mãos. O cristal pulsa.
- 1,5 a 3 s: do cristal saem vários fios finos de luz azul, como fios de linha brilhando.
- 3 a 4 s: os fios voam e pousam sobre um mapa antigo em pergaminho aberto na mesa, marcando pontos em
  continentes diferentes. Cada ponto se acende.

**Câmera:** começa no rosto dela iluminado pelo cristal e desce/avança acompanhando os fios até o mapa.
**Luz:** quase só a luz azul do cristal, com um pouco de luz âmbar de velas.
**Cores:** azul brilhante, âmbar, marrom do pergaminho.
**Som de referência:** zumbido mágico suave, notas de harpa.

**PROMPT FINAL:**
```
Pre-rendered CGI cinematic in the style of late 1990s and early 2000s fantasy RPG opening movies, storybook medieval fantasy world, painterly lighting, soft volumetric light, gentle film grain, subtle bloom, shallow depth of field, slow elegant camera movement, 16:9, highly detailed, no text, no subtitles, no logos. A dark stone study with old bookshelves and glass alchemy instruments, lit by candles. A slender pale young woman with straight light blond hair to the shoulders, calm serious expression, a thin blond tail, simple light grey sleeveless outfit, holds a fist-sized glowing blue crystal in both hands. The crystal pulses and releases many thin glowing blue threads of light, like shining strings, that float through the air and land on an old parchment map of several continents spread on the table, lighting up small points across the map. The camera moves from her face down along the threads to the map.
```
**Plano B:** se o rabo dela ficar estranho, tire "a thin blond tail". Não é essencial.

---

### CENA 5: "...e alguém já está atrás deles." (17 a 21 s)

**Função na história:** apresentar o vilão (Duque Varmont) e o Cavaleiro Sem Rosto.

**O que acontece, segundo a segundo:**

- 0 a 2 s: grande sala do trono de castelo, colunas de pedra, vitrais altos com luz entrando. De costas para
  a câmera, um nobre de armadura vermelha e dourada e capa vermelha longa observa os vitrais.
- 2 a 3 s: ele vira um pouco o rosto de lado (perfil), sério.
- 3 a 4 s: nas sombras atrás dele, uma figura alta de armadura preta dá um passo à frente; os cristais azuis
  nos ombros e no peito se acendem.

**Câmera:** avanço lento e firme (dolly in) desde a entrada da sala, com o nobre ao centro.
**Luz:** contraluz forte dos vitrais (dourado e vermelho), o resto da sala escuro; o brilho azul do cavaleiro.
**Cores:** vermelho, dourado, preto, azul.
**Som de referência:** um acorde grave e tenso, passos de armadura.

**PROMPT FINAL:**
```
Pre-rendered CGI cinematic in the style of late 1990s and early 2000s fantasy RPG opening movies, storybook medieval fantasy world, painterly dramatic lighting, volumetric light rays through stained glass, gentle film grain, subtle bloom, slow elegant camera movement, 16:9, highly detailed, no text, no subtitles, no logos. A grand stone throne room with tall columns and huge stained glass windows. A tall middle-aged nobleman with short grey hair and a trimmed beard, wearing ornate ceremonial red and gold plate armor and a long deep red cape, stands with his back to the camera looking at the windows, then slowly turns his head to show a serious profile. Behind him, in the dark shadows, a tall knight in dark charcoal-black plate armor with a fully closed featureless helmet, no face opening, steps forward; glowing pale blue crystals embedded in his shoulders and chest light up. Ominous slow dolly-in, strong backlight from the windows.
```
**Plano B:** se o cavaleiro não aparecer, gere em dois clipes: `cena5_nobre.mp4` e `cena5_cavaleiro.mp4`.

---

### CENA 6: "O despertar do Glin" (21 a 26 s)

**Função na história:** o grande mistério do trailer: um mago branco, congelado, que acorda.

**O que acontece, segundo a segundo:**

- 0 a 1,5 s: caverna de gelo azul, com estalactites, luz entrando por rachaduras do teto. No centro, um
  grande bloco de gelo transparente.
- 1,5 a 3 s: a câmera se aproxima: dentro do gelo está o pequeno mago branco (creme e vermelho), de pé,
  imóvel, braços junto ao corpo, olhos apagados.
- 3 a 4 s: rachaduras finas percorrem o gelo, com um brilho dourado vindo de dentro.
- 4 a 5 s: os dois olhos amarelos **se acendem devagar** dentro do gelo.

**Câmera:** push-in lento em direção ao bloco de gelo, terminando em close no rosto escuro.
**Luz:** azul gelo dominante, com um brilho quente dourado no fim (contraste de esperança).
**Cores:** azul gelo, branco, creme, vermelho, amarelo.
**Som de referência:** gelo rachando, um coral suave, o piano volta mais forte.

**IMPORTANTE:** esta é a cena que mais vale usar **imagem de referência**. Use `artes\glin_conceito.png`.

**PROMPT FINAL:**
```
Pre-rendered CGI cinematic in the style of late 1990s and early 2000s fantasy RPG opening movies, storybook medieval fantasy world, painterly lighting, soft volumetric light rays, gentle film grain, subtle bloom, shallow depth of field, slow elegant camera movement, 16:9, highly detailed, no text, no subtitles, no logos. Inside a glittering blue ice cavern with icicles and shafts of light from cracks in the ceiling stands a large clear block of ice. Frozen inside the ice is a small child-sized white mage about 1 meter tall, wearing a cream-colored pointed hat with a wide brim, a red cloth band and a small white flower on the band, a long cream coat with a high collar and red zigzag triangle patterns on the hem and sleeves, brown gloves and brown boots; his face is completely hidden in deep black shadow under the hat brim, no mouth, no nose. He stands still with arms at his sides, eyes dark. Thin cracks spread across the ice with a warm golden glow from within, and two round yellow eyes slowly light up in the shadow of his face. Slow push-in to a close-up.
```
**Plano B:** se a IA não conseguir colocar o personagem dentro do gelo, gere a imagem do Glin congelado no
ChatGPT primeiro e use como primeiro quadro, pedindo só "cracks spread across the ice and his yellow eyes slowly
light up".

---

### CENA 7: "Desta vez, ele não vai esperar ninguém." (26 a 30 s)

**Função na história:** o grupo parte em aventura. Fechamento cheio de esperança.

**O que acontece, segundo a segundo:**

- 0 a 2 s: pôr do sol dourado numa doca de madeira alta, presa numa cidade de pedra. Quatro silhuetas pequenas
  caminham juntas, de costas para a câmera, em direção ao horizonte. Da esquerda para a direita: o mago de
  chapéu cor de palha (Vivi), o mago de chapéu creme (Glin), a menina com chifre (Eiko), a criatura grande e
  redonda (Quina).
- 2 a 4 s: ao fundo, uma nave de madeira com velas e hélices sobe lentamente, soltando um pouco de vapor.
  Pássaros passam.

**Câmera:** grua subindo devagar atrás do grupo, revelando o céu e a nave.
**Luz:** pôr do sol muito dourado, silhuetas quase escuras com bordas brilhando (contraluz).
**Cores:** laranja, dourado, roxo no céu, silhuetas escuras.
**Som de referência:** o tema cresce, vento, hélices da nave.

**PROMPT FINAL:**
```
Pre-rendered CGI cinematic in the style of late 1990s and early 2000s fantasy RPG opening movies, storybook medieval fantasy world with steampunk airships, painterly warm lighting, golden hour, volumetric light rays, gentle film grain, subtle bloom, slow elegant camera movement, 16:9, highly detailed, no text, no subtitles, no logos. Sunset on a high wooden airship dock attached to a stone city. Four small figures walk side by side away from the camera toward the horizon, backlit as glowing silhouettes: from left to right, a small black mage with a huge pointed straw-colored hat and blue coat, a small white mage with a cream pointed hat and cream coat with red triangle trim, a small girl with short purple hair and a single horn with a big bow on her back, and a large round friendly creature with a white chef-like hat carrying a big fork. In the background a wooden airship with sails and spinning propellers slowly lifts off, releasing soft steam, birds flying past. The camera cranes slowly up behind them revealing the golden sky.
```
**Plano B:** se a IA se perder com quatro personagens, gere só com os dois magos (Vivi e Glin) de mãos dadas.
Fica bonito e simbólico do mesmo jeito.

---

### CENA 8: Título (30 a 33 s) (eu faço)
Fundo preto. Partículas douradas sobem devagar e formam o título:

**FINAL FANTASY IX**
**O Fio da Névoa** (na versão em inglês: *The Thread of the Mist*)

Um fio de luz azul atravessa o título da esquerda para a direita e some. Fim.

---

## PARTE 5. Frases que aparecem na tela (eu coloco na montagem)

| Momento | Português | Inglês |
|---|---|---|
| Cena 1 | A Névoa se foi. O mundo seguiu em frente. | The Mist is gone. The world moved on. |
| Cena 2 | Mas para os magos negros, o tempo ainda corre. | But for the black mages, time is still running out. |
| Cena 4 | Fragmentos de uma esperança esquecida... | Fragments of a forgotten hope... |
| Cena 5 | ...e alguém já está atrás deles. | ...and someone is already hunting them. |
| Cena 7 | Desta vez, ele não vai esperar ninguém. | This time, he won't wait for anyone. |

Estilo das frases: letra serifada clássica, cor creme, aparecendo com um brilho suave e sumindo
devagar, centralizadas na parte de baixo.

---

## PARTE 6. Checklist antes de me mandar os clipes

- [ ] 7 cenas geradas (ou mais versões de cada).
- [ ] Todas em 16:9.
- [ ] Nenhuma com texto, legenda ou marca d'água da ferramenta (se tiver marca d'água, me avise que eu recorto).
- [ ] O rosto dos magos é só escuridão com dois olhos amarelos (sem boca, sem nariz).
- [ ] O Glin está creme com triângulos vermelhos.
- [ ] Arquivos salvos em `FFIX - PARTE II\intro\` como `cena1.mp4` ... `cena7.mp4`.
