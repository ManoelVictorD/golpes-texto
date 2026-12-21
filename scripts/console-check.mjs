// console-check.mjs — A39: console do navegador totalmente silencioso.
// Abre o site (servido localmente) no Chrome/Chromium headless via CDP
// (sem dependências: WebSocket nativo do Node 24), captura TODAS as
// mensagens do console (console API, exceções não tratadas e entradas
// do Log do navegador) no carregamento e FALHA (exit 1) se houver
// qualquer mensagem. Exit 0 só com 0 mensagens e página carregada.
// Uso: node scripts/console-check.mjs [url]
// Binário: CHROME_PATH ou google-chrome/chromium do ambiente.
import { spawn, execSync } from "node:child_process";

const url = process.argv[2] || "http://127.0.0.1:4173/";
const settleMs = 5000;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function findChrome() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH;
  for (const name of ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser"]) {
    try {
      const p = execSync(`command -v ${name}`, { encoding: "utf8" }).trim();
      if (p) return p;
    } catch { /* próximo */ }
  }
  throw new Error("nenhum Chrome/Chromium encontrado (defina CHROME_PATH)");
}

const port = 9333;
const proc = spawn(findChrome(), [
  "--headless=new", "--no-sandbox", "--disable-gpu",
  `--remote-debugging-port=${port}`, "about:blank",
], { stdio: "ignore" });

try {
  let wsUrl = null;
  for (let i = 0; i < 150 && !wsUrl; i += 1) {
    try {
      // Justificativa do nosemgrep na linha seguinte: endpoint CDP do Chrome headless lançado por este script, só em loopback (127.0.0.1), sem tráfego de rede; TLS não se aplica ao CDP local.
      const r = await fetch(`http://127.0.0.1:${port}/json/list`); // nosemgrep: typescript.react.security.react-insecure-request.react-insecure-request
      const j = await r.json();
      wsUrl = j[0]?.webSocketDebuggerUrl || null;
    } catch { /* aguardando o navegador subir */ }
    if (!wsUrl) await sleep(200);
  }
  if (!wsUrl) throw new Error("CDP não respondeu");

  const msgs = [];
  const ws = new WebSocket(wsUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  let id = 0;
  const pending = new Map();
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
    if (m.method === "Runtime.consoleAPICalled") {
      msgs.push(`console.${m.params.type}: ${(m.params.args || []).map((a) => a.value ?? a.description ?? "").join(" ")}`);
    }
    if (m.method === "Runtime.exceptionThrown") {
      msgs.push(`exception: ${m.params.exceptionDetails?.exception?.description || m.params.exceptionDetails?.text || ""}`);
    }
    if (m.method === "Log.entryAdded") {
      msgs.push(`log.${m.params.entry.level}: ${m.params.entry.text}`);
    }
  };
  const send = (method, params = {}) =>
    new Promise((res) => { const i = ++id; pending.set(i, res); ws.send(JSON.stringify({ id: i, method, params })); });

  await send("Runtime.enable");
  await send("Log.enable");
  await send("Page.enable");
  await send("Page.navigate", { url });
  await sleep(settleMs);
  const probe = await send("Runtime.evaluate", {
    expression: "location.href + ' | ' + document.readyState + ' | ' + document.title + ' | ' + document.body.innerText.length",
    returnByValue: true,
  });
  const state = probe.result?.result?.value || "";
  // Sem log-injection (alertas CodeQL js/log-injection #1 e #2): valor
  // vindo da página só entra no log escapado via JSON.stringify, que
  // neutraliza quebras de linha e caracteres de controle na origem.
  console.log(`console-check: ${JSON.stringify(state)}`);
  console.log(`console-check: ${msgs.length} mensagem(ns) no console`);
  for (const m of msgs) console.log(`  ${JSON.stringify(m.slice(0, 300))}`);
  ws.close();
  if (!state.startsWith(url) || msgs.length > 0) process.exit(1);
} finally {
  proc.kill();
}
