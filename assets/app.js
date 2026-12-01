(() => {
  "use strict";

  const DATA = window.PROTOCOL_ATLAS_DATA;
  if (!DATA) return;

  const STORAGE_STUDIED = "protocol-atlas:studied";
  const STORAGE_THEME = "protocol-atlas:theme";

  const protoMap = new Map(DATA.protocols.map((p) => [p.id, p]));
  const domainMap = new Map(DATA.domains.map((d) => [d.id, d]));
  const osiMap = new Map(DATA.osiLayers.map((l) => [l.layer, l]));
  const glossaryMap = new Map(DATA.glossary.map((g) => [g.id, g]));

  const SECURITY_META = {
    encrypted: { label: "Защищён", cls: "badge-sec-encrypted" },
    optional: { label: "TLS опционально", cls: "badge-sec-optional" },
    plaintext: { label: "Открытый текст", cls: "badge-sec-plaintext" },
    infra: { label: "Базовый слой", cls: "badge-sec-infra" },
  };

  const REL_LABELS = {
    runs_over: "Работает поверх",
    secures: "Защищает",
    uses: "Использует",
    compares: "Альтернатива / эволюция",
  };

  const state = {
    view: "catalog",
    domain: "all",
    layer: "all",
    security: "all",
    search: "",
    studied: loadStudied(),
    activeProtocol: null,
    activeStepIdx: 0,
    showAllSteps: false,
    graphSelected: "https",
    graphHover: null,
    graphDomain: "all",
    graphRelTypes: new Set(["runs_over", "secures", "uses", "compares"]),
    comparePreset: DATA.comparisons[0].id,
    compareSlots: [...DATA.comparisons[0].protocols],
    glossaryQuery: "",
    spotlightIdx: 0,
    spotlightItems: [],
  };

  function loadStudied() {
    try {
      const raw = localStorage.getItem(STORAGE_STUDIED);
      const arr = raw ? JSON.parse(raw) : [];
      return new Set(Array.isArray(arr) ? arr : []);
    } catch {
      return new Set();
    }
  }

  function saveStudied() {
    try {
      localStorage.setItem(STORAGE_STUDIED, JSON.stringify([...state.studied]));
    } catch {
      // ignore storage errors
    }
  }

  function esc(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function toggleStudied(pid) {
    if (state.studied.has(pid)) state.studied.delete(pid);
    else state.studied.add(pid);
    saveStudied();
    updateProgressUI();
    renderCatalog();
    renderLearningPaths();
    if (state.activeProtocol === pid) {
      updateDrawerStudyButton(pid);
    }
  }

  function updateProgressUI() {
    const el = document.getElementById("progress-label");
    if (el) el.textContent = `${state.studied.size} / ${DATA.protocols.length}`;
  }

  /* ========================================================================
     Navigation & Theme
     ======================================================================== */

  function setView(viewName) {
    state.view = viewName;
    document.querySelectorAll(".nav-tab").forEach((btn) => {
      btn.classList.toggle("is-active", btn.dataset.view === viewName);
    });
    document.querySelectorAll(".view-section").forEach((sec) => {
      sec.classList.toggle("is-active", sec.id === `view-${viewName}`);
    });
    if (viewName === "graph") {
      renderGraph();
    }
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function initNavigation() {
    document.querySelectorAll(".nav-tab").forEach((btn) => {
      btn.addEventListener("click", () => setView(btn.dataset.view));
    });
    document.getElementById("brand-link").addEventListener("click", (e) => {
      e.preventDefault();
      setView("catalog");
    });

    document.getElementById("theme-toggle").addEventListener("click", () => {
      const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      document.documentElement.dataset.theme = next;
      try {
        localStorage.setItem(STORAGE_THEME, next);
      } catch {
        // ignore
      }
    });
  }

  /* ========================================================================
     View 1: Catalog
     ======================================================================== */

  function renderHeroStats() {
    const m = DATA.meta;
    const stats = [
      { value: m.protocolCount, label: "сетевых протоколов" },
      { value: m.domainCount, label: "тематических разделов" },
      { value: m.stepCount, label: "пошаговых разборов" },
      { value: m.relationCount, label: "связей в графе знаний" },
    ];
    document.getElementById("hero-stats").innerHTML = stats
      .map(
        (s) => `
      <div class="stat-tile">
        <strong>${s.value}</strong>
        <span>${s.label}</span>
      </div>`
      )
      .join("");
  }

  function renderDomainPills() {
    const container = document.getElementById("domain-pills");
    const pills = [
      `<button class="domain-pill ${state.domain === "all" ? "is-active" : ""}" data-domain="all" type="button">
        <span>Все разделы</span>
        <span class="pill-count">${DATA.protocols.length}</span>
      </button>`,
      ...DATA.domains.map(
        (d) => `
      <button class="domain-pill ${state.domain === d.id ? "is-active" : ""}" data-domain="${d.id}" type="button">
        <span class="pill-dot" style="background:${d.accent}"></span>
        <span>${esc(d.shortName)}</span>
        <span class="pill-count">${d.protocols.length}</span>
      </button>`
      ),
    ];
    container.innerHTML = pills.join("");
    container.querySelectorAll(".domain-pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.domain = btn.dataset.domain;
        renderDomainPills();
        renderCatalog();
      });
    });
  }

  function matchesFilters(p) {
    if (state.domain !== "all" && p.domain !== state.domain) return false;
    if (state.layer !== "all" && String(p.layer) !== state.layer) return false;
    if (state.security !== "all" && p.security !== state.security) return false;
    if (state.search.trim()) {
      const q = state.search.trim().toLowerCase();
      const hay = [
        p.name,
        p.id,
        p.title,
        p.full,
        p.description,
        p.ports,
        p.transport,
        p.rfc,
        ...p.facts.flat(),
      ]
        .join(" ")
        .toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  }

  function renderCatalog() {
    const host = document.getElementById("catalog-content");
    const filtered = DATA.protocols.filter(matchesFilters);

    if (!filtered.length) {
      host.innerHTML = `
        <div class="empty-state">
          <h3>Ничего не найдено</h3>
          <p>Попробуйте сбросить фильтры или изменить поисковый запрос.</p>
        </div>`;
      return;
    }

    const byDomain = new Map();
    for (const p of filtered) {
      if (!byDomain.has(p.domain)) byDomain.set(p.domain, []);
      byDomain.get(p.domain).push(p);
    }

    const html = DATA.domains
      .filter((d) => byDomain.has(d.id))
      .map((d) => {
        const list = byDomain.get(d.id);
        return `
        <section class="domain-block" style="--domain-accent:${d.accent}">
          <div class="domain-block-head">
            <div>
              <h3>${String(d.order).padStart(2, "0")}. ${esc(d.name)}</h3>
              <p>${esc(d.description)}</p>
            </div>
            <span class="domain-count-badge">${list.length} ${pluralProto(list.length)}</span>
          </div>
          <div class="cards-grid">
            ${list.map((p) => renderProtocolCard(p, d)).join("")}
          </div>
        </section>`;
      })
      .join("");

    host.innerHTML = html;
    host.querySelectorAll(".proto-card").forEach((card) => {
      card.addEventListener("click", () => openProtocolDrawer(card.dataset.pid));
    });
  }

  function pluralProto(n) {
    const m10 = n % 10;
    const m100 = n % 100;
    if (m10 === 1 && m100 !== 11) return "протокол";
    if (m10 >= 2 && m10 <= 4 && (m100 < 12 || m100 > 14)) return "протокола";
    return "протоколов";
  }

  function renderProtocolCard(p, domain) {
    const sec = SECURITY_META[p.security] || SECURITY_META.infra;
    const studied = state.studied.has(p.id);
    return `
      <button class="proto-card ${studied ? "is-studied" : ""}" data-pid="${p.id}" type="button" style="--domain-accent:${domain.accent}">
        <div class="proto-card-top">
          <div class="proto-card-badges">
            <span class="badge badge-layer">L${p.layer}</span>
            <span class="badge ${sec.cls}">${sec.label}</span>
          </div>
          ${
            studied
              ? `<span class="studied-mark" title="Изучено">
                   <svg viewBox="0 0 12 12" width="12" height="12" fill="none" stroke="currentColor" stroke-width="2.2">
                     <path d="M2 6.2L4.7 9 10 3.2" stroke-linecap="round" stroke-linejoin="round"/>
                   </svg>
                 </span>`
              : ""
          }
        </div>
        <div class="proto-card-title">
          <strong>${esc(p.name)}</strong>
          <span>${esc(p.title)}</span>
        </div>
        <p class="proto-card-desc">${esc(p.description)}</p>
        <div class="proto-card-foot">
          <span class="mono-chip">${esc(p.ports)}</span>
          <span>${p.steps.length} шагов</span>
        </div>
      </button>`;
  }

  function initCatalogControls() {
    document.getElementById("catalog-search").addEventListener("input", (e) => {
      state.search = e.target.value;
      renderCatalog();
    });
    document.getElementById("filter-layer").addEventListener("change", (e) => {
      state.layer = e.target.value;
      renderCatalog();
    });
    document.getElementById("filter-security").addEventListener("change", (e) => {
      state.security = e.target.value;
      renderCatalog();
    });
  }

  /* ========================================================================
     View 2: OSI Stack & Click Journey
     ======================================================================== */

  function renderOSIView() {
    const stackEl = document.getElementById("osi-stack");
    stackEl.innerHTML = DATA.osiLayers
      .map((l) => {
        const protos = DATA.protocols.filter((p) => p.layer === l.layer);
        return `
        <div class="osi-row" style="--layer-color:${l.color}">
          <div class="osi-row-meta">
            <span class="osi-layer-num">Уровень ${l.layer}</span>
            <strong>${esc(l.name)}</strong>
            <span style="font-size:12.5px;color:var(--text-muted)">${esc(l.enName)}</span>
            <span class="osi-pdu">PDU: ${esc(l.pdu)}</span>
          </div>
          <div class="osi-row-body">
            <p>${esc(l.role)}</p>
            ${
              protos.length
                ? `<div class="osi-proto-chips">
                    ${protos
                      .map(
                        (p) => `
                      <button class="proto-chip-btn" data-pid="${p.id}" type="button">
                        <span>${esc(p.name)}</span>
                        <small>${esc(p.title)}</small>
                      </button>`
                      )
                      .join("")}
                   </div>`
                : `<span style="font-size:13px;color:var(--text-muted);font-style:italic">
                    Физическая среда (витая пара, оптоволокно, радиоволны) — фундамент для Ethernet и Wi-Fi.
                   </span>`
            }
          </div>
        </div>`;
      })
      .join("");

    stackEl.querySelectorAll(".proto-chip-btn").forEach((btn) => {
      btn.addEventListener("click", () => openProtocolDrawer(btn.dataset.pid));
    });

    const journey = [
      { pid: "wifi", step: "01 · L2", text: "Устройство подключается к точке доступа Wi-Fi и согласует радиоключи." },
      { pid: "dhcp", step: "02 · L7", text: "Получает локальный IP-адрес, маску подсети, шлюз и адрес DNS-сервера." },
      { pid: "dns", step: "03 · L7", text: "Превращает имя www.example.com в IP-адрес 203.0.113.10." },
      { pid: "ip", step: "04 · L3", text: "Маршрутизирует пакеты через NAT и транзитные узлы к серверу." },
      { pid: "tcp", step: "05 · L4", text: "Тройным рукопожатием (SYN → SYN-ACK → ACK) открывает надёжный канал." },
      { pid: "tls", step: "06 · L6", text: "Проверяет сертификат сервера и договаривается о ключах шифрования TLS 1.3." },
      { pid: "https", step: "07 · L7", text: "Отправляет зашифрованный GET-запрос и получает HTML-страницу." },
    ];

    const jEl = document.getElementById("journey-steps");
    jEl.innerHTML = journey
      .map((j) => {
        const p = protoMap.get(j.pid);
        return `
        <button class="journey-step" data-pid="${j.pid}" type="button">
          <div class="journey-step-num">${j.step}</div>
          <strong>${esc(p.name)}</strong>
          <span>${esc(j.text)}</span>
        </button>`;
      })
      .join("");

    jEl.querySelectorAll(".journey-step").forEach((btn) => {
      btn.addEventListener("click", () => openProtocolDrawer(btn.dataset.pid));
    });
  }

  /* ========================================================================
     View 3: Interactive SVG Relationship Graph
     ======================================================================== */

  const GRAPH_TIERS = [
    {
      label: "L7 · ВЕБ, ПРОКСИ, МЕДИА И МАРШРУТЫ",
      y: 72,
      nodes: ["portal", "http", "https", "websocket", "proxy", "reverse", "webrtc", "sip", "rtsp", "rtmp", "bgp"],
    },
    {
      label: "L7 · ИМЕНА, ПОЧТА, ФАЙЛЫ И OT",
      y: 196,
      nodes: ["dns", "doh", "dnssec", "dhcp", "ntp", "smtp", "pop3", "imap", "ftp", "smb", "ssh", "modbus"],
    },
    {
      label: "L5–L6 · ШИФРОВАНИЕ И СЕАНСЫ",
      y: 320,
      nodes: ["tls", "socks"],
    },
    {
      label: "L4 · ТРАНСПОРТНЫЙ УРОВЕНЬ",
      y: 444,
      nodes: ["quic", "tcp", "udp"],
    },
    {
      label: "L3 · СЕТЕВОЙ УРОВЕНЬ И VPN",
      y: 568,
      nodes: ["wireguard", "ipsec", "ip", "ipv6", "icmp", "igmp"],
    },
    {
      label: "L2 · КАНАЛЬНЫЙ УРОВЕНЬ И ДОСТУП",
      y: 682,
      nodes: ["ethernet", "pppoe", "wifi", "wpa3", "radius"],
    },
  ];

  function computeGraphPositions() {
    const W = 1120;
    const padX = 58;
    const pos = new Map();
    for (const tier of GRAPH_TIERS) {
      const count = tier.nodes.length;
      const usable = W - padX * 2;
      const step = count > 1 ? usable / (count - 1) : 0;
      tier.nodes.forEach((pid, idx) => {
        const x = count === 1 ? W / 2 : count <= 3 ? W / 2 + (idx - (count - 1) / 2) * 240 : padX + idx * step;
        pos.set(pid, { x, y: tier.y });
      });
    }
    return pos;
  }

  function initGraphControls() {
    const sel = document.getElementById("graph-domain-filter");
    DATA.domains.forEach((d) => {
      const opt = document.createElement("option");
      opt.value = d.id;
      opt.textContent = d.shortName;
      sel.appendChild(opt);
    });
    sel.addEventListener("change", (e) => {
      state.graphDomain = e.target.value;
      renderGraph();
    });

    document.querySelectorAll("#graph-filters .legend-chip").forEach((btn) => {
      btn.addEventListener("click", () => {
        const rel = btn.dataset.rel;
        if (state.graphRelTypes.has(rel)) {
          if (state.graphRelTypes.size > 1) state.graphRelTypes.delete(rel);
        } else {
          state.graphRelTypes.add(rel);
        }
        btn.classList.toggle("is-active", state.graphRelTypes.has(rel));
        renderGraph();
      });
    });

    document.getElementById("graph-reset").addEventListener("click", () => {
      state.graphSelected = null;
      state.graphHover = null;
      state.graphDomain = "all";
      document.getElementById("graph-domain-filter").value = "all";
      renderGraph();
    });
  }

  function renderGraph() {
    const svg = document.getElementById("protocol-graph");
    if (!svg) return;
    const pos = computeGraphPositions();
    const focusId = state.graphHover || state.graphSelected;

    const visibleEdges = DATA.relations.filter((r) => state.graphRelTypes.has(r.type));
    const connectedSet = new Set();
    if (focusId) {
      connectedSet.add(focusId);
      for (const r of visibleEdges) {
        if (r.from === focusId || r.to === focusId) {
          connectedSet.add(r.from);
          connectedSet.add(r.to);
        }
      }
    }

    const parts = [];

    // Arrowhead markers
    parts.push(`<defs>
      <marker id="arr-runs_over" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
        <path d="M0 1.5 L8 5 L0 8.5 z" fill="var(--rel-runs)" />
      </marker>
      <marker id="arr-secures" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
        <path d="M0 1.5 L8 5 L0 8.5 z" fill="var(--rel-secures)" />
      </marker>
      <marker id="arr-uses" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
        <path d="M0 1.5 L8 5 L0 8.5 z" fill="var(--rel-uses)" />
      </marker>
      <marker id="arr-compares" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
        <path d="M0 1.5 L8 5 L0 8.5 z" fill="var(--rel-compares)" />
      </marker>
    </defs>`);

    // Tier background bands
    GRAPH_TIERS.forEach((tier) => {
      const bandY = tier.y - 46;
      const bandH = 88;
      parts.push(`<rect class="graph-tier-band" x="10" y="${bandY}" width="1100" height="${bandH}" rx="14" />`);
      parts.push(`<text class="graph-tier-label" x="24" y="${bandY + 18}">${esc(tier.label)}</text>`);
    });

    // Edges
    for (const r of visibleEdges) {
      const a = pos.get(r.from);
      const b = pos.get(r.to);
      if (!a || !b) continue;

      const isHit = focusId && (r.from === focusId || r.to === focusId);
      const domainHit =
        state.graphDomain !== "all" &&
        (protoMap.get(r.from).domain === state.graphDomain || protoMap.get(r.to).domain === state.graphDomain);

      let cls = `graph-edge type-${r.type}`;
      if (focusId) {
        cls += isHit ? " is-highlighted" : " is-dimmed";
      } else if (state.graphDomain !== "all") {
        cls += domainHit ? " is-highlighted" : " is-dimmed";
      }

      // Compute gentle curve so same-row edges arc gracefully
      let dPath;
      if (Math.abs(a.y - b.y) < 5) {
        const midX = (a.x + b.x) / 2;
        const arc = Math.min(46, Math.max(22, Math.abs(a.x - b.x) * 0.16));
        dPath = `M ${a.x} ${a.y - 16} Q ${midX} ${a.y - 16 - arc} ${b.x} ${b.y - 16}`;
      } else {
        const yStart = a.y < b.y ? a.y + 16 : a.y - 16;
        const yEnd = a.y < b.y ? b.y - 18 : b.y + 18;
        const ctrlY = (yStart + yEnd) / 2;
        dPath = `M ${a.x} ${yStart} C ${a.x} ${ctrlY}, ${b.x} ${ctrlY}, ${b.x} ${yEnd}`;
      }

      const marker = isHit ? `marker-end="url(#arr-${r.type})"` : "";
      parts.push(`<path class="${cls}" d="${dPath}" ${marker} />`);
    }

    // Nodes
    for (const p of DATA.protocols) {
      const pt = pos.get(p.id);
      if (!pt) continue;
      const dom = domainMap.get(p.domain);
      const shortLabel = p.name.length > 12 ? p.name.replace("DNS over HTTPS", "DoH").replace("Captive Portal", "Portal").replace("Reverse Proxy", "Rev. Proxy").replace("HTTP Proxy", "HTTP Proxy") : p.name;
      const boxW = Math.max(76, Math.min(98, shortLabel.length * 7.6 + 24));
      const boxH = 32;

      let nCls = "graph-node";
      if (p.id === state.graphSelected) nCls += " is-selected";
      if (focusId && !connectedSet.has(p.id)) nCls += " is-dimmed";
      else if (!focusId && state.graphDomain !== "all" && p.domain !== state.graphDomain) nCls += " is-dimmed";

      parts.push(`
        <g class="${nCls}" data-pid="${p.id}" transform="translate(${pt.x}, ${pt.y})">
          <rect x="${-boxW / 2}" y="${-boxH / 2}" width="${boxW}" height="${boxH}" rx="10" style="stroke:${p.id === focusId ? dom.accent : ""}" />
          <circle cx="${-boxW / 2 + 11}" cy="0" r="3.8" fill="${dom.accent}" />
          <text x="5" y="4" text-anchor="middle">${esc(shortLabel)}</text>
        </g>`);
    }

    svg.innerHTML = parts.join("");

    svg.querySelectorAll(".graph-node").forEach((node) => {
      const pid = node.dataset.pid;
      node.addEventListener("click", () => {
        state.graphSelected = pid;
        renderGraph();
      });
      node.addEventListener("dblclick", () => openProtocolDrawer(pid));
    });

    renderGraphInspector(focusId || state.graphSelected);
  }

  function renderGraphInspector(pid) {
    const el = document.getElementById("graph-inspector");
    if (!pid || !protoMap.has(pid)) {
      el.innerHTML = `
        <h3 class="inspector-title">Выберите протокол</h3>
        <p class="inspector-sub">
          Нажмите на любой узел на схеме слева, чтобы изучить его прямые зависимости, средства защиты и альтернативы.
          Двойной клик сразу откроет полную карточку протокола.
        </p>
        <div class="inspector-group-label">Попробуйте начать с ключевых узлов</div>
        ${["https", "tcp", "ip", "dns", "tls", "wireguard"]
          .map((id) => {
            const pr = protoMap.get(id);
            return `<button class="inspector-rel-item" data-focus="${id}" type="button">
              <div class="inspector-rel-head"><strong>${esc(pr.name)}</strong><span class="rel-pill">L${pr.layer}</span></div>
              <p>${esc(pr.title)}</p>
            </button>`;
          })
          .join("")}`;
      el.querySelectorAll("[data-focus]").forEach((b) =>
        b.addEventListener("click", () => {
          state.graphSelected = b.dataset.focus;
          renderGraph();
        })
      );
      return;
    }

    const p = protoMap.get(pid);
    const dom = domainMap.get(p.domain);
    const outgoing = DATA.relations.filter((r) => r.from === pid && state.graphRelTypes.has(r.type));
    const incoming = DATA.relations.filter((r) => r.to === pid && state.graphRelTypes.has(r.type));

    el.innerHTML = `
      <div style="display:flex;align-items:center;gap:6px;margin-bottom:8px;flex-wrap:wrap">
        <span class="badge badge-layer">L${p.layer}</span>
        <span class="badge" style="background:${dom.accentSoft};color:${dom.accent}">${esc(dom.shortName)}</span>
      </div>
      <h3 class="inspector-title">${esc(p.name)}</h3>
      <p class="inspector-sub">${esc(p.title)} · <code>${esc(p.ports)}</code></p>
      <button class="btn-primary" id="inspector-open-drawer" type="button">Открыть полную карточку →</button>

      ${
        outgoing.length
          ? `<div class="inspector-group-label">На что опирается / с чем связан (${outgoing.length})</div>
             ${outgoing
               .map((r) => {
                 const t = protoMap.get(r.to);
                 return `<button class="inspector-rel-item" data-focus="${t.id}" type="button">
                   <div class="inspector-rel-head">
                     <strong>→ ${esc(t.name)}</strong>
                     <span class="rel-pill">${REL_LABELS[r.type]}</span>
                   </div>
                   <p>${esc(r.label)}</p>
                 </button>`;
               })
               .join("")}`
          : ""
      }

      ${
        incoming.length
          ? `<div class="inspector-group-label">Кто использует / дополняет (${incoming.length})</div>
             ${incoming
               .map((r) => {
                 const s = protoMap.get(r.from);
                 return `<button class="inspector-rel-item" data-focus="${s.id}" type="button">
                   <div class="inspector-rel-head">
                     <strong>← ${esc(s.name)}</strong>
                     <span class="rel-pill">${REL_LABELS[r.type]}</span>
                   </div>
                   <p>${esc(r.label)}</p>
                 </button>`;
               })
               .join("")}`
          : ""
      }
    `;

    document.getElementById("inspector-open-drawer").addEventListener("click", () => openProtocolDrawer(pid));
    el.querySelectorAll("[data-focus]").forEach((b) =>
      b.addEventListener("click", () => {
        state.graphSelected = b.dataset.focus;
        renderGraph();
      })
    );
  }

  /* ========================================================================
     View 4: Comparison Lab
     ======================================================================== */

  function initCompareView() {
    const slotIds = ["cmp-slot-0", "cmp-slot-1", "cmp-slot-2"];
    const sorted = [...DATA.protocols].sort((a, b) => a.name.localeCompare(b.name));

    slotIds.forEach((id, idx) => {
      const sel = document.getElementById(id);
      const options = [];
      if (idx === 2) options.push(`<option value="">— Не выбран —</option>`);
      sorted.forEach((p) => {
        options.push(`<option value="${p.id}">${esc(p.name)} — ${esc(p.title)}</option>`);
      });
      sel.innerHTML = options.join("");
      sel.addEventListener("change", () => {
        const chosen = slotIds.map((sid) => document.getElementById(sid).value).filter(Boolean);
        state.comparePreset = null;
        state.compareSlots = chosen;
        renderCompareView();
      });
    });

    renderCompareView();
  }

  function renderCompareView() {
    const presetsEl = document.getElementById("compare-presets");
    presetsEl.innerHTML = DATA.comparisons
      .map(
        (c) => `
      <button class="preset-card ${state.comparePreset === c.id ? "is-active" : ""}" data-preset="${c.id}" type="button">
        <strong>${esc(c.title)}</strong>
        <span>${esc(c.subtitle)}</span>
      </button>`
      )
      .join("");

    presetsEl.querySelectorAll(".preset-card").forEach((btn) => {
      btn.addEventListener("click", () => {
        const found = DATA.comparisons.find((c) => c.id === btn.dataset.preset);
        if (!found) return;
        state.comparePreset = found.id;
        state.compareSlots = [...found.protocols];
        renderCompareView();
      });
    });

    // Sync dropdowns
    ["cmp-slot-0", "cmp-slot-1", "cmp-slot-2"].forEach((id, idx) => {
      const sel = document.getElementById(id);
      if (sel) sel.value = state.compareSlots[idx] || "";
    });

    const activePreset = DATA.comparisons.find((c) => c.id === state.comparePreset);
    const takeawayEl = document.getElementById("compare-takeaway");
    if (activePreset) {
      takeawayEl.style.display = "block";
      takeawayEl.innerHTML = `<strong>Главный вывод:</strong> ${esc(activePreset.takeaway)}`;
    } else {
      takeawayEl.style.display = "none";
    }

    const protos = state.compareSlots.map((id) => protoMap.get(id)).filter(Boolean);
    const rows = [
      { label: "Уровень OSI", fn: (p) => `L${p.layer} — ${osiMap.get(p.layer).name}` },
      { label: "Раздел", fn: (p) => domainMap.get(p.domain).shortName },
      { label: "Порты / идентификатор", fn: (p) => `<code>${esc(p.ports)}</code>`, html: true },
      { label: "Транспорт / основа", fn: (p) => p.transport },
      {
        label: "Безопасность",
        fn: (p) => {
          const s = SECURITY_META[p.security];
          return `<span class="badge ${s.cls}">${s.label}</span>`;
        },
        html: true,
      },
      { label: "Спецификация", fn: (p) => `<code>${esc(p.rfc)}</code>`, html: true },
      { label: "Шагов в разборе", fn: (p) => `${p.steps.length} шагов` },
      { label: "Участники обмена", fn: (p) => p.nodes.map((n) => n.label).join(" → ") },
      { label: "Ключевая суть", fn: (p) => p.description },
    ];

    const tableWrap = document.getElementById("compare-table-wrap");
    tableWrap.innerHTML = `
      <table class="compare-table">
        <thead>
          <tr>
            <th>Параметр</th>
            ${protos
              .map(
                (p) => `
              <th>
                <div class="compare-col-head">
                  <button class="compare-col-link" data-pid="${p.id}" type="button">${esc(p.name)}</button>
                  <span style="font-size:12.5px;font-weight:500;color:var(--text-secondary)">${esc(p.title)}</span>
                </div>
              </th>`
              )
              .join("")}
          </tr>
        </thead>
        <tbody>
          ${rows
            .map(
              (r) => `
            <tr>
              <th>${r.label}</th>
              ${protos.map((p) => `<td>${r.html ? r.fn(p) : esc(r.fn(p))}</td>`).join("")}
            </tr>`
            )
            .join("")}
        </tbody>
      </table>`;

    tableWrap.querySelectorAll(".compare-col-link").forEach((b) => {
      b.addEventListener("click", () => openProtocolDrawer(b.dataset.pid));
    });
  }

  /* ========================================================================
     View 5: Learning Paths & Glossary
     ======================================================================== */

  function renderLearningPaths() {
    const grid = document.getElementById("paths-grid");
    grid.innerHTML = DATA.learningPaths
      .map((lp) => {
        const done = lp.steps.filter((id) => state.studied.has(id)).length;
        const pct = Math.round((done / lp.steps.length) * 100);
        return `
        <article class="path-card" style="--path-accent:${lp.accent}">
          <div class="path-level">${esc(lp.level)}</div>
          <h3>${esc(lp.title)}</h3>
          <p>${esc(lp.subtitle)}</p>
          <div class="path-progress-bar"><div class="path-progress-fill" style="width:${pct}%"></div></div>
          <div class="path-progress-text">Изучено ${done} из ${lp.steps.length} (${pct}%)</div>
          <div class="path-steps-list">
            ${lp.steps
              .map((pid, idx) => {
                const p = protoMap.get(pid);
                const isDone = state.studied.has(pid);
                return `<button class="path-step-chip ${isDone ? "is-done" : ""}" data-pid="${pid}" type="button">
                  <span style="opacity:.6;font-family:var(--font-mono)">${idx + 1}.</span>
                  <span>${esc(p.name)}</span>
                  ${isDone ? "✓" : ""}
                </button>`;
              })
              .join("")}
          </div>
        </article>`;
      })
      .join("");

    grid.querySelectorAll(".path-step-chip").forEach((b) => {
      b.addEventListener("click", () => openProtocolDrawer(b.dataset.pid));
    });
  }

  function renderGlossary() {
    const q = state.glossaryQuery.trim().toLowerCase();
    const list = DATA.glossary.filter((g) => {
      if (!q) return true;
      return `${g.term} ${g.category} ${g.summary}`.toLowerCase().includes(q);
    });

    const grid = document.getElementById("glossary-grid");
    grid.innerHTML = list
      .map(
        (g) => `
      <article class="glossary-card" id="concept-${g.id}">
        <span class="glossary-cat">${esc(g.category)}</span>
        <h4>${esc(g.term)}</h4>
        <p>${esc(g.summary)}</p>
        <div class="glossary-links">
          ${g.protocols
            .map((pid) => {
              const p = protoMap.get(pid);
              return `<button class="mini-proto-link" data-pid="${pid}" type="button">${esc(p.name)}</button>`;
            })
            .join("")}
        </div>
      </article>`
      )
      .join("");

    grid.querySelectorAll(".mini-proto-link").forEach((b) => {
      b.addEventListener("click", () => openProtocolDrawer(b.dataset.pid));
    });
  }

  function initLearnControls() {
    document.getElementById("glossary-filter").addEventListener("input", (e) => {
      state.glossaryQuery = e.target.value;
      renderGlossary();
    });
  }

  /* ========================================================================
     Protocol Detail Drawer
     ======================================================================== */

  function openProtocolDrawer(pid) {
    const p = protoMap.get(pid);
    if (!p) return;

    state.activeProtocol = pid;
    state.activeStepIdx = 0;
    state.showAllSteps = false;

    const backdrop = document.getElementById("drawer-backdrop");
    backdrop.hidden = false;
    document.body.style.overflow = "hidden";

    if (window.location.hash !== `#protocol/${pid}`) {
      history.replaceState(null, "", `#protocol/${pid}`);
    }

    renderDrawer(p);
  }

  function closeProtocolDrawer() {
    document.getElementById("drawer-backdrop").hidden = true;
    document.body.style.overflow = "";
    state.activeProtocol = null;
    if (window.location.hash.startsWith("#protocol/")) {
      history.replaceState(null, "", "#catalog");
    }
  }

  function updateDrawerStudyButton(pid) {
    const btn = document.getElementById("drawer-study-btn");
    const isStudied = state.studied.has(pid);
    btn.classList.toggle("is-studied", isStudied);
    btn.textContent = isStudied ? "✓ Изучено" : "Отметить изученным";
  }

  function renderDrawer(p) {
    const dom = domainMap.get(p.domain);
    const osi = osiMap.get(p.layer);
    const sec = SECURITY_META[p.security];

    document.getElementById("drawer-crumbs").innerHTML = `
      <span class="badge" style="background:${dom.accentSoft};color:${dom.accent}">${esc(dom.shortName)}</span>
      <span class="badge badge-layer">L${p.layer} · ${esc(osi.name)}</span>
      <span class="badge ${sec.cls}">${sec.label}</span>
    `;
    updateDrawerStudyButton(p.id);

    const outgoing = DATA.relations.filter((r) => r.from === p.id);
    const incoming = DATA.relations.filter((r) => r.to === p.id);

    const body = document.getElementById("drawer-body");
    body.scrollTop = 0;
    body.innerHTML = `
      <div class="drawer-hero">
        <h2 id="drawer-title">${esc(p.name)}</h2>
        <div class="drawer-subtitle">${esc(p.title)} — ${esc(p.full)}</div>
        <p class="drawer-desc">${esc(p.description)}</p>
      </div>

      <div class="drawer-section">
        <h3>Участники сетевого обмена</h3>
        <div class="nodes-strip">
          ${p.nodes
            .map((n, i) => `${i > 0 ? '<span class="node-arrow">→</span>' : ""}<span class="node-pill">${esc(n.label)}</span>`)
            .join("")}
        </div>
      </div>

      <div class="drawer-section">
        <h3>Ключевые характеристики</h3>
        <div class="facts-grid">
          ${p.facts
            .map(
              ([k, v]) => `
            <div class="fact-box">
              <span>${esc(k)}</span>
              <strong>${esc(v)}</strong>
            </div>`
            )
            .join("")}
        </div>
      </div>

      <div class="drawer-section">
        <div class="steps-toolbar">
          <h3 style="margin:0">Пошаговый разбор (${p.steps.length} шагов)</h3>
          <button class="btn-subtle" id="toggle-all-steps" type="button">
            ${state.showAllSteps ? "По одному шагу" : "Показать все шаги"}
          </button>
        </div>
        <div class="steps-tabs" id="drawer-step-tabs"></div>
        <div id="drawer-step-content" style="margin-top:14px"></div>
      </div>

      <div class="drawer-section">
        <h3>Взаимосвязи с другими протоколами</h3>
        <div class="drawer-relations-grid">
          ${outgoing
            .map((r) => {
              const target = protoMap.get(r.to);
              return `<button class="inspector-rel-item" data-jump="${target.id}" type="button">
                <div class="inspector-rel-head">
                  <strong>→ ${esc(target.name)}</strong>
                  <span class="rel-pill">${REL_LABELS[r.type]}</span>
                </div>
                <p>${esc(r.label)}</p>
              </button>`;
            })
            .join("")}
          ${incoming
            .map((r) => {
              const src = protoMap.get(r.from);
              return `<button class="inspector-rel-item" data-jump="${src.id}" type="button">
                <div class="inspector-rel-head">
                  <strong>← ${esc(src.name)}</strong>
                  <span class="rel-pill">${REL_LABELS[r.type]}</span>
                </div>
                <p>${esc(r.label)}</p>
              </button>`;
            })
            .join("")}
        </div>
      </div>

      ${
        p.concepts.length
          ? `<div class="drawer-section">
              <h3>Связанные понятия глоссария</h3>
              <div class="glossary-links" style="border-top:0;padding-top:0">
                ${p.concepts
                  .map((cid) => {
                    const g = glossaryMap.get(cid);
                    return `<button class="mini-proto-link" data-concept="${cid}" type="button">${esc(g.term)}</button>`;
                  })
                  .join("")}
              </div>
            </div>`
          : ""
      }
    `;

    renderDrawerSteps(p);

    document.getElementById("toggle-all-steps").addEventListener("click", () => {
      state.showAllSteps = !state.showAllSteps;
      document.getElementById("toggle-all-steps").textContent = state.showAllSteps
        ? "По одному шагу"
        : "Показать все шаги";
      renderDrawerSteps(p);
    });

    body.querySelectorAll("[data-jump]").forEach((btn) => {
      btn.addEventListener("click", () => openProtocolDrawer(btn.dataset.jump));
    });

    body.querySelectorAll("[data-concept]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const cid = btn.dataset.concept;
        closeProtocolDrawer();
        setView("learn");
        setTimeout(() => {
          const el = document.getElementById(`concept-${cid}`);
          if (el) el.scrollIntoView({ behavior: "smooth", block: "center" });
        }, 120);
      });
    });
  }

  function renderDrawerSteps(p) {
    const tabsEl = document.getElementById("drawer-step-tabs");
    const contentEl = document.getElementById("drawer-step-content");

    if (state.showAllSteps) {
      tabsEl.innerHTML = "";
      contentEl.innerHTML = p.steps.map((st) => renderStepCardHTML(st)).join("");
      return;
    }

    tabsEl.innerHTML = p.steps
      .map(
        (st, idx) => `
      <button class="step-tab-btn ${idx === state.activeStepIdx ? "is-active" : ""}" data-sidx="${idx}" type="button">
        ${st.index}. ${esc(st.title)}
      </button>`
      )
      .join("");

    tabsEl.querySelectorAll(".step-tab-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.activeStepIdx = Number(btn.dataset.sidx);
        renderDrawerSteps(p);
      });
    });

    contentEl.innerHTML = renderStepCardHTML(p.steps[state.activeStepIdx]);
  }

  function renderStepCardHTML(st) {
    return `
      <div class="step-card">
        <div class="step-card-head">
          <span class="step-badge">Шаг ${st.index}</span>
          <h4>${esc(st.title)}</h4>
        </div>
        ${st.desc ? `<p class="step-desc-lead">${esc(st.desc)}</p>` : ""}
        ${st.detail ? `<p class="step-detail">${esc(st.detail)}</p>` : ""}
        ${
          st.facts.length
            ? `<div class="step-mini-facts">
                ${st.facts
                  .map(([k, v]) => `<div class="step-mini-fact"><span>${esc(k)}:</span> <strong>${esc(v)}</strong></div>`)
                  .join("")}
               </div>`
            : ""
        }
        ${
          st.packets.length
            ? `<div class="packet-list">
                ${st.packets
                  .map(
                    (pk) => `
                  <div class="packet-row">
                    <span class="packet-pill c-${esc(pk.color || "slate")}">${esc(pk.label || pk.proto)}</span>
                    <div class="packet-main">
                      <div class="packet-route">${esc(pk.from)} → ${esc(pk.to)} · <span style="opacity:.7">${esc(pk.proto)}</span></div>
                      <div class="packet-info">${esc(pk.info)}</div>
                    </div>
                    <span class="packet-len">${esc(pk.len)}</span>
                  </div>`
                  )
                  .join("")}
               </div>`
            : ""
        }
      </div>`;
  }

  function initDrawerControls() {
    document.getElementById("drawer-close").addEventListener("click", closeProtocolDrawer);
    document.getElementById("drawer-backdrop").addEventListener("click", (e) => {
      if (e.target.id === "drawer-backdrop") closeProtocolDrawer();
    });
    document.getElementById("drawer-study-btn").addEventListener("click", () => {
      if (state.activeProtocol) toggleStudied(state.activeProtocol);
    });
  }

  /* ========================================================================
     Spotlight Search Modal (⌘K / /)
     ======================================================================== */

  function openSpotlight() {
    const backdrop = document.getElementById("search-backdrop");
    backdrop.hidden = false;
    const input = document.getElementById("spotlight-input");
    input.value = "";
    state.spotlightIdx = 0;
    renderSpotlightResults("");
    setTimeout(() => input.focus(), 20);
  }

  function closeSpotlight() {
    document.getElementById("search-backdrop").hidden = true;
  }

  function renderSpotlightResults(query) {
    const q = query.trim().toLowerCase();
    const results = [];

    for (const p of DATA.protocols) {
      const hay = `${p.name} ${p.id} ${p.title} ${p.full} ${p.ports} ${p.rfc} ${p.description}`.toLowerCase();
      if (!q || hay.includes(q)) {
        results.push({
          kind: "protocol",
          id: p.id,
          title: `${p.name} — ${p.title}`,
          sub: `L${p.layer} · ${p.ports} · ${domainMap.get(p.domain).shortName}`,
        });
      }
    }

    for (const g of DATA.glossary) {
      const hay = `${g.term} ${g.category} ${g.summary}`.toLowerCase();
      if (q && hay.includes(q)) {
        results.push({
          kind: "concept",
          id: g.id,
          title: g.term,
          sub: `Понятие · ${g.category}`,
        });
      }
    }

    state.spotlightItems = results.slice(0, 14);
    state.spotlightIdx = 0;

    const host = document.getElementById("spotlight-results");
    if (!state.spotlightItems.length) {
      host.innerHTML = `<div style="padding:24px;text-align:center;color:var(--text-muted)">Ничего не найдено</div>`;
      return;
    }

    host.innerHTML = state.spotlightItems
      .map(
        (item, idx) => `
      <button class="search-item ${idx === state.spotlightIdx ? "is-selected" : ""}" data-idx="${idx}" type="button">
        <div>
          <strong>${esc(item.title)}</strong>
          <small>${esc(item.sub)}</small>
        </div>
        <span class="rel-pill">${item.kind === "protocol" ? "Протокол" : "Глоссарий"}</span>
      </button>`
      )
      .join("");

    host.querySelectorAll(".search-item").forEach((btn) => {
      btn.addEventListener("click", () => selectSpotlightItem(Number(btn.dataset.idx)));
    });
  }

  function selectSpotlightItem(idx) {
    const item = state.spotlightItems[idx];
    if (!item) return;
    closeSpotlight();
    if (item.kind === "protocol") {
      openProtocolDrawer(item.id);
    } else {
      setView("learn");
      setTimeout(() => {
        const el = document.getElementById(`concept-${item.id}`);
        if (el) el.scrollIntoView({ behavior: "smooth", block: "center" });
      }, 120);
    }
  }

  function initSpotlight() {
    document.getElementById("open-search").addEventListener("click", openSpotlight);
    document.getElementById("search-backdrop").addEventListener("click", (e) => {
      if (e.target.id === "search-backdrop") closeSpotlight();
    });
    const input = document.getElementById("spotlight-input");
    input.addEventListener("input", (e) => renderSpotlightResults(e.target.value));
    input.addEventListener("keydown", (e) => {
      if (e.key === "ArrowDown") {
        e.preventDefault();
        state.spotlightIdx = Math.min(state.spotlightItems.length - 1, state.spotlightIdx + 1);
        updateSpotlightHighlight();
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        state.spotlightIdx = Math.max(0, state.spotlightIdx - 1);
        updateSpotlightHighlight();
      } else if (e.key === "Enter") {
        e.preventDefault();
        selectSpotlightItem(state.spotlightIdx);
      }
    });

    document.addEventListener("keydown", (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        openSpotlight();
      } else if (e.key === "/" && !["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName)) {
        e.preventDefault();
        openSpotlight();
      } else if (e.key === "Escape") {
        if (!document.getElementById("search-backdrop").hidden) closeSpotlight();
        else if (!document.getElementById("drawer-backdrop").hidden) closeProtocolDrawer();
      }
    });
  }

  function updateSpotlightHighlight() {
    document.querySelectorAll("#spotlight-results .search-item").forEach((el, idx) => {
      el.classList.toggle("is-selected", idx === state.spotlightIdx);
      if (idx === state.spotlightIdx) el.scrollIntoView({ block: "nearest" });
    });
  }

  /* ========================================================================
     Bootstrap
     ======================================================================== */

  function handleInitialHash() {
    const h = window.location.hash;
    if (h.startsWith("#protocol/")) {
      const pid = h.slice("#protocol/".length);
      if (protoMap.has(pid)) openProtocolDrawer(pid);
    }
  }

  function init() {
    initNavigation();
    initCatalogControls();
    initGraphControls();
    initCompareView();
    initLearnControls();
    initDrawerControls();
    initSpotlight();

    updateProgressUI();
    renderHeroStats();
    renderDomainPills();
    renderCatalog();
    renderOSIView();
    renderLearningPaths();
    renderGlossary();
    handleInitialHash();
  }

  init();
})();
