"""Testes da Fase 3: simulador Price/SAC (paridade JS/Python), tracker, LGPD e webhooks."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from src.contracts import (
    EVENTOS_VALIDOS,
    FAIXAS_RENDA_VALIDAS,
    TIPOLOGIAS_VALIDAS,
    anonimizar_contato_sha256,
    mascarar_whatsapp,
    sanitizar_texto,
)
from src.financing import simular_financiamento

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "site"
INDEX_HTML = SITE_DIR / "index.html"
TRACKER_JS = SITE_DIR / "assets" / "js" / "tracker.js"
SIMULATOR_JS = SITE_DIR / "assets" / "js" / "simulator.js"
LEAD_FORM_JS = SITE_DIR / "assets" / "js" / "lead_form.js"
INT_DIR = ROOT / "integrations"
APPS_SCRIPT = INT_DIR / "google_sheets_apps_script.gs"
N8N_JSON = INT_DIR / "n8n_lead_capture_workflow.json"
INT_README = INT_DIR / "README_INTEGRACOES.md"


def test_arquivos_f3_e_ordem_scripts() -> None:
    for arq in (TRACKER_JS, SIMULATOR_JS, LEAD_FORM_JS, APPS_SCRIPT, N8N_JSON, INT_README):
        assert arq.exists(), f"Ausente: {arq.relative_to(ROOT)}"

    html = INDEX_HTML.read_text(encoding="utf-8")
    scripts = re.findall(r'<script\s+src="([^"]+)"\s*></script>', html)
    assert scripts == [
        "assets/js/config.js",
        "assets/js/tracker.js",
        "assets/js/simulator.js",
        "assets/js/lead_form.js",
        "assets/js/ui.js",
    ]


def test_contratos_tracker_e_lead_form() -> None:
    trk = TRACKER_JS.read_text(encoding="utf-8")
    for ev in EVENTOS_VALIDOS:
        assert f'"{ev}"' in trk

    lf = LEAD_FORM_JS.read_text(encoding="utf-8")
    for tip in TIPOLOGIAS_VALIDAS:
        assert f'"{tip}"' in lf
    for faixa in FAIXAS_RENDA_VALIDAS:
        assert f'"{faixa}"' in lf
    assert "AbortController" in lf
    assert "horizonte_demo_leads_v1" in lf


def test_n8n_e_apps_script_hardened() -> None:
    raw_n8n = N8N_JSON.read_text(encoding="utf-8")
    wf = json.loads(raw_n8n)
    assert wf["meta"]["templateCredsSetupCompleted"] is False
    assert "$env.PRIVACY_SALT" in raw_n8n
    assert "$env.GOOGLE_SHEETS_SPREADSHEET_ID" in raw_n8n
    assert "$env.CRM_WEBHOOK_URL" in raw_n8n

    gs = APPS_SCRIPT.read_text(encoding="utf-8")
    assert "LockService.getScriptLock()" in gs
    assert "PropertiesService.getScriptProperties()" in gs
    assert 'props.getProperty("PRIVACY_SALT")' in gs
    assert "FAIXAS_RENDA_VALIDAS" in gs
    assert "payload.consentimento_lgpd !== true" in gs
    assert "/^[=+\\-@\\t\\r]/" in gs

    if shutil.which("node") is None:
        pytest.skip("Node.js não disponível")

    node_code = r"""
const fs = require("fs");
const vm = require("vm");
const assert = require("assert");
const crypto = require("crypto");

// Executa jsCode real do nó de validação do n8n
const wf = JSON.parse(fs.readFileSync("integrations/n8n_lead_capture_workflow.json", "utf8"));
const jsCode = wf.nodes.find((n) => n.id === "node-validate-horizonte").parameters.jsCode;
const clientHash = crypto.createHash("sha256").update("salt:61900001234").digest("hex");

function runN8n(body, salt = "server-secret") {
  const fn = new Function("require", "$json", "$env", jsCode);
  return fn(require, { body }, { PRIVACY_SALT: salt })[0].json;
}

