# Modelo de Ameaças — golpes-texto

## Ativos ("joias da coroa")

| Ativo | Valor | Onde vive |
|---|---|---|
| Dataset anonimizado (`data/raw/`, `data/processed/`) | A credibilidade do projeto: se contiver PII real ou domínio real de golpista, vira vazamento/difamação | Repo público |
| Pipeline de build (scripts + `src/`) | Se gerar número divergente do notebook/dashboard, a reprodutibilidade morre | Repo + CI |
| Dashboard (`docs/`) | Superfície pública: se injetar conteúdo do dataset como HTML, vira XSS | GitHub Pages |
| Cadeia de suprimentos (CI, actions, dependências dev) | Se comprometida, o artefato publicado não é o revisado | GitHub Actions |

## Ameaças e controles

| # | Ameaça | Controle | Verificação |
|---|---|---|---|
| T1 | PII real escapa para o dataset (nome, CPF, telefone de vítima ou golpista real) | Anonimização por construção (marcadores) + `contem_pii()` em cada linha (schema fail-closed) + testes que varrem bruto e processado | `pytest tests/test_anonymize.py`; `scripts/build_dataset.py --check` |
| T2 | Domínio real de marca ou de golpista no dataset (difamação / replicação de infra de golpe) | Lista de domínios reais proibidos + domínios ficcionalizados por construção + checagem no schema | `tests/test_schema.py` (parâmetro `dominio=correios.com.br` rejeitado) |
| T3 | Contribuição futura traz PII | Fluxo documentado no DATA-CARD: `anonimizar_texto()` + revisão humana + CI roda validação | DATA-CARD.md "Manutenção" |
| T4 | XSS via texto do dataset no dashboard | Dados inseridos só com `textContent` (nunca interpretados como HTML); teste proíbe o padrão no `app.js` | `tests/test_export_dashboard.py` |
| T5 | Dependência dev comprometida (supply-chain) | Runtime stdlib-only (zero dependência); dev com versões fixas + `pip-audit` bloqueante + Dependabot + dependency review | CI (`pip-audit`, `dependency-review`) |
| T6 | Action de CI comprometida (tag movida) | Actions fixadas por SHA + `actions.lock` verificado no CI + `persist-credentials: false` em todos os checkouts | CI (`actions-lock`); `grep uses: .github/workflows/` |
| T7 | Segredo commitado | Gitleaks com histórico completo (bloqueante) + secret scanning + push protection | CI (`gitleaks`); verificação via API |
| T8 | Clickjacking do dashboard (GitHub Pages não permite header) | Frame-buster em arquivo externo (`docs/app.js`); a diretiva válida só por header NUNCA vai para a `<meta>` (A39) | Leitura do `docs/index.html`; console silencioso |
| T9 | Recurso externo comprometido injeta código no dashboard | Nenhum recurso externo: sem CDN, sem fonte externa, sem fetch; CSP `default-src 'none'` | `tests/test_export_dashboard.py` (sem `http://`/`https://` na página) |
| T10 | Notebook diverge do dashboard (números diferentes) | Notebook gerado por script a partir do mesmo pacote; testes comparam `metricas.json` recalculado × commitado × JSON do dashboard | `tests/test_metrics.py`, `tests/test_reproducibility.py` |
| T11 | Texto não confiável no CI executa shell/agente com token (A34) | Nenhum workflow usa `github.event.*`, `ISSUE_*` ou `pull_request_target`; sem agente no CI | `grep -rn "pull_request_target\|github.event" .github/workflows/` |
| T12 | Mensagem de erro vaza detalhe interno (A8) | Erros do pipeline são mensagens genéricas + contexto; sem stack trace em saída de usuário | Revisão de código dos scripts |

### Sondagem silenciosa do repositório — canary token (A49)

- **A49 (canary tokens):** PLANTADA 11/12 — URL: https://canarytokens.com/about/0lqqx8i7gw1ecotzm7zga8igh/post.jsp, alerta para victorduarterabelo@gmail.com (tipo URL, nunca credencial). Se a URL for acessada, um alerta vai para o e-mail de monitoramento.

## Mapa OWASP (A30)

