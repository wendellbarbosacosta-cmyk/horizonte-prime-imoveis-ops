"""Testes da Fase 5: workflow GitHub Pages, README final e fluxo E2E completo em Node VM."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PAGES_YML = ROOT / ".github" / "workflows" / "pages.yml"
README = ROOT / "README.md"


def test_workflow_github_pages_valido() -> None:
    assert PAGES_YML.exists()
    conteudo = PAGES_YML.read_text(encoding="utf-8")
    assert "pages: write" in conteudo
    assert "id-token: write" in conteudo
    assert "actions/upload-pages-artifact@v3" in conteudo
    assert "path: site" in conteudo
    assert "actions/deploy-pages@v4" in conteudo


def test_readme_final_documenta_fases_kpis_e_pages() -> None:
    texto = README.read_text(encoding="utf-8")
    for marcador in (
        "F1:",
        "F2:",
        "F3:",
        "F4:",
        "F5:",
        "1.640",
        "412",
        "84",
        "5,1%",
        "37.680.000",
        "https://wendellbarbosacosta-cmyk.github.io/horizonte-prime-imoveis-ops/",
        "painel_conversao.html",
        "canva.link/7hve4yugk25ts1m",
    ):
        assert marcador in texto, f"Marcador ausente no README.md: {marcador}"


def test_e2e_fluxo_completo_simulador_lead_form_e_dashboard() -> None:
    if shutil.which("node") is None:
        pytest.skip("Node.js não disponível no ambiente")

    script_node = r"""
const fs = require("fs");
const vm = require("vm");
const assert = require("assert");

function makeStorage() {
  const data = new Map();
  return {
    getItem: (k) => (data.has(k) ? data.get(k) : null),
    setItem: (k, v) => data.set(k, String(v)),
    removeItem: (k) => data.delete(k),
    clear: () => data.clear()
  };
}

function makeElement(tag = "div") {
  const listeners = {};
  const attrs = {};
  return {
    tagName: tag.toUpperCase(),
    id: "",
    className: "",
    textContent: "",
    value: "",
    checked: false,
    disabled: false,
    colSpan: 1,
    max: 1,
    children: [],
    get options() { return this.children; },
    get firstChild() { return this.children[0] || null; },
    appendChild(child) { this.children.push(child); return child; },
    removeChild(child) {
      const idx = this.children.indexOf(child);
      if (idx >= 0) this.children.splice(idx, 1);
      return child;
    },
    addEventListener(ev, fn) { listeners[ev] = listeners[ev] || []; listeners[ev].push(fn); },
    async dispatch(ev, evtObj) {
      for (const fn of (listeners[ev] || [])) {
        await fn(evtObj || { preventDefault() {} });
      }
    },
    setAttribute(k, v) { attrs[k] = String(v); },
    getAttribute(k) { return attrs[k] || null; },
    querySelector(sel) {
      if (sel === 'button[type="submit"]') return submitBtn;
      return null;
    },
    querySelectorAll() { return []; },
    closest() { return { id: "hero" }; },
    focus() {},
    reset() {
      this.nome.value = "";
      this.whatsapp.value = "";
      this.tipologia.value = "";
      this.faixa_renda.value = "";
      this.mensagem.value = "";
      this.consentimento_lgpd.checked = false;
    }
  };
}

const submitBtn = makeElement("button");
const form = makeElement("form");
form.nome = makeElement("input");
form.whatsapp = makeElement("input");
form.tipologia = makeElement("select");
form.faixa_renda = makeElement("select");
form.mensagem = makeElement("textarea");
form.consentimento_lgpd = makeElement("input");
const feedback = makeElement("div");

const simTipologia = Object.assign(makeElement("select"), { value: "Casa Térrea 3 Suítes" });
const simValor = Object.assign(makeElement("input"), { value: "780000" });
const simEntrada = Object.assign(makeElement("input"), { value: "156000" });
const simPrazo = Object.assign(makeElement("input"), { value: "360" });
const simTaxa = Object.assign(makeElement("input"), { value: "10.5" });
const simSistema = Object.assign(makeElement("select"), { value: "SAC" });
const btnSimular = makeElement("button");
const btnLevar = makeElement("button");

