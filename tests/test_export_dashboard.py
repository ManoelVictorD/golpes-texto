"""Testes do export para o checa-golpe e do dashboard."""

import json
import re
from pathlib import Path

from golpes_texto.export import exportar_dataset
from golpes_texto.schema import SINAIS_VALIDOS

RAIZ = Path(__file__).resolve().parents[1]


def test_export_tem_120_mensagens_com_campos_do_contrato():
    with open(RAIZ / "data" / "processed" / "dataset.json", encoding="utf-8") as fh:
        documento = json.load(fh)
    assert documento["versao"] == 1
    assert documento["total"] == 120
    assert len(documento["mensagens"]) == 120
    for mensagem in documento["mensagens"]:
        assert set(mensagem) == {
            "id",
            "tipo_golpe",
            "canal",
            "data",
            "texto",
            "sinais",
            "dominio",
            "fonte",
        }
        assert set(mensagem["sinais"]) <= set(SINAIS_VALIDOS)
        assert mensagem["dominio"] is None or isinstance(mensagem["dominio"], str)


def test_export_gerado_bate_com_o_commitado():
    with open(RAIZ / "data" / "processed" / "dataset.json", encoding="utf-8") as fh:
        commitado = json.load(fh)
    import csv
    from golpes_texto.schema import validar_dataset

    with open(
        RAIZ / "data" / "processed" / "mensagens_golpe.csv", newline="", encoding="utf-8"
    ) as fh:
        linhas = validar_dataset(list(csv.DictReader(fh)))
    assert exportar_dataset(linhas) == commitado


def test_dashboard_sem_recurso_externo_e_sem_http():
    pagina = (RAIZ / "docs" / "index.html").read_text(encoding="utf-8")
    assert "Content-Security-Policy" in pagina
    assert "frame-ancestors" not in pagina
    assert "http://" not in pagina
    assert "https://" not in pagina
    assert 'src="http' not in pagina and 'href="http' not in pagina
    assert "<script src=" in pagina  # só app.js local
    assert (
        pagina.count("<script") == 2
    )  # dados JSON + app.js (frame-buster vive no app.js: inline seria bloqueado pelo CSP)
    assert "console." not in (RAIZ / "docs" / "app.js").read_text(encoding="utf-8")
    assert "innerHTML" not in (RAIZ / "docs" / "app.js").read_text(encoding="utf-8")


def test_dashboard_dados_embutidos_iguais_as_metricas():
    pagina = (RAIZ / "docs" / "index.html").read_text(encoding="utf-8")
    match = re.search(
        r'<script type="application/json" id="dados">(.*?)</script>', pagina, re.DOTALL
    )
    assert match is not None
    dados = json.loads(match.group(1))
    with open(RAIZ / "data" / "processed" / "metricas.json", encoding="utf-8") as fh:
        metricas = json.load(fh)
    assert dados["metricas"] == metricas
    assert len(dados["mensagens"]) == 120
    assert {m["id"] for m in dados["mensagens"]} == {f"GT-{i:03d}" for i in range(1, 121)}
