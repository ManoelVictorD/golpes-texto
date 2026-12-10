# Fontes — golpes-texto

Fontes dos **padrões** documentados no dataset (não das mensagens literais —
ver DATA-CARD.md). Acessadas em 2026-12-10.

## Golpe dos Correios

- **ESET — "Golpistas clonam o site dos Correios e cobram R$ 67,69 de 'taxa' por Pix"**,
  07/12/2026. Padrão: site clonado dos Correios, cobrança de taxa de entrega
  por Pix, link enviado por SMS/WhatsApp. Código no dataset:
  `eset-correios-2026-12`.

## Fraudes no Pix

- **Banco Central do Brasil — Estatísticas de fraudes no Pix (API Olinda)**,
  série 2026. Contexto de volume e de devolução (MED) das fraudes.
  Código no dataset: `bc-fraudes-pix-2026`. Ver também o projeto-irmão
  `pix-fraude-dados` (mesma conta), que analisa a série completa.

## Contexto regulatório

- **ANPD — avisos de incidente e decisões sancionadoras, 2026.**
  Código no dataset: `anpd-2026`.

## Imprensa — dezembro/2026

- **Golpe do 13º (falsa antecipação do 13º salário)** — casos noticiados em
  dezembro/2026: promessa de antecipação/liberação do 13º com pedido de
  dados ou de taxa de liberação.
- **Falso promotor** — casos noticiados em dezembro/2026: suposto promotor
  cobrando acordo/multa por Pix para "arquivar processo".
- Código no dataset: `imprensa-2026-12`.

## Denúncias públicas

- **Padrões recorrentes em denúncias públicas de 2026** (prêmio/sorteio,
  emprego falso, boleto falso, suporte falso, investimento falso, Pix
  errado): vocabulário e gatilhos recorrentes em relatos públicos.
  Código no dataset: `denuncia-publica-2026`.

## Referências de engenharia (arsenal)

- **data-privacy-stack/presidio** — desidentificação de PII (referência para
  o método de anonimização em duas camadas).
- **OWASP/CheatSheetSeries** — validação de entrada, logging sem dado
  sensível, tratamento de erro (baseline do projeto).
- **d3/d3** e **apache/echarts** — referências de visualização para o
  dashboard (implementação própria, vanilla, sem dependência).
- Projeto-irmão **pix-fraude-dados** — estrutura de projeto de Análise de
  Dados (dataset versionado + notebook gerado + relatório estático) e
  padrão de CI adotado aqui.
- Projeto-irmão **checa-golpe** — compatibilidade de formato do export
  (`data/processed/dataset.json`) e vocabulário de sinais.
