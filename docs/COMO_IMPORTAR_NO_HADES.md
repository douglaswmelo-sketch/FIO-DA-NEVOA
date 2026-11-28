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


## Gerar a Travessia do Vivi

Use o pacote do Ato 1 que já está no repositório como base. No Hades Workshop, exporte o **campo 504** e o **bloco de texto 63** da instalação Steam. O ID aparece no cabeçalho `#HW fileid` de cada exportação. Se a exportação tiver criado arquivos numerados, confira o cabeçalho em vez do nome.

O Hades Workshop pode gerar essas duas exportações em modo de comandos (`HadesWorkshop.exe -i comandos.txt -o hades.log`). No arquivo de comandos, use `open` com o caminho do `FF9_Launcher.exe`, seguido das instruções abaixo. Use uma pasta de trabalho fora da instalação.

```text
load field text world
export script field "field_504.txt" 504
export text "textos_63.txt" 63
exit
```

Na raiz do repositório, com as exportações nessa pasta ou com seus caminhos completos:

```powershell
python mod_fonte/geradores/travessia.py --scripts mod_fonte/ato1_scripts.txt --textos mod_fonte/ato1_textos.txt --porao field_504.txt --textos-originais textos_63.txt --saida travessia-gerada
```

O gerador escreve os dois arquivos novos em `travessia-gerada`. Para aplicar só os dois mapas e as falas da Travessia sobre o projeto atual, use também `--somente-travessia`. Nesse caso, importe `travessia_textos.txt` e `travessia_scripts.txt`, nessa ordem. Confira o log de cada importação. Para validar a exportação Steam, use uma pasta nova para evitar que o Hades substitua os arquivos já carregados pelo Memoria. Coloque também `mod_fonte/mod_dados/travessia/BattlePatch.txt` na raiz da pasta da Travessia. Esse ajuste vale para a batalha dos guardas na fase 12010. O `BattlePatch.txt` principal continua responsável pela Caverna de Gelo.

Teste a rota com um save de antes de sair da Vila dos Magos. Passe pela trilha, veja Vivi no mapa-múndi, siga pela ponte e pelo porão até o cais. Na ponte, confirme que aparecem dois guardas e que o diálogo continua após a vitória. No cais, verifique se pode mover Vivi, abrir o menu e ir à cozinha.

## Gerar o balanceamento da Travessia

Na raiz do repositório, gere os arquivos de campo e mapa-múndi a partir do pacote de origem do Ato 1.

```powershell
python mod_fonte/geradores/balancear_travessia.py --scripts mod_fonte/ato1_scripts.txt --mundo mod_fonte/mapa_mundi/mundo_vivi.txt --saida balanceamento-travessia
```

Com os campos e o mapa-múndi carregados no Hades Workshop, importe `balanceamento_campos.txt` e `balanceamento_mundo.txt` como scripts. No modo de comandos, o Hades precisa carregar `ScriptAPI.txt` do seu diretório de trabalho para reconhecer os comandos estendidos do campo 70. Exporte os assets Steam para uma pasta separada e coloque-a acima da pasta da Travessia e do mod principal na lista do Memoria.

Comece em **Novo Jogo** para verificar HP, MP e inventário iniciais. No caminho direto até Conde Petie, registre quantos encontros aleatórios apareceram, os adversários sorteados e quanta cura ou magia Vivi usou. O cais continua sendo o final do teste.
