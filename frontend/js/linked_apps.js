/**
 * PETTR Linked Apps Controller — SUTD eDimension (Blackboard Learn) Integration
 *
 * Manages Phase 1 (.ics Calendar feed sync), Phase 2 (Browser companion announcements ingest +
 * promote to PETTR Focus Task / Reminder), mapped School courses, and Horace school-briefing bridge.
 */
const LinkedApps = {
  subView: "upcoming", // "upcoming" | "announcements" | "courses"
  upcomingWindow: "14d", // "14d" | "all"
  courseFilter: null, // canonical course_key
  courseFilterLabel: "",
  unreadOnly: false,
  activeReaderAnnId: null,
  pickerOpen: false,
  pickerWindow: "14d", // "14d" | "all"
  pickerQuery: "",
  _activeDragItem: null,
  _escapeBound: false,
  overview: null,
  tokenRevealed: false,

  init() {
    this.initDashboardDropZones();
    if (!this._escapeBound) {
      this._escapeBound = true;
      document.addEventListener("keydown", (e) => {
        if (e.key === "Escape") {
          if (this.activeReaderAnnId !== null) {
            this.closeAnnouncementReader();
          } else if (this.pickerOpen) {
            this.toggleDashboardPicker(false);
          }
        }
      });
    }
    this.refresh(false);
  },

  formatBodyHtml(rawText) {
    const clean = String(rawText || "").trim();
    if (!clean) return `<p style="color:var(--text-muted);">(No message body)</p>`;
    const paragraphs = clean.split(/\n{2,}/);
    const linkify = (segment) => {
      const urlRe = /(https?:\/\/[^\s<>"')]+)/g;
      let out = "";
      let lastIdx = 0;
      let m;
      while ((m = urlRe.exec(segment)) !== null) {
        out += this.escapeHtml(segment.slice(lastIdx, m.index));
        let url = m[1];
        let trail = "";
        while (url.length > 0 && /[.,;:!?]/.test(url[url.length - 1])) {
          trail = url[url.length - 1] + trail;
          url = url.slice(0, -1);
        }
        const safeUrl = this.escapeHtml(url);
        out += `<a href="${safeUrl}" target="_blank" rel="noopener noreferrer">${safeUrl}</a>${this.escapeHtml(trail)}`;
        lastIdx = urlRe.lastIndex;
      }
      out += this.escapeHtml(segment.slice(lastIdx));
      return out.replace(/\n/g, "<br>");
    };
    return paragraphs.map(p => `<p>${linkify(p)}</p>`).join("");
  },

  setCourseFilter(courseKey, label = "") {
    if (!courseKey || this.courseFilter === courseKey) {
      this.courseFilter = null;
      this.courseFilterLabel = "";
    } else {
      this.courseFilter = courseKey;
      this.courseFilterLabel = label || courseKey;
    }
    if (this.subView === "courses" && this.courseFilter) {
      this.switchSubView("upcoming");
      return;
    }
    this.renderFeedList();
    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
  },

  setUnreadOnly(flag) {
    this.unreadOnly = Boolean(flag);
    this.renderFeedList();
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
    if (n <= 14) return `In ${n}d`;
    return `In ${n}d`;
  },

  setUpcomingWindow(win = "14d") {
    this.upcomingWindow = win === "all" ? "all" : "14d";
    this.renderFeedList();
    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
  },

  async refresh(showFeedback = false) {
    try {
      const res = await fetch("/api/integrations/edimension");
      if (!res.ok) return;
      const data = await res.json();
      this.overview = data;
      this.renderOverview(data);
      if (showFeedback && typeof App !== "undefined" && App.showToast) {
        App.showToast("Linked Apps telemetry refreshed");
      }
    } catch (e) {
      console.warn("Failed to refresh Linked Apps overview:", e);
    }
  },

  switchSubView(view = "upcoming") {
    this.subView = view;
    document.querySelectorAll(".linked-subview-btn").forEach(btn => {
      btn.classList.toggle("active", btn.dataset.subview === view);
    });
    this.renderFeedList();
    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
  },

  updateNavBadge(unreadCount) {
    const navBadge = document.getElementById("linkedAppsNavBadge");
    if (navBadge) {
      const n = Number(unreadCount || 0);
      navBadge.textContent = String(n);
      navBadge.style.display = n > 0 ? "inline-flex" : "none";
    }
    const annTabBadge = document.getElementById("linkedAnnSubBadge");
    if (annTabBadge) {
      const n = Number(unreadCount || 0);
      annTabBadge.textContent = String(n);
      annTabBadge.style.display = n > 0 ? "inline-flex" : "none";
    }
  },

  renderOverview(data) {
    const feed = data?.feed || {};
    const counts = data?.counts || {};
    this.updateNavBadge(counts.unread_announcements || 0);

    // Hero status card
    const statusPill = document.getElementById("edimStatusPill");
    const statusLabel = document.getElementById("edimStatusLabel");
    const lastSyncEl = document.getElementById("edimLastSyncMeta");
    const hasUrl = Boolean((feed.feed_url || "").trim());
    const hasData = (counts.deadlines || 0) + (counts.classes || 0) + (counts.total_announcements || 0) > 0;
    const isErr = feed.last_status === "error";

    if (statusPill) {
      statusPill.className = `linked-status-pill ${isErr ? "is-error" : (hasUrl || hasData ? "is-connected" : "is-idle")}`;
    }
    if (statusLabel) {
      statusLabel.textContent = isErr
        ? "Sync Issue"
        : (hasUrl ? (feed.enabled ? "Auto-Sync On" : "URL Saved") : (hasData ? "Companion Active" : "Ready to Link"));
    }
    if (lastSyncEl) {
      if (isErr && feed.last_error) {
        lastSyncEl.textContent = `Error: ${feed.last_error}`;
      } else if (feed.last_synced_at) {
        lastSyncEl.textContent = `Last sync: ${feed.last_synced_at} (${feed.items_synced_count || 0} calendar items)`;
      } else {
        lastSyncEl.textContent = "No campus credentials stored · Isolated in Linked Apps";
      }
    }

    // Mini counters
    const cDead = document.getElementById("edimCountDeadlines");
    const cClass = document.getElementById("edimCountClasses");
    const cAnn = document.getElementById("edimCountUnread");
    const cProj = document.getElementById("edimCountCourses");
    if (cDead) cDead.textContent = String(counts.deadlines || 0);
    if (cClass) cClass.textContent = String(counts.classes || 0);
    if (cAnn) cAnn.textContent = String(counts.unread_announcements || 0);
    if (cProj) cProj.textContent = String(counts.courses || 0);

    // Populate Config form fields safely if user isn't mid-edit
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

    // Masked bearer token preview
    this.renderTokenPreview();

    // Update Dashboard trigger badge (counts unimported items due soon)
    const dashBadge = document.getElementById("dashboardEdimCountBadge");
    if (dashBadge) {
      const badgeCount = Number(counts.unimported_upcoming ?? ((counts.deadlines || 0) + (counts.classes || 0)));
      dashBadge.textContent = String(badgeCount);
      dashBadge.style.display = badgeCount > 0 ? "inline-flex" : "none";
    }

    // Feed items list & optional floating Dashboard drawer
    this.renderFeedList();
    if (this.pickerOpen) {
      this.renderDashboardPicker();
    }
    if (this.activeReaderAnnId !== null) {
      this.renderAnnouncementReader(this.activeReaderAnnId);
    }

    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
  },

  renderTokenPreview() {
    const tokenEl = document.getElementById("edimIngestTokenDisplay");
    const eyeBtn = document.getElementById("edimTokenEyeBtn");
    if (!tokenEl) return;
    const raw = this.overview?.feed?.ingest_token || "";
    if (!raw) {
      tokenEl.textContent = "Generating token...";
      return;
    }
    if (this.tokenRevealed) {
      tokenEl.textContent = raw;
      if (eyeBtn) eyeBtn.textContent = "Hide";
    } else {
      tokenEl.textContent = `${raw.slice(0, 6)}••••••••••••${raw.slice(-4)}`;
      if (eyeBtn) eyeBtn.textContent = "Show";
    }
  },

  toggleTokenVisible() {
    this.tokenRevealed = !this.tokenRevealed;
    this.renderTokenPreview();
  },

  renderFeedList() {
    const container = document.getElementById("linkedFeedContainer");
    const filterBar = document.getElementById("linkedCourseFilterBar");
    if (!container) return;
    const data = this.overview || {};

    if (filterBar) {
      if (this.courseFilter && this.subView !== "courses") {
        filterBar.style.display = "flex";
        filterBar.innerHTML = `
          <span>Filtering by <strong>${this.escapeHtml(this.courseFilterLabel || this.courseFilter)}</strong></span>
          <button type="button" class="action-icon-btn linked-tiny-btn" onclick="LinkedApps.setCourseFilter(null)">Clear filter ×</button>
        `;
      } else {
        filterBar.style.display = "none";
        filterBar.innerHTML = "";
      }
    }

    if (this.subView === "announcements") {
      const rawAnns = Array.isArray(data.announcements) ? data.announcements : [];
      const anns = rawAnns.filter(a => {
        if (this.unreadOnly && a.is_read) return false;
        if (this.courseFilter && (a.course_key || "").toLowerCase() !== this.courseFilter.toLowerCase()) return false;
        return true;
      });
      const unreadTotal = rawAnns.filter(a => !a.is_read).length;

      const annToolbar = rawAnns.length > 0 ? `
        <div class="linked-range-bar">
          <div class="edim-range-switch" role="tablist" aria-label="Announcement filter">
            <button type="button" class="edim-range-btn ${!this.unreadOnly ? "active" : ""}" onclick="LinkedApps.setUnreadOnly(false)">
              All (${rawAnns.length})
            </button>
            <button type="button" class="edim-range-btn ${this.unreadOnly ? "active" : ""}" onclick="LinkedApps.setUnreadOnly(true)">
              Unread (${unreadTotal})
            </button>
          </div>
          <button type="button" class="action-icon-btn linked-mini-btn" onclick="LinkedApps.clearAllAnnouncements()" title="Clear stored announcements">
            <i data-lucide="trash-2" style="width:12px;height:12px;"></i> Clear
          </button>
        </div>
      ` : "";

      if (anns.length === 0) {
        container.innerHTML = `${annToolbar}
          <div class="linked-empty-state">
            <i data-lucide="megaphone" style="width:22px;height:22px;color:var(--accent-cyan);"></i>
            <div class="linked-empty-title">${rawAnns.length === 0 ? "No announcements synced yet" : "No matching announcements"}</div>
            <p class="linked-empty-sub">
              ${rawAnns.length === 0
                ? "Install the Chrome/Edge extension under <strong>eDimension Connection</strong> and click <strong>Sync Announcements</strong> on Blackboard."
                : "Try switching back to All or clearing the active course filter."}
            </p>
          </div>
        `;
        return;
      }

      container.innerHTML = annToolbar + anns.map(a => {
        const isUnread = !a.is_read;
        const courseBadge = a.course_display || a.course_code || a.course_name || "eDimension";
        const digest = a.summary || a.body || "";
        const postedLabel = a.posted_at ? this.formatDueShort(a.posted_at) : "Date unknown";
        const dueChip = a.extracted_due_date
          ? `<span class="linked-due-chip font-mono"><i data-lucide="clock" style="width:11px;height:11px;"></i> Due ${this.escapeHtml(this.formatDueShort(a.extracted_due_date))}</span>`
          : "";
        const promotedChip = a.promoted_entity_id
          ? `<span class="linked-promoted-chip"><i data-lucide="check-circle-2" style="width:11px;height:11px;"></i> Added as ${this.escapeHtml(a.promoted_entity_type || "task")}</span>`
          : "";

        return `
          <article class="linked-item-card is-clickable ${isUnread ? "is-unread" : ""}" onclick="LinkedApps.openAnnouncementReader(${a.id})">
            <div class="linked-item-top">
              <div class="linked-item-badges">
                ${isUnread ? `<span class="linked-unread-dot" title="Unread"></span>` : ""}
                <span class="linked-course-pill" style="border-color:color-mix(in srgb, ${this.escapeHtml(a.course_color || "var(--accent-cyan)")} 42%, transparent);">${this.escapeHtml(courseBadge)}</span>
                ${dueChip}
                ${promotedChip}
              </div>
              <span class="linked-item-time font-mono">${this.escapeHtml(postedLabel)}</span>
            </div>
            <div class="linked-item-title">${this.escapeHtml(a.title)}</div>
            ${digest ? `<p class="linked-item-summary">${this.escapeHtml(digest)}</p>` : ""}
            <div class="linked-item-actions" onclick="event.stopPropagation()">
              <button type="button" class="action-icon-btn linked-mini-btn is-accent" onclick="LinkedApps.openAnnouncementReader(${a.id})">
                <i data-lucide="book-open-text" style="width:12px;height:12px;"></i> Read
              </button>
              <button type="button" class="action-icon-btn linked-mini-btn" onclick="LinkedApps.toggleRead(${a.id}, ${isUnread ? "true" : "false"})">
                <i data-lucide="${isUnread ? "check" : "rotate-ccw"}" style="width:12px;height:12px;"></i>
                ${isUnread ? "Mark Read" : "Mark Unread"}
              </button>
              <button type="button" class="action-icon-btn linked-mini-btn" onclick="LinkedApps.promoteAnnouncement(${a.id}, 'task')">
                <i data-lucide="plus-circle" style="width:12px;height:12px;"></i> + Focus Task
              </button>
              <button type="button" class="action-icon-btn linked-mini-btn" onclick="LinkedApps.promoteAnnouncement(${a.id}, 'reminder')">
                <i data-lucide="bell-plus" style="width:12px;height:12px;"></i> + Reminder
              </button>
            </div>
          </article>
        `;
      }).join("");
      return;
    }

    if (this.subView === "courses") {
      const courses = Array.isArray(data.courses) ? data.courses : [];
      if (courses.length === 0) {
        container.innerHTML = `
          <div class="linked-empty-state">
            <i data-lucide="book-open" style="width:22px;height:22px;color:var(--focus-indigo);"></i>
            <div class="linked-empty-title">No eDimension courses detected yet</div>
            <p class="linked-empty-sub">
              Sync your Blackboard <code>.ics</code> calendar or run the browser extension to populate active SUTD modules here.
            </p>
          </div>
        `;
        return;
      }

      container.innerHTML = `
        <div class="linked-course-grid">
          ${courses.map(c => {
            const upcomingCount = Number(c.upcoming_items || 0);
            const totalAnns = Number(c.total_announcements || 0);
            const unreadAnns = Number(c.unread_announcements || 0);
            const cKey = c.key || (c.course_code || c.name || "").toLowerCase();
            const isSelected = this.courseFilter && this.courseFilter.toLowerCase() === cKey.toLowerCase();
            const metaLeft = `${upcomingCount} upcoming · ${totalAnns} ann.`;
            const metaRight = unreadAnns > 0 ? `${unreadAnns} unread` : "Filter feed →";
            return `
              <div class="linked-course-card ${isSelected ? "is-selected" : ""}" onclick="LinkedApps.setCourseFilter('${this.escapeHtml(cKey)}', '${this.escapeHtml(c.name)}')" role="button" tabindex="0" title="Filter eDimension items for this course">
                <div class="linked-course-card-head">
                  <span class="linked-course-dot" style="background:${this.escapeHtml(c.color || "var(--accent-cyan)")};"></span>
                  <span class="linked-course-name">${this.escapeHtml(c.name)}</span>
                </div>
                <div class="linked-course-meta font-mono">
                  <span>${this.escapeHtml(metaLeft)}</span>
                  <span>${this.escapeHtml(metaRight)}</span>
                </div>
              </div>
            `;
          }).join("")}
        </div>
      `;
      return;
    }

    // "upcoming": strict Next 14 days vs All Upcoming switcher
    const matchCourse = (it) => !this.courseFilter || (it.course_key || "").toLowerCase() === this.courseFilter.toLowerCase();
    const allItems = (Array.isArray(data.all_upcoming_items) ? data.all_upcoming_items : []).filter(matchCourse);
    const deadlines14 = (Array.isArray(data.upcoming_deadlines) ? data.upcoming_deadlines : []).filter(matchCourse);
    const classes14 = (Array.isArray(data.upcoming_classes) ? data.upcoming_classes : []).filter(matchCourse);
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
            Next 14 days (${n14})
          </button>
          <button type="button" class="edim-range-btn ${showAll ? "active" : ""}" onclick="LinkedApps.setUpcomingWindow('all')">
            All Upcoming (${nAll})
          </button>
        </div>
        <button type="button" class="action-icon-btn linked-mini-btn" onclick="App.switchTab('dashboard'); setTimeout(() => LinkedApps.toggleDashboardPicker(true), 80);">
          <i data-lucide="panel-right-open" style="width:12px;height:12px;"></i> Drag on Dashboard
        </button>
      </div>
    ` : "";

    if (deadlines.length === 0 && classes.length === 0) {
      if (nAll > 0 && !showAll) {
        container.innerHTML = `${rangeBarHtml}
          <div class="linked-empty-state">
            <i data-lucide="calendar-check" style="width:22px;height:22px;color:var(--accent-cyan);"></i>
            <div class="linked-empty-title">Clear for the next 14 days</div>
            <p class="linked-empty-sub">
              ${nAll} later school item${nAll === 1 ? "" : "s"} synced beyond 14 days.
              <button type="button" class="action-icon-btn linked-mini-btn is-accent" style="margin-top:8px;" onclick="LinkedApps.setUpcomingWindow('all')">View All Upcoming (${nAll})</button>
            </p>
          </div>
        `;
      } else {
        container.innerHTML = `
          <div class="linked-empty-state">
            <i data-lucide="calendar-clock" style="width:22px;height:22px;color:var(--accent-cyan);"></i>
            <div class="linked-empty-title">No upcoming school deadlines or classes</div>
            <p class="linked-empty-sub">
              Add your eDimension <code>.ics</code> calendar link under <strong>eDimension Connection</strong>. Synced items stay isolated here until you pull them onto your Dashboard.
            </p>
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
          <div class="linked-item-actions" style="margin-top:8px;">
            <button type="button" class="action-icon-btn linked-mini-btn is-accent" onclick="LinkedApps.pullItem(${it.id}, 'focus', false, false)">
              <i data-lucide="plus-circle" style="width:12px;height:12px;"></i> + Focus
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
          <span><i data-lucide="target" style="width:12px;height:12px;"></i> Upcoming Deadlines (${deadlines.length})</span>
          <span class="font-mono">${showAll ? "All Upcoming" : "Next 14 days"}</span>
        </div>
        <div class="linked-list-stack">
          ${renderCards(deadlines, false)}
        </div>
      `;
    }

    if (classes.length > 0) {
      html += `
        <div class="linked-section-label" style="${deadlines.length > 0 ? "margin-top: 16px;" : ""}">
          <span><i data-lucide="calendar-days" style="width:12px;height:12px;"></i> Classes &amp; Exams (${classes.length})</span>
          <span class="font-mono">${showAll ? "All Upcoming" : "Next 14 days"}</span>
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
    const btns = document.querySelectorAll("#edimSyncNowTopBtn, #edimSyncNowCardBtn");
    btns.forEach(b => { b.disabled = true; });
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
      if (typeof App !== "undefined" && App.showToast) App.showToast("Error triggering eDimension sync", true);
    } finally {
      btns.forEach(b => { b.disabled = false; });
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

  async toggleRead(annId, markAsRead) {
    try {
      const res = await fetch(`/api/integrations/edimension/announcements/${annId}/read`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ is_read: Boolean(markAsRead) }),
      });
      if (!res.ok) return;
      const data = await res.json();
      this.overview = data;
      this.renderOverview(data);
    } catch (e) {
      console.warn("Failed to toggle announcement read state:", e);
    }
  },

  async promoteAnnouncement(annId, targetType = "task") {
    try {
      const res = await fetch(`/api/integrations/edimension/announcements/${annId}/promote`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ target_type: targetType }),
      });
      if (!res.ok) return;
      const data = await res.json();
      this.overview = data;
      this.renderOverview(data);
      if (typeof App !== "undefined" && App.showToast) {
        App.showToast(`Added announcement to PETTR as ${targetType === "reminder" ? "Reminder" : "Focus Task"}`);
      }
      if (typeof Dashboard !== "undefined" && Dashboard.refresh) Dashboard.refresh();
    } catch (e) {
      if (typeof App !== "undefined" && App.showToast) App.showToast("Could not promote announcement", true);
    }
  },

  async clearAllAnnouncements() {
    if (typeof App !== "undefined" && App.confirmAction) {
      const ok = await App.confirmAction({
        title: "Clear all synced announcements?",
        confirmLabel: "Clear Announcements",
        danger: true,
      });
      if (!ok) return;
    }
    try {
      const res = await fetch("/api/integrations/edimension/announcements", { method: "DELETE" });
      if (!res.ok) return;
      const data = await res.json();
      this.overview = data;
      this.renderOverview(data);
      if (typeof App !== "undefined" && App.showToast) App.showToast("Cleared announcements");
    } catch (e) {
      if (typeof App !== "undefined" && App.showToast) App.showToast("Failed to clear announcements", true);
    }
  },

  openAnnouncementReader(annId) {
    const anns = Array.isArray(this.overview?.announcements) ? this.overview.announcements : [];
    const ann = anns.find(a => Number(a.id) === Number(annId));
    if (!ann) return;

    this.activeReaderAnnId = Number(ann.id);
    this.renderAnnouncementReader(ann.id);
    const modal = document.getElementById("edimensionAnnReaderModal");
    if (modal) modal.style.display = "flex";
    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();

    if (!ann.is_read) {
      this.toggleRead(ann.id, true);
    }
  },

  renderAnnouncementReader(annId) {
    const anns = Array.isArray(this.overview?.announcements) ? this.overview.announcements : [];
    const a = anns.find(x => Number(x.id) === Number(annId));
    if (!a) return;

    const courseEl = document.getElementById("edimReaderCourse");
    const dateEl = document.getElementById("edimReaderDate");
    const dueEl = document.getElementById("edimReaderDue");
    const titleEl = document.getElementById("edimReaderTitle");
    const bodyEl = document.getElementById("edimReaderBody");
    const actionsEl = document.getElementById("edimReaderActions");

    if (courseEl) {
      courseEl.textContent = a.course_display || a.course_code || a.course_name || "eDimension";
      if (a.course_color) {
        courseEl.style.borderColor = `color-mix(in srgb, ${a.course_color} 45%, transparent)`;
      }
    }
    if (dateEl) dateEl.textContent = a.posted_at ? this.formatDueShort(a.posted_at) : "Date unknown";
    if (dueEl) {
      if (a.extracted_due_date) {
        dueEl.style.display = "inline-flex";
        dueEl.textContent = `Due ${this.formatDueShort(a.extracted_due_date)}`;
      } else {
        dueEl.style.display = "none";
      }
    }
    if (titleEl) titleEl.textContent = a.title || "Announcement";
    if (bodyEl) bodyEl.innerHTML = this.formatBodyHtml(a.body || a.summary || "");
    if (actionsEl) {
      const isUnread = !a.is_read;
      actionsEl.innerHTML = `
        <button type="button" class="action-icon-btn linked-mini-btn" onclick="LinkedApps.toggleRead(${a.id}, ${isUnread ? "true" : "false"})">
          <i data-lucide="${isUnread ? "check" : "rotate-ccw"}" style="width:12px;height:12px;"></i>
          ${isUnread ? "Mark Read" : "Mark Unread"}
        </button>
        <button type="button" class="action-icon-btn linked-mini-btn is-accent" onclick="LinkedApps.promoteAnnouncement(${a.id}, 'task')">
          <i data-lucide="plus-circle" style="width:12px;height:12px;"></i> + Focus Task
        </button>
        <button type="button" class="action-icon-btn linked-mini-btn" onclick="LinkedApps.promoteAnnouncement(${a.id}, 'reminder')">
          <i data-lucide="bell-plus" style="width:12px;height:12px;"></i> + Reminder
        </button>
        ${a.source_url ? `<a class="action-icon-btn linked-mini-btn" href="${this.escapeHtml(a.source_url)}" target="_blank" rel="noopener">Open ↗</a>` : ""}
      `;
    }
  },

  closeAnnouncementReader() {
    this.activeReaderAnnId = null;
    const modal = document.getElementById("edimensionAnnReaderModal");
    if (modal) modal.style.display = "none";
  },

  copyIngestToken() {
    const token = this.overview?.feed?.ingest_token || "";
    if (!token || !navigator.clipboard) return;
    navigator.clipboard.writeText(token).then(() => {
      if (typeof App !== "undefined" && App.showToast) App.showToast("Ingest bearer token copied");
    });
  },

  async rotateIngestToken() {
    try {
      const res = await fetch("/api/integrations/edimension", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ rotate_token: true }),
      });
      if (!res.ok) return;
      const data = await res.json();
      this.overview = data;
      this.renderOverview(data);
      if (typeof App !== "undefined" && App.showToast) App.showToast("Rotated scoped ingest token");
    } catch (e) {
      if (typeof App !== "undefined" && App.showToast) App.showToast("Could not rotate token", true);
    }
  },

  downloadExtension() {
    const url = `/api/integrations/edimension/extension.zip?origin=${encodeURIComponent(window.location.origin)}`;
    const a = document.createElement("a");
    a.href = url;
    a.download = "pettr-edimension-bridge.zip";
    document.body.appendChild(a);
    a.click();
    a.remove();
    if (typeof App !== "undefined" && App.showToast) {
      App.showToast("Downloading pre-configured Chrome/Edge extension (.zip)");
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

  askHoraceAboutSchool() {
    if (typeof HoraceChat !== "undefined" && HoraceChat.askAboutSchool) {
      HoraceChat.askAboutSchool();
    } else if (typeof HoraceChat !== "undefined") {
      HoraceChat.open(false);
      HoraceChat.sendPresetPrompt("What school activities, deadlines, or eDimension announcements are coming up, Horace?");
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
          ${allItems.length === 0 ? `<button type="button" class="action-icon-btn linked-mini-btn is-accent" onclick="LinkedApps.toggleDashboardPicker(false); App.switchTab('linked');">Open Linked Apps</button>` : ""}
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
