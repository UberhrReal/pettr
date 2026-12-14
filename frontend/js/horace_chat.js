/**
 * Horace Chat: Collapsible Side Panel Controller for Local LLM
 * 
 * Horace is the home server host running PETTR. He provides persistent chat,
 * witty/sarcastic/cheerful banter, and smart task insights.
 */

const HoraceChat = {
  isOpen: false,
  messages: [],
  isSending: false,
  activeModel: "Local LLM",
  isOnline: false,
  mood: "idle",
  _moodTimer: null,
  _thinkingLabelTimer: null,
  _busyRotateTimer: null,
  _lastBusyAnim: "",
  _eyeBindDone: false,
  _quipIndex: 0,

  IDLE_QUIPS: [
    "Because everything needs an AI agent now",
    "Keeping PETTR's SQLite tidy & caffeinated",
    "Local silicon purring · zero cloud snooping",
    "Watching your backlog so you don't have to",
    "Bare-metal host · 100% unsolicited opinions"
  ],

  THINKING_QUIPS: [
    "Spinning up local neurons...",
    "Judging your backlog...",
    "Consulting bare-metal silicon...",
    "Warming up the cooling fans...",
    "Parsing your chaotic schedule..."
  ],

  BUSY_ANIMATIONS: [
    { id: "juggle", quip: "Juggling context tokens..." },
    { id: "coffee", quip: "Brewing silicon espresso..." },
    { id: "radar", quip: "Scanning your backlog..." },
    { id: "typing", quip: "Hammering out a hot take..." },
    { id: "gears", quip: "Overclocking three neurons..." },
    { id: "book", quip: "Fact-checking your deadlines..." }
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

    const pill = document.getElementById("horaceBusyPill");
    if (pill && mood !== "thinking") {
      if (mood === "happy") pill.textContent = "Sorted";
      else if (mood === "booped") pill.textContent = "Hey!";
      else if (mood === "offline") pill.textContent = "Standby";
      else pill.textContent = this.isOnline ? "Standing by" : "Standby";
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

    const pill = document.getElementById("horaceBusyPill");
    if (pill) pill.textContent = chosen.quip;

    const typingLabel = document.getElementById("horaceTypingLabel");
    if (typingLabel) typingLabel.textContent = chosen.quip;
    return chosen;
  },

  clearBusyAnimation() {
    if (this._busyRotateTimer) {
      clearInterval(this._busyRotateTimer);
      this._busyRotateTimer = null;
    }
    const panel = document.getElementById("horacePanel");
    if (panel) delete panel.dataset.busyAnim;
  },

  init() {
    this.bindEvents();
    this._bindEyeTracking();
    this.checkStatus();
    this.loadHistory();
  },

  _bindEyeTracking() {
    if (this._eyeBindDone) return;
    this._eyeBindDone = true;
    const reduceMotion = typeof window !== "undefined" && window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduceMotion) return;

    document.addEventListener("pointermove", (e) => {
      if (!this.isOpen) return;
      const btn = document.getElementById("horaceAvatarBtn");
      if (!btn) return;
      const r = btn.getBoundingClientRect();
      if (!r.width || !r.height) return;
      const cx = r.left + r.width * 0.5;
      const cy = r.top + r.height * 0.45;
      const dx = Math.max(-1, Math.min(1, (e.clientX - cx) / 260));
      const dy = Math.max(-1, Math.min(1, (e.clientY - cy) / 260));
      btn.style.setProperty("--eye-x", `${(dx * 3.1).toFixed(2)}px`);
      btn.style.setProperty("--eye-y", `${(dy * 2.5).toFixed(2)}px`);
    });
  },

  bindEvents() {
    // Escape key closes panel
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && this.isOpen) {
        this.close();
      }
      // Shortcut: Alt+H or Cmd/Ctrl+Shift+H to toggle Horace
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

  updateStatusUI() {
    const dot = document.getElementById("horaceStatusDot");
    const badge = document.getElementById("horaceModelBadge");
    const footerModel = document.getElementById("horaceFooterModel");
    const sub = document.getElementById("horaceStatusSubtitle");

    if (dot) {
      dot.className = `horace-status-dot ${this.isOnline ? "online" : "offline"}`;
      dot.title = this.isOnline ? `Horace online · ${this.activeModel}` : "Horace offline (Ollama unreachable on port 11434)";
    }
    if (badge) {
      badge.textContent = this.isOnline ? this.activeModel : "Offline Mode";
      badge.className = `horace-badge ${this.isOnline ? "online" : "offline"}`;
    }
    if (footerModel) {
      footerModel.textContent = this.isOnline ? `Local ${this.activeModel}` : "Bare-metal fallback";
    }
    if (sub && this.mood !== "booped") {
      sub.textContent = this.isOnline
        ? this.IDLE_QUIPS[this._quipIndex % this.IDLE_QUIPS.length]
        : "Ollama offline · Standby fallback";
    }
    if (!this.isSending && (this.mood === "idle" || this.mood === "offline")) {
      this.setMood(this.isOnline ? "idle" : "offline");
    }
  },

  askAboutSchool() {
    if (!this.isOpen) this.open(false);
    this.sendPresetPrompt("What school activities, deadlines, or eDimension announcements are coming up, Horace?");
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

  boopAvatar() {
    if (this.isSending) {
      this.pickBusyAnimation();
      return;
    }
    this.setMood("booped", 1100);
    this._quipIndex = (this._quipIndex + 1) % this.IDLE_QUIPS.length;
    const sub = document.getElementById("horaceStatusSubtitle");
    if (sub) {
      sub.classList.remove("horace-sub-swap");
      void sub.offsetWidth;
      sub.textContent = this.IDLE_QUIPS[this._quipIndex];
      sub.classList.add("horace-sub-swap");
    }
  },

  open(focusInput = true) {
    this.isOpen = true;
    const panel = document.getElementById("horacePanel");
    const backdrop = document.getElementById("horaceBackdrop");
    const btn = document.getElementById("horaceToggleBtn");

    document.body.classList.add("horace-summoned");
    if (panel) {
      panel.style.display = "flex";
      void panel.offsetWidth;
      panel.classList.add("open");
    }
    if (backdrop) backdrop.classList.add("open");
    if (btn) btn.classList.add("active");

    try {
      localStorage.setItem("pettr_horace_open", "true");
    } catch (e) {}

    this.checkStatus();
    this.setMood(this.isOnline ? "happy" : "offline", 1400);
    this.scrollToBottom();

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
    const avatarBtn = document.getElementById("horaceAvatarBtn");

    document.body.classList.remove("horace-summoned");
    if (avatarBtn) {
      avatarBtn.style.setProperty("--eye-x", "0px");
      avatarBtn.style.setProperty("--eye-y", "0px");
    }
    if (panel) {
      panel.classList.remove("open");
      setTimeout(() => {
        if (!this.isOpen) panel.style.display = "none";
      }, 320);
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
      return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', hour12: false });
    } catch (e) {
      return "";
    }
  },

  renderMessages() {
    const container = document.getElementById("horaceMessages");
    if (!container) return;

    if (!this.messages || this.messages.length === 0) {
      const userName = (typeof Dashboard !== "undefined" && Dashboard.userName) || localStorage.getItem("pettr_user_name") || "there";
      const statusPillText = this.isOnline ? `${this.escapeHtml(this.activeModel)} ready` : "Fallback standby";
      container.innerHTML = `
        <div class="horace-welcome-card">
          <div class="horace-welcome-title">Yo ${this.escapeHtml(userName)} — what are we looking at?</div>
          <div class="horace-welcome-pills">
            <span class="horace-mini-stat ${this.isOnline ? 'is-online' : 'is-offline'}">${statusPillText}</span>
            <span class="horace-mini-stat">Local &amp; Private</span>
          </div>
          <p class="horace-welcome-text">
            I'm the box keeping PETTR alive. Ask about today's queue, get a quick reality check on what's overdue, or check how your server telemetry's holding up.
          </p>
          <div class="horace-suggestion-chips">
            <button class="horace-chip" style="--chip-idx: 0" onclick="HoraceChat.sendPresetPrompt('How\\'s the server doing, Horace?')">
              How's the server doing?
            </button>
            <button class="horace-chip" style="--chip-idx: 1" onclick="HoraceChat.sendPresetPrompt('What\\'s on my plate today, Horace?')">
              What's on my plate today?
            </button>
            <button class="horace-chip" style="--chip-idx: 2" onclick="HoraceChat.sendPresetPrompt('Help me pick and conquer my #1 Focus task.')">
              Help me pick my Focus task
            </button>
            <button class="horace-chip" style="--chip-idx: 3" onclick="HoraceChat.sendPresetPrompt('Roast my task list and tell me what I\\'m putting off.')">
              Roast my task list
            </button>
          </div>
        </div>
      `;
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
            <div class="horace-msg-avatar" title="Horace (${msg.model || 'Local'})">
              ${this.renderBotSvg(18)}
            </div>
            <div class="horace-msg-bubble assistant${isNew}">
              <div class="horace-msg-sender">
                <span class="horace-msg-name">Horace</span>
                <span class="horace-msg-model-tag">${this.escapeHtml(msg.model || this.activeModel)}</span>
              </div>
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

    // Multiline Code Blocks: ```lang ... ```
    s = s.replace(/```([a-zA-Z0-9_-]*)\n([\s\S]*?)```/g, (match, lang, code) => {
      return `<pre class="horace-code-block"><div class="code-header"><span>${lang || 'code'}</span><button class="code-copy-btn" onclick="HoraceChat.copyCode(this)">Copy</button></div><code>${code.trim()}</code></pre>`;
    });

    // Inline Code: `code`
    s = s.replace(/`([^`]+)`/g, '<code class="horace-inline-code">$1</code>');

    // Bold: **text** or __text__
    s = s.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');

    // Italic: *text* or _text_
    s = s.replace(/\*([^*]+)\*/g, '<em>$1</em>');

    // Headers: ### Header
    s = s.replace(/^### (.*$)/gim, '<h4 class="horace-md-h4">$1</h4>');
    s = s.replace(/^## (.*$)/gim, '<h3 class="horace-md-h3">$1</h3>');

    // Unordered Lists: - item or * item
    s = s.replace(/^\s*[-*]\s+(.*$)/gim, '<li class="horace-md-li">$1</li>');
    s = s.replace(/(<li class="horace-md-li">[\s\S]*?<\/li>)/g, '<ul class="horace-md-ul">$1</ul>');
    // Consolidate adjacent ul tags
    s = s.replace(/<\/ul>\s*<ul class="horace-md-ul">/g, '');

    // Numbered lists
    s = s.replace(/^\s*(\d+)\.\s+(.*$)/gim, '<li class="horace-md-li-num"><strong>$1.</strong> $2</li>');
    s = s.replace(/(<li class="horace-md-li-num">[\s\S]*?<\/li>)/g, '<ol class="horace-md-ol">$1</ol>');
    s = s.replace(/<\/ol>\s*<ol class="horace-md-ol">/g, '');

    // Convert double linebreaks to paragraphs, single linebreaks to <br>
    const paras = s.split(/\n{2,}/);
    if (paras.length > 1) {
      s = paras.map(p => {
        p = p.trim();
        if (!p) return "";
        if (p.startsWith("<pre") || p.startsWith("<ul") || p.startsWith("<ol") || p.startsWith("<h")) return p;
        return `<p class="horace-md-p">${p.replace(/\n/g, '<br>')}</p>`;
      }).filter(Boolean).join("");
    } else {
      s = s.replace(/\n/g, '<br>');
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

  isQuickMenuExpanded: false,

  toggleQuickMenuExpanded() {
    this.isQuickMenuExpanded = !this.isQuickMenuExpanded;
    const tray = document.getElementById("horaceQuickPromptsTray");
    const chevron = document.getElementById("horaceQuickMenuChevron");
    const label = document.getElementById("horaceQuickMenuToggleLabel");

    if (tray) {
      tray.classList.toggle("expanded", this.isQuickMenuExpanded);
    }
    if (chevron) {
      chevron.style.transform = this.isQuickMenuExpanded ? "rotate(180deg)" : "rotate(0deg)";
    }
    if (label) {
      label.textContent = this.isQuickMenuExpanded ? "Hide" : "Prompts";
    }
  },

  sendPresetPrompt(promptText) {
    if (this.isQuickMenuExpanded) {
      this.toggleQuickMenuExpanded();
    }
    const input = document.getElementById("horaceInput");
    if (input) input.value = promptText;
    this.handleSubmit();
  },

  autoResizeInput(textarea) {
    if (!textarea) return;
    textarea.style.height = "auto";
    const newHeight = Math.min(textarea.scrollHeight, 130);
    textarea.style.height = `${newHeight}px`;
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

    // Reset input
    input.value = "";
    input.style.height = "auto";
    this.isSending = true;

    // Optimistically append user message to UI
    const nowIso = new Date().toISOString();
    this.messages.push({
      role: "user",
      content: message,
      created_at: nowIso
    });
    this.renderMessages();

    // Show typing indicator & trigger animated randomised busy/thinking state
    const panel = document.getElementById("horacePanel");
    if (panel) panel.classList.add("thinking");
    this.setMood("thinking");
    this.pickBusyAnimation();

    const typing = document.getElementById("horaceTypingIndicator");
    if (this._thinkingLabelTimer) clearInterval(this._thinkingLabelTimer);
    if (this._busyRotateTimer) clearInterval(this._busyRotateTimer);
    this._busyRotateTimer = setInterval(() => {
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
        const errText = await res.text();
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
      if (this._thinkingLabelTimer) {
        clearInterval(this._thinkingLabelTimer);
        this._thinkingLabelTimer = null;
      }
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
    const ok = await App.confirmAction({
      title: "Clear chat history?",
      confirmLabel: "Clear",
      danger: true
    });
    if (!ok) return;
    try {
      const res = await fetch("/api/llm/chat/history", { method: "DELETE" });
      if (res.ok) {
        this.messages = [];
        this.renderMessages();
        App.showToast("Chat history cleared");
      }
    } catch (e) {
      App.showToast("Could not clear chat", true);
    }
  }
};

window.HoraceChat = HoraceChat;
