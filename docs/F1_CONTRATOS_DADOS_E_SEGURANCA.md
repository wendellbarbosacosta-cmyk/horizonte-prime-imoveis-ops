# F1 — Contratos de Dados, Matemática Price/SAC, Segurança & LGPD

Projeto: **`horizonte-prime-imoveis-ops`** (*Imobiliária fictícia **Horizonte Prime Imóveis***)

---

## 1. Contrato `SimulacaoFinanciamento` (`src/financing.py`)

### Regras determinísticas de entrada
- `valor_imovel`: numérico entre `R$ 50.000` e `R$ 10.000.000`.
- `entrada`: no mínimo **20%** do `valor_imovel` e estritamente menor que `valor_imovel`.
- `prazo_meses`: inteiro entre **12** e **360** meses.
- `taxa_anual_pct`: numérico entre **6,0%** e **18,0%** ao ano.
- `sistema`: `"PRICE"` ou `"SAC"`.

### Conversão de taxa anual efetiva para mensal
$$i_m = (1 + i_a)^{1/12} - 1$$

### Tabela Price (parcelas fixas)
$$P = PV \cdot \frac{i_m (1 + i_m)^n}{(1 + i_m)^n - 1}$$
- `primeira_parcela == ultima_parcela == P`
- `total_pago = P * n + entrada`

### SAC (Amortização Constante — parcelas decrescentes)
- `amortizacao = PV / n`
- `primeira_parcela = amortizacao + PV * i_m`
- `ultima_parcela = amortizacao + amortizacao * i_m`
- `total_juros = i_m * PV * (n + 1) / 2`
- `total_pago = PV + total_juros + entrada`

---

## 2. Contrato `LeadImobiliarioPayload` (`src/contracts.py`)

### Tipologias permitidas (`TIPOLOGIAS_VALIDAS`)
1. `Lote Residencial 360m²` (`R$ 260.000`)
2. `Apartamento 2 Quartos` (`R$ 420.000`)
3. `Casa Térrea 3 Suítes` (`R$ 780.000`)

### Faixas de renda permitidas (`FAIXAS_RENDA_VALIDAS`)
- `Até R$ 6.000`
- `R$ 6.001 a R$ 12.000`
- `R$ 12.001 a R$ 20.000`
- `Acima de R$ 20.000`

### Validação e anonimização LGPD
- `consentimento_lgpd` deve ser estritamente booleano **`true`**.
- `nome` sanitizado anti-XSS (`2` a `100` chars).
- `whatsapp` BR válido (`10` ou `11` dígitos, ou `12–13` com DDI `55`) → persistido em saídas analíticas **somente** como `whatsapp_mascarado` + `contato_hash_sha256` (com `PRIVACY_SALT`).
- `utm` normalizado com defaults seguros (`direto` / `organico` / `institucional`).

---

## 3. Contrato `TrackingEvent`

Eventos permitidos (`EVENTOS_VALIDOS`):
1. `page_view`
2. `section_view`
3. `simulation_run`
4. `cta_whatsapp_click`
5. `form_start`
6. `lead_submit_success`
7. `lead_submit_error`

---

## 4. Segurança Frontend & LGPD

- **CSP estrita:** `default-src 'self'; img-src 'self' data: https:; style-src 'self'; script-src 'self'; connect-src 'self' https:; form-action 'self'; base-uri 'self'; object-src 'none'`.
- **Zero `innerHTML` / `outerHTML` / `eval`.**
- **Zero segredos ou telefones reais em código/Git/BI.**
- **Templates Sheets/n8n** com proteção anti-*Formula Injection* e variáveis de ambiente desacopladas.
