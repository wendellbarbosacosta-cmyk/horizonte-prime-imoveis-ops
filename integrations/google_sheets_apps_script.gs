/**
 * Template Google Apps Script — Pré-Qualificação Horizonte Prime Imóveis (F3)
 *
 * Configure nas Propriedades do Script:
 *   - SPREADSHEET_ID: ID da planilha do cliente (nunca hardcode no código).
 *   - SHEET_NAME (opcional): padrão "Leads_Horizonte".
 *   - PRIVACY_SALT (recomendado): salt secreto para rehash SHA-256 server-side
 *     sobre o hash do cliente (telefone bruto nunca sai do navegador).
 */

var TIPOLOGIAS_VALIDAS = [
  "Lote Residencial 360m²",
  "Apartamento 2 Quartos",
  "Casa Térrea 3 Suítes"
];

var FAIXAS_RENDA_VALIDAS = [
  "Até R$ 6.000",
  "R$ 6.001 a R$ 12.000",
  "R$ 12.001 a R$ 20.000",
  "Acima de R$ 20.000"
];

var CABECALHO_PADRAO = [
  "lead_id",
  "timestamp_iso",
  "nome",
  "whatsapp_mascarado",
  "contato_hash_sha256",
  "tipologia",
  "vgv_potencial",
  "faixa_renda",
  "mensagem",
  "consentimento_lgpd",
  "utm_source",
  "utm_medium",
  "utm_campaign",
  "modo_envio"
];

function sanitizarCelula(valor, maxLen) {
  var limite = typeof maxLen === "number" ? maxLen : 500;
  var texto = String(valor || "")
    .replace(/<(script|style)\b[^>]*>[\s\S]*?<\/\1>/gi, " ")
    .replace(/<[^>]+>/g, " ")
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, limite);

  if (/^[=+\-@\t\r]/.test(texto)) {
    return "'" + texto;
  }
  return texto;
}

function sha256Hex(texto) {
  var bytes = Utilities.computeDigest(
    Utilities.DigestAlgorithm.SHA_256,
    texto,
    Utilities.Charset.UTF_8
  );
  return bytes
    .map(function (b) {
      var v = (b < 0 ? b + 256 : b).toString(16);
      return v.length === 1 ? "0" + v : v;
    })
    .join("");
}

function responderJson(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}

function doPost(e) {
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(10000)) {
    return responderJson({ ok: false, error: "Servidor ocupado. Tente novamente." });
  }

  try {
    if (!e || !e.postData || !e.postData.contents) {
      return responderJson({ ok: false, error: "Corpo JSON ausente." });
    }

    var payload = JSON.parse(e.postData.contents);
    if (payload.consentimento_lgpd !== true) {
      return responderJson({ ok: false, error: "Consentimento LGPD obrigatório." });
    }

    var nome = sanitizarCelula(payload.nome, 100);
    var mascara = sanitizarCelula(payload.whatsapp_mascarado, 30);
    var tipologia = sanitizarCelula(payload.tipologia, 60);
    var faixaRenda = sanitizarCelula(payload.faixa_renda, 40);
    var clientHash = String(payload.contato_hash_sha256 || "").trim().toLowerCase();

    if (nome.length < 2) {
      return responderJson({ ok: false, error: "Nome inválido." });
    }
    if (!mascara) {
      return responderJson({ ok: false, error: "WhatsApp mascarado ausente." });
    }
    if (TIPOLOGIAS_VALIDAS.indexOf(tipologia) === -1) {
      return responderJson({ ok: false, error: "Tipologia inválida." });
    }
    if (FAIXAS_RENDA_VALIDAS.indexOf(faixaRenda) === -1) {
      return responderJson({ ok: false, error: "Faixa de renda inválida." });
    }
    if (!/^[a-f0-9]{64}$/.test(clientHash)) {
      return responderJson({ ok: false, error: "Hash de contato inválido." });
    }

    var props = PropertiesService.getScriptProperties();
    var spreadsheetId = props.getProperty("SPREADSHEET_ID");
    var sheetName = props.getProperty("SHEET_NAME") || "Leads_Horizonte";
    var serverSalt = props.getProperty("PRIVACY_SALT") || "";
    if (!spreadsheetId) {
      return responderJson({ ok: false, error: "SPREADSHEET_ID não configurado." });
    }

    var hashFinal = serverSalt ? sha256Hex(serverSalt + ":" + clientHash) : clientHash;

    var ss = SpreadsheetApp.openById(spreadsheetId);
    var sheet = ss.getSheetByName(sheetName) || ss.insertSheet(sheetName);
    if (sheet.getLastRow() === 0) {
      sheet.appendRow(CABECALHO_PADRAO);
    }

    var leadId = sanitizarCelula(payload.lead_id || "HOR-" + Date.now(), 40);
    sheet.appendRow([
      leadId,
      sanitizarCelula(payload.timestamp_iso || new Date().toISOString(), 40),
      nome,
      mascara,
      hashFinal,
      tipologia,
      Number(payload.vgv_potencial || 0),
      faixaRenda,
      sanitizarCelula(payload.mensagem, 500),
      true,
      sanitizarCelula(payload.utm_source || "direto", 64),
      sanitizarCelula(payload.utm_medium || "organico", 64),
      sanitizarCelula(payload.utm_campaign || "lancamento_horizonte", 64),
      sanitizarCelula(payload.modo_envio || "webhook_ok", 30)
    ]);

    return responderJson({ ok: true, lead_id: leadId });
  } catch (err) {
    return responderJson({ ok: false, error: "Falha ao processar lead." });
  } finally {
    lock.releaseLock();
  }
}
