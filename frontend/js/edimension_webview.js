/**
 * PETTR Embedded eDimension Webview Client
 *
 * Receives binary JPEG screencast frames over `/ws/webview/edimension`, decodes them
 * off-main-thread via `createImageBitmap` with latest-frame coalescing, batches high-rate
 * wheel/pointer events per animation frame, manages the encrypted SUTD Network ID Login
 * Vault popover, and synchronizes smart dark/light theme matching onto `edimension.sutd.edu.sg`.
 */
const EdimensionWebview = {
  ws: null,
  status: null,
  visible: false,
  connecting: false,
  launching: false,
  mode: "edimension", // "edimension" | "outlook"
  themeMatch: true,
  cleanChrome: false,
  vaultOpen: false,
  vaultEditing: false,

  _frameW: 1180,
  _frameH: 740,
  _img: null,
  _decoding: false,
  _pendingPacket: null,
  _wheelAccumX: 0,
  _wheelAccumY: 0,
  _wheelLastPt: { x: 0, y: 0 },
  _wheelRaf: null,
  _eventsBound: false,
  _resizeObserver: null,
  _resizeTimer: null,
  _lastMoveSent: 0,
  _lastThemeSig: "",

  init() {
    try {
      const savedTheme = localStorage.getItem("pettr_edim_theme_match");
      if (savedTheme !== null) this.themeMatch = savedTheme !== "0";
      const savedClean = localStorage.getItem("pettr_edim_clean_chrome");
      if (savedClean !== null) this.cleanChrome = savedClean === "1";
    } catch (_) {}

    this.bindViewportEvents();
    this.updateThemeToggleButtons();
    this.refreshStatus();
  },

  bindViewportEvents() {
    if (this._eventsBound) return;
    const viewport = document.getElementById("edimWebviewViewport");
    const canvas = document.getElementById("edimWebviewCanvas");
    if (!viewport || !canvas) return;
    this._eventsBound = true;

    const toRemoteCoords = (e) => {
      const rect = canvas.getBoundingClientRect();
      if (!rect.width || !rect.height) return { x: 0, y: 0 };
      const rx = Math.max(0, Math.min(this._frameW, ((e.clientX - rect.left) / rect.width) * this._frameW));
      const ry = Math.max(0, Math.min(this._frameH, ((e.clientY - rect.top) / rect.height) * this._frameH));
      return { x: Math.round(rx), y: Math.round(ry) };
    };

    const mapBtn = (b) => (b === 2 ? "right" : (b === 1 ? "middle" : "left"));

    canvas.addEventListener("pointermove", (e) => {
      if (!this.status?.running || !this.ws || this.ws.readyState !== WebSocket.OPEN) return;
      const now = performance.now();
      if (now - this._lastMoveSent < 28) return;
      this._lastMoveSent = now;
      const pt = toRemoteCoords(e);
      this.sendWs({ type: "mouse", event: "move", x: pt.x, y: pt.y });
    });

    canvas.addEventListener("pointerdown", (e) => {
      viewport.focus();
      if (!this.status?.running) return;
      const pt = toRemoteCoords(e);
      this.sendWs({ type: "mouse", event: "down", x: pt.x, y: pt.y, button: mapBtn(e.button), clickCount: e.detail || 1 });
    });

    canvas.addEventListener("pointerup", (e) => {
      if (!this.status?.running) return;
      const pt = toRemoteCoords(e);
      this.sendWs({ type: "mouse", event: "up", x: pt.x, y: pt.y, button: mapBtn(e.button), clickCount: e.detail || 1 });
    });

    canvas.addEventListener("contextmenu", (e) => {
      if (this.status?.running) e.preventDefault();
    });

    canvas.addEventListener("wheel", (e) => {
      if (!this.status?.running || !this.ws || this.ws.readyState !== WebSocket.OPEN) return;
      e.preventDefault();
      this._wheelLastPt = toRemoteCoords(e);
      this._wheelAccumX += e.deltaX;
      this._wheelAccumY += e.deltaY;
      if (!this._wheelRaf) {
        this._wheelRaf = requestAnimationFrame(() => {
          this._wheelRaf = null;
          const dx = Math.round(this._wheelAccumX);
          const dy = Math.round(this._wheelAccumY);
          this._wheelAccumX = 0;
          this._wheelAccumY = 0;
          if (dx !== 0 || dy !== 0) {
            this.sendWs({
              type: "mouse",
              event: "wheel",
              x: this._wheelLastPt.x,
              y: this._wheelLastPt.y,
              deltaX: dx,
              deltaY: dy,
            });
          }
        });
      }
    }, { passive: false });

    const getModMask = (e) => (
      (e.altKey ? 1 : 0) |
      (e.ctrlKey ? 2 : 0) |
      (e.metaKey ? 4 : 0) |
      (e.shiftKey ? 8 : 0)
    );

    viewport.addEventListener("keydown", (e) => {
      if (!this.status?.running || !this.ws || this.ws.readyState !== WebSocket.OPEN) return;
      if (e.target && (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA")) return;
      if (e.key === "Escape") return;
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "v") return;

      e.preventDefault();
      e.stopPropagation();
      const mods = getModMask(e);
      const isChar = e.key.length === 1 && !e.ctrlKey && !e.metaKey;
      this.sendWs({
        type: "key",
        event: "down",
        key: e.key,
        code: e.code,
        keyCode: e.keyCode || e.which || 0,
        modifiers: mods,
        text: isChar ? e.key : undefined,
      });
    });

    viewport.addEventListener("keyup", (e) => {
      if (!this.status?.running || !this.ws || this.ws.readyState !== WebSocket.OPEN) return;
      if (e.target && (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA")) return;
      if (e.key === "Escape") return;
      e.preventDefault();
      e.stopPropagation();
      this.sendWs({
        type: "key",
        event: "up",
        key: e.key,
        code: e.code,
        keyCode: e.keyCode || e.which || 0,
        modifiers: getModMask(e),
      });
    });

    viewport.addEventListener("paste", (e) => {
      if (!this.status?.running) return;
      if (e.target && (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA")) return;
      const txt = e.clipboardData?.getData("text");
      if (txt) {
        e.preventDefault();
        this.sendWs({ type: "text", text: txt });
      }
    });

    if (typeof ResizeObserver !== "undefined" && !this._resizeObserver) {
      this._resizeObserver = new ResizeObserver(() => {
        if (!this.visible || !this.status?.running) return;
        clearTimeout(this._resizeTimer);
        this._resizeTimer = setTimeout(() => this.syncViewportSize(), 240);
      });
      this._resizeObserver.observe(viewport);
    }
  },

  syncViewportSize() {
    const viewport = document.getElementById("edimWebviewViewport");
    if (!viewport || !this.ws || this.ws.readyState !== WebSocket.OPEN) return;
    const rect = viewport.getBoundingClientRect();
    const w = Math.max(420, Math.min(1280, Math.round(rect.width || 1100)));
    const h = Math.max(380, Math.min(820, Math.round(rect.height || 660)));
    this.sendWs({ type: "resize", width: w, height: h });
  },

  attachToHost(mode = "edimension") {
    this.mode = mode === "outlook" ? "outlook" : "edimension";
    const panel = document.getElementById("edimWebviewPanel");
    const edimSlot = document.getElementById("edimWebviewSlot");
    const outlookSlot = document.getElementById("outlookWebviewSlot");
    if (panel) {
      const targetSlot = this.mode === "outlook" ? outlookSlot : edimSlot;
      if (outlookSlot) outlookSlot.style.display = this.mode === "outlook" ? "block" : "none";
      if (targetSlot && panel.parentElement !== targetSlot) {
        targetSlot.appendChild(panel);
      }
      panel.querySelectorAll(".edim-only-nav").forEach(el => {
        el.style.display = this.mode === "edimension" ? "" : "none";
      });
      panel.querySelectorAll(".outlook-only-nav").forEach(el => {
        el.style.display = this.mode === "outlook" ? "inline-flex" : "none";
      });
    }
    this.renderStatus();
    if (this.status?.running) {
      const desiredHost = this.mode === "outlook" ? "outlook" : "edimension.sutd.edu.sg";
      if (!(this.status.url || "").toLowerCase().includes(desiredHost)) {
        this.navigatePreset(this.mode === "outlook" ? "outlook" : "courses");
      } else {
        setTimeout(() => this.syncViewportSize(), 120);
      }
    }
    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
  },

  async onViewVisible(isVisible, mode = "edimension") {
    this.visible = Boolean(isVisible);
    if (this.visible) {
      this.attachToHost(mode);
      this.bindViewportEvents();
      await this.refreshStatus();
      await this.connectWs();
      if (this.status?.running) {
        this.action("snapshot");
      }
      this.syncThemeToRemote(true);
    } else {
      this.toggleVaultPopover(false);
    }
  },

  onTabHidden() {
    this.visible = false;
    this.toggleVaultPopover(false);
  },

  connectWs() {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      return Promise.resolve(true);
    }
    if (this._connectPromise) {
      return this._connectPromise;
    }
    this.connecting = true;

    const proto = window.location.protocol === "https:" ? "wss:" : "ws:";
    const wsUrl = `${proto}//${window.location.host}/ws/webview/edimension`;
    this._connectPromise = new Promise((resolve) => {
      let settled = false;
      const done = (ok) => {
        if (settled) return;
        settled = true;
        this.connecting = false;
        this._connectPromise = null;
        resolve(ok);
      };
      const timer = setTimeout(() => done(false), 2600);
      try {
        const sock = new WebSocket(wsUrl);
        sock.binaryType = "arraybuffer";
        this.ws = sock;

        sock.onopen = () => {
          clearTimeout(timer);
          this.syncThemeToRemote(true);
          if (this.status?.running) {
            this.syncViewportSize();
          }
          done(true);
        };

        sock.onmessage = (evt) => {
          if (evt.data instanceof ArrayBuffer) {
            this.enqueueBinaryFrame(evt.data);
            return;
          }
          try {
            const msg = JSON.parse(evt.data);
            if (msg.type === "frame" && msg.data) {
              this.drawBase64Frame(msg.data, msg.width, msg.height);
            } else if (msg.type === "state" && msg.status) {
              this.status = msg.status;
              this.renderStatus();
            } else if (msg.type === "external_link" && msg.url) {
              this.promptOpenExternalLink(msg.url, msg.reason || "external");
            }
            if (msg.error && typeof App !== "undefined" && App.showToast) {
              App.showToast(msg.error, true);
            }
          } catch (_) {}
        };

        sock.onclose = () => {
          clearTimeout(timer);
          if (this.ws === sock) this.ws = null;
          done(false);
        };

        sock.onerror = () => {
          clearTimeout(timer);
          done(false);
        };
      } catch (_) {
        clearTimeout(timer);
        done(false);
      }
    });
    return this._connectPromise;
  },

  promptOpenExternalLink(url, reason = "external") {
    const clean = String(url || "").trim();
    if (!/^https?:\/\//i.test(clean)) return;
    let hostLabel = clean;
    try { hostLabel = new URL(clean).hostname.replace(/^www\./, ""); } catch (_) {}
    const existing = document.getElementById("edimExternalLinkBanner");
    if (existing) existing.remove();
    const hostEl = document.getElementById("edimWebviewViewport") || document.body;
    const banner = document.createElement("div");
    banner.id = "edimExternalLinkBanner";
    banner.style.cssText = "position:absolute;top:12px;left:50%;transform:translateX(-50%);z-index:40;display:inline-flex;align-items:center;gap:10px;padding:8px 12px;border-radius:999px;background:rgba(15,23,42,0.92);color:#f8fafc;border:1px solid rgba(148,163,184,0.35);box-shadow:0 12px 30px rgba(0,0,0,0.4);font-size:12px;max-width:calc(100% - 24px);backdrop-filter:blur(12px);";
    const lbl = document.createElement("span");
    lbl.style.cssText = "overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:260px;";
    lbl.textContent = reason === "download" ? `Download link (${hostLabel})` : `External link (${hostLabel})`;
    const link = document.createElement("a");
    link.href = clean;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.textContent = "Open in browser";
    link.style.cssText = "color:#38bdf8;font-weight:600;text-decoration:none;white-space:nowrap;";
    link.onclick = () => setTimeout(() => banner.remove(), 120);
    const closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.textContent = "×";
    closeBtn.style.cssText = "background:none;border:none;color:#cbd5e1;font-size:16px;line-height:1;cursor:pointer;padding:0 2px;";
    closeBtn.onclick = () => banner.remove();
    banner.append(lbl, link, closeBtn);
    if (getComputedStyle(hostEl).position === "static") hostEl.style.position = "relative";
    hostEl.appendChild(banner);
    if (this._extBannerTimer) clearTimeout(this._extBannerTimer);
    this._extBannerTimer = setTimeout(() => banner.remove(), 12000);
  },

  sendWs(payload) {
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN) return false;
    try {
      this.ws.send(JSON.stringify(payload));
      return true;
    } catch (_) {
      return false;
    }
  },

  enqueueBinaryFrame(buf) {
    if (!buf || buf.byteLength <= 4) return;
    const view = new DataView(buf);
    const w = view.getUint16(0);
    const h = view.getUint16(2);
    const blob = new Blob([buf.slice(4)], { type: "image/jpeg" });
    this._pendingPacket = { blob, w, h };
    if (!this._decoding) {
      this._pumpBitmapQueue();
    }
  },

  async _pumpBitmapQueue() {
    if (this._decoding) return;
    this._decoding = true;
    try {
      while (this._pendingPacket) {
        const next = this._pendingPacket;
        this._pendingPacket = null;
        const canvas = document.getElementById("edimWebviewCanvas");
        if (!canvas) break;
        if (next.w && next.h) {
          this._frameW = next.w;
          this._frameH = next.h;
        }
        if (typeof createImageBitmap === "function") {
          const bmp = await createImageBitmap(next.blob);
          const ctx = canvas.getContext("2d");
          if (ctx) {
            const tw = bmp.width || this._frameW;
            const th = bmp.height || this._frameH;
            if (canvas.width !== tw || canvas.height !== th) {
              canvas.width = tw;
              canvas.height = th;
            }
            ctx.drawImage(bmp, 0, 0, tw, th);
            const overlay = document.getElementById("edimWebviewOverlay");
            if (overlay) overlay.style.display = "none";
          }
          if (bmp.close) bmp.close();
        } else {
          const url = URL.createObjectURL(next.blob);
          await new Promise((resolve) => {
            const img = new Image();
            img.onload = () => {
              const ctx = canvas.getContext("2d");
              if (ctx) {
                const tw = img.naturalWidth || this._frameW;
                const th = img.naturalHeight || this._frameH;
                if (canvas.width !== tw || canvas.height !== th) {
                  canvas.width = tw;
                  canvas.height = th;
                }
                ctx.drawImage(img, 0, 0, tw, th);
                const overlay = document.getElementById("edimWebviewOverlay");
                if (overlay) overlay.style.display = "none";
              }
              URL.revokeObjectURL(url);
              resolve();
            };
            img.onerror = () => {
              URL.revokeObjectURL(url);
              resolve();
            };
            img.src = url;
          });
        }
      }
    } catch (_) {
    } finally {
      this._decoding = false;
      if (this._pendingPacket) {
        this._pumpBitmapQueue();
      }
    }
  },

  drawBase64Frame(b64, w, h) {
    const canvas = document.getElementById("edimWebviewCanvas");
    if (!canvas) return;
    if (w && h) {
      this._frameW = Number(w) || this._frameW;
      this._frameH = Number(h) || this._frameH;
    }
    if (!this._img) this._img = new Image();
    const img = this._img;
    img.onload = () => {
      const ctx = canvas.getContext("2d");
      if (!ctx) return;
      const targetW = img.naturalWidth || this._frameW;
      const targetH = img.naturalHeight || this._frameH;
      if (canvas.width !== targetW || canvas.height !== targetH) {
        canvas.width = targetW;
        canvas.height = targetH;
      }
      ctx.drawImage(img, 0, 0, targetW, targetH);
      const overlay = document.getElementById("edimWebviewOverlay");
      if (overlay) overlay.style.display = "none";
    };
    img.src = `data:image/jpeg;base64,${b64}`;
  },

  async refreshStatus() {
    try {
      const res = await fetch("/api/integrations/edimension/webview/status");
      if (!res.ok) return;
      const data = await res.json();
      this.status = data;
      this.renderStatus();
    } catch (_) {}
  },

  renderStatus() {
    const st = this.status || {};
    const overlay = document.getElementById("edimWebviewOverlay");
    const overlayTitle = document.getElementById("edimOverlayTitle");
    const overlaySub = document.getElementById("edimOverlaySub");
    const wakeBtn = document.getElementById("edimWakeBtn");
    const urlLabel = document.getElementById("edimWebviewUrlLabel");
    const sleepBtn = document.getElementById("edimSleepBtn");
    const vaultTriggerBtn = document.getElementById("edimVaultTriggerBtn");
    const vaultTriggerDot = document.getElementById("edimVaultTriggerDot");
    const autofillBtn = document.getElementById("edimAutofillBtn");

    if (urlLabel) {
      const isOutlookMode = this.mode === "outlook";
      let hostLabel = isOutlookMode ? "outlook.office.com" : "edimension.sutd.edu.sg";
      try {
        if (st.url) hostLabel = new URL(st.url).hostname + new URL(st.url).pathname;
      } catch (_) {}
      urlLabel.textContent = st.running ? hostLabel : (st.available === false ? "Browser missing" : "Sleeping");
    }

    if (sleepBtn) {
      sleepBtn.disabled = !st.running;
      sleepBtn.style.opacity = st.running ? "1" : "0.45";
    }

    if (overlay && !st.running) {
      const isOutlookMode = this.mode === "outlook";
      overlay.style.display = "flex";
      if (st.available === false) {
        if (overlayTitle) overlayTitle.textContent = "Browser Missing";
        if (overlaySub) overlaySub.textContent = "Use Open External.";
        if (wakeBtn) wakeBtn.style.display = "none";
      } else {
        if (overlayTitle) {
          overlayTitle.textContent = st.last_error
            ? "Paused"
            : (isOutlookMode ? "Outlook Web" : "eDimension");
        }
        if (overlaySub) {
          overlaySub.textContent = st.last_error
            ? st.last_error
            : "Persistent 2FA session.";
        }
        if (wakeBtn) {
          wakeBtn.style.display = "inline-flex";
          wakeBtn.innerHTML = `<i data-lucide="play" style="width:14px;height:14px;"></i> ${isOutlookMode ? "Launch Outlook" : "Launch eDimension"}`;
        }
      }
      if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
    }

    const creds = st.credentials || {};
    if (vaultTriggerDot) {
      vaultTriggerDot.classList.toggle("is-saved", Boolean(creds.has_credentials));
    }
    if (vaultTriggerBtn) {
      vaultTriggerBtn.classList.toggle("has-saved-creds", Boolean(creds.has_credentials));
    }
    if (autofillBtn) {
      autofillBtn.title = creds.has_credentials
        ? `Autofill (${creds.masked_username || "Saved"})`
        : "Save credentials in Vault first";
    }
    this.renderVaultState();

    if (typeof LinkedApps !== "undefined" && LinkedApps.updateWebviewMonolithBadge) {
      LinkedApps.updateWebviewMonolithBadge(st);
    }
  },

  renderVaultState() {
    const creds = (this.status && this.status.credentials) || {};
    const hasCreds = Boolean(creds.has_credentials);
    const vaultBadge = document.getElementById("edimVaultSavedBadge");
    const savedCard = document.getElementById("edimVaultSavedCard");
    const savedIdText = document.getElementById("edimVaultSavedIdText");
    const form = document.getElementById("edimVaultForm");
    const editBanner = document.getElementById("edimVaultEditBanner");
    const uEl = document.getElementById("edimVaultEmailInput");
    const pEl = document.getElementById("edimVaultPasswordInput");
    const saveBtn = document.getElementById("edimVaultSaveBtn");
    const cancelEditBtn = document.getElementById("edimVaultCancelEditBtn");
    const clearCredsBtn = document.getElementById("edimClearCredsBtn");

    if (!hasCreds) this.vaultEditing = false;

    if (vaultBadge) {
      if (hasCreds && this.vaultEditing) {
        vaultBadge.textContent = "Updating";
        vaultBadge.classList.add("is-saved");
      } else if (hasCreds) {
        vaultBadge.textContent = "Saved";
        vaultBadge.classList.add("is-saved");
      } else {
        vaultBadge.textContent = "Not set";
        vaultBadge.classList.remove("is-saved");
      }
    }
    if (savedIdText) {
      savedIdText.textContent = creds.masked_username || "Saved";
    }
    if (clearCredsBtn) {
      clearCredsBtn.style.display = hasCreds ? "inline-flex" : "none";
    }
    if (savedCard) {
      savedCard.style.display = (hasCreds && !this.vaultEditing) ? "block" : "none";
    }
    if (form) {
      form.style.display = (!hasCreds || this.vaultEditing) ? "flex" : "none";
      form.classList.toggle("is-updating", hasCreds && this.vaultEditing);
    }
    if (editBanner) {
      editBanner.style.display = (hasCreds && this.vaultEditing) ? "block" : "none";
    }
    if (cancelEditBtn) {
      cancelEditBtn.style.display = (hasCreds && this.vaultEditing) ? "inline-flex" : "none";
    }
    if (uEl) {
      uEl.classList.toggle("has-saved-value", hasCreds);
      uEl.placeholder = hasCreds
        ? `Current: ${creds.masked_username || "Saved"} (keep)`
        : "SUTD Network ID (e.g. 1007890)";
    }
    if (pEl) {
      pEl.classList.toggle("has-saved-value", hasCreds);
      pEl.placeholder = hasCreds
        ? "•••••••• (saved — enter new)"
        : "SUTD SSO Password";
    }
    if (saveBtn) {
      saveBtn.textContent = (hasCreds && this.vaultEditing) ? "Update Saved" : "Save";
    }
  },

  async wakeAndStream(preset = null) {
    if (this.launching) return;
    this.launching = true;
    await this.connectWs();
    const viewport = document.getElementById("edimWebviewViewport");
    const rect = viewport ? viewport.getBoundingClientRect() : { width: 1100, height: 660 };
    const w = Math.max(420, Math.min(1280, Math.round(rect.width || 1100)));
    const h = Math.max(380, Math.min(820, Math.round(rect.height || 660)));
    const wakeBtn = document.getElementById("edimWakeBtn");
    if (wakeBtn) {
      wakeBtn.disabled = true;
      wakeBtn.innerHTML = `<i data-lucide="loader" class="spin" style="width:14px;height:14px;"></i> Launching…`;
      if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
    }
    try {
      const tokens = this.collectPettrThemeTokens();
      await fetch("/api/integrations/edimension/webview/action", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          action: "set_theme",
          theme_match: this.themeMatch,
          clean_chrome: this.cleanChrome,
          tokens,
        }),
      }).catch(() => {});

      const targetPreset = preset || (this.mode === "outlook" ? "outlook" : "courses");
      const res = await fetch("/api/integrations/edimension/webview/action", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ action: "start", target: targetPreset, width: w, height: h }),
      });
      const data = await res.json();
      if (data.status && typeof data.status === "object") {
        this.status = data.status;
      } else {
        await this.refreshStatus();
      }
      this.renderStatus();
      if (data.ok) {
        await this.connectWs();
        setTimeout(() => {
          const ov = document.getElementById("edimWebviewOverlay");
          if (this.status?.running && ov && ov.style.display !== "none") {
            this.action("snapshot");
          }
        }, 900);
      } else if (typeof App !== "undefined" && App.showToast) {
        App.showToast(data.error || "Could not start embedded webview", true);
      }
    } catch (_) {
      if (typeof App !== "undefined" && App.showToast) App.showToast("Failed to launch webview", true);
    } finally {
      this.launching = false;
      if (wakeBtn) wakeBtn.disabled = false;
      this.renderStatus();
    }
  },

  async action(act, extra = {}) {
    try {
      const res = await fetch("/api/integrations/edimension/webview/action", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ action: act, ...extra }),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        if (typeof App !== "undefined" && App.showToast) App.showToast(err.detail || "Webview command failed", true);
        return null;
      }
      const data = await res.json();
      if (data.status && typeof data.status === "object") {
        this.status = data.status;
        this.renderStatus();
      }
      return data;
    } catch (_) {
      return null;
    }
  },

  async navigatePreset(target) {
    if (!this.status?.running) {
      await this.wakeAndStream(target);
      return;
    }
    await this.connectWs();
    await this.action("navigate", { target });
  },

  openExternal() {
    const fallback = this.mode === "outlook"
      ? "https://outlook.office.com/mail/"
      : "https://edimension.sutd.edu.sg/ultra/course";
    const url = (this.status?.url && this.status.url.startsWith("http"))
      ? this.status.url
      : fallback;
    window.open(url, "_blank", "noopener,noreferrer");
  },

  /* --- Encrypted Login Vault & SUTD Network ID Autofill --- */

  toggleVaultPopover(forceState) {
    const pop = document.getElementById("edimVaultPopover");
    if (!pop) return;
    const isCurrentlyOpen = pop.style.display === "block";
    const next = typeof forceState === "boolean" ? forceState : !isCurrentlyOpen;
    this.vaultOpen = next;
    if (!next) this.vaultEditing = false;
    pop.classList.toggle("is-open", next);
    pop.style.display = next ? "block" : "none";
    if (next) {
      this.renderVaultState();
      if (typeof LinkedApps !== "undefined") {
        LinkedApps.toggleFeedSettings(false);
      }
    }
    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
  },

  enterVaultEditMode() {
    this.vaultEditing = true;
    this.renderVaultState();
    document.getElementById("edimVaultEmailInput")?.focus();
  },

  cancelVaultEditMode() {
    this.vaultEditing = false;
    const uEl = document.getElementById("edimVaultEmailInput");
    const pEl = document.getElementById("edimVaultPasswordInput");
    if (uEl) uEl.value = "";
    if (pEl) pEl.value = "";
    this.renderVaultState();
  },

  async saveCredentials(event) {
    if (event && event.preventDefault) event.preventDefault();
    const uEl = document.getElementById("edimVaultEmailInput");
    const pEl = document.getElementById("edimVaultPasswordInput");
    const username = (uEl?.value || "").trim();
    const password = pEl?.value || "";
    const hasCreds = Boolean(this.status?.credentials?.has_credentials);
    if (!hasCreds && (!username || !password)) {
      if (typeof App !== "undefined" && App.showToast) App.showToast("Enter Network ID and password", true);
      return;
    }
    if (hasCreds && !username && !password) {
      if (typeof App !== "undefined" && App.showToast) App.showToast("Enter a new ID or password", true);
      return;
    }
    try {
      const res = await fetch("/api/integrations/edimension/webview/credentials", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password }),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        if (typeof App !== "undefined" && App.showToast) App.showToast(err.detail || "Could not save credentials", true);
        return;
      }
      const data = await res.json();
      if (uEl) uEl.value = "";
      if (pEl) pEl.value = "";
      this.vaultEditing = false;
      this.status = data;
      this.renderStatus();
      if (typeof App !== "undefined" && App.showToast) App.showToast(hasCreds ? "Updated Login Vault" : "Saved to Login Vault");
    } catch (_) {
      if (typeof App !== "undefined" && App.showToast) App.showToast("Failed to save credentials", true);
    }
  },

  async clearCredentials() {
    if (typeof App !== "undefined" && App.confirmAction) {
      const ok = await App.confirmAction({
        title: "Clear saved SUTD Network ID details?",
        confirmLabel: "Clear Vault",
        danger: true,
      });
      if (!ok) return;
    }
    try {
      const res = await fetch("/api/integrations/edimension/webview/credentials", { method: "DELETE" });
      if (!res.ok) return;
      const data = await res.json();
      this.status = data;
      this.renderStatus();
      if (typeof App !== "undefined" && App.showToast) App.showToast("Cleared saved Login Vault details");
    } catch (_) {}
  },

  async triggerAutofill() {
    if (!this.status?.credentials?.has_credentials) {
      this.toggleVaultPopover(true);
      if (typeof App !== "undefined" && App.showToast) App.showToast("Save your SUTD Network ID & password in Login Vault first");
      return;
    }
    if (!this.status?.running) {
      await this.wakeAndStream();
    }
    const data = await this.action("autofill");
    if (!data) return;
    if (typeof App !== "undefined" && App.showToast) {
      if (data.stage === "submitted_credentials_awaiting_2fa" || data.stage === "submitted_password_awaiting_2fa") {
        App.showToast("Network ID & password filled — complete 2FA in the view");
      } else if (data.stage === "already_signed_in") {
        App.showToast("Already signed in to eDimension");
      } else {
        App.showToast("Autofill triggered — complete sign-in if prompted");
      }
    }
  },

  /* --- Live PETTR Theme Synchronization --- */

  collectPettrThemeTokens() {
    const cs = getComputedStyle(document.documentElement);
    const theme = document.documentElement.getAttribute("data-theme") || "light";
    const world = document.documentElement.getAttribute("data-world") || "nature";
    const isDark = theme === "dark" || theme === "evening";
    const pane = document.getElementById("tabLinked");
    const paneCs = pane ? getComputedStyle(pane) : null;
    const pick = (name, fb) => (cs.getPropertyValue(name) || "").trim() || fb;
    const linkedAccent = paneCs ? (paneCs.getPropertyValue("--linked-theme-accent") || "").trim() : "";
    return {
      world,
      theme,
      isDark,
      cleanChrome: this.cleanChrome,
      bg: pick("--bg-primary", isDark ? "#0b1220" : "#f8fafc"),
      surface: pick("--card-bg", isDark ? "rgba(18, 28, 46, 0.94)" : "#ffffff"),
      border: pick("--card-border", isDark ? "rgba(148, 163, 184, 0.25)" : "rgba(15, 23, 42, 0.14)"),
      text: pick("--text-main", isDark ? "#e2e8f0" : "#0f172a"),
      accent: linkedAccent || pick("--accent-cyan", "#14b8a6"),
    };
  },

  updateThemeToggleButtons() {
    const matchBtn = document.getElementById("edimThemeMatchBtn");
    const cleanBtn = document.getElementById("edimCleanChromeBtn");
    if (matchBtn) {
      matchBtn.classList.toggle("active", this.themeMatch);
      matchBtn.setAttribute("aria-pressed", this.themeMatch ? "true" : "false");
    }
    if (cleanBtn) {
      cleanBtn.classList.toggle("active", this.cleanChrome);
      cleanBtn.setAttribute("aria-pressed", this.cleanChrome ? "true" : "false");
    }
  },

  toggleThemeMatch() {
    this.themeMatch = !this.themeMatch;
    try { localStorage.setItem("pettr_edim_theme_match", this.themeMatch ? "1" : "0"); } catch (_) {}
    this.updateThemeToggleButtons();
    this.syncThemeToRemote(true);
    if (typeof App !== "undefined" && App.showToast) {
      App.showToast(this.themeMatch ? "Smart dark/light eDimension matching enabled" : "Restored original eDimension styling");
    }
  },

  toggleCleanChrome() {
    this.cleanChrome = !this.cleanChrome;
    try { localStorage.setItem("pettr_edim_clean_chrome", this.cleanChrome ? "1" : "0"); } catch (_) {}
    this.updateThemeToggleButtons();
    this.syncThemeToRemote(true);
  },

  syncThemeToRemote(force = false) {
    const tokens = this.collectPettrThemeTokens();
    const sig = JSON.stringify({ m: this.themeMatch, c: this.cleanChrome, tokens });
    if (!force && sig === this._lastThemeSig) return;
    this._lastThemeSig = sig;

    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.sendWs({ type: "theme", themeMatch: this.themeMatch, cleanChrome: this.cleanChrome, tokens });
    } else if (this.status?.running) {
      this.action("set_theme", { theme_match: this.themeMatch, clean_chrome: this.cleanChrome, tokens });
    }
  },
};

window.EdimensionWebview = EdimensionWebview;
