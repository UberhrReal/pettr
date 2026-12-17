/**
 * PETTR Linked Apps Controller — Frameless Constellation Hub, Morphing Dock, eDimension & Phase 3 Providers
 *
 * Manages the frameless Magnetic 3D Constellation Hub floating over PETTR's background,
 * the morphing Top App Switcher Dock, SUTD eDimension (.ics + Webview), and Phase 3 integrations
 * (GitHub, Outlook, Gmail — clearly labelled Reminders only, zero autonomous task spawning).
 */
const LinkedApps = {
  BRAND_SVGS: {
    edimension: '<svg class="linked-brand-svg" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M12 3L2.2 8.1L12 13.2L21.8 8.1L12 3Z" fill="#ffffff" stroke="#ffffff" stroke-width="1.4" stroke-linejoin="round"/><path d="M5.8 10.6V15.5C5.8 17.4 8.6 19.1 12 19.1C15.4 19.1 18.2 17.4 18.2 15.5V10.6" stroke="#ffffff" stroke-width="1.8" stroke-linecap="round"/><path d="M20.4 9.2V15.3" stroke="#fbbf24" stroke-width="1.9" stroke-linecap="round"/><circle cx="20.4" cy="16.5" r="1.4" fill="#fbbf24"/></svg>',
    github: '<svg class="linked-brand-svg" viewBox="0 0 24 24" fill="#ffffff" aria-hidden="true"><path d="M12 .5C5.65.5.5 5.65.5 12a11.5 11.5 0 0 0 7.86 10.92c.58.1.79-.25.79-.56v-2.16c-3.2.7-3.87-1.36-3.87-1.36-.52-1.33-1.28-1.68-1.28-1.68-1.05-.72.08-.7.08-.7 1.16.08 1.77 1.19 1.77 1.19 1.03 1.76 2.7 1.25 3.36.96.1-.75.4-1.25.73-1.54-2.55-.29-5.24-1.28-5.24-5.68 0-1.26.45-2.28 1.19-3.09-.12-.29-.52-1.47.11-3.06 0 0 .97-.31 3.17 1.18a11 11 0 0 1 5.77 0c2.2-1.49 3.17-1.18 3.17-1.18.63 1.59.23 2.77.11 3.06.74.81 1.19 1.83 1.19 3.09 0 4.41-2.69 5.39-5.25 5.67.41.36.78 1.07.78 2.15v3.19c0 .31.21.67.8.56A11.5 11.5 0 0 0 23.5 12C23.5 5.65 18.35.5 12 .5Z"/></svg>',
    outlook: '<svg class="linked-brand-svg" viewBox="0 0 24 24" fill="none" aria-hidden="true"><rect x="8.8" y="4.4" width="12.8" height="15.2" rx="2.2" fill="#38bdf8" stroke="#e0f2fe" stroke-width="1.2"/><path d="M9.2 8.2L15.2 12.6L21.2 8.2" stroke="#ffffff" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"/><rect x="2" y="6.2" width="11.2" height="11.6" rx="2.4" fill="#0284c7" stroke="#bae6fd" stroke-width="1.1"/><circle cx="7.6" cy="12" r="2.8" stroke="#ffffff" stroke-width="1.9" fill="none"/></svg>',
    gmail: '<svg class="linked-brand-svg" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M2.5 7.4C2.5 6.2 3.85 5.5 4.85 6.2L7 7.8V18.2H4.2C3.26 18.2 2.5 17.44 2.5 16.5V7.4Z" fill="#4285F4"/><path d="M21.5 7.4C21.5 6.2 20.15 5.5 19.15 6.2L17 7.8V18.2H19.8C20.74 18.2 21.5 17.44 21.5 16.5V7.4Z" fill="#34A853"/><path d="M17 7.8L12 11.55L7 7.8V12.55L12 16.3L17 12.55V7.8Z" fill="#EA4335"/><path d="M2.5 7.4L7 10.8V7.8L4.85 6.2C3.85 5.5 2.5 6.2 2.5 7.4Z" fill="#C5221F"/><path d="M21.5 7.4L17 10.8V7.8L19.15 6.2C20.15 5.5 21.5 6.2 21.5 7.4Z" fill="#FBBC05"/></svg>',
    gdrive: '<svg class="linked-brand-svg" viewBox="0 0 87.3 78" fill="none" aria-hidden="true"><path d="m6.6 66.85 3.85 6.65c.8 1.4 1.95 2.5 3.3 3.3l13.75-23.8H0c0 1.55.4 3.1 1.2 4.5z" fill="#0066da"/><path d="M43.65 25 29.9 1.2C28.55 2 27.4 3.1 26.6 4.5L1.2 48.5C.4 49.9 0 51.45 0 53h27.5z" fill="#00ac47"/><path d="M73.55 76.8c1.35-.8 2.5-1.9 3.3-3.3l1.6-2.75 7.65-13.25c.8-1.4 1.2-2.95 1.2-4.5H59.8l5.85 11.5z" fill="#ea4335"/><path d="M43.65 25 57.4 1.2C56.05.4 54.5 0 52.9 0H34.4c-1.6 0-3.15.45-4.5 1.2z" fill="#00832d"/><path d="M59.8 53H27.5L13.75 76.8c1.35.8 2.9 1.2 4.5 1.2h50.8c1.6 0 3.15-.45 4.5-1.2z" fill="#2684fc"/><path d="M73.4 26.5l-12.7-22c-.8-1.4-1.95-2.5-3.3-3.3L43.65 25 59.8 53h27.45c0-1.55-.4-3.1-1.2-4.5z" fill="#ffba00"/></svg>',
  },

  APPS: [
    {
      id: "edimension",
      name: "SUTD eDimension",
      shortName: "eDimension",
      icon: "graduation-cap",
      accentColor: "#14b8a6",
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
      id: "github",
      name: "GitHub",
      shortName: "GitHub",
      icon: "git-pull-request",
      accentColor: "#8b5cf6",
      accentVar: "--focus-indigo",
      statusText: "Live",
      phase: "Phase 3 · Reminders Only",
      tagline: "Personal & organization repos, PR reviews & alerts — labelled Reminders only.",
      categories: [
        { key: "repo", label: "Repositories" },
        { key: "pr_review", label: "PR Reviews" },
        { key: "assigned", label: "Assigned" },
        { key: "notification", label: "Alerts" },
        { key: "all", label: "All" },
      ],
      secretLabel: "Personal Access Token (Classic recommended)",
      secretPlaceholder: "ghp_... or github_pat_...",
      usernamePlaceholder: "GitHub Handle (optional — auto-detected)",
      helpText: "Classic PAT with repo, read:org & notifications is required for Alerts (authorize SAML SSO if your org enforces it).",
      guideSteps: "GitHub -> Settings -> Developer settings -> Personal access tokens -> Tokens (classic) -> select repo, read:org, notifications. Handle is auto-detected; never spawns PETTR tasks.",
    },
    {
      id: "outlook",
      name: "Outlook",
      shortName: "Outlook",
      icon: "mail",
      accentColor: "#0ea5e9",
      accentVar: "--accent-blue",
      statusText: "Webview",
      phase: "Phase 3 · Outlook Webview + Reminders",
      tagline: "Live persistent Outlook Web portal — no university IMAP required.",
      categories: [
        { key: "flagged", label: "Flagged" },
        { key: "unread", label: "Unread" },
        { key: "all", label: "All" },
      ],
      secretLabel: "Microsoft 365 SSO Password or Graph Token",
      secretPlaceholder: "SSO password (for Webview Vault) or Graph token",
      usernamePlaceholder: "SUTD Email / Outlook Account",
      helpText: "Uses the persistent embedded Outlook Web session (shared 2FA cookies). Optionally save a Graph token if IT IMAP is disabled.",
      guideSteps: "Launch Outlook Web below and sign in once with Microsoft 2FA. Save your SUTD Network ID in Vault for 1-click autofill.",
    },
    {
      id: "gmail",
      name: "Gmail",
      shortName: "Gmail",
      icon: "inbox",
      accentColor: "#f43f5e",
      accentVar: "--urgent-orange",
      statusText: "Live",
      phase: "Phase 3 · Reminders Only",
      tagline: "Full inbox reader, Load More & toggleable Reminders (7-day auto-remind cutoff).",
      categories: [
        { key: "all", label: "All" },
        { key: "starred", label: "Starred" },
        { key: "unread", label: "Unread" },
        { key: "inbox", label: "Inbox" },
      ],
      secretLabel: "Google App Password (16-char IMAP)",
      secretPlaceholder: "xxxx xxxx xxxx xxxx",
      usernamePlaceholder: "you@gmail.com",
      helpText: "Enable Google 2-Step Verification first, then create an App Password. Auto-reminders only check starred mail from the last 7 days.",
      guideSteps: "1) Enable 2-Step Verification on Google Account. 2) Security -> 2-Step Verification -> App passwords -> create one for 'PETTR'. 3) Enter your full @gmail.com address & 16-char password.",
    },
    {
      id: "gdrive",
      name: "Google Drive",
      shortName: "Drive",
      icon: "hard-drive",
      accentColor: "#10b981",
      accentVar: "--accent-cyan",
      statusText: "OAuth 2.0",
      phase: "OAuth 2.0 · Secure Workspace",
      tagline: "Browse folders, read docs inline, upload files, and download securely via OAuth 2.0.",
      guideSteps: "In Google Cloud Console enable Google Drive API. Under Google Auth Platform -> Audience pick External (personal Gmail accounts cannot set User Type to Internal), keep Publishing status in 'Testing' (never Publish App), and add your Drive Gmail under Test users. Add PETTR's Drive callback URI to a Web application OAuth Client, then click Reuse Calendar Client (or Save) and Authorize Drive.",
    },
  ],

  PHASE3_IDS: ["github", "outlook", "gmail"],

  COURSE_COLOR_PALETTE: [
    "#38bdf8", "#10b981", "#f59e0b", "#f43f5e",
    "#a855f7", "#3b82f6", "#84cc16", "#fb923c",
    "#ec4899", "#14b8a6", "#6366f1", "#ef4444",
    "#eab308", "#06b6d4", "#d946ef", "#22c55e",
  ],

  selectedApp: null, // null -> Frameless Hub; "edimension" | "github" | "outlook" | "gmail"
  focusedHubIndex: 0,
  upcomingWindow: "14d",
  isSyncing: false,
  providerSyncing: {},
  providerCategoryFilter: "all",
  githubOrgFilter: "all",
  githubQuery: "",
  gmailOffset: 0,
  loadingMoreGmail: false,
  expandedEmailId: null,
  loadingEmailId: null,
  emailBodies: {},
  activeGithubRepo: null,
  githubRepoCache: {},
  githubRepoLoading: false,
  githubRepoError: "",
  githubRepoTab: "overview",
  expandedGithubItemId: null,
  githubDetailCache: {},
  loadingGithubDetailId: null,
  providerSettingsOpen: false,
  providerQuickRemindOpen: false,
  coursesOpen: false,
  pickerOpen: false,
  pickerWindow: "14d",
  pickerQuery: "",
  feedSettingsOpen: false,
  gdriveStatus: null,
  gdriveRedirectUri: "",
  gdriveFiles: [],
  gdriveFolderStack: [{ id: "root", name: "My Drive" }],
  gdriveView: "browse",
  gdriveQuery: "",
  gdriveLoading: false,
  gdriveUploading: false,
  gdriveSettingsOpen: false,
  gdriveNewFolderOpen: false,
  gdriveSelectedFile: null,
  gdrivePreview: null,
  gdrivePreviewLoading: false,
  gdrivePreviewExpanded: false,
  gdriveNextPageToken: "",
  gdriveSearchTimer: null,
  _activeDragItem: null,
  _escapeBound: false,
  _outsideBound: false,
  _hubBound: false,
  _hubResizeObserver: null,
  _hubLeaveTimer: null,
  _lastHoveredHubIndex: -1,
  _settlingTimer: null,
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
          } else if (this.coursesOpen) {
            this.toggleCoursesPopover(false);
          } else if (this.feedSettingsOpen) {
            this.toggleFeedSettings(false);
          } else if (this.providerSettingsOpen) {
            this.toggleProviderSettings(false);
          } else if (this.providerQuickRemindOpen) {
            this.toggleProviderQuickRemind(false);
          } else if (this.gdrivePreviewExpanded) {
            this.toggleGdrivePreviewExpand(false);
          } else if (this.gdriveSettingsOpen) {
            this.toggleGdriveSettings(false);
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

        // 5. Click outside Courses Manager popover -> dismiss
        if (this.coursesOpen) {
          const cPop = document.getElementById("edimCoursesPopover");
          const cBtn = document.getElementById("edimCoursesBtn");
          if (cPop && !cPop.contains(tgt) && (!cBtn || !cBtn.contains(tgt))) {
            this.toggleCoursesPopover(false);
          }
        }

        // 6. Click outside Google Drive settings popover -> dismiss
        if (this.gdriveSettingsOpen) {
          const gPop = document.getElementById("gdriveSettingsPopover");
          const gBtn = document.getElementById("gdriveGearBtn");
          if (gPop && !gPop.contains(tgt) && (!gBtn || !gBtn.contains(tgt))) {
            this.toggleGdriveSettings(false);
          }
        }
      });
    }
    if (!this._refreshPillTimer) {
      this._refreshPillTimer = setInterval(() => {
        if (document.hidden) return;
        const tabLinked = document.getElementById("tabLinked");
        if (!tabLinked || !tabLinked.classList.contains("active")) return;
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

    this.initKineticHubTitles();
    this.layoutKineticHubTitles();
    this.renderHubTicker();
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(() => this.layoutKineticHubTitles());
    }

    const slots = Array.from(deck.querySelectorAll(".linked-slate-slot"));
    const bays = Array.from(deck.querySelectorAll(".linked-slate-bay"));
    const cards = Array.from(deck.querySelectorAll(".linked-monolith-card"));
    const faces = cards.map((card, i) => card.querySelector(".linked-book-face") || bays[i] || card);
    const tiltResetters = [];
    const bayPointerControllers = [];

    const clearPendingLeave = () => {
      if (this._hubLeaveTimer) {
        clearTimeout(this._hubLeaveTimer);
        this._hubLeaveTimer = null;
      }
    };

    const scheduleDeckReset = () => {
      clearPendingLeave();
      if (this._isLaunchingApp || hub.classList.contains("is-launching")) return;
      this._hubLeaveTimer = setTimeout(() => {
        this._hubLeaveTimer = null;
        if (this._isLaunchingApp || hub.classList.contains("is-launching")) return;
        tiltResetters.forEach((fn) => fn());
        this.setHoveredHubIndex(-1);
      }, 65);
    };

    cards.forEach((card, idx) => {
      const hitTarget = faces[idx] || bays[idx] || card;
      const tiltState = {
        tx: 0, ty: 0, gx: 50, gy: 30, px: 0, py: 0,
        curTx: 0, curTy: 0, curGx: 50, curGy: 30, curPx: 0, curPy: 0,
        rafId: 0
      };
      const tickTilt = () => {
        tiltState.curTx += (tiltState.tx - tiltState.curTx) * 0.16;
        tiltState.curTy += (tiltState.ty - tiltState.curTy) * 0.16;
        tiltState.curGx += (tiltState.gx - tiltState.curGx) * 0.22;
        tiltState.curGy += (tiltState.gy - tiltState.curGy) * 0.22;
        tiltState.curPx += (tiltState.px - tiltState.curPx) * 0.2;
        tiltState.curPy += (tiltState.py - tiltState.curPy) * 0.2;
        card.style.setProperty("--tilt-x", `${tiltState.curTx.toFixed(2)}deg`);
        card.style.setProperty("--tilt-y", `${tiltState.curTy.toFixed(2)}deg`);
        card.style.setProperty("--glare-x", `${tiltState.curGx.toFixed(1)}%`);
        card.style.setProperty("--glare-y", `${tiltState.curGy.toFixed(1)}%`);
        card.style.setProperty("--ptr-x", tiltState.curPx.toFixed(3));
        card.style.setProperty("--ptr-y", tiltState.curPy.toFixed(3));
        card.style.setProperty("--glare-angle", `${(120 + tiltState.curPx * 18 - tiltState.curPy * 10).toFixed(1)}deg`);
        const settled =
          Math.abs(tiltState.tx - tiltState.curTx) < 0.04 &&
          Math.abs(tiltState.ty - tiltState.curTy) < 0.04 &&
          Math.abs(tiltState.gx - tiltState.curGx) < 0.25 &&
          Math.abs(tiltState.gy - tiltState.curGy) < 0.25 &&
          Math.abs(tiltState.px - tiltState.curPx) < 0.01 &&
          Math.abs(tiltState.py - tiltState.curPy) < 0.01;
        if (!settled) {
          tiltState.rafId = requestAnimationFrame(tickTilt);
        } else {
          tiltState.rafId = 0;
        }
      };
      const scheduleTilt = () => {
        if (!tiltState.rafId) tiltState.rafId = requestAnimationFrame(tickTilt);
      };

      const resetCard = () => {
        tiltState.tx = 0;
        tiltState.ty = 0;
        tiltState.gx = 50;
        tiltState.gy = 30;
        tiltState.px = 0;
        tiltState.py = 0;
        scheduleTilt();
      };
      tiltResetters.push(resetCard);

      const updatePointerOnBay = (clientX, clientY) => {
        const rect = hitTarget.getBoundingClientRect();
        if (!rect.width || !rect.height) return;
        const px = Math.max(0, Math.min(1, (clientX - rect.left) / rect.width));
        const py = Math.max(0, Math.min(1, (clientY - rect.top) / rect.height));
        tiltState.px = (px - 0.5) * 2;
        tiltState.py = (py - 0.5) * 2;
        tiltState.ty = (px - 0.5) * 14;
        tiltState.tx = (0.5 - py) * 10;
        tiltState.gx = px * 100;
        tiltState.gy = py * 100;
        scheduleTilt();
      };
      bayPointerControllers.push(updatePointerOnBay);

      const activateHighlight = () => {
        if (this._isLaunchingApp || hub.classList.contains("is-launching")) return;
        clearPendingLeave();
        this.focusedHubIndex = idx;
        tiltResetters.forEach((fn, i) => {
          if (i !== idx) fn();
        });
        this.setHoveredHubIndex(idx);
      };

      card.addEventListener("focus", activateHighlight);
      card.addEventListener("blur", () => {
        resetCard();
        scheduleDeckReset();
      });
    });

    const hitInRect = (rect, cx, cy, pad = 0) =>
      rect && rect.width > 10 && cx >= rect.left - pad && cx <= rect.right + pad && cy >= rect.top - pad && cy <= rect.bottom + pad;

    const deckHoverDisabled = () => typeof window !== "undefined" && window.innerWidth <= 768;

    // Unified front-to-back pointer hit-test matching physical bookstack order (slot 0 < 1 < 2 < 3)
    deck.addEventListener("pointermove", (e) => {
      if (deckHoverDisabled()) return;
      if (this._isLaunchingApp || hub.classList.contains("is-launching")) return;
      clearPendingLeave();
      const cx = e.clientX;
      const cy = e.clientY;

      let hitIdx = -1;
      for (let i = faces.length - 1; i >= 0; i--) {
        if (hitInRect(faces[i].getBoundingClientRect(), cx, cy, 0)) {
          hitIdx = i;
          break;
        }
      }

      if (hitIdx >= 0) {
        if (this._lastHoveredHubIndex !== hitIdx) {
          this.focusedHubIndex = hitIdx;
          tiltResetters.forEach((fn, i) => {
            if (i !== hitIdx) fn();
          });
          this.setHoveredHubIndex(hitIdx);
        }
        bayPointerControllers[hitIdx]?.(cx, cy);
      } else if (this._lastHoveredHubIndex >= 0) {
        // Keep deck engaged while pointer glides through the inter-card shift gap
        let minL = Infinity;
        let maxR = -Infinity;
        let minT = Infinity;
        let maxB = -Infinity;
        for (let i = 0; i < faces.length; i++) {
          const r = faces[i].getBoundingClientRect();
          if (r.width > 10) {
            minL = Math.min(minL, r.left);
            maxR = Math.max(maxR, r.right);
            minT = Math.min(minT, r.top);
            maxB = Math.max(maxB, r.bottom);
          }
        }
        const insideEnvelope = cx >= minL && cx <= maxR && cy >= minT && cy <= maxB;
        if (!insideEnvelope) {
          scheduleDeckReset();
        }
      } else {
        scheduleDeckReset();
      }
    });

    deck.addEventListener("pointerenter", clearPendingLeave);
    deck.addEventListener("pointerleave", scheduleDeckReset);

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
          requestAnimationFrame(() => {
            this.layoutConstellation();
            this.layoutKineticHubTitles();
          });
        }
      });
      this._hubResizeObserver.observe(hub);
    }
  },

  initKineticHubTitles() {
    document.querySelectorAll("#linkedMonolithDeck .linked-monolith-title").forEach((titleEl) => {
      if (titleEl.dataset.kineticInit === "1") return;
      const raw = (titleEl.textContent || "").trim();
      titleEl.dataset.kineticInit = "1";
      titleEl.dataset.rawTitle = raw;
      titleEl.setAttribute("aria-label", raw);
      titleEl.innerHTML = "";
      Array.from(raw).forEach((ch) => {
        const span = document.createElement("span");
        span.className = "linked-title-ch";
        span.setAttribute("aria-hidden", "true");
        span.textContent = ch === " " ? "\u00A0" : ch;
        titleEl.appendChild(span);
      });
    });
  },

  layoutKineticHubTitles() {
    const titles = Array.from(document.querySelectorAll("#linkedMonolithDeck .linked-monolith-title"));
    if (titles.length === 0) return;
    titles.forEach((titleEl) => {
      const spans = Array.from(titleEl.querySelectorAll(".linked-title-ch"));
      if (spans.length === 0) return;
      const n = spans.length;
      const colCenterX = 21;
      const stepY = n >= 9 ? 19.5 : (n >= 7 ? 24 : 28);
      const startY = n >= 9 ? 15 : (n >= 7 ? 18 : 22);
      spans.forEach((ch, idx) => {
        const w = ch.offsetWidth || 12;
        const cx = (ch.offsetLeft || idx * 12) + w * 0.5;
        const vx = Math.round((colCenterX - cx) * 10) / 10;
        const vy = Math.round((startY + idx * stepY) * 10) / 10;
        ch.style.setProperty("--vx", `${vx}px`);
        ch.style.setProperty("--vy", `${vy}px`);
        ch.style.setProperty("--ch-delay", `${idx * 18}ms`);
        ch.style.setProperty("--ch-rev-delay", `${(n - 1 - idx) * 14}ms`);
      });
    });
  },

  setHoveredHubIndex(idx) {
    const hub = document.getElementById("linkedAppsHub");
    const deck = document.getElementById("linkedMonolithDeck");
    const prevIdx = this._lastHoveredHubIndex;
    if (prevIdx === idx && ((idx >= 0 && deck?.dataset.hoveredIndex === String(idx)) || (idx < 0 && !deck?.dataset.hoveredIndex))) {
      return;
    }
    this._lastHoveredHubIndex = idx;

    if (this._settlingTimer) {
      clearTimeout(this._settlingTimer);
      this._settlingTimer = null;
    }
    if (deck) {
      if (idx >= 0) deck.dataset.hoveredIndex = String(idx);
      else delete deck.dataset.hoveredIndex;
    }
    const slots = Array.from(document.querySelectorAll(".linked-slate-slot"));
    slots.forEach((el, i) => {
      const wasPrev = prevIdx >= 0 && i === prevIdx && i !== idx;
      el.classList.toggle("is-settling-slot", wasPrev);
      el.classList.toggle("is-active-slot", idx >= 0 && i === idx);
    });
    const bays = Array.from(document.querySelectorAll(".linked-slate-bay"));
    bays.forEach((el, i) => {
      const wasPrev = prevIdx >= 0 && i === prevIdx && i !== idx;
      el.classList.toggle("is-settling", wasPrev);
      el.classList.toggle("is-pulled", idx >= 0 && i === idx);
      el.classList.toggle("is-shift-left", idx >= 0 && i < idx);
      el.classList.toggle("is-shift-right", idx >= 0 && i > idx);
      el.classList.toggle("is-receded", idx >= 0 && i !== idx);
    });
    if (prevIdx >= 0 && prevIdx !== idx) {
      this._settlingTimer = setTimeout(() => {
        bays.forEach((el) => el.classList.remove("is-settling"));
        slots.forEach((el) => el.classList.remove("is-settling-slot"));
        this._settlingTimer = null;
      }, 480);
    }
    document.querySelectorAll(".linked-monolith-card").forEach((el, i) => {
      el.classList.toggle("is-focused", idx >= 0 && i === idx);
    });
    if (hub) {
      if (idx >= 0 && bays[idx]) {
        const appId = bays[idx].dataset.appId || "";
        const appObj = this.APPS.find(a => a.id === appId);
        if (appObj?.accentColor) {
          hub.style.setProperty("--shelf-active-accent", appObj.accentColor);
        } else if (appObj?.accentVar) {
          hub.style.setProperty("--shelf-active-accent", `var(${appObj.accentVar})`);
        }
      } else {
        hub.style.setProperty("--shelf-active-accent", "#14b8a6");
      }
    }
  },

  layoutConstellation() {
    const svg = document.getElementById("linkedConstellationSvg");
    if (svg) svg.innerHTML = "";
  },

  _clearExpandTimers() {
    if (Array.isArray(this._expandTimers)) {
      this._expandTimers.forEach(t => clearTimeout(t));
    }
    this._expandTimers = [];
    this._isLaunchingApp = false;
    const hub = document.getElementById("linkedAppsHub");
    if (hub) hub.classList.remove("is-launching");
    document.querySelectorAll(".linked-slate-bay").forEach(el => {
      el.classList.remove("is-pivoting", "is-dimmed-launch", "is-settling");
    });
    document.querySelectorAll(".linked-slate-slot").forEach(el => {
      el.classList.remove("is-pivoting-slot", "is-active-slot", "is-settling-slot");
    });
    document.querySelectorAll(".linked-draw-overlay, .linked-slate-expander, .linked-slide-viewport").forEach(el => el.remove());
    const stage = document.getElementById("linkedAppStage");
    if (stage) {
      stage.classList.remove("is-drawing-panels", "is-revealing-content", "is-expanding-in");
      stage.style.transition = "";
      stage.style.transform = "";
      stage.style.opacity = "";
    }
  },

  selectApp(appId, sourceEl = null) {
    const valid = this.APPS.some(a => a.id === appId);
    if (!valid) return;
    if (this.selectedApp === appId) return;
    const fromHub = this.selectedApp === null;
    const appObj = this.APPS.find(a => a.id === appId);
    const cardEl = sourceEl || document.querySelector(`.linked-monolith-card[data-app-id="${appId}"]`);
    const reduceMotion = typeof window !== "undefined" && window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const isFlatGrid = typeof window !== "undefined" && window.matchMedia && window.matchMedia("(max-width: 820px), (hover: none)").matches;

    if (fromHub && cardEl && !reduceMotion && !isFlatGrid && cardEl.offsetWidth > 40 && cardEl.offsetHeight > 40) {
      this._clearExpandTimers();
      if (this._hubLeaveTimer) {
        clearTimeout(this._hubLeaveTimer);
        this._hubLeaveTimer = null;
      }
      this._isLaunchingApp = true;
      const hub = document.getElementById("linkedAppsHub");
      const targetBay = cardEl.closest(".linked-slate-bay");
      const targetSlot = cardEl.closest(".linked-slate-slot");
      if (hub) hub.classList.add("is-launching");
      document.querySelectorAll(".linked-monolith-card").forEach(c => {
        c.style.setProperty("--tilt-x", "0deg");
        c.style.setProperty("--tilt-y", "0deg");
      });
      document.querySelectorAll(".linked-slate-slot").forEach(s => {
        s.classList.toggle("is-pivoting-slot", s === targetSlot);
        s.classList.toggle("is-active-slot", s === targetSlot);
      });
      document.querySelectorAll(".linked-slate-bay").forEach(b => {
        b.classList.remove("is-receded", "is-shift-left", "is-shift-right", "is-settling");
        if (b === targetBay) {
          b.classList.add("is-pulled", "is-pivoting");
        } else {
          b.classList.remove("is-pulled", "is-pivoting");
          b.classList.add("is-dimmed-launch");
        }
      });

      this._expandTimers.push(setTimeout(() => {
        const flatRect = cardEl.getBoundingClientRect();
        this._isLaunchingApp = false;
        if (hub) hub.classList.remove("is-launching");
        document.querySelectorAll(".linked-slate-bay").forEach(b => b.classList.remove("is-pivoting", "is-dimmed-launch"));
        document.querySelectorAll(".linked-slate-slot").forEach(s => s.classList.remove("is-pivoting-slot", "is-active-slot"));
        this._commitAppSelection(appId, appObj, cardEl, flatRect);
      }, 280));
      if (typeof App !== "undefined" && App.haptic) App.haptic("light");
      return;
    }

    if (!fromHub && !reduceMotion) {
      const prevIdx = this.APPS.findIndex(a => a.id === this.selectedApp);
      const nextIdx = this.APPS.findIndex(a => a.id === appId);
      const dir = (nextIdx >= 0 && prevIdx >= 0 && nextIdx >= prevIdx) ? 1 : -1;
      this._clearExpandTimers();
      this._animateAppSlide(dir, () => this._commitAppSelection(appId, appObj, cardEl, null));
      if (typeof App !== "undefined" && App.haptic) App.haptic("light");
      return;
    }

    this._clearExpandTimers();
    const startRect = (fromHub && cardEl && !reduceMotion && cardEl.offsetWidth > 40 && cardEl.offsetHeight > 40)
      ? cardEl.getBoundingClientRect()
      : null;
    this._commitAppSelection(appId, appObj, cardEl, startRect);
    if (typeof App !== "undefined" && App.haptic) App.haptic("light");
  },

  _animateAppSlide(dir, commitFn) {
    const stage = document.getElementById("linkedAppStage");
    const r = stage ? stage.getBoundingClientRect() : null;
    if (!stage || !r || r.width < 60 || r.height < 60) {
      commitFn();
      return;
    }

    const viewport = document.createElement("div");
    viewport.className = "linked-slide-viewport";
    viewport.style.left = `${r.left}px`;
    viewport.style.top = `${r.top}px`;
    viewport.style.width = `${r.width}px`;
    viewport.style.height = `${r.height}px`;

    const ghost = document.createElement("div");
    ghost.className = "linked-slide-ghost";
    const stageClone = stage.cloneNode(true);
    stageClone.removeAttribute("id");
    stageClone.querySelectorAll("[id]").forEach((el) => el.removeAttribute("id"));
    ghost.appendChild(stageClone);
    viewport.appendChild(ghost);
    document.body.appendChild(viewport);

    commitFn();

    stage.style.transition = "none";
    stage.style.transform = `translate3d(${dir * 100}%, 0, 0)`;
    stage.style.opacity = "0.35";
    void stage.offsetWidth;

    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        ghost.style.transform = `translate3d(${-dir * 100}%, 0, 0)`;
        ghost.style.opacity = "0.12";
        stage.style.transition = "transform 0.38s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.34s ease";
        stage.style.transform = "translate3d(0, 0, 0)";
        stage.style.opacity = "1";
      });
    });

    this._expandTimers = this._expandTimers || [];
    this._expandTimers.push(setTimeout(() => {
      viewport.remove();
      stage.style.transition = "";
      stage.style.transform = "";
      stage.style.opacity = "";
    }, 410));
  },

  _commitAppSelection(appId, appObj, cardEl, startRect = null) {
    this.selectedApp = appId;
    this.providerCategoryFilter = appId === "github" ? "repo" : "all";
    this.githubOrgFilter = "all";
    this.githubQuery = "";
    this.activeGithubRepo = null;
    this.githubRepoTab = "overview";
    this.expandedGithubItemId = null;
    this.providerSettingsOpen = false;
    this.providerQuickRemindOpen = false;
    this.coursesOpen = false;
    const idx = this.APPS.findIndex(a => a.id === appId);
    if (idx >= 0) this.focusedHubIndex = idx;
    this.toggleFeedSettings(false);
    this.toggleCoursesPopover(false);
    this.gdriveSettingsOpen = false;
    this.syncStageState(true);

    if (startRect && startRect.width > 40 && startRect.height > 40) {
      this._animateSlateExpand(appObj, cardEl, startRect);
    }
  },

  _animateSlateExpand(appObj, cardEl, startRect) {
    const stage = document.getElementById("linkedAppStage");
    if (!stage) return;

    this._expandTimers = [];
    const resolvedAccent = appObj?.accentColor || (appObj?.accentVar ? `var(${appObj.accentVar})` : "#14b8a6");
    const brandIconHtml = this.BRAND_SVGS[appObj?.id] || `<i data-lucide="${this.escapeHtml(appObj?.icon || "blocks")}" style="width:22px;height:22px;"></i>`;

    // Hold stage content while we trace out panel boundaries cleanly first
    stage.classList.add("is-drawing-panels");
    void stage.offsetWidth;

    const panels = Array.from(stage.querySelectorAll(".column-card, .edim-webview-shell"))
      .filter(el => el.offsetWidth > 60 && el.offsetHeight > 60);
    const panelRects = panels.map(el => el.getBoundingClientRect());
    const stageRect = stage.getBoundingClientRect();

    let targetLeft = stageRect.width > 120 ? stageRect.left : Math.max(20, (window.innerWidth - 960) / 2);
    let targetTop = stageRect.height > 120 ? stageRect.top : Math.max(120, startRect.top - 40);
    let targetW = stageRect.width > 120 ? stageRect.width : Math.min(980, window.innerWidth - 40);
    let targetH = stageRect.height > 120 ? Math.min(stageRect.height, window.innerHeight - targetTop - 24) : 440;
    if (panelRects.length > 0) {
      targetLeft = Math.min(...panelRects.map(r => r.left));
      targetTop = Math.min(...panelRects.map(r => r.top));
      targetW = Math.max(...panelRects.map(r => r.right)) - targetLeft;
      targetH = Math.max(...panelRects.map(r => r.bottom)) - targetTop;
    }

    const overlay = document.createElement("div");
    overlay.className = "linked-draw-overlay";

    const expander = document.createElement("div");
    expander.className = "linked-slate-expander";
    expander.style.setProperty("--app-accent", resolvedAccent);
    expander.style.left = `${startRect.left}px`;
    expander.style.top = `${startRect.top}px`;
    expander.style.width = `${startRect.width}px`;
    expander.style.height = `${startRect.height}px`;
    const iconCls = appObj?.id === "edimension" ? "is-edim" : `is-${appObj?.id || "edim"}`;
    expander.innerHTML = `
      <div class="linked-slate-expander-head">
        <span class="linked-monolith-icon ${iconCls}">${brandIconHtml}</span>
        <span class="linked-slate-expander-title">${this.escapeHtml(appObj?.name || "")}</span>
      </div>
    `;
    overlay.appendChild(expander);

    const ns = "http://www.w3.org/2000/svg";
    const drawSvg = document.createElementNS(ns, "svg");
    drawSvg.setAttribute("class", "linked-draw-svg");
    drawSvg.setAttribute("viewBox", `0 0 ${window.innerWidth} ${window.innerHeight}`);
    const rectsForDraw = panelRects.length > 0 ? panelRects : [{ left: targetLeft, top: targetTop, width: targetW, height: targetH }];
    rectsForDraw.forEach((r) => {
      const rw = Math.max(24, r.width);
      const rh = Math.max(24, r.height);
      const perim = Math.ceil(2 * (rw + rh));

      const fillRect = document.createElementNS(ns, "rect");
      fillRect.setAttribute("class", "linked-draw-rect-glow");
      fillRect.setAttribute("x", String(r.left.toFixed(1)));
      fillRect.setAttribute("y", String(r.top.toFixed(1)));
      fillRect.setAttribute("width", String(rw.toFixed(1)));
      fillRect.setAttribute("height", String(rh.toFixed(1)));
      fillRect.setAttribute("rx", "18");
      fillRect.style.setProperty("--draw-accent", resolvedAccent);
      drawSvg.appendChild(fillRect);

      const strokeRect = document.createElementNS(ns, "rect");
      strokeRect.setAttribute("class", "linked-draw-rect");
      strokeRect.setAttribute("x", String(r.left.toFixed(1)));
      strokeRect.setAttribute("y", String(r.top.toFixed(1)));
      strokeRect.setAttribute("width", String(rw.toFixed(1)));
      strokeRect.setAttribute("height", String(rh.toFixed(1)));
      strokeRect.setAttribute("rx", "18");
      strokeRect.style.setProperty("--draw-accent", resolvedAccent);
      strokeRect.style.setProperty("--perim", String(perim));
      drawSvg.appendChild(strokeRect);
    });
    overlay.appendChild(drawSvg);
    document.body.appendChild(overlay);
    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();

    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        expander.classList.add("is-expanding");
        expander.style.left = `${targetLeft}px`;
        expander.style.top = `${targetTop}px`;
        expander.style.width = `${targetW}px`;
        expander.style.height = `${targetH}px`;
      });
    });

    this._expandTimers.push(setTimeout(() => {
      drawSvg.classList.add("is-drawing");
      expander.classList.add("is-dissolving");
    }, 95));

    this._expandTimers.push(setTimeout(() => {
      stage.classList.remove("is-drawing-panels");
      stage.classList.add("is-revealing-content");
      overlay.classList.add("is-done");
    }, 410));

    this._expandTimers.push(setTimeout(() => {
      overlay.remove();
      stage.classList.remove("is-revealing-content");
      this._expandTimers = [];
    }, 750));
  },

  returnToHub() {
    this._clearExpandTimers();
    this.selectedApp = null;
    this.activeGithubRepo = null;
    this.expandedGithubItemId = null;
    this.providerSettingsOpen = false;
    this.providerQuickRemindOpen = false;
    this.gdriveSettingsOpen = false;
    this.setHoveredHubIndex(-1);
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
    const viewGdrive = document.getElementById("linkedViewGdrive");
    const viewPrev = document.getElementById("linkedViewPreview");

    const hasApp = this.selectedApp !== null;
    const isEdim = this.selectedApp === "edimension";
    const isPhase3 = this.PHASE3_IDS.includes(this.selectedApp);
    const isGdrive = this.selectedApp === "gdrive";
    const isPreview = hasApp && !isEdim && !isPhase3 && !isGdrive;

    if (pane) {
      pane.dataset.state = hasApp ? "app" : "hub";
      pane.dataset.activeApp = this.selectedApp || "";
      if (animate) {
        pane.classList.add("is-morphing");
        setTimeout(() => pane.classList.remove("is-morphing"), 340);
      }
    }
    if (hub) {
      hub.style.display = hasApp ? "none" : "flex";
      hub.setAttribute("aria-hidden", hasApp ? "true" : "false");
      if (!hasApp) {
        requestAnimationFrame(() => this.layoutKineticHubTitles());
      }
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
    if (viewGdrive) {
      viewGdrive.style.display = isGdrive ? "block" : "none";
      if (isGdrive) this.loadGdriveWorkspace(false);
    }
    if (viewPrev) {
      viewPrev.style.display = isPreview ? "block" : "none";
      if (isPreview) this.renderAppPreview(this.selectedApp);
    }

    if (typeof EdimensionWebview !== "undefined" && EdimensionWebview.onViewVisible) {
      if (isEdim) {
        EdimensionWebview.onViewVisible(true, "edimension");
      } else if (this.selectedApp === "outlook") {
        EdimensionWebview.onViewVisible(true, "outlook");
      } else {
        EdimensionWebview.onViewVisible(false);
      }
    }
    if (!hasApp) {
      requestAnimationFrame(() => {
        this.layoutConstellation();
        setTimeout(() => this.layoutConstellation(), 120);
      });
    }
    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
  },

  renderAppPreview(appId) {
    const container = document.getElementById("linkedViewPreview");
    if (!container) return;
    const app = this.APPS.find(a => a.id === appId);
    if (!app) return;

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
    if (prov === "outlook" && !creds.has_credentials) {
      return { text: "Webview", cls: "is-connected", connected: true };
    }
    if (!creds.has_credentials) {
      return { text: "Disconnected", cls: "is-idle", connected: false };
    }
    if (cfg.last_status === "error") {
      return { text: "Sync Error", cls: "is-error", connected: true };
    }
    if (!cfg.enabled) {
      return { text: "Connected", cls: "is-connected", connected: true };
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

  getProviderAccountLabel(prov) {
    const pdata = this.phase3Overview?.[prov] || {};
    const cfg = pdata.config || {};
    const creds = pdata.credentials || {};
    const raw = (creds.account_label || "").trim();
    if (prov === "github") {
      const handle = (cfg.extra?.handle || (raw && raw !== "github-token" ? raw : "") || "").trim();
      return handle ? `@${handle.replace(/^@/, "")}` : (creds.has_credentials ? (creds.masked_username || "Connected") : "");
    }
    return raw || creds.masked_username || "";
  },

  _renderHubPreview(elId, rows, fallbackText) {
    const el = document.getElementById(elId);
    if (!el) return;
    const valid = Array.isArray(rows) ? rows.filter(r => r && r.text).slice(0, 2) : [];
    if (valid.length === 0) {
      el.innerHTML = `<div class="linked-preview-empty">${this.escapeHtml(fallbackText || "No recent updates")}</div>`;
      return;
    }
    el.innerHTML = valid.map(r => `
      <div class="linked-preview-item">
        <span class="linked-preview-dot" aria-hidden="true"></span>
        <span class="linked-preview-text">${this.escapeHtml(r.text)}</span>
        ${r.tag ? `<span class="linked-preview-time font-mono">${this.escapeHtml(r.tag)}</span>` : ""}
      </div>
    `).join("");
  },

  updateProviderHubBadges() {
    for (const prov of this.PHASE3_IDS) {
      const st = this.computeProviderStatus(prov);
      const pdata = this.phase3Overview?.[prov] || {};
      const counts = pdata.counts || {};
      const items = Array.isArray(pdata.items) ? pdata.items : [];
      const acct = this.getProviderAccountLabel(prov);
      const cap = prov.charAt(0).toUpperCase() + prov.slice(1);
      const badgeEl = document.getElementById(`linkedHubBadge${cap}`);
      const metaEl = document.getElementById(`linkedHubMeta${cap}`);
      const dockDot = document.getElementById(`linkedDockDot${cap}`);
      if (badgeEl) {
        badgeEl.textContent = st.text;
        badgeEl.className = `linked-status-pill ${st.cls}`;
      }
      if (metaEl) {
        if (prov === "outlook" && !pdata.credentials?.has_credentials) {
          const cnt = Number(counts.total || 0);
          metaEl.textContent = cnt > 0 ? `M365 · ${cnt} update${cnt === 1 ? "" : "s"}` : "Outlook Web · Ready";
        } else if (!pdata.credentials?.has_credentials) {
          metaEl.textContent = prov === "github" ? "Connect token for updates" : "Sign in for inbox preview";
        } else {
          const itemCnt = Number(counts.total || 0);
          const remCnt = Number(counts.reminded || 0);
          const countLabel = `${itemCnt} item${itemCnt === 1 ? "" : "s"}${remCnt > 0 ? ` · ${remCnt} reminded` : ""}`;
          metaEl.textContent = acct ? `${acct} · ${countLabel}` : countLabel;
        }
      }
      const rows = items.slice(0, 2).map((it) => {
        let tag = "";
        if (it.is_reminded) tag = "Reminded";
        else if (it.category === "pr_review") tag = "PR";
        else if (it.category === "repo") tag = "Repo";
        else if (it.category === "assigned") tag = "Issue";
        else if (it.category === "notification") tag = "Alert";
        else if (it.subtitle) tag = String(it.subtitle).split("@")[0].trim().slice(0, 12);
        return { text: it.title || it.subtitle || "", tag };
      });
      const fallback = (prov === "outlook" && !pdata.credentials?.has_credentials)
        ? "Outlook Webview ready"
        : (pdata.credentials?.has_credentials ? "No recent updates" : `Connect ${cap} to sync`);
      this._renderHubPreview(`linkedHubPreview${cap}`, rows, fallback);
      if (dockDot) {
        dockDot.classList.toggle("is-live", st.connected);
      }
      const slotDot = document.getElementById(`linkedSlotDot${cap}`);
      if (slotDot) {
        slotDot.classList.toggle("is-live", st.connected);
      }
    }
    this.updateGdriveHubBadge();
    this.renderHubTicker();
    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
  },

  updateGdriveHubBadge() {
    const gd = this.gdriveStatus || {};
    const connected = Boolean(gd.connected);
    const badgeEl = document.getElementById("linkedHubBadgeGdrive");
    const metaEl = document.getElementById("linkedHubMetaGdrive");
    const dockDot = document.getElementById("linkedDockDotGdrive");
    const slotDot = document.getElementById("linkedSlotDotGdrive");
    if (badgeEl) {
      if (connected) {
        badgeEl.textContent = "Connected";
        badgeEl.className = "linked-status-pill is-connected";
      } else if (gd.last_status === "error") {
        badgeEl.textContent = "Error";
        badgeEl.className = "linked-status-pill is-error";
      } else {
        badgeEl.textContent = "Disconnected";
        badgeEl.className = "linked-status-pill is-idle";
      }
    }
    if (metaEl) {
      if (connected) {
        const recCnt = Array.isArray(gd.recent_files) ? gd.recent_files.length : 0;
        const quotaTxt = gd.storage_limit > 0
          ? `${this.formatByteSize(gd.storage_used)} / ${this.formatByteSize(gd.storage_limit)}`
          : `${recCnt} recent`;
        metaEl.textContent = gd.account_email ? `${gd.account_email} · ${quotaTxt}` : `Drive Ready · ${quotaTxt}`;
      } else {
        metaEl.textContent = gd.has_client_creds ? "Ready to authorize Drive" : "Connect Google Drive OAuth";
      }
    }
    const recents = Array.isArray(gd.recent_files) ? gd.recent_files : [];
    const rows = recents.slice(0, 2).map((f) => ({
      text: f.name || "Untitled file",
      tag: this.formatDriveTypeTag(f.mimeType),
    }));
    const fallback = connected ? "Browse & upload Drive files" : "Connect OAuth to view & transfer files";
    this._renderHubPreview("linkedHubPreviewGdrive", rows, fallback);
    if (dockDot) dockDot.classList.toggle("is-live", connected);
    if (slotDot) slotDot.classList.toggle("is-live", connected);
  },

  renderHubTicker() {
    const track = document.getElementById("linkedHubTickerTrack");
    if (!track) return;
    const briefs = [];

    // 1. eDimension upcoming items
    const deadlines = Array.isArray(this.overview?.upcoming_deadlines) ? this.overview.upcoming_deadlines : [];
    const classes = Array.isArray(this.overview?.upcoming_classes) ? this.overview.upcoming_classes : [];
    const edimSrc = deadlines.length > 0 ? deadlines : classes;
    if (edimSrc.length > 0) {
      edimSrc.slice(0, 2).forEach((it) => {
        const tag = it.due_date ? String(it.due_date).trim().slice(5, 10) : (it.course_code || "Due");
        briefs.push({
          appId: "edimension",
          appName: "eDimension",
          color: "#14b8a6",
          text: it.title || it.course_code || "Upcoming deadline",
          tag,
        });
      });
    } else {
      briefs.push({
        appId: "edimension",
        appName: "eDimension",
        color: "#14b8a6",
        text: (this.overview?.feed?.feed_url || "").trim() ? "Calendar synced · Up to date" : "Link .ics or launch portal",
        tag: "Live",
      });
    }

    // 2. GitHub notifications & repos
    const ghItems = Array.isArray(this.phase3Overview?.github?.items) ? this.phase3Overview.github.items : [];
    const ghPriority = ghItems.filter((it) => it.category !== "repo");
    const ghPick = [...ghPriority.slice(0, 2), ...ghItems.filter((it) => it.category === "repo").slice(0, 1)];
    if (ghPick.length > 0) {
      ghPick.slice(0, 2).forEach((it) => {
        const tag = it.category === "repo" ? "Repo" : (it.category === "pr_review" ? "PR" : "Alert");
        briefs.push({
          appId: "github",
          appName: "GitHub",
          color: "#8b5cf6",
          text: it.title || it.subtitle || "Repository activity",
          tag,
        });
      });
    } else {
      briefs.push({
        appId: "github",
        appName: "GitHub",
        color: "#8b5cf6",
        text: "Connect token for repo & alert briefs",
        tag: "Idle",
      });
    }

    // 3. Outlook status / synced items
    const olItems = Array.isArray(this.phase3Overview?.outlook?.items) ? this.phase3Overview.outlook.items : [];
    if (olItems.length > 0) {
      olItems.slice(0, 1).forEach((it) => {
        briefs.push({
          appId: "outlook",
          appName: "Outlook",
          color: "#0ea5e9",
          text: it.title || "M365 mail update",
          tag: "Mail",
        });
      });
    } else {
      briefs.push({
        appId: "outlook",
        appName: "Outlook",
        color: "#0ea5e9",
        text: "Outlook Webview ready",
        tag: "M365",
      });
    }

    // 4. Gmail unread / recent mail
    const gmItems = Array.isArray(this.phase3Overview?.gmail?.items) ? this.phase3Overview.gmail.items : [];
    if (gmItems.length > 0) {
      gmItems.slice(0, 2).forEach((it) => {
        const isUnread = Boolean(it.extra?.is_unread || it.category === "unread");
        const sender = it.subtitle ? String(it.subtitle).split("@")[0].trim().slice(0, 12) : "Inbox";
        briefs.push({
          appId: "gmail",
          appName: "Gmail",
          color: "#f43f5e",
          text: it.title || it.subtitle || "New email",
          tag: isUnread ? "Unread" : sender,
        });
      });
    } else {
      briefs.push({
        appId: "gmail",
        appName: "Gmail",
        color: "#f43f5e",
        text: "Connect Gmail for unread briefs",
        tag: "Idle",
      });
    }

    // 5. Google Drive recent files
    const gd = this.gdriveStatus || {};
    const gdRecents = Array.isArray(gd.recent_files) ? gd.recent_files : [];
    if (gd.connected && gdRecents.length > 0) {
      gdRecents.slice(0, 2).forEach((f) => {
        briefs.push({
          appId: "gdrive",
          appName: "Drive",
          color: "#10b981",
          text: f.name || "Drive file",
          tag: this.formatDriveTypeTag(f.mimeType),
        });
      });
    } else {
      briefs.push({
        appId: "gdrive",
        appName: "Drive",
        color: "#10b981",
        text: gd.connected ? "Google Drive connected · Ready" : "Connect Drive for secure file access",
        tag: gd.connected ? "Live" : "Idle",
      });
    }

    const renderChip = (b) => `
      <button type="button" class="linked-ticker-item" style="--ticker-accent:${b.color};" onclick="LinkedApps.selectApp('${b.appId}')">
        <span class="linked-ticker-dot" aria-hidden="true"></span>
        <span class="linked-ticker-app font-mono">${this.escapeHtml(b.appName)}</span>
        <span class="linked-ticker-text">${this.escapeHtml(b.text)}</span>
        ${b.tag ? `<span class="linked-ticker-tag font-mono">${this.escapeHtml(b.tag)}</span>` : ""}
      </button>
    `;
    const loopItems = briefs.length > 0 ? [...briefs, ...briefs] : [];
    track.innerHTML = loopItems.map(renderChip).join("");
    track.style.setProperty("--ticker-dur", `${Math.max(20, briefs.length * 6)}s`);
  },

  buildSignInHelpBadge(prov) {
    const app = this.APPS.find(a => a.id === prov);
    if (!app) return "";
    return `
      <span class="linked-signin-help-wrap" tabindex="0">
        <span class="linked-help-q" title="Sign-in instructions">?</span>
        <span class="linked-signin-help-pop">
          <strong>How to connect ${this.escapeHtml(app.shortName)}</strong><br>
          <span>${this.escapeHtml(app.guideSteps || app.helpText || "")}</span>
          <button type="button" class="action-icon-btn linked-mini-btn is-accent" style="margin-top:7px;" onclick="App.openLinkedAppsGuide()">Open User Guide &rarr;</button>
        </span>
      </span>
    `;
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
    this.activeGithubRepo = null;
    if (this.PHASE3_IDS.includes(this.selectedApp)) {
      this.renderProviderWorkspace(this.selectedApp);
    }
  },

  setGithubOrgFilter(org) {
    this.githubOrgFilter = org || "all";
    if (this.selectedApp === "github") {
      this.renderProviderWorkspace("github");
    }
  },

  setGithubQuery(q) {
    this.githubQuery = (q || "").trim().toLowerCase();
    if (this.selectedApp === "github") {
      this.renderProviderWorkspace("github", true);
    }
  },

  openOutlookInWebview() {
    this.selectApp("outlook");
  },

  renderProviderWorkspace(prov, preserveSearchFocus = false) {
    const dynamicHost = document.getElementById("linkedProviderDynamic") || document.getElementById("linkedViewProvider");
    const outlookSlot = document.getElementById("outlookWebviewSlot");
    if (!dynamicHost) return;
    const app = this.APPS.find(a => a.id === prov);
    if (!app) return;

    if (outlookSlot) {
      outlookSlot.style.display = prov === "outlook" ? "block" : "none";
    }

    const pdata = this.phase3Overview?.[prov] || {};
    const cfg = pdata.config || {};
    const creds = pdata.credentials || {};
    const st = this.computeProviderStatus(prov);
    const items = Array.isArray(pdata.items) ? pdata.items : [];
    const acctLabel = this.getProviderAccountLabel(prov);
    const savedInputUser = (creds.account_label && creds.account_label !== "github-token")
      ? creds.account_label
      : (cfg.extra?.handle || "");

    const filtered = items.filter(it => {
      if (prov === "gmail" && Number(this.expandedEmailId) === Number(it.id)) {
        return true;
      }
      if (this.providerCategoryFilter !== "all" && (it.category || "").toLowerCase() !== this.providerCategoryFilter) {
        return false;
      }
      if (prov === "github" && this.providerCategoryFilter === "repo") {
        const owner = String((it.extra && it.extra.owner) || it.subtitle || "").trim();
        if (this.githubOrgFilter !== "all" && owner.toLowerCase() !== this.githubOrgFilter.toLowerCase()) {
          return false;
        }
        if (this.githubQuery) {
          const hay = `${it.title || ""} ${it.snippet || ""} ${owner} ${(it.extra && it.extra.language) || ""}`.toLowerCase();
          if (!hay.includes(this.githubQuery)) return false;
        }
      }
      return true;
    });

    const authMode = (cfg.extra && cfg.extra.auth_mode) || "graph_token";

    // Build GitHub Organization / Owner chips for repository scrolling
    let githubRepoControlsHtml = "";
    if (prov === "github" && this.providerCategoryFilter === "repo" && !this.activeGithubRepo) {
      const owners = new Set();
      if (cfg.extra?.handle) owners.add(cfg.extra.handle);
      if (Array.isArray(cfg.extra?.orgs)) {
        cfg.extra.orgs.forEach(o => { if (o) owners.add(o); });
      }
      items.forEach(it => {
        if ((it.category || "") === "repo") {
          const ow = (it.extra && it.extra.owner) || it.subtitle;
          if (ow) owners.add(ow);
        }
      });
      const ownerList = Array.from(owners);
      githubRepoControlsHtml = `
        <div class="linked-github-repo-bar">
          <div class="linked-gh-search-wrap">
            <i data-lucide="search" style="width:12px;height:12px;color:var(--text-muted);flex-shrink:0;"></i>
            <input type="text" id="githubRepoSearchInput" class="edim-picker-search-input" placeholder="Filter repos..." value="${this.escapeHtml(this.githubQuery)}" oninput="LinkedApps.setGithubQuery(this.value)" autocomplete="off" data-lpignore="true">
          </div>
          <div class="linked-provider-cats">
            <button type="button" class="edim-range-btn ${this.githubOrgFilter === "all" ? "active" : ""}" onclick="LinkedApps.setGithubOrgFilter('all')">All Owners</button>
            ${ownerList.map(ow => `
              <button type="button" class="edim-range-btn ${this.githubOrgFilter.toLowerCase() === ow.toLowerCase() ? "active" : ""}" onclick="LinkedApps.setGithubOrgFilter('${this.escapeHtml(ow)}')">
                @${this.escapeHtml(ow)}
              </button>
            `).join("")}
          </div>
        </div>
      `;
    }

    let bodySectionHtml = "";
    if (prov === "outlook") {
      bodySectionHtml = "";
    } else if (prov === "github" && this.activeGithubRepo) {
      bodySectionHtml = this.renderGithubRepoInspectorHtml(app, pdata);
    } else {
      bodySectionHtml = `
        <div class="linked-provider-cats">
          ${(app.categories || []).map(c => `
            <button type="button" class="edim-range-btn ${this.providerCategoryFilter === c.key ? "active" : ""}" onclick="LinkedApps.setProviderCategoryFilter('${c.key}')">
              ${this.escapeHtml(c.label)}
            </button>
          `).join("")}
        </div>
        ${githubRepoControlsHtml}
        <div class="${prov === "github" && this.providerCategoryFilter === "repo" ? "linked-repo-grid" : "linked-provider-feed"}">
          ${filtered.length === 0 ? `
            <div class="linked-empty-state" style="grid-column:1 / -1;">
              <i data-lucide="${app.icon}" style="width:22px;height:22px;color:var(--linked-theme-accent, var(${app.accentVar}));"></i>
              <div class="linked-empty-title">${creds.has_credentials ? "No matching items" : `${this.escapeHtml(app.shortName)} disconnected`}</div>
              <button type="button" class="action-icon-btn linked-mini-btn is-accent" onclick="${creds.has_credentials ? `LinkedApps.syncProvider('${prov}')` : "LinkedApps.toggleProviderSettings(true)"}">
                ${creds.has_credentials ? "Sync Now" : `Connect ${this.escapeHtml(app.shortName)}`}
              </button>
            </div>
          ` : filtered.map(it => {
            if (prov === "github" && it.category === "repo") {
              const ex = it.extra || {};
              const fullParts = String(it.title || "").split("/");
              const ownerSlug = (fullParts.length >= 2 ? fullParts[0] : (ex.owner || "")).trim();
              const repoSlug = (fullParts.length >= 2 ? fullParts.slice(1).join("/") : (it.title || "")).trim();
              return `
                <article class="linked-item-card linked-repo-card is-repo-clickable" onclick="LinkedApps.openGithubRepo('${this.escapeHtml(ownerSlug)}', '${this.escapeHtml(repoSlug)}', ${it.id})">
                  <div class="linked-item-top">
                    <div class="linked-item-badges">
                      <span class="linked-course-pill">${ex.private ? "Private" : "Public"}</span>
                      ${ex.language ? `<span class="linked-due-chip font-mono">${this.escapeHtml(ex.language)}</span>` : ""}
                      ${it.is_reminded ? `<span class="linked-promoted-chip"><i data-lucide="bell-ring" style="width:11px;height:11px;"></i> Reminded</span>` : ""}
                    </div>
                    <span class="linked-item-time font-mono">${it.occurred_at ? this.escapeHtml(this.formatDueShort(it.occurred_at)) : ""}</span>
                  </div>
                  <div class="linked-item-title">${this.escapeHtml(it.title)}</div>
                  ${it.snippet ? `<div class="linked-item-summary">${this.escapeHtml(it.snippet)}</div>` : ""}
                  <div class="linked-repo-stats font-mono">
                    <span>★ ${Number(ex.stars || 0)}</span>
                    <span>Issues: ${Number(ex.open_issues || 0)}</span>
                    <span>${this.escapeHtml(ex.default_branch || "main")}</span>
                  </div>
                  <div class="linked-item-actions" style="margin-top:8px;" onclick="event.stopPropagation()">
                    <button type="button" class="action-icon-btn linked-mini-btn ${it.is_reminded ? "is-checked" : "is-accent"}" onclick="event.stopPropagation(); ${it.is_reminded ? `LinkedApps.unremindProviderItem(${it.id})` : `LinkedApps.remindProviderItem(${it.id})`}">
                      <i data-lucide="${it.is_reminded ? "check-circle-2" : "bell-plus"}" style="width:12px;height:12px;"></i> ${it.is_reminded ? "Reminded" : "+ Remind"}
                    </button>
                    <button type="button" class="action-icon-btn linked-mini-btn" onclick="event.stopPropagation(); LinkedApps.openPushToNoteModal('linked_item', ${it.id})" title="Pin to Notes Pinboard">
                      <i data-lucide="pin" style="width:12px;height:12px;"></i> Pin
                    </button>
                    ${it.source_url ? `<a class="action-icon-btn linked-mini-btn" href="${this.escapeHtml(it.source_url)}" target="_blank" rel="noopener noreferrer" onclick="event.stopPropagation()" title="Open on GitHub">↗</a>` : ""}
                  </div>
                </article>
              `;
            }

            const isGmail = prov === "gmail";
            const isGithubItem = prov === "github";
            const isExpanded = isGmail && Number(this.expandedEmailId) === Number(it.id);
            const isLoadingBody = isGmail && Number(this.loadingEmailId) === Number(it.id);
            const cachedBody = this.emailBodies[it.id];
            const isUnreadMail = isGmail && ((it.category || "").toLowerCase() === "unread" || Boolean(it.extra?.is_unread));
            const isUnreadGh = isGithubItem && (it.category || "").toLowerCase() === "notification" && !it.extra?.is_read && (it.is_priority || it.extra?.is_read === false);

            const isGhExpanded = isGithubItem && Number(this.expandedGithubItemId) === Number(it.id);
            const isLoadingGh = isGithubItem && Number(this.loadingGithubDetailId) === Number(it.id);
            const cachedGhDetail = this.githubDetailCache[it.id];

            const cardClick = isGmail
              ? `onclick="LinkedApps.toggleEmailReader(${it.id})"`
              : (isGithubItem ? `onclick="LinkedApps.toggleGithubItemDetail(${it.id})"` : "");

            return `
              <article class="linked-item-card ${isGmail ? "is-gmail-card" : ""} ${isGithubItem ? "is-gh-clickable" : ""} ${(isUnreadMail || isUnreadGh) ? "is-unread" : ""} ${(isExpanded || isGhExpanded) ? "is-expanded" : ""}" ${cardClick}>
                <div class="linked-item-top">
                  <div class="linked-item-badges">
                    ${(isUnreadMail || isUnreadGh) ? `<span class="linked-unread-dot" title="Unread"></span>` : ""}
                    <span class="linked-course-pill">${this.escapeHtml((it.category || "general").replace("_", " "))}</span>
                    ${it.is_priority && !isUnreadMail ? `<span class="linked-due-chip font-mono">Priority</span>` : ""}
                    ${it.is_reminded ? `<span class="linked-promoted-chip"><i data-lucide="bell-ring" style="width:11px;height:11px;"></i> Reminded</span>` : ""}
                  </div>
                  <div style="display:flex; align-items:center; gap:6px;">
                    <span class="linked-item-time font-mono">${it.occurred_at ? this.escapeHtml(this.formatDueShort(it.occurred_at)) : ""}</span>
                    ${(isGmail || isGithubItem) ? `<i data-lucide="${(isExpanded || isGhExpanded) ? "chevron-up" : "chevron-down"}" style="width:13px;height:13px;color:var(--text-muted);"></i>` : ""}
                  </div>
                </div>
                <div class="linked-item-title">${this.escapeHtml(it.title)}</div>
                ${it.subtitle || it.snippet ? `<div class="linked-item-summary">${this.escapeHtml([it.subtitle, it.snippet].filter(Boolean).join(" · "))}</div>` : ""}
                ${isExpanded ? `
                  <div class="gmail-body-viewer" onclick="event.stopPropagation()">
                    ${isLoadingBody
                      ? `<div class="gmail-body-loading font-mono">Loading message...</div>`
                      : `<pre class="gmail-body-pre">${this.escapeHtml(cachedBody || "(No message content)")}</pre>`}
                  </div>
                ` : ""}
                ${isGhExpanded ? `
                  <div class="github-detail-viewer" onclick="event.stopPropagation()">
                    ${isLoadingGh
                      ? `<div class="gmail-body-loading font-mono">Loading details...</div>`
                      : this.renderGithubItemDetailHtml(cachedGhDetail, it)}
                  </div>
                ` : ""}
                <div class="linked-item-actions" style="margin-top:8px;" onclick="event.stopPropagation()">
                  <button type="button" class="action-icon-btn linked-mini-btn ${it.is_reminded ? "is-checked" : "is-accent"}" onclick="event.stopPropagation(); ${it.is_reminded ? `LinkedApps.unremindProviderItem(${it.id})` : `LinkedApps.remindProviderItem(${it.id})`}">
                    <i data-lucide="${it.is_reminded ? "check-circle-2" : "bell-plus"}" style="width:12px;height:12px;"></i> ${it.is_reminded ? "Reminded" : "+ Remind"}
                  </button>
                  <button type="button" class="action-icon-btn linked-mini-btn" onclick="event.stopPropagation(); LinkedApps.openPushToNoteModal('linked_item', ${it.id})" title="Pin to Notes Pinboard">
                    <i data-lucide="pin" style="width:12px;height:12px;"></i> Pin
                  </button>
                  ${isUnreadGh ? `
                    <button type="button" class="action-icon-btn linked-mini-btn" onclick="event.stopPropagation(); LinkedApps.markGithubNotificationRead(${it.id})">
                      <i data-lucide="check" style="width:12px;height:12px;"></i> Mark read
                    </button>
                  ` : ""}
                  ${it.source_url ? `<a class="action-icon-btn linked-mini-btn" href="${this.escapeHtml(it.source_url)}" target="_blank" rel="noopener noreferrer" onclick="event.stopPropagation()" title="Open externally">↗</a>` : ""}
                </div>
              </article>
            `;
          }).join("")}
        </div>
        ${prov === "gmail" && (cfg.extra?.has_more || items.length >= 20) ? `
          <div class="linked-load-more-row">
            <button type="button" class="action-icon-btn linked-mini-btn is-accent" onclick="LinkedApps.loadMoreGmail()" ${this.loadingMoreGmail ? "disabled" : ""}>
              <i data-lucide="chevrons-down" style="width:12px;height:12px;"></i> ${this.loadingMoreGmail ? "Loading..." : `Load More (${items.length}${cfg.extra?.total_inbox ? ` / ${cfg.extra.total_inbox}` : ""})`}
            </button>
          </div>
        ` : ""}
      `;
    }

    const iconCls = prov === "edimension" ? "is-edim" : `is-${prov}`;
    const brandIconHtml = this.BRAND_SVGS[prov] || `<i data-lucide="${app.icon}" style="width:19px;height:19px;"></i>`;
    const provActionBtnLabel = creds.has_credentials ? "Update" : "Save";

    dynamicHost.innerHTML = `
      <div class="column-card history-panel linked-provider-card" style="--app-accent: var(--linked-theme-accent, var(${app.accentVar}));">
        <div class="linked-provider-header">
          <div class="linked-provider-title-row">
            <div class="linked-monolith-icon ${iconCls}" style="width:40px; height:40px;">
              ${brandIconHtml}
            </div>
            <div style="min-width:0;">
              <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                <h3 class="column-title" style="margin:0; font-size:17px;">${this.escapeHtml(app.name)}</h3>
                <span class="linked-status-pill ${st.cls}">
                  <span class="linked-status-dot"></span>
                  <span>${this.escapeHtml(st.text)}</span>
                </span>
                ${acctLabel ? `<span class="linked-account-pill font-mono" title="Connected account">${this.escapeHtml(acctLabel)}</span>` : ""}
                ${this.buildSignInHelpBadge(prov)}
              </div>
            </div>
          </div>

          <div class="linked-provider-toolbar">
            <button type="button" class="action-icon-btn linked-mini-btn is-accent" onclick="LinkedApps.toggleProviderQuickRemind()">
              <i data-lucide="bell-plus" style="width:12px;height:12px;"></i> + Remind
            </button>
            ${prov !== "outlook" ? `
              <button type="button" class="action-icon-btn linked-mini-btn" onclick="LinkedApps.syncProvider('${prov}')" ${this.providerSyncing[prov] ? "disabled" : ""} title="Sync">
                <i data-lucide="refresh-cw" style="width:12px;height:12px;"></i> Sync
              </button>
            ` : ""}
            <button type="button" class="action-icon-btn edim-wv-icon-btn ${creds.has_credentials ? "has-saved-creds" : ""}" id="linkedProviderGearBtn" onclick="LinkedApps.toggleProviderSettings()" title="Connection">
              <i data-lucide="settings-2" style="width:13px;height:13px;"></i>
            </button>
          </div>
        </div>

        <!-- Inline Quick Labelled Reminder Bar -->
        <form id="linkedProviderQuickRemindBar" class="linked-quick-remind-bar" style="display:${this.providerQuickRemindOpen ? "flex" : "none"};" onsubmit="LinkedApps.submitQuickProviderReminder(event, '${prov}')">
          <input type="text" id="linkedQuickRemTitle" class="modal-input" placeholder="Reminder for [${this.escapeHtml(app.shortName)}]..." style="flex:1 1 220px;" autocomplete="off" data-lpignore="true">
          <input type="date" id="linkedQuickRemDate" class="modal-input font-mono" value="${this.escapeHtml((typeof Dashboard !== "undefined" && Dashboard.selectedDate) ? Dashboard.selectedDate : "")}" style="width:146px;">
          <button type="submit" class="action-icon-btn linked-save-btn">Add</button>
          <button type="button" class="action-icon-btn" onclick="LinkedApps.toggleProviderQuickRemind(false)">Cancel</button>
        </form>

        <!-- Click-Outside Dismissable Connection Settings Popover -->
        <div id="linkedProviderSettingsPopover" class="edim-popover-panel linked-provider-settings-pop" style="display:${this.providerSettingsOpen ? "block" : "none"};">
          <div class="edim-popover-head">
            <div style="display:flex; align-items:center; gap:7px;">
              <span>${this.escapeHtml(app.shortName)} Connection</span>
              ${this.buildSignInHelpBadge(prov)}
            </div>
            <span class="edim-vault-badge font-mono ${creds.has_credentials ? "is-saved" : ""}">
              ${creds.has_credentials ? `${this.escapeHtml(acctLabel || creds.masked_username || "Saved")} · Saved` : "Not set"}
            </span>
          </div>
          <form onsubmit="LinkedApps.saveProviderConfig(event, '${prov}')" class="linked-config-form" autocomplete="off">
            <input type="text" id="linkedProvUserInput" name="linked_prov_user_${prov}" class="modal-input font-mono ${creds.has_credentials && savedInputUser ? "has-saved-value" : ""}" placeholder="${this.escapeHtml(app.usernamePlaceholder)}" value="${this.escapeHtml(savedInputUser)}" autocomplete="off" data-lpignore="true" data-1p-ignore="true" data-bwignore="true">
            <input type="text" id="linkedProvSecretInput" name="linked_prov_secret_${prov}" class="modal-input font-mono pettr-secret-mask ${creds.has_credentials ? "has-saved-value" : ""}" placeholder="${creds.has_credentials ? "•••••••• (saved — enter new to update)" : this.escapeHtml(app.secretPlaceholder)}" autocomplete="off" data-lpignore="true" data-1p-ignore="true" data-bwignore="true">
            ${prov === "outlook" ? `
              <div class="linked-interval-row">
                <label for="linkedOutlookModeSelect">Sync</label>
                <select id="linkedOutlookModeSelect" class="modal-input linked-select font-mono">
                  <option value="graph_token" ${authMode === "graph_token" ? "selected" : ""}>Graph Token</option>
                  <option value="imap" ${authMode === "imap" ? "selected" : ""}>IMAP</option>
                </select>
              </div>
            ` : ""}
            <div class="linked-toggles-grid">
              <label class="linked-toggle-row">
                <input type="checkbox" id="linkedProvEnabledChk" ${cfg.enabled ? "checked" : ""}>
                <span>Background sync</span>
              </label>
              <label class="linked-toggle-row">
                <input type="checkbox" id="linkedProvAutoRemChk" ${cfg.auto_reminders ? "checked" : ""}>
                <span>Auto-remind priority (7d)</span>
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
              <button type="submit" class="action-icon-btn linked-save-btn">${provActionBtnLabel}</button>
              <button type="button" class="action-icon-btn" onclick="LinkedApps.syncProvider('${prov}')">Sync</button>
              ${creds.has_credentials || items.length > 0 ? `
                <button type="button" class="action-icon-btn" onclick="LinkedApps.disconnectProvider('${prov}')" style="color:var(--urgent-orange); margin-left:auto;">Disconnect</button>
              ` : ""}
            </div>
          </form>
        </div>

        ${bodySectionHtml}
      </div>
    `;

    if (preserveSearchFocus) {
      const inp = document.getElementById("githubRepoSearchInput");
      if (inp) {
        inp.focus();
        const len = inp.value.length;
        inp.setSelectionRange(len, len);
      }
    }
    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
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
      this.updateProviderHubBadges();
      if (typeof Dashboard !== "undefined" && Dashboard.refresh) Dashboard.refresh();
      if (typeof App !== "undefined" && App.haptic) App.haptic("light");
      if (typeof App !== "undefined" && App.showToast) {
        App.showToast(data.already_reminded ? "Reminder already active on Dashboard" : `Added labelled Reminder: ${data.reminder?.title || ""}`);
      }
      if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
    } catch (_) {}
  },

  async unremindProviderItem(itemId) {
    try {
      const res = await fetch(`/api/linked/items/${itemId}/remind`, { method: "DELETE" });
      if (!res.ok) return;
      const data = await res.json();
      this._phase3ReceivedAt = Date.now();
      this.phase3Overview = data.providers || this.phase3Overview;
      if (this.PHASE3_IDS.includes(this.selectedApp)) this.renderProviderWorkspace(this.selectedApp);
      this.updateProviderHubBadges();
      if (typeof Dashboard !== "undefined" && Dashboard.refresh) Dashboard.refresh();
      if (typeof App !== "undefined" && App.showToast) App.showToast("Removed linked reminder");
    } catch (_) {}
  },

  async toggleEmailReader(itemId) {
    if (Number(this.expandedEmailId) === Number(itemId)) {
      this.expandedEmailId = null;
      this.renderProviderWorkspace("gmail");
      return;
    }
    this.expandedEmailId = itemId;
    const gmItems = this.phase3Overview?.gmail?.items || [];
    const targetItem = gmItems.find(x => Number(x.id) === Number(itemId));
    const wasUnread = Boolean(targetItem && ((targetItem.category || "").toLowerCase() === "unread" || targetItem.extra?.is_unread));
    if (wasUnread && targetItem) {
      targetItem.extra = { ...(targetItem.extra || {}), is_unread: false };
      if ((targetItem.category || "").toLowerCase() === "unread") targetItem.category = "inbox";
      if (targetItem.snippet === "Unread in Inbox") targetItem.snippet = "Inbox thread";
      this.updateProviderHubBadges();
    }

    if (this.emailBodies[itemId]) {
      this.renderProviderWorkspace("gmail");
      if (wasUnread) {
        fetch(`/api/linked/items/${itemId}/read`, { method: "POST" })
          .then(r => (r.ok ? r.json() : null))
          .then(data => {
            if (data?.providers) {
              this.phase3Overview = data.providers;
              this.updateProviderHubBadges();
              if (this.selectedApp === "gmail") this.renderProviderWorkspace("gmail");
            }
          }).catch(() => {});
      }
      return;
    }

    this.loadingEmailId = itemId;
    this.renderProviderWorkspace("gmail");
    try {
      const res = await fetch(`/api/linked/items/${itemId}/body`);
      const data = await res.json();
      if (res.ok && data.ok) {
        this.emailBodies[itemId] = data.body || "(Empty message)";
        if (data.providers) {
          this.phase3Overview = data.providers;
          this.updateProviderHubBadges();
        }
      } else {
        this.emailBodies[itemId] = `Could not load full email: ${data.detail || data.error || "IMAP error"}`;
      }
    } catch (_) {
      this.emailBodies[itemId] = "Network error fetching email body.";
    } finally {
      this.loadingEmailId = null;
      if (this.selectedApp === "gmail") this.renderProviderWorkspace("gmail");
    }
  },

  async openGithubRepo(owner, repo, itemId = null) {
    if (!owner || !repo) return;
    const key = `${owner}/${repo}`;
    const items = this.phase3Overview?.github?.items || [];
    const matched = itemId ? items.find(x => Number(x.id) === Number(itemId)) : items.find(x => x.title === key);
    this.activeGithubRepo = { owner, repo, key, item: matched || null };
    this.githubRepoTab = "overview";
    this.githubRepoError = "";

    if (this.githubRepoCache[key]) {
      this.githubRepoLoading = false;
      this.renderProviderWorkspace("github");
      return;
    }

    this.githubRepoLoading = true;
    this.renderProviderWorkspace("github");
    try {
      const res = await fetch(`/api/linked/github/repo/${encodeURIComponent(owner)}/${encodeURIComponent(repo)}`);
      const data = await res.json();
      if (res.ok && data.ok) {
        this.githubRepoCache[key] = data;
      } else {
        this.githubRepoError = data.detail || data.error || "Could not load repository";
      }
    } catch (_) {
      this.githubRepoError = "Network error loading repository";
    } finally {
      this.githubRepoLoading = false;
      if (this.selectedApp === "github") this.renderProviderWorkspace("github");
    }
  },

  closeGithubRepo() {
    this.activeGithubRepo = null;
    this.githubRepoLoading = false;
    this.githubRepoError = "";
    if (this.selectedApp === "github") this.renderProviderWorkspace("github");
  },

  setGithubRepoTab(tab) {
    this.githubRepoTab = tab || "overview";
    if (this.selectedApp === "github") this.renderProviderWorkspace("github");
  },

  renderGithubRepoInspectorHtml(app, pdata) {
    const sel = this.activeGithubRepo;
    if (!sel) return "";
    const cached = this.githubRepoCache[sel.key] || null;
    const repoMeta = cached?.repo || {};
    const ex = sel.item?.extra || {};
    const title = repoMeta.full_name || sel.key;
    const desc = repoMeta.description ?? sel.item?.snippet ?? "";
    const isPriv = repoMeta.private ?? ex.private;
    const lang = repoMeta.language ?? ex.language ?? "";
    const stars = repoMeta.stars ?? ex.stars ?? 0;
    const branch = repoMeta.default_branch ?? ex.default_branch ?? "main";
    const extUrl = repoMeta.html_url || sel.item?.source_url || `https://github.com/${sel.key}`;
    const commits = Array.isArray(cached?.commits) ? cached.commits : [];
    const pulls = Array.isArray(cached?.pulls) ? cached.pulls : [];
    const issues = Array.isArray(cached?.issues) ? cached.issues : [];
    const readme = cached?.readme || "";

    let tabBody = "";
    if (this.githubRepoLoading && !cached) {
      tabBody = `<div class="gmail-body-loading font-mono" style="padding:18px 0;">Loading repository telemetry...</div>`;
    } else if (this.githubRepoError && !cached) {
      tabBody = `<div class="linked-provider-error font-mono">${this.escapeHtml(this.githubRepoError)}</div>`;
    } else if (this.githubRepoTab === "commits") {
      tabBody = commits.length === 0
        ? `<div class="linked-preview-empty">No recent commits</div>`
        : `<div class="gh-inspector-list">
            ${commits.map(c => `
              <div class="gh-commit-row">
                <span class="gh-sha font-mono">${this.escapeHtml(c.sha)}</span>
                <span class="gh-row-msg">${this.escapeHtml(c.message)}</span>
                <span class="gh-row-meta font-mono">${this.escapeHtml([c.author, c.date ? this.formatDueShort(c.date) : ""].filter(Boolean).join(" · "))}</span>
                ${c.html_url ? `<a class="action-icon-btn linked-mini-btn" href="${this.escapeHtml(c.html_url)}" target="_blank" rel="noopener noreferrer">↗</a>` : ""}
              </div>
            `).join("")}
          </div>`;
    } else if (this.githubRepoTab === "prs") {
      const combined = [
        ...pulls.map(p => ({ ...p, kind: "PR" })),
        ...issues.map(i => ({ ...i, kind: "Issue" })),
      ];
      tabBody = combined.length === 0
        ? `<div class="linked-preview-empty">No open PRs or issues</div>`
        : `<div class="gh-inspector-list">
            ${combined.map(x => `
              <div class="gh-pr-row">
                <span class="linked-course-pill">${this.escapeHtml(x.kind)} #${this.escapeHtml(String(x.number || ""))}</span>
                <span class="gh-row-msg">${this.escapeHtml(x.title)}</span>
                <span class="gh-row-meta font-mono">${this.escapeHtml(x.author ? `@${x.author}` : "")}</span>
                ${x.html_url ? `<a class="action-icon-btn linked-mini-btn" href="${this.escapeHtml(x.html_url)}" target="_blank" rel="noopener noreferrer">↗</a>` : ""}
              </div>
            `).join("")}
          </div>`;
    } else {
      tabBody = `
        <div class="gh-overview-blocks">
          ${commits.length > 0 ? `
            <div class="gh-subblock">
              <div class="gh-subhead font-mono">Latest Commits</div>
              <div class="gh-inspector-list">
                ${commits.slice(0, 3).map(c => `
                  <div class="gh-commit-row">
                    <span class="gh-sha font-mono">${this.escapeHtml(c.sha)}</span>
                    <span class="gh-row-msg">${this.escapeHtml(c.message)}</span>
                    <span class="gh-row-meta font-mono">${this.escapeHtml(c.author || "")}</span>
                  </div>
                `).join("")}
              </div>
            </div>
          ` : ""}
          ${readme ? `
            <div class="gh-subblock">
              <div class="gh-subhead font-mono">README</div>
              <pre class="gh-readme-pre">${this.escapeHtml(readme)}</pre>
            </div>
          ` : `<div class="linked-preview-empty">No README available</div>`}
        </div>
      `;
    }

    return `
      <div class="gh-repo-inspector">
        <div class="gh-inspector-topbar">
          <button type="button" class="action-icon-btn linked-mini-btn" onclick="LinkedApps.closeGithubRepo()">
            <i data-lucide="arrow-left" style="width:12px;height:12px;"></i> Repos
          </button>
          <div class="gh-inspector-ident">
            <span class="gh-inspector-name">${this.escapeHtml(title)}</span>
            <span class="linked-course-pill">${isPriv ? "Private" : "Public"}</span>
            ${lang ? `<span class="linked-due-chip font-mono">${this.escapeHtml(lang)}</span>` : ""}
            <span class="linked-due-chip font-mono">★ ${Number(stars)}</span>
            <span class="linked-due-chip font-mono">${this.escapeHtml(branch)}</span>
          </div>
          <div style="display:flex; align-items:center; gap:6px;">
            ${sel.item ? `
              <button type="button" class="action-icon-btn linked-mini-btn ${sel.item.is_reminded ? "is-checked" : "is-accent"}" onclick="${sel.item.is_reminded ? `LinkedApps.unremindProviderItem(${sel.item.id})` : `LinkedApps.remindProviderItem(${sel.item.id})`}">
                <i data-lucide="${sel.item.is_reminded ? "check-circle-2" : "bell-plus"}" style="width:12px;height:12px;"></i> ${sel.item.is_reminded ? "Reminded" : "+ Remind"}
              </button>
            ` : ""}
            <a class="action-icon-btn linked-mini-btn" href="${this.escapeHtml(extUrl)}" target="_blank" rel="noopener noreferrer">Open ↗</a>
          </div>
        </div>
        ${desc ? `<div class="linked-item-summary" style="margin-bottom:8px;">${this.escapeHtml(desc)}</div>` : ""}
        <div class="linked-provider-cats" style="margin-bottom:10px;">
          <button type="button" class="edim-range-btn ${this.githubRepoTab === "overview" ? "active" : ""}" onclick="LinkedApps.setGithubRepoTab('overview')">Overview</button>
          <button type="button" class="edim-range-btn ${this.githubRepoTab === "commits" ? "active" : ""}" onclick="LinkedApps.setGithubRepoTab('commits')">Commits (${commits.length})</button>
          <button type="button" class="edim-range-btn ${this.githubRepoTab === "prs" ? "active" : ""}" onclick="LinkedApps.setGithubRepoTab('prs')">PRs &amp; Issues (${pulls.length + issues.length})</button>
        </div>
        ${tabBody}
      </div>
    `;
  },

  async toggleGithubItemDetail(itemId) {
    if (Number(this.expandedGithubItemId) === Number(itemId)) {
      this.expandedGithubItemId = null;
      this.renderProviderWorkspace("github");
      return;
    }
    this.expandedGithubItemId = itemId;
    if (this.githubDetailCache[itemId]) {
      this.renderProviderWorkspace("github");
      return;
    }
    this.loadingGithubDetailId = itemId;
    this.renderProviderWorkspace("github");
    try {
      const res = await fetch(`/api/linked/items/${itemId}/detail`);
      const data = await res.json();
      if (res.ok && data.ok && data.detail) {
        this.githubDetailCache[itemId] = data.detail;
      } else {
        this.githubDetailCache[itemId] = { body: data.detail || data.error || "Could not load details", comments: [] };
      }
    } catch (_) {
      this.githubDetailCache[itemId] = { body: "Network error fetching item details", comments: [] };
    } finally {
      this.loadingGithubDetailId = null;
      if (this.selectedApp === "github") this.renderProviderWorkspace("github");
    }
  },

  renderGithubItemDetailHtml(detail, item) {
    if (!detail) return `<div class="linked-preview-empty">No inline details</div>`;
    const stateLabel = detail.merged ? "merged" : (detail.state || "");
    const comments = Array.isArray(detail.comments) ? detail.comments : [];
    return `
      <div class="gh-detail-meta">
        ${stateLabel ? `<span class="linked-course-pill">${this.escapeHtml(stateLabel)}</span>` : ""}
        ${detail.author ? `<span class="font-mono">@${this.escapeHtml(detail.author)}</span>` : ""}
        ${(detail.labels || []).map(lb => `<span class="linked-due-chip font-mono">${this.escapeHtml(lb)}</span>`).join("")}
      </div>
      ${detail.body ? `<pre class="gmail-body-pre" style="margin-top:6px;">${this.escapeHtml(detail.body)}</pre>` : ""}
      ${comments.length > 0 ? `
        <div class="gh-comments-wrap">
          ${comments.map(cm => `
            <div class="gh-comment-item">
              <div class="gh-row-meta font-mono">@${this.escapeHtml(cm.author || "user")} ${cm.created_at ? `· ${this.escapeHtml(this.formatDueShort(cm.created_at))}` : ""}</div>
              <div class="gh-comment-body">${this.escapeHtml(cm.body)}</div>
            </div>
          `).join("")}
        </div>
      ` : ""}
    `;
  },

  async markGithubNotificationRead(itemId) {
    const items = this.phase3Overview?.github?.items || [];
    const target = items.find(x => Number(x.id) === Number(itemId));
    if (target) {
      target.extra = { ...(target.extra || {}), is_read: true, is_unread: false };
      target.is_priority = false;
      this.updateProviderHubBadges();
      this.renderProviderWorkspace("github");
    }
    try {
      const res = await fetch(`/api/linked/items/${itemId}/read`, { method: "POST" });
      if (res.ok) {
        const data = await res.json();
        if (data?.providers) {
          this.phase3Overview = data.providers;
          this.updateProviderHubBadges();
          if (this.selectedApp === "github") this.renderProviderWorkspace("github");
        }
      }
    } catch (_) {}
  },

  async loadMoreGmail() {
    if (this.loadingMoreGmail) return;
    const currentItems = this.phase3Overview?.gmail?.items || [];
    this.loadingMoreGmail = true;
    if (this.selectedApp === "gmail") this.renderProviderWorkspace("gmail");
    try {
      const res = await fetch("/api/linked/gmail/sync", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ limit: 20, offset: currentItems.length }),
      });
      const data = await res.json();
      this._phase3ReceivedAt = Date.now();
      this.phase3Overview = data.providers || this.phase3Overview;
      const sr = data.sync || {};
      if (!sr.ok && typeof App !== "undefined" && App.showToast) {
        App.showToast(sr.error || "Could not load older emails", true);
      }
    } catch (_) {
      if (typeof App !== "undefined" && App.showToast) App.showToast("Failed to load more Gmail items", true);
    } finally {
      this.loadingMoreGmail = false;
      this.updateProviderHubBadges();
      if (this.selectedApp === "gmail") this.renderProviderWorkspace("gmail");
    }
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
      if (typeof Dashboard !== "undefined" && Dashboard.refresh) Dashboard.refresh();
      if (typeof App !== "undefined" && App.showToast) {
        App.showToast(`Created Reminder: ${data.reminder?.title || title}`);
      }
      if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
    } catch (_) {}
  },

  /* --- Google Drive Secure OAuth 2.0 File Workspace (View / Read / Upload / Download) --- */

  formatByteSize(bytes) {
    const n = Number(bytes || 0);
    if (!Number.isFinite(n) || n <= 0) return "0 B";
    if (n < 1024) return `${n} B`;
    if (n < 1024 * 1024) return `${(n / 1024).toFixed(1)} KB`;
    if (n < 1024 * 1024 * 1024) return `${(n / (1024 * 1024)).toFixed(1)} MB`;
    return `${(n / (1024 * 1024 * 1024)).toFixed(2)} GB`;
  },

  formatDriveTypeTag(mimeType = "") {
    const mt = String(mimeType || "").toLowerCase();
    if (mt === "application/vnd.google-apps.folder") return "Folder";
    if (mt === "application/vnd.google-apps.document") return "Doc";
    if (mt === "application/vnd.google-apps.spreadsheet") return "Sheet";
    if (mt === "application/vnd.google-apps.presentation") return "Slide";
    if (mt === "application/pdf") return "PDF";
    if (mt.startsWith("image/")) return "Image";
    if (mt.startsWith("text/") || mt.includes("json")) return "Text";
    return "File";
  },

  getDriveLucideIcon(mimeType = "") {
    const mt = String(mimeType || "").toLowerCase();
    if (mt === "application/vnd.google-apps.folder") return "folder";
    if (mt.includes("spreadsheet") || mt.includes("csv")) return "table";
    if (mt.includes("presentation")) return "presentation";
    if (mt.includes("document") || mt.startsWith("text/") || mt.includes("json")) return "file-text";
    if (mt.startsWith("image/")) return "image";
    if (mt === "application/pdf") return "file-type-2";
    return "file";
  },

  toggleGdriveSettings(forceState) {
    this.gdriveSettingsOpen = typeof forceState === "boolean" ? forceState : !this.gdriveSettingsOpen;
    if (this.gdriveSettingsOpen) this.gdriveNewFolderOpen = false;
    const pop = document.getElementById("gdriveSettingsPopover");
    if (pop) pop.style.display = this.gdriveSettingsOpen ? "block" : "none";
    const nb = document.getElementById("gdriveNewFolderBar");
    if (nb && this.gdriveSettingsOpen) nb.style.display = "none";
  },

  toggleGdriveNewFolderBar(forceState) {
    if (!this.gdriveStatus?.connected) {
      this.toggleGdriveSettings(true);
      return;
    }
    this.gdriveNewFolderOpen = typeof forceState === "boolean" ? forceState : !this.gdriveNewFolderOpen;
    if (this.gdriveNewFolderOpen) this.gdriveSettingsOpen = false;
    const nb = document.getElementById("gdriveNewFolderBar");
    if (nb) {
      nb.style.display = this.gdriveNewFolderOpen ? "flex" : "none";
      if (this.gdriveNewFolderOpen) {
        document.getElementById("gdriveNewFolderInput")?.focus();
      }
    }
    const pop = document.getElementById("gdriveSettingsPopover");
    if (pop && this.gdriveNewFolderOpen) pop.style.display = "none";
  },

  async loadGdriveStatus() {
    try {
      const res = await fetch("/api/linked/gdrive/status");
      if (!res.ok) return;
      const data = await res.json();
      this.gdriveStatus = data.gdrive || null;
      this.gdriveRedirectUri = data.redirect_uri || "";
      this.updateGdriveHubBadge();
      this.renderHubTicker();
    } catch (_) {}
  },

  async loadGdriveWorkspace(forceReload = false) {
    this.renderGdriveWorkspace();
    await this.loadGdriveStatus();
    if (this.gdriveStatus?.connected && (forceReload || this.gdriveFiles.length === 0)) {
      await this.loadGdriveFiles(false);
    } else {
      this.renderGdriveWorkspace();
    }
  },

  async loadGdriveFiles(append = false) {
    if (!this.gdriveStatus?.connected) {
      this.renderGdriveWorkspace();
      return;
    }
    this.gdriveLoading = true;
    this.renderGdriveWorkspace(true);
    try {
      const curFolder = this.gdriveFolderStack[this.gdriveFolderStack.length - 1]?.id || "root";
      const params = new URLSearchParams({
        folder_id: curFolder,
        q: this.gdriveQuery || "",
        view: this.gdriveView || "browse",
        page_size: "40",
      });
      if (append && this.gdriveNextPageToken) {
        params.set("page_token", this.gdriveNextPageToken);
      }
      const res = await fetch(`/api/linked/gdrive/files?${params.toString()}`);
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        if (typeof App !== "undefined" && App.showToast) {
          App.showToast(data.detail || "Could not load Google Drive files", "error");
        }
      } else {
        const incoming = Array.isArray(data.files) ? data.files : [];
        if (append) {
          const seen = new Set(this.gdriveFiles.map(f => f.id));
          this.gdriveFiles = [...this.gdriveFiles, ...incoming.filter(f => !seen.has(f.id))];
        } else {
          this.gdriveFiles = incoming;
        }
        this.gdriveNextPageToken = data.nextPageToken || "";
        if (data.gdrive) this.gdriveStatus = data.gdrive;
        this.updateGdriveHubBadge();
        this.renderHubTicker();
      }
    } catch (_) {
      if (typeof App !== "undefined" && App.showToast) {
        App.showToast("Failed to reach Google Drive", "error");
      }
    } finally {
      this.gdriveLoading = false;
      this.renderGdriveWorkspace(true);
    }
  },

  openGdriveFolder(folderId, folderName) {
    this.gdriveView = "browse";
    this.gdriveQuery = "";
    this.gdriveSelectedFile = null;
    this.gdrivePreview = null;
    this.gdrivePreviewExpanded = false;
    this.gdriveNextPageToken = "";
    this.gdriveFolderStack.push({ id: folderId, name: folderName || "Folder" });
    this.loadGdriveFiles(false);
  },

  navigateGdriveBreadcrumb(index) {
    const idx = Math.max(0, Math.min(this.gdriveFolderStack.length - 1, Number(index)));
    this.gdriveFolderStack = this.gdriveFolderStack.slice(0, idx + 1);
    this.gdriveView = "browse";
    this.gdriveQuery = "";
    this.gdriveSelectedFile = null;
    this.gdrivePreview = null;
    this.gdrivePreviewExpanded = false;
    this.gdriveNextPageToken = "";
    this.loadGdriveFiles(false);
  },

  setGdriveView(view) {
    this.gdriveView = view || "browse";
    this.gdriveQuery = "";
    this.gdriveSelectedFile = null;
    this.gdrivePreview = null;
    this.gdrivePreviewExpanded = false;
    this.gdriveNextPageToken = "";
    if (this.gdriveView === "browse" && this.gdriveFolderStack.length === 0) {
      this.gdriveFolderStack = [{ id: "root", name: "My Drive" }];
    }
    this.loadGdriveFiles(false);
  },

  setGdriveQuery(q) {
    this.gdriveQuery = (q || "").trim();
    if (this.gdriveSearchTimer) clearTimeout(this.gdriveSearchTimer);
    this.gdriveSearchTimer = setTimeout(() => {
      this.gdriveNextPageToken = "";
      this.loadGdriveFiles(false);
    }, 320);
  },

  _syncGdriveSelectedRows() {
    const list = document.getElementById("gdriveFileList");
    if (!list) return;
    const selId = this.gdriveSelectedFile?.id || "";
    list.querySelectorAll("[data-gdrive-id]").forEach((el) => {
      el.classList.toggle("is-selected", Boolean(selId && el.dataset.gdriveId === selId));
    });
  },

  _patchGdrivePreviewDom() {
    const slot = document.getElementById("gdrivePreviewSlot");
    if (!slot) {
      this.renderGdriveWorkspace(true);
      return;
    }
    slot.innerHTML = this.renderGdrivePreviewHtml();
    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
  },

  closeGdrivePreview() {
    this.gdriveSelectedFile = null;
    this.gdrivePreview = null;
    this.gdrivePreviewLoading = false;
    this.gdrivePreviewExpanded = false;
    this._syncGdriveSelectedRows();
    this._patchGdrivePreviewDom();
  },

  toggleGdrivePreviewExpand(forceState) {
    if (!this.gdriveSelectedFile) return;
    this.gdrivePreviewExpanded = typeof forceState === "boolean" ? forceState : !this.gdrivePreviewExpanded;
    this._patchGdrivePreviewDom();
  },

  async readGdriveFile(fileId) {
    const item = this.gdriveFiles.find(f => f.id === fileId) || null;
    if (item && item.mimeType === "application/vnd.google-apps.folder") {
      this.openGdriveFolder(item.id, item.name);
      return;
    }
    this.gdriveSelectedFile = item || { id: fileId, name: "File" };
    this.gdrivePreview = null;
    this.gdrivePreviewLoading = true;
    this._syncGdriveSelectedRows();
    this._patchGdrivePreviewDom();
    try {
      const res = await fetch(`/api/linked/gdrive/files/${encodeURIComponent(fileId)}/read`);
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        this.gdrivePreview = {
          kind: "binary",
          file: this.gdriveSelectedFile,
          note: data.detail || "Preview unavailable; use Download instead.",
        };
      } else {
        this.gdrivePreview = data;
        if (data.file) this.gdriveSelectedFile = data.file;
      }
    } catch (_) {
      this.gdrivePreview = {
        kind: "binary",
        file: this.gdriveSelectedFile,
        note: "Preview failed; try Download.",
      };
    } finally {
      this.gdrivePreviewLoading = false;
      this._syncGdriveSelectedRows();
      this._patchGdrivePreviewDom();
    }
  },

  downloadGdriveFile(fileId, exportFormat = "") {
    if (!fileId) return;
    const qs = exportFormat ? `?export_format=${encodeURIComponent(exportFormat)}` : "";
    const url = `/api/linked/gdrive/files/${encodeURIComponent(fileId)}/download${qs}`;
    const a = document.createElement("a");
    a.href = url;
    a.download = "";
    a.rel = "noopener noreferrer";
    document.body.appendChild(a);
    a.click();
    a.remove();
    if (typeof App !== "undefined" && App.haptic) App.haptic("light");
  },

  triggerGdriveUploadInput() {
    document.getElementById("gdriveFileInput")?.click();
  },

  async uploadGdriveFiles(fileList) {
    const files = Array.from(fileList || []).filter(Boolean);
    if (files.length === 0) return;
    if (!this.gdriveStatus?.connected) {
      this.toggleGdriveSettings(true);
      return;
    }
    const curFolder = this.gdriveView === "browse"
      ? (this.gdriveFolderStack[this.gdriveFolderStack.length - 1]?.id || "root")
      : "root";
    this.gdriveUploading = true;
    this.renderGdriveWorkspace(true);
    let uploadedCount = 0;
    try {
      for (const f of files) {
        const fd = new FormData();
        fd.append("file", f, f.name);
        fd.append("folder_id", curFolder);
        const res = await fetch("/api/linked/gdrive/files/upload", {
          method: "POST",
          body: fd,
        });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) {
          if (typeof App !== "undefined" && App.showToast) {
            App.showToast(data.detail || `Failed to upload ${f.name}`, "error");
          }
        } else {
          uploadedCount += 1;
        }
      }
      if (uploadedCount > 0) {
        if (typeof App !== "undefined" && App.haptic) App.haptic("success");
        if (typeof App !== "undefined" && App.showToast) {
          App.showToast(`Uploaded ${uploadedCount} file${uploadedCount === 1 ? "" : "s"} to Google Drive`);
        }
        await this.loadGdriveFiles(false);
      }
    } catch (_) {
      if (typeof App !== "undefined" && App.showToast) {
        App.showToast("Upload failed", "error");
      }
    } finally {
      this.gdriveUploading = false;
      const inp = document.getElementById("gdriveFileInput");
      if (inp) inp.value = "";
      this.renderGdriveWorkspace(true);
    }
  },

  async createGdriveFolder(event) {
    if (event) event.preventDefault();
    if (!this.gdriveStatus?.connected) {
      this.toggleGdriveSettings(true);
      return;
    }
    const inp = document.getElementById("gdriveNewFolderInput");
    const name = (inp?.value || "").trim();
    if (!name) return;
    const parentId = this.gdriveView === "browse"
      ? (this.gdriveFolderStack[this.gdriveFolderStack.length - 1]?.id || "root")
      : "root";
    try {
      const res = await fetch("/api/linked/gdrive/folders", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, parent_id: parentId }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        if (typeof App !== "undefined" && App.showToast) App.showToast(data.detail || "Could not create folder", "error");
        return;
      }
      this.gdriveNewFolderOpen = false;
      if (inp) inp.value = "";
      if (typeof App !== "undefined" && App.showToast) App.showToast(`Created folder: ${data.folder?.name || name}`);
      await this.loadGdriveFiles(false);
    } catch (_) {}
  },

  async saveGdriveConfig(event) {
    if (event) event.preventDefault();
    const clientId = (document.getElementById("gdriveClientIdInput")?.value || "").trim();
    const clientSecret = (document.getElementById("gdriveClientSecretInput")?.value || "").trim();
    if (!clientId && !this.gdriveStatus?.has_client_creds) {
      if (typeof App !== "undefined" && App.showToast) App.showToast("Enter your Google OAuth Client ID & Secret", "error");
      return;
    }
    try {
      const res = await fetch("/api/linked/gdrive/config", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          client_id: clientId || null,
          client_secret: clientSecret || null,
        }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        if (typeof App !== "undefined" && App.showToast) App.showToast(data.detail || "Could not save OAuth client", "error");
        return;
      }
      this.gdriveStatus = data.gdrive || this.gdriveStatus;
      this.updateGdriveHubBadge();
      if (typeof App !== "undefined" && App.showToast) App.showToast("Saved Google Drive OAuth client");
      this.renderGdriveWorkspace();
    } catch (_) {}
  },

  async reuseGcalClientForDrive() {
    try {
      const res = await fetch("/api/linked/gdrive/config", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ reuse_gcal_client: true }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        if (typeof App !== "undefined" && App.showToast) App.showToast(data.detail || "No Calendar OAuth client saved", "error");
        return;
      }
      this.gdriveStatus = data.gdrive || this.gdriveStatus;
      this.updateGdriveHubBadge();
      if (typeof App !== "undefined" && App.showToast) App.showToast("Imported Google OAuth client from Timeline");
      this.renderGdriveWorkspace();
    } catch (_) {}
  },

  async connectGdriveOAuth() {
    try {
      const res = await fetch("/api/linked/gdrive/auth-url");
      const data = await res.json().catch(() => ({}));
      if (!res.ok || !data.auth_url) {
        if (typeof App !== "undefined" && App.showToast) App.showToast(data.detail || "Save OAuth Client credentials first", "error");
        this.toggleGdriveSettings(true);
        return;
      }
      window.location.href = data.auth_url;
    } catch (_) {
      if (typeof App !== "undefined" && App.showToast) App.showToast("Failed to launch Google OAuth", "error");
    }
  },

  async disconnectGdrive() {
    try {
      const res = await fetch("/api/linked/gdrive", { method: "DELETE" });
      if (!res.ok) return;
      const data = await res.json();
      this.gdriveStatus = data.gdrive || null;
      this.gdriveFiles = [];
      this.gdriveFolderStack = [{ id: "root", name: "My Drive" }];
      this.gdriveSelectedFile = null;
      this.gdrivePreview = null;
      this.gdrivePreviewExpanded = false;
      this.gdriveSettingsOpen = false;
      this.updateGdriveHubBadge();
      this.renderHubTicker();
      this.renderGdriveWorkspace();
      if (typeof App !== "undefined" && App.showToast) App.showToast("Google Drive disconnected");
    } catch (_) {}
  },

  copyGdriveRedirectUri() {
    const uri = this.gdriveRedirectUri || `${window.location.origin}/api/linked/gdrive/callback`;
    navigator.clipboard?.writeText(uri).then(() => {
      if (typeof App !== "undefined" && App.showToast) App.showToast("Copied Drive OAuth redirect URI");
    }).catch(() => {});
  },

  getDriveTypeAccentClass(mimeType = "") {
    const mt = String(mimeType || "").toLowerCase();
    if (mt.includes("spreadsheet") || mt.includes("csv")) return "is-sheet";
    if (mt.includes("presentation")) return "is-slide";
    if (mt.includes("document") || mt.startsWith("text/") || mt.includes("json")) return "is-doc";
    if (mt === "application/pdf") return "is-pdf";
    if (mt.startsWith("image/")) return "is-image";
    return "is-file";
  },

  renderGdriveStorageMeterHtml(gd = {}) {
    const used = Number(gd.storage_used || 0);
    const limit = Number(gd.storage_limit || 0);
    if (!gd.connected) return "";
    if (limit <= 0) {
      return `<span class="gdrive-quota-pill font-mono">${used > 0 ? `${this.formatByteSize(used)} used` : "Drive Connected"}</span>`;
    }
    const pct = Math.max(0, Math.min(100, Math.round((used / limit) * 100)));
    const barCls = pct >= 90 ? "is-high" : (pct >= 72 ? "is-warn" : "is-ok");
    return `
      <div class="gdrive-storage-meter" title="${this.formatByteSize(used)} used of ${this.formatByteSize(limit)} (${pct}%)">
        <div class="gdrive-storage-bar-top font-mono">
          <span>${this.formatByteSize(used)} / ${this.formatByteSize(limit)}</span>
          <span class="gdrive-storage-pct">${pct}%</span>
        </div>
        <div class="gdrive-storage-track"><div class="gdrive-storage-fill ${barCls}" style="width:${pct}%"></div></div>
      </div>
    `;
  },

  renderGdrivePreviewHtml() {
    if (!this.gdriveSelectedFile) {
      const files = Array.isArray(this.gdriveFiles) ? this.gdriveFiles : [];
      const folders = files.filter((f) => f.mimeType === "application/vnd.google-apps.folder");
      const regularFiles = files.filter((f) => f.mimeType !== "application/vnd.google-apps.folder");
      const totalVisibleBytes = regularFiles.reduce((acc, f) => acc + (Number(f.size || 0) || 0), 0);
      const gd = this.gdriveStatus || {};
      const curName = this.gdriveQuery
        ? `Search: "${this.gdriveQuery}"`
        : (this.gdriveView === "starred"
            ? "Starred Items"
            : (this.gdriveView === "recent"
                ? "Recent Files"
                : (this.gdriveFolderStack[this.gdriveFolderStack.length - 1]?.name || "My Drive")));
      const pathStr = this.gdriveView === "browse" && !this.gdriveQuery
        ? this.gdriveFolderStack.map((c) => c.name).join(" / ")
        : curName;

      return `
        <div class="gdrive-preview-pane gdrive-inspector-pane" id="gdrivePreviewPane">
          <div class="gdrive-preview-head">
            <div style="display:flex;align-items:center;gap:8px;min-width:0;">
              <span class="gdrive-file-icon" style="width:28px;height:28px;border-radius:8px;">
                <i data-lucide="${this.gdriveView === "browse" ? "folder-open" : "hard-drive"}" style="width:14px;height:14px;"></i>
              </span>
              <div style="min-width:0;">
                <div class="gdrive-preview-title">${this.escapeHtml(curName)}</div>
                <div class="font-mono" style="font-size:10.5px;color:var(--text-muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">Folder &amp; File Info</div>
              </div>
            </div>
          </div>
          <div class="gdrive-preview-body gdrive-inspector-body">
            <div class="gdrive-inspector-stats">
              <div class="gdrive-stat-tile">
                <span class="gdrive-stat-val font-mono">${folders.length}</span>
                <span class="gdrive-stat-lbl">Folders</span>
              </div>
              <div class="gdrive-stat-tile">
                <span class="gdrive-stat-val font-mono">${regularFiles.length}</span>
                <span class="gdrive-stat-lbl">Files</span>
              </div>
              <div class="gdrive-stat-tile">
                <span class="gdrive-stat-val font-mono">${this.formatByteSize(totalVisibleBytes)}</span>
                <span class="gdrive-stat-lbl">Listed Size</span>
              </div>
            </div>
            <div class="gdrive-inspector-meta">
              <div class="gdrive-meta-row"><span>Location</span><strong class="font-mono">${this.escapeHtml(pathStr)}</strong></div>
              ${gd.account_email ? `<div class="gdrive-meta-row"><span>Account</span><strong class="font-mono">${this.escapeHtml(gd.account_email)}</strong></div>` : ""}
              ${gd.last_sync_at ? `<div class="gdrive-meta-row"><span>Last Sync</span><strong class="font-mono">${this.escapeHtml(gd.last_sync_at)}</strong></div>` : ""}
              <div class="gdrive-meta-row"><span>Media Preview Cap</span><strong class="font-mono">64 MB</strong></div>
            </div>
            ${gd.storage_limit > 0 ? `<div class="gdrive-inspector-quota">${this.renderGdriveStorageMeterHtml(gd)}</div>` : ""}
            <div class="gdrive-inspector-hint">Click any folder to open or click any file card for an inline preview.</div>
          </div>
        </div>
      `;
    }
    const f = this.gdriveSelectedFile;
    const isWorkspaceDoc = String(f.mimeType || "").startsWith("application/vnd.google-apps.");
    const downloadBtn = `<button type="button" class="action-icon-btn linked-mini-btn is-accent" onclick="LinkedApps.downloadGdriveFile('${this.escapeHtml(f.id)}')" title="Download file"><i data-lucide="download" style="width:12px;height:12px;"></i> Download</button>`;
    const pdfExportBtn = isWorkspaceDoc
      ? `<button type="button" class="action-icon-btn linked-mini-btn" onclick="LinkedApps.downloadGdriveFile('${this.escapeHtml(f.id)}', 'pdf')" title="Export as PDF">PDF</button>`
      : "";
    const expandBtn = `
      <button type="button" class="action-icon-btn linked-mini-btn" id="gdrivePreviewExpandBtn" onclick="LinkedApps.toggleGdrivePreviewExpand()" title="${this.gdrivePreviewExpanded ? "Restore preview size" : "Expand preview full size"}" aria-label="${this.gdrivePreviewExpanded ? "Restore preview size" : "Expand preview full size"}">
        <i data-lucide="${this.gdrivePreviewExpanded ? "minimize-2" : "maximize-2"}" style="width:12px;height:12px;"></i>
      </button>
    `;
    const closeBtn = `
      <button type="button" class="action-icon-btn linked-mini-btn" id="gdrivePreviewCloseBtn" onclick="LinkedApps.closeGdrivePreview()" title="Close preview" aria-label="Close preview">
        <i data-lucide="x" style="width:12px;height:12px;"></i>
      </button>
    `;

    let bodyHtml = "";
    if (this.gdrivePreviewLoading) {
      bodyHtml = `<div style="margin:auto;font-size:12px;color:var(--text-muted);">Loading preview…</div>`;
    } else if (this.gdrivePreview) {
      const p = this.gdrivePreview;
      if (p.kind === "text") {
        bodyHtml = `
          <pre class="gdrive-reader-pre">${this.escapeHtml(p.text || "")}</pre>
          ${p.truncated ? `<div class="font-mono" style="margin-top:8px;font-size:11px;color:var(--text-muted);">Preview truncated at 2 MB — Download for full file.</div>` : ""}
        `;
      } else if (p.kind === "csv" && Array.isArray(p.rows)) {
        const rows = p.rows;
        const head = rows[0] || [];
        const bodyRows = rows.slice(1);
        bodyHtml = `
          <div style="overflow:auto;">
            <table class="gdrive-csv-table">
              ${head.length ? `<thead><tr>${head.map(c => `<th>${this.escapeHtml(c)}</th>`).join("")}</tr></thead>` : ""}
              <tbody>
                ${bodyRows.map(r => `<tr>${r.map(c => `<td>${this.escapeHtml(c)}</td>`).join("")}</tr>`).join("")}
              </tbody>
            </table>
          </div>
        `;
      } else if (p.kind === "image" && p.preview_url) {
        bodyHtml = `<img class="gdrive-preview-img" src="${this.escapeHtml(p.preview_url)}" alt="${this.escapeHtml(f.name || "Drive image")}">`;
      } else if (p.kind === "pdf" && p.preview_url) {
        bodyHtml = `<iframe class="gdrive-preview-pdf" src="${this.escapeHtml(p.preview_url)}" title="${this.escapeHtml(f.name || "PDF Preview")}"></iframe>`;
      } else {
        bodyHtml = `
          <div class="linked-empty-state" style="margin:auto;">
            <i data-lucide="${this.getDriveLucideIcon(f.mimeType)}" style="width:24px;height:24px;color:var(--linked-theme-accent, #10b981);"></i>
            <div class="linked-empty-title">${this.escapeHtml(p.note || "Ready to download")}</div>
          </div>
        `;
      }
    }

    const backdropHtml = this.gdrivePreviewExpanded
      ? `<div class="gdrive-expand-backdrop" onclick="LinkedApps.toggleGdrivePreviewExpand(false)"></div>`
      : "";

    return `
      ${backdropHtml}
      <div class="gdrive-preview-pane ${this.gdrivePreviewExpanded ? "is-expanded" : ""}" id="gdrivePreviewPane">
        <div class="gdrive-preview-head">
          <div style="min-width:0;">
            <div class="gdrive-preview-title" title="${this.escapeHtml(f.name || "")}">${this.escapeHtml(f.name || "File")}</div>
            <div class="font-mono" style="font-size:10.5px;color:var(--text-muted);">
              ${this.escapeHtml(this.formatDriveTypeTag(f.mimeType))}${f.size ? ` · ${this.formatByteSize(f.size)}` : ""}
            </div>
          </div>
          <div style="display:flex;align-items:center;gap:5px;flex-shrink:0;">
            ${pdfExportBtn}
            <button type="button" class="action-icon-btn linked-mini-btn" onclick="LinkedApps.openPushToNoteModal('gdrive_file', '${this.escapeHtml(f.id)}')" title="Pin to Notes Pinboard (live reference, no local cache)"><i data-lucide="pin" style="width:12px;height:12px;"></i> Pin</button>
            ${downloadBtn}
            ${f.webViewLink ? `<a class="action-icon-btn linked-mini-btn" href="${this.escapeHtml(f.webViewLink)}" target="_blank" rel="noopener noreferrer" title="Open in Google Drive">↗</a>` : ""}
            ${expandBtn}
            ${closeBtn}
          </div>
        </div>
        <div class="gdrive-preview-body">${bodyHtml}</div>
      </div>
    `;
  },

  renderGdriveWorkspace(preserveSearchFocus = false) {
    const host = document.getElementById("linkedViewGdrive");
    if (!host) return;
    const prevSearch = document.getElementById("gdriveSearchInput");
    const wasSearchFocused = preserveSearchFocus && prevSearch && document.activeElement === prevSearch;
    const selStart = wasSearchFocused ? prevSearch.selectionStart : null;
    const prevListScrollTop = document.getElementById("gdriveFileList")?.scrollTop || 0;

    const gd = this.gdriveStatus || {};
    const connected = Boolean(gd.connected);
    const hasClient = Boolean(gd.has_client_creds);
    const hasGcalClient = Boolean(gd.has_gcal_oauth_client);
    const storageMeterHtml = this.renderGdriveStorageMeterHtml(gd);
    const redirectUri = this.gdriveRedirectUri || `${window.location.origin}/api/linked/gdrive/callback`;

    const files = Array.isArray(this.gdriveFiles) ? this.gdriveFiles : [];
    const folders = files.filter((f) => f.mimeType === "application/vnd.google-apps.folder");
    const regularFiles = files.filter((f) => f.mimeType !== "application/vnd.google-apps.folder");

    const renderFolderTile = (f) => `
      <div class="gdrive-folder-tile" data-gdrive-id="${this.escapeHtml(f.id)}" onclick="LinkedApps.openGdriveFolder('${this.escapeHtml(f.id)}', '${this.escapeHtml(f.name || "Folder")}')">
        <span class="gdrive-folder-icon"><i data-lucide="folder" style="width:15px;height:15px;"></i></span>
        <span class="gdrive-folder-name" title="${this.escapeHtml(f.name || "Folder")}">${this.escapeHtml(f.name || "Folder")}</span>
        <i data-lucide="chevron-right" style="width:13px;height:13px;color:var(--text-muted);flex-shrink:0;"></i>
      </div>
    `;

    const renderFileCard = (f) => {
      const isSelected = this.gdriveSelectedFile?.id === f.id;
      const mime = String(f.mimeType || "").toLowerCase();
      const canShowThumb = (mime.startsWith("image/") && mime !== "image/svg+xml") || Boolean(f.hasThumbnail) || Boolean(f.thumbnailLink);
      const thumbUrl = `/api/linked/gdrive/files/${encodeURIComponent(f.id)}/thumbnail`;
      const typeCls = this.getDriveTypeAccentClass(f.mimeType);
      const typeTag = this.formatDriveTypeTag(f.mimeType);
      const visualHtml = canShowThumb
        ? `
          <div class="gdrive-card-media ${typeCls}">
            <img class="gdrive-card-thumb" src="${thumbUrl}" alt="" loading="lazy" onerror="this.style.display='none'; if (this.nextElementSibling) this.nextElementSibling.style.display='flex';">
            <div class="gdrive-card-thumb-fallback ${typeCls}" style="display:none;">
              <i data-lucide="${this.getDriveLucideIcon(f.mimeType)}" style="width:22px;height:22px;"></i>
            </div>
            <span class="gdrive-card-type-pill font-mono">${this.escapeHtml(typeTag)}</span>
          </div>
        `
        : `
          <div class="gdrive-card-media is-emblem ${typeCls}">
            <div class="gdrive-card-thumb-fallback ${typeCls}">
              <i data-lucide="${this.getDriveLucideIcon(f.mimeType)}" style="width:22px;height:22px;"></i>
            </div>
            <span class="gdrive-card-type-pill font-mono">${this.escapeHtml(typeTag)}</span>
          </div>
        `;
      return `
        <div class="gdrive-file-card ${isSelected ? "is-selected" : ""}" data-gdrive-id="${this.escapeHtml(f.id)}" onclick="LinkedApps.readGdriveFile('${this.escapeHtml(f.id)}')">
          ${visualHtml}
          <div class="gdrive-file-card-body">
            <div class="gdrive-file-name" title="${this.escapeHtml(f.name || "Untitled")}">${this.escapeHtml(f.name || "Untitled")}</div>
            <div class="gdrive-file-card-foot">
              <span class="gdrive-file-meta font-mono">
                ${f.size ? this.formatByteSize(f.size) : this.escapeHtml(typeTag)}${f.modifiedTime ? ` · ${this.escapeHtml(this.formatDueShort(f.modifiedTime))}` : ""}
              </span>
              <div class="gdrive-file-actions" onclick="event.stopPropagation()">
                <button type="button" class="action-icon-btn linked-tiny-btn" onclick="LinkedApps.openPushToNoteModal('gdrive_file', '${this.escapeHtml(f.id)}')" title="Pin to Notes Pinboard">
                  <i data-lucide="pin" style="width:11px;height:11px;"></i>
                </button>
                <button type="button" class="action-icon-btn linked-tiny-btn" onclick="LinkedApps.downloadGdriveFile('${this.escapeHtml(f.id)}')" title="Download">
                  <i data-lucide="download" style="width:11px;height:11px;"></i>
                </button>
              </div>
            </div>
          </div>
        </div>
      `;
    };

    const breadcrumbsHtml = this.gdriveView === "browse" && !this.gdriveQuery
      ? this.gdriveFolderStack.map((cr, idx) => `
          ${idx > 0 ? `<span class="gdrive-crumb-sep">/</span>` : ""}
          <button type="button" class="gdrive-crumb-btn ${idx === this.gdriveFolderStack.length - 1 ? "active" : ""}" onclick="LinkedApps.navigateGdriveBreadcrumb(${idx})">
            ${this.escapeHtml(cr.name)}
          </button>
        `).join("")
      : `<span class="font-mono" style="font-size:11.5px;color:var(--text-muted);">${this.gdriveQuery ? `Search: "${this.escapeHtml(this.gdriveQuery)}"` : (this.gdriveView === "starred" ? "Starred files" : "Recent files")}</span>`;

    host.innerHTML = `
      <div class="column-card linked-provider-card gdrive-workspace-card" id="gdriveWorkspaceCard"
           ondragover="event.preventDefault(); this.classList.add('gdrive-drop-active');"
           ondragleave="if (!this.contains(event.relatedTarget)) this.classList.remove('gdrive-drop-active');"
           ondrop="event.preventDefault(); this.classList.remove('gdrive-drop-active'); if (event.dataTransfer?.files?.length) LinkedApps.uploadGdriveFiles(event.dataTransfer.files);">
        <input type="file" id="gdriveFileInput" multiple style="display:none;" onchange="LinkedApps.uploadGdriveFiles(this.files)">

        <div class="linked-provider-header">
          <div style="display:flex;align-items:center;gap:10px;min-width:0;flex-wrap:wrap;">
            <span class="linked-monolith-icon is-gdrive" style="width:36px;height:36px;border-radius:11px;">
              ${this.BRAND_SVGS.gdrive}
            </span>
            <h3 class="column-title" style="margin:0;">Google Drive</h3>
            <span class="linked-status-pill ${connected ? "is-connected" : "is-idle"}">
              ${connected ? "Connected" : (hasClient ? "Ready to Connect" : "Disconnected")}
            </span>
            ${gd.account_email ? `<span class="linked-account-badge font-mono">${this.escapeHtml(gd.account_email)}</span>` : ""}
            ${storageMeterHtml}
          </div>
          <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
            ${this.buildSignInHelpBadge("gdrive")}
            ${connected ? `
              <button type="button" class="action-icon-btn linked-mini-btn is-accent" id="gdriveUploadBtn" onclick="LinkedApps.triggerGdriveUploadInput()" ${this.gdriveUploading ? "disabled" : ""}>
                <i data-lucide="upload" style="width:12px;height:12px;"></i> ${this.gdriveUploading ? "Uploading…" : "Upload"}
              </button>
              <button type="button" class="action-icon-btn linked-mini-btn" onclick="LinkedApps.toggleGdriveNewFolderBar()" title="New folder">
                <i data-lucide="folder-plus" style="width:12px;height:12px;"></i>
              </button>
              <button type="button" class="action-icon-btn linked-mini-btn" onclick="LinkedApps.loadGdriveFiles(false)" title="Refresh files" ${this.gdriveLoading ? "disabled" : ""}>
                <i data-lucide="refresh-cw" style="width:12px;height:12px;"></i>
              </button>
            ` : ""}
            <button type="button" class="action-icon-btn" id="gdriveGearBtn" onclick="LinkedApps.toggleGdriveSettings()" title="Google Drive OAuth settings" style="padding:5px 8px;">
              <i data-lucide="settings-2" style="width:13px;height:13px;"></i>
            </button>
          </div>
        </div>

        <form id="gdriveNewFolderBar" onsubmit="LinkedApps.createGdriveFolder(event)" class="linked-quick-remind-bar" style="display:${this.gdriveNewFolderOpen ? "flex" : "none"};" autocomplete="off">
          <input type="text" id="gdriveNewFolderInput" class="modal-input" placeholder="New folder name..." autocomplete="off" data-lpignore="true" style="flex:1 1 auto;">
          <button type="submit" class="action-icon-btn linked-save-btn">Create</button>
          <button type="button" class="action-icon-btn" onclick="LinkedApps.toggleGdriveNewFolderBar(false)">Cancel</button>
        </form>

        <div id="gdriveSettingsPopover" class="edim-popover-panel linked-provider-popover gdrive-oauth-popover" style="display:${this.gdriveSettingsOpen ? "block" : "none"};">
          <div class="edim-popover-head">
            <span>Google Drive OAuth 2.0</span>
            <button type="button" class="action-icon-btn linked-tiny-btn" onclick="LinkedApps.toggleGdriveSettings(false)" aria-label="Close"><i data-lucide="x" style="width:12px;height:12px;"></i></button>
          </div>
          <form onsubmit="LinkedApps.saveGdriveConfig(event)" class="edim-popover-form" autocomplete="off">
            <label class="edim-field-label">PETTR Authorized Redirect URI</label>
            <div class="gdrive-redirect-box font-mono">
              <code title="${this.escapeHtml(redirectUri)}">${this.escapeHtml(redirectUri)}</code>
              <button type="button" class="action-icon-btn linked-tiny-btn" onclick="LinkedApps.copyGdriveRedirectUri()" title="Copy redirect URI">
                <i data-lucide="copy" style="width:11px;height:11px;"></i>
              </button>
            </div>
            <label class="edim-field-label">OAuth Client ID ${hasClient ? `<span class="linked-field-status font-mono">(${this.escapeHtml(gd.client_id_masked || "Saved")})</span>` : ""}</label>
            <input type="text" id="gdriveClientIdInput" class="modal-input font-mono" placeholder="${hasClient ? "Saved — enter to replace" : "123456-abc.apps.googleusercontent.com"}" autocomplete="off" data-lpignore="true">
            <label class="edim-field-label">OAuth Client Secret</label>
            <input type="text" id="gdriveClientSecretInput" class="modal-input font-mono pettr-secret-mask" placeholder="${hasClient ? "•••••••••••• (saved)" : "GOCSPX-..."}" autocomplete="off" data-lpignore="true">
            <div style="font-size:11px;color:var(--text-muted);line-height:1.45;margin-top:2px;">
              Use User Type <strong>External</strong> (personal Gmail cannot choose Internal), keep Publishing status in <strong>Testing</strong>, and add your Drive email under <strong>Google Auth Platform &rarr; Audience &rarr; Test users</strong>.
            </div>
            ${gd.last_error ? `<div class="linked-provider-error font-mono">${this.escapeHtml(gd.last_error)}</div>` : ""}
            <div class="linked-btn-row" style="flex-wrap:wrap;margin-top:4px;">
              <button type="submit" class="action-icon-btn linked-save-btn">Save Client</button>
              ${hasGcalClient ? `<button type="button" class="action-icon-btn linked-mini-btn" onclick="LinkedApps.reuseGcalClientForDrive()">Reuse Calendar Client</button>` : ""}
              ${hasClient ? `<button type="button" class="action-icon-btn linked-mini-btn is-accent" onclick="LinkedApps.connectGdriveOAuth()">${connected ? "Re-authorize" : "Authorize Drive"}</button>` : ""}
              ${connected ? `<button type="button" class="action-icon-btn" onclick="LinkedApps.disconnectGdrive()" style="color:var(--urgent-orange);">Disconnect</button>` : ""}
            </div>
          </form>
        </div>

        ${!connected ? `
          <div class="linked-empty-state" style="min-height:240px;">
            <i data-lucide="hard-drive" style="width:28px;height:28px;color:var(--linked-theme-accent, #10b981);"></i>
            <div class="linked-empty-title">${hasClient ? "Ready to authorize your Google Drive" : "Connect Google Drive OAuth 2.0"}</div>
            <div style="font-size:12px;color:var(--text-muted);max-width:420px;text-align:center;">
              View folders, read Docs &amp; files inline, upload files, and download securely using encrypted server-side OAuth tokens.
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:center;">
              ${hasClient
                ? `<button type="button" class="action-icon-btn linked-save-btn" onclick="LinkedApps.connectGdriveOAuth()">Authorize Google Drive</button>`
                : (hasGcalClient
                    ? `<button type="button" class="action-icon-btn linked-save-btn" onclick="LinkedApps.reuseGcalClientForDrive()">Reuse Calendar OAuth Client</button>`
                    : `<button type="button" class="action-icon-btn linked-mini-btn is-accent" onclick="LinkedApps.toggleGdriveSettings(true)">Configure OAuth Client</button>`)}
              <button type="button" class="action-icon-btn linked-mini-btn" onclick="LinkedApps.toggleGdriveSettings(true)">OAuth Settings</button>
            </div>
          </div>
        ` : `
          <div class="gdrive-toolbar">
            <div class="gdrive-breadcrumbs">${breadcrumbsHtml}</div>
            <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
              <div class="edim-range-switch">
                <button type="button" class="edim-range-btn ${this.gdriveView === "browse" ? "active" : ""}" onclick="LinkedApps.setGdriveView('browse')">My Drive</button>
                <button type="button" class="edim-range-btn ${this.gdriveView === "recent" ? "active" : ""}" onclick="LinkedApps.setGdriveView('recent')">Recent</button>
                <button type="button" class="edim-range-btn ${this.gdriveView === "starred" ? "active" : ""}" onclick="LinkedApps.setGdriveView('starred')">Starred</button>
              </div>
              <div class="edim-picker-search-wrap" style="min-width:170px;">
                <i data-lucide="search" style="width:12px;height:12px;color:var(--text-muted);flex-shrink:0;"></i>
                <input type="text" id="gdriveSearchInput" class="edim-picker-search-input" placeholder="Search Drive..." value="${this.escapeHtml(this.gdriveQuery)}" oninput="LinkedApps.setGdriveQuery(this.value)" autocomplete="off" data-lpignore="true">
              </div>
            </div>
          </div>

          <div class="linked-gdrive-grid">
            <div class="gdrive-file-list" id="gdriveFileList">
              ${this.gdriveLoading && files.length === 0 ? `
                <div class="linked-empty-state"><div class="linked-empty-title">Loading Drive files…</div></div>
              ` : files.length === 0 ? `
                <div class="linked-empty-state">
                  <i data-lucide="folder-open" style="width:22px;height:22px;color:var(--text-muted);"></i>
                  <div class="linked-empty-title">No files in this view</div>
                  <button type="button" class="action-icon-btn linked-mini-btn is-accent" onclick="LinkedApps.triggerGdriveUploadInput()">Upload File</button>
                </div>
              ` : `
                ${folders.length ? `
                  <div class="gdrive-section-heading">Folders (${folders.length})</div>
                  <div class="gdrive-folder-grid">${folders.map(renderFolderTile).join("")}</div>
                ` : ""}
                ${regularFiles.length ? `
                  <div class="gdrive-section-heading">Files (${regularFiles.length})</div>
                  <div class="gdrive-file-grid">${regularFiles.map(renderFileCard).join("")}</div>
                ` : ""}
              `}
              ${this.gdriveNextPageToken ? `
                <button type="button" class="action-icon-btn linked-mini-btn" style="align-self:center;margin-top:6px;" onclick="LinkedApps.loadGdriveFiles(true)">Load More</button>
              ` : ""}
            </div>
            <div id="gdrivePreviewSlot" class="gdrive-preview-slot">
              ${this.renderGdrivePreviewHtml()}
            </div>
          </div>
        `}
      </div>
    `;

    const nextList = document.getElementById("gdriveFileList");
    if (nextList && prevListScrollTop > 0) {
      nextList.scrollTop = prevListScrollTop;
    }
    if (wasSearchFocused) {
      const nextSearch = document.getElementById("gdriveSearchInput");
      if (nextSearch) {
        nextSearch.focus();
        if (typeof selStart === "number") {
          nextSearch.setSelectionRange(selStart, selStart);
        }
      }
    }
    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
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

    const hubBadgeEdim = document.getElementById("linkedHubBadgeEdim");
    if (hubBadgeEdim) {
      hubBadgeEdim.textContent = status.text;
      hubBadgeEdim.className = `linked-status-pill ${status.cls}`;
    }

    const slotDotEdim = document.getElementById("linkedSlotDotEdim");
    if (slotDotEdim) {
      slotDotEdim.classList.toggle("is-live", status.cls === "is-connected" || Boolean(this._edimWebviewRunning));
    }

    const counts = this.overview?.counts || {};
    const totalUpcoming = Number(counts.all_upcoming ?? ((counts.deadlines || 0) + (counts.classes || 0)));
    const hasUrl = Boolean((this.overview?.feed?.feed_url || "").trim());
    const portalSuffix = this._edimWebviewRunning ? " · Portal live" : "";
    const hubMetaEdim = document.getElementById("linkedHubMetaEdim");
    if (hubMetaEdim) {
      if (totalUpcoming > 0) {
        hubMetaEdim.textContent = `${totalUpcoming} upcoming${portalSuffix}`;
      } else if (hasUrl) {
        hubMetaEdim.textContent = `Up to date${portalSuffix}`;
      } else {
        hubMetaEdim.textContent = this._edimWebviewRunning ? "Portal live · Link .ics feed" : "Link .ics feed";
      }
    }

    const deadlines = Array.isArray(this.overview?.upcoming_deadlines) ? this.overview.upcoming_deadlines : [];
    const classes = Array.isArray(this.overview?.upcoming_classes) ? this.overview.upcoming_classes : [];
    const allItems = Array.isArray(this.overview?.all_upcoming_items) ? this.overview.all_upcoming_items : [];
    const upcomingSource = deadlines.length > 0 ? deadlines : (classes.length > 0 ? classes : allItems);
    const previewRows = upcomingSource.slice(0, 2).map((it) => {
      const dueStr = it.due_date ? String(it.due_date).trim().slice(5, 10) : "";
      return {
        text: it.title || it.course_code || "Upcoming event",
        tag: dueStr || (it.course_code ? String(it.course_code) : ""),
      };
    });
    const fallback = hasUrl
      ? "No upcoming deadlines"
      : "Link .ics or open portal";
    this._renderHubPreview("linkedHubPreviewEdim", previewRows, fallback);
    this.renderHubTicker();
  },

  updateWebviewMonolithBadge(wvStatus) {
    this._edimWebviewRunning = Boolean(wvStatus?.running);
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
    const s = String(dtStr).trim().replace("T", " ").replace(/Z$/, "");
    const parts = s.split(" ");
    const datePart = parts[0];
    const timePart = parts[1] ? parts[1].slice(0, 5) : "";
    try {
      const [y, m, d] = datePart.split("-").map(Number);
      const dt = new Date(y, m - 1, d);
      if (Number.isNaN(dt.getTime())) return String(dtStr).trim();
      const dayLabel = dt.toLocaleDateString([], { weekday: "short", month: "short", day: "numeric" });
      return timePart ? `${dayLabel} · ${timePart}` : dayLabel;
    } catch (_) {
      return String(dtStr).trim();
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
      const [edimRes, p3Res, gdRes] = await Promise.all([
        fetch("/api/integrations/edimension"),
        fetch("/api/linked/overview"),
        fetch("/api/linked/gdrive/status"),
      ]);
      if (edimRes.ok) {
        const data = await edimRes.json();
        this.overview = data;
        this.renderOverview(data);
      }
      if (gdRes.ok) {
        const gdata = await gdRes.json();
        this.gdriveStatus = gdata.gdrive || null;
        this.gdriveRedirectUri = gdata.redirect_uri || "";
      }
      if (p3Res.ok) {
        const pdata = await p3Res.json();
        this._phase3ReceivedAt = Date.now();
        this.phase3Overview = pdata.providers || {};
        this.updateProviderHubBadges();
        if (this.PHASE3_IDS.includes(this.selectedApp)) {
          this.renderProviderWorkspace(this.selectedApp);
        }
      } else {
        this.updateGdriveHubBadge();
      }
      if (this.selectedApp === "gdrive") {
        this.renderGdriveWorkspace();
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
    if (this.coursesOpen) {
      this.renderCoursesPopover();
    }
    if (this.pickerOpen) {
      this.renderDashboardPicker();
    }

    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
  },

  toggleCoursesPopover(forceState) {
    const pop = document.getElementById("edimCoursesPopover");
    if (!pop) return;
    const next = typeof forceState === "boolean" ? forceState : pop.style.display !== "block";
    this.coursesOpen = next;
    pop.style.display = next ? "block" : "none";
    pop.classList.toggle("is-open", next);
    if (next) {
      this.toggleFeedSettings(false);
      if (typeof EdimensionWebview !== "undefined" && EdimensionWebview.toggleVaultPopover) {
        EdimensionWebview.toggleVaultPopover(false);
      }
      this.renderCoursesPopover();
      this.scrambleCourseColorInput(true);
    }
    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
  },

  _normalizeHexColor(raw) {
    let val = String(raw || "").trim().toLowerCase();
    const m3 = val.match(/^#([0-9a-f]{3})$/);
    if (m3) {
      val = `#${m3[1][0]}${m3[1][0]}${m3[1][1]}${m3[1][1]}${m3[1][2]}${m3[1][2]}`;
    }
    return val;
  },

  pickScrambledCourseColor(excludeCurrent = true) {
    const courses = Array.isArray(this.overview?.manual_courses) ? this.overview.manual_courses : [];
    const used = new Set(courses.map(c => this._normalizeHexColor(c.color)).filter(Boolean));
    const currentVal = this._normalizeHexColor(document.getElementById("edimCourseColorInput")?.value);
    let unused = this.COURSE_COLOR_PALETTE.filter(c => !used.has(this._normalizeHexColor(c)));
    if (excludeCurrent && unused.length > 1) {
      const diff = unused.filter(c => this._normalizeHexColor(c) !== currentVal);
      if (diff.length > 0) unused = diff;
    }
    if (unused.length > 0) {
      return unused[Math.floor(Math.random() * unused.length)];
    }
    for (let i = 0; i < 48; i += 1) {
      const hue = (Math.random() * 360) % 360;
      const cand = this._hslToHex(hue, 78, 58);
      if (!used.has(cand) && (!excludeCurrent || cand !== currentVal)) return cand;
    }
    return "#38bdf8";
  },

  _hslToHex(h, s, l) {
    const s1 = s / 100;
    const l1 = l / 100;
    const a = s1 * Math.min(l1, 1 - l1);
    const f = (n) => {
      const k = (n + h / 30) % 12;
      const col = l1 - a * Math.max(Math.min(k - 3, 9 - k, 1), -1);
      return Math.round(255 * col).toString(16).padStart(2, "0");
    };
    return `#${f(0)}${f(8)}${f(4)}`;
  },

  scrambleCourseColorInput(onlyIfCollision = false) {
    const colorEl = document.getElementById("edimCourseColorInput");
    if (!colorEl) return;
    const courses = Array.isArray(this.overview?.manual_courses) ? this.overview.manual_courses : [];
    const used = new Set(courses.map(c => this._normalizeHexColor(c.color)).filter(Boolean));
    const cur = this._normalizeHexColor(colorEl.value);
    if (onlyIfCollision && cur && !used.has(cur)) return;
    colorEl.value = this.pickScrambledCourseColor(!onlyIfCollision);
  },

  renderCoursesPopover() {
    const listEl = document.getElementById("edimCoursesList");
    if (!listEl) return;
    const courses = Array.isArray(this.overview?.manual_courses) ? this.overview.manual_courses : [];
    this.scrambleCourseColorInput(true);
    if (courses.length === 0) {
      listEl.innerHTML = `<div style="font-size:11.5px; color:var(--text-muted); padding:6px 2px;">No courses added yet. Add one above to tag assignments, tasks, or projects.</div>`;
      return;
    }
    listEl.innerHTML = courses.map(c => `
      <div class="edim-course-row">
        <span class="edim-course-swatch" style="background:${this.escapeHtml(c.color || "var(--accent-cyan)")};"></span>
        <span class="edim-course-row-name">${this.escapeHtml(c.display_name || `${c.course_code || ""} ${c.course_name || ""}`.trim())}</span>
        <button type="button" class="action-icon-btn linked-tiny-btn" onclick="LinkedApps.deleteManualCourse(${c.id})" title="Delete course" style="color:var(--urgent-orange);">
          <i data-lucide="trash-2" style="width:11px;height:11px;"></i>
        </button>
      </div>
    `).join("");
    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
  },

  async createManualCourse(event) {
    if (event && event.preventDefault) event.preventDefault();
    const codeEl = document.getElementById("edimCourseCodeInput");
    const nameEl = document.getElementById("edimCourseNameInput");
    const colorEl = document.getElementById("edimCourseColorInput");
    const course_code = (codeEl?.value || "").trim();
    const course_name = (nameEl?.value || "").trim();
    const color = this._normalizeHexColor(colorEl?.value || "");
    if (!course_code && !course_name) {
      if (typeof App !== "undefined" && App.showToast) App.showToast("Enter a course code or name", true);
      return;
    }
    const existing = Array.isArray(this.overview?.manual_courses) ? this.overview.manual_courses : [];
    const targetCodeNorm = course_code.toUpperCase();
    const collision = color && existing.find(c =>
      this._normalizeHexColor(c.color) === color
      && !(targetCodeNorm && String(c.course_code || "").toUpperCase() === targetCodeNorm)
    );
    if (collision) {
      if (typeof App !== "undefined" && App.showToast) {
        App.showToast(`Colour already used by ${collision.display_name || collision.course_code} — pick another or click shuffle.`, true);
      }
      return;
    }
    try {
      const res = await fetch("/api/courses", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ course_code, course_name, color }),
      });
      const data = await res.json();
      if (!res.ok) {
        if (typeof App !== "undefined" && App.showToast) App.showToast(data.detail || "Could not create course", true);
        return;
      }
      this.overview = data;
      if (codeEl) codeEl.value = "";
      if (nameEl) nameEl.value = "";
      this.renderOverview(data);
      this.scrambleCourseColorInput(false);
      if (typeof App !== "undefined" && App.showToast) App.showToast(`Added course ${data.course?.display_name || course_code || course_name}`);
    } catch (_) {}
  },

  async deleteManualCourse(courseId) {
    try {
      const res = await fetch(`/api/courses/${courseId}`, { method: "DELETE" });
      if (!res.ok) return;
      const data = await res.json();
      this.overview = data;
      this.renderOverview(data);
      if (typeof Dashboard !== "undefined" && Dashboard.refresh) Dashboard.refresh();
      if (typeof App !== "undefined" && App.showToast) App.showToast("Removed course");
    } catch (_) {}
  },

  async tagEdimItemCourse(itemId, rawCourseId) {
    const course_id = rawCourseId ? Number(rawCourseId) : null;
    try {
      const res = await fetch(`/api/integrations/edimension/items/${itemId}/course`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ course_id }),
      });
      if (!res.ok) return;
      const data = await res.json();
      this.overview = data;
      this.renderOverview(data);
      if (typeof App !== "undefined" && App.showToast) App.showToast("Updated course tag");
    } catch (_) {}
  },

  async dismissEdimItem(itemId) {
    try {
      const res = await fetch(`/api/integrations/edimension/items/${itemId}/dismiss`, { method: "POST" });
      if (!res.ok) return;
      const data = await res.json();
      this.overview = data;
      this.renderOverview(data);
      if (typeof History !== "undefined" && History.refresh) History.refresh();
      if (typeof App !== "undefined" && App.haptic) App.haptic("light");
      if (typeof App !== "undefined" && App.showToast) App.showToast("Assignment dismissed — recoverable from History → Archive");
    } catch (_) {}
  },

  renderCourseSelectorHtml(item) {
    const courses = Array.isArray(this.overview?.manual_courses) ? this.overview.manual_courses : [];
    const curId = item.course_id ? Number(item.course_id) : 0;
    return `
      <select class="edim-course-select font-mono" aria-label="Tag assignment course" title="Tag assignment to a course"
              onchange="LinkedApps.tagEdimItemCourse(${item.id}, this.value)" onclick="event.stopPropagation()">
        <option value="">${courses.length ? "Tag course…" : "No courses"}</option>
        ${courses.map(c => `
          <option value="${c.id}" ${Number(c.id) === curId ? "selected" : ""}>${this.escapeHtml(c.course_code || c.course_name)}</option>
        `).join("")}
      </select>
    `;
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
      if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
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
            ${this.renderCourseSelectorHtml(it)}
            <button type="button" class="action-icon-btn linked-tiny-btn" onclick="event.stopPropagation(); LinkedApps.openPushToNoteModal('edimension_item', ${it.id})" title="Pin to Notes Pinboard">
              <i data-lucide="pin" style="width:12px;height:12px;"></i>
            </button>
            <button type="button" class="action-icon-btn linked-tiny-btn" onclick="LinkedApps.dismissEdimItem(${it.id})" title="Dismiss assignment (restore later in History → Archive)" style="margin-left:auto; color:var(--text-muted);">
              <i data-lucide="archive-x" style="width:12px;height:12px;"></i>
            </button>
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
    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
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
    const backdrop = document.getElementById("edimDrawerBackdrop");
    const triggerBtn = document.getElementById("dashboardEdimPickerBtn");
    if (!drawer) return;

    const nextOpen = typeof forceState === "boolean" ? forceState : !this.pickerOpen;
    this.pickerOpen = nextOpen;
    if (typeof App !== "undefined" && App.haptic) App.haptic("light");
    drawer.classList.toggle("is-open", nextOpen);
    if (backdrop) backdrop.classList.toggle("is-open", nextOpen);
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
      if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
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
            <span class="edim-drag-grip"
                  title="Drag onto Dashboard card"
                  ontouchstart="LinkedApps.handleTouchDragStart(event, ${it.id})">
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
            ${this.renderCourseSelectorHtml(it)}
            <button type="button" class="action-icon-btn linked-tiny-btn" onclick="event.stopPropagation(); LinkedApps.openPushToNoteModal('edimension_item', ${it.id})" title="Pin to Notes Pinboard">
              <i data-lucide="pin" style="width:12px;height:12px;"></i>
            </button>
            <button type="button" class="action-icon-btn linked-tiny-btn" onclick="LinkedApps.dismissEdimItem(${it.id})" title="Dismiss assignment (restore in Archive)" style="margin-left:auto; color:var(--text-muted);">
              <i data-lucide="archive-x" style="width:12px;height:12px;"></i>
            </button>
          </div>
        </article>
      `;
    }).join("");
    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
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

  handleTouchDragStart(event, itemId) {
    const touch = event?.touches?.[0];
    if (!touch) return;
    const allItems = this.overview?.all_upcoming_items || [];
    const item = allItems.find(x => Number(x.id) === Number(itemId));
    if (!item) return;

    if (event.cancelable) event.preventDefault();
    this._activeDragItem = item;
    if (typeof App !== "undefined" && App.haptic) App.haptic("detent");
    document.body.classList.add("edim-dragging", "edim-touch-dragging");

    let ghost = document.getElementById("edimTouchDragGhost");
    if (!ghost) {
      ghost = document.createElement("div");
      ghost.id = "edimTouchDragGhost";
      ghost.className = "edim-touch-drag-ghost";
      document.body.appendChild(ghost);
    }
    ghost.textContent = item.title || "eDimension item";
    ghost.style.left = `${touch.clientX}px`;
    ghost.style.top = `${touch.clientY}px`;
    ghost.style.display = "block";

    const zoneIds = ["focusCardSection", "trivialCardSection", "eventsCardSection", "priorityMatrixCard"];
    const detectZone = (cx, cy) => {
      for (const zid of zoneIds) {
        const el = document.getElementById(zid);
        if (!el) continue;
        const r = el.getBoundingClientRect();
        if (cx >= r.left && cx <= r.right && cy >= r.top && cy <= r.bottom) {
          return { el, zid };
        }
      }
      return null;
    };

    let lastZoneId = null;
    const onMove = (ev) => {
      const t = ev.touches?.[0];
      if (!t) return;
      if (ev.cancelable) ev.preventDefault();
      ghost.style.left = `${t.clientX}px`;
      ghost.style.top = `${t.clientY}px`;
      document.querySelectorAll(".edim-drop-hover").forEach(el => el.classList.remove("edim-drop-hover"));
      const hit = detectZone(t.clientX, t.clientY);
      if (hit) {
        hit.el.classList.add("edim-drop-hover");
        if (hit.zid !== lastZoneId && typeof App !== "undefined" && App.haptic) {
          App.haptic("tick");
        }
        lastZoneId = hit.zid;
      } else {
        lastZoneId = null;
      }
    };

    const onEnd = async (ev) => {
      window.removeEventListener("touchmove", onMove);
      window.removeEventListener("touchend", onEnd);
      window.removeEventListener("touchcancel", onEnd);
      const t = ev.changedTouches?.[0];
      ghost.style.display = "none";
      document.body.classList.remove("edim-dragging", "edim-touch-dragging");
      document.querySelectorAll(".edim-drop-hover").forEach(el => el.classList.remove("edim-drop-hover"));
      this._activeDragItem = null;
      if (!t) return;
      const hit = detectZone(t.clientX, t.clientY);
      if (!hit) return;
      if (typeof App !== "undefined" && App.haptic) App.haptic("double");
      if (hit.zid === "focusCardSection") await this.pullItem(item.id, "focus", false);
      else if (hit.zid === "trivialCardSection") await this.pullItem(item.id, "trivial", false);
      else if (hit.zid === "eventsCardSection") await this.pullItem(item.id, "event", false);
      else if (hit.zid === "priorityMatrixCard") {
        await this.pullItem(item.id, item.item_type === "event" ? "event" : "focus", true);
      }
    };

    window.addEventListener("touchmove", onMove, { passive: false });
    window.addEventListener("touchend", onEnd);
    window.addEventListener("touchcancel", onEnd);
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

  async openPushToNoteModal(sourceType, itemId, prefillClip = null) {
    const modal = document.getElementById("linkedPushToNoteModal");
    const summaryEl = document.getElementById("linkedPushToNoteSummary");
    const clipFields = document.getElementById("linkedPushToNoteClipFields");
    const selectEl = document.getElementById("linkedPushNoteSelect");
    const newTitleRow = document.getElementById("linkedPushNewTitleRow");
    const newTitleInput = document.getElementById("linkedPushNewTitleInput");
    const inlineCb = document.getElementById("linkedPushAlsoInlineCb");
    const headingEl = document.getElementById("linkedPushToNoteHeading");
    if (!modal || !selectEl) return;

    let displayTitle = "Reference";
    let displaySub = "";
    let fileMeta = null;

    if (sourceType === "gdrive_file") {
      const f = (this.gdriveFiles || []).find(x => String(x.id) === String(itemId))
        || (this.gdriveSelectedFile && String(this.gdriveSelectedFile.id) === String(itemId) ? this.gdriveSelectedFile : null);
      fileMeta = f || { id: itemId, name: String(itemId) };
      displayTitle = fileMeta.name || "Google Drive File";
      displaySub = "Google Drive · Live reference (no local copy cached)";
    } else if (sourceType === "edimension_item") {
      const allEdim = [
        ...(this.overview?.all_upcoming_items || []),
        ...(this.overview?.deadlines || []),
        ...(this.overview?.classes || [])
      ];
      const ed = allEdim.find(x => Number(x.id) === Number(itemId));
      displayTitle = ed?.title || `eDimension Item #${itemId}`;
      displaySub = [ed?.course_code || ed?.project_name, ed?.due_date || ed?.start_time].filter(Boolean).join(" · ") || "eDimension";
    } else if (sourceType === "webview_clip") {
      displayTitle = prefillClip?.title || "Portal Web Clip";
      displaySub = prefillClip?.url || prefillClip?.provider || "Webview Clip";
    } else {
      if (!this.providerOverview) {
        try {
          const pr = await fetch("/api/linked/overview");
          if (pr.ok) this.providerOverview = await pr.json();
        } catch (_) {}
      }
      let found = null;
      const provs = this.providerOverview?.providers || {};
      for (const p of Object.values(provs)) {
        const hit = (p?.items || []).find(x => Number(x.id) === Number(itemId));
        if (hit) { found = hit; break; }
      }
      displayTitle = found?.title || `Linked Item #${itemId}`;
      displaySub = [found?.provider, found?.subtitle].filter(Boolean).join(" · ") || "Linked App";
    }

    this._pendingPushToNote = { sourceType, itemId, fileMeta, prefillClip, displayTitle };

    if (headingEl) {
      headingEl.textContent = sourceType === "webview_clip" ? "Clip Portal Reference to Note" : "Pin to Note";
    }
    if (summaryEl) {
      summaryEl.innerHTML = `<div style="font-weight:700; margin-bottom:2px;">${this.escapeHtml(displayTitle)}</div><div class="font-mono" style="font-size:11px; color:var(--text-muted);">${this.escapeHtml(displaySub)}</div>`;
    }
    if (clipFields) {
      if (sourceType === "webview_clip") {
        clipFields.style.display = "flex";
        const ct = document.getElementById("linkedPushClipTitle");
        const cs = document.getElementById("linkedPushClipSnippet");
        if (ct) ct.value = prefillClip?.title || "";
        if (cs) cs.value = prefillClip?.snippet || "";
      } else {
        clipFields.style.display = "none";
      }
    }

    let notesList = (typeof Notes !== "undefined" && Array.isArray(Notes.allNotes) && Notes.allNotes.length)
      ? Notes.allNotes
      : [];
    if (notesList.length === 0) {
      try {
        const nr = await fetch("/api/notes");
        if (nr.ok) notesList = await nr.json();
      } catch (_) {}
    }

    const activeNoteId = (typeof Notes !== "undefined" && Notes.currentNoteId) ? String(Notes.currentNoteId) : "";
    let opts = (notesList || []).map(n =>
      `<option value="${n.id}" ${String(n.id) === activeNoteId ? "selected" : ""}>${this.escapeHtml(n.title || "Untitled Note")}</option>`
    ).join("");
    opts += `<option value="__new__"${(notesList || []).length === 0 ? " selected" : ""}>+ Create New Note</option>`;
    selectEl.innerHTML = opts;

    const isNew = selectEl.value === "__new__";
    if (newTitleRow) newTitleRow.style.display = isNew ? "block" : "none";
    if (newTitleInput) newTitleInput.value = displayTitle.slice(0, 120);
    if (inlineCb) inlineCb.checked = true;

    modal.style.display = "flex";
    if (window.lucide) window.lucide.createIcons();
  },

  openWebviewClipToNote() {
    const prov = this.selectedApp === "outlook" ? "outlook" : "edimension";
    const urlText = (document.getElementById("edimWebviewUrlLabel")?.textContent || "").trim();
    const cleanUrl = /^https?:\/\//i.test(urlText) ? urlText : "";
    const defaultTitle = prov === "outlook"
      ? (urlText && urlText !== "Sleeping" ? `Outlook — ${urlText}` : "Outlook Message Clip")
      : (urlText && urlText !== "Sleeping" ? `eDimension — ${urlText}` : "eDimension Portal Clip");
    this.openPushToNoteModal("webview_clip", null, {
      provider: prov,
      title: defaultTitle,
      url: cleanUrl,
      snippet: ""
    });
  },

  onPushNoteSelectChange(val) {
    const row = document.getElementById("linkedPushNewTitleRow");
    if (row) row.style.display = val === "__new__" ? "block" : "none";
  },

  closePushToNoteModal() {
    const modal = document.getElementById("linkedPushToNoteModal");
    if (modal) modal.style.display = "none";
    this._pendingPushToNote = null;
  },

  async submitPushToNote(event) {
    event.preventDefault();
    const ctx = this._pendingPushToNote;
    if (!ctx) return;

    const selectEl = document.getElementById("linkedPushNoteSelect");
    const newTitle = (document.getElementById("linkedPushNewTitleInput")?.value || "").trim() || ctx.displayTitle;
    const alsoInline = Boolean(document.getElementById("linkedPushAlsoInlineCb")?.checked);
    const chosenVal = selectEl ? selectEl.value : "__new__";
    const noteId = chosenVal && chosenVal !== "__new__" ? Number(chosenVal) : null;

    try {
      let result = null;
      if (ctx.sourceType === "webview_clip") {
        let targetNoteId = noteId;
        const clipTitle = (document.getElementById("linkedPushClipTitle")?.value || "").trim() || ctx.displayTitle;
        const clipSnippet = (document.getElementById("linkedPushClipSnippet")?.value || "").trim();
        const clipUrl = ctx.prefillClip?.url || "";
        const clipProv = ctx.prefillClip?.provider || "clip";
        if (!targetNoteId) {
          const cr = await fetch("/api/notes", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ title: newTitle || clipTitle, content: "" })
          });
          const cd = await cr.json();
          targetNoteId = cd.note?.id;
        }
        const res = await fetch(`/api/notes/${targetNoteId}/pins`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            provider: clipProv,
            item_kind: "clip",
            external_id: `${clipProv}:${Date.now()}`,
            title: clipTitle,
            subtitle: clipUrl ? clipUrl.replace(/^https?:\/\//, "").slice(0, 60) : `${clipProv} webview clip`,
            snippet: clipSnippet,
            external_url: clipUrl
          })
        });
        result = await res.json();
        if (!res.ok) throw new Error(result.detail || "Could not clip to note");
        result.note_id = targetNoteId;
      } else {
        const endpoint = ctx.sourceType === "gdrive_file"
          ? `/api/linked/gdrive/files/${encodeURIComponent(ctx.itemId)}/pin-to-note`
          : `/api/linked/items/${ctx.itemId}/pin-to-note`;
        const payload = {
          note_id: noteId,
          new_note_title: noteId ? null : newTitle,
          item_source: ctx.sourceType,
          file_meta: ctx.fileMeta || null
        };
        const res = await fetch(endpoint, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload)
        });
        result = await res.json();
        if (!res.ok) throw new Error(result.detail || "Could not pin to note");
      }

      const targetNoteId = result.note_id || noteId;
      const pin = result.pin;

      if (alsoInline && pin && targetNoteId && typeof Notes !== "undefined") {
        if (String(Notes.currentNoteId) === String(targetNoteId) && document.getElementById("noteContentArea")) {
          const cardHtml = `${Notes.buildInlinePinCardHtml(pin)}<p><br></p>`;
          document.getElementById("noteContentArea").insertAdjacentHTML("beforeend", cardHtml);
          await Notes.saveCurrentNote();
        } else {
          const notesRes = await fetch("/api/notes");
          const allNotes = notesRes.ok ? await notesRes.json() : [];
          const targetNote = (allNotes || []).find(n => String(n.id) === String(targetNoteId));
          if (targetNote) {
            const cardHtml = `${Notes.buildInlinePinCardHtml(pin)}<p><br></p>`;
            await fetch("/api/notes", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({
                id: targetNote.id,
                title: targetNote.title || newTitle,
                content: `${targetNote.content || ""}${cardHtml}`,
                project_name: targetNote.project_name || null,
                folder_name: targetNote.folder_name || null,
                event_id: targetNote.event_id || null,
                event_title: targetNote.event_title || null,
                update_links: true
              })
            });
          }
        }
      }

      this.closePushToNoteModal();
      if (typeof Notes !== "undefined") {
        await Promise.all([Notes.loadAllPins(), Notes.loadNotes(Notes.currentNoteId || targetNoteId)]);
      }
      if (typeof App !== "undefined" && App.showToast) {
        App.showToast(`Pinned to Notes${alsoInline ? " (with inline reference)" : ""}`);
      }
    } catch (err) {
      console.error(err);
      if (typeof App !== "undefined" && App.showToast) App.showToast(err.message || "Failed to pin to note", true);
    }
  },
};

window.LinkedApps = LinkedApps;
