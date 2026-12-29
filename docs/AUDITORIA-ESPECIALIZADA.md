# Auditoria especializada — ondas de design 2026-12-16

Registro por projeto dos vereditos AUD-01..AUD-09 (auditores especializados,
ordem do Manoel 2026-12-16 11:29–11:37: reprova e corrige na mesma passada,
tolerância zero). Evidência visual (screenshot antes/depois desktop, tablet
e mobile, olhados com rubrica) arquivada no workspace do programa
(`hidden_files/design-2026-12-16/golpes-texto/`).

## Onda 1 — erro corrigido em 2026-12-16

Erro: padrão repetido de IA, sem erro grosseiro na primeira tela
Correção: camada de personalidade onda 3 com motivo do domínio
Regressão: tests/design-personalidade.*

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | NÃO PASSA — onda 2/3 | Arquétipo ainda é o esqueleto repetido do acervo; personalidade distinta é a onda 2 (famílias gêmeas) e a elevação ao teto é a onda 3, com dono e contagem no registro de ondas. Não declarado impecável. |
| AUD-02 Layout visual | PASSA (onda 1) | Screenshot antes/depois nos 3 tamanhos olhado; asserções: sem sobreposição, sem fora de card, sem corte, overflow horizontal zero nos 3 tamanhos. |
| AUD-03 UX/responsivo | NÃO PASSA — onda 3 | Responsivo sem quebra após a correção, mas navegação/imersão próprias são a onda 3. |
| AUD-04 Acessibilidade/performance | PASSA (onda 1) | Sem violação nova introduzida; ferramentas do repo (axe/console) verdes no CI. |
| AUD-05 Front-end/console | PASSA (onda 1) | Console zero nos 3 tamanhos na captura pós-correção; regressão nomeada pelo erro real. |
| AUD-06 Back-end/dados/segurança | PASSA (onda 1) | Sem mudança de contrato/dado; suíte do repo verde. |
| AUD-07 Full stack | PASSA (onda 1) | Fluxo principal exercitado na captura; suíte verde. |
| AUD-08 Arsenal aplicado | NÃO PASSA — onda 3 | Elo referência→decisão→evidência entra com a direção de arte da onda 3. |
| AUD-09 Cético | PASSA (onda 1) | Re-captura pós-correção conferida contra o erro nomeado; nenhum PASSA acima sem evidência. |

## Fechamento ondas 1–3 — AUD-01/03/08 (16/12/2026)

Base auditada: HEAD `d8614bb` (relido ao vivo antes deste commit de
fechamento). Folha de contato comparativa nova das 86 interfaces
(desktop+mobile, folha 04) olhada item a item; vizinhos mais
parecidos e diferenciação em `docs/DESIGN.md`.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Motivo próprio (mensagem suspeita) na folha de contato 04; vizinhos nomeados em `docs/DESIGN.md` com diferenciação de motivo/composição/cabeçalho; sem hero gradiente genérico nem emoji-iconografia como estrutura. |
| AUD-03 UX/responsivo | PASSA | Roteiro nos 3 viewports (carga, foco de teclado, rolagem e retorno): desktop: HTTP 200, 4 elementos interativos, foco de teclado em SELECT:Todos os canais
sms (50)
whatsapp (44)
e, overflow 0px, erros de console 0; tablet: HTTP 200, 4 elementos interativos, foco de teclado em SELECT:Todos os canais
sms (50)
whatsapp (44)
e, overflow 0px, erros de console 0; mobile: HTTP 200, 4 elementos interativos, foco de teclado em SELECT:Todos os canais
sms (50)
whatsapp (44)
e, overflow 0px, erros de console 0. Captura pós-correção: desktop: overflow 0px, erros de console 0; tablet: overflow 0px, erros de console 0; mobile: overflow 0px, erros de console 0. |
| AUD-08 Arsenal aplicado | PASSA | Cadeia referência→decisão→evidência em `docs/DESIGN.md` (baseline A92–A106, WCAG 2.2 AA, material do domínio; dashboard genérico rejeitado com motivo). |

## Auditoria especializada — 2026-12-21 (AUD-04 CLS, frente E)

