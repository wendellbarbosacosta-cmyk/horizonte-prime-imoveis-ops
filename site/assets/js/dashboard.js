/* Painel de Conversão & VGV (F4) — DOM seguro (createElement + <progress>), zero innerHTML/.style */
(function () {
  "use strict";

  const LEADS_STORAGE_KEY = "horizonte_demo_leads_v1";
  const EVENTS_STORAGE_KEY = "horizonte_demo_events_v1";
  const TIPOLOGIAS = [
    "Lote Residencial 360m²",
    "Apartamento 2 Quartos",
    "Casa Térrea 3 Suítes"
  ];

  function lerJsonLista(chave) {
    try {
      const bruto = window.localStorage.getItem(chave);
      const parsed = bruto ? JSON.parse(bruto) : [];
      return Array.isArray(parsed) ? parsed : [];
    } catch (_err) {
      return [];
    }
  }

  function formatarNumero(v) {
    return Number(v || 0).toLocaleString("pt-BR");
  }

  function formatarPct(v) {
    return Number(v || 0).toFixed(1).replace(".", ",") + "%";
  }

  function formatarVgvCurto(valor) {
    const n = Number(valor || 0);
    if (n >= 1000000) {
      return "R$ " + (n / 1000000).toFixed(1).replace(".", ",") + "M";
    }
    return n.toLocaleString("pt-BR", {
      style: "currency",
      currency: "BRL",
      maximumFractionDigits: 0
    });
  }

  function formatarBrl(valor) {
    return Number(valor || 0).toLocaleString("pt-BR", {
      style: "currency",
      currency: "BRL",
      maximumFractionDigits: 0
    });
  }

  function formatarData(iso) {
    if (!iso || typeof iso !== "string") return "—";
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return "—";
    return d.toLocaleDateString("pt-BR", {
      day: "2-digit",
      month: "2-digit",
      year: "numeric"
    });
  }

  function limpar(el) {
    while (el && el.firstChild) {
      el.removeChild(el.firstChild);
    }
  }

  function criarBarra(rotulo, detalhe, valor, maximo) {
    const row = document.createElement("div");
    row.className = "bar-row";

    const head = document.createElement("div");
    head.className = "bar-head";

    const lbl = document.createElement("strong");
    lbl.textContent = rotulo;

    const meta = document.createElement("span");
    meta.textContent = detalhe;

    head.appendChild(lbl);
    head.appendChild(meta);

    const progress = document.createElement("progress");
    progress.className = "bar-progress";
    progress.max = Math.max(1, Number(maximo) || 1);
    progress.value = Math.max(0, Number(valor) || 0);

    row.appendChild(head);
    row.appendChild(progress);
    return row;
  }

  function consolidar(filtroCanal) {
    const base = window.HORIZONTE_SYNTHETIC_DATA || {
      kpis: { visitas: 0, simulacoes: 0, leads_lgpd: 0, vgv_potencial: 0 },
      canais: [],
      por_tipologia: {},
      leads_recentes: []
    };

    const demoLeads = lerJsonLista(LEADS_STORAGE_KEY);
    const demoEvents = lerJsonLista(EVENTS_STORAGE_KEY);

    const mapaCanais = {};
    (base.canais || []).forEach(function (c) {
      mapaCanais[c.utm_source] = {
        utm_source: c.utm_source,
        visitas: Number(c.visitas) || 0,
        simulacoes: Number(c.simulacoes) || 0,
        leads: Number(c.leads) || 0,
        vgv_potencial: Number(c.vgv_potencial) || 0,
        por_tipologia: c.por_tipologia || {}
      };
    });

    function garantirCanal(src) {
      const k = src || "direto";
      if (!mapaCanais[k]) {
        mapaCanais[k] = {
          utm_source: k,
          visitas: 0,
          simulacoes: 0,
          leads: 0,
          vgv_potencial: 0,
          por_tipologia: {}
        };
      }
      return mapaCanais[k];
    }

    demoEvents.forEach(function (ev) {
      const c = garantirCanal(ev.utm_source);
      if (ev.event_name === "page_view") c.visitas += 1;
      if (ev.event_name === "simulation_run") c.simulacoes += 1;
    });

    demoLeads.forEach(function (lead) {
      const c = garantirCanal(lead.utm_source);
      c.leads += 1;
      c.vgv_potencial += Number(lead.vgv_potencial) || 0;
    });

    const listaCanais = Object.keys(mapaCanais).map(function (k) {
      const c = mapaCanais[k];
      return {
        utm_source: c.utm_source,
        visitas: c.visitas,
        simulacoes: c.simulacoes,
        leads: c.leads,
        vgv_potencial: c.vgv_potencial,
        taxa_conversao_pct: c.visitas > 0 ? (c.leads / c.visitas) * 100 : 0
      };
    });
    listaCanais.sort(function (a, b) {
      return b.vgv_potencial - a.vgv_potencial;
    });

    const canaisFiltrados =
      filtroCanal === "todos"
        ? listaCanais
        : listaCanais.filter(function (c) {
            return c.utm_source === filtroCanal;
          });

    const visitas = canaisFiltrados.reduce(function (acc, c) { return acc + c.visitas; }, 0);
    const simulacoes = canaisFiltrados.reduce(function (acc, c) { return acc + c.simulacoes; }, 0);
    const leadsTotal = canaisFiltrados.reduce(function (acc, c) { return acc + c.leads; }, 0);
    const vgvTotal = canaisFiltrados.reduce(function (acc, c) { return acc + c.vgv_potencial; }, 0);

    const porTip = {};
    TIPOLOGIAS.forEach(function (tip) {
      porTip[tip] = { leads: 0, vgv: 0 };
    });

    if (filtroCanal === "todos") {
      TIPOLOGIAS.forEach(function (tip) {
        const entry = (base.por_tipologia || {})[tip] || { leads: 0, vgv: 0 };
        porTip[tip] = { leads: Number(entry.leads) || 0, vgv: Number(entry.vgv) || 0 };
      });
    } else {
      const cBase = (base.canais || []).find(function (c) {
        return c.utm_source === filtroCanal;
      });
      if (cBase && cBase.por_tipologia) {
        TIPOLOGIAS.forEach(function (tip) {
          const entry = cBase.por_tipologia[tip] || { leads: 0, vgv: 0 };
          porTip[tip] = { leads: Number(entry.leads) || 0, vgv: Number(entry.vgv) || 0 };
        });
      }
    }

    const demoFiltrados = demoLeads.filter(function (l) {
      return filtroCanal === "todos" || l.utm_source === filtroCanal;
    });
    demoFiltrados.forEach(function (l) {
      if (Object.prototype.hasOwnProperty.call(porTip, l.tipologia)) {
        porTip[l.tipologia].leads += 1;
        porTip[l.tipologia].vgv += Number(l.vgv_potencial) || 0;
      }
    });

    const sintFiltrados = (base.leads_recentes || []).filter(function (l) {
      return filtroCanal === "todos" || l.utm_source === filtroCanal;
    });

    return {
      visitas: visitas,
      simulacoes: simulacoes,
      leadsTotal: leadsTotal,
      vgvTotal: vgvTotal,
      conversaoPct: visitas > 0 ? (leadsTotal / visitas) * 100 : 0,
      canais: listaCanais,
      porTipologia: porTip,
      tabela: demoFiltrados.slice().reverse().concat(sintFiltrados),
      demoLeadsCount: demoLeads.length,
      demoEventsCount: demoEvents.length
    };
  }

  function sincronizarOpcoesCanal(selectEl, listaCanais) {
    if (!selectEl || typeof document.createElement !== "function") return;
    const existentes = new Set(
      Array.from(selectEl.options || []).map(function (opt) {
        return opt.value;
      })
    );
    listaCanais.forEach(function (c) {
      if (!existentes.has(c.utm_source)) {
        const opt = document.createElement("option");
        opt.value = c.utm_source;
        opt.textContent = c.utm_source;
        selectEl.appendChild(opt);
        existentes.add(c.utm_source);
      }
    });
  }

  function renderizar() {
    const sel = document.getElementById("filter-canal");
    const dados = consolidar(sel ? sel.value : "todos");
    sincronizarOpcoesCanal(sel, dados.canais);

    const elVis = document.getElementById("kpi-visitas");
    const elSim = document.getElementById("kpi-simulacoes");
    const elLeads = document.getElementById("kpi-leads");
    const elConv = document.getElementById("kpi-conversao");
    const elVgv = document.getElementById("kpi-vgv");
    const elDemo = document.getElementById("demo-counter");
    const elCount = document.getElementById("table-count");

    if (elVis) elVis.textContent = formatarNumero(dados.visitas);
    if (elSim) elSim.textContent = formatarNumero(dados.simulacoes);
    if (elLeads) elLeads.textContent = formatarNumero(dados.leadsTotal);
    if (elConv) elConv.textContent = "Conversão: " + formatarPct(dados.conversaoPct);
    if (elVgv) elVgv.textContent = formatarVgvCurto(dados.vgvTotal);
    if (elDemo) {
      elDemo.textContent =
        formatarNumero(dados.demoLeadsCount) +
        " lead(s) e " +
        formatarNumero(dados.demoEventsCount) +
        " evento(s) demo";
    }

    const chartCanais = document.getElementById("chart-canais");
    if (chartCanais) {
      limpar(chartCanais);
      const maxLeads = Math.max(
        1,
        dados.canais.reduce(function (m, c) { return Math.max(m, c.leads); }, 0)
      );
      dados.canais.forEach(function (c) {
        const detalhe =
          formatarNumero(c.leads) +
          " leads · " +
          formatarVgvCurto(c.vgv_potencial) +
          " · " +
          formatarPct(c.taxa_conversao_pct);
        chartCanais.appendChild(criarBarra(c.utm_source, detalhe, c.leads, maxLeads));
      });
    }

    const chartTips = document.getElementById("chart-tipologias");
    if (chartTips) {
      limpar(chartTips);
      const maxVgv = Math.max(
        1,
        TIPOLOGIAS.reduce(function (m, t) { return Math.max(m, dados.porTipologia[t].vgv); }, 0)
      );
      TIPOLOGIAS.forEach(function (t) {
        const item = dados.porTipologia[t];
        const detalhe = formatarNumero(item.leads) + " lead(s) · " + formatarVgvCurto(item.vgv);
        chartTips.appendChild(criarBarra(t, detalhe, item.vgv, maxVgv));
      });
    }

    const tbody = document.getElementById("leads-tbody");
    if (tbody) {
      limpar(tbody);
      const exibidos = dados.tabela.slice(0, 30);
      if (elCount) elCount.textContent = formatarNumero(exibidos.length) + " registro(s) exibido(s)";

      if (exibidos.length === 0) {
        const tr = document.createElement("tr");
        const td = document.createElement("td");
        td.colSpan = 8;
        td.className = "table-empty";
        td.textContent = "Nenhum lead encontrado para este canal.";
        tr.appendChild(td);
        tbody.appendChild(tr);
        return;
      }

      exibidos.forEach(function (lead) {
        const tr = document.createElement("tr");
        const ehWebhook = lead.modo_envio === "webhook_ok";
        const ehDemo = lead.modo_envio === "demo_local" || lead.modo_envio === "fallback_local";
        if (ehDemo || ehWebhook) tr.className = "row-demo";

        [
          lead.lead_id || "—",
          formatarData(lead.timestamp_iso),
          lead.nome || "—",
          lead.whatsapp_mascarado || "—",
          lead.tipologia || "—",
          formatarBrl(lead.vgv_potencial),
          lead.utm_source || "direto"
        ].forEach(function (txt) {
          const td = document.createElement("td");
          td.textContent = txt;
          tr.appendChild(td);
        });

        const tdModo = document.createElement("td");
        const badge = document.createElement("span");
        badge.className = ehDemo || ehWebhook ? "badge-demo" : "badge-sintetico";
        badge.textContent = ehWebhook ? "Webhook OK" : ehDemo ? "Demo ao vivo" : "Sintético";
        tdModo.appendChild(badge);
        tr.appendChild(tdModo);
        tbody.appendChild(tr);
      });
    }
  }

  document.addEventListener("DOMContentLoaded", function () {
    const sel = document.getElementById("filter-canal");
    if (sel) sel.addEventListener("change", renderizar);

    const btnClear = document.getElementById("btn-clear-demo");
    if (btnClear) {
      btnClear.addEventListener("click", function () {
        try {
          window.localStorage.removeItem(LEADS_STORAGE_KEY);
          window.localStorage.removeItem(EVENTS_STORAGE_KEY);
        } catch (_err) {
          /* Ignora se storage indisponível */
        }
        renderizar();
      });
    }

    renderizar();
  });
})();
