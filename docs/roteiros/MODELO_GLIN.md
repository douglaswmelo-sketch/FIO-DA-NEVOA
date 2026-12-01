# Modelo de Glin

O retrato aprovado e a folha de frente e costas de Glin orientam a silhueta. O chapéu de aba ondulada tem uma copa inclinada, faixa vermelha e rosto sombreado. Os ombros, o peito e os braços têm um contorno mais estreito. O casaco marca discretamente a cintura, alarga nas mangas e deixa a gola e o fecho visíveis. A roupa de baixo é mais escura para separar as pernas do tecido marfim.

## Revisão das vestes

O creme quente e o vermelho terroso seguem as tintas da folha de conceito. A túnica cai em painéis até a canela, com abertura na frente e punhos que se alargam. O tecido ocupa a região da fivela e continua pelas costas. A faixa, os punhos e a barra têm motivos em vermelho. O fecho da gola é dourado. A capa e o forro usam sombras bege para preservar as dobras.

Para montar essa revisão em uma Steam que já tem `OFioDaNevoaModeloGlin`, execute `mod_fonte/geradores/modelo_glin/gerar_vestes_glin.py` com `--game` e `--out`. O gerador usa NumPy e Pillow para montar os atlas de campo. A camada `OFioDaNevoaVestesGlin` entra acima de `OFioDaNevoaModeloGlin`. Os campos já apontam para o modelo 14950.

## Batalha

A malha de cada forma de Glin conserva as posições de referência do esqueleto, os pesos e a lista de movimentos. As mudanças de proporção são aplicadas na malha de Glin. O mesmo gancho continua identificando os chefes por campo e formação. O atlas de cor é preparado em ARGB32 na versão Steam com Direct3D 9. O retrato `face_glin` permanece associado à ficha 119.

## Campo

O modelo 14950 é a versão de campo de Glin. A forma é aplicada ao FBX do projeto, preservando as animações e a fixação dos ossos. Os eventos continuam com o mesmo código e usam o ID novo somente na chamada que cria Glin. O modelo 662 permanece disponível para a aula da Vila, onde o Aluno2 o usa.

Para montar o complemento, execute `mod_fonte/geradores/modelo_glin/gerar_modelo_glin.py` com `--game` apontando para a instalação Steam e `--out` para uma pasta nova. Para incluir o campo, passe `--work` com a pasta das builds anteriores e `--hades` com o executável do Hades Workshop. O Hades confirma o ponto de troca de modelo em cada evento. O gerador aplica o ID a esse ponto no binário ativo. O complemento entra acima de `OFioDaNevoaEdicaoTeste` no Memoria.

No jogo, compare Glin e Vivi na mesma batalha. Confira o cajado ao atacar, o gesto de Cura, a postura ao cair e a volta do Transe, além da bandeja de retratos. Na Caverna de Gelo, compare a silhueta de campo e a vista de batalha na primeira sessão depois do recrutamento.