const elementsById = {
  "lead-form": form,
  "form-feedback": feedback,
  "lead-tipologia": form.tipologia,
  "lead-mensagem": form.mensagem,
  "sim-tipologia": simTipologia,
  "sim-valor": simValor,
  "sim-entrada": simEntrada,
  "sim-prazo": simPrazo,
  "sim-taxa": simTaxa,
  "sim-sistema": simSistema,
  "sim-feedback": makeElement("div"),
  "btn-simular": btnSimular,
  "btn-levar-simulacao": btnLevar,
  "res-primeira": makeElement("strong"),
  "res-sistema-label": makeElement("span"),
  "res-financiado": makeElement("span"),
  "res-ultima": makeElement("span"),
  "res-juros": makeElement("span"),
  "res-total": makeElement("span"),
  "filter-canal": Object.assign(makeElement("select"), { value: "todos" }),
  "btn-clear-demo": makeElement("button"),
  "kpi-visitas": makeElement("strong"),
  "kpi-simulacoes": makeElement("strong"),
  "kpi-leads": makeElement("strong"),
  "kpi-conversao": makeElement("span"),
  "kpi-vgv": makeElement("strong"),
  "demo-counter": makeElement("span"),
  "table-count": makeElement("span"),
  "chart-canais": makeElement("div"),
  "chart-tipologias": makeElement("div"),
  "leads-tbody": makeElement("tbody")
};

const domListeners = [];
const localStorage = makeStorage();
const sessionStorage = makeStorage();

const sandbox = {
  window: {
    location: {
      search: "?utm_source=meta_ads&utm_medium=cpc&utm_campaign=e2e_teste",
      pathname: "/index.html"
    },
    localStorage,
    sessionStorage,
    dataLayer: [],
    setTimeout,
    clearTimeout
  },
  document: {
    addEventListener(ev, fn) { if (ev === "DOMContentLoaded") domListeners.push(fn); },
    getElementById(id) { return elementsById[id] || null; },
    querySelectorAll() { return []; },
    createElement(tag) { return makeElement(tag); }
  },
  URLSearchParams,
  TextEncoder,
  Uint8Array, Uint32Array, DataView, Math, Date, Object, Array, Set, JSON, String, Boolean,
  Error, Number, parseInt, parseFloat, unescape, encodeURIComponent, console
};
sandbox.window.window = sandbox.window;
sandbox.window.document = sandbox.document;

for (const file of [
  "site/assets/js/config.js",
  "site/assets/js/tracker.js",
  "site/assets/js/simulator.js",
  "site/assets/js/lead_form.js",
  "site/assets/js/synthetic_data.js",
  "site/assets/js/dashboard.js"
]) {
  vm.runInNewContext(fs.readFileSync(file, "utf8"), sandbox);
}

