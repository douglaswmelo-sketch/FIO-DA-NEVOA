# A Vila ao Amanhecer

O filme abre a opção **Novo Jogo** do Fio da Névoa na versão Steam. O campo 70 pede a reprodução antes de iniciar a música de campo. No fim, o jogo aplica a configuração já existente de Vivi e segue para a aula na Vila, campo 1462. A tecla **Esc** encerra o vídeo e segue pelo mesmo roteiro. **Continuar** e **Carregar Jogo** usam o caminho normal do respectivo save.

## Pacote Memoria

- Camada `OFioDaNevoaAbertura` com os sete scripts de campo compilados para `evt_alex1_ts_opening.eb.bytes`.
- `StreamingAssets/Scripts/Memoria.Scripts.OFioDaNevoaAbertura.dll` inscreve o gancho no loop do jogo. Os estados 1, 2 e 3 em `VAR_GenUInt8_246` correspondem a pedido, reprodução e conclusão. O estado está no mapa de abertura e é zerado antes de entrar na Vila.
- `StreamingAssets/ma/FMVFioAbertura.bytes` contém Theora/Ogg a 1280 × 720 e 15 fps. O MP4 de conferência conserva o master a 1600 × 900 e 24 fps.
- `StreamingAssets/Assets/Resources/Sounds/Sounds02/Movie_/FMVFioAbertura.akb.bytes` contém a trilha original de 33 segundos com o cabeçalho de áudio usado pelo jogo.

A extensão usa um slot de reserva da tabela de FMVs durante o filme e restaura a entrada ao sair. Confere a presença e o cabeçalho dos dois arquivos antes de abrir o player. Se faltar mídia, se o player falhar ou se o módulo não estiver carregado, o caminho de Novo Jogo tem saída para a mesma Vila.

## Gerar

`--base` recebe o export do campo 70 do Ato 1 balanceado. `--hades` deve apontar para o Hades Workshop com `ScriptAPI.txt` que inclua as instruções do Memoria.

```powershell
python gerar_abertura.py --base CAMPO70_BASE.txt --saida BUILD_ABERTURA --jogo FFIX_STEAM --hades HadesWorkshop.exe --master O_Fio_da_Nevoa_A_Vila_ao_Amanhecer.mp4 --audio FMVFioAbertura.akb.bytes --ffmpeg ffmpeg.exe
```

O gerador compila e reexporta o campo no Hades, valida os sete idiomas, compila a DLL contra as DLLs da instalação e grava a camada em `BUILD_ABERTURA/steam`. Na Steam, o diretório ativo é `OFioDaNevoaAbertura`, acima de `OFioDaNevoaFimAto3` em `FolderNames` e `Priorities` do Memoria.

## Conferir no jogo

1. Abra **Novo Jogo** e deixe o filme terminar. A cena da aula deve começar no campo 1462.
2. Em outro **Novo Jogo**, pressione **Esc** durante o filme. A aula deve começar pelo mesmo caminho.
3. Abra **Continuar** em um jogo existente. O jogo deve retomar o ponto salvo.

O primeiro campo depois do filme pode gravar o autosave normal de Novo Jogo. Use os slots de salvamento existentes que deseja preservar.
