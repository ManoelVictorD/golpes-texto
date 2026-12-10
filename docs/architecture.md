# Arquitetura — golpes-texto

## Decisões (ADRs)

### ADR-1 — Runtime stdlib-only (Python 3.12)

**Contexto:** um projeto de análise de dados normalmente usaria pandas/DuckDB/Polars.
**Decisão:** o pacote `src/golpes_texto/` usa **só a stdlib** (csv, json, re, collections, unicodedata).
**Consequência:** o dataset tem 120 linhas — pandas seria sobre-engenharia e
aumentaria a superfície de supply-chain (A2/A36). A auditoria de dependências
de runtime some (não há o que auditar). O preço é código mais verboso em
agregações — aceitável neste volume, e os testes cobrem cada agregação.

### ADR-2 — Notebook gerado, nunca editado à mão

**Contexto:** notebook editado à mão diverge do pacote (foi o padrão que
quebrou projetos anteriores).
**Decisão:** `scripts/make_notebook.py` gera o `.ipynb` a partir das células
que chamam as funções de `src/`; o notebook commitado não tem saídas.
**Consequência:** notebook, dashboard e `metricas.json` compartilham a mesma
fonte única da verdade (`calcular_metricas`). Testes provam a igualdade.

### ADR-3 — Dashboard estático com dados embutidos

**Contexto:** GitHub Pages não permite header customizado nem backend.
**Decisão:** `docs/index.html` é gerado por `scripts/render_dashboard.py`
com o JSON embutido (`<script type="application/json">`); `styles.css` e
`app.js` são arquivos estáticos; nenhum recurso externo, nenhum fetch.
**Consequência:** o dashboard abre offline, não depende de rede, e o CSP
`default-src 'none'` é cumprido. O preço é um HTML maior (~o JSON das 120
mensagens) — aceitável.

### ADR-4 — Mensagens reconstruídas, não literais

**Contexto:** copiar mensagens reais de golpe exporia dados de vítimas e
replicaria infraestrutura de golpista.
**Decisão:** reconstruções de padrões denunciados publicamente, com
marcadores e domínios ficcionalizados (ver DATA-CARD.md).
**Consequência:** o dataset estuda o padrão linguístico, não a mensagem
literal. O preço é honestidade declarada: o README e o DATA-CARD dizem
isso com todas as letras.

### ADR-5 — Schema fail-closed com vocabulários fechados

**Contexto:** dataset aberto recebe contribuição; dado fora do contrato
corrompe a análise em silêncio.
**Decisão:** `schema.py` valida tipo, canal, fonte, sinais, data, id e PII;
linha inválida aborta o pipeline — nunca é descartada nem "corrigida".
**Consequência:** qualquer mudança de vocabulário é decisão explícita
(versionada), não acidente.

## Fluxo de dados

```
data/raw/mensagens_golpe.csv
  └─ scripts/build_dataset.py  (valida → fail-closed)
       ├─ data/processed/mensagens_golpe.csv
       └─ data/processed/dataset.json   (export checa-golpe)
  └─ scripts/analyze.py  (calcular_metricas)
       ├─ data/processed/metricas.json
       ├─ termos_frequentes.csv / por_tipo.csv / serie_mensal.csv
  └─ scripts/render_dashboard.py  (métricas + dataset → docs/index.html)
  └─ scripts/make_notebook.py     (células → notebooks/*.ipynb)
```

## Módulos

| Módulo | Responsabilidade |
|---|---|
| `schema.py` | Contrato do dataset; validação fail-closed |
| `anonymize.py` | Detecção de PII; anonimização para contribuições |
| `normalize.py` | Normalização (homoglifos, invisíveis, acentos, stopwords) |
| `analyze.py` | Métricas agregadas (fonte única da verdade) |
| `export.py` | Export JSON compatível com o checa-golpe |

## Segurança (resumo)

Ver `THREAT-MODEL.md`. Pontos centrais: PII barrado em duas camadas
(construção + detector), XSS barrado por `textContent`, supply-chain
mínima (stdlib), CI bloqueante (Gitleaks, pip-audit, CodeQL
security-extended, dependency review, actions.lock), CSP restritiva,
frame-buster externo, console silencioso verificado por leitura real.
