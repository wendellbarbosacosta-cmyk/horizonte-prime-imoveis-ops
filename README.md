# Horizonte Prime Imóveis — Landing Page Imobiliária, Simulador Price/SAC & Painel de VGV

> Projeto autoral de portfólio **100% com dados sintéticos** para a imobiliária/incorporadora fictícia **Horizonte Prime Imóveis** (Nicho #2 da trilha de Sites/Landing Pages Comerciais com IA, Dados e Automação).

## Objetivo

Demonstrar uma **Landing Page imobiliária orientada a conversão e qualificação de leads**, indo além de uma página institucional comum:

1. **Vitrine arquitetônica premium** (mobile-first, paleta azul-marinho `#0F2942`, champagne `#B48A4E` e marfim `#F8F6F1`) com 3 tipologias fictícias: *Lote Residencial 360m²*, *Apartamento 2 Quartos* e *Casa Térrea 3 Suítes*.
2. **Simulador interativo de financiamento (Tabela Price e SAC):** calcula na hora entrada mínima (20%), valor financiado, parcela inicial/final e total pago — enviando o resumo pronto para o WhatsApp.
3. **Captação qualificada LGPD + Painel de VGV Potencial:** captura UTMs (`Meta Ads`, `Google Ads`, `Orgânico`, `Direto`), valida consentimento explícito LGPD, anonimiza contatos com máscara + SHA-256, disponibiliza templates exportáveis (**Google Sheets** e **n8n**) e exibe leads/VGV no painel de conversão.

## Roadmap em Fases (F1–F5)

- **F1 (Concluída nesta etapa):** Arquitetura em grafos (Mermaid em texto), Design System arquitetônico, contratos JSON/LGPD/segurança, motor matemático **Price & SAC** (`src/financing.py`), validadores (`src/contracts.py`), testes e CI.
- **F2:** Landing Page completa (`375 px` / `1440 px`) + foto editorial arquitetônica + design editável no Canva + SEO/CSP.
- **F3:** Simulador interativo (`simulator.js`), tracker UTM/eventos (`tracker.js`), formulário de pré-qualificação (`lead_form.js`) e templates Sheets/n8n sem credenciais.
- **F4:** Gerador sintético de leads e VGV, Painel de Conversão (`painel_conversao.html`) e capa `1280×769`.
- **F5:** Testes E2E ponta a ponta, auditoria independente, deploy no GitHub Pages e publicação nos canais de freela.

## Documentação da F1

- [Arquitetura e Engenharia de Grafos](docs/F1_ARQUITETURA_E_GRAFO.md)
- [Contratos de Dados, Financiamento, Segurança e LGPD](docs/F1_CONTRATOS_DADOS_E_SEGURANCA.md)

## Como executar lint e testes

```bash
ruff check src tests
python -m pytest -v
```

## Privacidade & Uso de Dados

- Nenhum dado pessoal real ou empreendimento real é utilizado neste repositório.
- O número de WhatsApp padrão (`5561900000000`) é exclusivamente fictício.
- Segredos e webhooks reais ficam fora do Git via `.env` (consulte `.env.example`).

---

**Autor:** Wendell Barbosa Costa · Tecnólogo em Ciência de Dados e Inteligência Artificial (Instituto Infnet)
