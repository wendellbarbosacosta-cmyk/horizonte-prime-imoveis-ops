"""Testes da Fase 2: HTML semântico, SEO, CSP, simulador, LGPD, JS seguro e imagem hero."""

from __future__ import annotations

import json
import re
import struct
from html.parser import HTMLParser
from pathlib import Path

from src.contracts import FAIXAS_RENDA_VALIDAS, TIPOLOGIAS_VALIDAS

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "site"
INDEX_HTML = SITE_DIR / "index.html"
CSS_FILE = SITE_DIR / "assets" / "css" / "styles.css"
CONFIG_JS = SITE_DIR / "assets" / "js" / "config.js"
UI_JS = SITE_DIR / "assets" / "js" / "ui.js"
HERO_IMG = SITE_DIR / "assets" / "img" / "hero-horizonte-prime.png"


class _PageInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tags: list[str] = []
        self.ids: set[str] = set()
        self.labels_for: set[str] = set()
        self.inputs: list[dict[str, str]] = []
        self.options: list[str] = []
        self.blank_links: list[dict[str, str]] = []
        self.metas: list[dict[str, str]] = []
        self._in_jsonld = False
        self.jsonld_blocks: list[str] = []
        self._current_jsonld: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.tags.append(tag)
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        if attr_map.get("id"):
            self.ids.add(attr_map["id"])
        if tag == "label" and attr_map.get("for"):
            self.labels_for.add(attr_map["for"])
        if tag in {"input", "select", "textarea"}:
            self.inputs.append(attr_map)
        if tag == "option" and attr_map.get("value"):
            self.options.append(attr_map["value"])
        if tag == "a" and attr_map.get("target") == "_blank":
            self.blank_links.append(attr_map)
        if tag == "meta":
            self.metas.append(attr_map)
        if tag == "script" and attr_map.get("type") == "application/ld+json":
            self._in_jsonld = True
            self._current_jsonld = []

    def handle_data(self, data: str) -> None:
        if self._in_jsonld:
            self._current_jsonld.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self._in_jsonld:
            self.jsonld_blocks.append("".join(self._current_jsonld))
            self._in_jsonld = False
            self._current_jsonld = []


def _parse_index() -> _PageInspector:
    insp = _PageInspector()
    insp.feed(INDEX_HTML.read_text(encoding="utf-8"))
    return insp


def test_arquivos_f2_existem() -> None:
    for arq in (INDEX_HTML, CSS_FILE, CONFIG_JS, UI_JS, HERO_IMG):
        assert arq.exists(), f"Arquivo ausente: {arq.relative_to(ROOT)}"


def test_estrutura_semantica_e_secoes_f1() -> None:
    insp = _parse_index()
    for tag in ("header", "main", "footer", "nav", "form"):
        assert tag in insp.tags
    for secao in ("tipologias", "simulador", "diferenciais", "faq", "atendimento"):
        assert secao in insp.ids


def test_seo_csp_e_jsonld() -> None:
    insp = _parse_index()
    meta_names = {m.get("name", "").lower() for m in insp.metas}
    meta_props = {m.get("property", "").lower() for m in insp.metas}
    meta_equiv = {m.get("http-equiv", "").lower(): m.get("content", "") for m in insp.metas}

    assert "description" in meta_names
    assert "og:title" in meta_props
    assert "og:description" in meta_props
    csp = meta_equiv.get("content-security-policy", "")
    assert "default-src 'self'" in csp
    assert "style-src 'self'" in csp
    assert "script-src 'self'" in csp

    schema = json.loads(insp.jsonld_blocks[0])
    assert schema["@type"] == "RealEstateAgent"
    assert schema["name"] == "Horizonte Prime Imóveis"


def test_inputs_labels_tipologias_renda_e_lgpd() -> None:
    insp = _parse_index()
    for tip in TIPOLOGIAS_VALIDAS:
        assert tip in insp.options, f"Tipologia ausente: {tip}"
    for faixa in FAIXAS_RENDA_VALIDAS:
        assert faixa in insp.options, f"Faixa de renda ausente: {faixa}"

    lgpd = [i for i in insp.inputs if i.get("name") == "consentimento_lgpd"]
    assert len(lgpd) == 1 and lgpd[0].get("type") == "checkbox" and "required" in lgpd[0]

    for campo in insp.inputs:
        cid = campo.get("id", "")
        assert cid and cid in insp.labels_for, f"Campo sem label: {campo}"


def test_links_externos_seguros() -> None:
    insp = _parse_index()
    assert len(insp.blank_links) >= 1
    for link in insp.blank_links:
        rel = set(link.get("rel", "").lower().split())
        assert "noopener" in rel and "noreferrer" in rel


def test_js_sem_innerhtml_ou_eval() -> None:
    padroes = (
        re.compile(r"\.inner" + r"HTML\b"),
        re.compile(r"\bouter" + r"HTML\b"),
        re.compile(r"\bev" + r"al\s*\("),
    )
    for js_file in (SITE_DIR / "assets" / "js").glob("*.js"):
        conteudo = js_file.read_text(encoding="utf-8")
        for p in padroes:
            assert not p.search(conteudo), f"Padrão inseguro em {js_file.name}"


def test_hero_png_valida_e_alta_resolucao() -> None:
    data = HERO_IMG.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    largura, altura = struct.unpack(">II", data[16:24])
    assert largura >= 800 and altura >= 500


def test_css_design_system_arquitetonico() -> None:
    css = CSS_FILE.read_text(encoding="utf-8").lower()
    for token in ("#0f2942", "#b48a4e", "#f8f6f1", "#ffffff", "#111827"):
        assert token in css
    assert "@media (min-width: 768px)" in css
    assert "@media (min-width: 1024px)" in css
