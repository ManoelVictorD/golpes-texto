HTTP 200 — file THREAT-MODEL.md (4674 bytes, sha 273eaf3582f60db1e49070f3255c3fe7d9296425):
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

