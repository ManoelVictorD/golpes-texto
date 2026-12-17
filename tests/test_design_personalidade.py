"""Personalidade refinada (17/12/2026): identidade do domínio nos
tokens, sem camada parametrizada da onda 3."""

from pathlib import Path

CSS = Path("docs/styles.css").read_text(encoding="utf-8")


def test_refinamento_sem_camada_parametrizada():
    assert "Refinamento de personalidade" in CSS
    assert "Personalidade onda 3" not in CSS
