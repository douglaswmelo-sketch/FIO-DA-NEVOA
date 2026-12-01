# Reconstruir a edição Steam

Esta edição reúne as 28 camadas ativas da campanha, do Novo Jogo na Vila dos Magos ao epílogo. O [manifesto](../mod_fonte/edicao_vigente/manifesto.json) fixa a ordem do Memoria e a assinatura SHA-256 de cada arquivo. A montagem lê a cópia Steam, aplica as fontes do projeto e confere os 2.294 arquivos antes de gerar o ZIP.

## Preparar os arquivos de base

- Uma instalação Windows de Final Fantasy IX Steam com Memoria. A referência da edição é o Memoria canary de 11/10/2026. Consulte o [guia Steam](EDICAO_TESTE_STEAM.md) para a configuração de partida.
- Python 3.10 ou posterior e Hades Workshop 0.52. Faça o checkout da `main` e instale as dependências abaixo na raiz do repositório.

```powershell
python -m pip install -r .\mod_fonte\geradores\consolidacao\requirements.txt
```

Abra a sua cópia Steam no Hades e grave dois arquivos em uma pasta de trabalho fora da instalação:

1. No **Unity Assets Viewer**, abra `p0data4` e exporte o modelo `assets/resources/models/2/8/8.fbx` como **FBX binário** a partir da versão **x64**. O arquivo de referência mede 38.042.080 bytes. O gerador usa o esqueleto e as animações dessa exportação para aplicar as duas formas de Glin.
2. Copie a pasta [pedra_camadas](../mapas/250/pedra_camadas) para a mesma pasta de trabalho. Abra **Tools > Background Editor > Converter**. Em **Background Image**, selecione `0.png` dentro da cópia. Em **Use Game Tiling**, selecione **Evil Forest/Trail**. Use resolução **32** e pressione **Apply**. O Hades cria `FBG_N04_EVFT_MAP072_EF_ENT_0.tex`.

Os valores SHA-256 esperados dos dois arquivos estão em [inventario.json](../mod_fonte/edicao_vigente/recursos/inventario.json), na seção `exportacoes`. O montador confere esses valores e lê os eventos e os bancos de texto diretamente dos arquivos Steam.

## Montar e conferir

A pasta de trabalho e a pasta que receberá o ZIP já devem existir. Escolha um destino novo para as camadas, fora da Steam e do checkout. Substitua os caminhos pelos da sua máquina.

```powershell
$jogo = 'D:\SteamLibrary\steamapps\common\FINAL FANTASY IX'
$exportacoes = 'D:\FioTrabalho'
python .\mod_fonte\geradores\consolidacao\reconstruir.py montar `
  --steam $jogo --saida "$exportacoes\camadas" `
  --fbx-vivi "$exportacoes\8.fbx" `
  --atlas-floresta "$exportacoes\FBG_N04_EVFT_MAP072_EF_ENT_0.tex" `
  --zip "$exportacoes\Fio_da_Nevoa_2026.12.01-teste1-cenas-visual.zip"
```

O programa valida os arquivos em uma pasta temporária e só então entrega as camadas. A opção `--zip` gera o pacote para o instalador do projeto. Para instalar, extraia `pacote_steam.py` do ZIP e passe o caminho desse pacote à opção `--archive` no [guia Steam](EDICAO_TESTE_STEAM.md).

O modo `verificar` confere as 28 camadas de uma montagem ou de uma instalação existente:

```powershell
python .\mod_fonte\geradores\consolidacao\reconstruir.py verificar --pasta $jogo
```

## Localizar as fontes

- Eventos e mapa-múndi em [geradores/consolidacao](../mod_fonte/geradores/consolidacao). A receita usa os eventos da cópia Steam como base e reproduz os arquivos ativos por camada. As fontes Hades representam os 74 campos e os dois mapas-múndi efetivos. Veja as instruções de exportação e importação junto das fontes.
- Diálogos, itens, itens-chave, habilidades e comandos em [textos/finais](../mod_fonte/textos/finais). Os textos seguem os bancos e IDs que o Memoria carrega, com português em `US` e inglês alternativo em `UK`.
- Lojas, batalhas, fundos, retratos, equipamentos e modelos em [edicao_vigente/recursos](../mod_fonte/edicao_vigente/recursos). Esta pasta referencia a arte autoral no Git e os fontes C# dos complementos.
- Geradores por etapa em [mod_fonte/geradores](../mod_fonte/geradores), incluindo Travessia, primeira lição e retrato de Glin. Os antigos `ato1_scripts.txt` e `ato1_textos.txt` documentam a base de trabalho do Ato 1.

### Abrir os eventos no Hades

Use os comandos a seguir para exportar a base original e materializar os scripts editáveis. O exemplo abre a Caverna de Gelo (campo 308). Remova `--campo 308` para gravar os 74 campos e os dois mapas-múndi. Use `--mundo 9000` para extrair apenas esse mapa-múndi.

```powershell
$hades = 'D:\HadesWorkshop\HadesWorkshop.exe'
$baseHades = "$exportacoes\base-hades"
$fontesHades = '.\mod_fonte\geradores\consolidacao\fontes_hades.py'
python $fontesHades comandos --steam $jogo --saida $baseHades
Push-Location (Split-Path -Parent $hades)
try {
  & $hades -i "$baseHades\exportar_hades.txt" -o "$baseHades\exportacao.log"
} finally {
  Pop-Location
}
python $fontesHades montar --base $baseHades --saida "$exportacoes\fontes-hades" --campo 308
```

Abra os arquivos `field-N.txt` em **Batch > Import Field Scripts** e os `world-N.txt` em **Batch > Import World Map Scripts**. Os numerais são os IDs usados pelo Hades. Para reproduzir a edição de teste com os mesmos bytes da Steam, use `reconstruir.py montar`, que aplica a receita verificada inclusive onde a recompilação do Hades muda o binário.

## Verificação da edição

- A reconstrução em uma pasta isolada, com os bancos da Steam e os dois exports de referência, conferiu 1.323 eventos, 860 bancos de texto e 111 recursos.
- A camada da revisão recompõe o modelo de campo de Glin com a pose de vínculo das animações nativas. As texturas creme e vermelho ficam junto do FBX, onde o importador as procura.
- O Hades recompilou 73 dos 76 scripts editáveis com os mesmos bytes nos sete idiomas. A receita da edição reproduz todos os eventos, incluindo os campos 308, 1651 e 1652, nos quais a recompilação muda a representação binária.
- Os seis complementos C# foram recompilados e comparados aos binários de referência com o [verificador dos plugins](../mod_fonte/edicao_vigente/recursos/validar_dlls.py). A comparação desconsidera a data do arquivo PE e os identificadores aleatórios que o compilador gera.
- No campo 308, Glin entra no nível 15 com Manguito de Duas Linhas, Fio de Mãos Dadas, bastão básico, chapéu de couro e camisa de couro. O conjunto 16 é usado nessa cena. Cura vem do conjunto de habilidades 120.

O [roteiro de primeira partida](roteiros/TESTE_CAMPANHA_COMPLETA.md) enumera as verificações de jogabilidade que começam com um Novo Jogo.