- **OWASP Top 10:2025** — A01 (sem controle de acesso: projeto sem backend/autenticação — N/A com motivo: não há usuário nem dado por usuário), A02 (configuração: CSP + CI bloqueante), A03 (supply-chain: T5/T6), A05 (injeção: T4, sem SQL), A08 (integridade: T10, lockfiles), A09 (logs: sem PII em log), **A10 (condições excepcionais: fail-closed em schema, validação e anonimização — erro nunca libera dado)**.
- **OWASP API Top 10:2023** — N/A: o projeto não expõe API.

## O que NÃO é ameaça aqui (decisão registrada)

- **Autenticação/autorização (B1/B2):** não há backend, usuário ou dado por usuário — nada a autenticar. O dashboard é leitura pública de dado público.
- **Rate limiting, pagamentos, upload, PWA (B8/B11/B13/A29):** não há API, pagamento, upload nem service worker.
- **Domínio próprio (A27):** o projeto usa GitHub Pages (`manoelvictord.github.io`) — sem domínio próprio.

## Exceções

**Nenhuma.** Nenhum item da baseline está em exceção — todos os itens aplicáveis estão implementados e verificados. Nenhuma exceção existe sem autorização explícita do Manoel para aquele item específico, e não há nenhuma autorizada para este projeto.

## Cobertura por catálogo de ameaças (A57–A64) — 13/12/2026

Fechamento da auditoria integral: cobertura declarada **por catálogo e por
superfície**, nunca absoluta. Catálogos: OWASP Top10 2025/ASVS 5/API 2023/
LLM+Agentic 2026/MCP, MITRE ATT&CK/ATLAS, CWE Top25 2025, NIST CSF2/SSDF/
AI RMF, CIS v8.1, CISA KEV, STRIDE/LINDDUN, SLSA v1.2, LGPD/ANPD.
Superfície deste repo: auth, dados, web.
Nível ASVS (A58): L2 (login/dados ou MCP/IA). Achado mapeia ASVS+OWASP+CWE.
Evidência automatizada presente: Gitleaks+TruffleHog `--results=verified,unknown` (action injeta `--fail`; repetir a flag quebra o CLI — provado em log 13/12); SBOM CycloneDX em CI; ZAP baseline agendado; fuzz em CI; uptime horário Pages (A28); console silencioso A39 em CI.
KEV∩inventário (A60): catálogo CISA KEV 2026.12.11 (11/12/2026) × alertas
Dependabot abertos = **0 matches** em 13/12/2026 (alertas abertos: 0).
SLSA (A61): sem release pública binária: N/A registrado (A61); SBOM em CI cobre o inventário. LLM/agente (A59): sem LLM/agente/MCP neste repo: linhas 14–17/36–37 N/A por superfície (A59).
Humano (A63): callback em número conhecido + dupla aprovação para mudança
sensível; voz/vídeo/rosto não autenticam. Resposta (A64): plano em
`INCIDENT-RESPONSE.md`; tabletop simulado registrado em 13/12/2026,
próximo trimestral até 2027-03-13; restore drill onde houver dados
persistentes (ver exceções/gatilhos neste documento, se houver).
Toda vulnerabilidade, ainda que improvável, entra na matriz ou é N/A por
superfície inexistente — probabilidade baixa nunca exclui ameaça.

