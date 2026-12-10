# DATA-CARD — golpes-texto v1.0.0

## O que é

Dataset anonimizado de **120 mensagens de golpe brasileiras de 2026**, em 10 tipos de golpe e 3 canais (SMS, WhatsApp, e-mail), com schema documentado, análise reproduzível (notebook) e dashboard explorável.

## O que NÃO é

- **Não são cópias literais de mensagens reais.** As mensagens são **reconstruções** de padrões denunciados publicamente em 2026. Nenhuma mensagem foi copiada de uma vítima ou de um golpista específico.
- **Não é uma amostra estatística.** As proporções (91,7% com urgência, 64,2% com link, dezembro com 35 mensagens) descrevem **este dataset**, não o Brasil. O dataset foi montado balanceado por tipo (12 por tipo) e com concentração proposital em dezembro, onde estão os golpes novos do ano.
- **Não contém dados pessoais reais.** Nenhum nome, telefone, CPF, e-mail, chave Pix ou dado de vítima real. Ver "Anonimização".

## Origem dos padrões (fontes)

| Fonte (código) | O que documenta | Acesso |
|---|---|---|
| `eset-correios-2026-12` | Golpe dos Correios: site clonado cobrando taxa por Pix (ESET, 07/12/2026) | `docs/fontes.md` |
| `bc-fraudes-pix-2026` | Fraudes no Pix e golpes por Pix (Banco Central, série 2026) | `docs/fontes.md` |
| `anpd-2026` | Avisos de incidente e contexto regulatório (ANPD, 2026) | `docs/fontes.md` |
| `imprensa-2026-12` | Golpe do 13º, falso promotor e outros casos de dezembro/2026 na imprensa | `docs/fontes.md` |
| `denuncia-publica-2026` | Padrões recorrentes em denúncias públicas de 2026 | `docs/fontes.md` |

Cada linha do dataset carrega sua `fonte` — o padrão de origem, não a mensagem original.

## Método de anonimização

1. **Por construção:** as mensagens foram escritas como reconstruções, já com marcadores no lugar de qualquer dado identificável: `[NOME]`, `[NOME FICTICIO]`, `[CPF]`, `[TELEFONE]`, `[BANCO]`, `[LOJA]`, `[EMPRESA]`, `[SERVICO]`, `[CORRETORA]`, `[CHAVE]`, `[NUMERO]`, `[EMPRESA DE ENERGIA]`.
2. **Domínios ficcionalizados:** todo domínio preserva o padrão do golpe (TLD suspeito como `.site`/`.top`/`.xyz`, typosquatting) mas é inventado — nenhum domínio real (de marca ou de golpista) aparece. A lista de domínios reais proibidos está em `src/golpes_texto/anonymize.py` e é checada pelo schema.
3. **Segunda barreira automática:** `src/golpes_texto/anonymize.py::contem_pii` detecta CPF, telefone, e-mail, CNPJ, UUID de chave Pix e URL de marca real; `src/golpes_texto/schema.py` rejeita qualquer linha com achado. Os testes (`tests/test_anonymize.py`) varrem o dataset bruto e o processado.
4. **Valores:** os valores em R$ são plausíveis para o padrão (taxas de R$ 19,90 a R$ 350,00; prêmios de R$ 2.000,00 a R$ 100.000,00) e não correspondem a nenhuma transação real.

## Schema

Ver `README.md` (tabela de campos) e `src/golpes_texto/schema.py` (contrato executável). Campos: `id`, `tipo_golpe`, `canal`, `data`, `texto`, `sinais`, `dominio`, `fonte`. Vocabulários fechados: 10 tipos, 3 canais, 8 sinais, 5 fontes. Só datas de 2026.

## Usos pretendidos

- Treinar e testar detecção de golpes por texto (ex.: conjunto de regressão do `checa-golpe` via `data/processed/dataset.json`).
- Estudar o vocabulário e os gatilhos de cada tipo de golpe (notebook + dashboard).
- Educação e conscientização: mostrar como um golpe se parece, sem expor ninguém.

## Usos NÃO pretendidos

- Bloquear ou denunciar domínios específicos (os domínios são ficcionalizados).
- Treinar modelo para **gerar** mensagens de golpe.
- Inferir prevalência real de golpes no Brasil a partir das proporções do dataset.

## Limitações conhecidas

- Corpus pequeno (120) e balanceado por construção — não reflete a distribuição real de golpes.
- Sem variação de erro de ortografia/homoglifo nas mensagens (o normalizador trata, mas o corpus não exemplifica).
- Sem mensagens de 2025 ou anteriores; sem golpes por ligação (voz).
- Os termos mais frequentes refletem os templates de reconstrução tanto quanto os golpes reais.

## Manutenção

- Versionamento: `versao_metricas` em `metricas.json`; mudanças de schema são breaking e sobem a versão maior.
- Contribuições: só entram por `scripts/build_dataset.py` (validação fail-closed) + teste de PII; texto contribuído passa por `anonimizar_texto()` antes de qualquer commit — e a linha anonimizada ainda é revisada por humano.
- Retenção: o dataset não contém dado pessoal; se algum for detectado, a linha é removida e o incidente segue `INCIDENT-RESPONSE.md`.

## Licença

MIT. Uso livre, com atribuição. Se usar o dataset para treinar um detector, cite a fonte e a versão.
