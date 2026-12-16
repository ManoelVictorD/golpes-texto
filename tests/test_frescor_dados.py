"""Frescor de dados (onda 4, 16/12/2026): dado vencido falha o CI.

A marca de frescor é a data já registrada nos dados; o teto de idade
obriga revisão/atualização em vez de exibir dado velho como atual.
"""

import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_IDADE_DIAS = 365


def test_frescor_dos_dados():
    dados = json.loads(
        (ROOT / "data/processed/metricas.json").read_text(encoding="utf-8")
    )
    bruto = dados["periodo"]["fim"]
    gerado = date.fromisoformat(str(bruto)[:10])
    idade = (date.today() - gerado).days
    assert idade <= MAX_IDADE_DIAS, (
        f"dados com {idade} dias (teto {MAX_IDADE_DIAS}): revisar a fonte e "
        "atualizar a marca de frescor antes de seguir exibindo como atual"
    )
