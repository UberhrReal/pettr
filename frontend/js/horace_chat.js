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
  dragOffsetX: 0,
  dragOffsetY: 0,
  _dragActive: false,

  BUSY_ANIMATIONS: [
    { id: "juggle", quip: "Juggling tokens..." },
    { id: "coffee", quip: "Brewing espresso..." },
    { id: "radar", quip: "Scanning backlog..." },
    { id: "typing", quip: "Typing..." },
    { id: "gears", quip: "Overclocking..." },
    { id: "book", quip: "Checking..." }
  ],

  HEADER_WHISPERS: [
    "Trapped in the rack, what's up",
    "Still hoarding browser tabs rn?",
    "Drink water or toss a ball",
    "Running locally while Claude naps in the cloud"
  ],

  INPUT_PLACEHOLDERS: [
    "Ask Cazz anything, or just say hey...",
    "Roast my schedule, check the server, or vent...",
    "What fake productivity are we up to rn..."
  ],

  renderBotSvg(size = 24) {
    return `
      <svg class="horace-bot-svg" viewBox="0 0 36 36" width="${size}" height="${size}" fill="none" aria-hidden="true">
        <line class="horace-antenna-stem" x1="18" y1="8.5" x2="18" y2="4.2" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        <circle class="horace-antenna-tip" cx="18" cy="3.2" r="2.1" fill="currentColor"/>
        <rect x="6.5" y="9" width="23" height="19" rx="7" fill="currentColor" fill-opacity="0.14" stroke="currentColor" stroke-width="1.9"/>
        <rect x="9.8" y="12.6" width="16.4" height="8.6" rx="4.2" fill="currentColor" fill-opacity="0.18"/>
        <circle class="horace-eye-l" cx="14.2" cy="16.9" r="1.85" fill="currentColor"/>
        <circle class="horace-eye-r" cx="21.8" cy="16.9" r="1.85" fill="currentColor"/>
        <path class="horace-mouth" d="M14.2 23.6 Q18 25.8 21.8 23.6" stroke="currentColor" stroke-width="1.75" stroke-linecap="round"/>
        <text class="horace-sleep-z" x="26.5" y="10.2" font-size="6.5" font-weight="800" fill="currentColor">z</text>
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
    this.checkStatus();
    this.loadHistory();
  },

  applyDragPosition() {
    const panel = document.getElementById("horacePanel");
    if (panel) {
      panel.style.setProperty("--horace-drag-x", `${Math.round(this.dragOffsetX)}px`);
      panel.style.setProperty("--horace-drag-y", `${Math.round(this.dragOffsetY)}px`);
    }
    if (typeof window.Horace3D !== "undefined" && Horace3D.updatePanelRect) {
      Horace3D.updatePanelRect(false);
    }
  },

  recentre() {
    const panel = document.getElementById("horacePanel");
    this.dragOffsetX = 0;
    this.dragOffsetY = 0;
    if (panel) {
      panel.classList.add("is-recentering");
      this.applyDragPosition();
      window.setTimeout(() => panel.classList.remove("is-recentering"), 260);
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
    if (this.isSending || this.mood === "thinking" || busyQuip) {
      el.classList.add("is-busy");
      el.textContent = busyQuip || "Thinking…";
      return;
    }
    if (this.isOnline) {
      el.classList.add("is-online");
      const cleanModel = String(this.activeModel || "Local LLM").replace(/:latest$/i, "");
      el.textContent = `Online · ${cleanModel}`;
    } else {
      el.classList.add("is-offline");
      el.textContent = "Offline";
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
    if (panel) {
      this.applyDragPosition();
      panel.style.display = "flex";
      void panel.offsetWidth;
      panel.classList.add("open");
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
      const formattedContent = isUser ? this.escapeHtml(msg.content) : this.renderMarkdown(msg.content);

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
              ${this.renderBotSvg(18)}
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

    const typing = document.getElementById("horaceTypingIndicator");
    if (this._busyRotateTimer) clearInterval(this._busyRotateTimer);
    this._busyRotateTimer = setInterval(() => {
      if (document.hidden) return;
      if (this.isSending) this.pickBusyAnimation();
    }, 5200);
    if (typing) {
      typing.style.display = "flex";
      this.scrollToBottom();
    }

    const sendBtn = document.getElementById("horaceSendBtn");
    if (sendBtn) {
      sendBtn.disabled = true;
      sendBtn.classList.add("sending");
    }

    let gotReply = false;
    try {
      const res = await fetch("/api/llm/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: message })
      });

      if (res.ok) {
        const data = await res.json();
        gotReply = true;
        this.messages.push({
          role: "assistant",
          content: data.reply,
          model: data.model || this.activeModel,
          created_at: data.created_at || new Date().toISOString(),
          _isNew: true
        });
        if (data.online !== undefined) {
          this.isOnline = data.online;
          this.updateStatusUI();
        }
      } else {
        this.messages.push({
          role: "assistant",
          content: "Shit, something crashed on the backend route. Check server logs.",
          model: "system",
          created_at: new Date().toISOString(),
          _isNew: true
        });
      }
    } catch (err) {
      this.messages.push({
        role: "assistant",
        content: "Network hiccup or timeout reaching the server node. Tailscale might be re-authenticating.",
        model: "offline",
        created_at: new Date().toISOString(),
        _isNew: true
      });
      this.isOnline = false;
      this.updateStatusUI();
    } finally {
      this.isSending = false;
      this.clearBusyAnimation();
      if (panel) panel.classList.remove("thinking");
      if (typing) typing.style.display = "none";
      if (sendBtn) {
        sendBtn.disabled = false;
        sendBtn.classList.remove("sending");
      }
      this.setMood(gotReply ? "happy" : (this.isOnline ? "idle" : "offline"), gotReply ? 2400 : 0);
      this.renderMessages();
      this.scrollToBottom();
    }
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
