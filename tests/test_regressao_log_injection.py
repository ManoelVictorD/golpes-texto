"""Regressão dos alertas CodeQL js/log-injection (#1 e #2).

Mensagem vinda da página do navegador era impressa crua no log: uma
quebra de linha embutida forjava uma segunda linha de log. A correção
escapa o valor com JSON.stringify na origem, antes de imprimir.
"""

import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = RAIZ / "scripts" / "console-check.mjs"


def test_log_injection_valor_logado_sem_quebra_de_linha():
    codigo = SCRIPT.read_text(encoding="utf-8")
    assert "JSON.stringify(state)" in codigo
    assert "JSON.stringify(m.slice(0, 300))" in codigo
    # Nenhum console.log/error imprime variável crua da página.
    crus = ("${m.", "${m}", "${state}", "${text}")
    for linha in codigo.splitlines():
        if "console.log" in linha or "console.error" in linha:
            assert not any(cru in linha for cru in crus), linha
