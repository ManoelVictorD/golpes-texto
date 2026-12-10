#!/usr/bin/env python3
"""Verificação de console silencioso (A39) com Chromium headless real.

Serve docs/ por HTTP local, abre o dashboard, captura TODAS as mensagens
de console (qualquer nível) e erros de página, interage com os filtros
(tipo, canal, busca) e relata. Saída 0 = console totalmente silencioso.
Uso: python3 scripts/check_console.py [--url URL] (padrão: servidor local)
"""

from __future__ import annotations

import argparse
import functools
import http.server
import sys
import threading
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SHELL = Path.home() / ".cache" / "ms-playwright" / "chromium_headless_shell-1255" \
    / "chrome-headless-shell-linux64" / "chrome-headless-shell"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default=None)
    args = parser.parse_args()

    from playwright.sync_api import sync_playwright

    mensagens: list = []
    erros_pagina: list = []
    falhas_rede: list = []

    if args.url:
        url = args.url
        servidor = None
    else:
        handler = functools.partial(
            http.server.SimpleHTTPRequestHandler, directory=str(RAIZ / "docs"))
        servidor = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{servidor.server_address[1]}/index.html"

    try:
        with sync_playwright() as pw:
            navegador = pw.chromium.launch(executable_path=str(SHELL))
            pagina = navegador.new_page()
            pagina.on("console", lambda m: mensagens.append(
                f"{m.type}: {m.text}"))
            pagina.on("pageerror", lambda e: erros_pagina.append(str(e)))
            pagina.on("requestfailed", lambda r: falhas_rede.append(
                f"{r.url} ({r.failure})"))
            pagina.goto(url, wait_until="networkidle")
            pagina.wait_for_timeout(800)
            # Interação básica: filtros + busca.
            pagina.select_option("#filtro-tipo", "correios-entrega")
            pagina.wait_for_timeout(300)
            pagina.select_option("#filtro-canal", "sms")
            pagina.wait_for_timeout(300)
            pagina.fill("#busca", "taxa")
            pagina.wait_for_timeout(300)
            pagina.click("#limpar-filtros")
            pagina.wait_for_timeout(300)
            contador = pagina.text_content("#contador-exemplos")
            kpi = pagina.text_content("#kpi-total")
            navegador.close()
    finally:
        if servidor:
            servidor.shutdown()

    print(f"URL: {url}")
    print(f"KPI total: {kpi!r} | contador após limpar filtros: {contador!r}")
    print(f"mensagens de console: {len(mensagens)}")
    for m in mensagens:
        print(f"  CONSOLE {m}")
    print(f"erros de página: {len(erros_pagina)}")
    for e in erros_pagina:
        print(f"  PAGEERROR {e}")
    print(f"requisições com falha: {len(falhas_rede)}")
    for f in falhas_rede:
        print(f"  REQFAIL {f}")
    if mensagens or erros_pagina or falhas_rede:
        return 1
    print("CONSOLE SILENCIOSO — 0 mensagens, 0 erros, 0 falhas de rede")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