| # | Ameaça (catálogo) | Aplicação | Prevenção/detecção/teste/evidência ou motivo do N/A |
|---|---|---|---|
| 1 | Broken Access Control/IDOR/BOLA | aplicável | controles da baseline + evidência em CI (ver acima) |
| 2 | Misconfiguration/headers/CSP | aplicável | controles da baseline + evidência em CI (ver acima) |
| 3 | Supply chain/pacote malicioso | aplicável | controles da baseline + evidência em CI (ver acima) |
| 4 | Injection | N/A | superfície inexistente neste repo (backend/ia/mcp) — nunca por improbabilidade |
| 5 | XSS | aplicável | controles da baseline + evidência em CI (ver acima) |
| 6 | SSRF | N/A | superfície inexistente neste repo (backend/mcp) — nunca por improbabilidade |
| 7 | Auth quebrada/credential stuffing | aplicável | controles da baseline + evidência em CI (ver acima) |
| 8 | Phishing/deepfake IA (humano) | aplicável | controles da baseline + evidência em CI (ver acima) |
| 9 | Segredo vazado | aplicável | controles da baseline + evidência em CI (ver acima) |
| 10 | Crypto fraca/JWT | aplicável | controles da baseline + evidência em CI (ver acima) |
| 11 | Desserialização/upload/path traversal | N/A | superfície inexistente neste repo (backend/desktop/mcp) — nunca por improbabilidade |
| 12 | XXE/zip-slip | N/A | superfície inexistente neste repo (backend/desktop) — nunca por improbabilidade |
| 13 | Rate limit/custo/DoS | N/A | superfície inexistente neste repo (backend/ia/mcp) — nunca por improbabilidade |
| 14 | Prompt injection | N/A | superfície inexistente neste repo (ia/mcp) — nunca por improbabilidade |
| 15 | Excessive agency/tool misuse MCP | N/A | superfície inexistente neste repo (ia/mcp) — nunca por improbabilidade |
| 16 | Tool poisoning/memória/RAG | N/A | superfície inexistente neste repo (ia/mcp) — nunca por improbabilidade |
| 17 | Vazamento prompt/PII em LLM | N/A | superfície inexistente neste repo (ia/mcp) — nunca por improbabilidade |
| 18 | Modelo ML malicioso/pickle | N/A | superfície inexistente neste repo (ia/ml) — nunca por improbabilidade |
| 19 | CI/CD poisoning/PPE | aplicável | controles da baseline + evidência em CI (ver acima) |
| 20 | Conta bot/GitHub roubada | aplicável | controles da baseline + evidência em CI (ver acima) |
| 21 | KEV sem patch | aplicável | controles da baseline + evidência em CI (ver acima) |
| 22 | Container/K8s privilegiado | N/A | superfície inexistente neste repo (docker/k8s) — nunca por improbabilidade |
| 23 | Cloud IAM/rede exposta | N/A | superfície inexistente neste repo (cloud/k8s) — nunca por improbabilidade |
| 24 | IoT credencial/OTA/debug | N/A | superfície inexistente neste repo (iot) — nunca por improbabilidade |
| 25 | Mobile storage/pinning | N/A | superfície inexistente neste repo (mobile) — nunca por improbabilidade |
| 26 | Desktop auto-update/segredo binário | N/A | superfície inexistente neste repo (desktop) — nunca por improbabilidade |
| 27 | Insider/offboarding | aplicável | controles da baseline + evidência em CI (ver acima) |
| 28 | Físico: tela/dispositivo | aplicável | controles da baseline + evidência em CI (ver acima) |
| 29 | Privacidade/LGPD/RIPD | aplicável | controles da baseline + evidência em CI (ver acima) |
| 30 | Webhook replay/pagamento | N/A | superfície inexistente neste repo (pagamento) — nunca por improbabilidade |
| 31 | Race/TOCTOU | aplicável | controles da baseline + evidência em CI (ver acima) |
| 32 | DNS takeover/email spoof | aplicável | controles da baseline + evidência em CI (ver acima) |
| 33 | Localhost/dev server exposto | aplicável | controles da baseline + evidência em CI (ver acima) |
| 34 | Extensão editor/navegador maliciosa | aplicável | controles da baseline + evidência em CI (ver acima) |
| 35 | Malware que chama LLM/agente atacante | aplicável | controles da baseline + evidência em CI (ver acima) |
| 36 | Data poisoning/backdoor | N/A | superfície inexistente neste repo (ia/ml) — nunca por improbabilidade |
| 37 | Roubo de modelo/inferência | N/A | superfície inexistente neste repo (ia) — nunca por improbabilidade |
| 38 | Backup/ransomware/restore | aplicável | controles da baseline + evidência em CI (ver acima) |
| 39 | Log forjado/ausente | aplicável | controles da baseline + evidência em CI (ver acima) |
| 40 | Licença/acessibilidade/performance | aplicável | controles da baseline + evidência em CI (ver acima) |
