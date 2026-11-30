# Incursão de Dali

## Teste pela rota de campanha

1. Depois do ataque à Vila, volte ao balão e fale com Cid na ponte. Escolha **Descer em Dali**.
2. No moinho, aproxime Vivi do alçapão e confirme para abrir. No porão, siga pelo corredor e pelas portas que descem. A sala com a conversa de Mikoto e Eiko antecede a oficina.
3. Examine o registro na oficina. Eiko e Carbuncle mostram a passagem para as cápsulas. Quem trouxe o Vidro de Contraluz do cais pode revelar uma anotação adicional com a luz rente ao papel.
4. Para voltar à nave, refaça os corredores e suba pela escada do primeiro porão. A porta do moinho devolve à ponte de Cid.

O [roteiro da campanha](TESTE_CAMPANHA_COMPLETA.md) liga a oficina ao resgate dos alunos, à retomada de Alexandria e ao Coração da Âncora.

## Reprodução no Hades Workshop

Gere antes `contraluz_campos.txt` e `contraluz_textos.txt` com a etapa de Contraluz. Passe esses arquivos e a pasta `scripts_originais` ao `gerar_incursao.py`. Use Python 3.10 ou mais recente.

```powershell
python gerar_incursao.py --stock <scripts_originais> --contraluz <contraluz_campos.txt> --contraluz-textos <contraluz_textos.txt> --out <diretorio_de_build>
```

Abra a instalação Steam no Hades, importe `incursao_textos.txt` e cada `campo-*.txt` em operações individuais. Exporte os assets de campo e texto para uma pasta Memoria. Coloque a pasta acima de `OFioDaNevoaContraluz` para que as versões da Caverna e da oficina desta incursão tenham prioridade. A instalação continua usando o catálogo e o cais do mod de Contraluz.

| Campo | Ida | Volta |
| --- | --- | --- |
| 356, moinho | Alçapão → 404/11 | Porta → estrada ou Caverna, conforme a origem |
| 404, porão | Corredor → 406/35 | Escada → 356/35 |
| 406, subsolo | Porta → 407/36 | Porta → 404/36 |
| 407, depósito | Portão → 408/37 | Portão → 406/37 |
| 408, depósito | Portão → 403/38 | Portão → 407/38 |
| 403, produção | Porta → 405/39 | Porta → 408/39 |
| 405, oficina | Registro de Contraluz | Porta → 403/40 |

A rota usa o caminho dos mapas e a animação original do alçapão. As passagens são exploráveis com Vivi e servem como infiltração antes dos confrontos do ato. Os encontros do mapa-múndi da Travessia do Ato 1 seguem na configuração já instalada.
