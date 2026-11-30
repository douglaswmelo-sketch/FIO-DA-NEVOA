# De Cid a Burmecia

Na saída da Caverna de Gelo, com Glin no grupo, escolha **Embarcar com Cid**. Na ponte da nave, o cristal de Mikoto reage ao fragmento de gelo e aponta os quatro destinos restantes. Fale com Cid e escolha **Descer em Burmecia**. No portão, Freya conta o que aconteceu na cidade. A rua em que os burmecianos ficaram presos é o começo da etapa seguinte.

## O que conferir no teste

1. Na cena de Kuja, Vivi guarda o **Fragmento de Gelo**. A descrição aparece na lista de itens-chave. Em um save anterior que já chegou à saída, o jogo registra o fragmento ao embarcar.
2. Glin pode usar **Cura** pelo comando de magia branca. A habilidade nativa é **Cure** quando exibida em inglês. Selecione um personagem ferido no menu e confirme o custo de 6 MP. Em um save anterior, entre na área da saída da Caverna com Glin no grupo para receber o conjunto novo.
3. Na nave, confirme se a conversa ocorre uma vez por embarque e se o controle volta a Vivi. Fale novamente com Cid para seguir até Burmecia ou voltar à Caverna.
4. No portão de Burmecia, confira a resposta à chuva, a chegada de Freya e o retorno à nave pela saída sul. A entrada para o bairro mostra que a passagem ainda está bloqueada.
5. A saída da Caverna oferece embarcar com Cid ou ficar na Caverna. A Floresta é acessada depois de Cleyra e o moinho de Dali fica no Ato 3.

O fragmento de gelo é um item-chave. A conversa da Caverna diferencia a estabilização por proximidade, a tentativa individual com três peças e o padrão de um Genoma, e o tratamento coletivo com as cinco peças e a matriz de Dali.

## Reprodução do complemento Memoria

Passe ao gerador os exports locais do jogo, os campos e textos da **Lição do Glin** e o campo 311 da **Incursão de Dali**. Sem o parâmetro do Hades, o gerador escreve os arquivos de importação. Com o Hades, gera também o pacote para Steam e inclui os itens-chave e o conjunto de magia do Glin.

```powershell
python gerar_ponte.py --stock <scripts_originais> --glin-campos <licao_glin_campos.txt> --glin-textos <licao_glin_textos.txt> --dali-caverna <campo-311.txt> --out <build> --hades <HadesWorkshop.exe> --hades-config <pasta-com-ScriptAPI-e-HadesWorkshop.conf> --game <pasta-do-FFIX-Steam> --contraluz <pasta-OFioDaNevoaContraluz>
```

Na configuração do Memoria, coloque o novo complemento acima de **OFioDaNevoaIncursaoDali**, **OFioDaNevoaLicaoGlin** e **OFioDaNevoaContraluz**. A compilação substitui os campos 308, 311, 2850 e 750 e os bancos de texto 8, 186 e 77.

| Local | Transição para a campanha |
| --- | --- |
| Caverna, cena de Glin | Campo 308 registra a posse do gelo e ensina Cura |
| Saída da Caverna | Campo 311 abre 2850/693 |
| Ponte da nave de Cid | Campo 2850 abre 750/692 ou retorna à Caverna |
| Portão de Burmecia | Campo 750 retorna à nave por 2850/694 |
