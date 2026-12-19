# golpes-texto — Os padrões linguísticos das mensagens de golpe brasileiras

> **A dor:** ninguém catalogou os padrões linguísticos das mensagens de golpe brasileiras em dataset aberto. Dezembro de 2026 trouxe casos novos — o golpe dos Correios (taxa falsa de entrega), o golpe do 13º (falsa antecipação) e o falso promotor — e cada um deles chega com o mesmo vocabulário, os mesmos gatilhos e os mesmos pedidos. Sem um dataset, cada ferramenta de detecção (como o `checa-golpe`) treina e testa no escuro, e cada pessoa precisa aprender a reconhecer o golpe sozinha, depois de quase cair nele.
>
> **O que este projeto faz:** um dataset anonimizado de **120 mensagens de golpe brasileiras (2026)**, em 10 tipos e 3 canais, + um notebook Jupyter reproduzível + um dashboard explorável — todos calculados a partir das mesmas funções, com os mesmos números.

## Captura de tela

![Captura de tela da interface do projeto](tests/visual/baseline-desktop.png)

## O resultado em 1 minuto

| Pergunta | Resposta (dataset, 2026) |
|---|---|
| Quantas mensagens? | **120** — 10 tipos de golpe × 12 mensagens, 3 canais, 12 meses |
| Qual é o sinal mais comum? | **Urgência: 91,7%** das mensagens (110 de 120) criam um prazo curto |
| Quantas trazem link suspeito? | **64,2%** (77 de 120), em 77 domínios ficcionalizados |
| Quantas pedem pagamento? | **52,5%** — quase sempre uma "taxa" pequena (R$ 19,90 a R$ 350,00) |
| Quantas pedem senha ou código? | **17,5%** — o pedido mais perigoso, e o mais direto |
| Qual é a palavra mais repetida? | **"link"** (72 ocorrências), seguida de "conta" (32) e "pague" (30) |
| Quando os golpes concentram? | **Dezembro: 35 mensagens** — 13º + Correios fazem do fim de ano a safra do golpista |
| Por onde chegam? | SMS 41,7% · WhatsApp 36,7% · E-mail 21,7% |

**Dashboard ao vivo:** https://manoelvictord.github.io/golpes-texto/ — filtros por tipo e canal, nuvem de termos, linha do tempo, exemplos anonimizados.

## Como usar

```bash
# 1. Ambiente (Python 3.12; runtime só stdlib — nenhuma dependência externa)
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt   # só para testes e notebook

# 2. Validar e construir o dataset processado
python3 scripts/build_dataset.py

# 3. Recalcular as métricas e os agregados
python3 scripts/analyze.py

# 4. Regenerar o dashboard (docs/index.html)
python3 scripts/render_dashboard.py

# 5. Regenerar o notebook (nunca editado à mão)
python3 scripts/make_notebook.py

# 6. Rodar os testes
.venv/bin/python -m pytest -q

# 7. Verificar o console silencioso do dashboard (Chromium headless real)
.venv/bin/python scripts/check_console.py
```

O notebook `notebooks/analise-golpes-texto.ipynb` executa a mesma análise, célula a célula — e chega aos mesmos números do dashboard. Os testes provam isso: `metricas.json` commitado é igual ao recalculado, e o JSON embutido no dashboard é igual ao `metricas.json`.

## Estrutura

```
golpes-texto/
├── data/
│   ├── raw/
│   │   ├── mensagens_golpe.csv   # fonte: 120 mensagens anonimizadas (schema em src/)
│   │   ├── manifest.json         # proveniência: quando, de onde, hashes
│   │   └── fontes.json           # fontes dos padrões, com data e acesso
│   └── processed/                # gerado por scripts/build_dataset.py + analyze.py
│       ├── mensagens_golpe.csv   # dataset validado (ordem estável)
│       ├── dataset.json          # export consumível pelo checa-golpe
│       ├── metricas.json         # todas as métricas agregadas
│       ├── termos_frequentes.csv # top 30 termos
│       ├── por_tipo.csv          # mensagens por tipo de golpe
│       └── serie_mensal.csv      # mensagens por mês
├── docs/                         # dashboard (GitHub Pages)
│   ├── index.html                # gerado por scripts/render_dashboard.py
│   ├── styles.css                # identidade própria (papel de evidência)
│   └── app.js                    # filtros, nuvem, linha do tempo (vanilla JS)
├── notebooks/
│   └── analise-golpes-texto.ipynb  # gerado por scripts/make_notebook.py
├── scripts/
│   ├── build_dataset.py  # valida (fail-closed) e constrói o processado
│   ├── analyze.py        # métricas agregadas
│   ├── render_dashboard.py  # gera docs/index.html
│   ├── make_notebook.py  # gera o notebook
│   └── check_console.py  # console silencioso (Chromium headless real)
├── src/golpes_texto/
│   ├── schema.py     # contrato do dataset (vocabulários fechados)
│   ├── anonymize.py  # detecção de PII + anonimização (2ª barreira)
│   ├── normalize.py  # normalização (homoglifos, invisíveis, stopwords)
│   ├── analyze.py    # cálculo das métricas (fonte única da verdade)
│   └── export.py     # export JSON compatível com o checa-golpe
├── tests/                        # suíte de testes
├── DATA-CARD.md                  # o que o dataset é (e o que não é)
└── docs/
    ├── architecture.md  docs/metodologia.md  docs/fontes.md
```

