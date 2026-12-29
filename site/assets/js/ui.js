/* Interações acessíveis da Landing Page (F2) — somente DOM seguro, zero HTML dinâmico */
(function () {
  "use strict";

  const TIPOLOGIAS_VALORES = {
    "Lote Residencial 360m²": 260000,
    "Apartamento 2 Quartos": 420000,
    "Casa Térrea 3 Suítes": 780000
  };

  function initMenuMobile() {
    const toggle = document.querySelector(".menu-toggle");
    const nav = document.getElementById("nav-principal");
    if (!toggle || !nav) {
      return;
    }

    toggle.addEventListener("click", function () {
      const expanded = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!expanded));
      nav.classList.toggle("is-open", !expanded);
    });

    nav.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", function () {
        toggle.setAttribute("aria-expanded", "false");
        nav.classList.remove("is-open");
      });
    });
  }

  function initFaqAccordion() {
    document.querySelectorAll(".faq-trigger").forEach(function (btn) {
      btn.addEventListener("click", function () {
        const expanded = btn.getAttribute("aria-expanded") === "true";
        const panelId = btn.getAttribute("aria-controls");
        const panel = panelId ? document.getElementById(panelId) : null;
        const icon = btn.querySelector(".faq-icon");

        btn.setAttribute("aria-expanded", String(!expanded));
        if (panel) {
          panel.hidden = expanded;
        }
        if (icon) {
          icon.textContent = expanded ? "+" : "−";
        }
      });
    });
  }

  function initTipologiaPreselect() {
    const simTipologia = document.getElementById("sim-tipologia");
    const simValor = document.getElementById("sim-valor");
    const simEntrada = document.getElementById("sim-entrada");
    const leadTipologia = document.getElementById("lead-tipologia");

    document.querySelectorAll("[data-select-tipologia]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        const chosen = btn.getAttribute("data-select-tipologia") || "";
        const valor = TIPOLOGIAS_VALORES[chosen];
        if (!valor) {
          return;
        }
        if (simTipologia) {
          simTipologia.value = chosen;
        }
        if (simValor) {
          simValor.value = String(valor);
        }
        if (simEntrada) {
          simEntrada.value = String(Math.round(valor * 0.2));
        }
        if (leadTipologia) {
          leadTipologia.value = chosen;
        }
        if (window.HorizonteSimulator && typeof window.HorizonteSimulator.recalcular === "function") {
          window.HorizonteSimulator.recalcular(true);
        }
        const simSection = document.getElementById("simulador");
        if (simSection) {
          simSection.scrollIntoView({ behavior: "smooth" });
        }
      });
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    initMenuMobile();
    initFaqAccordion();
    initTipologiaPreselect();
  });
})();
