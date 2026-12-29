"""Gerador determinístico de dados sintéticos (30 dias) — Horizonte Prime Imóveis."""

from __future__ import annotations

import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from src.contracts import FAIXAS_RENDA_VALIDAS, TIPOLOGIAS_VALIDAS, validar_lead_imobiliario

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SALT = "horizonte-demo-local-salt"

CANAIS_BASE: tuple[dict[str, Any], ...] = (
    {
        "utm_source": "meta_ads",
        "utm_medium": "cpc",
        "utm_campaign": "lancamento_horizonte",
        "visitas": 680,
        "simulacoes": 184,
        "leads": 36,
    },
    {
        "utm_source": "google_ads",
        "utm_medium": "cpc",
        "utm_campaign": "imoveis_alto_padrao",
        "visitas": 480,
        "simulacoes": 126,
        "leads": 26,
    },
    {
        "utm_source": "organico",
        "utm_medium": "busca",
        "utm_campaign": "seo_regional",
        "visitas": 310,
        "simulacoes": 68,
        "leads": 14,
    },
    {
        "utm_source": "direto",
        "utm_medium": "direto",
        "utm_campaign": "institucional",
        "visitas": 170,
        "simulacoes": 34,
        "leads": 8,
    },
)

NOMES_SINTETICOS: tuple[str, ...] = (
    "André Almeida Demo",
    "Bianca Soares Demo",
    "Caio Ribeiro Demo",
    "Débora Mendes Demo",
    "Eduardo Nunes Demo",
    "Fernanda Castro Demo",
    "Gustavo Teixeira Demo",
    "Helena Martins Demo",
    "Igor Freitas Demo",
    "Juliana Barbosa Demo",
    "Leonardo Gomes Demo",
    "Marina Duarte Demo",
)


