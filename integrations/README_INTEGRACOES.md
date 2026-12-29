# Guia de Integrações — Horizonte Prime Imóveis (F3)

Templates prontos para entrega limpa ao cliente, sem credenciais, tokens ou IDs pessoais embutidos.

## 1. Google Sheets via Apps Script (`google_sheets_apps_script.gs`)
1. Crie uma planilha na conta Google do cliente.
2. Em **Extensões → Apps Script**, cole o código de `google_sheets_apps_script.gs`.
3. Nas **Propriedades do script**, configure `SPREADSHEET_ID` (e opcionalmente `SHEET_NAME`, padrão `Leads_Horizonte`).
4. Implante como App da Web e preencha `GOOGLE_SHEETS_WEBHOOK_URL` no deploy com `SITE_ENV="production"`.

## 2. n8n (`n8n_lead_capture_workflow.json`)
1. Importe o workflow na instância n8n do cliente.
2. Configure `PRIVACY_SALT`, `GOOGLE_SHEETS_SPREADSHEET_ID` e `CRM_WEBHOOK_URL`.
3. O nó de validação já aplica proteção contra XSS, **Formula Injection** (`=`, `+`, `-`, `@`) e prioriza rehash SHA-256 com o `PRIVACY_SALT` do servidor.
4. Conecte a credencial OAuth do Google Sheets do cliente e ative o workflow.

## 3. Make (Integromat)
Aponte `N8N_WEBHOOK_URL` para um **Custom Webhook**, filtre `consentimento_lgpd == true` e conecte ao módulo **Google Sheets (Add a Row)** e CRM do cliente.
