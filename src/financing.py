"""Motor determinístico de simulação imobiliária (Tabela Price e SAC)."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

SISTEMAS_VALIDOS: tuple[str, ...] = ("PRICE", "SAC")
VALOR_MIN_IMOVEL = 50_000.0
VALOR_MAX_IMOVEL = 10_000_000.0
ENTRADA_MIN_PCT = 0.20
PRAZO_MIN_MESES = 12
PRAZO_MAX_MESES = 360
TAXA_MIN_ANUAL_PCT = 6.0
TAXA_MAX_ANUAL_PCT = 18.0


@dataclass(frozen=True)
class ResultadoSimulacao:
    """Resumo estruturado da simulação de financiamento."""

    sistema: str
    valor_imovel: float
    entrada: float
    entrada_pct: float
    valor_financiado: float
    prazo_meses: int
    taxa_anual_pct: float
    taxa_mensal_pct: float
    primeira_parcela: float
    ultima_parcela: float
    total_juros: float
    total_pago: float


def taxa_anual_para_mensal(taxa_anual_pct: float) -> float:
    """Converte taxa efetiva anual (%) em taxa mensal decimal equivalente."""
    return (1.0 + taxa_anual_pct / 100.0) ** (1.0 / 12.0) - 1.0


def simular_financiamento(
    valor_imovel: float,
    entrada: float,
    prazo_meses: int,
    taxa_anual_pct: float,
    sistema: str = "PRICE",
) -> dict[str, Any]:
    """Calcula financiamento imobiliário em Tabela Price ou SAC com validações estritas."""
    if isinstance(valor_imovel, bool) or not isinstance(valor_imovel, (int, float)):
        raise ValueError("valor_imovel inválido.")
    if isinstance(entrada, bool) or not isinstance(entrada, (int, float)):
        raise ValueError("entrada inválida.")
    if isinstance(prazo_meses, bool) or not isinstance(prazo_meses, int):
        raise ValueError("prazo_meses deve ser um inteiro.")
    if isinstance(taxa_anual_pct, bool) or not isinstance(taxa_anual_pct, (int, float)):
        raise ValueError("taxa_anual_pct inválida.")

    sis = sistema.strip().upper() if isinstance(sistema, str) else ""
    if sis not in SISTEMAS_VALIDOS:
        raise ValueError(f"Sistema inválido: {sistema!r}. Use 'PRICE' ou 'SAC'.")

    v_imovel = float(valor_imovel)
    v_entrada = float(entrada)
    t_anual = float(taxa_anual_pct)

    if not (VALOR_MIN_IMOVEL <= v_imovel <= VALOR_MAX_IMOVEL):
        raise ValueError("valor_imovel fora da faixa permitida (R$ 50 mil a R$ 10 milhões).")

    entrada_minima = v_imovel * ENTRADA_MIN_PCT
    if v_entrada < entrada_minima - 1e-6:
        raise ValueError("Entrada mínima obrigatória é de 20% do valor do imóvel.")
    if v_entrada >= v_imovel:
        raise ValueError("A entrada deve ser menor que o valor do imóvel.")

    if not (PRAZO_MIN_MESES <= prazo_meses <= PRAZO_MAX_MESES):
        raise ValueError("prazo_meses deve estar entre 12 e 360 meses.")

    if not (TAXA_MIN_ANUAL_PCT <= t_anual <= TAXA_MAX_ANUAL_PCT):
        raise ValueError("taxa_anual_pct deve estar entre 6,0% e 18,0% ao ano.")

    pv = v_imovel - v_entrada
    i_m = taxa_anual_para_mensal(t_anual)

    if sis == "PRICE":
        fator = (1.0 + i_m) ** prazo_meses
        parcela = pv * (i_m * fator) / (fator - 1.0)
        primeira_parcela = parcela
        ultima_parcela = parcela
        total_parcelas = parcela * prazo_meses
        total_juros = total_parcelas - pv
    else:
        amortizacao = pv / prazo_meses
        primeira_parcela = amortizacao + pv * i_m
        ultima_parcela = amortizacao + amortizacao * i_m
        total_juros = i_m * pv * (prazo_meses + 1) / 2.0
        total_parcelas = pv + total_juros

    total_pago = total_parcelas + v_entrada

    resultado = ResultadoSimulacao(
        sistema=sis,
        valor_imovel=round(v_imovel, 2),
        entrada=round(v_entrada, 2),
        entrada_pct=round((v_entrada / v_imovel) * 100.0, 1),
        valor_financiado=round(pv, 2),
        prazo_meses=prazo_meses,
        taxa_anual_pct=round(t_anual, 2),
        taxa_mensal_pct=round(i_m * 100.0, 4),
        primeira_parcela=round(primeira_parcela, 2),
        ultima_parcela=round(ultima_parcela, 2),
        total_juros=round(total_juros, 2),
        total_pago=round(total_pago, 2),
    )
    return asdict(resultado)
