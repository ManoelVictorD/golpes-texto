#!/usr/bin/env python3
"""Gera o dashboard estático em docs/index.html.

O HTML é montado a partir de um template neste script + docs/styles.css
+ docs/app.js (arquivos estáticos versionados). Os dados (métricas +
mensagens anonimizadas) são embutidos como JSON no próprio HTML, gerados
a partir de data/processed/metricas.json e dataset.json, nunca digitados
à mão, para o dashboard mostrar exatamente os números do notebook.

Uso: python3 scripts/render_dashboard.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PROCESSADO_DIR = RAIZ / "data" / "processed"
DOCS_DIR = RAIZ / "docs"

TEMPLATE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>golpes-texto: Laboratório de Evidências Textuais</title>
<meta name="description" content="Dataset anonimizado de mensagens de golpe brasileiras + análise reproduzível dos padrões linguísticos por tipo de golpe, canal e mês (2026).">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; script-src 'self'; img-src 'none'; font-src 'none'; connect-src 'none'; base-uri 'none'; form-action 'none'">
<link rel="stylesheet" href="styles.css">
</head>
<body>
<header class="topo">
  <span class="selo">Evidência · Dataset aberto · 2026</span>
  <h1>golpes-texto: Laboratório de Evidências Textuais</h1>
  <p>Os padrões linguísticos das mensagens de golpe brasileiras, catalogados em dataset aberto e anonimizado, para que qualquer pessoa possa conferir, reproduzir e usar para se proteger.</p>
  <p class="meta">Dataset: <span id="kpi-periodo">__KPI_PERIODO__</span> · <span id="kpi-total-fonte">120</span> mensagens reconstruídas de padrões denunciados publicamente · Nenhum dado pessoal real</p>
</header>
<main>
    <div class="estado-carregando" data-estado="carregando" role="status" aria-busy="true" aria-label="Carregando o laboratório de evidências…"><div class="cartao"><div class="anel" aria-hidden="true"></div><p>Carregando o laboratório de evidências…</p><div class="barra" aria-hidden="true"></div><div class="barra" aria-hidden="true"></div><div class="barra" aria-hidden="true"></div></div></div>
  <section aria-labelledby="t-kpis">
    <h2 id="t-kpis">O retrato em números</h2>
    <div class="kpis">
      <div class="kpi"><div class="numero" id="kpi-total">__KPI_TOTAL__</div><div class="rotulo">mensagens catalogadas</div></div>
      <div class="kpi azul"><div class="numero" id="kpi-tipos">__KPI_TIPOS__</div><div class="rotulo">tipos de golpe</div></div>
      <div class="kpi"><div class="numero" id="kpi-urgencia">__KPI_URGENCIA__</div><div class="rotulo">usam urgência (“hoje”, “agora”, “última chance”)</div></div>
      <div class="kpi azul"><div class="numero" id="kpi-link">__KPI_LINK__</div><div class="rotulo">trazem link suspeito</div></div>
      <div class="kpi verde"><div class="numero" id="kpi-pagamento">__KPI_PAGAMENTO__</div><div class="rotulo">pedem pagamento</div></div>
    </div>
  </section>
  <section aria-labelledby="t-nuvem">
    <h2 id="t-nuvem">Nuvem de termos, o vocabulário do golpe</h2>
    <p>As palavras que mais se repetem nas 120 mensagens (sem stopwords, sem marcadores). Passe o cursor sobre um termo para ver as ocorrências.</p>
    <div class="nuvem" id="nuvem"></div>
  </section>
  <section aria-labelledby="t-tempo">
    <h2 id="t-tempo">Linha do tempo, quando cada golpe aparece</h2>
    <p>Dezembro concentra os golpes do 13º e dos Correios, o fim de ano é a safra do golpista. Dezembro está em vermelho.</p>
    <div class="grafico" id="timeline"></div>
  </section>
  <section aria-labelledby="t-sinais">
    <h2 id="t-sinais">Sinais de golpe, o que se repete em quase toda mensagem</h2>
    <div id="sinais"></div>
  </section>
  <section aria-labelledby="t-tipos">
    <h2 id="t-tipos">Por tipo de golpe, vocabulário próprio de cada um</h2>
    <div class="tabela-rolavel" tabindex="0" role="region" aria-label="Tabela por tipo de golpe, rolável horizontalmente">
    <table>
      <thead><tr><th>Tipo de golpe</th><th>Mensagens</th><th>%</th><th>Termos mais usados</th></tr></thead>
      <tbody id="tabela-tipos"></tbody>
    </table>
    </div>
  </section>
  <section aria-labelledby="t-exemplos">
    <h2 id="t-exemplos">Exemplos anonimizados, leia um golpe de verdade</h2>
    <p>Todas as mensagens são reconstruções de padrões denunciados publicamente. Nomes, telefones, CPFs e domínios foram substituídos por marcadores ou ficcionalizados, o padrão linguístico é o que importa, e é real.</p>
    <div class="filtros">
      <div><label for="filtro-tipo">Tipo de golpe</label>
        <select id="filtro-tipo"><option value="todos">Todos os tipos</option></select></div>
      <div><label for="filtro-canal">Canal</label>
        <select id="filtro-canal"><option value="todos">Todos os canais</option></select></div>
      <div><label for="busca">Buscar palavra no texto</label>
        <input type="search" id="busca" placeholder="ex.: taxa, senha, prêmio"></div>
      <button type="button" id="limpar-filtros">Limpar filtros</button>
    </div>
    <p id="contador-exemplos" aria-live="polite"></p>
    <div id="exemplos"></div>
  </section>
  <section aria-labelledby="t-como">
    <h2 id="t-como">Como este dashboard foi feito, e como conferir</h2>
    <p>Os números acima vêm de <code>data/processed/metricas.json</code>, calculado por <code>scripts/analyze.py</code> sobre o dataset validado. O notebook <code>notebooks/analise-golpes-texto.ipynb</code> executa a mesma análise, célula a célula, e chega aos mesmos números. Para reproduzir:</p>
    <pre><code>python3 scripts/build_dataset.py
python3 scripts/analyze.py
python3 scripts/render_dashboard.py</code></pre>
    <div class="aviso"><strong>Antes de clicar, desconfie:</strong> banco, Correios, Ministério Público e loja nunca pedem senha, código por SMS ou pagamento por link enviado em mensagem. Recebeu algo parecido com os exemplos acima? Não clique, não responda, bloqueie o remetente e denuncie no canal oficial da instituição.</div>
  </section>
  <footer class="rodape">
    <p>golpes-texto · Manoel Victor Duarte · Licença MIT · Dataset versão 1.0.0 (2026-12-10) · Fontes dos padrões: ESET (golpe dos Correios, dez/2026), Banco Central (fraudes no Pix, 2026), imprensa e denúncias públicas de 2026, ver <code>DATA-CARD.md</code> e <code>docs/fontes.md</code>. Compatível com o <code>checa-golpe</code> via <code>data/processed/dataset.json</code>.</p>
  </footer>
</main>
<script type="application/json" id="dados">__DADOS_JSON__</script>
<script src="app.js"></script>
</body>
</html>
"""


