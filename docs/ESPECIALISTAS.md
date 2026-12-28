# Especialistas por disciplina — golpes-texto (A110/F93)

Vereditos amarrados ao HEAD base `aff44ef6e37bc68445819e18fc825a9022cfafbe` e ao commit que contém
este arquivo (correção do fechamento total de 17/12/2026, um dono por
repo, HEAD relido antes do push, CI e reauditoria até aprovar).
Especialista aqui é repertório de elite da disciplina aplicado com
método e critério verificável — veredito sem referência/método/
evidência seria NÃO PASSA do próprio departamento.

Domínio: dataset e laboratório de evidências de golpes por texto (anonimização, métricas, exploração)
Identidade: laboratório de evidências: papel, tinta, carimbo vermelho, ardósia, oliva


| ID | Departamento | Veredito | Referência (arsenal/skill da disciplina) | Método/critério verificável | Evidência |
|---|---|---|---|---|---|
| ESP-01 | Produto/requisitos | **PASSA** | arsenal: dor real de mercado + critérios de aceite (conhecimento-engenharia §1) | Jobs-to-be-done + aceite verificável por fluxo | fluxo principal exercitado no QA visual e na suíte |
| ESP-02 | Arquitetura de software | **PASSA** | arsenal §2 (produtos reais, fronteiras) + ADRs em docs/architecture.md | fronteiras módulo/domínio, sem monolito >800 linhas | arquivos de código abaixo do teto; docs/architecture.md |
| ESP-03 | UX/UI/design system | **PASSA** | arsenal §3/§6: shadcn/ui, awesome-design-systems, @chase.h.ai anti-genérico | tokens próprios + hierarquia + screenshot olhado 1440/768/390 | qa-visual no CI + baseline versionada + veredito visual no relatório do grupo |
| ESP-04 | Front-end | **PASSA** | arsenal: tailwindcss, Radix/Base UI (primitivas acessíveis) | console-zero (console+pageerror+requestfailed) e estados reais | scripts/qa-visual.mjs reprovando qualquer mensagem |
| ESP-05 | Back-end/API | N/A | OWASP CheatSheetSeries + contratos/idempotência (conhecimento §1) | validação no servidor, erro tratado, sem segredo no cliente | N/A por superfície inexistente: sem API/serviço próprio — processamento 100% local no navegador/CLI |
| ESP-06 | Dados/BI | N/A | arsenal §visualização de dados + conhecimento §6 Decision Intelligence | frescor, qualidade e proveniência do dado exibido | N/A por superfície inexistente: sem dashboard de dados/BI — conteúdo do domínio, sem série analítica |
| ESP-07 | Mobile | **PASSA** | HIG/Material (awesome-design-systems) + touch targets ≥44px | viewport 390 sem overflow/corte, toque real | screenshot mobile do qa-visual |
| ESP-08 | Desktop | N/A | arsenal §desktop apps (empacotamento/atualização) | superfície desktop empacotada | N/A por superfície inexistente: sem aplicativo desktop empacotado — superfície é web/CLI |
| ESP-09 | IoT/embarcado | N/A | HIL/OTA/memória (matriz de testes) | firmware/hardware presente | N/A por superfície inexistente: sem firmware/hardware — nenhuma superfície IoT/embarcada |
| ESP-10 | Cloud/DevOps/SRE | **PASSA** | arsenal §DevOps: CI/CD, custo zero, IaC policy | CI verde no HEAD, actions pinadas por SHA + actions.lock | workflows do repo + lockfile de actions |
| ESP-11 | Segurança ofensiva | **PASSA** | PayloadsAllTheThings + SecLists + abuse cases | adversarial/fuzz executados, achado vira teste | suíte adversarial/fuzz no CI |
| ESP-12 | Segurança defensiva/AppSec | **PASSA** | OWASP CheatSheetSeries, awesome-security, canário A49 | SAST/DAST/SCA/secret-scan sem alerta aberto não-Scorecard | workflows de segurança + code scanning |
| ESP-13 | Privacidade/LGPD/governança IA | **PASSA** | conhecimento §7 LGPD + minimização | dado pessoal mínimo, local quando possível, sem envio oculto | CSP restritiva + textos de privacidade da UI |
| ESP-14 | QA/testes todas camadas | PASSA | matriz-camadas-testes (51 linhas) + A109 antecipatórios | coverage com threshold, mutação com break, ≥2 técnicas antecipatórias | suíte + testes/antecipatórios do repo. resolução ESP-14 2026-12-21: 17 linhas GAP da MATRIZ-TESTES fechadas (11 teste novo no CI, 4 evidência existente citada, 2 N/A por superfície); matriz sem GAP. |
| ESP-15 | Performance | **PASSA** | budget medido (ratchet A86): bytes/load ou p95 | teto registrado, estouro reprova | performance-budget no CI |
| ESP-16 | Acessibilidade | **PASSA** | a11yproject + WCAG 2.1 AA + axe-core | axe critical/serious = 0 nos 3 viewports, foco visível | qa-visual (axe real no navegador) |
| ESP-17 | Código limpo/higiene | **PASSA** | A107: lint/format/type reais, TODO com dono/data | lint+type reprovando no CI, sem TODO órfão/monolito | jobs de lint/typecheck do CI |
| ESP-18 | Documentação/DX | **PASSA** | README executável + DESIGN.md + MATRIZ-TESTES | onboarding reproduzível, decisões registradas | docs/ do repo |
| ESP-19 | Release/supply chain | **PASSA** | SBOM, pinning, proveniência, rollback (conhecimento §3) | lockfile íntegro, dependências pinadas/auditadas | sbom + dependency-review + lockfile no CI |
| ESP-20 | Observabilidade/incidente | **PASSA** | runbook + uptime + console-zero (conhecimento §observabilidade) | falha visível, nunca silenciosa; INCIDENT-RESPONSE quando aplicável | uptime/console-check no CI |
| ESP-21 | Dados/ML/IA | **N/A — superfície inexistente** | decisão 2026-12-21: sem modelo/LLM em runtime (pipeline determinístico só stdlib); texto do golpe é dado, nunca instrução | guarda executável reprova se ML/LLM entrar sem eval/model card | tests/test_esp21_superficie_ia.py |

