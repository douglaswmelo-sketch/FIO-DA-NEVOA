# A Vila ao Amanhecer

O filme de 33 segundos começa com o plano aprovado de Vivi na porta. O bosque abre o espaço, dois alunos observam o reflexo na água, a câmera passa pelo cemitério e um deles oferece a mão a Vivi. A trilha e o ambiente são originais. Os movimentos foram animados em camadas a partir dos quadros da abertura.

| Tempo aproximado | Plano |
| --- | --- |
| 0–6,5 s | Vivi ouve o bosque e levanta o olhar no batente. |
| 6,5–13,2 s | O caminho, os telhados e a ponte surgem com a primeira luz. |
| 13,2–21,2 s | Os alunos observam a água durante a primeira lição. |
| 21,2–26,4 s | A luz alcança as pedras e as flores do cemitério. |
| 26,4–33 s | Um aluno estende a mão para Vivi. |

## Teste em jogo

1. Abra o jogo pela Steam e selecione **Novo Jogo**.
2. Após o filme, confira se a aula começa na Vila dos Magos e siga a sequência até ganhar o controle de Vivi.
3. Em outro jogo novo, pressione **Esc** durante o filme e confira se a aula começa no mesmo ponto. Confirme o nível 12 de Vivi quando o menu estiver disponível.

## Arquivos e montagem

As imagens, a prévia aprovada e os pedidos usados na ferramenta de imagem integrada estão em `artes/abertura`. Os geradores da montagem, da trilha e do pacote Steam estão em `mod_fonte/geradores/abertura`. A montagem Python usa NumPy, OpenCV e FFmpeg.

```powershell
$g = 'mod_fonte/geradores/abertura'
python "$g/audio/gerar_ambiente.py" --saida ambiente.wav
python "$g/audio/gerar_abertura.py" --ambiente ambiente.wav --saida abertura.wav
python "$g/animar_abertura.py" --quadros artes/abertura/quadros --aprovado artes/abertura/plano_aprovado.mp4 --audio abertura.wav --ffmpeg <ffmpeg.exe> --out abertura.mp4
```

O master de revisão roda a 24 quadros por segundo. O pacote Steam usa vídeo Theora de 1280 × 720 a 15 quadros por segundo e áudio separado no formato AKB do Memoria. A edição do campo 70 solicita o vídeo em **Novo Jogo** e segue para o campo 1462. O suporte da extensão cobre fim normal, tecla Esc e ausência dos arquivos de mídia.

O vídeo Theora publicado está em partes binárias com verificação SHA-256. Para recuperar o arquivo idêntico ao instalado na Steam, use o recompositor.

```powershell
python "$g/integracao/recompor_fmv.py" artes/abertura/midia_steam/FMVFioAbertura.partes FMVFioAbertura.bytes
```

A faixa `FMVFioAbertura.akb.bytes` está pronta em `artes/abertura/midia_steam`.