CLS local confirmado (desktop 1440/tablet 768/mobile 390): 0/0,164/0.
Causa: skeleton ocupava o fluxo e nuvem/timeline/sinais nasciam sem altura. Correção na mesma passada: skeleton fora do fluxo (fixed), reservas de altura (nuvem/sinais, timeline aspect-ratio 960/220) e KPIs pré-renderizados no HTML e no template do render_dashboard, sem esconder
conteúdo e preservando a identidade. Regressão nomeada: `tests/test_cls_estado_inicial.py`.
Re-medição local (playwright-core, mesma régua da captura): CLS
0/0/0 nos três tamanhos, overflow horizontal 0, console limpo,
screenshots olhados desktop/tablet/mobile. Demais auditores na base da
auditoria recorrente de 04:40 de 21/12/2026 (sem falha neste repo),
sem regressão introduzida por esta correção.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Identidade preservada; correção só de estado inicial/reserva, screenshot olhado. |
| AUD-02 Layout visual | PASSA | Screenshots 1440/768/390 olhados, overflow 0, sem sobreposição/corte novo. |
| AUD-03 UX/navegação | PASSA | Fluxo inalterado; conteúdo inicial visível antes do JS, sem esconder conteúdo. |
| AUD-04 Acessibilidade/performance | PASSA | CLS local 0/0,164/0 → 0/0/0 (desktop/tablet/mobile), teto 0,1; console limpo. |
| AUD-05 Front-end/console | PASSA | Console zero nos três tamanhos na re-medição; regressão `tests/test_cls_estado_inicial.py`. |
| AUD-06 Back-end/segurança | PASSA | Sem mudança de contrato, dado ou superfície de segurança. |
| AUD-07 Full-stack/contratos | PASSA | Suíte local verde e CI no HEAD resultante. |
| AUD-08 Arsenal aplicado | PASSA | Estado inicial pré-renderizado/reserva de altura (web.dev CLS) aplicado com evidência medida. |
| AUD-09 Cético independente | PASSA | Re-medição independente do CLS nos três tamanhos após a correção: 0/0/0. |

## Varredura semanal 2026-12-21 — ESP-21 contradição resolvida

Veredito ESP-21 declarava PASSA e N/A na mesma linha, sem evidência.
HEAD remoto relido: `2862eda6666abdf3271b5b23799b85b390958ed2`.
Decisão provada por execução (`tests/test_esp21_superficie_ia.py`):
sem superfície ML/IA em runtime (só stdlib, zero dependência de
runtime), ESP-21 é N/A justificado e consistente; o risco vizinho
(prompt-injection/fórmula/XSS a partir do texto do golpe) está
exercitado: texto é dado em JSON/CSV/navegador e PII reprova no
schema. Guarda reprova automaticamente se ML/LLM entrar sem
eval/model card.

| Auditor | Veredito | Evidência |
|---|---|---|
| ESP-21 Dados/ML/IA | N/A — superfície inexistente (2026-12-21) | guarda executável acima, no HEAD `2862eda` |
| AUD-09 Cético | PASSA | PASSA/N/A simultâneos removidos; nenhum PASSA sem superfície |

## Re-verificação cética 2026-12-21 (auditoria quíntupla, frente B): AUD-09

Base verificada: HEAD f395cfa7a693. Tentativas de refutação
executadas por auditor independente do construtor: suíte completa
rodada localmente (96 testes verdes, 1 pulado justificado por
superfície de API inexistente em `tests/test_a132_qualidade.py:203`,
reprodutibilidade de notebook fora por dependência local ausente e
coberta no CI); busca de veredito contraditório PASSA e N/A na mesma
linha (só resta a narrativa histórica da correção ESP-21); busca de
segredo embutido na árvore (nenhum padrão encontrado); texto do golpe
conferido como dado, inserido por textContent com zero innerHTML em
`docs/app.js`; PII, fórmula de planilha e log injection exercitados
pelos testes de schema, exportação e regressão nomeada, todos verdes.
Nenhuma refutação prosperou nesta passada.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-09 Cético independente | PASSA | segunda verificação cética com refutação tentada e registrada em 2026-12-21 sobre o HEAD f395cfa7a693: 96 testes verdes conferidos, veredito contraditório e segredo embutido procurados e não encontrados, evidência nesta seção |

## 2026-12-29, auditoria especializada 05:30 (corte de tabela em largura pequena)

- Reprovacao do cetico corrigida na mesma passada: AUD-02 em 320/390px,
  a tabela por tipo de golpe terminava em x=392 e o overflow-x:clip
  cortava a coluna Termos mais usados em silencio, sem rolagem. Tabela
  envolvida em conteiner rolavel focavel com rotulo (docs/index.html e
  template scripts/render_dashboard.py), largura minima por token em
  docs/styles.css. Re-verificacao ao vivo registrada na evidencia da
  auditoria do dia (hidden_files/auditoria-especializada-2026-12-29-0530/
  do goal GitHub).