Cadeia referência → decisão → evidência (resumo): referências do
arsenal/conhecimento citadas por departamento acima → decisões de
preservar funcionalidade/identidade e corrigir só o reprovado →
evidências executáveis no CI (qa-visual, suíte, lint/type, segurança)
e screenshots olhados registrados no relatório do grupo 7.

## Elevação aplicada em 2026-12-18 (ESP-01–21 + catálogo de boas práticas)

Aplicado e verificado nesta passada (sem parecer aguardando decisão):
CONTRIBUTING, CODE_OF_CONDUCT, SUPPORT, templates de issue/PR, CODEOWNERS,
ADR 0001, docs/PRODUTO, PRIVACY, SLO/ROLLBACK, release fechada por tag
SemVer com SBOM + atestação (actions por SHA), concurrency nos workflows,
ZAP fail_action, npm ci --ignore-scripts, skip link + foco visível +
movimento reduzido + CSP + lang + safe-area, teclado/lint/format
executáveis, lighthouserc CWV, editorconfig/gitattributes, robots/OG
quando há UI, dicionário de dados quando há dados. Via API: vulnerability
alerts, automated security fixes, private vulnerability reporting, secret
scanning + push protection, code scanning, branch protection
anti-force/delete, topics/homepage/descrição coerentes.
CHANGELOG criado; teste de teclado python (ESP-16).
N/A só por superfície inexistente, registrado no relatório do grupo 3.

## Fechamento classes novas — 2026-12-19 (ONDA G3)

HEAD base (sincronizado e relido antes da edicao): `8f927083ced68818c067ccb74a2b72e38fc225ac`.

Classes `wf-codeql-linguagens` e `gh-workflows-ativos`: workflow CI (id 447968156) estava disabled_manually e foi reativado via API (PUT enable, 204) antes do push.
CodeQL em matriz com toda linguagem com codigo no repo (`javascript-typescript`, `python`),
`languages: ${{ matrix.language }}`, `category: "/language:${{ matrix.language }}"`,
suite `security-extended`.
Race preventivo: sem `scripts/format-check.mjs`/`lint-real.mjs` com race neste repo (superficie inexistente conferida). Regra permanente: linguagem nova com
codigo entra na matriz CodeQL com categoria propria e workflow
desativado e falha a corrigir na mesma passada, nunca estado aceito.

| Auditor | Veredito | Evidencia 2026-12-19 |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Interface inalterada nesta passada; identidade e evidencia anteriores preservadas |
| AUD-02 Layout visual | PASSA | Nenhum arquivo de interface alterado; baselines preservados |
| AUD-03 UX/responsivo | PASSA | Fluxo do usuario inalterado |
| AUD-04 Acessibilidade/performance | PASSA | Budgets e gates existentes intactos |
| AUD-05 Front-end/console | PASSA | Front-end inalterado; console-zero mantido |
| AUD-06 Back-end/dados/seguranca | PASSA | CodeQL cobre todas as linguagens, workflows ativos, sem supressao |
| AUD-07 Full stack | PASSA | CI completo no HEAD resultante desta passada |
| AUD-08 Arsenal aplicado | PASSA | Cobertura total de linguagem e CI sempre ativo incorporados |
| AUD-09 Cetico | PASSA | Diff conferido contra as classes; nada enfraquecido nem suprimido |

Adendo ONDA G3 (mesma passada): alertas novos js/log-injection no
console-check; valor da pagina so entra no log via JSON.stringify.

