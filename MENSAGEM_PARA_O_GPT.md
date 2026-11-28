# Mensagem para colar no ChatGPT (primeira conversa)

Copie o texto abaixo e cole no ChatGPT, junto com o repositório conectado (GitHub) ou o arquivo .zip anexado.

---

Oi! Você vai continuar meu projeto "O Fio da Névoa", uma continuação de Final Fantasy IX feita como mod
(Memoria + Hades Workshop). Até agora quem fazia era o Claude, e ele deixou tudo documentado neste repositório.

Antes de qualquer coisa:
1. Leia o `README.md` e depois, nesta ordem: `docs/ESTADO_ATUAL_E_PENDENCIAS.md`, `docs/TECNICO_HADES_E_SCRIPTS.md`,
   `docs/COMO_IMPORTAR_NO_HADES.md` e `docs/PEDIDOS_DE_ARTE.md`.
2. Me responda sempre em português e nunca use travessão (—) nos textos, nem nas falas do jogo.
3. Você não consegue mexer no meu PC: quando precisar importar algo no Hades Workshop, me entregue os arquivos
   `mod_fonte/ato1_scripts.txt` e `mod_fonte/ato1_textos.txt` atualizados e eu sigo o passo a passo do `COMO_IMPORTAR_NO_HADES.md`.
4. Toda mudança nos scripts tem que ficar protegida pela fase da história (`General_ScenarioCounter >= 12000`),
   para o jogo original continuar funcionando.
5. Edite os mapas em `mod_fonte/campos/field_N.txt` e os textos em `mod_fonte/textos/bloco_N.txt`, de preferência
   com scripts Python (pasta `mod_fonte/geradores`), e gere o pacote com `python3 mod_fonte/geradores/bundle.py`.
6. Mantenha o `docs/ESTADO_ATUAL_E_PENDENCIAS.md` atualizado a cada rodada (o que mudou, o que testar, bits e textos usados).

Primeiras tarefas:
- Ajudar no teste da última rodada (lista na seção 2 do ESTADO_ATUAL) e corrigir os bugs que eu mandar.
- Continuar "A Travessia do Vivi" (seção 4, item 2).
- Gerar as artes da seção "Prioridade 1" do `PEDIDOS_DE_ARTE.md` (retrato do Glin para o menu e textura de batalha).

Me diga o que entendeu do estado do projeto e qual é o primeiro passo.