## Schema do dataset

| Campo | Tipo | Regra |
|---|---|---|
| `id` | `GT-NNN` | único, 001–120 |
| `tipo_golpe` | vocabulário fechado | 10 tipos (ver abaixo) |
| `canal` | `sms` \| `whatsapp` \| `email` | — |
| `data` | `AAAA-MM-DD` | só 2026 |
| `texto` | string | 5+ palavras, ≤ 2000 caracteres, **zero PII** |
| `sinais` | lista `\|` | 1+ sinais do vocabulário fechado (8 sinais) |
| `dominio` | string ou vazio | domínio **ficcionalizado**; obrigatório quando há `link-suspeito`; nunca domínio real de marca |
| `fonte` | vocabulário fechado | fonte do padrão denunciado |

**Tipos de golpe:** correios-entrega · decimo-terceiro · falsa-central-bancaria · falso-promotor · premio-sorteio · emprego-falso · boleto-falso · suporte-falso · investimento-falso · pix-errado.

**Sinais:** urgencia · medo-bloqueio · pede-dados · pede-senha-codigo · pede-pagamento · promessa-dinheiro · link-suspeito · remetente-incompativel.

## Compatibilidade com o checa-golpe

`data/processed/dataset.json` entrega, por mensagem, os mesmos campos que o motor do `checa-golpe` entende (`id`, `tipo_golpe`, `canal`, `data`, `texto`, `sinais`, `dominio`, `fonte`) — para virar conjunto de teste e regressão do motor, sem copiar código ou dado dele. Os sinais usam o mesmo vocabulário conceitual das heurísticas dele (urgência, medo/bloqueio, pedido de dados/senha/código, promessa de dinheiro, link suspeito, remetente incompatível).

## Anonimização e honestidade do dataset

**As mensagens são reconstruções de padrões denunciados publicamente em 2026 — não cópias literais de mensagens reais.** Nenhum dado pessoal real entra no dataset: nomes, telefones, CPFs, e-mails e chaves viraram marcadores (`[NOME]`, `[TELEFONE]`, `[CPF]`…), e os domínios foram ficcionalizados preservando o padrão (TLD suspeito, typosquatting) — nenhum domínio real de marca aparece. A origem de cada padrão, o método de anonimização e os limites do dataset estão documentados em `DATA-CARD.md` e `data/raw/manifest.json`. O schema rejeita qualquer linha com PII detectado (CPF, telefone, e-mail, CNPJ, UUID de chave Pix, URL de marca real).

## Stack

| Camada | Ferramenta | Por quê |
|---|---|---|
| Runtime | Python 3.12 **stdlib apenas** | zero dependência externa = zero superfície de supply-chain |
| Validação | `src/golpes_texto/schema.py` | fail-closed, vocabulários fechados |
| Anonimização | `src/golpes_texto/anonymize.py` | 2ª barreira (detecção de PII) |
| Notebook | Jupyter, gerado por script | nunca diverge do pacote |
| Dashboard | HTML + CSS + JS vanilla | estático, offline, sem recurso externo |
| Testes | pytest 9.2.0 | suíte completa (schema, PII, métricas, reprodutibilidade, dashboard, manifesto) |

## Segurança

- Nenhum segredo no código ou no histórico (Gitleaks no CI, `fetch-depth: 0`).
- Nenhuma dependência de runtime para auditar; dev só com versões fixas + `pip-audit` bloqueante.
- CodeQL `security-extended` + SARIF, dependency review em PRs, actions fixadas por SHA + `actions.lock` verificado, OSSF Scorecard.
- Dashboard: CSP restritiva via `<meta>` (sem diretiva válida só por header), nenhum recurso externo, dados inseridos com `textContent` (nunca interpretados como HTML), frame-buster em arquivo externo (nunca inline — o CSP bloquearia e o console registraria), console do navegador **totalmente silencioso** (verificado por leitura real com Chromium headless, incluindo interação com os filtros).
- Ver `SECURITY.md`, `THREAT-MODEL.md` e `INCIDENT-RESPONSE.md`.
- **Canary token (A49):** tripwire de detecção — https://canarytokens.com/about/0lqqx8i7gw1ecotzm7zga8igh/post.jsp — se alguém acessar essa URL, um alerta vai para o e-mail de monitoramento do mantenedor.

## Limites honestos

- O dataset tem 120 mensagens reconstruídas — é um **corpus de padrões**, não uma amostra estatística das mensagens que circulam. As proporções descrevem o dataset, não o Brasil.
- Os domínios são ficcionalizados: servem para estudar o padrão (TLD, typosquatting), não para bloquear ou denunciar um domínio específico.
- Um golpe novo, bem escrito e num domínio novo pode não ter os sinais catalogados aqui. O dataset ajuda a reconhecer o padrão — não prova que algo é seguro.

## Próximos passos / Roadmap

- Ampliar o corpus (novos tipos de 2027, com a mesma anonimização e o mesmo schema versionado).
- Conjunto dourado de detecção para o `checa-golpe` (mensagem → sinais esperados → veredito esperado).
- Análise de n-gramas e de coocorrência de sinais por tipo.
- Versão 2 do schema (campo de variante linguística: erro de ortografia, homoglifo).

## Licença

MIT — ver `LICENSE`.




Matriz de camadas de testes (baseline A65): [docs/MATRIZ-TESTES.md](docs/MATRIZ-TESTES.md).
