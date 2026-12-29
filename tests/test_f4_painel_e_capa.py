"""Testes da Fase 4: base sintética VGV, painel de conversão (CSP/zero .style) e capa 1280x769."""

from __future__ import annotations

import json
import re
import struct
from pathlib import Path

from src.synthetic_analytics import gerar_base_sintetica

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "site"
PANEL_HTML = SITE_DIR / "painel_conversao.html"
SYNTH_JS = SITE_DIR / "assets" / "js" / "synthetic_data.js"
DASH_JS = SITE_DIR / "assets" / "js" / "dashboard.js"
RESUMO_JSON = ROOT / "outputs" / "horizonte_conversao_resumo.json"
COVER_PNG = ROOT / "outputs" / "capa_horizonte_prime_1280x769.png"


def test_gerador_sintetico_deterministico_vgv_e_soma_por_canal() -> None:
    d1 = gerar_base_sintetica(seed=42)
    d2 = gerar_base_sintetica(seed=42)
    assert d1 == d2

    kpis = d1["kpis"]
    assert kpis["visitas"] == 1640
    assert kpis["simulacoes"] == 412
    assert kpis["leads_lgpd"] == 84
    assert kpis["vgv_potencial"] == 37_680_000.0
    assert kpis["telefones_brutos_expostos"] == 0

    for c in d1["canais"]:
        assert sum(v["leads"] for v in c["por_tipologia"].values()) == c["leads"]
        assert sum(v["vgv"] for v in c["por_tipologia"].values()) == c["vgv_potencial"]

    for lead in d1["leads_recentes"]:
        assert lead["consentimento_lgpd"] is True
        assert len(lead["contato_hash_sha256"]) == 64
        assert "*****" in lead["whatsapp_mascarado"]
        assert "90000-" not in str(lead)


def test_arquivos_f4_e_resumo_json() -> None:
    for arq in (PANEL_HTML, SYNTH_JS, DASH_JS, RESUMO_JSON, COVER_PNG):
        assert arq.exists()
    dados = json.loads(RESUMO_JSON.read_text(encoding="utf-8"))
    assert dados["kpis"]["vgv_potencial"] == 37_680_000.0


def test_painel_html_csp_e_scripts() -> None:
    html = PANEL_HTML.read_text(encoding="utf-8")
    assert "default-src 'self'" in html
    assert "style-src 'self'" in html
    assert "script-src 'self'" in html
    assert "<header" in html and "<main" in html and "<footer" in html
    assert 'href="index.html"' in html
    assert "style=" not in html.lower()

    scripts = re.findall(r'<script\s+src="([^"]+)"\s*></script>', html)
    assert scripts == [
        "assets/js/config.js",
        "assets/js/synthetic_data.js",
        "assets/js/dashboard.js",
    ]


def test_dashboard_js_seguro_sem_style_inline() -> None:
    src = DASH_JS.read_text(encoding="utf-8")
    assert "createElement" in src
    assert "textContent" in src
    assert "progress" in src
    assert ".style." not in src
    assert "por_tipologia" in src


def test_capa_png_exata_1280x769() -> None:
    raw = COVER_PNG.read_bytes()
    assert raw[:8] == b"\x89PNG\r\n\x1a\n"
    largura, altura = struct.unpack(">II", raw[16:24])
    assert (largura, altura) == (1280, 769)
    assert len(raw) > 30_000
