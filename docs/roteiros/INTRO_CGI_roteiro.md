# Intro CGI de "O Fio da Névoa" (~30 segundos)

## Como vai funcionar
1. Você gera os 7 clipes de vídeo numa IA de vídeo (Sora no ChatGPT, Runway, Kling, etc.) com os prompts abaixo.
   Cada clipe com 4 a 5 segundos, em 16:9 (1920x1080 se der).
2. Salva os clipes na pasta `FFIX - PARTE II\intro\` com os nomes `cena1.mp4` ... `cena7.mp4`.
3. Eu monto o vídeo final: corto, junto com transições, coloco as frases (português e inglês), a música
   e o título no fim.
4. O vídeo entra no jogo no lugar de um FMV que a nossa história não usa (os vídeos ficam em
   `StreamingAssets\ma\FMVxxx.bytes`, igual o MoguriVideo faz) e toca logo ao escolher Novo Jogo.

Dica: se a IA recusar personagens do jogo pelo nome, descreva o visual (como nos prompts abaixo) em vez de
escrever "Vivi" ou "Final Fantasy".

## Estilo comum (colar no começo de todos os prompts)
> Pre-rendered CGI in the style of late-1990s PlayStation fantasy cinematics, painterly warm lighting,
> storybook medieval fantasy world, soft film grain, slow cinematic camera, 16:9, no text on screen.

## Cenas

| # | Tempo | Imagem | Frase na tela (PT / EN) |
|---|---|---|---|
| 1 | 0 a 4 s | Céu ao amanhecer sobre um mundo de fantasia; uma névoa espessa se dissolve revelando florestas e uma árvore gigante seca e cinzenta no horizonte. | "A Névoa se foi. O mundo seguiu em frente." / "The Mist is gone. The world moved on." |
| 2 | 4 a 9 s | Um pequeno mago de chapéu pontudo azul gasto, rosto escuro com dois olhos amarelos brilhantes, sentado sozinho numa colina perto de uma vila de cabanas de madeira, olhando as estrelas. | "Mas para os magos negros, o tempo ainda corre." / "But for the black mages, time is still running out." |
| 3 | 9 a 13 s | Close na mão enluvada do pequeno mago tremendo; geada se espalha pela luva; os olhos amarelos piscam e apagam por um instante. | (sem frase) |
| 4 | 13 a 17 s | Uma jovem de cabelo claro com um rabo segura um cristal azul que brilha; filetes de luz saem do cristal e voam sobre um mapa antigo de continentes. | "Fragmentos de uma esperança esquecida..." / "Fragments of a forgotten hope..." |
| 5 | 17 a 21 s | Um nobre de armadura cerimonial vermelha e dourada, de costas, numa sala de trono de castelo; atrás dele, uma figura de armadura escura sem rosto, com cristais azuis nos ombros. | "...e alguém já está atrás deles." / "...and someone is already hunting them." |
| 6 | 21 a 26 s | Caverna de gelo azul; dentro de um bloco de gelo, um pequeno mago de roupas creme com triângulos vermelhos e chapéu creme com faixa vermelha; o gelo racha e dois olhos amarelos se acendem. | (sem frase) |
| 7 | 26 a 30 s | Quatro silhuetas pequenas (um mago de chapéu azul, um mago de chapéu creme, uma menina com chifre e uma criatura grande de língua comprida) caminham numa doca de naves ao pôr do sol; uma nave de madeira com hélices decola ao fundo. | "Desta vez, ele não vai esperar ninguém." / "This time, he won't wait for anyone." |
| Título | 30 a 33 s | Fundo preto, título surge com brilho dourado. | FINAL FANTASY IX · O Fio da Névoa |

## Prompts prontos (inglês funciona melhor nas IAs de vídeo)

**Cena 1**
> [estilo] Dawn sky over a vast fantasy world; a thick magical mist slowly dissolves, revealing green forests,
> rivers and, on the far horizon, a colossal withered grey tree. Slow aerial push-in.

**Cena 2**
> [estilo] A small child-sized mage wearing a worn pointed blue hat and blue coat, his face is pure shadow with
> two glowing yellow eyes, sits alone on a grassy hill next to a village of round wooden huts at night,
> looking up at a sky full of stars. Gentle wind, fireflies. Slow orbit.

**Cena 3**
> [estilo] Extreme close-up of a small gloved hand trembling; frost crystals spread across the brown glove.
> Cut to the shadowy face under a pointed hat: two glowing yellow eyes flicker and go dark for a moment,
> then light up again.

**Cena 4**
> [estilo] A pale young woman with light blond hair and a thin tail holds a glowing blue crystal in a dark
> laboratory; thin threads of light fly out of the crystal and travel across an old parchment map of continents.

**Cena 5**
> [estilo] A middle-aged nobleman in ceremonial red and gold armor and a long cape stands with his back to the
> camera in a grand stone throne room; behind him, in the shadows, a tall figure in dark featureless armor
> with glowing blue crystals on its shoulders. Ominous slow dolly.

**Cena 6**
> [estilo] Inside a blue ice cavern, a small child-sized mage frozen in a block of ice: cream coat with red
> zigzag triangle trim, cream pointed hat with a red band and a small flower, shadowy face. Cracks run through
> the ice and two yellow eyes slowly light up.

**Cena 7**
> [estilo] Sunset at a wooden airship dock: four small silhouettes walk away from the camera, a little mage
> in a blue pointed hat, a little mage in a cream pointed hat, a small girl with a horn, and a large round
> creature with a long tongue. A wooden airship with propellers lifts off in the background.

## Áudio
- Música: um trecho de piano calmo que cresce no final (posso usar uma faixa do próprio FFIX, como
  "Vivi's Theme" ou "Melodies of Life" instrumental, só para uso pessoal no mod).
- Sem narração falada; as frases aparecem como legenda elegante. Faço duas versões do vídeo (português e inglês) e o jogo toca a do idioma escolhido, porque o script do Hades permite comandos por idioma.
