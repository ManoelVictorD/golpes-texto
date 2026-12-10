#!/usr/bin/env python3
"""Gera notebooks/analise-golpes-texto.ipynb a partir do pacote src.

O notebook NUNCA é editado à mão: ele é gerado por este script para não
divergir do pacote. As células usam as mesmas funções que scripts/
analyze.py — por isso notebook e dashboard chegam aos mesmos números.

Uso: python3 scripts/make_notebook.py
"""

from __future__ import annotations

import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SAIDA = RAIZ / "notebooks" / "analise-golpes-texto.ipynb"


def celula_md(fonte: str, ident: str = "") -> dict:
    return {"cell_type": "markdown", "id": ident, "metadata": {},
            "source": fonte.splitlines(keepends=True)}


def celula_codigo(fonte: str, ident: str = "") -> dict:
    return {"cell_type": "code", "id": ident, "execution_count": None,
            "metadata": {}, "outputs": [],
            "source": fonte.splitlines(keepends=True)}


def main() -> int:
    celulas = [
        celula_md(
            "# golpes-texto — Análise dos padrões linguísticos das mensagens de golpe\n"
            "\n"
            "Dataset anonimizado de **120 mensagens de golpe brasileiras (2026)** em 10 tipos, "
            "3 canais e 12 meses. Este notebook executa a mesma análise que gera o dashboard "
            "(`docs/index.html`) e o `metricas.json` — os números são idênticos por construção: "
            "as células chamam as mesmas funções de `src/golpes_texto/` que `scripts/analyze.py`.\n"
            "\n"
            "**Sobre o dataset:** as mensagens são reconstruções de padrões denunciados publicamente "
            "em 2026 (ver `DATA-CARD.md`) — nenhum dado pessoal real. Nomes, telefones, CPFs e links "
            "foram substituídos por marcadores (`[NOME]`, `[TELEFONE]`, `[CPF]`) e domínios "
            "ficcionalizados. O padrão linguístico é o que se analisa — e ele é real."
        ),
        celula_codigo(
            "import csv\n"
            "import sys\n"
            "from collections import Counter\n"
            "from pathlib import Path\n"
            "\n"
            "# A raiz do projeto é encontrada subindo diretórios a partir do\n"
            "# diretório de execução: o nbconvert executa com cwd = o diretório\n"
            "# do notebook (notebooks/), não a raiz do repo — Path('src')\n"
            "# direto falharia no CI (e falhou, 10/12/2026).\n"
            "candidatos = [Path.cwd(), *Path.cwd().parents]\n"
            "RAIZ = next((p for p in candidatos\n"
            "             if (p / 'src' / 'golpes_texto').is_dir()), None)\n"
            "if RAIZ is None:\n"
            "    raise RuntimeError('não encontrei a raiz do projeto')\n"
            "sys.path.insert(0, str(RAIZ / 'src'))\n"
            "from golpes_texto.analyze import calcular_metricas\n"
            "from golpes_texto.normalize import tokens\n"
            "from golpes_texto.schema import validar_dataset\n"
            "\n"
            "CSV = RAIZ / 'data' / 'processed' / 'mensagens_golpe.csv'\n"
        ),
        celula_md("## 1. Carregar e validar o dataset\n\nToda linha passa pelo schema fail-closed: fora do contrato, o pipeline aborta — nunca descarta em silêncio."),
        celula_codigo(
            "with open(CSV, newline='', encoding='utf-8') as fh:\n"
            "    linhas = validar_dataset(list(csv.DictReader(fh)))\n"
            "print(f'{len(linhas)} mensagens validadas — 0 PII, 0 fora do schema')"
        ),
        celula_md("## 2. Métricas gerais"),
        celula_codigo(
            "metricas = calcular_metricas(linhas)\n"
            "print('total:', metricas['total_mensagens'])\n"
            "print('tipos:', metricas['tipos_golpe'])\n"
            "print('período:', metricas['periodo'])\n"
            "print('média de palavras por mensagem:', metricas['media_palavras_por_mensagem'])\n"
            "print('taxas:', metricas['taxas'])"
        ),
        celula_md("## 3. Frequência de termos — o vocabulário do golpe"),
        celula_codigo(
            "for item in metricas['termos_frequentes'][:15]:\n"
            "    print(f\"{item['termo']:>15}  {item['ocorrencias']:>3} ocorrências em {item['mensagens']} mensagens\")"
        ),
        celula_md("## 4. Padrões por tipo de golpe — cada golpe tem seu vocabulário"),
        celula_codigo(
            "for tipo, termos in metricas['termos_por_tipo'].items():\n"
            "    top = ', '.join(t['termo'] for t in termos[:5])\n"
            "    print(f'{tipo:>25}: {top}')"
        ),
        celula_md("## 5. Evolução temporal — dezembro é a safra do golpista"),
        celula_codigo(
            "for ponto in metricas['serie_mensal']:\n"
            "    print(ponto['mes'], '█' * ponto['mensagens'], ponto['mensagens'])"
        ),
        celula_md("## 6. Sinais de golpe — o que se repete em quase toda mensagem"),
        celula_codigo(
            "for sinal in metricas['sinais']:\n"
            "    print(f\"{sinal['sinal']:>25}: {sinal['mensagens']:>3} mensagens ({sinal['percentual']}%)\")"
        ),
        celula_md(
            "## 7. O que isso significa\n"
            "\n"
            "- **Urgência + medo** são o motor: a maioria das mensagens cria um prazo curto e uma ameaça (bloqueio, corte, prisão, perda do prêmio).\n"
            "- **O pedido** quase sempre é pagamento por link ou dado/senha/código — nunca há um canal oficial verificável.\n"
            "- **Dezembro concentra** os golpes do 13º e dos Correios: o fim de ano é a safra do golpista.\n"
            "- O vocabulário **distingue o tipo de golpe**: cada tipo tem seus termos próprios — é isso que permite ao `checa-golpe` (e a este dataset, via `data/processed/dataset.json`) treinar e testar detecção por tipo.\n"
            "\n"
            "Reproduza: `python3 scripts/build_dataset.py && python3 scripts/analyze.py && python3 scripts/render_dashboard.py`."
        ),
    ]
    for i, celula in enumerate(celulas, 1):
        celula["id"] = f"celula-{i:02d}"
    documento = {
        "cells": celulas,
        "metadata": {
            "kernelspec": {"display_name": "Python 3",
                           "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.12.0"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(json.dumps(documento, ensure_ascii=False, indent=1) + "\n",
                     encoding="utf-8")
    print(f"notebook gerado: {SAIDA} ({len(celulas)} células)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
