/* Simulador determinístico Price e SAC (F3) — paridade exata com src/financing.py */
(function () {
  "use strict";

  const TIPOLOGIAS_VALORES = {
    "Lote Residencial 360m²": 260000,
    "Apartamento 2 Quartos": 420000,
    "Casa Térrea 3 Suítes": 780000
  };

  function arredondar2(n) {
    return Math.round((n + Number.EPSILON) * 100) / 100;
  }

  function arredondar4(n) {
    return Math.round((n + Number.EPSILON) * 10000) / 10000;
  }

  function arredondar1(n) {
    return Math.round((n + Number.EPSILON) * 10) / 10;
  }

  function formatarBrl(valor) {
    return Number(valor || 0).toLocaleString("pt-BR", {
      style: "currency",
      currency: "BRL",
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    });
  }

  function taxaAnualParaMensal(taxaAnualPct) {
    return Math.pow(1.0 + taxaAnualPct / 100.0, 1.0 / 12.0) - 1.0;
  }

  function simularFinanciamento(valorImovel, entrada, prazoMeses, taxaAnualPct, sistema) {
    const vImovel = Number(valorImovel);
    const vEntrada = Number(entrada);
    const prazo = Number(prazoMeses);
    const tAnual = Number(taxaAnualPct);
    const sis = String(sistema || "PRICE").trim().toUpperCase();

    if (sis !== "PRICE" && sis !== "SAC") {
      throw new Error("Sistema inválido. Use PRICE ou SAC.");
    }
    if (!Number.isFinite(vImovel) || vImovel < 50000 || vImovel > 10000000) {
      throw new Error("Valor do imóvel deve estar entre R$ 50.000 e R$ 10.000.000.");
    }
    if (!Number.isFinite(vEntrada) || vEntrada < vImovel * 0.2 - 1e-6) {
      throw new Error("A entrada mínima obrigatória é de 20% do valor do imóvel.");
    }
    if (vEntrada >= vImovel) {
      throw new Error("A entrada deve ser menor que o valor do imóvel.");
    }
    if (!Number.isInteger(prazo) || prazo < 12 || prazo > 360) {
      throw new Error("Prazo deve ser um número inteiro entre 12 e 360 meses.");
    }
    if (!Number.isFinite(tAnual) || tAnual < 6.0 || tAnual > 18.0) {
      throw new Error("Taxa anual deve estar entre 6,0% e 18,0%.");
    }

    const pv = vImovel - vEntrada;
    const im = taxaAnualParaMensal(tAnual);
    let primeiraParcela = 0;
    let ultimaParcela = 0;
    let totalJuros = 0;
    let totalParcelas = 0;

    if (sis === "PRICE") {
      const fator = Math.pow(1.0 + im, prazo);
      const parcela = pv * ((im * fator) / (fator - 1.0));
      primeiraParcela = parcela;
      ultimaParcela = parcela;
      totalParcelas = parcela * prazo;
      totalJuros = totalParcelas - pv;
    } else {
      const amortizacao = pv / prazo;
      primeiraParcela = amortizacao + pv * im;
      ultimaParcela = amortizacao + amortizacao * im;
      totalJuros = (im * pv * (prazo + 1)) / 2.0;
      totalParcelas = pv + totalJuros;
    }

    return {
      sistema: sis,
      valor_imovel: arredondar2(vImovel),
      entrada: arredondar2(vEntrada),
      entrada_pct: arredondar1((vEntrada / vImovel) * 100.0),
      valor_financiado: arredondar2(pv),
      prazo_meses: prazo,
      taxa_anual_pct: arredondar2(tAnual),
      taxa_mensal_pct: arredondar4(im * 100.0),
      primeira_parcela: arredondar2(primeiraParcela),
      ultima_parcela: arredondar2(ultimaParcela),
      total_juros: arredondar2(totalJuros),
      total_pago: arredondar2(totalParcelas + vEntrada)
    };
  }

  let ultimaSimulacao = null;

  function showSimFeedback(el, texto, isError) {
    if (!el) {
      return;
    }
    if (!texto) {
      el.textContent = "";
      el.className = "form-feedback";
      return;
    }
    el.textContent = texto;
    el.className = "form-feedback is-visible " + (isError ? "is-error" : "is-success");
  }

  function recalcular(emitirEvento) {
    const inpValor = document.getElementById("sim-valor");
    const inpEntrada = document.getElementById("sim-entrada");
    const inpPrazo = document.getElementById("sim-prazo");
    const inpTaxa = document.getElementById("sim-taxa");
    const selSistema = document.getElementById("sim-sistema");
    const feedback = document.getElementById("sim-feedback");

    if (!inpValor || !inpEntrada || !inpPrazo || !inpTaxa || !selSistema) {
      return null;
    }

    try {
      const res = simularFinanciamento(
        parseFloat(inpValor.value),
        parseFloat(inpEntrada.value),
        parseInt(inpPrazo.value, 10),
        parseFloat(inpTaxa.value),
        selSistema.value
      );
      ultimaSimulacao = res;

      const elPrimeira = document.getElementById("res-primeira");
      const elLabel = document.getElementById("res-sistema-label");
      const elFin = document.getElementById("res-financiado");
      const elUltima = document.getElementById("res-ultima");
      const elJuros = document.getElementById("res-juros");
      const elTotal = document.getElementById("res-total");

      if (elPrimeira) elPrimeira.textContent = formatarBrl(res.primeira_parcela);
      if (elLabel) {
        const nomeSistema = res.sistema === "SAC" ? "SAC (decrescente)" : "Tabela Price (fixa)";
        elLabel.textContent =
          "1ª parcela · " + nomeSistema + " · " + res.prazo_meses + " meses";
      }
      if (elFin) elFin.textContent = formatarBrl(res.valor_financiado);
      if (elUltima) elUltima.textContent = formatarBrl(res.ultima_parcela);
      if (elJuros) elJuros.textContent = formatarBrl(res.total_juros);
      if (elTotal) elTotal.textContent = formatarBrl(res.total_pago);

      showSimFeedback(feedback, "", false);

      if (emitirEvento && window.HorizonteTracker) {
        window.HorizonteTracker.track("simulation_run", {
          section: "simulador",
          metadata: {
            sistema: res.sistema,
            prazo_meses: String(res.prazo_meses),
            entrada_pct: String(res.entrada_pct)
          }
        });
      }
      return res;
    } catch (err) {
      showSimFeedback(feedback, err.message || "Verifique os valores da simulação.", true);
      return null;
    }
  }

  function montarResumoTexto(tipologia, res) {
    return (
      "Simulação " +
      res.sistema +
      " — " +
      tipologia +
      ": entrada " +
      formatarBrl(res.entrada) +
      " (" +
      String(res.entrada_pct).replace(".", ",") +
      "%), " +
      res.prazo_meses +
      "x com 1ª parcela de " +
      formatarBrl(res.primeira_parcela) +
      " e última de " +
      formatarBrl(res.ultima_parcela) +
      "."
    );
  }

  window.HorizonteSimulator = Object.freeze({
    taxaAnualParaMensal: taxaAnualParaMensal,
    simularFinanciamento: simularFinanciamento,
    recalcular: recalcular,
    getUltimaSimulacao: function () {
      return ultimaSimulacao;
    }
  });

  document.addEventListener("DOMContentLoaded", function () {
    const selTipologia = document.getElementById("sim-tipologia");
    const inpValor = document.getElementById("sim-valor");
    const inpEntrada = document.getElementById("sim-entrada");
    const btnSimular = document.getElementById("btn-simular");
    const btnLevar = document.getElementById("btn-levar-simulacao");

    if (selTipologia) {
      selTipologia.addEventListener("change", function () {
        const valor = TIPOLOGIAS_VALORES[selTipologia.value];
        if (valor && inpValor && inpEntrada) {
          inpValor.value = String(valor);
          inpEntrada.value = String(Math.round(valor * 0.2));
        }
        recalcular(true);
      });
    }

    if (btnSimular) {
      btnSimular.addEventListener("click", function () {
        recalcular(true);
      });
    }

    if (btnLevar) {
      btnLevar.addEventListener("click", function () {
        const res = recalcular(true);
        const leadTip = document.getElementById("lead-tipologia");
        const leadMsg = document.getElementById("lead-mensagem");
        const tipAtual = selTipologia ? selTipologia.value : "Apartamento 2 Quartos";
        if (leadTip && TIPOLOGIAS_VALORES[tipAtual]) {
          leadTip.value = tipAtual;
        }
        if (leadMsg && res) {
          leadMsg.value = montarResumoTexto(tipAtual, res);
        }
      });
    }

    recalcular(false);
  });
})();
