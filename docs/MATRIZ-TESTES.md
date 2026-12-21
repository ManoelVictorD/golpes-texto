# Matriz de camadas de testes — golpes-texto (baseline A65, regra 36)

Auditoria quíntupla 14/12/2026. Todas as camadas da matriz canônica
(`matriz-camadas-testes.md`) consideradas: evidência automatizada, ou N/A
justificado por superfície inexistente (nunca por improbabilidade), ou GAP
nomeado com dono e prazo. Camada com GAP não é conformidade declarada.

| Camada | Estado | Evidência / motivo do N/A / GAP |
|---|---|---|
| Unidade | evidência | suíte em tests/test_anonymize.py (+4 arquivos) rodando no CI |
| Componente | evidência | testes de componente/módulo na suíte do CI |
| Integração | evidência | testes de integração/fluxo na suíte do CI |
| Contrato/API | evidência | schema/validação de entrada testados na suíte |
| Sistema | evidência | fluxo completo exercitado pela suíte + demo publicada |
| E2E/UI | evidência | navegador real no CI (console silencioso A39/E2E) |
| Acessibilidade | evidência | axe-core dentro de scripts/qa-visual.mjs, executado no CI |
| Visual/regressão | evidência | QA visual/screenshot executando no CI (.github/workflows/ci.yml) |
| Performance | evidência | budget de performance medido executando no CI (.github/workflows/ci.yml) |
| Carga | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: carga sustentada local com p95 e erro medidos sobre o artefato servido localmente |
| Estresse | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: estresse além da carga esperada sem erro 5xx sobre o artefato servido localmente |
| Soak | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: soak repetido com memória limitada sobre o artefato servido localmente |
| Spike | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: pico súbito simultâneo e recuperação sobre o artefato servido localmente |
| Segurança SAST | evidência | CodeQL/Semgrep bloqueante no CI (A3/A19) |
| Segurança DAST | evidência | OWASP ZAP baseline no CI (A43) |
| Segurança IAST | N/A | sem runtime instrumentável em produção (sem servidor hospedado próprio) |
| SCA | evidência | SCA + Dependabot + SBOM no CI (A2/A25) |
| Secret scan | evidência | Gitleaks + TruffleHog bloqueantes (A1/A42/A51) |
| Fuzz | evidência | fuzz de parsers/entradas no CI (A46) |
| Pentest | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: pentest de superfície: CSP, sinks (eval/innerHTML), noopener, sub-recurso http e segredo em código |
| Mutação | evidência | mutação com break executando no CI (elevacao.yml) |
| Property-based | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: propriedades com semente fixa: invariantes de dados, links internos, ids únicos e roundtrip de formatação pt-BR |
| Snapshot | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: snapshot estrutural versionado da página/schema, comparado na suite |
| Compatibilidade | evidência | matriz de versões no CI |
| Dispositivo | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: viewport, breakpoints/fluid no CSS e alvo de toque da página principal |
| Responsivo | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: viewport, breakpoints/fluid no CSS e alvo de toque da página principal |
| Offline/PWA | N/A | produto não é PWA instalável (sem manifest/service worker) e não promete uso offline; falha de rede tratada na camada de caos/resiliência quando há fetch |
| Migração/dados | N/A | sem banco, sem estado persistido e sem dataset versionado: nada a migrar; entrada é validada na borda a cada uso |
| Backup/restore | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: roundtrip exportar/importar do estado (serializar, apagar, restaurar e conferir) |
| Caos/resiliência | evidência | timeout/retry/fail-closed testados (A10/A22) |
| Observabilidade | evidência | uptime/health/log sem PII (A11/A28) |
| Aceitação/UAT | evidência | critérios e demo no README; revisão do Manoel pós-publicação |
| Regressão | evidência | suíte completa a cada push/PR no CI |
| Smoke/sanidade | evidência | uptime/smoke pós-deploy (A28) |
| Exploratório | evidência | sessão exploratória da auditoria quíntupla 14/12/2026 (frentes 1–5, cético A54) |
| i18n | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: locale pt-BR (moeda/data/fuso America/Sao_Paulo), lang e charset da página |
| Usabilidade | evidência | interface demo testável (regra 20) |
| Conformidade LGPD | evidência | THREAT-MODEL + minimização (B7/catálogo linha 29) |
| Firmware/HIL | N/A | sem firmware/hardware |

GAPs abertos nesta data: nenhum (resolução ESP-14 2026-12-21; ver seção abaixo).


## Elevação onda 4 — piso A81–A90 (baseline v2.28, regra 46, 16/12/2026)

Ferramenta real com comando que reprova, não menção. Ratchet medido:
threshold no valor atual ou acima; meta de subida registrada (coverage
linhas/funções ≥90, branches ≥85; mutação high=90), próxima subida na
passada seguinte sem descer o já alcançado.

| Camada | Ferramenta real + comando |
|---|---|
| Coverage threshold (A82) | pytest-cov fail_under=94 (medido 95%); roda no CI de push |
| Mutação (A83) | mutmut src/golpes_texto/normalize.py; break em stryker.conf.json / scripts/check_mutation.py; workflow agendado `elevacao.yml` |
| Axe/a11y (A84) | PAUSA DE DESIGN (10:26, 16/12/2026): aguardando — medição local feita, nenhuma mudança de interface aplicada nesta passada |
| Regressão visual (A85) | PAUSA DE DESIGN: aguardando — baseline não versionada nesta passada |
| Performance (A86) | PAUSA DE DESIGN: budget de interface aguardando; medição local registrada no relatório da onda 4 |
| Frescor (A87) | frescor: metricas periodo.fim, teto 365d |
| innerHTML (A88) | zero atribuições em src (DOM/textContent ou framework) |
| Monolito UI (A89) | nenhum arquivo de UI >800 linhas (conferido na onda 4) |
| Snapshot local (A90) | trabalho a partir de clone com `.git` no HEAD remoto confirmado via API; push com parent = HEAD da hora |

## Resolução ESP-14 QA — 2026-12-21 (ordem do Manoel: tudo integral)

Linhas GAP fechadas nesta passada: 17 (11 com teste novo executando no CI, 4 com evidência real já existente citada na linha, 2 N/A justificado por superfície inexistente). Nenhuma linha virou evidência sem teste executando ou artefato/job citado.
