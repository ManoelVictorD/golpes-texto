"""Regressão do alerta CodeQL js/log-injection (#1 em scripts/console-check.mjs).

Mensagem vinda da página do navegador era impressa crua no log: uma
quebra de linha embutida forjava uma segunda linha de log. A correção
troca quebras de linha por espaço na origem, antes de imprimir.
"""

import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = RAIZ / "scripts" / "console-check.mjs"


def test_log_injection_valor_logado_sem_quebra_de_linha():
    codigo = SCRIPT.read_text(encoding="utf-8")
    assert "semQuebra" in codigo
    assert r"replace(/[\r\n" in codigo, "sanitizador de quebras presente"
    # Nenhum console.log/error imprime variável crua da página.
    for linha in codigo.splitlines():
        if "console.log" in linha or "console.error" in linha:
            assert "${m." not in linha and "${m}" not in linha and "${state}" not in linha and "${text}" not in linha, linha