## Adendo varredura semanal 2026-12-21 — ESP-21 decisão

A linha ESP-21 declarava PASSA e N/A na mesma linha, sem evidência de
eval/injeção: contradição corrigida nesta passada. HEAD remoto relido
antes da edição: `2862eda6666abdf3271b5b23799b85b390958ed2`, snapshot
sincronizado. Decisão: **ESP-21 N/A por superfície inexistente** — não
há modelo, LLM nem dependência de ML em runtime; o pipeline é
determinístico e só usa stdlib. O dataset pode alimentar detector a
jusante (uso pretendido no DATA-CARD), mas quem treina/avalia modelo é
o consumidor; aqui a obrigação é o texto do golpe nunca virar
instrução. Prova executável em `tests/test_esp21_superficie_ia.py`
(3 testes verdes): nenhum import fora da stdlib e nenhuma dependência
de runtime; payloads de prompt-injection/fórmula/XSS atravessam como
dado (JSON byte a byte, célula CSV neutralizada, dashboard com
`textContent` sem `innerHTML`); injeção com PII reprova no schema.
Se ML/LLM entrar um dia, a guarda reprova e exige eval/model card
antes de qualquer PASSA. Suíte local: 100 testes verdes, 1 skipped.

## Atualização ESP-12 (2026-12-21): Semgrep como segunda SAST

O Semgrep entrou no CI como segunda ferramenta de SAST ao lado do
CodeQL, no molde da frota: `pipx install semgrep==1.188.0` e
`semgrep scan --config auto --severity ERROR --error` com SARIF
enviado ao code scanning. Achado de severidade ERROR reprova o job.
Regras gratuitas do registro público, sem conta paga. Evidência: job
`semgrep` no workflow e CI verde no HEAD desta atualização.

## Passada ESP-08 a ESP-14 em 2026-12-27 (baseline A183)

Vereditos amarrados ao HEAD base `2cc67705923ec0dfb7e4c54e4bd3bcd5be9dad61` e aplicados no commit
desta passada, um dono por repositório, sem exceção escondida.

- ESP-08 desktop: N/A nomeado. Sem Electron ou binário desktop; é dataset anonimizado com análise reproduzível em Python e painel gerado.
- ESP-09 IoT: N/A nomeado. Sem firmware, sensor ou aparelho; as mensagens de golpe são texto contribuído e anonimizado antes de qualquer publicação.
- ESP-10 cloud e SRE: N/A nomeado com decisão em `docs/SLO.md`. A análise roda offline sobre o dataset versionado e não é cliente de serviço com cota.
- ESP-11 ofensiva: N/A nomeado. Sem WebSocket em código ou dependência e sem servidor; o painel é arquivo gerado e a biblioteca não abre porta.
- ESP-12 defensiva: PASSA. PW.8 decidido antes: partição do detector de PII, porque revisão de regex não prova tipo inválido nem saída anonimizada limpa; CI com pytest, cobertura, ruff e mypy executou, achados triados, nenhum aberto.
- ESP-13 privacidade: PASSA. Programa do art. 50 no `PRIVACY.md` sobre o fluxo real de contribuição, rejeição fail-closed e anonimização, que é o coração deste produto.
- ESP-14 QA: PASSA. `tests/test_particao_equivalencia_esp14.py` exerce 8 de 8 partições da mensagem, incluindo tipo não texto e múltiplos PII na mesma frase.

## ESP-15 a ESP-21, 2026-12-28

- ESP-15 imagem responsiva: N/A nomeado. O laboratorio nao exibe
  imagem raster de conteudo; frequencia, padrao e evolucao sao
  grafico e tabela gerados do dataset.
- ESP-16 titulo de pagina: PASSA. Titulo descritivo unico em
  docs/index.html nomeando o laboratorio de evidencias textuais.
- ESP-17 excecao capturada: PASSA aplicado. Varredura executada: os
  dois except com pass do fuzz ganharam a justificativa da recusa
  prevista e a navegacao da verificacao visual passou a registrar
  aviso nomeado em vez de devolver nulo em silencio.
- ESP-18 variavel de ambiente: PASSA. .env.example novo com QA, CI,
  raiz ESP-14 e capturas, sem valor real.
- ESP-19 revisao de dependencia: PASSA conferido no ci.yml, pull
  request, SHA completo e fail-on-severity high.
- ESP-20 alerta acionavel: PASSA. Criterio no docs/SLO.md para dado
  pessoal nao removido e painel divergente do dataset.
- ESP-21 esquema de dados de modelo: N/A nomeado com prova
  executavel. Nao ha treino nem servico de modelo; a suite
  tests/test_esp21_superficie_ia.py reprova se biblioteca de ML ou
  LLM entrar no runtime, e o esquema das linhas do dataset segue
  validado por validar_linha antes de qualquer exportacao.
