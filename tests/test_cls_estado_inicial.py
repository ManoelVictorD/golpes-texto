"""Regressão CLS (AUD-04, 21/12/2026): CLS local 0/0,164/0 porque o
skeleton ocupava o fluxo e os contêineres (nuvem/timeline/sinais) nasciam
sem altura. Correção: skeleton fora do fluxo (fixed), reservas de altura
e KPIs pré-renderizados (HTML e template do render_dashboard)."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def test_cls_skeleton_e_reservas():
    css = (RAIZ / "docs/styles.css").read_text(encoding="utf-8")
    assert "position: fixed" in css.split(".estado-carregando {", 1)[1][:200]
    assert "#timeline { aspect-ratio: 960 / 220; }" in css
    assert "#nuvem { min-height:" in css
    assert "#sinais { min-height:" in css
    assert "scrollbar-gutter: stable" in css


def test_cls_kpis_pre_renderizados():
    html = (RAIZ / "docs/index.html").read_text(encoding="utf-8")
    assert 'id="kpi-total">120<' in html
    assert 'id="kpi-urgencia">91,7%<' in html
    template = (RAIZ / "scripts/render_dashboard.py").read_text(encoding="utf-8")
    assert "__KPI_TOTAL__" in template
    assert 'data-estado="carregando"' in template
