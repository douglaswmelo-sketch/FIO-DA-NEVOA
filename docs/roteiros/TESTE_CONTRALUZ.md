# Vidro de Contraluz em Dali

O Vidro de Contraluz estreia numa sala lateral da antiga fábrica de Dali. Eiko usa a luz de Carbuncle para ler uma anotação raspada, e o trecho revela como alguém ali tentava tratar os magos pelo nome. O registro sem assinatura é uma página extra do Caderno de Anotações.

## Teste na Steam

1. Carregue um save com Glin no grupo e confirme a interação no portal da saída da Caverna de Gelo. Escolha **Ir a Dali**. Na versão de teste, Eiko já traz o vidro recebido no cais de Alexandria.
2. Em Dali, examine o ponto com **!** onde Vivi começa. Escolha **Para o teto** para ver o reflexo espalhar na sala. A cena devolve a escolha na hora. **Rente ao papel** revela a anotação.
3. Confira **Vidro de Contraluz** e **Caderno de Anotações** na bolsa de itens-chave. A releitura também fica disponível no registro em Dali. O Caderno é entregue uma vez.
4. Para sair, escolha **Voltar à caverna** no registro ou siga para a saída ao lado. No portal da caverna, o acesso à Floresta continua na opção **Ir para a floresta**.

A prévia usa o brilho de campo para a resposta de Carbuncle. O contador da história é conservado nos dois sentidos, e a entrada nativa de Dali conserva seus eventos. O jogo guarda a descoberta no bit 13027. O Vidro é o item-chave 1002, e o Caderno é o 1003.

## Gerar o mod

Gere os campos de Até a Pedra e use o arquivo resultante `ate_a_pedra_campos.txt` como entrada da Caverna. Exporte do seu FFIX o campo 405 e o bloco 50 do Hades. Execute na raiz do repositório.

```powershell
python mod_fonte/geradores/contraluz/contraluz.py --caverna build/ate_a_pedra/ate_a_pedra_campos.txt --dali-scripts CAMPO_405.txt --dali-textos BLOCO_50.txt --out build/contraluz
```

Importe `contraluz_textos.txt` e `contraluz_campos.txt` no Hades e exporte a pasta de mod Steam. Na linha de comando, deixe `ScriptAPI.txt` na pasta de trabalho do Hades. Adicione os textos dos itens ao pacote exportado.

```powershell
python mod_fonte/geradores/contraluz/itens_contraluz.py "PASTA DO MOD EXPORTADO"
```

Ative `OFioDaNevoaContraluz` acima de `OFioDaNevoaAteAPedra` no Memoria. O pacote usa os campos 311 e 405, o ID 228 do bloco 8 e os IDs 230–245 do bloco 50. As falas novas usam português no idioma US e inglês nos demais.
