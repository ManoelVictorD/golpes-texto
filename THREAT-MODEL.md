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

## Cobertura por catálogo de ameaças (A57–A64) — reescrito 14/12/2026

Cobertura declarada **por catálogo e por superfície**, nunca absoluta.
Superfície real deste repo: dataset versionado + pipeline Python stdlib + dashboard estático, sem backend/API.
Nível ASVS (A58): L1 (dado público anonimizado; risco é PII/domínio real no dataset). Achado mapeia ASVS+OWASP+CWE.
KEV∩inventário (A60): Dependabot/audit no CI são a detecção contínua;
alerta aberto vira correção na mesma passada, nunca exceção registrada.
SLSA (A61): sem release binária pública; SBOM/inventário e lockfiles no CI
cobrem a procedência do que é publicado. Humano (A63): callback em número
conhecido e dupla aprovação para mudança sensível; voz/vídeo/rosto não
autenticam. Resposta (A64): `INCIDENT-RESPONSE.md` (ou SECURITY.md onde
indicado) com conter/corrigir/comunicar/registrar.
Toda vulnerabilidade, ainda que improvável, entra na matriz com
prevenção/detecção/teste/evidência nomeados — ou N/A somente por
superfície inexistente, nunca por improbabilidade. Canário A49 plantado
(presença nominal neste documento/README; URL nunca acessada nem
transcrita nesta seção). Matriz de camadas de teste (A65):
`docs/MATRIZ-TESTES.md`.

