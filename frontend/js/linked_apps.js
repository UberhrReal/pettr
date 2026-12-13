/**
 * PETTR Linked Apps Controller — Frameless Constellation Hub, Morphing Dock, eDimension & Phase 3 Providers
 *
 * Manages the frameless Magnetic 3D Constellation Hub floating over PETTR's background,
 * the morphing Top App Switcher Dock, SUTD eDimension (.ics + Webview), and Phase 3 integrations
 * (GitHub, Outlook, Gmail — clearly labelled Reminders only, zero autonomous task spawning).
 */
const LinkedApps = {
  APPS: [
    {
      id: "edimension",
      name: "SUTD eDimension",
      shortName: "eDimension",
      icon: "graduation-cap",
      accentVar: "--accent-cyan",
      statusText: "Live",
      phase: "Phase 1 · Active",
      tagline: "Blackboard .ics calendar stream & 2FA-persistent live portal.",
      highlights: [
        "Streams upcoming assignments, quizzes & classes strictly into an isolated deadlines rail.",
        "Embedded server-side Chromium Webview preserves 2FA cookies across devices with encrypted SUTD Network ID autofill.",
        "Smart dark-mode matching keeps Blackboard text and dialogs crisp across PETTR themes.",
      ],
    },
    {
      id: "gcal",
      name: "Google Calendar",
      shortName: "Google Cal",
      icon: "calendar-sync",
      accentVar: "--normal-green",
      statusText: "Phase 2",
      phase: "Phase 2 · Bidirectional Timeline",
      tagline: "Two-way Timeline synchronization for scheduled events — never personal tasks.",
      highlights: [
        "Bidirectional OAuth 2.0 sync strictly scoped between PETTR Timeline Events and selected Google Calendars.",
        "Tasks, Focus/Trivial queues, Reminders, and external deadlines remain private to PETTR.",
        "Incremental syncToken + ETag conflict safety with offline retry outbox queue.",
      ],
    },
    {
      id: "github",
      name: "GitHub",
      shortName: "GitHub",
      icon: "git-pull-request",
      accentVar: "--focus-indigo",
      statusText: "Live",
      phase: "Phase 3 · Reminders Only",
      tagline: "PR review requests, assigned issues & repository alerts — creates labelled Reminders only.",
      categories: [
        { key: "all", label: "All" },
        { key: "pr_review", label: "PR Reviews" },
        { key: "assigned", label: "Assigned" },
        { key: "notification", label: "Alerts" },
      ],
      secretLabel: "Fine-Grained Personal Access Token (PAT)",
      secretPlaceholder: "github_pat_...",
      usernamePlaceholder: "GitHub Handle (optional)",
      helpText: "Scopes: Read-only Pull Requests, Issues & Notifications. Never creates PETTR tasks automatically.",
    },
    {
      id: "outlook",
      name: "Outlook",
      shortName: "Outlook",
      icon: "mail",
      accentVar: "--accent-blue",
      statusText: "Live",
      phase: "Phase 3 · Reminders Only",
      tagline: "SUTD Microsoft 365 flagged notices & Outlook Webview — creates labelled Reminders only.",
      categories: [
        { key: "all", label: "All" },
        { key: "flagged", label: "Flagged" },
        { key: "unread", label: "Unread" },
      ],
      secretLabel: "IMAP App Password or Graph Bearer Token",
      secretPlaceholder: "App password or Graph Bearer token (eyJ...)",
      usernamePlaceholder: "SUTD / Outlook Email",
      helpText: "Supports Microsoft Graph tokens, IMAP SSL, or direct Outlook Web launch via the embedded SSO Webview.",
    },
    {
      id: "gmail",
      name: "Gmail",
      shortName: "Gmail",
      icon: "inbox",
      accentVar: "--urgent-orange",
      statusText: "Live",
      phase: "Phase 3 · Reminders Only",
      tagline: "Starred & unread priority threads — creates clearly labelled Gmail Reminders only.",
      categories: [
        { key: "all", label: "All" },
        { key: "starred", label: "Starred" },
        { key: "unread", label: "Unread" },
      ],
      secretLabel: "Google App Password (16-char IMAP)",
      secretPlaceholder: "xxxx xxxx xxxx xxxx",
      usernamePlaceholder: "you@gmail.com",
      helpText: "Connects read-only over IMAP SSL (INBOX). Starred threads can trigger clearly labelled Gmail Reminders.",
    },
  ],

  PHASE3_IDS: ["github", "outlook", "gmail"],

  selectedApp: null, // null -> Frameless Hub; "edimension" | "gcal" | "github" | "outlook" | "gmail"
  focusedHubIndex: 0,
  upcomingWindow: "14d",
  isSyncing: false,
  providerSyncing: {},
  providerCategoryFilter: "all",
  providerSettingsOpen: false,
  providerQuickRemindOpen: false,
  pickerOpen: false,
  pickerWindow: "14d",
  pickerQuery: "",
  feedSettingsOpen: false,
  _activeDragItem: null,
  _escapeBound: false,
  _outsideBound: false,
  _hubBound: false,
  _hubResizeObserver: null,
  _refreshPillTimer: null,
  _overviewReceivedAt: 0,
  _phase3ReceivedAt: 0,
  overview: null,
  phase3Overview: null,

  init() {
    this.initDashboardDropZones();
    this.initHubInteractions();
    if (!this._escapeBound) {
      this._escapeBound = true;
      document.addEventListener("keydown", (e) => {
        if (e.key === "Escape") {
          if (this.pickerOpen) {
            this.toggleDashboardPicker(false);
          } else if (this.feedSettingsOpen) {
            this.toggleFeedSettings(false);
          } else if (this.providerSettingsOpen) {
            this.toggleProviderSettings(false);
          } else if (this.providerQuickRemindOpen) {
            this.toggleProviderQuickRemind(false);
          } else if (typeof EdimensionWebview !== "undefined" && EdimensionWebview.vaultOpen) {
            EdimensionWebview.toggleVaultPopover(false);
          } else if (
            document.body.dataset.activeTab === "linked" &&
            this.selectedApp !== null &&
            !document.querySelector(".modal-overlay[style*='flex'], .modal-backdrop[style*='flex']")
          ) {
            const ae = document.activeElement;
            const inInput = ae && (ae.tagName === "INPUT" || ae.tagName === "TEXTAREA" || ae.tagName === "SELECT" || ae.isContentEditable);
            if (!inInput) {
              this.returnToHub();
            }
          }
        }
      });
    }
    if (!this._outsideBound) {
      this._outsideBound = true;
      document.addEventListener("pointerdown", (e) => {
        const tgt = e.target;
        if (!tgt) return;

        // 1. Click outside Dashboard eDimension drawer -> dismiss cleanly
        if (this.pickerOpen && !this._activeDragItem) {
          const drawer = document.getElementById("edimensionPickerDrawer");
          const trigger = document.getElementById("dashboardEdimPickerBtn");
          if (drawer && !drawer.contains(tgt) && (!trigger || !trigger.contains(tgt))) {
            this.toggleDashboardPicker(false);
          }
        }

        // 2. Click outside eDimension feed gear popover -> dismiss
        if (this.feedSettingsOpen) {
          const pop = document.getElementById("edimFeedSettingsPopover");
          const btn = document.getElementById("edimFeedGearBtn");
          if (pop && !pop.contains(tgt) && (!btn || !btn.contains(tgt))) {
            this.toggleFeedSettings(false);
          }
        }

        // 3. Click outside Login Vault popover -> dismiss
        if (typeof EdimensionWebview !== "undefined" && EdimensionWebview.vaultOpen) {
          const vPop = document.getElementById("edimVaultPopover");
          const vBtn = document.getElementById("edimVaultTriggerBtn");
          if (vPop && !vPop.contains(tgt) && (!vBtn || !vBtn.contains(tgt))) {
            EdimensionWebview.toggleVaultPopover(false);
          }
        }

        // 4. Click outside Phase 3 provider settings popover -> dismiss
        if (this.providerSettingsOpen) {
          const pPop = document.getElementById("linkedProviderSettingsPopover");
          const pBtn = document.getElementById("linkedProviderGearBtn");
          if (pPop && !pPop.contains(tgt) && (!pBtn || !pBtn.contains(tgt))) {
            this.toggleProviderSettings(false);
          }
        }
      });
    }
    if (!this._refreshPillTimer) {
      this._refreshPillTimer = setInterval(() => {
        this.updateSyncStatusPill();
        this.updateProviderHubBadges();
      }, 30000);
    }
    this.syncStageState(false);
    if (typeof EdimensionWebview !== "undefined" && EdimensionWebview.init) {
      EdimensionWebview.init();
    }
    this.refresh(false);
  },

  /* --- Constellation Hub & Morphing App Switcher Dock --- */

  initHubInteractions() {
    if (this._hubBound) return;
    const hub = document.getElementById("linkedAppsHub");
    const deck = document.getElementById("linkedMonolithDeck");
    if (!hub || !deck) return;
    this._hubBound = true;

    const cards = Array.from(deck.querySelectorAll(".linked-monolith-card"));
    cards.forEach((card, idx) => {
      card.addEventListener("pointermove", (e) => {
        const rect = card.getBoundingClientRect();
        if (!rect.width || !rect.height) return;
        const px = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
        const py = Math.max(0, Math.min(1, (e.clientY - rect.top) / rect.height));
        const tiltY = (px - 0.5) * 14;
        const tiltX = (0.5 - py) * 12;
        card.style.setProperty("--tilt-x", `${tiltX.toFixed(2)}deg`);
        card.style.setProperty("--tilt-y", `${tiltY.toFixed(2)}deg`);
        card.style.setProperty("--glare-x", `${(px * 100).toFixed(1)}%`);
        card.style.setProperty("--glare-y", `${(py * 100).toFixed(1)}%`);
      });

      const activateHighlight = () => {
        this.focusedHubIndex = idx;
        this.setHoveredHubIndex(idx);
      };
      const resetCard = () => {
        card.style.setProperty("--tilt-x", "0deg");
        card.style.setProperty("--tilt-y", "0deg");
        card.style.setProperty("--glare-x", "50%");
        card.style.setProperty("--glare-y", "35%");
      };

      card.addEventListener("pointerenter", activateHighlight);
      card.addEventListener("focus", activateHighlight);
      card.addEventListener("pointerleave", () => {
        resetCard();
        this.setHoveredHubIndex(-1);
      });
      card.addEventListener("blur", () => {
        resetCard();
      });
    });

    hub.addEventListener("keydown", (e) => {
      if (this.selectedApp !== null) return;
      if (e.key === "ArrowRight" || e.key === "ArrowDown") {
        e.preventDefault();
        this.focusedHubIndex = (this.focusedHubIndex + 1) % cards.length;
        cards[this.focusedHubIndex]?.focus();
        if (typeof App !== "undefined" && App.haptic) App.haptic("light");
      } else if (e.key === "ArrowLeft" || e.key === "ArrowUp") {
        e.preventDefault();
        this.focusedHubIndex = (this.focusedHubIndex - 1 + cards.length) % cards.length;
        cards[this.focusedHubIndex]?.focus();
        if (typeof App !== "undefined" && App.haptic) App.haptic("light");
      } else if (e.key === "Enter" || e.key === " ") {
        const activeCard = document.activeElement?.closest(".linked-monolith-card");
        const targetId = activeCard?.dataset.appId || cards[this.focusedHubIndex]?.dataset.appId;
        if (targetId) {
          e.preventDefault();
          this.selectApp(targetId);
        }
      }
    });

    if (typeof ResizeObserver !== "undefined" && !this._hubResizeObserver) {
      this._hubResizeObserver = new ResizeObserver(() => {
        if (this.selectedApp === null) {
          requestAnimationFrame(() => this.layoutConstellation());
        }
      });
      this._hubResizeObserver.observe(hub);
    }
  },

  setHoveredHubIndex(idx) {
    const deck = document.getElementById("linkedMonolithDeck");
    const svg = document.getElementById("linkedConstellationSvg");
    if (deck) {
      if (idx >= 0) deck.dataset.hoveredIndex = String(idx);
      else delete deck.dataset.hoveredIndex;
    }
    document.querySelectorAll(".linked-monolith-card").forEach((el, i) => {
      el.classList.toggle("is-neighbor-left", idx >= 0 && i === idx - 1);
      el.classList.toggle("is-neighbor-right", idx >= 0 && i === idx + 1);
      el.classList.toggle("is-focused", idx >= 0 && i === idx);
    });
    if (svg) {
      svg.querySelectorAll(".linked-tether-group").forEach((g) => {
        const gi = Number(g.getAttribute("data-tether-index"));
        g.classList.toggle("is-active", idx >= 0 && gi === idx);
      });
    }
  },

  layoutConstellation() {
    const hub = document.getElementById("linkedAppsHub");
    const core = document.getElementById("linkedCoreNode");
    const svg = document.getElementById("linkedConstellationSvg");
    const cards = Array.from(document.querySelectorAll("#linkedMonolithDeck .linked-monolith-card"));
    if (!hub || !core || !svg || cards.length === 0) return;

    const hubRect = hub.getBoundingClientRect();
    if (!hubRect.width || !hubRect.height) return;

    svg.setAttribute("viewBox", `0 0 ${Math.round(hubRect.width)} ${Math.round(hubRect.height)}`);
    const coreRect = core.getBoundingClientRect();
    const cx = coreRect.left - hubRect.left + coreRect.width / 2;
    const cy = coreRect.top - hubRect.top + coreRect.height / 2;

    const pathsHtml = cards.map((card, idx) => {
      const r = card.getBoundingClientRect();
      const tx = r.left - hubRect.left + r.width / 2;
      const ty = r.top - hubRect.top;
      const spanY = Math.max(24, ty - cy);
      const c1x = cx + (tx - cx) * 0.24;
      const c1y = cy + spanY * 0.48;
      const c2x = tx - (tx - cx) * 0.14;
      const c2y = ty - spanY * 0.34;
      const d = `M ${cx.toFixed(1)} ${cy.toFixed(1)} C ${c1x.toFixed(1)} ${c1y.toFixed(1)}, ${c2x.toFixed(1)} ${c2y.toFixed(1)}, ${tx.toFixed(1)} ${ty.toFixed(1)}`;
      const isActive = this.focusedHubIndex === idx;
      const appId = card.dataset.appId || "";
      const appObj = this.APPS.find(a => a.id === appId);
      const accentVar = appObj?.accentVar || "--accent-cyan";
      return `
        <g class="linked-tether-group ${isActive ? "is-active" : ""}" style="--tether-accent: var(${accentVar});" data-tether-index="${idx}" data-app-id="${this.escapeHtml(appId)}">
          <path class="linked-tether-path" d="${d}"></path>
          <path class="linked-tether-pulse" d="${d}"></path>
          <circle class="linked-tether-anchor" cx="${tx.toFixed(1)}" cy="${ty.toFixed(1)}" r="3.5"></circle>
        </g>
      `;
    }).join("");
    svg.innerHTML = pathsHtml;
  },

  selectApp(appId) {
    const valid = this.APPS.some(a => a.id === appId);
    if (!valid) return;
    this.selectedApp = appId;
    this.providerCategoryFilter = "all";
    this.providerSettingsOpen = false;
    this.providerQuickRemindOpen = false;
    const idx = this.APPS.findIndex(a => a.id === appId);
    if (idx >= 0) this.focusedHubIndex = idx;
    this.toggleFeedSettings(false);
    this.syncStageState(true);
    if (typeof App !== "undefined" && App.haptic) App.haptic("light");
  },

  returnToHub() {
    this.selectedApp = null;
    this.providerSettingsOpen = false;
    this.providerQuickRemindOpen = false;
    this.toggleFeedSettings(false);
    this.syncStageState(true);
    if (typeof App !== "undefined" && App.haptic) App.haptic("light");
    requestAnimationFrame(() => this.layoutConstellation());
  },

  syncStageState(animate = true) {
    const pane = document.getElementById("tabLinked");
    const hub = document.getElementById("linkedAppsHub");
    const dock = document.getElementById("linkedAppsDock");
    const stage = document.getElementById("linkedAppStage");
    const viewEdim = document.getElementById("linkedViewEdimension");
    const viewProv = document.getElementById("linkedViewProvider");
    const viewPrev = document.getElementById("linkedViewPreview");

    const hasApp = this.selectedApp !== null;
    const isEdim = this.selectedApp === "edimension";
    const isPhase3 = this.PHASE3_IDS.includes(this.selectedApp);
    const isPreview = hasApp && !isEdim && !isPhase3;

    if (pane) {
      pane.dataset.state = hasApp ? "app" : "hub";
      if (animate) {
        pane.classList.add("is-morphing");
        setTimeout(() => pane.classList.remove("is-morphing"), 340);
      }
    }
    if (hub) {
      hub.style.display = hasApp ? "none" : "flex";
      hub.setAttribute("aria-hidden", hasApp ? "true" : "false");
    }
    if (dock) {
      dock.style.display = hasApp ? "flex" : "none";
    }
    if (stage) {
      stage.style.display = hasApp ? "block" : "none";
    }

    document.querySelectorAll(".linked-dock-pill[data-app-id]").forEach(btn => {
      btn.classList.toggle("active", btn.dataset.appId === this.selectedApp);
    });

    if (viewEdim) {
      viewEdim.style.display = isEdim ? "" : "none";
    }
    if (viewProv) {
      viewProv.style.display = isPhase3 ? "block" : "none";
      if (isPhase3) this.renderProviderWorkspace(this.selectedApp);
    }
    if (viewPrev) {
      viewPrev.style.display = isPreview ? "block" : "none";
      if (isPreview) this.renderAppPreview(this.selectedApp);
    }

    if (typeof EdimensionWebview !== "undefined" && EdimensionWebview.onViewVisible) {
      EdimensionWebview.onViewVisible(isEdim);
    }
    if (!hasApp) {
      requestAnimationFrame(() => this.layoutConstellation());
    }
    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
  },

  renderAppPreview(appId) {
    const container = document.getElementById("linkedViewPreview");
    if (!container) return;
    const app = this.APPS.find(a => a.id === appId);
    if (!app) return;

    const tlEventsCount = (typeof Timeline !== "undefined" && Array.isArray(Timeline.cachedEvents))
      ? Timeline.cachedEvents.length
      : null;
    const gcalStatLine = (appId === "gcal" && tlEventsCount !== null)
      ? `<div class="linked-preview-stat font-mono"><i data-lucide="calendar" style="width:13px;height:13px;"></i> ${tlEventsCount} PETTR Timeline events ready for Phase 2 sync</div>`
      : "";

    container.innerHTML = `
      <div class="column-card linked-preview-card">
        <div class="linked-preview-hero">
          <div class="linked-preview-icon" style="color:var(${app.accentVar}); border-color:color-mix(in srgb, var(${app.accentVar}) 40%, transparent); background:color-mix(in srgb, var(${app.accentVar}) 14%, transparent);">
            <i data-lucide="${app.icon}" style="width:28px;height:28px;"></i>
          </div>
          <div class="linked-preview-copy">
            <div class="linked-preview-phase font-mono">${this.escapeHtml(app.phase)}</div>
            <h3 class="linked-preview-title">${this.escapeHtml(app.name)}</h3>
            <p class="linked-preview-sub">${this.escapeHtml(app.tagline)}</p>
            ${gcalStatLine}
          </div>
          <button type="button" class="action-icon-btn" onclick="LinkedApps.returnToHub()">
            <i data-lucide="layout-grid" style="width:13px;height:13px;"></i> Back to Hub
          </button>
        </div>
        <div class="linked-preview-points">
          ${(app.highlights || []).map((pt, i) => `
            <div class="linked-preview-point">
              <span class="linked-preview-idx font-mono">0${i + 1}</span>
              <span>${this.escapeHtml(pt)}</span>
            </div>
          `).join("")}
        </div>
      </div>
    `;
  },

  /* --- Phase 3 Providers: GitHub, Outlook, Gmail (Labelled Reminders Only) --- */

  computeProviderStatus(prov) {
    if (this.providerSyncing[prov]) {
      return { text: "Refreshing…", cls: "is-connected", connected: true };
    }
    const pdata = this.phase3Overview?.[prov] || {};
    const cfg = pdata.config || {};
    const creds = pdata.credentials || {};
    if (!creds.has_credentials) {
      return { text: "Disconnected", cls: "is-idle", connected: false };
    }
    if (cfg.last_status === "error") {
      return { text: "Sync Error", cls: "is-error", connected: true };
    }
    if (!cfg.enabled) {
      return { text: "Manual", cls: "is-connected", connected: true };
    }
    const intervalMin = Math.max(5, Number(cfg.sync_interval_minutes || 30));
    let remMin = intervalMin;
    if (typeof cfg.next_refresh_seconds === "number" && Number.isFinite(cfg.next_refresh_seconds)) {
      const sinceMs = this._phase3ReceivedAt ? Math.max(0, Date.now() - this._phase3ReceivedAt) : 0;
      const remSec = Math.max(0, cfg.next_refresh_seconds - sinceMs / 1000);
      remMin = Math.ceil(remSec / 60);
    }
    let label = `Refresh in ${remMin}m`;
    if (remMin <= 0) label = "Refresh due";
    else if (remMin === 1) label = "Refresh in 1m";
    else if (remMin >= 60) {
      const h = Math.floor(remMin / 60);
      const m = remMin % 60;
      label = m > 0 ? `Refresh in ${h}h ${m}m` : `Refresh in ${h}h`;
    }
    return { text: label, cls: "is-connected", connected: true };
  },

  updateProviderHubBadges() {
    for (const prov of this.PHASE3_IDS) {
      const st = this.computeProviderStatus(prov);
      const pdata = this.phase3Overview?.[prov] || {};
      const counts = pdata.counts || {};
      const cap = prov.charAt(0).toUpperCase() + prov.slice(1);
      const badgeEl = document.getElementById(`linkedHubBadge${cap}`);
      const metaEl = document.getElementById(`linkedHubMeta${cap}`);
      const dockDot = document.getElementById(`linkedDockDot${cap}`);
      if (badgeEl) {
        badgeEl.textContent = st.text;
        badgeEl.className = `linked-status-pill ${st.cls}`;
      }
      if (metaEl) {
        metaEl.textContent = `${Number(counts.total || 0)} items · ${Number(counts.reminded || 0)} reminded`;
      }
      if (dockDot) {
        dockDot.classList.toggle("is-live", st.connected);
      }
    }
  },

  toggleProviderSettings(forceState) {
    this.providerSettingsOpen = typeof forceState === "boolean" ? forceState : !this.providerSettingsOpen;
    if (this.providerSettingsOpen) this.providerQuickRemindOpen = false;
    const pop = document.getElementById("linkedProviderSettingsPopover");
    if (pop) pop.style.display = this.providerSettingsOpen ? "block" : "none";
    const qr = document.getElementById("linkedProviderQuickRemindBar");
    if (qr && this.providerSettingsOpen) qr.style.display = "none";
  },

  toggleProviderQuickRemind(forceState) {
    this.providerQuickRemindOpen = typeof forceState === "boolean" ? forceState : !this.providerQuickRemindOpen;
    if (this.providerQuickRemindOpen) this.providerSettingsOpen = false;
    const qr = document.getElementById("linkedProviderQuickRemindBar");
    if (qr) {
      qr.style.display = this.providerQuickRemindOpen ? "flex" : "none";
      if (this.providerQuickRemindOpen) {
        document.getElementById("linkedQuickRemTitle")?.focus();
      }
    }
    const pop = document.getElementById("linkedProviderSettingsPopover");
    if (pop && this.providerQuickRemindOpen) pop.style.display = "none";
  },

  setProviderCategoryFilter(cat) {
    this.providerCategoryFilter = cat || "all";
    if (this.PHASE3_IDS.includes(this.selectedApp)) {
      this.renderProviderWorkspace(this.selectedApp);
      if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
    }
  },

  openOutlookInWebview() {
    this.selectApp("edimension");
    setTimeout(() => {
      if (typeof EdimensionWebview !== "undefined" && EdimensionWebview.navigatePreset) {
        EdimensionWebview.navigatePreset("outlook");
      }
    }, 120);
  },

  renderProviderWorkspace(prov) {
    const container = document.getElementById("linkedViewProvider");
    if (!container) return;
    const app = this.APPS.find(a => a.id === prov);
    if (!app) return;

    const pdata = this.phase3Overview?.[prov] || {};
    const cfg = pdata.config || {};
    const creds = pdata.credentials || {};
    const st = this.computeProviderStatus(prov);
    const items = Array.isArray(pdata.items) ? pdata.items : [];
    const filtered = this.providerCategoryFilter === "all"
      ? items
      : items.filter(it => (it.category || "").toLowerCase() === this.providerCategoryFilter);

    const authMode = (cfg.extra && cfg.extra.auth_mode) || "imap";

    container.innerHTML = `
      <div class="column-card history-panel linked-provider-card" style="--app-accent: var(${app.accentVar});">
        <div class="linked-provider-header">
          <div class="linked-provider-title-row">
            <div class="linked-monolith-icon" style="--app-accent: var(${app.accentVar}); width:38px; height:38px;">
              <i data-lucide="${app.icon}" style="width:19px;height:19px;"></i>
            </div>
            <div style="min-width:0;">
              <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                <h3 class="column-title" style="margin:0; font-size:17px;">${this.escapeHtml(app.name)}</h3>
                <span class="linked-status-pill ${st.cls}">
                  <span class="linked-status-dot"></span>
                  <span>${this.escapeHtml(st.text)}</span>
                </span>
                <span class="linked-reminder-only-tag font-mono">Reminders Only · No Auto-Tasks</span>
              </div>
              <div class="linked-app-meta" style="margin-top:2px;">${this.escapeHtml(app.tagline)}</div>
            </div>
          </div>

          <div class="linked-provider-toolbar">
            ${prov === "outlook" ? `
              <button type="button" class="action-icon-btn linked-mini-btn" onclick="LinkedApps.openOutlookInWebview()" title="Open Outlook Web inside embedded browser (uses Microsoft SSO)">
                <i data-lucide="monitor-smartphone" style="width:12px;height:12px;"></i> Outlook Webview
              </button>
            ` : ""}
            <button type="button" class="action-icon-btn linked-mini-btn is-accent" onclick="LinkedApps.toggleProviderQuickRemind()">
              <i data-lucide="bell-plus" style="width:12px;height:12px;"></i> + Reminder
            </button>
            <button type="button" class="action-icon-btn linked-mini-btn" onclick="LinkedApps.syncProvider('${prov}')" ${this.providerSyncing[prov] ? "disabled" : ""} title="Sync now">
              <i data-lucide="refresh-cw" style="width:12px;height:12px;"></i> Sync
            </button>
            <button type="button" class="action-icon-btn edim-wv-icon-btn" id="linkedProviderGearBtn" onclick="LinkedApps.toggleProviderSettings()" title="Configure ${this.escapeHtml(app.name)}">
              <i data-lucide="settings-2" style="width:13px;height:13px;"></i>
            </button>
          </div>
        </div>

        <!-- Inline Quick Labelled Reminder Bar -->
        <form id="linkedProviderQuickRemindBar" class="linked-quick-remind-bar" style="display:${this.providerQuickRemindOpen ? "flex" : "none"};" onsubmit="LinkedApps.submitQuickProviderReminder(event, '${prov}')">
          <input type="text" id="linkedQuickRemTitle" class="modal-input" placeholder="Reminder for [${this.escapeHtml(app.shortName)}]..." style="flex:1 1 220px;">
          <input type="date" id="linkedQuickRemDate" class="modal-input font-mono" value="${this.escapeHtml((typeof Dashboard !== "undefined" && Dashboard.selectedDate) ? Dashboard.selectedDate : "")}" style="width:146px;">
          <button type="submit" class="action-icon-btn linked-save-btn">Add Reminder</button>
          <button type="button" class="action-icon-btn" onclick="LinkedApps.toggleProviderQuickRemind(false)">Cancel</button>
        </form>

        <!-- Click-Outside Dismissable Connection Settings Popover -->
        <div id="linkedProviderSettingsPopover" class="edim-popover-panel linked-provider-settings-pop" style="display:${this.providerSettingsOpen ? "block" : "none"};">
          <div class="edim-popover-head">
            <span>${this.escapeHtml(app.name)} Connection</span>
            <span class="edim-vault-badge font-mono ${creds.has_credentials ? "is-saved" : ""}">
              ${creds.has_credentials ? this.escapeHtml(creds.masked_username || "Saved") : "Not configured"}
            </span>
          </div>
          <p class="edim-vault-note">${this.escapeHtml(app.helpText)}</p>
          <form onsubmit="LinkedApps.saveProviderConfig(event, '${prov}')" class="linked-config-form">
            ${prov !== "github" ? `
              <input type="text" id="linkedProvUserInput" class="modal-input font-mono" placeholder="${this.escapeHtml(app.usernamePlaceholder)}" value="">
            ` : `
              <input type="text" id="linkedProvUserInput" class="modal-input font-mono" placeholder="${this.escapeHtml(app.usernamePlaceholder)}" value="${this.escapeHtml(cfg.extra?.handle || "")}">
            `}
            <input type="password" id="linkedProvSecretInput" class="modal-input font-mono" placeholder="${this.escapeHtml(app.secretPlaceholder)}" autocomplete="new-password">
            ${prov === "outlook" ? `
              <div class="linked-interval-row">
                <label for="linkedOutlookModeSelect">Sync Method</label>
                <select id="linkedOutlookModeSelect" class="modal-input linked-select font-mono">
                  <option value="imap" ${authMode !== "graph_token" ? "selected" : ""}>IMAP (App Password)</option>
                  <option value="graph_token" ${authMode === "graph_token" ? "selected" : ""}>Microsoft Graph Token</option>
                </select>
              </div>
            ` : ""}
            <div class="linked-toggles-grid">
              <label class="linked-toggle-row">
                <input type="checkbox" id="linkedProvEnabledChk" ${cfg.enabled ? "checked" : ""}>
                <span>Auto-sync in background</span>
              </label>
              <label class="linked-toggle-row">
                <input type="checkbox" id="linkedProvAutoRemChk" ${cfg.auto_reminders ? "checked" : ""}>
                <span>Auto-create labelled Reminders for priority items (never tasks)</span>
              </label>
              <div class="linked-interval-row">
                <label for="linkedProvIntervalSel">Cadence</label>
                <select id="linkedProvIntervalSel" class="modal-input linked-select font-mono">
                  <option value="15" ${Number(cfg.sync_interval_minutes) === 15 ? "selected" : ""}>Every 15m</option>
                  <option value="30" ${Number(cfg.sync_interval_minutes || 30) === 30 ? "selected" : ""}>Every 30m</option>
                  <option value="60" ${Number(cfg.sync_interval_minutes) === 60 ? "selected" : ""}>Every 1h</option>
                </select>
              </div>
            </div>
            ${cfg.last_error ? `<div class="linked-provider-error font-mono">${this.escapeHtml(cfg.last_error)}</div>` : ""}
            <div class="linked-btn-row">
              <button type="submit" class="action-icon-btn linked-save-btn">Save &amp; Encrypt</button>
              <button type="button" class="action-icon-btn" onclick="LinkedApps.syncProvider('${prov}')">Sync Now</button>
              ${creds.has_credentials || items.length > 0 ? `
                <button type="button" class="action-icon-btn" onclick="LinkedApps.disconnectProvider('${prov}')" style="color:var(--urgent-orange); margin-left:auto;">Disconnect</button>
              ` : ""}
            </div>
          </form>
        </div>

        <!-- Category Filters -->
        <div class="linked-provider-cats">
          ${(app.categories || []).map(c => `
            <button type="button" class="edim-range-btn ${this.providerCategoryFilter === c.key ? "active" : ""}" onclick="LinkedApps.setProviderCategoryFilter('${c.key}')">
              ${this.escapeHtml(c.label)}
            </button>
          `).join("")}
        </div>

        <!-- Isolated Items Feed (No Task-Creation Buttons; Labelled Reminders Only) -->
        <div class="linked-provider-feed">
          ${filtered.length === 0 ? `
            <div class="linked-empty-state">
              <i data-lucide="${app.icon}" style="width:24px;height:24px;color:var(${app.accentVar});"></i>
              <div class="linked-empty-title">${creds.has_credentials ? "No matching items synced" : `${this.escapeHtml(app.name)} Disconnected`}</div>
              <p class="linked-empty-sub">
                ${creds.has_credentials
                  ? "Nothing matched this category filter right now."
                  : `Click the gear button above to add encrypted credentials, or use + Reminder to add a labelled ${this.escapeHtml(app.shortName)} reminder.`}
              </p>
              ${!creds.has_credentials ? `<button type="button" class="action-icon-btn linked-mini-btn is-accent" onclick="LinkedApps.toggleProviderSettings(true)">Connect ${this.escapeHtml(app.shortName)}</button>` : ""}
            </div>
          ` : filtered.map(it => `
            <article class="linked-item-card ${it.is_priority ? "is-unread" : ""}">
              <div class="linked-item-top">
                <div class="linked-item-badges">
                  <span class="linked-course-pill" style="border-color:color-mix(in srgb, var(${app.accentVar}) 45%, transparent); color:var(${app.accentVar});">${this.escapeHtml(it.category.replace("_", " "))}</span>
                  ${it.is_priority ? `<span class="linked-due-chip font-mono">Priority</span>` : ""}
                  ${it.is_reminded ? `<span class="linked-promoted-chip"><i data-lucide="bell-ring" style="width:11px;height:11px;"></i> Reminded</span>` : ""}
                </div>
                <span class="linked-item-time font-mono">${it.occurred_at ? this.escapeHtml(this.formatDueShort(it.occurred_at)) : ""}</span>
              </div>
              <div class="linked-item-title">${this.escapeHtml(it.title)}</div>
              ${it.subtitle || it.snippet ? `<div class="linked-item-summary">${this.escapeHtml([it.subtitle, it.snippet].filter(Boolean).join(" · "))}</div>` : ""}
              <div class="linked-item-actions" style="margin-top:8px;">
                <button type="button" class="action-icon-btn linked-mini-btn is-accent" onclick="LinkedApps.remindProviderItem(${it.id})">
                  <i data-lucide="bell-plus" style="width:12px;height:12px;"></i> ${it.is_reminded ? "Reminded" : "+ Reminder"}
                </button>
                ${it.source_url ? `<a class="action-icon-btn linked-mini-btn" href="${this.escapeHtml(it.source_url)}" target="_blank" rel="noopener noreferrer">Open ↗</a>` : ""}
              </div>
            </article>
          `).join("")}
        </div>
      </div>
    `;
  },

  async saveProviderConfig(event, prov) {
    if (event && event.preventDefault) event.preventDefault();
    const username = (document.getElementById("linkedProvUserInput")?.value || "").trim();
    const secret = document.getElementById("linkedProvSecretInput")?.value || "";
    const enabled = Boolean(document.getElementById("linkedProvEnabledChk")?.checked);
    const auto_reminders = Boolean(document.getElementById("linkedProvAutoRemChk")?.checked);
    const sync_interval_minutes = Number(document.getElementById("linkedProvIntervalSel")?.value || 30);
    const extra = {};
    if (prov === "outlook") {
      extra.auth_mode = document.getElementById("linkedOutlookModeSelect")?.value || "imap";
    } else if (prov === "github" && username) {
      extra.handle = username;
    }

    try {
      const res = await fetch(`/api/linked/${prov}/config`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          username: username || null,
          secret: secret || null,
          enabled,
          auto_reminders,
          sync_interval_minutes,
          extra,
        }),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        if (typeof App !== "undefined" && App.showToast) App.showToast(err.detail || "Could not save configuration", true);
        return;
      }
      const data = await res.json();
      this._phase3ReceivedAt = Date.now();
      this.phase3Overview = data.providers || {};
      this.providerSettingsOpen = false;
      this.updateProviderHubBadges();
      if (this.selectedApp === prov) this.renderProviderWorkspace(prov);
      if (typeof App !== "undefined" && App.showToast) App.showToast("Encrypted configuration saved");
      if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
    } catch (_) {
      if (typeof App !== "undefined" && App.showToast) App.showToast("Failed to save provider config", true);
    }
  },

  async syncProvider(prov) {
    this.providerSyncing[prov] = true;
    this.updateProviderHubBadges();
    if (this.selectedApp === prov) this.renderProviderWorkspace(prov);
    try {
      const res = await fetch(`/api/linked/${prov}/sync`, { method: "POST" });
      const data = await res.json();
      this._phase3ReceivedAt = Date.now();
      this.phase3Overview = data.providers || this.phase3Overview;
      const sr = data.sync || {};
      if (sr.ok) {
        if (typeof App !== "undefined" && App.showToast) {
          const remNote = sr.auto_reminded ? ` (${sr.auto_reminded} reminders added)` : "";
          App.showToast(`Synced ${sr.count || 0} items${remNote}`);
        }
        if (sr.auto_reminded && typeof Dashboard !== "undefined" && Dashboard.refresh) {
          Dashboard.refresh();
        }
      } else if (typeof App !== "undefined" && App.showToast) {
        App.showToast(sr.error || "Sync failed", true);
      }
    } catch (_) {
      if (typeof App !== "undefined" && App.showToast) App.showToast("Sync request failed", true);
    } finally {
      this.providerSyncing[prov] = false;
      this.updateProviderHubBadges();
      if (this.selectedApp === prov) this.renderProviderWorkspace(prov);
      if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
    }
  },

  async disconnectProvider(prov) {
    if (typeof App !== "undefined" && App.confirmAction) {
      const ok = await App.confirmAction({
        title: `Disconnect ${prov.toUpperCase()}?`,
        confirmLabel: "Disconnect & Clear",
        danger: true,
      });
      if (!ok) return;
    }
    try {
      const res = await fetch(`/api/linked/${prov}`, { method: "DELETE" });
      if (!res.ok) return;
      const data = await res.json();
      this._phase3ReceivedAt = Date.now();
      this.phase3Overview = data.providers || {};
      this.providerSettingsOpen = false;
      this.updateProviderHubBadges();
      if (this.selectedApp === prov) this.renderProviderWorkspace(prov);
      if (typeof App !== "undefined" && App.showToast) App.showToast(`Disconnected ${prov}`);
      if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
    } catch (_) {}
  },

  async remindProviderItem(itemId) {
    try {
      const selectedDate = (typeof Dashboard !== "undefined" && Dashboard.selectedDate) ? Dashboard.selectedDate : null;
      const res = await fetch(`/api/linked/items/${itemId}/remind`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ reminder_date: selectedDate }),
      });
      if (!res.ok) return;
      const data = await res.json();
      this._phase3ReceivedAt = Date.now();
      this.phase3Overview = data.providers || this.phase3Overview;
      if (this.PHASE3_IDS.includes(this.selectedApp)) this.renderProviderWorkspace(this.selectedApp);
      if (typeof Dashboard !== "undefined" && Dashboard.loadReminders) Dashboard.loadReminders();
      if (typeof App !== "undefined" && App.haptic) App.haptic("light");
      if (typeof App !== "undefined" && App.showToast) {
        App.showToast(data.already_reminded ? "Reminder already active on Dashboard" : `Added labelled Reminder: ${data.reminder?.title || ""}`);
      }
      if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
    } catch (_) {}
  },

  async submitQuickProviderReminder(event, prov) {
    if (event && event.preventDefault) event.preventDefault();
    const title = (document.getElementById("linkedQuickRemTitle")?.value || "").trim();
    const reminderDate = (document.getElementById("linkedQuickRemDate")?.value || "").trim() || null;
    if (!title) return;
    try {
      const res = await fetch(`/api/linked/${prov}/remind`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title, reminder_date: reminderDate }),
      });
      if (!res.ok) return;
      const data = await res.json();
      this.providerQuickRemindOpen = false;
      if (this.selectedApp === prov) this.renderProviderWorkspace(prov);
      if (typeof Dashboard !== "undefined" && Dashboard.loadReminders) Dashboard.loadReminders();
      if (typeof App !== "undefined" && App.showToast) {
        App.showToast(`Created Reminder: ${data.reminder?.title || title}`);
      }
      if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
    } catch (_) {}
  },

  /* --- eDimension Status Pill & Streamlined .ics Rail --- */

  computeFeedSyncStatus() {
    if (this.isSyncing) {
      return { text: "Refreshing…", cls: "is-connected" };
    }
    const feed = this.overview?.feed || {};
    const hasUrl = Boolean((feed.feed_url || "").trim());
    if (!hasUrl) {
      return { text: "Disconnected", cls: "is-idle" };
    }
    if (feed.last_status === "error") {
      return { text: "Sync Error", cls: "is-error" };
    }
    if (!feed.enabled) {
      return { text: "Manual", cls: "is-idle" };
    }

    const intervalMin = Math.max(5, Number(feed.sync_interval_minutes || 30));
    let remainingMin = intervalMin;
    if (typeof feed.next_refresh_seconds === "number" && Number.isFinite(feed.next_refresh_seconds)) {
      const sinceMs = this._overviewReceivedAt ? Math.max(0, Date.now() - this._overviewReceivedAt) : 0;
      const remSec = Math.max(0, feed.next_refresh_seconds - sinceMs / 1000);
      remainingMin = Math.ceil(remSec / 60);
    }
    let label = `Refresh in ${remainingMin}m`;
    if (remainingMin <= 0) label = "Refresh due";
    else if (remainingMin === 1) label = "Refresh in 1m";
    else if (remainingMin >= 60) {
      const hrs = Math.floor(remainingMin / 60);
      const mins = remainingMin % 60;
      label = mins > 0 ? `Refresh in ${hrs}h ${mins}m` : `Refresh in ${hrs}h`;
    }
    return { text: label, cls: "is-connected" };
  },

  updateSyncStatusPill() {
    const status = this.computeFeedSyncStatus();
    const railStatusPill = document.getElementById("edimStatusPill");
    const railStatusLabel = document.getElementById("edimStatusLabel");
    if (railStatusPill) railStatusPill.className = `linked-status-pill ${status.cls}`;
    if (railStatusLabel) railStatusLabel.textContent = status.text;

    const counts = this.overview?.counts || {};
    const totalUpcoming = Number(counts.all_upcoming ?? ((counts.deadlines || 0) + (counts.classes || 0)));
    const hubMetaEdim = document.getElementById("linkedHubMetaEdim");
    if (hubMetaEdim) {
      hubMetaEdim.textContent = `${totalUpcoming} upcoming · ${status.text}`;
    }
  },

  updateWebviewMonolithBadge(wvStatus) {
    const badgeEl = document.getElementById("linkedHubBadgeEdim");
    if (badgeEl) {
      badgeEl.textContent = wvStatus?.running ? "Live · Streaming" : "Live";
      badgeEl.classList.toggle("is-connected", Boolean(wvStatus?.running));
    }
    this.updateSyncStatusPill();
  },

  toggleFeedSettings(forceState) {
    const pop = document.getElementById("edimFeedSettingsPopover");
    if (!pop) return;
    const isCurrentlyOpen = pop.style.display === "block";
    const next = typeof forceState === "boolean" ? forceState : !isCurrentlyOpen;
    this.feedSettingsOpen = next;
    pop.style.display = next ? "block" : "none";
    pop.classList.toggle("is-open", next);
    if (next && typeof EdimensionWebview !== "undefined" && EdimensionWebview.toggleVaultPopover) {
      EdimensionWebview.toggleVaultPopover(false);
    }
    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
  },

  escapeHtml(str) {
    if (str === null || str === undefined) return "";
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;");
  },

  formatDueShort(dtStr) {
    if (!dtStr) return "No due date";
    const s = String(dtStr).trim();
    const parts = s.split(" ");
    const datePart = parts[0];
    const timePart = parts[1] ? parts[1].slice(0, 5) : "";
    try {
      const [y, m, d] = datePart.split("-").map(Number);
      const dt = new Date(y, m - 1, d);
      const dayLabel = dt.toLocaleDateString([], { weekday: "short", month: "short", day: "numeric" });
      return timePart ? `${dayLabel} · ${timePart}` : dayLabel;
    } catch (_) {
      return s;
    }
  },

  formatRelativeDays(daysUntil) {
    const n = Number(daysUntil);
    if (!Number.isFinite(n)) return "";
    if (n <= 0) return "Today";
    if (n === 1) return "Tomorrow";
    return `In ${n}d`;
  },

  setUpcomingWindow(win = "14d") {
    this.upcomingWindow = win === "all" ? "all" : "14d";
    this.renderFeedList();
    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
  },

  async refresh(showFeedback = false) {
    try {
      const [edimRes, p3Res] = await Promise.all([
        fetch("/api/integrations/edimension"),
        fetch("/api/linked/overview"),
      ]);
      if (edimRes.ok) {
        const data = await edimRes.json();
        this.overview = data;
        this.renderOverview(data);
      }
      if (p3Res.ok) {
        const pdata = await p3Res.json();
        this._phase3ReceivedAt = Date.now();
        this.phase3Overview = pdata.providers || {};
        this.updateProviderHubBadges();
        if (this.PHASE3_IDS.includes(this.selectedApp)) {
          this.renderProviderWorkspace(this.selectedApp);
        }
      }
      if (this.selectedApp === null) {
        requestAnimationFrame(() => this.layoutConstellation());
      }
      if (showFeedback && typeof App !== "undefined" && App.showToast) {
        App.showToast("Linked Apps telemetry refreshed");
      }
    } catch (e) {
      console.warn("Failed to refresh Linked Apps overview:", e);
    }
  },

  updateNavBadge(unreadCount) {
    const navBadge = document.getElementById("linkedAppsNavBadge");
    if (navBadge) {
      const n = Number(unreadCount || 0);
      navBadge.textContent = String(n);
      navBadge.style.display = n > 0 ? "inline-flex" : "none";
    }
  },

  renderOverview(data) {
    this._overviewReceivedAt = Date.now();
    const feed = data?.feed || {};
    const counts = data?.counts || {};
    this.updateNavBadge(counts.unread_announcements || 0);
    this.updateSyncStatusPill();

    const hasUrl = Boolean((feed.feed_url || "").trim());
    const totalUpcoming = Number(counts.all_upcoming ?? ((counts.deadlines || 0) + (counts.classes || 0)));
    const hasData = totalUpcoming > 0;

    const urlInput = document.getElementById("edimFeedUrlInput");
    if (urlInput && document.activeElement !== urlInput) {
      urlInput.value = feed.feed_url || "";
    }
    const enabledChk = document.getElementById("edimEnabledToggle");
    if (enabledChk) enabledChk.checked = Boolean(feed.enabled);
    const intervalSel = document.getElementById("edimIntervalSelect");
    if (intervalSel) intervalSel.value = String(feed.sync_interval_minutes || 30);
    const autoRemChk = document.getElementById("edimAutoRemToggle");
    if (autoRemChk) autoRemChk.checked = feed.auto_reminders !== false;

    const disconnectBtn = document.getElementById("edimDisconnectBtn");
    if (disconnectBtn) {
      disconnectBtn.style.display = (hasUrl || hasData) ? "inline-flex" : "none";
    }

    const dashBadge = document.getElementById("dashboardEdimCountBadge");
    if (dashBadge) {
      const badgeCount = Number(counts.unimported_upcoming ?? ((counts.deadlines || 0) + (counts.classes || 0)));
      dashBadge.textContent = String(badgeCount);
      dashBadge.style.display = badgeCount > 0 ? "inline-flex" : "none";
    }

    this.renderFeedList();
    if (this.pickerOpen) {
      this.renderDashboardPicker();
    }

    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
  },

  renderFeedList() {
    const container = document.getElementById("linkedFeedContainer");
    if (!container) return;
    const data = this.overview || {};

    const allItems = Array.isArray(data.all_upcoming_items) ? data.all_upcoming_items : [];
    const deadlines14 = Array.isArray(data.upcoming_deadlines) ? data.upcoming_deadlines : [];
    const classes14 = Array.isArray(data.upcoming_classes) ? data.upcoming_classes : [];
    const allDeadlines = allItems.filter(it => it.item_type !== "event");
    const allClasses = allItems.filter(it => it.item_type === "event");

    const showAll = this.upcomingWindow === "all";
    const deadlines = showAll ? allDeadlines : deadlines14;
    const classes = showAll ? allClasses : classes14;
    const n14 = deadlines14.length + classes14.length;
    const nAll = allItems.length;

    const rangeBarHtml = nAll > 0 ? `
      <div class="linked-range-bar">
        <div class="edim-range-switch" role="tablist" aria-label="Upcoming window">
          <button type="button" class="edim-range-btn ${!showAll ? "active" : ""}" onclick="LinkedApps.setUpcomingWindow('14d')">
            14d (${n14})
          </button>
          <button type="button" class="edim-range-btn ${showAll ? "active" : ""}" onclick="LinkedApps.setUpcomingWindow('all')">
            All (${nAll})
          </button>
        </div>
        <button type="button" class="action-icon-btn linked-mini-btn" onclick="App.switchTab('dashboard'); setTimeout(() => LinkedApps.toggleDashboardPicker(true), 80);" title="Open Dashboard drag-in drawer">
          <i data-lucide="panel-right-open" style="width:12px;height:12px;"></i> Drag
        </button>
      </div>
    ` : "";

    if (deadlines.length === 0 && classes.length === 0) {
      if (nAll > 0 && !showAll) {
        container.innerHTML = `${rangeBarHtml}
          <div class="linked-empty-state">
            <i data-lucide="calendar-check" style="width:20px;height:20px;color:var(--accent-cyan);"></i>
            <div class="linked-empty-title">Clear for the next 14 days</div>
            <p class="linked-empty-sub">
              ${nAll} later school item${nAll === 1 ? "" : "s"} synced beyond 14 days.
              <button type="button" class="action-icon-btn linked-mini-btn is-accent" style="margin-top:8px;" onclick="LinkedApps.setUpcomingWindow('all')">Show All (${nAll})</button>
            </p>
          </div>
        `;
      } else {
        container.innerHTML = `
          <div class="linked-empty-state">
            <i data-lucide="calendar-clock" style="width:20px;height:20px;color:var(--accent-cyan);"></i>
            <div class="linked-empty-title">No upcoming .ics deadlines</div>
            <p class="linked-empty-sub">
              Click the gear icon above to link your Blackboard <code>.ics</code> calendar URL.
            </p>
            <button type="button" class="action-icon-btn linked-mini-btn is-accent" onclick="LinkedApps.toggleFeedSettings(true)">Configure .ics Feed</button>
          </div>
        `;
      }
      return;
    }

    let html = rangeBarHtml;
    const renderCards = (items, isEventList) => items.map(it => {
      const courseLbl = it.course_display || it.project_name || it.course_code || "";
      const dueStr = isEventList ? it.start_time : it.due_date;
      const endTime = isEventList && it.end_time_military ? ` – ${it.end_time_military}` : "";
      const rel = this.formatRelativeDays(it.days_until);
      const importedChip = it.is_imported
        ? `<span class="linked-promoted-chip"><i data-lucide="check-circle-2" style="width:11px;height:11px;"></i> In Dashboard</span>`
        : `<span class="linked-source-pill">${rel ? this.escapeHtml(rel) : "eDimension"}</span>`;
      return `
        <div class="linked-item-card is-compact">
          <div class="linked-item-top">
            <div class="linked-item-badges">
              ${courseLbl ? `<span class="linked-course-pill" style="border-color:color-mix(in srgb, ${this.escapeHtml(it.project_color || "var(--accent-cyan)")} 45%, transparent);">${this.escapeHtml(courseLbl)}</span>` : ""}
              ${importedChip}
            </div>
            <span class="linked-item-time font-mono">${this.escapeHtml(this.formatDueShort(dueStr))}${this.escapeHtml(endTime)}</span>
          </div>
          <div class="linked-item-title">${this.escapeHtml(it.title)}</div>
          <div class="linked-item-actions" style="margin-top:7px;">
            <button type="button" class="action-icon-btn linked-mini-btn is-accent" onclick="LinkedApps.pullItem(${it.id}, 'focus', false, false)">
              + Focus
            </button>
            <button type="button" class="action-icon-btn linked-mini-btn" onclick="LinkedApps.pullItem(${it.id}, 'trivial', false, false)">
              + Trivial
            </button>
            ${isEventList ? `<button type="button" class="action-icon-btn linked-mini-btn" onclick="LinkedApps.pullItem(${it.id}, 'event', false, false)">+ Event</button>` : ""}
          </div>
        </div>
      `;
    }).join("");

    if (deadlines.length > 0) {
      html += `
        <div class="linked-section-label">
          <span><i data-lucide="target" style="width:12px;height:12px;"></i> Deadlines (${deadlines.length})</span>
        </div>
        <div class="linked-list-stack">
          ${renderCards(deadlines, false)}
        </div>
      `;
    }

    if (classes.length > 0) {
      html += `
        <div class="linked-section-label" style="${deadlines.length > 0 ? "margin-top: 14px;" : ""}">
          <span><i data-lucide="calendar-days" style="width:12px;height:12px;"></i> Classes (${classes.length})</span>
        </div>
        <div class="linked-list-stack">
          ${renderCards(classes, true)}
        </div>
      `;
    }
    container.innerHTML = html;
  },

  async saveConfig(event) {
    if (event && event.preventDefault) event.preventDefault();
    const feedUrl = (document.getElementById("edimFeedUrlInput")?.value || "").trim();
    const enabled = Boolean(document.getElementById("edimEnabledToggle")?.checked);
    const syncInterval = Number(document.getElementById("edimIntervalSelect")?.value || 30);
    const autoReminders = Boolean(document.getElementById("edimAutoRemToggle")?.checked);

    try {
      const res = await fetch("/api/integrations/edimension", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          feed_url: feedUrl,
          enabled,
          sync_interval_minutes: syncInterval,
          auto_create_projects: false,
          auto_reminders: autoReminders,
        }),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        if (typeof App !== "undefined" && App.showToast) App.showToast(err.detail || "Could not save settings", true);
        return;
      }
      const data = await res.json();
      this.overview = data;
      this.renderOverview(data);
      if (typeof App !== "undefined" && App.showToast) App.showToast("eDimension sync settings saved");
    } catch (e) {
      if (typeof App !== "undefined" && App.showToast) App.showToast("Failed to save eDimension config", true);
    }
  },

  async syncNow() {
    const btns = document.querySelectorAll("#edimSyncNowCardBtn");
    btns.forEach(b => { b.disabled = true; });
    this.isSyncing = true;
    this.updateSyncStatusPill();
    try {
      const urlInput = (document.getElementById("edimFeedUrlInput")?.value || "").trim();
      if (urlInput && urlInput !== (this.overview?.feed?.feed_url || "").trim()) {
        await this.saveConfig();
      }
      const res = await fetch("/api/integrations/edimension/sync", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({}),
      });
      const data = await res.json();
      this.overview = data;
      this.isSyncing = false;
      this.renderOverview(data);

      const syncInfo = data.sync || {};
      if (syncInfo.ok) {
        const pastNote = syncInfo.skipped_past ? ` · ${syncInfo.skipped_past} past skipped` : "";
        const msg = syncInfo.status === "not_modified"
          ? "eDimension up to date (no changes)"
          : `Synced eDimension: ${syncInfo.created || 0} new, ${syncInfo.updated || 0} updated${pastNote}`;
        if (typeof App !== "undefined" && App.showToast) App.showToast(msg);
      } else {
        if (typeof App !== "undefined" && App.showToast) App.showToast(syncInfo.error || "Sync failed", true);
      }
    } catch (e) {
      this.isSyncing = false;
      this.updateSyncStatusPill();
      if (typeof App !== "undefined" && App.showToast) App.showToast("Error triggering eDimension sync", true);
    } finally {
      this.isSyncing = false;
      btns.forEach(b => { b.disabled = false; });
      this.updateSyncStatusPill();
    }
  },

  async importIcsFile(inputEl) {
    const file = inputEl?.files?.[0];
    if (!file) return;
    try {
      const icsText = await file.text();
      const res = await fetch("/api/integrations/edimension/sync", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ics_content: icsText }),
      });
      const data = await res.json();
      this.overview = data;
      this.renderOverview(data);
      const s = data.sync || {};
      if (s.ok) {
        if (typeof App !== "undefined" && App.showToast) {
          const pastNote = s.skipped_past ? ` (${s.skipped_past} past skipped)` : "";
          App.showToast(`Imported ${s.active_synced ?? s.total_parsed ?? 0} upcoming items${pastNote}`);
        }
      } else if (typeof App !== "undefined" && App.showToast) {
        App.showToast(s.error || "Invalid ICS file", true);
      }
    } catch (e) {
      if (typeof App !== "undefined" && App.showToast) App.showToast("Failed to read ICS file", true);
    } finally {
      inputEl.value = "";
    }
  },

  async disconnectFeed() {
    if (typeof App !== "undefined" && App.confirmAction) {
      const ok = await App.confirmAction({
        title: "Disconnect eDimension feed?",
        confirmLabel: "Disconnect & Purge Synced Items",
        danger: true,
      });
      if (!ok) return;
    }
    try {
      const res = await fetch("/api/integrations/edimension?purge_items=true", { method: "DELETE" });
      if (!res.ok) return;
      const data = await res.json();
      this.overview = data;
      this.renderOverview(data);
      if (typeof Dashboard !== "undefined" && Dashboard.refresh) Dashboard.refresh();
      if (typeof App !== "undefined" && App.showToast) App.showToast("Disconnected eDimension & cleared synced items");
    } catch (e) {
      if (typeof App !== "undefined" && App.showToast) App.showToast("Failed to disconnect feed", true);
    }
  },

  /* --- Floating Dashboard Drag-In Picker Drawer --- */

  toggleDashboardPicker(forceState) {
    const drawer = document.getElementById("edimensionPickerDrawer");
    const triggerBtn = document.getElementById("dashboardEdimPickerBtn");
    if (!drawer) return;

    const nextOpen = typeof forceState === "boolean" ? forceState : !this.pickerOpen;
    this.pickerOpen = nextOpen;
    drawer.classList.toggle("is-open", nextOpen);
    document.body.classList.toggle("edim-drawer-open", nextOpen);
    drawer.setAttribute("aria-hidden", nextOpen ? "false" : "true");
    if (triggerBtn) triggerBtn.classList.toggle("active", nextOpen);

    if (nextOpen) {
      this.initDashboardDropZones();
      this.renderDashboardPicker();
      if (!this.overview) {
        this.refresh(false);
      }
      if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
    }
  },

  setPickerWindow(win = "14d") {
    this.pickerWindow = win === "all" ? "all" : "14d";
    const b14 = document.getElementById("edimPickerRange14");
    const bAll = document.getElementById("edimPickerRangeAll");
    if (b14) b14.classList.toggle("active", this.pickerWindow === "14d");
    if (bAll) bAll.classList.toggle("active", this.pickerWindow === "all");
    this.renderDashboardPicker();
    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
  },

  setPickerQuery(q) {
    this.pickerQuery = (q || "").trim().toLowerCase();
    this.renderDashboardPicker();
    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
  },

  renderDashboardPicker() {
    const listEl = document.getElementById("edimPickerList");
    if (!listEl) return;

    const data = this.overview || {};
    const allItems = Array.isArray(data.all_upcoming_items) ? data.all_upcoming_items : [];
    const n14 = allItems.filter(x => x.within_14d).length;
    const b14 = document.getElementById("edimPickerRange14");
    const bAll = document.getElementById("edimPickerRangeAll");
    if (b14) b14.textContent = `Next 14d (${n14})`;
    if (bAll) bAll.textContent = `All Upcoming (${allItems.length})`;

    const q = this.pickerQuery;
    const filtered = allItems.filter(it => {
      if (this.pickerWindow === "14d" && !it.within_14d) return false;
      if (!q) return true;
      const hay = `${it.title || ""} ${it.project_name || ""} ${it.course_code || ""} ${it.description || ""}`.toLowerCase();
      return hay.includes(q);
    });

    if (filtered.length === 0) {
      const hasUrl = Boolean((data.feed?.feed_url || "").trim());
      listEl.innerHTML = `
        <div class="edim-picker-empty">
          <i data-lucide="graduation-cap" style="width:22px;height:22px;color:var(--accent-cyan);"></i>
          <div class="edim-picker-empty-title">${allItems.length === 0 ? "No eDimension items synced yet" : "No matching upcoming items"}</div>
          <p class="edim-picker-empty-sub">
            ${allItems.length === 0
              ? (hasUrl ? "Click Sync above to fetch upcoming eDimension deadlines &amp; classes." : "Link your Blackboard .ics URL under Linked Apps to browse and drag school tasks onto your Dashboard.")
              : (this.pickerWindow === "14d" ? "Try switching to All Upcoming or clearing your search filter." : "Try clearing your search filter.")}
          </p>
          ${allItems.length === 0 ? `<button type="button" class="action-icon-btn linked-mini-btn is-accent" onclick="LinkedApps.toggleDashboardPicker(false); App.switchTab('linked'); LinkedApps.selectApp('edimension');">Open Linked Apps</button>` : ""}
        </div>
      `;
      return;
    }

    listEl.innerHTML = filtered.map(it => {
      const isEv = it.item_type === "event";
      const dueRaw = isEv ? it.start_time : it.due_date;
      const rel = this.formatRelativeDays(it.days_until);
      const courseLbl = it.project_name || it.course_code || "eDimension";
      const color = it.project_color || "var(--accent-cyan)";
      const inDashChip = it.is_imported
        ? `<span class="linked-promoted-chip"><i data-lucide="check-circle-2" style="width:10px;height:10px;"></i> In Dashboard</span>`
        : `<span class="linked-source-pill">${this.escapeHtml(rel || (isEv ? "Event" : "Deadline"))}</span>`;

      return `
        <article class="edim-picker-card ${it.is_imported ? "is-imported" : ""}"
                 draggable="true"
                 data-edim-id="${it.id}"
                 data-edim-type="${this.escapeHtml(it.item_type)}"
                 ondragstart="LinkedApps.handleItemDragStart(event, ${it.id})"
                 ondragend="LinkedApps.handleItemDragEnd()">
          <div class="edim-picker-card-top">
            <div class="linked-item-badges">
              <span class="linked-course-pill" style="border-color:color-mix(in srgb, ${this.escapeHtml(color)} 48%, transparent);">${this.escapeHtml(courseLbl)}</span>
              ${inDashChip}
            </div>
            <span class="edim-drag-grip" title="Drag onto Dashboard card">
              <i data-lucide="grip-vertical" style="width:13px;height:13px;"></i>
            </span>
          </div>
          <div class="edim-picker-card-title">${this.escapeHtml(it.title)}</div>
          <div class="edim-picker-card-meta font-mono">
            <span>${this.escapeHtml(this.formatDueShort(dueRaw))}${isEv && it.end_time_military ? ` – ${this.escapeHtml(it.end_time_military)}` : ""}</span>
          </div>
          <div class="edim-picker-card-actions">
            <button type="button" class="action-icon-btn linked-mini-btn is-accent" onclick="LinkedApps.pullItem(${it.id}, 'focus', false)" title="Add as Focus Task">
              + Focus
            </button>
            <button type="button" class="action-icon-btn linked-mini-btn" onclick="LinkedApps.pullItem(${it.id}, 'trivial', false)" title="Add as Trivial Task">
              + Trivial
            </button>
            <button type="button" class="action-icon-btn linked-mini-btn" onclick="LinkedApps.pullItem(${it.id}, '${isEv ? "event" : "focus"}', true)" title="Pull &amp; pin in Tasking Priority">
              + Priority
            </button>
            ${isEv ? `<button type="button" class="action-icon-btn linked-mini-btn" onclick="LinkedApps.pullItem(${it.id}, 'event', false)" title="Add as Event">+ Event</button>` : ""}
          </div>
        </article>
      `;
    }).join("");
  },

  handleItemDragStart(event, itemId) {
    const allItems = this.overview?.all_upcoming_items || [];
    const item = allItems.find(x => Number(x.id) === Number(itemId));
    if (!item) return;

    this._activeDragItem = item;
    document.body.classList.add("edim-dragging");
    if (event && event.dataTransfer) {
      try {
        event.dataTransfer.setData("application/x-pettr-edimension", JSON.stringify({
          id: item.id,
          item_type: item.item_type || "deadline",
        }));
      } catch (_) {}
      try {
        event.dataTransfer.setData("text/plain", `edimension-item:${item.id}:${item.item_type || "deadline"}`);
      } catch (_) {}
      event.dataTransfer.effectAllowed = "copy";
    }
  },

  handleItemDragEnd() {
    this._activeDragItem = null;
    document.body.classList.remove("edim-dragging");
    document.querySelectorAll(".edim-drop-hover").forEach(el => el.classList.remove("edim-drop-hover"));
  },

  isDraggingEdimensionItem(event) {
    if (this._activeDragItem) return true;
    const types = event?.dataTransfer?.types ? Array.from(event.dataTransfer.types) : [];
    return types.includes("application/x-pettr-edimension");
  },

  extractDragPayload(event) {
    const dt = event && event.dataTransfer;
    if (dt) {
      try {
        const raw = dt.getData("application/x-pettr-edimension");
        if (raw) {
          const parsed = JSON.parse(raw);
          if (parsed && parsed.id) return parsed;
        }
      } catch (_) {}
      try {
        const txt = dt.getData("text/plain") || "";
        if (txt.startsWith("edimension-item:")) {
          const [, idStr, itype] = txt.split(":");
          const idNum = Number(idStr);
          if (Number.isFinite(idNum) && idNum > 0) {
            return { id: idNum, item_type: itype || "deadline" };
          }
        }
      } catch (_) {}
    }
    if (this._activeDragItem) {
      return { id: this._activeDragItem.id, item_type: this._activeDragItem.item_type || "deadline" };
    }
    return null;
  },

  initDashboardDropZones() {
    const zones = [
      { id: "focusCardSection", tier: "focus" },
      { id: "trivialCardSection", tier: "trivial" },
      { id: "eventsCardSection", tier: "event" },
    ];
    for (const z of zones) {
      const el = document.getElementById(z.id);
      if (!el || el.dataset.edimDropBound === "1") continue;
      el.dataset.edimDropBound = "1";
      el.classList.add("edim-drop-zone");

      el.addEventListener("dragover", (e) => {
        if (!this.isDraggingEdimensionItem(e)) return;
        e.preventDefault();
        if (e.dataTransfer) e.dataTransfer.dropEffect = "copy";
        el.classList.add("edim-drop-hover");
      }, true);

      el.addEventListener("dragleave", (e) => {
        if (!el.contains(e.relatedTarget)) {
          el.classList.remove("edim-drop-hover");
        }
      });

      el.addEventListener("drop", async (e) => {
        el.classList.remove("edim-drop-hover");
        const payload = this.extractDragPayload(e);
        if (!payload || !payload.id) return;
        e.preventDefault();
        e.stopPropagation();
        this.handleItemDragEnd();
        await this.pullItem(payload.id, z.tier, false);
      }, true);
    }
  },

  async pullItem(itemId, targetTier = "focus", pinToDailyOrder = false, useSelectedDashboardDate = true) {
    try {
      const selectedDate = (useSelectedDashboardDate && typeof Dashboard !== "undefined" && Dashboard.selectedDate)
        ? Dashboard.selectedDate
        : null;
      const res = await fetch(`/api/integrations/edimension/items/${itemId}/pull`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          target_tier: targetTier,
          target_date: selectedDate,
          pin_to_daily_order: Boolean(pinToDailyOrder),
        }),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        if (typeof App !== "undefined" && App.showToast) App.showToast(err.detail || "Could not pull eDimension item", true);
        return;
      }
      const data = await res.json();
      this.overview = data;
      this.renderOverview(data);
      if (this.pickerOpen) {
        this.renderDashboardPicker();
      }
      if (typeof App !== "undefined" && App.haptic) App.haptic("light");
      if (typeof Dashboard !== "undefined" && Dashboard.refresh) await Dashboard.refresh();
      if (typeof Timeline !== "undefined" && Timeline.refresh) Timeline.refresh();

      const labelMap = { focus: "Focus Tasks", trivial: "Trivial Tasks", event: "Events" };
      const where = pinToDailyOrder
        ? `${labelMap[targetTier] || "Dashboard"} & Tasking Priority`
        : (labelMap[targetTier] || "Dashboard");
      const title = data.created?.title || "Item";
      const evDateHint = (data.entity_type === "event" && data.created?.start_time)
        ? ` (${this.formatDueShort(data.created.start_time)})`
        : "";
      if (typeof App !== "undefined" && App.showToast) {
        App.showToast(`Pulled into ${where}${evDateHint}: ${title}`);
      }
    } catch (e) {
      if (typeof App !== "undefined" && App.showToast) App.showToast("Failed to pull eDimension item", true);
    }
  },
};

window.LinkedApps = LinkedApps;
