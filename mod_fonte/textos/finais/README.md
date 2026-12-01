# Textos da edição de teste

Esta captura reúne **741 arquivos .mes**, distribuídos em **175 caminhos de banco**, nas **27 camadas ativas** de O Fio da Névoa. Dessas camadas, 21 têm bancos de texto. Os arquivos cobrem diálogos de campo, nomes e descrições de itens, itens-chave, habilidades e comandos. As cenas autorais usam português do Brasil em `us` e inglês em `uk`. Os demais códigos preservam os textos da edição instalada em `es`, `fr`, `gr`, `it` e `jp`.

## Reconstrução

Use a instalação local de Final Fantasy IX da Steam e o Python com a versão do UnityPy fixada neste diretório. A extração local localiza os bancos de texto originais no catálogo de recursos da Unity e confere seus hashes.

```powershell
python -m pip install -r requirements.txt
python reconstruir.py --jogo "D:\Steam\steamapps\common\FINAL FANTASY IX" --saida ".\preparacao"
```

`preparacao` passa a ter uma subpasta por camada com textos e a estrutura esperada pelo Memoria em `FF9_Data/embeddedasset/text`. Para comparar com uma edição de teste já instalada, indique também a raiz que contém as pastas das camadas.

```powershell
python reconstruir.py --jogo "D:\Steam\steamapps\common\FINAL FANTASY IX" --verificar "D:\Steam\steamapps\common\FINAL FANTASY IX"
```

`--verificar` compara tamanho e conteúdo, acusa bancos ausentes ou extras e confere a ordem das camadas do projeto em `FolderNames` se houver um `Memoria.ini` na pasta comparada. A reconstrução dos 741 bancos foi conferida byte a byte contra a edição instalada.

## Fontes e edição

- Os JSONs de `camadas` agrupam o texto UTF-8 por camada e, para a camada base, por idioma. Os arrays representam trechos consecutivos do banco e preservam as quebras de linha e os comandos do Memoria, como `[TXID=…]`, `[STRT=…]` e `[ENDN]`.
- Os 42 bancos integrais da camada base são patches. `{{FF9:início:tamanho}}` referencia um intervalo de caracteres no banco da própria cópia Steam, com índice começando em zero. Os trechos escritos para o projeto aparecem diretamente nesses patches. A reconstrução expande as referências em memória.
- `manifesto.json` registra a ordem ativa das camadas e os SHA-256 dos bancos gerados e utilizados como base. Para reconstruir após editar um banco, use `--permitir-edicoes`. A opção aceita mudanças de conteúdo, com a mesma lista de arquivos e a mesma versão dos dados nativos.
- `efetivos.tsv` registra qual camada fornecia cada intervalo de IDs no carregamento cumulativo observado, incluindo os bancos originais e o BeatrixMod ativo na instalação usada na verificação. Os hashes cobrem o conteúdo das mensagens efetivas de cada grupo. Os arquivos distribuídos por terceiros continuam sujeitos à instalação e à ordem dos mods. [Carregamento dos bancos no Memoria](https://github.com/Albeoris/Memoria/blob/main/Assembly-CSharp/Memoria/Assets/Import/Fields/FieldImporter.cs)

Os nomes definidos em `BattlePatch.txt`, os scripts de campo e os demais recursos do mod são carregados fora destes bancos `.mes`. Reconstrua-os pelos procedimentos das respectivas fontes.
