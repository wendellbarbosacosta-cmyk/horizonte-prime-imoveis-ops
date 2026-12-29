"""Contratos de validação, sanitização anti-XSS, UTM e anonimização LGPD (F1)."""

from __future__ import annotations

import hashlib
import html
import re
from dataclasses import asdict, dataclass
from typing import Any

TIPOLOGIAS_VALIDAS: dict[str, float] = {
    "Lote Residencial 360m²": 260_000.0,
    "Apartamento 2 Quartos": 420_000.0,
    "Casa Térrea 3 Suítes": 780_000.0,
}

FAIXAS_RENDA_VALIDAS: tuple[str, ...] = (
    "Até R$ 6.000",
    "R$ 6.001 a R$ 12.000",
    "R$ 12.001 a R$ 20.000",
    "Acima de R$ 20.000",
)

EVENTOS_VALIDOS: tuple[str, ...] = (
    "page_view",
    "section_view",
    "simulation_run",
    "cta_whatsapp_click",
    "form_start",
    "lead_submit_success",
    "lead_submit_error",
)

_SCRIPT_STYLE_RE = re.compile(
    r"<(script|style)\b[^>]*>.*?</\1>",
    flags=re.IGNORECASE | re.DOTALL,
)
_TAG_RE = re.compile(r"<[^>]+>")
_CTRL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_UTM_TOKEN_RE = re.compile(r"[^a-z0-9_-]+")
_NON_DIGITS_RE = re.compile(r"\D+")


def sanitizar_texto(valor: str, max_len: int = 500) -> str:
    """Remove scripts, tags HTML e caracteres de controle para mitigar XSS."""
    if not isinstance(valor, str):
        raise ValueError("Texto inválido: esperado string.")
    limpo = html.unescape(valor)
    limpo = _SCRIPT_STYLE_RE.sub(" ", limpo)
    limpo = _TAG_RE.sub(" ", limpo)
    limpo = _CTRL_RE.sub("", limpo)
    limpo = " ".join(limpo.split())
    return limpo[:max_len]


def _extrair_digitos_telefone(telefone: str) -> str:
    if not isinstance(telefone, str):
        raise ValueError("Telefone inválido: esperado string.")
    digitos = _NON_DIGITS_RE.sub("", telefone)
    if len(digitos) in (12, 13) and digitos.startswith("55"):
        digitos = digitos[2:]
    if len(digitos) not in (10, 11):
        raise ValueError("Telefone BR inválido: informe DDD + número (10 ou 11 dígitos).")
    return digitos


def mascarar_whatsapp(telefone: str) -> str:
    """Retorna versão mascarada do WhatsApp BR sem expor o número completo."""
    digitos = _extrair_digitos_telefone(telefone)
    ddd = digitos[:2]
    sufixo = digitos[-4:]
    meio_mask = "*****" if len(digitos) == 11 else "****"
    return f"({ddd}) {meio_mask}-{sufixo}"


def anonimizar_contato_sha256(telefone: str, salt: str) -> str:
    """Gera hash SHA-256 irreversível com salt para analytics/BI."""
    if not isinstance(salt, str) or not salt.strip():
        raise ValueError("PRIVACY_SALT obrigatório para anonimização SHA-256.")
    digitos = _extrair_digitos_telefone(telefone)
    return hashlib.sha256(f"{salt.strip()}:{digitos}".encode("utf-8")).hexdigest()


def _limpar_utm_valor(valor: str | None, default: str) -> str:
    if not isinstance(valor, str) or not valor.strip():
        return default
    limpo = _UTM_TOKEN_RE.sub("_", valor.strip().lower()).strip("_")
    return (limpo or default)[:64]


def normalizar_utm(utm: dict[str, str] | None) -> dict[str, str]:
    """Normaliza parâmetros UTM aplicando defaults seguros."""
    origem = utm if isinstance(utm, dict) else {}
    return {
        "utm_source": _limpar_utm_valor(origem.get("utm_source"), "direto"),
        "utm_medium": _limpar_utm_valor(origem.get("utm_medium"), "organico"),
        "utm_campaign": _limpar_utm_valor(origem.get("utm_campaign"), "lancamento_horizonte"),
    }


