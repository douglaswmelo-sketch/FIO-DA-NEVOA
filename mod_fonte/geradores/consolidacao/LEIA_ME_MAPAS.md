# Eventos de campo e mapa-múndi

A edição reúne 74 campos e dois scripts do mapa-múndi ativos. Cada evento tem sete variantes de idioma. A receita também preserva versões de camadas de prioridade inferior, num total de 1.225 arquivos em 25 camadas.

## Reconstruir os arquivos instaláveis

Execute a partir da raiz do repositório. O comando lê o `StreamingAssets/p0data7.bin` da instalação local e grava os arquivos em uma pasta de montagem separada. A receita verifica o SHA-256 de cada base e de cada binário reconstruído.

```powershell
py -m pip install UnityPy==1.25.4
py mod_fonte/geradores/consolidacao/eventos.py --steam "C:\SteamLibrary\steamapps\common\FINAL FANTASY IX" --saida "C:\Fio\montagem"
```

## Abrir os scripts finais no Hades Workshop

1. Gere os comandos de exportação do original da Steam.

   ```powershell
   py mod_fonte/geradores/consolidacao/fontes_hades.py comandos --steam "C:\SteamLibrary\steamapps\common\FINAL FANTASY IX" --saida "C:\Fio\hades-base"
   ```

2. No PowerShell, entre na pasta do Hades Workshop 0.52, que contém `HadesWorkshop.exe` e `ScriptAPI.txt`. Execute o lote e confira o log de exportação.

   ```powershell
   .\HadesWorkshop.exe -i "C:\Fio\hades-base\exportar_hades.txt" -o "C:\Fio\hades-base\exportar.log"
   ```

3. Volte à raiz do repositório e monte os scripts desejados. Cada arquivo gerado tem o cabeçalho `#HW filetype` reconhecido pelo editor. Sem `--campo` ou `--mundo`, o comando gera todos os scripts. Os argumentos podem ser repetidos.

   ```powershell
   py mod_fonte/geradores/consolidacao/fontes_hades.py montar --base "C:\Fio\hades-base" --saida "C:\Fio\hades-final" --campo 1451 --mundo 9000
   ```

4. Importe `field-1451.txt` ou `world-9000.txt` pela função de importação de scripts do Hades. Na linha de comando, use `import script "C:/Fio/hades-final/field-1451.txt"` depois de abrir a Steam e carregar `field text world`.

Os JSON de `mod_fonte/geradores/consolidacao/fontes_hades` contêm as linhas acrescentadas ou substituídas em cada campo ou mapa-múndi, organizadas pela camada que prevalece na edição. Os textos originais de base são exportados localmente pelo Hades.

A recompilação textual conferiu 511 dos 532 binários prioritários. Os campos 308, 1651 e 1652 têm diferenças quando recompilados pelo Hades. Use `eventos.py` para conservar a versão instalada inteira. Alterações futuras nesses campos pedem nova validação da saída compilada.