const ok = runN8n({
  nome: "=CMD|' /C calc'!A0",
  whatsapp_mascarado: "(61) *****-1234",
  contato_hash_sha256: clientHash,
  tipologia: "Casa Térrea 3 Suítes",
  faixa_renda: "Acima de R$ 20.000",
  mensagem: "+SUM(A1:A2)",
  consentimento_lgpd: true,
  utm_source: "Meta Ads"
});
assert.strictEqual(ok.valido, true);
assert.ok(ok.nome.startsWith("'="));
assert.ok(ok.mensagem.startsWith("'+"));
assert.strictEqual(ok.utm_source, "meta_ads");
const expectedRehash = crypto
  .createHash("sha256")
  .update(`server-secret:${clientHash}`)
  .digest("hex");
assert.strictEqual(ok.contato_hash_sha256, expectedRehash);

// Rejeita faixa_renda vazia e hash inválido
assert.strictEqual(runN8n({
  nome: "Ana", whatsapp_mascarado: "(61) *****-1234", contato_hash_sha256: clientHash,
  tipologia: "Casa Térrea 3 Suítes", faixa_renda: "", consentimento_lgpd: true
}).valido, false);
assert.strictEqual(runN8n({
  nome: "Ana", whatsapp_mascarado: "(61) *****-1234", contato_hash_sha256: "invalido",
  tipologia: "Casa Térrea 3 Suítes", faixa_renda: "Até R$ 6.000", consentimento_lgpd: true
}).valido, false);

// Executa sanitizarCelula real do Apps Script
const gs = fs.readFileSync("integrations/google_sheets_apps_script.gs", "utf8");
const gsCtx = {};
vm.runInNewContext(gs, gsCtx);
assert.strictEqual(gsCtx.sanitizarCelula("=1+1"), "'=1+1");
assert.strictEqual(gsCtx.sanitizarCelula("<b>-2</b>"), "'-2");
assert.strictEqual(gsCtx.sanitizarCelula("@cmd"), "'@cmd");
console.log("OK");
"""
    res = subprocess.run(
        ["node", "-e", node_code],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    assert res.stdout.strip() == "OK"


def test_paridade_exata_js_vs_python_simulador_e_lgpd() -> None:
    if shutil.which("node") is None:
        pytest.skip("Node.js não disponível")

    py_price = simular_financiamento(420_000, 84_000, 240, 10.5, "PRICE")
    py_sac = simular_financiamento(780_000, 195_000, 180, 9.8, "SAC")
    py_hash = anonimizar_contato_sha256("(61) 90000-2233", "horizonte-demo-local-salt")
    py_mask = mascarar_whatsapp("(61) 90000-2233")
    py_clean = sanitizar_texto("<script>alert(1)</script><b>Ricardo</b>")

    node_code = r"""
const fs = require("fs");
const vm = require("vm");
const sandbox = {
  window: {},
  document: { addEventListener: () => {} },
  TextEncoder, Uint8Array, Uint32Array, DataView, Math, Date, Object, Array, Set, JSON,
  String, Boolean, Error, Number, unescape, encodeURIComponent, console
};
vm.runInNewContext(fs.readFileSync("site/assets/js/simulator.js", "utf8"), sandbox);
vm.runInNewContext(fs.readFileSync("site/assets/js/lead_form.js", "utf8"), sandbox);
const sim = sandbox.window.HorizonteSimulator;
const lf = sandbox.window.HorizonteLeadForm;
Promise.resolve(lf.anonimizarContatoSha256("61900002233", "horizonte-demo-local-salt")).then(h => {
  console.log(JSON.stringify({
    price: sim.simularFinanciamento(420000, 84000, 240, 10.5, "PRICE"),
    sac: sim.simularFinanciamento(780000, 195000, 180, 9.8, "SAC"),
    clean: lf.sanitizarTexto("<script>alert(1)</script><b>Ricardo</b>"),
    mask: lf.mascararWhatsapp("(61) 90000-2233"),
    hash: h
  }));
});
"""
    res = subprocess.run(
        ["node", "-e", node_code],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    out = json.loads(res.stdout.strip())

    assert out["price"] == py_price
    assert out["sac"] == py_sac
    assert out["clean"] == py_clean
    assert out["mask"] == py_mask
    assert out["hash"] == py_hash
