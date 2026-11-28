# Como importar as mudanças no Hades Workshop (passo a passo para o Douglas)

Use isto sempre que o GPT entregar um `ato1_scripts.txt` e/ou `ato1_textos.txt` novos.

## Uma vez por sessão: abrir
1. Feche o jogo. Abra `FFIX - PARTE II\HadesWorkshop\HadesWorkshop.exe` (sem "executar como administrador").
2. **File > Open**, escolha `FF9_Launcher.exe` na pasta do jogo. No aviso "non-modded backup DLL", clique **OK**.
3. Aba **Environment**, clique na subaba **World Map** e espere carregar (uns 20 s); depois **Fields** (uns 25 s).
4. **File > Open Mod**: caminho `C:\Users\Douglas\Desktop\FFIX - PARTE II\mod_fonte\O_Fio_da_Nevoa_v2.hws`, **Import**.
   Espere "Data successfully imported", **OK**.

## Importar
5. Copie os arquivos novos do GPT para `mod_fonte` (substituindo os antigos).
6. **Batch > Import Texts**: caminho `...\mod_fonte\ato1_textos.txt`, **Ok** (às vezes precisa clicar 2 vezes).
   Espere uns 50 s. Na janela de Log tem que estar **Error(s): 0**. Se tiver erro, copie o texto do log e mande ao GPT.
7. **Batch > Import Field Scripts**: `...\mod_fonte\ato1_scripts.txt`, **Ok**. Espere até 1 min e meio. **Error(s): 0**.
8. (Só se o GPT mandar mudança no mapa-múndi) **Batch > Import World Map Scripts** com o arquivo indicado.

## Salvar
9. **File > Save Mod**: `...\mod_fonte\O_Fio_da_Nevoa_v2.hws`, **Save**.
10. **File > Save Steam Mod**: pasta `E:\SteamLibrary\steamapps\common\FINAL FANTASY IX\OFioDaNevoa`, **Ok**.
    Espere "Steam modded files successfully created".
11. Confira que continuam na pasta do mod: `BattlePatch.txt`, `DictionaryPatch.txt`,
    `StreamingAssets\Data\...` (Glin e lojas) e `StreamingAssets\Assets\Resources\Models`. Se sumir algo, copie de volta
    de `mod_fonte` / do GitHub.

## Testar
12. Abra o jogo pelo Steam (o Memoria carrega o mod). Use um save de antes do ponto a testar.
13. Mande ao GPT: prints, o que esperava e o que aconteceu, e se possível o fim do arquivo
    `FINAL FANTASY IX\Memoria.log` (mostra por quais mapas o jogo passou e erros).

## Problemas já conhecidos
- Se o HW fechar ao importar: tire a pasta `OFioDaNevoa\StreamingAssets\Assets` temporariamente, importe e devolva.
- Nunca exportar nada do Unity Assets Viewer para dentro da pasta do jogo.