@dataclass(frozen=True)
class LeadImobiliarioAnonimizado:
    """Lead pré-qualificado anonimizado para BI e Painel de VGV."""

    nome: str
    whatsapp_mascarado: str
    contato_hash_sha256: str
    tipologia: str
    vgv_potencial: float
    faixa_renda: str
    mensagem: str
    consentimento_lgpd: bool
    utm_source: str
    utm_medium: str
    utm_campaign: str


def validar_lead_imobiliario(payload: dict[str, Any], salt: str) -> dict[str, Any]:
    """Valida entrada de pré-qualificação imobiliária e retorna registro anonimizado."""
    if not isinstance(payload, dict):
        raise ValueError("Payload do lead deve ser um dicionário.")

    if payload.get("consentimento_lgpd") is not True:
        raise ValueError("Consentimento LGPD explícito é obrigatório.")

    nome = sanitizar_texto(payload.get("nome", ""), max_len=100)
    if len(nome) < 2:
        raise ValueError("Nome inválido: informe ao menos 2 caracteres úteis.")

    tipologia = payload.get("tipologia", "")
    if tipologia not in TIPOLOGIAS_VALIDAS:
        raise ValueError(f"Tipologia inválida: {tipologia!r}.")

    faixa_renda = payload.get("faixa_renda", "")
    if faixa_renda not in FAIXAS_RENDA_VALIDAS:
        raise ValueError(f"Faixa de renda inválida: {faixa_renda!r}.")

    telefone = payload.get("whatsapp", "")
    mascarado = mascarar_whatsapp(telefone)
    contato_hash = anonimizar_contato_sha256(telefone, salt=salt)
    mensagem_raw = payload.get("mensagem", "")
    mensagem = sanitizar_texto(mensagem_raw, max_len=500) if mensagem_raw else ""
    utm_norm = normalizar_utm(payload.get("utm"))

    lead = LeadImobiliarioAnonimizado(
        nome=nome,
        whatsapp_mascarado=mascarado,
        contato_hash_sha256=contato_hash,
        tipologia=tipologia,
        vgv_potencial=TIPOLOGIAS_VALIDAS[tipologia],
        faixa_renda=faixa_renda,
        mensagem=mensagem,
        consentimento_lgpd=True,
        utm_source=utm_norm["utm_source"],
        utm_medium=utm_norm["utm_medium"],
        utm_campaign=utm_norm["utm_campaign"],
    )
    return asdict(lead)


def validar_tracking_event(evento: dict[str, Any]) -> dict[str, Any]:
    """Valida e normaliza um evento de telemetria imobiliária."""
    if not isinstance(evento, dict):
        raise ValueError("Evento deve ser um dicionário.")

    event_name = evento.get("event_name", "")
    if event_name not in EVENTOS_VALIDOS:
        raise ValueError(f"event_name inválido: {event_name!r}.")

    page_path = sanitizar_texto(evento.get("page_path", "/"), max_len=120) or "/"
    if not page_path.startswith("/"):
        raise ValueError("page_path deve iniciar com '/'.")

    section = sanitizar_texto(evento.get("section", "global"), max_len=40) or "global"
    utm_norm = normalizar_utm(
        {
            "utm_source": evento.get("utm_source", ""),
            "utm_medium": evento.get("utm_medium", ""),
            "utm_campaign": evento.get("utm_campaign", ""),
        }
    )

    metadata_raw = evento.get("metadata")
    metadata: dict[str, str] = {}
    if isinstance(metadata_raw, dict):
        for chave, valor in metadata_raw.items():
            chave_limpa = sanitizar_texto(str(chave), max_len=40)
            if chave_limpa:
                metadata[chave_limpa] = sanitizar_texto(str(valor), max_len=120)

    return {
        "event_name": event_name,
        "page_path": page_path,
        "section": section,
        "utm_source": utm_norm["utm_source"],
        "utm_medium": utm_norm["utm_medium"],
        "utm_campaign": utm_norm["utm_campaign"],
        "metadata": metadata,
    }