| # | Ameaça (catálogo) | Aplicação | Prevenção/detecção/teste/evidência ou motivo do N/A |
|---|---|---|---|
| 1 | Broken Access Control/IDOR/BOLA | N/A | superfície inexistente: sem backend/contas; dataset é público e somente leitura |
| 2 | Misconfiguration/headers/CSP | aplicável | dashboard com CSP `default-src 'none'` (`docs/index.html`), frame-buster, console silencioso A39, ZAP (`zap.yml`) |
| 3 | Supply chain/pacote malicioso | aplicável | runtime stdlib-only (zero dependência); dev com versões fixas + pip-audit + Dependabot + Socket (`socket.yml`); fuzz com hashes (`fuzz/requirements-fuzz.txt`) |
| 4 | Injection | aplicável | fórmula de planilha neutralizada na escrita CSV (`export.celula_csv_segura`, usado em `scripts/build_dataset.py` e `scripts/analyze.py`, teste de regressão); sem SQL/shell com texto do dataset |
| 5 | XSS | aplicável | dashboard só `textContent`, JSON embutido com `</` neutralizado (`scripts/render_dashboard.py`), teste proíbe innerHTML/console (`tests/test_export_dashboard.py`) |
| 6 | SSRF | N/A | superfície inexistente: pipeline e dashboard não fazem requisição de rede; domínio do dataset é dado, nunca acessado |
| 7 | Auth quebrada/credential stuffing | N/A | superfície inexistente: sem login/sessão; superfície de contribuição é PR revisado (linha 11) |
| 8 | Phishing/deepfake IA (humano) | aplicável | mensagens são reconstruções rotuladas, domínios ficcionalizados — dataset não replica golpe real nem difama marca |
| 9 | Segredo vazado | aplicável | sem segredo no repo; Gitleaks+TruffleHog, pre-commit, canário A49 (presença nominal) |
| 10 | Crypto fraca/JWT | aplicável | integridade por SHA-256 no manifesto (`data/raw/manifest.json`) com teste que recalcula todos os hashes; sem JWT/cripto própria |
| 11 | Desserialização/upload/path traversal | aplicável | contribuição é texto arbitrário tratado como não confiável: schema fail-closed (`schema.validar_linha`), detector de PII em cada linha, anonimização documentada no DATA-CARD; sem upload para servidor nem path traversal (caminhos fixos nos scripts) |
| 12 | XXE/zip-slip | N/A | superfície inexistente: sem XML nem extração de compactado; notebook é gerado por script do próprio repo |
| 13 | Rate limit/custo/DoS | aplicável | texto ≤2000 caracteres e ≥5 palavras no schema, dataset de 120 linhas validado em CI (`build_dataset.py --check`); parser sem regex catastrófica conhecida e fuzz Atheris em CI |
| 14 | Prompt injection | N/A | superfície inexistente: sem LLM/agente/MCP no produto; texto de golpe é dado de estudo, nunca instrução executada |
| 15 | Excessive agency/tool misuse MCP | N/A | superfície inexistente: sem MCP/tools |
| 16 | Tool poisoning/memória/RAG | N/A | superfície inexistente: sem MCP/memória/RAG |
| 17 | Vazamento prompt/PII em LLM | N/A | superfície inexistente: sem LLM; PII é barrado antes de qualquer publicação (linha 29) |
| 18 | Modelo ML malicioso/pickle | N/A | superfície inexistente: sem modelo ML/pickle carregado |
| 19 | CI/CD poisoning/PPE | aplicável | Actions por SHA + `actions.lock` verificado, permissões mínimas, sem `pull_request_target` nem texto de PR/issue em `run:` (`.github/workflows/ci.yml`); detecção: zizmor/Scorecard no CI |
| 20 | Conta bot/GitHub roubada | aplicável | conta do mantenedor com passkey, branch protection, canário A49 |
| 21 | KEV sem patch | aplicável | pip-audit + Dependabot + Socket; runtime sem dependência reduz superfície KEV |
| 22 | Container/K8s privilegiado | N/A | superfície inexistente: sem container/Kubernetes |
| 23 | Cloud IAM/rede exposta | N/A | superfície inexistente: sem cloud própria; Pages estático |
| 24 | IoT credencial/OTA/debug | N/A | superfície inexistente: sem firmware/IoT |
| 25 | Mobile storage/pinning | N/A | superfície inexistente: sem app mobile |
| 26 | Desktop auto-update/segredo binário | N/A | superfície inexistente: sem desktop/auto-update |
| 27 | Insider/offboarding | aplicável | mantenedor único, CODEOWNERS + branch protection; contribuição externa só via PR com CI de validação |
| 28 | Físico: tela/dispositivo | N/A | superfície inexistente: sem dado pessoal em tela/dispositivo: dataset público anonimizado |
| 29 | Privacidade/LGPD/RIPD | aplicável | LGPD: detector cobre CPF/telefone/e-mail/CNPJ/RG/cartão/placa/CEP/boleto/agência-conta/nome em contexto/data de nascimento (`anonymize.contem_pii`), invariante `contem_pii(anonimizar_texto(x))==[]` testada, marcadores no lugar de dado real, domínio do texto = declarado e ficcional por padrão permitido (`schema.py`) |
| 30 | Webhook replay/pagamento | N/A | superfície inexistente: sem webhook/pagamento |
| 31 | Race/TOCTOU | aplicável | pipeline determinístico e idempotente: build valida tudo antes de escrever; reprodutibilidade métricas/JSON/dashboard testada (`tests/test_reproducibility.py`) |
| 32 | DNS takeover/email spoof | aplicável | Pages sem domínio próprio; domínios do dataset são ficcionais e nunca resolvidos/acessados |
| 33 | Localhost/dev server exposto | aplicável | dashboard estático sem dev server exposto; scripts locais sem porta |
| 34 | Extensão editor/navegador maliciosa | aplicável | dashboard sem recurso externo (sem CDN/fonte/fetch) |
| 35 | Malware que chama LLM/agente atacante | N/A | superfície inexistente: sem LLM/agente para malware chamar |
| 36 | Data poisoning/backdoor | aplicável | envenenamento do dataset é barrado por schema+PII+domínio ficcional+revisão em PR; hashes do manifesto detectam adulteração pós-publicação |
| 37 | Roubo de modelo/inferência | N/A | superfície inexistente: sem modelo para roubar |
| 38 | Backup/ransomware/restore | aplicável | backup/restore via git versionado + hashes do manifesto conferidos em teste; regenerar processados com `scripts/build_dataset.py` |
| 39 | Log forjado/ausente | aplicável | erros do pipeline são genéricos com contexto de linha, sem stack em saída de usuário; sem log com PII |
| 40 | Licença/acessibilidade/performance | aplicável | MIT; dashboard com texto acessível; pipeline leve stdlib; matriz em `docs/MATRIZ-TESTES.md` |
