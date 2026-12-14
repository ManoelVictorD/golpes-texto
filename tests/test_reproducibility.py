"""Testes de reprodutibilidade: notebook executa e gera os mesmos números."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import nbformat
from nbconvert.preprocessors import ExecutePreprocessor

RAIZ = Path(__file__).resolve().parents[1]


def test_notebook_executa_sem_erro(tmp_path):
    copia = tmp_path / "repo"
    shutil.copytree(
        RAIZ, copia,
        ignore=shutil.ignore_patterns(".venv", "__pycache__",
                                      ".pytest_cache", ".git"))
    notebook_path = copia / "notebooks" / "analise-golpes-texto.ipynb"
    with open(notebook_path, encoding="utf-8") as fh:
        notebook = nbformat.read(fh, as_version=4)
    executor = ExecutePreprocessor(timeout=120, kernel_name="python3")
    # Como o CI (nbconvert CLI): o diretório de execução é o diretório do
    # notebook, não a raiz do repo — o notebook tem que se virar sozinho.
    executor.preprocess(
        notebook,
        {"metadata": {"path": str(copia / "notebooks")}})
    saidas = []
    for celula in notebook.cells:
        for saida in celula.get("outputs", []):
            if saida.get("text"):
                saidas.append("".join(saida["text"]))
            if saida.get("data", {}).get("text/plain"):
                saidas.append("".join(saida["data"]["text/plain"]))
    texto = "\n".join(saidas)
    assert "120 mensagens validadas" in texto
    assert "total: 120" in texto
    assert "link" in texto  # termo mais frequente aparece na saída


def test_pipeline_reconstroi_metricas_identicas(tmp_path):
    copia = tmp_path / "repo"
    shutil.copytree(
        RAIZ, copia,
        ignore=shutil.ignore_patterns(".venv", "__pycache__",
                                      ".pytest_cache", ".git"))
    with open(copia / "data" / "processed" / "metricas.json",
              encoding="utf-8") as fh:
        antes = json.load(fh)
    env = {"PATH": "/usr/bin:/bin", "PYTHONPATH": "src",
           "HOME": str(tmp_path)}
    for script in ("build_dataset.py", "analyze.py", "render_dashboard.py"):
        resultado = subprocess.run(
            [sys.executable, f"scripts/{script}"], cwd=copia,
            capture_output=True, text=True, env=env, timeout=120)
        assert resultado.returncode == 0, resultado.stderr
    with open(copia / "data" / "processed" / "metricas.json",
              encoding="utf-8") as fh:
        depois = json.load(fh)
    assert antes == depois


# --- Auditoria 14/12 (bloco B): manifesto e CSV anti-fórmula ---
def test_manifesto_hashes_conferem():
    import hashlib
    import json

    manifesto = json.loads((RAIZ / "data/raw/manifest.json").read_text(encoding="utf-8"))
    for caminho, info in manifesto["arquivos"].items():
        real = hashlib.sha256((RAIZ / caminho).read_bytes()).hexdigest()
        assert info["sha256"] == real, caminho
        assert len(info["sha256"]) == 64, caminho


def test_celula_csv_segura_neutraliza_formula():
    from golpes_texto.export import celula_csv_segura

    for valor in ("=2+5", "+2+5", "-2+5", "@SUM(A1)", "|calc", " =2+5"):
        assert celula_csv_segura(valor) == "'" + valor
    assert celula_csv_segura("texto normal") == "texto normal"
    assert celula_csv_segura(42) == 42