def gerar_base_sintetica(seed: int = 42, salt: str = DEFAULT_SALT) -> dict[str, Any]:
    """Gera base sintética determinística (1.640 visitas, 412 simulações, 84 leads, R$ 37,68M)."""
    rng = random.Random(seed)
    base_dt = datetime(2026, 12, 28, 19, 0, tzinfo=timezone.utc)

    pool_tipologias: list[str] = (
        ["Apartamento 2 Quartos"] * 34
        + ["Lote Residencial 360m²"] * 30
        + ["Casa Térrea 3 Suítes"] * 20
    )
    rng.shuffle(pool_tipologias)

    leads: list[dict[str, Any]] = []
    idx = 0
    for canal in CANAIS_BASE:
        for _ in range(int(canal["leads"])):
            idx += 1
            tipologia = pool_tipologias[idx - 1]
            nome = NOMES_SINTETICOS[(idx - 1) % len(NOMES_SINTETICOS)]
            telefone_ficticio = f"(61) 90000-{2000 + idx:04d}"
            faixa = FAIXAS_RENDA_VALIDAS[(idx - 1) % len(FAIXAS_RENDA_VALIDAS)]
            dias_atras = rng.randint(0, 29)
            minutos_atras = rng.randint(0, 720)
            ts = (base_dt - timedelta(days=dias_atras, minutes=minutos_atras)).isoformat()

            validado = validar_lead_imobiliario(
                {
                    "nome": nome,
                    "whatsapp": telefone_ficticio,
                    "tipologia": tipologia,
                    "faixa_renda": faixa,
                    "mensagem": "Interesse em simulação e visita guiada.",
                    "consentimento_lgpd": True,
                    "utm": {
                        "utm_source": canal["utm_source"],
                        "utm_medium": canal["utm_medium"],
                        "utm_campaign": canal["utm_campaign"],
                    },
                },
                salt=salt,
            )

            leads.append(
                {
                    "lead_id": f"HOR-SYN-{idx:04d}",
                    "timestamp_iso": ts,
                    "modo_envio": "sintetico",
                    **validado,
                }
            )

    leads.sort(key=lambda item: item["timestamp_iso"], reverse=True)

    total_visitas = sum(int(c["visitas"]) for c in CANAIS_BASE)
    total_simulacoes = sum(int(c["simulacoes"]) for c in CANAIS_BASE)
    total_leads = len(leads)
    vgv_total = sum(float(lead["vgv_potencial"]) for lead in leads)
    taxa_conversao = round((total_leads / total_visitas) * 100, 1) if total_visitas else 0.0

    por_tipologia = {
        tip: {
            "leads": sum(1 for lead in leads if lead["tipologia"] == tip),
            "vgv": sum(
                float(lead["vgv_potencial"]) for lead in leads if lead["tipologia"] == tip
            ),
        }
        for tip in TIPOLOGIAS_VALIDAS
    }

    canais = []
    for c in CANAIS_BASE:
        src = c["utm_source"]
        leads_canal = [lead for lead in leads if lead["utm_source"] == src]
        canais.append(
            {
                "utm_source": src,
                "utm_medium": c["utm_medium"],
                "utm_campaign": c["utm_campaign"],
                "visitas": int(c["visitas"]),
                "simulacoes": int(c["simulacoes"]),
                "leads": int(c["leads"]),
                "vgv_potencial": sum(float(lead["vgv_potencial"]) for lead in leads_canal),
                "taxa_conversao_pct": round((int(c["leads"]) / int(c["visitas"])) * 100, 1),
                "por_tipologia": {
                    tip: {
                        "leads": sum(1 for lead in leads_canal if lead["tipologia"] == tip),
                        "vgv": sum(
                            float(lead["vgv_potencial"])
                            for lead in leads_canal
                            if lead["tipologia"] == tip
                        ),
                    }
                    for tip in TIPOLOGIAS_VALIDAS
                },
            }
        )

    return {
        "marca": "Horizonte Prime Imóveis",
        "periodo_dias": 30,
        "seed": seed,
        "aviso_dados": "Dados 100% sintéticos de demonstração — zero telefones brutos.",
        "kpis": {
            "visitas": total_visitas,
            "simulacoes": total_simulacoes,
            "leads_lgpd": total_leads,
            "taxa_conversao_pct": taxa_conversao,
            "vgv_potencial": vgv_total,
            "telefones_brutos_expostos": 0,
        },
        "canais": canais,
        "por_tipologia": por_tipologia,
        "leads_recentes": leads[:24],
    }


def salvar_saidas(dados: dict[str, Any]) -> tuple[Path, Path]:
    """Salva o bundle JS e o JSON de resumo em outputs/."""
    js_path = ROOT / "site" / "assets" / "js" / "synthetic_data.js"
    json_path = ROOT / "outputs" / "horizonte_conversao_resumo.json"
    js_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.parent.mkdir(parents=True, exist_ok=True)

    payload = json.dumps(dados, ensure_ascii=False, indent=2)
    js_path.write_text(
        "/* Base sintética reprodutível (seed="
        + str(dados["seed"])
        + ") — gerada por src/synthetic_analytics.py */\n"
        "window.HORIZONTE_SYNTHETIC_DATA = Object.freeze("
        + payload
        + ");\n",
        encoding="utf-8",
    )
    json_path.write_text(payload + "\n", encoding="utf-8")
    return js_path, json_path


def main() -> None:
    dados = gerar_base_sintetica(seed=42)
    js_path, json_path = salvar_saidas(dados)
    kpis = dados["kpis"]
    print(f"JS={js_path.relative_to(ROOT)}")
    print(f"JSON={json_path.relative_to(ROOT)}")
    print(
        f"KPIS visitas={kpis['visitas']} simulacoes={kpis['simulacoes']} "
        f"leads={kpis['leads_lgpd']} conv={kpis['taxa_conversao_pct']}% "
        f"vgv={kpis['vgv_potencial']}"
    )


if __name__ == "__main__":
    main()
