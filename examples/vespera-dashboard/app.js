(() => {
  "use strict";

  const PERIOD_DATA = {
    "30d": {
      kpis: [
        { label: "Trésorerie disponible", value: "4 284 650 €", delta: "+6,8%", dir: "up", context: "vs 30j préc." },
        { label: "Cashflow net opérationnel", value: "+312 400 €", delta: "+14,2%", dir: "up", context: "Marge cash 24,8%" },
        { label: "Burn mensuel brut", value: "418 900 €", delta: "-3,1%", dir: "up", context: "Sous budget (-14 k€)" },
        { label: "Runway net consolidé", value: "26,4 mois", delta: "+1,8 mois", dir: "up", context: "Seuil min. 18 mois" }
      ],
      series: [
        { label: "01 Déc", actual: 3.96, forecast: null },
        { label: "05 Déc", actual: 4.02, forecast: null },
        { label: "10 Déc", actual: 3.94, forecast: null },
        { label: "15 Déc", actual: 4.11, forecast: null },
        { label: "20 Déc", actual: 4.19, forecast: null },
        { label: "26 Déc", actual: 4.28, forecast: 4.28 },
        { label: "+10j", actual: null, forecast: 4.36 },
        { label: "+20j", actual: null, forecast: 4.41 },
        { label: "+30j", actual: null, forecast: 4.52 }
      ]
    },
    "90d": {
      kpis: [
        { label: "Trésorerie disponible", value: "4 284 650 €", delta: "+18,4%", dir: "up", context: "vs T3 2026" },
        { label: "Cashflow net opérationnel", value: "+894 120 €", delta: "+22,1%", dir: "up", context: "Encaissements 98,4%" },
        { label: "Décaissements en attente", value: "146 800 €", delta: "2 écritures", dir: "warn", context: "Échéance < 72h" },
        { label: "Runway net consolidé", value: "26,4 mois", delta: "+4,2 mois", dir: "up", context: "Stress-test validé" }
      ],
      series: [
        { label: "Oct S1", actual: 3.48, forecast: null },
        { label: "Oct S3", actual: 3.62, forecast: null },
        { label: "Nov S1", actual: 3.59, forecast: null },
        { label: "Nov S3", actual: 3.84, forecast: null },
        { label: "Déc S1", actual: 4.05, forecast: null },
        { label: "26 Déc", actual: 4.28, forecast: 4.28 },
        { label: "Jan S2", actual: null, forecast: 4.39 },
        { label: "Jan S4", actual: null, forecast: 4.48 },
        { label: "Fév S2", actual: null, forecast: 4.61 }
      ]
    },
    "12m": {
      kpis: [
        { label: "Trésorerie disponible", value: "4 284 650 €", delta: "+41,6%", dir: "up", context: "vs Déc 2025" },
        { label: "Flux net cumulé 12M", value: "+1 942 000 €", delta: "+31,0%", dir: "up", context: "EBITDA cash 27,2%" },
        { label: "Rendement financier MMF", value: "+118 450 €", delta: "3,42% TAEG", dir: "up", context: "Risque SRRI 1/7" },
        { label: "Runway net consolidé", value: "26,4 mois", delta: "Autofinancé", dir: "up", context: "Break-even atteint" }
      ],
      series: [
        { label: "Jan", actual: 2.95, forecast: null },
        { label: "Mar", actual: 3.12, forecast: null },
        { label: "Mai", actual: 3.28, forecast: null },
        { label: "Juil", actual: 3.49, forecast: null },
        { label: "Sep", actual: 3.74, forecast: null },
        { label: "Nov", actual: 4.08, forecast: null },
        { label: "Déc", actual: 4.28, forecast: 4.28 },
        { label: "Fév +", actual: null, forecast: 4.58 },
        { label: "Avr +", actual: null, forecast: 4.86 }
      ]
    }
  };

  const TRANSACTIONS = [
    { id: "TRX-9482", entity: "Doctolib SAS", sub: "Abonnement Enterprise Annuel · Facture #2026-884", account: "BNP Opérations", category: "ARR Encaissé", status: "settled", statusLabel: "Rapproché", date: "26 déc. 2026", amount: "+184 500,00 €", numeric: 184500, positive: true },
    { id: "TRX-9481", entity: "AWS EMEA SARL (Dublin)", sub: "Cluster GPU & Stockage S3 Décembre", account: "Qonto Tech", category: "Infra Cloud", status: "pending", statusLabel: "À valider (DAF)", date: "26 déc. 2026", amount: "-68 400,00 €", numeric: -68400, positive: false },
    { id: "TRX-9479", entity: "URSSAF Île-de-France", sub: "Cotisations sociales DSN Décembre 2026", account: "BNP Opérations", category: "Charges & Paie", status: "pending", statusLabel: "À valider (DAF)", date: "25 déc. 2026", amount: "-78 400,00 €", numeric: -78400, positive: false },
    { id: "TRX-9476", entity: "Stripe Payments Europe", sub: "Reversement batch SEPA #STRP-441", account: "BNP Opérations", category: "Revenus SaaS", status: "settled", statusLabel: "Rapproché", date: "24 déc. 2026", amount: "+96 240,00 €", numeric: 96240, positive: true },
    { id: "TRX-9472", entity: "Mistral AI Compute", sub: "Consommation API Production — Écart volume +19%", account: "Qonto Tech", category: "IA & Modèles", status: "flagged", statusLabel: "Seuil dépassé", date: "23 déc. 2026", amount: "-24 900,00 €", numeric: -24900, positive: false },
    { id: "TRX-9468", entity: "Goldman Sachs Asset Mgmt", sub: "Intérêts mensuels Fonds Monétaire EUR", account: "GS MMF", category: "Produits Financiers", status: "settled", statusLabel: "Rapproché", date: "22 déc. 2026", amount: "+6 125,00 €", numeric: 6125, positive: true }
  ];

  const VIEW_LABELS = {
    overview: "Position & Flux",
    accounts: "Comptes & Banques",
    runway: "Scénarios Runway",
    approvals: "File À valider (DAF)"
  };

  let currentNav = "overview";
  let currentPeriod = "90d";
  let currentDiagState = "live";
  let selectedTxId = null;
  let lastAction = null;
  let toastTimer = null;

  const kpiBand = document.getElementById("kpi-band");
  const txTbody = document.getElementById("tx-tbody");
  const approvalsTbody = document.getElementById("approvals-tbody");
  const svg = document.getElementById("cashflow-svg");
  const tooltip = document.getElementById("chart-tooltip");
  const searchInput = document.getElementById("tx-search");
  const pendingBadge = document.getElementById("pending-count-badge");
  const goalRatio = document.getElementById("goal-ratio");
  const goalFill = document.getElementById("goal-fill");
  const goalCaption = document.getElementById("goal-caption");
  const breadcrumbView = document.getElementById("breadcrumb-view");

  /* Postel's Law: normalize accents, punctuation and whitespace for forgiving search */
  function normalizePostel(str) {
    return String(str || "")
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase()
      .replace(/[\s\u00a0,€+-]+/g, "");
  }

  function parsePostelAmount(raw) {
    const cleaned = String(raw || "")
      .replace(/[\s\u00a0€]/g, "")
      .replace(",", ".");
    const num = Number.parseFloat(cleaned);
    return Number.isFinite(num) ? Math.abs(num) : 0;
  }

  function formatEUR(val) {
    return new Intl.NumberFormat("fr-FR", { maximumFractionDigits: 0 }).format(Math.round(val)) + " €";
  }

  function renderKPIs() {
    const items = PERIOD_DATA[currentPeriod].kpis;
    kpiBand.innerHTML = items.map((k, idx) => {
      const cls = k.dir === "up" ? "delta-up" : k.dir === "warn" ? "delta-warn" : "delta-down";
      const arrow = k.dir === "up" ? "↑" : k.dir === "warn" ? "•" : "↓";
      return `
        <article class="card kpi-card" style="--i:${idx}">
          <span class="kpi-label">${k.label}</span>
          <div class="kpi-value tabular">${k.value}</div>
          <div class="kpi-footer">
            <span class="delta-badge ${cls}">${arrow} ${k.delta}</span>
            <span class="kpi-context">${k.context}</span>
          </div>
        </article>
      `;
    }).join("");
  }

  function buildSmoothPath(pts) {
    if (pts.length === 0) return "";
    if (pts.length === 1) return `M ${pts[0].x} ${pts[0].y}`;
    let d = `M ${pts[0].x.toFixed(1)} ${pts[0].y.toFixed(1)}`;
    for (let i = 0; i < pts.length - 1; i++) {
      const p0 = pts[i];
      const p1 = pts[i + 1];
      const cx = ((p0.x + p1.x) / 2).toFixed(1);
      d += ` C ${cx} ${p0.y.toFixed(1)}, ${cx} ${p1.y.toFixed(1)}, ${p1.x.toFixed(1)} ${p1.y.toFixed(1)}`;
    }
    return d;
  }

  function renderChart() {
    const series = PERIOD_DATA[currentPeriod].series;
    const W = 760;
    const H = 270;
    const padL = 48;
    const padR = 18;
    const padT = 18;
    const padB = 34;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;
    const minVal = 1.0;
    const maxVal = 5.2;

    const xFor = (i) => padL + (i / (series.length - 1)) * plotW;
    const yFor = (v) => padT + (1 - (v - minVal) / (maxVal - minVal)) * plotH;

    const gridValues = [1.2, 2.5, 3.8, 5.0];
    const gridLines = gridValues.map((gv) => {
      const y = yFor(gv).toFixed(1);
      const isReserve = Math.abs(gv - 1.2) < 0.05;
      return `
        <line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}"
              stroke="${isReserve ? "var(--status-warning)" : "var(--chart-grid)"}"
              stroke-width="1"
              ${isReserve ? 'stroke-dasharray="4 4" opacity="0.65"' : ""} />
        <text x="${padL - 10}" y="${Number(y) + 4}" text-anchor="end"
              fill="var(--text-muted)" font-size="11" font-family="var(--font-mono)">
          ${gv.toFixed(1)}M
        </text>
      `;
    }).join("");

    const actualPts = [];
    const forecastPts = [];
    series.forEach((pt, idx) => {
      const x = xFor(idx);
      if (pt.actual !== null) actualPts.push({ x, y: yFor(pt.actual), label: pt.label, val: pt.actual });
      if (pt.forecast !== null) forecastPts.push({ x, y: yFor(pt.forecast), label: pt.label, val: pt.forecast });
    });

    const actualPath = buildSmoothPath(actualPts);
    const forecastPath = buildSmoothPath(forecastPts);
    const lastActual = actualPts[actualPts.length - 1];
    const firstActual = actualPts[0];
    const areaPath = `${actualPath} L ${lastActual.x.toFixed(1)} ${(padT + plotH).toFixed(1)} L ${firstActual.x.toFixed(1)} ${(padT + plotH).toFixed(1)} Z`;

    const xLabels = series.map((pt, idx) => `
      <text x="${xFor(idx).toFixed(1)}" y="${H - 8}" text-anchor="middle"
            fill="var(--text-muted)" font-size="11" font-family="var(--font-mono)">
        ${pt.label}
      </text>
    `).join("");

    const allInteractive = series.map((pt, idx) => {
      const val = pt.actual !== null ? pt.actual : pt.forecast;
      const kind = pt.actual !== null ? "Solde réel" : "Projection +30j";
      return { x: xFor(idx), y: yFor(val), label: pt.label, val, kind };
    });

    svg.innerHTML = `
      <defs>
        <linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="var(--chart-area-top)" />
          <stop offset="100%" stop-color="var(--chart-area-bottom)" />
        </linearGradient>
      </defs>
      ${gridLines}
      <path d="${areaPath}" fill="url(#areaGrad)" />
      <path d="${actualPath}" fill="none" stroke="var(--chart-primary)" stroke-width="2.5" stroke-linecap="round" />
      <path d="${forecastPath}" fill="none" stroke="var(--chart-secondary)" stroke-width="2.2" stroke-dasharray="5 5" stroke-linecap="round" />
      <circle cx="${lastActual.x.toFixed(1)}" cy="${lastActual.y.toFixed(1)}" r="4.5" fill="var(--bg-surface)" stroke="var(--chart-primary)" stroke-width="2.5" />
      <line id="hover-line" x1="0" y1="${padT}" x2="0" y2="${padT + plotH}" stroke="var(--border-strong)" stroke-width="1" opacity="0" />
      <circle id="hover-dot" cx="0" cy="0" r="5" fill="var(--accent-primary)" stroke="var(--bg-surface)" stroke-width="2" opacity="0" />
      ${xLabels}
    `;

    const hoverLine = svg.querySelector("#hover-line");
    const hoverDot = svg.querySelector("#hover-dot");

    svg.onmousemove = (ev) => {
      const rect = svg.getBoundingClientRect();
      const relX = ((ev.clientX - rect.left) / rect.width) * W;
      let nearest = allInteractive[0];
      let bestDist = Infinity;
      for (const p of allInteractive) {
        const d = Math.abs(p.x - relX);
        if (d < bestDist) {
          bestDist = d;
          nearest = p;
        }
      }
      hoverLine.setAttribute("x1", nearest.x.toFixed(1));
      hoverLine.setAttribute("x2", nearest.x.toFixed(1));
      hoverLine.setAttribute("opacity", "1");
      hoverDot.setAttribute("cx", nearest.x.toFixed(1));
      hoverDot.setAttribute("cy", nearest.y.toFixed(1));
      hoverDot.setAttribute("opacity", "1");

      tooltip.innerHTML = `
        <span class="mono" style="color: var(--text-secondary);">${nearest.label}</span>
        <span>${nearest.kind} : <strong class="mono" style="color: var(--accent-primary);">${nearest.val.toFixed(2).replace(".", ",")} M€</strong></span>
      `;
      tooltip.classList.add("is-visible");
    };

    svg.onmouseleave = () => {
      hoverLine.setAttribute("opacity", "0");
      hoverDot.setAttribute("opacity", "0");
      tooltip.classList.remove("is-visible");
    };
  }

  function statusClass(status) {
    if (status === "settled") return "status-pill--settled";
    if (status === "pending") return "status-pill--pending";
    return "status-pill--flagged";
  }

  /* Zeigarnik & Goal-Gradient meter update (GPU scaleX only) */
  function updateGoalAndBadges() {
    const total = TRANSACTIONS.length;
    const settled = TRANSACTIONS.filter((t) => t.status === "settled").length;
    const remaining = total - settled;
    pendingBadge.textContent = String(remaining);
    goalRatio.textContent = `${settled} / ${total}`;
    goalFill.style.transform = `scaleX(${Math.max(0.06, settled / total).toFixed(3)})`;
    goalCaption.textContent =
      remaining === 0
        ? "Clôture du jour terminée ✓"
        : `${remaining} écriture${remaining > 1 ? "s" : ""} en attente DAF`;
  }

  function approveTransaction(txId) {
    const tx = TRANSACTIONS.find((t) => t.id === txId);
    if (!tx || tx.status === "settled") return;
    lastAction = { kind: "status", id: tx.id, prevStatus: tx.status, prevLabel: tx.statusLabel };
    tx.status = "settled";
    tx.statusLabel = "Rapproché";
    updateGoalAndBadges();
    renderTable();
    renderApprovalsView();
    showToast(`Écriture ${tx.id} (${tx.entity}) validée.`, true);
  }

  function renderTable() {
    const qRaw = searchInput.value || "";
    const q = normalizePostel(qRaw);
    const filtered = TRANSACTIONS.filter((t) => {
      if (!q) return true;
      const haystack = normalizePostel(
        `${t.entity} ${t.sub} ${t.category} ${t.id} ${t.statusLabel} ${t.account} ${t.amount} ${Math.abs(t.numeric)}`
      );
      return haystack.includes(q);
    });

    if (filtered.length === 0) {
      txTbody.innerHTML = `
        <tr>
          <td colspan="7" style="text-align: center; padding: 28px; color: var(--text-secondary);">
            Aucune écriture ne correspond à « ${qRaw} ».
          </td>
        </tr>
      `;
      return;
    }

    txTbody.innerHTML = filtered.map((t) => `
      <tr data-tx-id="${t.id}" tabindex="0" role="button" aria-label="Inspecter ${t.entity}">
        <td>
          <div class="entity-cell">
            <span class="entity-name">${t.entity}</span>
            <span class="entity-sub mono">${t.id} · ${t.sub}</span>
          </div>
        </td>
        <td>${t.account}</td>
        <td>${t.category}</td>
        <td><span class="status-pill ${statusClass(t.status)}">${t.statusLabel}</span></td>
        <td class="num mono">${t.date}</td>
        <td class="num ${t.positive ? "amount-pos" : "amount-neg"}">${t.amount}</td>
        <td class="num">
          ${t.status !== "settled"
            ? `<button type="button" class="inline-approve mk-press" data-quick-approve="${t.id}">Valider</button>`
            : `<span style="color: var(--text-muted);">—</span>`}
        </td>
      </tr>
    `).join("");

    txTbody.querySelectorAll("[data-quick-approve]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        approveTransaction(btn.getAttribute("data-quick-approve"));
      });
    });

    txTbody.querySelectorAll("tr[data-tx-id]").forEach((row) => {
      const open = () => openDrawer(row.getAttribute("data-tx-id"));
      row.addEventListener("click", open);
      row.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          open();
        }
      });
    });
  }

  function renderApprovalsView() {
    const queue = TRANSACTIONS.filter((t) => t.status !== "settled");
    const banner = document.getElementById("priority-banner");
    const pTitle = document.getElementById("priority-title");
    const pDesc = document.getElementById("priority-desc");
    const pBtn = document.getElementById("priority-approve-btn");

    if (queue.length === 0) {
      banner.classList.add("hidden");
      approvalsTbody.innerHTML = `
        <tr>
          <td colspan="5" style="text-align: center; padding: 36px; color: var(--status-success); font-weight: 600;">
            Toutes les écritures du jour sont validées et rapprochées ✓
          </td>
        </tr>
      `;
      return;
    }

    banner.classList.remove("hidden");
    const top = queue[0];
    pTitle.textContent = `${top.entity} — ${top.amount}`;
    pDesc.textContent = `${top.sub} · Compte ${top.account}`;
    pBtn.onclick = () => approveTransaction(top.id);

    approvalsTbody.innerHTML = queue.map((t) => `
      <tr data-tx-id="${t.id}">
        <td><div class="entity-cell"><span class="entity-name">${t.entity}</span><span class="entity-sub mono">${t.id} · ${t.sub}</span></div></td>
        <td>${t.account}</td>
        <td><span class="status-pill ${statusClass(t.status)}">${t.statusLabel}</span></td>
        <td class="num amount-neg">${t.amount}</td>
        <td class="num"><button type="button" class="inline-approve mk-press" data-quick-approve="${t.id}">Valider</button></td>
      </tr>
    `).join("");

    approvalsTbody.querySelectorAll("[data-quick-approve]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        approveTransaction(btn.getAttribute("data-quick-approve"));
      });
    });
  }

  /* =========================================================================
     SIGNATURE MOTION : DEPTH VIEW TRANSITIONS (Atomic + Double-Click Safe)
     ========================================================================= */
  const SECTIONS = {
    overview: document.getElementById("view-live"),
    accounts: document.getElementById("view-accounts"),
    runway: document.getElementById("view-runway"),
    approvals: document.getElementById("view-approvals"),
    loading: document.getElementById("view-loading"),
    empty: document.getElementById("view-empty"),
    error: document.getElementById("view-error")
  };

  function applyVisibleSection(sectionKey) {
    Object.entries(SECTIONS).forEach(([k, el]) => {
      el.classList.toggle("hidden", k !== sectionKey);
    });
  }

  function navigateTo(nextNav) {
    if (!VIEW_LABELS[nextNav]) return;
    if (nextNav === currentNav && currentDiagState === "live") return;

    const update = () => {
      currentNav = nextNav;
      currentDiagState = "live";
      breadcrumbView.textContent = VIEW_LABELS[nextNav];
      document.querySelectorAll("[data-nav]").forEach((btn) => {
        btn.setAttribute("aria-current", btn.dataset.nav === nextNav ? "page" : "false");
      });
      document.querySelectorAll(".state-pill").forEach((btn) => {
        btn.setAttribute("aria-pressed", String(btn.dataset.state === "live"));
      });
      if (nextNav === "approvals") renderApprovalsView();
      applyVisibleSection(nextNav);
    };

    if (window.DMotion) {
      window.DMotion.transition(update, { type: "depth" });
    } else {
      update();
    }
  }

  function setDiagState(nextState) {
    currentDiagState = nextState;
    document.querySelectorAll(".state-pill").forEach((btn) => {
      btn.setAttribute("aria-pressed", String(btn.dataset.state === nextState));
    });
    if (nextState === "live") {
      applyVisibleSection(currentNav);
    } else {
      applyVisibleSection(nextState);
    }
  }

  /* =========================================================================
     RUNWAY SIMULATOR (Doherty < 16ms)
     ========================================================================= */
  const simBurn = document.getElementById("sim-burn");
  const simRev = document.getElementById("sim-rev");
  function updateSimulator() {
    const burn = Number(simBurn.value);
    const rev = Number(simRev.value);
    const netBurn = burn - rev;
    const cashAvailable = 4284650 - 1200000;
    document.getElementById("sim-burn-val").textContent = formatEUR(burn);
    document.getElementById("sim-rev-val").textContent = formatEUR(rev);
    const outEl = document.getElementById("sim-runway-out");
    const netEl = document.getElementById("sim-netburn-out");
    const verdict = document.getElementById("sim-verdict");

    if (netBurn <= 0) {
      outEl.textContent = "Autofinancé ∞";
      netEl.textContent = `+${formatEUR(Math.abs(netBurn))}`;
      verdict.textContent = "Cashflow positif : la trésorerie progresse chaque mois sans entamer la réserve.";
    } else {
      const months = cashAvailable / netBurn;
      outEl.textContent = `${months.toFixed(1).replace(".", ",")} mois`;
      netEl.textContent = `-${formatEUR(netBurn)}`;
      verdict.textContent =
        months >= 18
          ? "Confortable : au-dessus du plancher comité de 18 mois."
          : "Vigilance : sous le seuil statutaire de 18 mois, plan d'ajustement recommandé.";
    }
  }
  simBurn.addEventListener("input", updateSimulator);
  simRev.addEventListener("input", updateSimulator);

  /* =========================================================================
     DRAWERS, TESLER SEPA FORM, COMMAND PALETTE & TOAST
     ========================================================================= */
  const scrim = document.getElementById("overlay-scrim");
  const drawer = document.getElementById("tx-drawer");
  const sepaDrawer = document.getElementById("sepa-drawer");
  const cmdModal = document.getElementById("cmd-modal");
  const cmdInput = document.getElementById("cmd-input");
  const toast = document.getElementById("toast");
  const toastMsg = document.getElementById("toast-msg");

  function closeOverlays() {
    scrim.classList.remove("is-open");
    drawer.classList.remove("is-open");
    drawer.setAttribute("aria-hidden", "true");
    sepaDrawer.classList.remove("is-open");
    sepaDrawer.setAttribute("aria-hidden", "true");
    cmdModal.classList.remove("is-open");
  }

  function openDrawer(txId) {
    const tx = TRANSACTIONS.find((t) => t.id === txId);
    if (!tx) return;
    closeOverlays();
    selectedTxId = tx.id;
    document.getElementById("drawer-ref").textContent = tx.id;
    document.getElementById("drawer-entity").textContent = tx.entity;
    document.getElementById("drawer-category").textContent = `${tx.category} — ${tx.sub}`;
    document.getElementById("drawer-amount").textContent = tx.amount;
    document.getElementById("drawer-account").textContent = tx.account;
    document.getElementById("drawer-date").textContent = tx.date;
    document.getElementById("drawer-status").textContent = tx.statusLabel;

    const approveBtn = document.getElementById("drawer-approve-btn");
    approveBtn.textContent = tx.status === "settled" ? "Déjà rapproché ✓" : "Valider & Rapprocher";

    scrim.classList.add("is-open");
    drawer.classList.add("is-open");
    drawer.setAttribute("aria-hidden", "false");
  }

  function openSepaDrawer() {
    closeOverlays();
    scrim.classList.add("is-open");
    sepaDrawer.classList.add("is-open");
    sepaDrawer.setAttribute("aria-hidden", "false");
  }

  function showToast(message, canUndo = true) {
    toastMsg.textContent = message;
    document.getElementById("toast-undo-btn").style.display = canUndo ? "inline" : "none";
    toast.classList.add("is-visible");
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove("is-visible"), 5000);
  }

  function toggleTheme() {
    const root = document.documentElement;
    if (root.getAttribute("data-theme") === "light") {
      root.removeAttribute("data-theme");
    } else {
      root.setAttribute("data-theme", "light");
    }
  }

  function openCmdPalette() {
    closeOverlays();
    scrim.classList.add("is-open");
    cmdModal.classList.add("is-open");
    cmdInput.value = "";
    setTimeout(() => cmdInput.focus(), 40);
  }

  /* Tesler auto-threshold hint on SEPA amount */
  const sepaAmountInput = document.getElementById("sepa-amount");
  const sepaHint = document.getElementById("sepa-threshold-hint");
  sepaAmountInput.addEventListener("input", () => {
    const val = parsePostelAmount(sepaAmountInput.value);
    sepaHint.textContent =
      val > 50000
        ? `Montant ${formatEUR(val)} > 50 000 € : double signature DAF activée automatiquement.`
        : `Montant ${formatEUR(val)} : exécution SEPA Instant en signature simple.`;
  });

  document.getElementById("sepa-form").addEventListener("submit", (e) => {
    e.preventDefault();
    const val = parsePostelAmount(sepaAmountInput.value);
    const to = document.getElementById("sepa-to").value.trim() || "Bénéficiaire SEPA";
    const from = document.getElementById("sepa-from").value;
    if (val <= 0) return;

    const newId = `TRX-${9483 + TRANSACTIONS.length}`;
    const formatted = `-${new Intl.NumberFormat("fr-FR", { minimumFractionDigits: 2 }).format(val)} €`;
    const newTx = {
      id: newId,
      entity: to,
      sub: "Ordre SEPA Instant · Circuit DAF",
      account: from,
      category: "Arbitrage Trésorerie",
      status: val > 50000 ? "pending" : "settled",
      statusLabel: val > 50000 ? "À valider (DAF)" : "Rapproché",
      date: "26 déc. 2026",
      amount: formatted,
      numeric: -val,
      positive: false
    };
    TRANSACTIONS.unshift(newTx);
    lastAction = { kind: "added", id: newId };
    updateGoalAndBadges();
    renderTable();
    renderApprovalsView();
    closeOverlays();
    showToast(`Virement ${formatEUR(val)} vers ${to} créé.`, true);
  });

  /* Wire Navigation & Events */
  document.querySelectorAll("[data-nav]").forEach((btn) => {
    btn.addEventListener("click", () => navigateTo(btn.dataset.nav));
  });

  document.querySelectorAll(".period-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      currentPeriod = btn.dataset.period;
      document.querySelectorAll(".period-btn").forEach((b) => {
        b.setAttribute("aria-selected", String(b === btn));
      });
      if (currentDiagState !== "live") setDiagState("live");
      renderKPIs();
      renderChart();
    });
  });

  document.querySelectorAll(".state-pill").forEach((btn) => {
    btn.addEventListener("click", () => setDiagState(btn.dataset.state));
  });

  document.querySelectorAll("[data-restore-live]").forEach((btn) => {
    btn.addEventListener("click", () => {
      setDiagState("live");
      showToast("Flux bancaires synchronisés.", false);
    });
  });

  document.querySelectorAll("[data-open-sepa]").forEach((btn) => {
    btn.addEventListener("click", openSepaDrawer);
  });

  searchInput.addEventListener("input", renderTable);
  document.getElementById("theme-toggle-btn").addEventListener("click", toggleTheme);
  document.getElementById("open-cmd-btn").addEventListener("click", openCmdPalette);
  document.getElementById("new-transfer-btn").addEventListener("click", openSepaDrawer);
  scrim.addEventListener("click", closeOverlays);
  document.getElementById("close-drawer-btn").addEventListener("click", closeOverlays);
  document.getElementById("close-sepa-btn").addEventListener("click", closeOverlays);
  document.getElementById("cancel-sepa-btn").addEventListener("click", closeOverlays);

  document.getElementById("drawer-approve-btn").addEventListener("click", () => {
    approveTransaction(selectedTxId);
    closeOverlays();
  });

  document.getElementById("drawer-flag-btn").addEventListener("click", () => {
    const tx = TRANSACTIONS.find((t) => t.id === selectedTxId);
    if (!tx) return;
    lastAction = { kind: "status", id: tx.id, prevStatus: tx.status, prevLabel: tx.statusLabel };
    tx.status = "flagged";
    tx.statusLabel = "Écart signalé";
    updateGoalAndBadges();
    renderTable();
    renderApprovalsView();
    closeOverlays();
    showToast(`Écart signalé sur ${tx.id}.`, true);
  });

  document.getElementById("toast-undo-btn").addEventListener("click", () => {
    if (!lastAction) return;
    if (lastAction.kind === "status") {
      const tx = TRANSACTIONS.find((t) => t.id === lastAction.id);
      if (tx) {
        tx.status = lastAction.prevStatus;
        tx.statusLabel = lastAction.prevLabel;
      }
    } else if (lastAction.kind === "added") {
      const idx = TRANSACTIONS.findIndex((t) => t.id === lastAction.id);
      if (idx >= 0) TRANSACTIONS.splice(idx, 1);
    }
    lastAction = null;
    updateGoalAndBadges();
    renderTable();
    renderApprovalsView();
    toast.classList.remove("is-visible");
  });

  document.getElementById("export-csv-btn").addEventListener("click", () => {
    showToast(`Export FEC / CSV généré (${TRANSACTIONS.length} écritures).`, false);
  });

  document.querySelectorAll(".cmd-action").forEach((btn) => {
    btn.addEventListener("click", () => {
      const cmd = btn.dataset.cmd;
      closeOverlays();
      if (cmd === "nav-overview") navigateTo("overview");
      if (cmd === "nav-accounts") navigateTo("accounts");
      if (cmd === "nav-runway") navigateTo("runway");
      if (cmd === "nav-approvals") navigateTo("approvals");
      if (cmd === "toggle-theme") toggleTheme();
      if (cmd === "open-sepa") openSepaDrawer();
    });
  });

  window.addEventListener("keydown", (e) => {
    const typing = ["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement?.tagName);
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      if (cmdModal.classList.contains("is-open")) closeOverlays();
      else openCmdPalette();
    } else if (e.key === "Escape") {
      closeOverlays();
    } else if (!typing && e.key === "/") {
      e.preventDefault();
      if (currentNav !== "overview") navigateTo("overview");
      searchInput.focus();
    } else if (!typing && !e.metaKey && !e.ctrlKey && !e.altKey) {
      if (e.key === "1") navigateTo("overview");
      if (e.key === "2") navigateTo("accounts");
      if (e.key === "3") navigateTo("runway");
      if (e.key === "4") navigateTo("approvals");
    }
  });

  /* Hydrate interactive handlers on top of pre-rendered DOM */
  renderKPIs();
  renderChart();
  updateGoalAndBadges();
  renderTable();
  renderApprovalsView();
  updateSimulator();
})();
