# Pedidos de arte (para o GPT gerar)

Estilo de tudo: **Final Fantasy IX**. Pintura pré-renderizada em aquarela/guache, cores quentes, cantos arredondados,
personagens chibi (cabeça grande, corpo pequeno). Nada fotográfico, nada "anime moderno" genérico.
Referências neste repositório: `artes/referencias/` (Vivi frente, lado, prompts) e `artes/glin/` (Glin).
Quando a arte entra no jogo, ela tem limites técnicos (tamanho, transparência). Estão em cada item.
Entregar sempre em **PNG**, no tamanho pedido, com fundo transparente quando dito.

## Prioridade 1 (destravam coisas já montadas)

### 1.1 Retrato do Glin para o menu
- A arte aprovada em [PNG transparente de 132 × 190 px](../artes/glin/glin_rosto_menu_132x190.png) foi preparada para teste no FFIX Steam.
- Base: `artes/glin/glin_rosto_menu.png` e o retrato grande à esquerda da prancha `artes/glin/glin_retratos.png`.
- No Memoria, o sprite `face_glin` entra no atlas de rostos como adição. O ID de batalha 119 usa o retrato novo na campanha do Fio e conserva os parâmetros de batalha do slot já usado por Glin. Os IDs 16 e 17 continuam ligados ao retrato original de Blank.
- Para gerar o pacote, execute na raiz do repositório:

  ```powershell
  python mod_fonte/geradores/retrato_glin.py --jogo "CAMINHO DO FINAL FANTASY IX" --saida build
  ```

  Coloque a pasta `build/OFioDaNevoaRetratoGlin` na instalação Steam e ative-a acima de `OFioDaNevoa` e Moguri no Memoria. Abra um save com Glin no grupo e confira o retrato no menu.

### 1.2 Textura de batalha do Glin
- Onde entra: o Glin em batalha usa o modelo do Vivi ("Battle Vivi", modelo 5415) recolorido.
- Pedido: repintar a textura do Battle Vivi com as cores do Glin (mesmo mapeamento UV).
  O Douglas exporta a textura original pelo Unity Assets Viewer e manda; a arte tem que manter **exatamente o mesmo
  tamanho e a mesma posição das partes** (só muda cor e detalhes).
- Guia: a textura de campo já pronta em `artes/glin/textura_atual/8_0.png` e `8_1.png` (mesma ideia, modelo de campo).

## Prioridade 2 (arco "A Floresta Que Dorme", Ato 2)

### 2.1 Repintura do mapa 250 (Floresta Maligna, trilha) em duas versões
- Arquivos base: `mapas/250/layer00.png` a `layer05.png` (960x512 cada; 5 = fundo, 0-4 = partes que ficam na frente
  dos personagens). Prévia: `mapas/250/original_preview.png`. Teste feito por filtro (não IA): `pedra_preview.png`.
- **Versão PEDRA**: a floresta petrificada. Cinza, musgo morto, raízes de pedra, luz fria. Mesma composição,
  mesmas formas e perspectiva (o chão onde o personagem anda não muda), só a pintura.
- **Versão RESTAURADA**: mais viva do que a original. Verde forte, flores, luz quente, vaga-lumes.
- Regras: manter o tamanho exato (960x512) e as **mesmas silhuetas** de cada camada; camadas 0-4 continuam com
  transparência onde a original tem. Depois o Douglas converte no Hades (passo em `TECNICO_HADES_E_SCRIPTS.md`, seção 6).
- Se der certo, repetir para os mapas 251 a 262.

### 2.2 Cartas novas do jogo de cartas (Tetra Master)
- 12 cartas planejadas (lista em `docs/roteiros/CONTEUDO_NOVO_itens_cartas_comidas_eidolon_lore.md`, seção 2.1):
  Vivi Travado, Glin, Mikoto, Duque Varmont, Cavaleiro Sem Rosto, e as demais da tabela.
- Formato: ilustração no estilo das cartas do Tetra Master (personagem/monstro centralizado, fundo simples).
  Gerar em 256x320; o tamanho final depende do teste técnico de cartas (ainda não feito).

## Prioridade 3 (remaster e extras)

- **Baús novos** (3 temas): madeira dos magos (vila), gelo (Caverna), cozinha da Quina. Só a textura, mantendo o UV
  do baú original (modelo 75) que o Douglas exportar.
- **Livro do Kuja**: hoje usa o modelo de livro do jogo (233). Opcional: textura de livro com capa elegante, roxo e
  dourado (o estilo do Kuja).
- **Ícones de itens novos** (seção 1 do CONTEUDO_NOVO): Bastão das Fagulhas, Garfo do Banquete, Galho Desperto,
  Amuleto de Seiva etc. No tamanho dos ícones de item do FFIX.
- **Retrato da Ygg** (eidolon novo da Eiko, guardiã das raízes) e arte de invocação: arte conceitual primeiro.
- **Duque Varmont e Cavaleiro Sem Rosto**: arte conceitual (frente e costas), para depois virarem modelos.

## Vídeos (CGI), deixar por último
Lista e roteiros em `docs/PROGRESSO_historico.md` ("CGIs PARA CRIACAO FUTURA") e `docs/roteiros/INTRO_CGI_roteiro_completo.md`.
Lição do teste no Kling: usar um **print do próprio FFIX** como referência de estilo, escrever "Stylized, not photorealistic",
e "No people, no characters" nas cenas sem personagem. Prompts prontos em `artes/referencias/PROMPTS_KLING.txt`.
