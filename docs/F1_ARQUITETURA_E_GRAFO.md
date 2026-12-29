# F1 — Arquitetura, Engenharia de Grafos & Design System

Projeto: **`horizonte-prime-imoveis-ops`** (*Imobiliária fictícia **Horizonte Prime Imóveis** — Nicho #2*)

A arquitetura foi especificada em **grafos textuais (Mermaid)** e contratos determinísticos antes da implementação visual, mantendo o mesmo padrão de engenharia que evita ambiguidade e código genérico.

---

## 1. Grafo de Jornada, Simulação, Captação & VGV

```mermaid
flowchart LR
    V["Visitante (Meta Ads / Google Ads / Organico / Direto)"] --> LP["Landing Page Imobiliaria (Mobile-First + SEO + LGPD)"]
    LP --> SIM["Simulador Interativo Price / SAC (Entrada >= 20%)"]
    LP --> UTM["Tracker de UTMs e Eventos (GA4 / Meta Pixel)"]
    SIM --> CTA_W["Botao WhatsApp (Resumo da Simulacao + UTM)"]
    SIM --> FORM["Formulario de Pre-Qualificacao LGPD"]
    CTA_W --> DEMO["Fallback Modo Demo (localStorage)"]
    FORM --> HOOK["Webhook Desacoplado (Google Sheets / n8n / Make)"]
    FORM --> DEMO
    UTM --> DASH["Painel de Conversao & VGV Potencial"]
    DEMO --> DASH
```

---

## 2. Grafo de Módulos e Dependências de Arquivos

```mermaid
flowchart TD
    INDEX["site/index.html"] --> CSS["site/assets/css/styles.css"]
    INDEX --> CFG["site/assets/js/config.js"]
    INDEX --> SIMJS["site/assets/js/simulator.js"]
    INDEX --> TRK["site/assets/js/tracker.js"]
    INDEX --> LFRM["site/assets/js/lead_form.js"]
    INDEX --> UI["site/assets/js/ui.js"]
    INDEX --> HERO["site/assets/img/hero-horizonte-prime.png"]
    PANEL["site/painel_conversao.html"] --> CSS
    PANEL --> CFG
    PANEL --> SYNDATA["site/assets/js/synthetic_data.js"]
    PANEL --> DASHJS["site/assets/js/dashboard.js"]
    LFRM --> SIMJS
    LFRM --> TRK
    LFRM --> CFG
    LFRM --> INT_GS["integrations/google_sheets_apps_script.gs"]
    LFRM --> INT_N8N["integrations/n8n_lead_capture_workflow.json"]
    INT_DOC["integrations/README_INTEGRACOES.md"] --> INT_GS
    INT_DOC --> INT_N8N
    PY_FIN["src/financing.py"] --> T1["tests/test_f1_arquitetura_e_contratos.py"]
    PY_CON["src/contracts.py"] --> T1
    PY_SYN["src/synthetic_analytics.py"] --> RES["outputs/horizonte_conversao_resumo.json"]
    PY_SYN --> SYNDATA
    PY_COV["src/generate_cover.py"] --> CAPA["outputs/capa_horizonte_prime_1280x769.png"]
    ENV[".env.example"] --> T1
    INDEX --> T2["tests/test_f2_landing_page.py"]
    SIMJS --> T3["tests/test_f3_simulador_e_integracoes.py"]
    LFRM --> T3
    INT_GS --> T3
    INT_N8N --> T3
    DASHJS --> T4["tests/test_f4_painel_e_capa.py"]
    CAPA --> T4
    CI[".github/workflows/ci.yml"] --> T5["tests/test_f5_e2e_e_pages.py"]
    PAGES[".github/workflows/pages.yml"] --> T5
```

---

## 3. Wireframe das 9 Seções da Landing Page

| # | Seção | Objetivo | Elementos Principais |
|---|-------|----------|----------------------|
| 1 | **Header Sticky** | Navegação e contato imediato | Marca `Horizonte Prime Imóveis`, âncoras (`Tipologias`, `Simulador`, `Diferenciais`, `FAQ`, `Atendimento`), botão WhatsApp |
| 2 | **Hero Arquitetônico** | Valor percebido em até 5 s | Selo `Empreendimento fictício · Portfólio`, H1 forte, 2 CTAs (`Simular parcelas` + `Falar no WhatsApp`), foto arquitetônica editorial |
| 3 | **Faixa de Destaques** | Ancoragem rápida | `3 Tipologias`, `Price e SAC`, `Entrada a partir de 20%`, `Demo LGPD` |
| 4 | **Tipologias (`#tipologias`)** | Apresentar portfólio fictício | **Lote Residencial 360m²** (R$ 260 mil), **Apartamento 2 Quartos** (R$ 420 mil), **Casa Térrea 3 Suítes** (R$ 780 mil) — cada card pré-carrega o simulador |
| 5 | **Simulador Price/SAC (`#simulador`)** | Qualificar intenção real | Seletor de tipologia/valor, entrada (`>= 20%`), prazo (`12–360` meses), taxa anual (`6%–18%`), sistema `Price` ou `SAC`, resumo instantâneo + botão enviar simulação |
| 6 | **Diferenciais / Localização (`#diferenciais`)** | Reduzir objeções | Segurança 24h, área verde/lazer, documentação regularizada (demonstrativa) e atendimento consultivo |
| 7 | **FAQ Acordeão (`#faq`)** | Responder dúvidas críticas | Diferença Price vs. SAC, uso de FGTS, entrada mínima, visitas e prazos |
| 8 | **Pré-Qualificação LGPD (`#atendimento`)** | Capturar lead de alto valor | Nome, WhatsApp, tipologia, faixa de renda, resumo automático da simulação, **checkbox LGPD obrigatório** |
| 9 | **Footer LGPD & Transparência** | Conformidade e navegação | Aviso de projeto fictício, resumo LGPD, link para `painel_conversao.html` |

---

## 4. Design System Arquitetônico Premium

Criado para contrastar visualmente com o verde-sálvia da **Lumina Saúde Integrada** e com os dashboards escuros (**FrotaLead Ops** e **AgendaOps AI**):

- **Azul-Marinho (`--color-primary`):** `#0F2942` (autoridade, títulos fortes e CTAs principais)
- **Champagne / Ouro Fosco (`--color-accent`):** `#B48A4E` (detalhes arquitetônicos, destaques e badges)
- **Marfim (`--color-bg`):** `#F8F6F1` (fundo elegante e acolhedor)
- **Branco (`--color-surface`):** `#FFFFFF` (cards, simulador e formulário)
- **Grafite (`--color-ink`):** `#111827` (texto principal de alto contraste)
- **Tipografia:** serif editorial (`Georgia, "Times New Roman", serif`) + sans limpa (`system-ui, -apple-system, "Segoe UI", Roboto, sans-serif`).
- **Breakpoints:** `375px` (mobile), `768px` (tablet) e `1024px`/`1440px` (desktop).

---

## 5. Variáveis de Configuração (`.env.example`)

- `SITE_ENV`
- `BRAND_NAME`
- `WHATSAPP_DEMO_NUMBER`
- `GOOGLE_SHEETS_WEBHOOK_URL`
- `N8N_WEBHOOK_URL`
- `GA4_MEASUREMENT_ID`
- `META_PIXEL_ID`
- `PRIVACY_SALT`
