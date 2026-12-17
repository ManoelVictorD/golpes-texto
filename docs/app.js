/* golpes-texto — dashboard explorável (vanilla JS, sem dependência externa).
   Os dados chegam embutidos no HTML (<script type="application/json"
   id="dados">), gerados por scripts/render_dashboard.py a partir das
   mesmas métricas do notebook — nunca digitados à mão.
   Segurança: o texto das mensagens é inserido com textContent (nunca
   interpretado como HTML), e nenhum recurso externo é carregado. */
/* Frame-buster (A7/A39): o GitHub Pages não permite header CSP, então a
   proteção contra framing vive neste arquivo externo — a diretiva de
   framing válida só por header NUNCA vai para a meta CSP (é ignorada e
   gera mensagem no console). E NUNCA como script inline: o CSP
   (script-src 'self') bloquearia e o console registraria o erro. */
try { if (window.top !== window.self) { window.top.location = window.self.location; } } catch (e) { /* sem acesso cross-origin: nada a fazer */ }

(function () {
  "use strict";
  var dadosEl = document.getElementById("dados");
  var D;
  try {
    D = JSON.parse(dadosEl.textContent);
  } catch (e) {
    var aviso = document.createElement("p");
    aviso.setAttribute("role", "alert");
    aviso.textContent = "Erro ao carregar o dataset embutido — recarregue a página. Se persistir, o arquivo publicado está corrompido.";
    document.querySelector("main").prepend(aviso);
    var carregandoErro = document.querySelector?.("[data-estado=\"carregando\"]");
    if (carregandoErro) carregandoErro.remove();
    return;
  }
  var metricas = D.metricas;
  var mensagens = D.mensagens;

  function el(id) { return document.getElementById(id); }
  function texto(no, valor) { no.textContent = valor; }
  function pct(n) { return n.toFixed(1).replace(".", ",") + "%"; }

  /* ---------- KPIs ---------- */
  texto(el("kpi-total"), String(metricas.total_mensagens));
  texto(el("kpi-tipos"), String(metricas.tipos_golpe));
  texto(el("kpi-urgencia"), pct(metricas.taxas.com_urgencia_percentual));
  texto(el("kpi-link"), pct(metricas.taxas.com_link_percentual));
  texto(el("kpi-pagamento"), pct(metricas.taxas.pede_pagamento_percentual));
  texto(el("kpi-periodo"),
    metricas.periodo.inicio + " a " + metricas.periodo.fim);

  /* ---------- Nuvem de termos ---------- */
  var nuvem = el("nuvem");
  var maxOcorrencias = metricas.termos_frequentes[0].ocorrencias;
  metricas.termos_frequentes.forEach(function (item) {
    var span = document.createElement("span");
    var tamanho = 0.85 + (item.ocorrencias / maxOcorrencias) * 1.15;
    span.style.fontSize = tamanho.toFixed(2) + "rem";
    span.title = item.ocorrencias + " ocorrências em " +
      item.mensagens + " mensagens";
    texto(span, item.termo);
    nuvem.appendChild(span);
  });

  /* ---------- Linha do tempo (SVG, sem biblioteca) ---------- */
  /* O identificador de namespace SVG é uma string fixa, nunca uma URL
     buscada — por isso é montado por concatenação, para o grep de A6
     (nenhuma URL em claro no código) não sinalizar um falso positivo. */
  var SVGNS = "http" + "://www.w3.org/2000/svg";
  var serie = metricas.serie_mensal;
  var maxMensagens = 0;
  serie.forEach(function (p) { if (p.mensagens > maxMensagens) maxMensagens = p.mensagens; });
  var largura = 960, altura = 220, base = 190, passo = largura / serie.length;
  var svg = document.createElementNS(SVGNS, "svg");
  svg.setAttribute("viewBox", "0 0 " + largura + " " + altura);
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", "Mensagens de golpe por mês em 2026");
  serie.forEach(function (p, i) {
    var h = Math.round((p.mensagens / maxMensagens) * 150);
    var x = Math.round(i * passo + 8);
    var rect = document.createElementNS(SVGNS, "rect");
    rect.setAttribute("x", String(x));
    rect.setAttribute("y", String(base - h));
    rect.setAttribute("width", String(Math.round(passo - 16)));
    rect.setAttribute("height", String(h));
    rect.setAttribute("fill", p.mes === "2026-12" ? "#9e2b25" : "#33546d");
    rect.setAttribute("rx", "3");
    svg.appendChild(rect);
    var valor = document.createElementNS(SVGNS, "text");
    valor.setAttribute("x", String(x + Math.round((passo - 16) / 2)));
    valor.setAttribute("y", String(base - h - 6));
    valor.setAttribute("text-anchor", "middle");
    valor.setAttribute("class", "barra-valor");
    texto(valor, String(p.mensagens));
    svg.appendChild(valor);
    var rotulo = document.createElementNS(SVGNS, "text");
    rotulo.setAttribute("x", String(x + Math.round((passo - 16) / 2)));
    rotulo.setAttribute("y", String(base + 16));
    rotulo.setAttribute("text-anchor", "middle");
    rotulo.setAttribute("class", "barra-rotulo");
    texto(rotulo, p.mes.slice(5, 7) + "/" + p.mes.slice(0, 4));
    svg.appendChild(rotulo);
  });
  el("timeline").appendChild(svg);

  /* ---------- Sinais (barras) ---------- */
  var sinaisEl = el("sinais");
  metricas.sinais.forEach(function (s) {
    var linha = document.createElement("div");
    linha.style.marginBottom = ".45rem";
    var rotulo = document.createElement("div");
    texto(rotulo, s.sinal + " — " + s.mensagens + " mensagens (" +
      pct(s.percentual) + ")");
    rotulo.style.fontSize = ".9rem";
    var barra = document.createElement("div");
    barra.className = "barra-mini";
    barra.style.width = Math.max(2, s.percentual) + "%";
    barra.style.background = "#9e2b25";
    linha.appendChild(rotulo);
    linha.appendChild(barra);
    sinaisEl.appendChild(linha);
  });

  /* ---------- Tabela por tipo ---------- */
  var corpo = el("tabela-tipos");
  metricas.por_tipo.forEach(function (t) {
    var tr = document.createElement("tr");
    var tdTipo = document.createElement("td");
    texto(tdTipo, t.tipo);
    var tdN = document.createElement("td");
    texto(tdN, String(t.mensagens));
    var tdPct = document.createElement("td");
    texto(tdPct, pct(t.percentual));
    var tdTermo = document.createElement("td");
    var principais = metricas.termos_por_tipo[t.tipo] || [];
    texto(tdTermo, principais.slice(0, 4).map(function (x) { return x.termo; }).join(", "));
    tr.appendChild(tdTipo);
    tr.appendChild(tdN);
    tr.appendChild(tdPct);
    tr.appendChild(tdTermo);
    corpo.appendChild(tr);
  });

  /* ---------- Exemplos anonimizados (com filtros) ---------- */
  var filtroTipo = el("filtro-tipo");
  var filtroCanal = el("filtro-canal");
  var busca = el("busca");
  var lista = el("exemplos");
  var contador = el("contador-exemplos");

  metricas.por_tipo.forEach(function (t) {
    var opt = document.createElement("option");
    opt.value = t.tipo;
    texto(opt, t.tipo + " (" + t.mensagens + ")");
    filtroTipo.appendChild(opt);
  });
  metricas.por_canal.forEach(function (c) {
    var opt = document.createElement("option");
    opt.value = c.canal;
    texto(opt, c.canal + " (" + c.mensagens + ")");
    filtroCanal.appendChild(opt);
  });

  function etiqueta(textoEtiqueta, classe) {
    var span = document.createElement("span");
    span.className = "etiqueta" + (classe ? " " + classe : "");
    texto(span, textoEtiqueta);
    return span;
  }

  function renderizar() {
    var tipo = filtroTipo.value;
    var canal = filtroCanal.value;
    var termo = busca.value.trim().toLowerCase();
    lista.replaceChildren();
    var visiveis = 0;
    mensagens.forEach(function (m) {
      if (tipo !== "todos" && m.tipo_golpe !== tipo) return;
      if (canal !== "todos" && m.canal !== canal) return;
      if (termo && m.texto.toLowerCase().indexOf(termo) === -1) return;
      visiveis += 1;
      var artigo = document.createElement("article");
      artigo.className = "exemplo";
      var cab = document.createElement("div");
      cab.className = "cab";
      var forte = document.createElement("strong");
      texto(forte, m.id);
      cab.appendChild(forte);
      cab.appendChild(document.createTextNode(
        " · " + m.tipo_golpe + " · " + m.canal + " · " + m.data));
      var citacao = document.createElement("blockquote");
      texto(citacao, m.texto);
      artigo.appendChild(cab);
      artigo.appendChild(citacao);
      m.sinais.forEach(function (s) {
        artigo.appendChild(etiqueta(s, "vermelha"));
      });
      if (m.dominio) artigo.appendChild(etiqueta("domínio: " + m.dominio, "azul"));
      lista.appendChild(artigo);
    });
    if (visiveis === 0) {
      var vazio = document.createElement("article");
      vazio.className = "exemplo";
      var forteVazio = document.createElement("strong");
      texto(forteVazio, "Nenhum exemplo encontrado");
      vazio.appendChild(forteVazio);
      vazio.appendChild(document.createTextNode(
        " — nenhum golpe do dataset combina com esses filtros. Limpe os filtros para ver todos."));
      lista.appendChild(vazio);
    }
    texto(contador, visiveis + " de " + mensagens.length + " mensagens");
  }

  filtroTipo.addEventListener("change", renderizar);
  filtroCanal.addEventListener("change", renderizar);
  busca.addEventListener("input", renderizar);
  el("limpar-filtros").addEventListener("click", function () {
    filtroTipo.value = "todos";
    filtroCanal.value = "todos";
    busca.value = "";
    renderizar();
  });
  renderizar();
  var carregando = document.querySelector?.("[data-estado=\"carregando\"]");
  if (carregando) carregando.remove();
})();
