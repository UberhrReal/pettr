/**
 * Cassandra (Cazz) Chat: Minimal Free-Drag Frosted Dock & 3D Embodied Companion Controller
 *
 * Manages chat state, free-drag dock choreography (Focus-Cockpit style),
 * 4 dedicated icon quick actions, and synchronisation with Horace3D (Cazz).
 */

const HoraceChat = {
  isOpen: false,
  messages: [],
  isSending: false,
  activeModel: "Local LLM",
  isOnline: false,
  mood: "idle",
  _moodTimer: null,
  _busyRotateTimer: null,
  _lastBusyAnim: "",
  _clearArmTimer: null,
  _clearArmed: false,
  SIZE_STORAGE_KEY: "pettr_cazz_panel_size",
  dragOffsetX: 0,
  dragOffsetY: 0,
  _dragActive: false,
  customWidth: null,
  customHeight: null,
  isResizing: false,

  BUSY_ANIMATIONS: [
    { id: "juggle", quip: "Juggling tokens..." },
    { id: "coffee", quip: "Brewing espresso..." },
    { id: "radar", quip: "Scanning backlog..." },
    { id: "typing", quip: "Typing..." },
    { id: "gears", quip: "Overclocking..." },
    { id: "book", quip: "Checking..." },
    { id: "telescope", quip: "Stargazing..." },
    { id: "hourglass", quip: "Timing thoughts..." }
  ],

  HEADER_WHISPERS: [
    "cozy in the rack tonight, how are we doing?",
    "you still have 37 browser tabs open, don't you",
    "gentle nudge: sip some water~",
    "holding down the home shelf while cloud AIs nap"
  ],

  INPUT_PLACEHOLDERS: [
    "Chat with Cazz, vent, or ask about your day...",
    "Check the server, sort today's focus, or just hang out...",
    "Tell me what we're focusing on today..."
  ],

  renderBotSvg(size = 22) {
    return `
      <svg class="horace-bot-svg cazz-fox-svg" viewBox="0 0 36 36" width="${size}" height="${size}" fill="none" aria-hidden="true">
        <defs>
          <linearGradient id="cazzFoxEarFill" x1="8" y1="4" x2="28" y2="28" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stop-color="#e0f2fe"/>
            <stop offset="55%" stop-color="#c7d2fe"/>
            <stop offset="100%" stop-color="#f9a8d4"/>
          </linearGradient>
        </defs>
        <!-- Left & right crystalline fox ears -->
        <polygon points="8.5,16.5 9.2,4.6 15.8,11.6" fill="url(#cazzFoxEarFill)" fill-opacity="0.28" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/>
        <polygon points="10.4,14.6 10.6,7.4 14.3,11.6" fill="#6366f1" fill-opacity="0.45"/>
        <polygon points="27.5,16.5 26.8,4.6 20.2,11.6" fill="url(#cazzFoxEarFill)" fill-opacity="0.28" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/>
        <polygon points="25.6,14.6 25.4,7.4 21.7,11.6" fill="#6366f1" fill-opacity="0.45"/>
        <!-- Faceted diamond fox head & tapered snout -->
        <polygon points="18,10.5 28.2,17.2 24.4,24.8 18,30.2 11.6,24.8 7.8,17.2" fill="url(#cazzFoxEarFill)" fill-opacity="0.22" stroke="currentColor" stroke-width="1.55" stroke-linejoin="round"/>
        <!-- Serene inner eye glints -->
        <path d="M12.2 19.6L15.1 20.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>
        <path d="M23.8 19.6L20.9 20.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>
        <!-- Nose crystal & delicate star glint -->
        <polygon points="18,26.8 19.8,28.4 18,30.1 16.2,28.4" fill="currentColor"/>
        <path d="M30.5 6.2L31.2 8.2L33.2 8.9L31.2 9.6L30.5 11.6L29.8 9.6L27.8 8.9L29.8 8.2Z" fill="#f9a8d4"/>
      </svg>
    `;
  },

  setMood(mood, revertAfterMs = 0) {
    this.mood = mood;
    if (this._moodTimer) {
      clearTimeout(this._moodTimer);
      this._moodTimer = null;
    }
    const panel = document.getElementById("horacePanel");
    if (panel) panel.dataset.mood = mood;

    if (typeof window.Horace3D !== "undefined" && Horace3D.setMood) {
      Horace3D.setMood(mood);
      if (mood === "happy" && Horace3D.triggerCelebration) {
        Horace3D.triggerCelebration(1.55);
      }
    }
    if (mood !== "thinking" && !this.isSending) {
      this.updateLiveStatus();
    }

    if (revertAfterMs > 0) {
      this._moodTimer = setTimeout(() => {
        if (!this.isSending) {
          this.setMood(this.isOnline ? "idle" : "offline");
        }
      }, revertAfterMs);
    }
  },

  pickBusyAnimation(forceId = null) {
    const pool = this.BUSY_ANIMATIONS || [];
    if (!pool.length) return null;
    let chosen = forceId ? pool.find(a => a.id === forceId) : null;
    if (!chosen) {
      const candidates = pool.filter(a => a.id !== this._lastBusyAnim);
      const source = candidates.length > 0 ? candidates : pool;
      chosen = source[Math.floor(Math.random() * source.length)];
    }
    this._lastBusyAnim = chosen.id;

    const panel = document.getElementById("horacePanel");
    if (panel) panel.dataset.busyAnim = chosen.id;

    const typingLabel = document.getElementById("horaceTypingLabel");
    if (typingLabel) typingLabel.textContent = chosen.quip;
    this.updateLiveStatus(chosen.quip);

    if (typeof window.Horace3D !== "undefined" && Horace3D.setBusyAnim) {
      Horace3D.setBusyAnim(chosen.id);
    }
    return chosen;
  },

  clearBusyAnimation() {
    if (this._busyRotateTimer) {
      clearInterval(this._busyRotateTimer);
      this._busyRotateTimer = null;
    }
    const panel = document.getElementById("horacePanel");
    if (panel) delete panel.dataset.busyAnim;

    if (typeof window.Horace3D !== "undefined" && Horace3D.setBusyAnim) {
      Horace3D.setBusyAnim("");
    }
    this.updateLiveStatus();
  },

  init() {
    this.bindEvents();
    this.initDraggable();
    this.initResizable();
    this.restorePanelSize();
    this.checkStatus();
    this.loadHistory();
  },

  applyDragPosition() {
    const panel = document.getElementById("horacePanel");
    if (panel) {
      panel.style.setProperty("--horace-drag-x", `${Number(this.dragOffsetX.toFixed(2))}px`);
      panel.style.setProperty("--horace-drag-y", `${Number(this.dragOffsetY.toFixed(2))}px`);
    }
    if (typeof window.Horace3D !== "undefined" && Horace3D.updatePanelRect) {
      Horace3D.updatePanelRect(false);
    }
  },

  getPanelSizeBounds() {
    const minW = 340;
    let minH = 176;
    const panel = document.getElementById("horacePanel");
    if (panel) {
      const header = panel.querySelector(".horace-panel-header");
      const footer = panel.querySelector(".horace-panel-footer");
      const chromeH = (header ? header.offsetHeight : 44) + (footer ? footer.offsetHeight : 118) + 8;
      if (chromeH > 96) {
        minH = Math.max(minH, Math.ceil(chromeH));
      }
    }
    const maxW = Math.max(minW, (window.innerWidth || 1024) - 32);
    const maxH = Math.max(minH, (window.innerHeight || 768) - 36);
    return { minW, maxW, minH, maxH };
  },

  _ensurePanelFitsFooter() {
    const panel = document.getElementById("horacePanel");
    if (!panel || !panel.classList.contains("is-resized") || (window.innerWidth || 1024) <= 768) return;
    const { minH, maxH } = this.getPanelSizeBounds();
    const curH = this.customHeight || panel.offsetHeight || minH;
    const header = panel.querySelector(".horace-panel-header");
    const footer = panel.querySelector(".horace-panel-footer");
    const chromeH = (header ? header.offsetHeight : 44) + (footer ? footer.offsetHeight : 118);
    if (curH < minH) {
      this.customHeight = Math.min(maxH, minH);
      panel.style.height = `${this.customHeight}px`;
    }
    panel.classList.toggle("is-compact-height", (this.customHeight - chromeH) < 36);
  },

  applyPanelSize(w, h, { persist = false } = {}) {
    const panel = document.getElementById("horacePanel");
    if (!panel || (window.innerWidth || 1024) <= 768) return;
    const initialBounds = this.getPanelSizeBounds();
    const cw = Math.round(Math.max(initialBounds.minW, Math.min(initialBounds.maxW, Number(w) || 580)));
    panel.style.width = `${cw}px`;
    // Measure minH AFTER width applies so wrapped footer buttons never push the prompt bar out
    const { minH, maxH } = this.getPanelSizeBounds();
    const ch = Math.round(Math.max(minH, Math.min(maxH, Number(h) || 200)));
    this.customWidth = cw;
    this.customHeight = ch;
    panel.style.height = `${ch}px`;
    panel.classList.add("is-resized");
    this._ensurePanelFitsFooter();
    if (persist) {
      try {
        localStorage.setItem(this.SIZE_STORAGE_KEY, JSON.stringify({ width: cw, height: ch }));
      } catch (e) {}
    }
    if (typeof window.Horace3D !== "undefined" && Horace3D.updatePanelRect) {
      Horace3D.updatePanelRect(false);
    }
  },

  restorePanelSize() {
    if ((window.innerWidth || 1024) <= 768) return;
    try {
      const raw = localStorage.getItem(this.SIZE_STORAGE_KEY);
      if (!raw) return;
      const saved = JSON.parse(raw);
      if (saved && Number.isFinite(saved.width) && Number.isFinite(saved.height)) {
        this.applyPanelSize(saved.width, saved.height, { persist: false });
      }
    } catch (e) {}
  },

  clearPanelSize() {
    const panel = document.getElementById("horacePanel");
    this.customWidth = null;
    this.customHeight = null;
    if (panel) {
      panel.style.width = "";
      panel.style.height = "";
      panel.classList.remove("is-resized");
    }
    try {
      localStorage.removeItem(this.SIZE_STORAGE_KEY);
    } catch (e) {}
  },

  clampPanelToViewport() {
    const panel = document.getElementById("horacePanel");
    if (!panel || panel.style.display === "none") return;
    if ((window.innerWidth || 1024) <= 768) return;
    if (panel.classList.contains("is-resized") && this.customWidth && this.customHeight) {
      this.applyPanelSize(this.customWidth, this.customHeight, { persist: false });
    }
    const rect = panel.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    // Skip clamping while opening/closing scale(0.96) transform is still in flight
    if (Math.abs(rect.width - panel.offsetWidth) > 2) return;
    const pad = 16;
    let dx = this.dragOffsetX;
    let dy = this.dragOffsetY;
    if (rect.left < pad) dx += (pad - rect.left);
    else if (rect.right > window.innerWidth - pad) dx -= (rect.right - (window.innerWidth - pad));
    if (rect.top < pad) dy += (pad - rect.top);
    else if (rect.bottom > window.innerHeight - pad) dy -= (rect.bottom - (window.innerHeight - pad));
    if (dx !== this.dragOffsetX || dy !== this.dragOffsetY) {
      this.dragOffsetX = dx;
      this.dragOffsetY = dy;
      this.applyDragPosition();
    }
  },

  initResizable() {
    const panel = document.getElementById("horacePanel");
    if (!panel || panel.dataset.resizeBound === "1") return;
    const handles = panel.querySelectorAll(".horace-resize-handle[data-resize]");
    if (!handles.length) return;
    panel.dataset.resizeBound = "1";

    let dir = "";
    let startX = 0;
    let startY = 0;
    let startW = 580;
    let startH = 220;
    let startRect = null;
    let startDragX = 0;
    let startDragY = 0;

    const onMove = (e) => {
      if (!this.isResizing || !startRect) return;
      const dx = e.clientX - startX;
      const dy = e.clientY - startY;
      const { minW, maxW, minH, maxH } = this.getPanelSizeBounds();
      const pad = 16;

      let newW = startW;
      let newH = startH;
      let nextDragX = startDragX;
      let nextDragY = startDragY;

      if (dir.includes("e")) {
        const edgeMaxW = Math.min(maxW, Math.max(minW, (window.innerWidth - pad) - startRect.left));
        newW = Math.max(minW, Math.min(edgeMaxW, startW + dx));
        nextDragX = startDragX + (newW - startW) / 2;
      } else if (dir.includes("w")) {
        const edgeMaxW = Math.min(maxW, Math.max(minW, startRect.right - pad));
        newW = Math.max(minW, Math.min(edgeMaxW, startW - dx));
        nextDragX = startDragX - (newW - startW) / 2;
      }

      if (dir.includes("n")) {
        const edgeMaxH = Math.min(maxH, Math.max(minH, startRect.bottom - pad));
        newH = Math.max(minH, Math.min(edgeMaxH, startH - dy));
        nextDragY = startDragY;
      } else if (dir.includes("s")) {
        const edgeMaxH = Math.min(maxH, Math.max(minH, (window.innerHeight - pad) - startRect.top));
        newH = Math.max(minH, Math.min(edgeMaxH, startH + dy));
        nextDragY = startDragY + (newH - startH);
      }

      this.dragOffsetX = nextDragX;
      this.dragOffsetY = nextDragY;
      this.applyPanelSize(newW, newH, { persist: false });
      this.applyDragPosition();
    };

    const onUp = () => {
      if (!this.isResizing) return;
      this.isResizing = false;
      panel.classList.remove("is-resizing");
      const rect = panel.getBoundingClientRect();
      this.applyPanelSize(rect.width, rect.height, { persist: true });
      this.clampPanelToViewport();
      if (typeof window.Horace3D !== "undefined" && Horace3D.updatePanelRect) {
        Horace3D.updatePanelRect(true);
      }
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("pointerup", onUp);
      window.removeEventListener("pointercancel", onUp);
    };

    handles.forEach((hEl) => {
      hEl.addEventListener("pointerdown", (e) => {
        if ((window.innerWidth || 1024) <= 768) return;
        if (e.button !== undefined && e.button !== 0 && e.pointerType === "mouse") return;
        dir = hEl.dataset.resize || "";
        if (!dir) return;
        startRect = panel.getBoundingClientRect();
        startX = e.clientX;
        startY = e.clientY;
        startW = startRect.width;
        startH = startRect.height;
        startDragX = this.dragOffsetX;
        startDragY = this.dragOffsetY;
        this.isResizing = true;
        panel.classList.remove("is-recentering");
        panel.classList.add("is-resizing");
        window.addEventListener("pointermove", onMove);
        window.addEventListener("pointerup", onUp);
        window.addEventListener("pointercancel", onUp);
        if (e.cancelable) e.preventDefault();
        e.stopPropagation();
      });
    });

    if (window.datasetHoraceResizeClamp !== "1") {
      window.datasetHoraceResizeClamp = "1";
      window.addEventListener("resize", () => this.clampPanelToViewport(), { passive: true });
    }
  },

  recentre() {
    const panel = document.getElementById("horacePanel");
    this.dragOffsetX = 0;
    this.dragOffsetY = 0;
    if (panel) {
      panel.classList.add("is-recentering");
      this.clearPanelSize();
      this.applyDragPosition();
      window.setTimeout(() => panel.classList.remove("is-recentering"), 260);
    } else {
      this.clearPanelSize();
    }
  },

  initDraggable() {
    const handle = document.getElementById("horaceDragHandle");
    if (!handle || handle.dataset.dragBound === "1") return;
    handle.dataset.dragBound = "1";

    let startX = 0;
    let startY = 0;
    let baseX = 0;
    let baseY = 0;
    let minDx = -9999;
    let maxDx = 9999;
    let minDy = -9999;
    let maxDy = 9999;

    const onMove = (e) => {
      if (!this._dragActive) return;
      const rawDx = baseX + (e.clientX - startX);
      const rawDy = baseY + (e.clientY - startY);
      this.dragOffsetX = Math.max(minDx, Math.min(maxDx, rawDx));
      this.dragOffsetY = Math.max(minDy, Math.min(maxDy, rawDy));
      this.applyDragPosition();
    };

    const onUp = () => {
      if (!this._dragActive) return;
      this._dragActive = false;
      const panel = document.getElementById("horacePanel");
      if (panel) panel.classList.remove("is-dragging");
      if (typeof window.Horace3D !== "undefined" && Horace3D.updatePanelRect) {
        Horace3D.updatePanelRect(true);
      }
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("pointerup", onUp);
      window.removeEventListener("pointercancel", onUp);
    };

    handle.addEventListener("pointerdown", (e) => {
      if (e.button !== undefined && e.button !== 0 && e.pointerType === "mouse") return;
      if (e.target && e.target.closest("button, a, input, textarea")) return;
      const panel = document.getElementById("horacePanel");
      if (!panel) return;

      const rect = panel.getBoundingClientRect();
      const naturalLeft = rect.left - this.dragOffsetX;
      const naturalTop = rect.top - this.dragOffsetY;
      const pad = 16;
      minDx = pad - naturalLeft;
      maxDx = Math.max(minDx, (window.innerWidth - pad) - (naturalLeft + rect.width));
      minDy = pad - naturalTop;
      maxDy = Math.max(minDy, (window.innerHeight - pad) - (naturalTop + rect.height));

      this._dragActive = true;
      startX = e.clientX;
      startY = e.clientY;
      baseX = this.dragOffsetX;
      baseY = this.dragOffsetY;
      panel.classList.remove("is-recentering");
      panel.classList.add("is-dragging");
      window.addEventListener("pointermove", onMove);
      window.addEventListener("pointerup", onUp);
      window.addEventListener("pointercancel", onUp);
      if (e.cancelable) e.preventDefault();
    });

    handle.addEventListener("dblclick", (e) => {
      if (e.target && e.target.closest("button")) return;
      this.recentre();
    });
  },

  bindEvents() {
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && this.isOpen) {
        this.close();
      }
      if ((e.altKey && e.key.toLowerCase() === "h") || (e.ctrlKey && e.shiftKey && e.key.toLowerCase() === "h")) {
        e.preventDefault();
        this.toggle();
      }
    });
  },

  async checkStatus() {
    try {
      const res = await fetch("/api/llm/status");
      if (res.ok) {
        const data = await res.json();
        this.isOnline = !!data.online;
        this.activeModel = data.active_model || "llama3.2:latest";
        this.updateStatusUI();
      }
    } catch (e) {
      this.isOnline = false;
      this.updateStatusUI();
    }
  },

  updateLiveStatus(busyQuip = null) {
    const el = document.getElementById("horaceHeaderWhisper");
    if (!el) return;
    el.classList.remove("is-online", "is-busy", "is-offline");
    const labelEl = el.querySelector(".horace-live-label") || el;
    if (this.isSending || this.mood === "thinking" || busyQuip) {
      el.classList.add("is-busy");
      labelEl.textContent = busyQuip || "Thinking…";
      el.title = `Busy · ${busyQuip || "Thinking..."}`;
      return;
    }
    if (this.isOnline) {
      el.classList.add("is-online");
      const cleanModel = String(this.activeModel || "Local LLM").replace(/:latest$/i, "");
      labelEl.textContent = "Ready";
      el.title = `Ready · ${cleanModel}`;
    } else {
      el.classList.add("is-offline");
      labelEl.textContent = "Offline";
      el.title = "Offline (Ollama unreachable)";
    }
  },

  updateStatusUI() {
    const dot = document.getElementById("horaceStatusDot");
    if (dot) {
      dot.className = `horace-status-dot ${this.isOnline ? "online" : "offline"}`;
      dot.title = this.isOnline ? `Cazz online · ${this.activeModel}` : "Cazz offline (Ollama unreachable on port 11434)";
    }
    if (!this.isSending && (this.mood === "idle" || this.mood === "offline")) {
      this.setMood(this.isOnline ? "idle" : "offline");
    }
    this.updateLiveStatus();
  },

  askAboutSchool() {
    if (!this.isOpen) this.open(false);
    this.sendPresetPrompt("What school activities, deadlines, or eDimension announcements are coming up, Cazz?");
  },

  async loadHistory() {
    try {
      const res = await fetch("/api/llm/chat/history");
      if (res.ok) {
        const data = await res.json();
        this.messages = data.messages || [];
        this.renderMessages();
      }
    } catch (e) {
      console.warn("Failed to load Horace chat history:", e);
    }
  },

  toggle() {
    if (this.isOpen) {
      this.close();
    } else {
      this.open();
    }
  },

  boopAvatar(from3D = false) {
    if (this.isSending) {
      this.pickBusyAnimation();
      return;
    }
    this.setMood("booped", 1100);
    if (!from3D && typeof window.Horace3D !== "undefined" && Horace3D.reactBoop) {
      Horace3D.reactBoop();
    }
  },

  open(focusInput = true) {
    this.isOpen = true;
    const panel = document.getElementById("horacePanel");
    const backdrop = document.getElementById("horaceBackdrop");
    const btn = document.getElementById("horaceToggleBtn");

    document.body.classList.add("horace-summoned");
    if (typeof App !== "undefined") {
      if (App.toggleMobileTabFab) App.toggleMobileTabFab(false);
      if (App.toggleMobileToolWheel) App.toggleMobileToolWheel(false);
    }
    if (panel) {
      this.restorePanelSize();
      this.applyDragPosition();
      panel.style.display = "flex";
      void panel.offsetWidth;
      panel.classList.add("open");
      window.setTimeout(() => {
        if (this.isOpen) this.clampPanelToViewport();
      }, 380);
    }
    if (backdrop) backdrop.classList.add("open");
    if (btn) btn.classList.add("active");

    if (typeof window.Horace3D !== "undefined" && Horace3D.summon) {
      Horace3D.summon();
    }
    if (typeof WaveCanvas !== "undefined" && WaveCanvas.pause) {
      WaveCanvas.pause();
    }

    try {
      localStorage.setItem("pettr_horace_open", "true");
    } catch (e) {}

    this.checkStatus();
    this.setMood(this.isOnline ? "idle" : "offline");
    this.updateLiveStatus();
    this.scrollToBottom();

    // Opening banter goes into Cazz's head-anchored thought bubble instead of the dock header
    if (this.HEADER_WHISPERS?.length && typeof window.Horace3D !== "undefined" && Horace3D.showThought) {
      const whisper = this.HEADER_WHISPERS[Math.floor(Math.random() * this.HEADER_WHISPERS.length)];
      setTimeout(() => {
        if (this.isOpen && Horace3D.active && !Horace3D.dragging && !this.isSending) {
          Horace3D.showThought(whisper, true);
        }
      }, 650);
    }
    const inputEl = document.getElementById("horaceInput");
    if (inputEl && this.INPUT_PLACEHOLDERS?.length) {
      inputEl.placeholder = this.INPUT_PLACEHOLDERS[Math.floor(Math.random() * this.INPUT_PLACEHOLDERS.length)];
    }

    if (window.lucide) window.lucide.createIcons();

    if (focusInput) {
      setTimeout(() => {
        const input = document.getElementById("horaceInput");
        if (input) input.focus();
      }, 180);
    }
  },

  close() {
    this.isOpen = false;
    const panel = document.getElementById("horacePanel");
    const backdrop = document.getElementById("horaceBackdrop");
    const btn = document.getElementById("horaceToggleBtn");

    document.body.classList.remove("horace-summoned");
    if (typeof window.Horace3D !== "undefined" && Horace3D.dismiss) {
      Horace3D.dismiss();
    }
    if (typeof WaveCanvas !== "undefined" && WaveCanvas.resume) {
      WaveCanvas.resume();
    }
    if (panel) {
      panel.classList.remove("open", "is-dragging");
      setTimeout(() => {
        if (!this.isOpen) panel.style.display = "none";
      }, 280);
    }
    if (backdrop) backdrop.classList.remove("open");
    if (btn) btn.classList.remove("active");

    try {
      localStorage.setItem("pettr_horace_open", "false");
    } catch (e) {}
  },

  formatTime(dateStr) {
    if (!dateStr) return "";
    try {
      const d = new Date(dateStr.endsWith("Z") ? dateStr : dateStr + "Z");
      return d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", hour12: false });
    } catch (e) {
      return "";
    }
  },

  renderMessages() {
    const container = document.getElementById("horaceMessages");
    const panel = document.getElementById("horacePanel");
    if (!container) return;

    const hasMsgs = Array.isArray(this.messages) && this.messages.length > 0;
    if (panel) {
      panel.classList.toggle("has-messages", hasMsgs || this.isSending);
      this._ensurePanelFitsFooter();
    }

    if (!hasMsgs) {
      container.innerHTML = "";
      if (window.lucide) window.lucide.createIcons();
      return;
    }

    let html = "";
    this.messages.forEach(msg => {
      const isUser = msg.role === "user";
      const timeStr = this.formatTime(msg.created_at);
      const formattedContent = isUser ? this.escapeHtml(msg.content) : this.renderMessageContent(msg.content);

      if (isUser) {
        html += `
          <div class="horace-msg-row user">
            <div class="horace-msg-bubble user">
              <div class="horace-msg-content">${formattedContent}</div>
              ${timeStr ? `<div class="horace-msg-time">${timeStr}</div>` : ""}
            </div>
          </div>
        `;
      } else {
        const isNew = msg._isNew ? " just-arrived" : "";
        html += `
          <div class="horace-msg-row assistant">
            <div class="horace-msg-avatar" title="Cassandra / Cazz (${this.escapeHtml(msg.model || "Local")})">
              ${this.renderBotSvg(20)}
            </div>
            <div class="horace-msg-bubble assistant${isNew}">
              <div class="horace-msg-content markdown-body">${formattedContent}</div>
              ${timeStr ? `<div class="horace-msg-time">${timeStr}</div>` : ""}
            </div>
          </div>
        `;
      }
    });

    container.innerHTML = html;
    if (window.lucide) window.lucide.createIcons();
    this.scrollToBottom();
  },

  renderMessageContent(rawContent) {
    const raw = String(rawContent || "").trim();
    if (raw.startsWith("{") && raw.includes('"__pettr_card__"')) {
      try {
        const parsed = JSON.parse(raw);
        if (parsed && parsed.__pettr_card__) {
          return this.renderStructuredCard(parsed);
        }
      } catch (e) {}
    }
    return this.renderMarkdown(raw);
  },

  renderStructuredCard(card) {
    const iconName = this.escapeHtml(card.icon || "sparkles");
    const toneClass = `tone-${this.escapeHtml(card.tone || "info")}`;
    const rowsHtml = (card.rows || []).map((r) => `
      <div class="horace-struct-row">
        <span class="horace-struct-key">${this.escapeHtml(r.label || "")}</span>
        <span class="horace-struct-val">${this.escapeHtml(r.value || "")}</span>
      </div>
    `).join("");

    const items = card.items || [];
    const itemsHtml = items.length ? `
      <div class="horace-struct-items">
        ${items.map((it) => `
          <div class="horace-struct-item">
            <span class="horace-struct-item-label">${this.escapeHtml(it.label || "")}</span>
            <span class="horace-struct-item-tag tone-${this.escapeHtml(it.tone || "info")}">${this.escapeHtml(it.tag || "")}</span>
          </div>
        `).join("")}
      </div>
    ` : "";

    const flavourHtml = card.flavour
      ? `<div class="horace-struct-flavour">${this.escapeHtml(card.flavour)}</div>`
      : "";

    return `
      <div class="horace-struct-card" data-action="${this.escapeHtml(card.action || "")}">
        <div class="horace-struct-head">
          <span class="horace-struct-title">
            <i data-lucide="${iconName}" style="width:14px;height:14px;color:var(--accent-cyan);"></i>
            <span>${this.escapeHtml(card.title || "Snapshot")}</span>
          </span>
          <span class="horace-struct-badge ${toneClass}">${this.escapeHtml(card.badge || "OK")}</span>
        </div>
        <div class="horace-struct-rows">${rowsHtml}</div>
        ${itemsHtml}
        ${flavourHtml}
      </div>
    `;
  },

  _createPendingBubbleElement(isQuickAction = false) {
    const container = document.getElementById("horaceMessages");
    const panel = document.getElementById("horacePanel");
    if (panel) panel.classList.add("has-messages");
    if (!container) return null;

    const row = document.createElement("div");
    row.className = "horace-msg-row assistant";
    const lines = isQuickAction
      ? '<span style="width:62%;"></span><span style="width:90%;"></span><span style="width:74%;"></span><span style="width:50%;"></span>'
      : '<span style="width:84%;"></span><span style="width:68%;"></span><span style="width:46%;"></span>';

    row.innerHTML = `
      <div class="horace-msg-avatar" title="Cassandra / Cazz">
        ${this.renderBotSvg(20)}
      </div>
      <div class="horace-msg-bubble assistant is-veiled">
        <div class="horace-msg-content markdown-body">
          <div class="horace-veil-ghost-lines">${lines}</div>
        </div>
        <div class="horace-msg-time" style="display:none;"></div>
        <div class="horace-glass-veil" aria-hidden="true">
          <div class="horace-glass-veil-sheen"></div>
        </div>
      </div>
    `;
    container.appendChild(row);
    this.scrollToBottom();
    return row;
  },

  _revealBubbleElement(rowEl, finalContent, modelName, timeStr) {
    if (!rowEl) return;
    const bubble = rowEl.querySelector(".horace-msg-bubble.assistant");
    const contentEl = rowEl.querySelector(".horace-msg-content");
    const timeEl = rowEl.querySelector(".horace-msg-time");
    const avatarEl = rowEl.querySelector(".horace-msg-avatar");
    const veil = rowEl.querySelector(".horace-glass-veil");

    if (avatarEl) {
      avatarEl.title = `Cassandra / Cazz (${modelName || "Local"})`;
    }
    if (contentEl) {
      contentEl.innerHTML = this.renderMessageContent(finalContent);
    }
    if (timeEl && timeStr) {
      timeEl.textContent = timeStr;
      timeEl.style.display = "block";
    }
    if (window.lucide) window.lucide.createIcons();

    if (bubble) {
      void bubble.offsetWidth;
      bubble.classList.remove("is-veiled");
      bubble.classList.add("is-revealing");
      if (typeof window.Horace3D !== "undefined" && Horace3D.notifySpeaking) {
        Horace3D.notifySpeaking(1.3);
      }
      window.setTimeout(() => {
        bubble.classList.remove("is-revealing");
        if (veil && veil.parentNode) veil.remove();
      }, 600);
    }
    this.scrollToBottom();
  },

  scrollToBottom() {
    const body = document.getElementById("horaceMessageBody");
    if (body) {
      setTimeout(() => {
        body.scrollTop = body.scrollHeight;
      }, 50);
    }
  },

  escapeHtml(str) {
    if (!str) return "";
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;");
  },

  renderMarkdown(text) {
    if (!text) return "";
    let s = this.escapeHtml(text);

    s = s.replace(/```([a-zA-Z0-9_-]*)\n([\s\S]*?)```/g, (match, lang, code) => {
      return `<pre class="horace-code-block"><div class="code-header"><span>${lang || "code"}</span><button class="code-copy-btn" onclick="HoraceChat.copyCode(this)">Copy</button></div><code>${code.trim()}</code></pre>`;
    });

    s = s.replace(/`([^`]+)`/g, '<code class="horace-inline-code">$1</code>');
    s = s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    s = s.replace(/\*([^*]+)\*/g, "<em>$1</em>");
    s = s.replace(/^### (.*$)/gim, '<h4 class="horace-md-h4">$1</h4>');
    s = s.replace(/^## (.*$)/gim, '<h3 class="horace-md-h3">$1</h3>');
    s = s.replace(/^\s*[-*]\s+(.*$)/gim, '<li class="horace-md-li">$1</li>');
    s = s.replace(/(<li class="horace-md-li">[\s\S]*?<\/li>)/g, '<ul class="horace-md-ul">$1</ul>');
    s = s.replace(/<\/ul>\s*<ul class="horace-md-ul">/g, "");
    s = s.replace(/^\s*(\d+)\.\s+(.*$)/gim, '<li class="horace-md-li-num"><strong>$1.</strong> $2</li>');
    s = s.replace(/(<li class="horace-md-li-num">[\s\S]*?<\/li>)/g, '<ol class="horace-md-ol">$1</ol>');
    s = s.replace(/<\/ol>\s*<ol class="horace-md-ol">/g, "");

    const paras = s.split(/\n{2,}/);
    if (paras.length > 1) {
      s = paras.map(p => {
        p = p.trim();
        if (!p) return "";
        if (p.startsWith("<pre") || p.startsWith("<ul") || p.startsWith("<ol") || p.startsWith("<h")) return p;
        return `<p class="horace-md-p">${p.replace(/\n/g, "<br>")}</p>`;
      }).filter(Boolean).join("");
    } else {
      s = s.replace(/\n/g, "<br>");
    }

    return s;
  },

  copyCode(btn) {
    const code = btn.closest(".horace-code-block").querySelector("code");
    if (!code) return;
    navigator.clipboard.writeText(code.innerText).then(() => {
      const orig = btn.textContent;
      btn.textContent = "Copied!";
      setTimeout(() => { btn.textContent = orig; }, 1500);
    });
  },

  async triggerQuickAction(actionKey) {
    if (this.isSending) return;
    const labels = {
      server: "Server Status",
      network: "Network & Tailscale",
      ram: "RAM & LLM Footprint",
      focus: "Today's Focus",
      week: "Week in Review",
    };
    const userLabel = labels[actionKey] || "Snapshot";
    this.isSending = true;

    const nowIso = new Date().toISOString();
    this.messages.push({ role: "user", content: userLabel, created_at: nowIso });
    this.renderMessages();

    const panel = document.getElementById("horacePanel");
    if (panel) panel.classList.add("thinking", "has-messages");
    this.setMood("thinking");
    const busyMap = { server: "gears", network: "radar", ram: "typing", focus: "book", week: "book" };
    this.pickBusyAnimation(busyMap[actionKey] || null);

    const pendingRow = this._createPendingBubbleElement(true);
    const sendBtn = document.getElementById("horaceSendBtn");
    if (sendBtn) {
      sendBtn.disabled = true;
      sendBtn.classList.add("sending");
    }

    let gotReply = false;
    let finalMsg = null;
    try {
      const res = await fetch("/api/llm/chat/quick-action", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ action: actionKey }),
      });
      if (res.ok) {
        const data = await res.json();
        gotReply = true;
        finalMsg = {
          role: "assistant",
          content: data.reply,
          model: data.model || this.activeModel,
          created_at: data.created_at || new Date().toISOString(),
        };
        if (data.online !== undefined) {
          this.isOnline = data.online;
        }
      } else {
        finalMsg = {
          role: "assistant",
          content: "Couldn't read that snapshot cleanly right now — check server logs.",
          model: "system",
          created_at: new Date().toISOString(),
        };
      }
    } catch (err) {
      finalMsg = {
        role: "assistant",
        content: "Couldn't reach the server node right now — Tailscale might be re-authenticating.",
        model: "offline",
        created_at: new Date().toISOString(),
      };
      this.isOnline = false;
    } finally {
      this.isSending = false;
      this.clearBusyAnimation();
      if (panel) panel.classList.remove("thinking");
      if (sendBtn) {
        sendBtn.disabled = false;
        sendBtn.classList.remove("sending");
      }
      if (finalMsg) {
        this.messages.push(finalMsg);
        this._revealBubbleElement(
          pendingRow,
          finalMsg.content,
          finalMsg.model,
          this.formatTime(finalMsg.created_at)
        );
      }
      this.setMood(gotReply ? "happy" : (this.isOnline ? "idle" : "offline"), gotReply ? 2400 : 0);
      this.updateStatusUI();
    }
  },

  sendPresetPrompt(promptText) {
    const input = document.getElementById("horaceInput");
    if (input) input.value = promptText;
    this.handleSubmit();
  },

  autoResizeInput(textarea) {
    if (!textarea) return;
    textarea.style.height = "auto";
    const newHeight = Math.min(textarea.scrollHeight, 130);
    textarea.style.height = `${newHeight}px`;
    this._ensurePanelFitsFooter();
    if (typeof window.Horace3D !== "undefined" && Horace3D.notifyUserTyping && textarea.value.trim()) {
      Horace3D.notifyUserTyping();
    }
  },

  handleKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      this.handleSubmit(event);
    }
  },

  async handleSubmit(event) {
    if (event && event.preventDefault) event.preventDefault();
    if (this.isSending) return;

    const input = document.getElementById("horaceInput");
    if (!input) return;

    const message = input.value.trim();
    if (!message) return;

    input.value = "";
    input.style.height = "auto";
    this.isSending = true;

    const nowIso = new Date().toISOString();
    this.messages.push({
      role: "user",
      content: message,
      created_at: nowIso
    });
    this.renderMessages();

    const panel = document.getElementById("horacePanel");
    if (panel) {
      panel.classList.add("thinking", "has-messages");
    }
    this.setMood("thinking");
    this.pickBusyAnimation();
    if (typeof window.Horace3D !== "undefined") {
      const lowMsg = message.toLowerCase();
      if (/\b(yawn|sleepy|tired|nap)\b/.test(lowMsg) && Horace3D.triggerYawn) {
        Horace3D.triggerYawn();
      } else if (/\b(stretch|stiff|sore)\b/.test(lowMsg) && Horace3D.triggerStretch) {
        Horace3D.triggerStretch();
      } else if (/\b(groom|wash|clean)\b/.test(lowMsg) && Horace3D.triggerGroom) {
        Horace3D.triggerGroom();
      } else if (/\b(snow|dive|burrow)\b/.test(lowMsg) && Horace3D.triggerSnowPounce) {
        Horace3D.triggerSnowPounce();
      } else if (/\b(treat|snack|berry|cookie|food)\b/.test(lowMsg) && Horace3D.tossTreat) {
        Horace3D.tossTreat();
      } else if (/\b(good girl|cute|adorable|pat|headpat)\b/.test(lowMsg) && Horace3D.reactAffection) {
        Horace3D.reactAffection();
      }
    }

    if (this._busyRotateTimer) clearInterval(this._busyRotateTimer);
    this._busyRotateTimer = setInterval(() => {
      if (document.hidden) return;
      if (this.isSending) this.pickBusyAnimation();
    }, 5200);

    const pendingRow = this._createPendingBubbleElement(false);
    const liveContentEl = pendingRow ? pendingRow.querySelector(".horace-msg-content") : null;

    const sendBtn = document.getElementById("horaceSendBtn");
    if (sendBtn) {
      sendBtn.disabled = true;
      sendBtn.classList.add("sending");
    }

    let gotReply = false;
    let finalMsg = null;
    try {
      const res = await fetch("/api/llm/chat/stream", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: message })
      });

      if (res.ok && res.body && res.body.getReader) {
        const reader = res.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";
        let streamedText = "";
        let doneMeta = null;

        while (true) {
          const { value, done } = await reader.read();
          if (done) break;
          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split("\n");
          buffer = lines.pop() || "";
          for (const line of lines) {
            const trimmed = line.trim();
            if (!trimmed) continue;
            try {
              const ev = JSON.parse(trimmed);
              if (ev.type === "token" && ev.delta) {
                streamedText += ev.delta;
                if (liveContentEl) {
                  liveContentEl.innerHTML = this.renderMarkdown(streamedText);
                }
              } else if (ev.type === "done") {
                doneMeta = ev;
              }
            } catch (e) {}
          }
        }
        if (buffer.trim()) {
          try {
            const ev = JSON.parse(buffer.trim());
            if (ev.type === "done") doneMeta = ev;
            else if (ev.type === "token" && ev.delta) streamedText += ev.delta;
          } catch (e) {}
        }

        const finalText = (doneMeta && doneMeta.reply) ? doneMeta.reply : streamedText.trim();
        gotReply = Boolean(finalText);
        finalMsg = {
          role: "assistant",
          content: finalText || "hmm, didn't catch a clean reply there — want to try asking once more?",
          model: (doneMeta && doneMeta.model) || this.activeModel,
          created_at: (doneMeta && doneMeta.created_at) || new Date().toISOString(),
        };
        if (doneMeta && doneMeta.online !== undefined) {
          this.isOnline = doneMeta.online;
        }
      } else {
        // Fallback to non-streaming /api/llm/chat
        const fallbackRes = await fetch("/api/llm/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message: message })
        });
        if (fallbackRes.ok) {
          const data = await fallbackRes.json();
          gotReply = true;
          finalMsg = {
            role: "assistant",
            content: data.reply,
            model: data.model || this.activeModel,
            created_at: data.created_at || new Date().toISOString(),
          };
          if (data.online !== undefined) {
            this.isOnline = data.online;
          }
        } else {
          finalMsg = {
            role: "assistant",
            content: "Something stumbled on the backend route — check server logs.",
            model: "system",
            created_at: new Date().toISOString(),
          };
        }
      }
    } catch (err) {
      finalMsg = {
        role: "assistant",
        content: "Network hiccup or timeout reaching the server node. Tailscale might be re-authenticating.",
        model: "offline",
        created_at: new Date().toISOString(),
      };
      this.isOnline = false;
    } finally {
      this.isSending = false;
      this.clearBusyAnimation();
      if (panel) panel.classList.remove("thinking");
      if (sendBtn) {
        sendBtn.disabled = false;
        sendBtn.classList.remove("sending");
      }
      if (finalMsg) {
        this.messages.push(finalMsg);
        this._revealBubbleElement(
          pendingRow,
          finalMsg.content,
          finalMsg.model,
          this.formatTime(finalMsg.created_at)
        );
      }
      this.setMood(gotReply ? "happy" : (this.isOnline ? "idle" : "offline"), gotReply ? 2400 : 0);
      this.updateStatusUI();
    }
  },

  togglePlayDrawer(forceState = null) {
    const drawer = document.getElementById("horacePlayDrawer");
    const toggleBtn = document.getElementById("horacePlayDrawerToggle");
    if (!drawer) return;
    const isOpen = drawer.classList.contains("is-open");
    const next = typeof forceState === "boolean" ? forceState : !isOpen;
    drawer.classList.toggle("is-open", next);
    drawer.setAttribute("aria-hidden", next ? "false" : "true");
    if (toggleBtn) {
      toggleBtn.classList.toggle("is-active", next);
      toggleBtn.setAttribute("aria-expanded", next ? "true" : "false");
    }
    this.syncPlayDrawerState();
    if (typeof App !== "undefined" && App.haptic) App.haptic("tick");
  },

  syncPlayDrawerState() {
    if (typeof Horace3D === "undefined") return;
    const objMap = {
      bed: "horaceObjBedBtn",
      splash: "horaceObjSplashBtn",
      lantern: "horaceObjLanternBtn",
      yarn: "horaceObjYarnBtn",
      musicbox: "horaceObjMusicBtn",
      box: "horaceObjBoxBtn",
    };
    const objs = Horace3D._sceneObjects || {};
    Object.entries(objMap).forEach(([key, btnId]) => {
      const btn = document.getElementById(btnId);
      if (btn) btn.classList.toggle("is-active", Boolean(objs[key] && objs[key].active));
    });
    const worn = Horace3D._wardrobe || {};
    document.querySelectorAll("[data-outfit-slot][data-outfit-id]").forEach((btn) => {
      const slot = btn.getAttribute("data-outfit-slot");
      const oid = btn.getAttribute("data-outfit-id");
      btn.classList.toggle("is-active", Boolean(slot && oid && worn[slot] === oid));
    });
  },

  async clearChat() {
    if (!this.messages || this.messages.length === 0) return;
    const clearBtn = document.getElementById("horaceClearBtn");
    if (!this._clearArmed) {
      this._clearArmed = true;
      if (clearBtn) {
        clearBtn.classList.add("is-armed");
        clearBtn.title = "Click again to clear";
      }
      if (this._clearArmTimer) clearTimeout(this._clearArmTimer);
      this._clearArmTimer = setTimeout(() => {
        this._clearArmed = false;
        if (clearBtn) {
          clearBtn.classList.remove("is-armed");
          clearBtn.title = "Clear chat";
        }
      }, 3000);
      return;
    }

    this._clearArmed = false;
    if (this._clearArmTimer) {
      clearTimeout(this._clearArmTimer);
      this._clearArmTimer = null;
    }
    if (clearBtn) {
      clearBtn.classList.remove("is-armed");
      clearBtn.title = "Clear chat";
    }

    try {
      const res = await fetch("/api/llm/chat/history", { method: "DELETE" });
      if (res.ok) {
        this.messages = [];
        this.renderMessages();
        if (typeof App !== "undefined" && App.showToast) App.showToast("Chat history cleared");
      }
    } catch (e) {
      if (typeof App !== "undefined" && App.showToast) App.showToast("Could not clear chat", true);
    }
  }
};

window.HoraceChat = HoraceChat;
window.CazzChat = HoraceChat;
