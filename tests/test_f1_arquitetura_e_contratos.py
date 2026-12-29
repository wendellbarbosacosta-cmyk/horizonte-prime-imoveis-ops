"""Testes da Fase 1: grafos, .env.example, motor Price/SAC, contratos LGPD e higiene."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.contracts import (
    EVENTOS_VALIDOS,
    FAIXAS_RENDA_VALIDAS,
    TIPOLOGIAS_VALIDAS,
    anonimizar_contato_sha256,
    validar_lead_imobiliario,
    validar_tracking_event,
)
from src.financing import simular_financiamento

ROOT = Path(__file__).resolve().parent.parent
TEST_SALT = "salt-horizonte-teste"


def test_documentacao_f1_grafos_e_contratos() -> None:
    arq_grafo = ROOT / "docs" / "F1_ARQUITETURA_E_GRAFO.md"
    arq_contratos = ROOT / "docs" / "F1_CONTRATOS_DADOS_E_SEGURANCA.md"

    txt_grafo = arq_grafo.read_text(encoding="utf-8")
    assert txt_grafo.count("```mermaid") >= 2
    assert "Horizonte Prime Imóveis" in txt_grafo
    for tip in TIPOLOGIAS_VALIDAS:
        assert tip in txt_grafo

    txt_con = arq_contratos.read_text(encoding="utf-8")
    assert "SimulacaoFinanciamento" in txt_con
    assert "LeadImobiliarioPayload" in txt_con
    assert "TrackingEvent" in txt_con
    for ev in EVENTOS_VALIDOS:
        assert ev in txt_con


def test_paridade_env_example_com_docs() -> None:
    env_txt = (ROOT / ".env.example").read_text(encoding="utf-8")
    doc_txt = (ROOT / "docs" / "F1_ARQUITETURA_E_GRAFO.md").read_text(encoding="utf-8")
    chaves = [
        linha.split("=", 1)[0].strip()
        for linha in env_txt.splitlines()
        if linha.strip() and not linha.strip().startswith("#")
    ]
    assert len(chaves) == 8
    for chave in chaves:
        assert chave in doc_txt


def test_simulador_price_e_sac_consistencia() -> None:
    price = simular_financiamento(
        valor_imovel=420_000,
        entrada=84_000,
        prazo_meses=240,
        taxa_anual_pct=10.5,
        sistema="PRICE",
    )
    sac = simular_financiamento(
        valor_imovel=420_000,
        entrada=84_000,
        prazo_meses=240,
        taxa_anual_pct=10.5,
        sistema="SAC",
    )

    assert price["valor_financiado"] == 336_000.0
    assert price["primeira_parcela"] == price["ultima_parcela"]
    assert sac["primeira_parcela"] > sac["ultima_parcela"]
    assert sac["total_juros"] < price["total_juros"]
    assert sac["total_pago"] < price["total_pago"]


def test_simulador_rejeita_entradas_invalidas() -> None:
    with pytest.raises(ValueError, match="20%"):
        simular_financiamento(400_000, 50_000, 240, 10.0, "PRICE")
    with pytest.raises(ValueError, match="prazo_meses"):
        simular_financiamento(400_000, 100_000, 6, 10.0, "SAC")
    with pytest.raises(ValueError, match="Sistema"):
        simular_financiamento(400_000, 100_000, 120, 10.0, "INVALIDO")


def test_validar_lead_imobiliario_valido_e_xss() -> None:
    bruto = "(61) 98765-4321"
    res = validar_lead_imobiliario(
        {
            "nome": "<script>alert(1)</script><b>Marina Prado</b>",
            "whatsapp": bruto,
            "tipologia": "Casa Térrea 3 Suítes",
            "faixa_renda": FAIXAS_RENDA_VALIDAS[2],
            "mensagem": "Interesse em visita no sábado.",
            "consentimento_lgpd": True,
            "utm": {"utm_source": "Meta Ads", "utm_medium": "Feed", "utm_campaign": "Casa 2027"},
        },
        salt=TEST_SALT,
    )
    assert res["nome"] == "Marina Prado"
    assert res["vgv_potencial"] == 780_000.0
    assert res["whatsapp_mascarado"] == "(61) *****-4321"
    assert res["contato_hash_sha256"] == anonimizar_contato_sha256(bruto, TEST_SALT)
    assert res["utm_source"] == "meta_ads"
    assert "987654321" not in str(res)
    assert "98765-4321" not in str(res)


def test_validar_lead_imobiliario_rejeicoes() -> None:
    base = {
        "nome": "Carlos Demo",
        "whatsapp": "(61) 90000-0010",
        "tipologia": "Apartamento 2 Quartos",
        "faixa_renda": FAIXAS_RENDA_VALIDAS[1],
        "consentimento_lgpd": True,
    }
    with pytest.raises(ValueError, match="LGPD"):
        validar_lead_imobiliario({**base, "consentimento_lgpd": False}, salt=TEST_SALT)
    with pytest.raises(ValueError, match="Tipologia"):
        validar_lead_imobiliario({**base, "tipologia": "Cobertura"}, salt=TEST_SALT)
    with pytest.raises(ValueError, match="Telefone"):
        validar_lead_imobiliario({**base, "whatsapp": "123"}, salt=TEST_SALT)


def test_validar_tracking_event() -> None:
    ev = validar_tracking_event(
        {
            "event_name": "simulation_run",
            "page_path": "/",
            "section": "simulador",
            "metadata": {"sistema": "SAC"},
        }
    )
    assert ev["event_name"] == "simulation_run"
    assert ev["utm_source"] == "direto"

    with pytest.raises(ValueError, match="event_name"):
        validar_tracking_event({"event_name": "evento_invalido"})


def test_higiene_privacidade_no_repositorio() -> None:
    import re

    termos = (
        "996" + "88",
        "Bach" + "arelado",
        "PR" + "AF",
        "sk" + "-",
        "ghp" + "_",
        "AK" + "IA",
        "AI" + "za",
    )
    padrao_cpf = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")
    padrao_email = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
    extensoes = {
        ".md",
        ".py",
        ".yml",
        ".yaml",
        ".toml",
        ".example",
        ".html",
        ".js",
        ".css",
        ".json",
        ".gs",
    }
    ignorar = {".git", ".pytest_cache", ".ruff_cache", "__pycache__", ".venv"}

    for caminho in ROOT.rglob("*"):
        if not caminho.is_file() or any(p in ignorar for p in caminho.parts):
            continue
        if caminho.suffix not in extensoes and caminho.name not in {".env.example", ".gitignore"}:
            continue
        txt = caminho.read_text(encoding="utf-8", errors="ignore")
        rel = caminho.relative_to(ROOT)
        for termo in termos:
            assert termo not in txt, f"Termo proibido em {rel}"
        assert not padrao_cpf.search(txt), f"Possível CPF em {rel}"
        assert not padrao_email.search(txt), f"Possível email em {rel}"