(async () => {
  for (const fn of domListeners) fn();

  const utm = sandbox.window.HorizonteTracker.getUtm();
  assert.strictEqual(utm.utm_source, "meta_ads");
  assert.strictEqual(utm.utm_medium, "cpc");
  assert.strictEqual(utm.utm_campaign, "e2e_teste");

  // 1. Executa simulação SAC (dispara evento simulation_run)
  await btnSimular.dispatch("click");
  const sim = sandbox.window.HorizonteSimulator.getUltimaSimulacao();
  assert.strictEqual(sim.sistema, "SAC");
  assert.ok(sim.primeira_parcela > sim.ultima_parcela);

  // 2. Submissão sem LGPD deve ser rejeitada
  form.nome.value = "Teste Sem LGPD";
  form.whatsapp.value = "(61) 90000-1111";
  form.tipologia.value = "Casa Térrea 3 Suítes";
  form.faixa_renda.value = "Acima de R$ 20.000";
  form.consentimento_lgpd.checked = false;
  await form.dispatch("submit");
  assert.ok(feedback.className.includes("is-error"));
  assert.strictEqual(sandbox.window.HorizonteLeadForm.getLeadsDemo().length, 0);

  // 3. Submissão válida com payload XSS deve sanitizar, mascarar e somar VGV
  form.nome.value = "<script>alert(1)</script>Roberto Demo";
  form.whatsapp.value = "(61) 90000-8899";
  form.tipologia.value = "Casa Térrea 3 Suítes";
  form.faixa_renda.value = "Acima de R$ 20.000";
  form.mensagem.value = "Interesse em <b>financiamento</b> SAC";
  form.consentimento_lgpd.checked = true;
  await form.dispatch("submit");

  await new Promise((r) => setTimeout(r, 30));

  const leads = sandbox.window.HorizonteLeadForm.getLeadsDemo();
  assert.strictEqual(leads.length, 1);
  assert.strictEqual(leads[0].nome, "Roberto Demo");
  assert.strictEqual(leads[0].whatsapp_mascarado, "(61) *****-8899");
  assert.strictEqual(leads[0].contato_hash_sha256.length, 64);
  assert.strictEqual(leads[0].vgv_potencial, 780000);
  assert.strictEqual(leads[0].utm_source, "meta_ads");
  assert.strictEqual(leads[0].modo_envio, "demo_local");
  assert.ok(!JSON.stringify(leads[0]).includes("90000-8899"));

  const eventos = sandbox.window.HorizonteTracker.getEvents().map((e) => e.event_name);
  assert.ok(eventos.includes("page_view"));
  assert.ok(eventos.includes("simulation_run"));
  assert.ok(eventos.includes("lead_submit_error"));
  assert.ok(eventos.includes("lead_submit_success"));

  // 4. Atualiza dashboard e valida KPIs consolidados, filtro e limpeza
  await elementsById["filter-canal"].dispatch("change");
  const preVisitas = elementsById["kpi-visitas"].textContent;
  const preSimulacoes = elementsById["kpi-simulacoes"].textContent;
  const preLeads = elementsById["kpi-leads"].textContent;
  const preVgv = elementsById["kpi-vgv"].textContent;
  const firstRow = elementsById["leads-tbody"].children[0];
  const firstRowText = firstRow.children.map((td) => td.textContent);

  // Filtra meta_ads
  elementsById["filter-canal"].value = "meta_ads";
  await elementsById["filter-canal"].dispatch("change");
  const metaLeads = elementsById["kpi-leads"].textContent;

  // Adiciona lead de canal novo e verifica <option> dinâmica
  const demoArr = JSON.parse(localStorage.getItem("horizonte_demo_leads_v1"));
  demoArr.push({
    lead_id: "HOR-LI-01",
    timestamp_iso: new Date().toISOString(),
    nome: "Paula Canal Novo",
    whatsapp_mascarado: "(61) *****-9900",
    tipologia: "Lote Residencial 360m²",
    vgv_potencial: 260000,
    utm_source: "linkedin_ads",
    modo_envio: "webhook_ok"
  });
  localStorage.setItem("horizonte_demo_leads_v1", JSON.stringify(demoArr));
  elementsById["filter-canal"].value = "todos";
  await elementsById["filter-canal"].dispatch("change");
  const hasLinkedinOpt = elementsById["filter-canal"].options.some(
    (o) => o.value === "linkedin_ads"
  );
  const badgeWebhook = elementsById["leads-tbody"].children[0].children[7].children[0].textContent;

  // Limpa demo e confirma restauração exata
  await elementsById["btn-clear-demo"].dispatch("click");
  const restauradoLeads = elementsById["kpi-leads"].textContent;

  console.log(JSON.stringify({
    preVisitas,
    preSimulacoes,
    preLeads,
    preVgv,
    visitas: elementsById["kpi-visitas"].textContent,
    simulacoes: elementsById["kpi-simulacoes"].textContent,
    leads: restauradoLeads,
    metaLeads,
    hasLinkedinOpt,
    badgeWebhook,
    vgv: elementsById["kpi-vgv"].textContent,
    firstRowNome: firstRowText[2],
    firstRowMask: firstRowText[3],
    firstRowBadge: firstRow.children[7].children[0].textContent
  }));
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
"""
    res = subprocess.run(
        ["node", "-e", script_node],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    out = json.loads(res.stdout.strip())
    assert out["preVisitas"] in ("1.641", "1,641")
    assert out["preSimulacoes"] == "413"
    assert out["preLeads"] == "85"
    assert out["preVgv"] == "R$ 38,5M"
    assert out["visitas"] in ("1.640", "1,640")
    assert out["simulacoes"] == "412"
    assert out["leads"] == "84"
    assert out["metaLeads"] == "37"
    assert out["hasLinkedinOpt"] is True
    assert out["badgeWebhook"] == "Webhook OK"
    assert out["vgv"] == "R$ 37,7M"
    assert out["firstRowNome"] == "Roberto Demo"
    assert out["firstRowMask"] == "(61) *****-8899"
    assert out["firstRowBadge"] == "Demo ao vivo"
