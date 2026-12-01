# O Fio da Névoa na Steam

A edição `2026.11.30-teste1` inclui os três atos, a retomada de Alexandria e o epílogo de Iifa. Abra **Novo Jogo** no FFIX Steam com Memoria e selecione **English (US)** para jogar com as falas em português. A abertura em vídeo continua pausada.

Consulte o [roteiro de teste da campanha](roteiros/TESTE_CAMPANHA_COMPLETA.md) e o [estado dos capítulos e catálogos](roteiros/ESTADO_EDICAO_TESTE.md). A prioridade é testar a rota inteira e registrar o mapa e a última ação se o controle ou a história pararem de avançar.

As fontes no GitHub permitem montar as 27 camadas vigentes, incluindo o modelo e o traje creme e vermelho de Glin, com os arquivos da sua própria cópia Steam. [Guia de reconstrução](https://github.com/douglaswmelo-sketch/FIO-DA-NEVOA/blob/main/docs/RECONSTRUIR_EDICAO_STEAM.md)

## Instalar o ZIP

O ZIP contém as camadas ordenadas do projeto e um manifesto que confere os arquivos. Os nomes das pastas são mantidos porque o Memoria usa sua prioridade para resolver campos e localizar as DLLs das batalhas. É necessário ter o jogo Steam e o Memoria instalados. A referência visual de campo é a instalação com Moguri do projeto.

Feche o jogo, extraia `pacote_steam.py` do ZIP para a mesma pasta do arquivo e abra o PowerShell nessa pasta. Use Python 3.10 ou posterior. No comando, indique sua pasta do jogo se o caminho for diferente.

```powershell
python .\pacote_steam.py instalar --archive .\Fio_da_Nevoa_2026.11.30-teste1.zip --game 'E:\SteamLibrary\steamapps\common\FINAL FANTASY IX'
```

O instalador confere os arquivos existentes, copia as pastas que faltam e guarda a configuração anterior como `Memoria.ini.pre-fio-2026.11.30-teste1`. As camadas da campanha ficam no topo da ordem. Os demais mods conservam a ordem relativa. A configuração ativa usa `MergeScripts = 0` para a precedência de mapas e `NoRandomEncounter = 0` para permitir os encontros previstos.

O manifesto lista os arquivos do complemento. A instalação usa a cópia Steam do jogador para o jogo, o Memoria e os fundos do Moguri. Os saves ficam na instalação do jogador. Uma pasta de mod de nome igual com conteúdo diferente precisa de um perfil de teste separado ou da conferência daquela pasta antes de instalar.

## Exportar uma edição a partir da instalação

```powershell
python .\mod_fonte\geradores\edicao_teste\pacote_steam.py exportar --game 'E:\SteamLibrary\steamapps\common\FINAL FANTASY IX' --out .\Fio_da_Nevoa_2026.11.30-teste1.zip --version 2026.11.30-teste1 --guide .\docs\EDICAO_TESTE_STEAM.md
```

Confirme que `FolderNames` e `Priorities` listam as mesmas camadas do Fio da Névoa na mesma ordem. O export lê essas duas listas e arquiva as camadas ativas do projeto. Para montar uma edição antes de ativar o complemento, use `--first` com a pasta validada do complemento novo. Os pesos, textos, imagens e eventos são preparados nos respectivos geradores em `mod_fonte/geradores`. A compilação de desenvolvimento depende dos arquivos da edição Steam e dos exports do Hades.

O complemento desta edição é montado com `gerar_edicao_teste.py`, a build 02 de FechoHistoria e a build 03 de RevisaoCampanha. Passe a pasta que contém essas builds em `--work`, a instalação em `--game`, o executável em `--hades` e um diretório novo em `--out`. O resultado `OFioDaNevoaEdicaoTeste` fornece o diretório para `--first`.