def main() -> int:
    with open(PROCESSADO_DIR / "metricas.json", encoding="utf-8") as fh:
        metricas = json.load(fh)
    with open(PROCESSADO_DIR / "dataset.json", encoding="utf-8") as fh:
        dataset = json.load(fh)
    payload = {"metricas": metricas, "mensagens": dataset["mensagens"]}
    dados_json = json.dumps(payload, ensure_ascii=False)
    # O JSON vai dentro de <script type="application/json">: escapar o
    # fechamento de script e o < inicial para o parser não confundir.
    dados_json = dados_json.replace("</", "<\\/")

    # <script type="application/json"> é elemento de texto cru: o HTML não
    # decodifica entidades ali — por isso NÃO se usa html.escape (que
    # corromperia o JSON); basta neutralizar o fechamento "</script>".
    # KPIs pré-renderizados no HTML (CLS 21/12/2026): o estado inicial já
    # nasce com os números reais; o app.js só confirma os mesmos valores.
    def pct(valor: float) -> str:
        return f"{valor:.1f}".replace(".", ",") + "%"

    pagina = (
        TEMPLATE.replace("__DADOS_JSON__", dados_json)
        .replace(
            "__KPI_PERIODO__", f"{metricas['periodo']['inicio']} a {metricas['periodo']['fim']}"
        )
        .replace("__KPI_TOTAL__", str(metricas["total_mensagens"]))
        .replace("__KPI_TIPOS__", str(metricas["tipos_golpe"]))
        .replace("__KPI_URGENCIA__", pct(metricas["taxas"]["com_urgencia_percentual"]))
        .replace("__KPI_LINK__", pct(metricas["taxas"]["com_link_percentual"]))
        .replace("__KPI_PAGAMENTO__", pct(metricas["taxas"]["pede_pagamento_percentual"]))
    )
    saida = DOCS_DIR / "index.html"
    saida.write_text(pagina, encoding="utf-8")
    print(f"dashboard gerado: {saida} ({metricas['total_mensagens']} mensagens embutidas)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
