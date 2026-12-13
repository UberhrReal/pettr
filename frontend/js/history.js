/**
 * PETTR Archive & History Module
 * Displays completed projects, finished tasks, inactive reminders, and raw ingestion audit logs
 */
const History = {
  auditLogVisible: false,
  currentView: "stats",
  _lastProdWeekDays: [],
  _selectedCompDate: null,

  async init() {
    this.initStatsHelpBadge();
    this.switchView(this.currentView, false);
    await this.refresh();
  },

  initStatsHelpBadge() {
    const wrap = document.getElementById("yourStatsHelpWrap");
    const btn = document.getElementById("yourStatsHelpBtn");
    const tooltip = document.getElementById("yourStatsHelpTooltip");
    if (!wrap || !btn || btn.dataset.helpBound === "1") return;
    btn.dataset.helpBound = "1";

    const clampTooltip = () => {
      if (!tooltip) return;
      tooltip.style.left = "";
      const rect = tooltip.getBoundingClientRect();
      const pad = 12;
      let shift = 0;
      if (rect.right > window.innerWidth - pad) {
        shift = (window.innerWidth - pad) - rect.right;
      }
      if (rect.left + shift < pad) {
        shift = pad - rect.left;
      }
      if (shift !== 0) {
        const computedLeft = parseFloat(window.getComputedStyle(tooltip).left) || 0;
        tooltip.style.left = `${Math.round(computedLeft + shift)}px`;
      }
    };

    const setOpen = (next) => {
      wrap.classList.toggle("is-open", next);
      btn.setAttribute("aria-expanded", next ? "true" : "false");
      if (next) {
        requestAnimationFrame(clampTooltip);
      }
    };

    btn.addEventListener("click", (e) => {
      e.preventDefault();
      e.stopPropagation();
      setOpen(!wrap.classList.contains("is-open"));
    });

    wrap.addEventListener("mouseenter", () => requestAnimationFrame(clampTooltip));
    window.addEventListener("resize", () => {
      if (wrap.classList.contains("is-open")) clampTooltip();
    });

    document.addEventListener("click", (e) => {
      if (wrap.classList.contains("is-open") && !wrap.contains(e.target)) {
        setOpen(false);
      }
    });

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && wrap.classList.contains("is-open")) {
        setOpen(false);
      }
    });
  },

  switchView(view = "stats", renderIcons = true) {
    this.currentView = view === "archive" ? "archive" : "stats";
    const statsEl = document.getElementById("historyStatsView");
    const archiveEl = document.getElementById("historyArchiveView");
    const statsBtn = document.getElementById("historyViewStatsBtn");
    const archiveBtn = document.getElementById("historyViewArchiveBtn");
    if (statsEl) statsEl.style.display = this.currentView === "stats" ? "block" : "none";
    if (archiveEl) archiveEl.style.display = this.currentView === "archive" ? "flex" : "none";
    if (statsBtn) statsBtn.classList.toggle("active", this.currentView === "stats");
    if (archiveBtn) archiveBtn.classList.toggle("active", this.currentView === "archive");
    if (renderIcons && typeof App !== "undefined" && App.renderIcons) App.renderIcons();
  },

  async refresh(showFeedback = false) {
    try {
      const res = await fetch("/api/history");
      if (!res.ok) return;
      const data = await res.json();
      
      const archive = Array.isArray(data)
        ? { completed_projects: [], completed_tasks: [], inactive_reminders: [], audit_log: data }
        : data;

      this.renderProjects(archive.completed_projects || []);
      this.renderTasks(archive.completed_tasks || []);
      this.renderReminders(archive.inactive_reminders || []);
      this.renderDismissedEdimension(archive.dismissed_edimension_items || []);
      this.renderAuditLog(archive.audit_log || []);
      await this.renderFocusTelemetry();
      if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();

      if (showFeedback && typeof App !== "undefined" && App.showToast) {
        App.showToast("History repository refreshed", "success");
      }
    } catch (err) {
      console.error("Error loading history archive:", err);
    }
  },

  renderProjects(projects) {
    const container = document.getElementById("historyProjectsList");
    const countBadge = document.getElementById("historyCountProjects");
    if (countBadge) countBadge.textContent = `${projects.length} completed`;
    if (!container) return;

    if (projects.length === 0) {
      container.innerHTML = `
        <div class="history-empty-box">
          No completed projects yet. When you wrap up a project, it will be safely archived here.
        </div>
      `;
      return;
    }

    container.innerHTML = projects.map(proj => `
      <div class="history-item-card">
        <div style="min-width: 0; flex: 1;">
          <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px; flex-wrap: wrap;">
            <span class="project-tag" style="--tag-color: ${this.escapeHtml(proj.color || '#3b82f6')}; font-size: 12.5px; font-weight: 700;">
              📁 ${this.escapeHtml(proj.name)}
            </span>
            <span style="font-size: 11.5px; color: var(--text-muted); font-family: var(--font-mono);">
              ${proj.completed_at_military || 'Archived'}
            </span>
          </div>
          <div style="font-size: 12px; color: var(--text-muted);">
            ${proj.completed_tasks_count || 0} / ${proj.total_tasks_count || 0} tasks completed
            ${proj.description ? ` · <span style="color: var(--text-dim);">${this.escapeHtml(proj.description)}</span>` : ''}
          </div>
        </div>
        <button type="button" class="action-icon-btn" onclick="History.reopenProject(${proj.id}, ${App.escapeJsAttr(proj.name)})" title="Restore project back to active tracking" style="font-size: 12px; font-weight: 600; flex-shrink: 0;">
          ↩ Reopen
        </button>
      </div>
    `).join("");
  },

  toggleAllDays(expand) {
    const panels = document.querySelectorAll("#historyTasksList details.history-day-subpanel");
    panels.forEach(p => { p.open = expand; });
    App.haptic('light');
  },

  formatDayLabel(dateStr) {
    if (!dateStr || dateStr === "Earlier") return "Earlier Completed Tasks";
    try {
      const parts = dateStr.split("-");
      if (parts.length === 3) {
        const d = new Date(parseInt(parts[0], 10), parseInt(parts[1], 10) - 1, parseInt(parts[2], 10));
        const now = new Date();
        const pad = (n) => String(n).padStart(2, '0');
        const todayStr = `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
        
        const yest = new Date(now);
        yest.setDate(yest.getDate() - 1);
        const yestStr = `${yest.getFullYear()}-${pad(yest.getMonth() + 1)}-${pad(yest.getDate())}`;

        const dayName = d.toLocaleDateString("en-GB", { weekday: "long" });
        const dayNum = d.getDate();
        const monthName = d.toLocaleDateString("en-GB", { month: "short" });
        const year = d.getFullYear();

        if (dateStr === todayStr) {
          return `Today · ${dayNum} ${monthName} ${year} (${dayName})`;
        } else if (dateStr === yestStr) {
          return `Yesterday · ${dayNum} ${monthName} ${year} (${dayName})`;
        } else {
          return `${dayNum} ${monthName} ${year} (${dayName})`;
        }
      }
    } catch (_) {}
    return dateStr;
  },

  renderTasks(tasks) {
    const container = document.getElementById("historyTasksList");
    const countBadge = document.getElementById("historyCountTasks");
    if (countBadge) countBadge.textContent = `${tasks.length} completed (30-day window)`;
    if (!container) return;

    if (tasks.length === 0) {
      container.innerHTML = `
        <div class="history-empty-box">
          No finished tasks in the 30-day archive window. Tasks completed within the last 30 days appear here organised by day of completion.
        </div>
      `;
      return;
    }

    // 1. Group tasks by completion day
    const dayGroups = new Map();
    tasks.forEach(task => {
      let dayKey = "Earlier";
      const rawComp = task.completed_at || task.due_date;
      if (rawComp) {
        const match = String(rawComp).match(/^(\d{4}-\d{2}-\d{2})/);
        if (match) {
          dayKey = match[1];
        }
      }
      if (!dayGroups.has(dayKey)) {
        dayGroups.set(dayKey, []);
      }
      dayGroups.get(dayKey).push(task);
    });

    // 2. Sort day keys descending (newest day first)
    const sortedDayKeys = Array.from(dayGroups.keys()).sort((a, b) => {
      if (a === "Earlier") return 1;
      if (b === "Earlier") return -1;
      return b.localeCompare(a);
    });

    // 3. Render collapsible sub-panel for each day
    container.innerHTML = sortedDayKeys.map((dayKey, index) => {
      const dayTasks = dayGroups.get(dayKey) || [];
      const dayLabel = this.formatDayLabel(dayKey);
      // Default first 2 most recent days to open, older days collapsed
      const isOpen = index < 2 ? "open" : "";

      const tasksCardsHtml = dayTasks.map(task => {
        const pColor = task.project_color || (typeof Dashboard !== "undefined" && Dashboard.getProjectColor ? Dashboard.getProjectColor(task.project_name) : "#3b82f6");
        return `
          <div class="task-card completed-task-card">
            <div class="completed-task-row">
              <div class="completed-task-info">
                <div class="completed-task-meta">
                  <span class="tier-badge ${task.tier}">${task.tier === 'focus' ? '🎯 Focus' : '⚡ Trivial'}</span>
                  ${task.project_name ? `<span class="project-tag" style="--tag-color: ${this.escapeHtml(pColor)};">📁 ${this.escapeHtml(task.project_name)}</span>` : ''}
                  <span class="completed-task-time font-mono">Done ${task.completed_at_military || 'Earlier'}</span>
                </div>
                <div class="completed-strike-title">
                  ${this.escapeHtml(task.title)}
                </div>
                ${task.description ? `<div class="completed-task-desc">${this.escapeHtml(task.description)}</div>` : ''}
              </div>
              <button type="button" class="action-icon-btn completed-restore-btn" onclick="History.reopenTask(${task.id}, ${App.escapeJsAttr(task.title)})" title="Restore task to pending">
                <i data-lucide="rotate-ccw" style="width:11px;height:11px;"></i> <span>Restore</span>
              </button>
            </div>
          </div>
        `;
      }).join("");

      return `
        <details class="history-day-subpanel" ${isOpen}>
          <summary class="history-day-summary">
            <div class="history-day-summary-left">
              <span class="history-chevron-indicator"><i data-lucide="chevron-right" style="width:13px;height:13px;"></i></span>
              <span class="history-day-label">${this.escapeHtml(dayLabel)}</span>
            </div>
            <span class="panel-count-badge" style="font-size: 11px; font-weight: 600;">${dayTasks.length} task${dayTasks.length === 1 ? '' : 's'}</span>
          </summary>
          <div class="history-day-tasks-grid">
            ${tasksCardsHtml}
          </div>
        </details>
      `;
    }).join("");

    if (window.lucide) {
      try { lucide.createIcons(); } catch (_) {}
    }
  },

  renderReminders(reminders) {
    const container = document.getElementById("historyRemindersList");
    const countBadge = document.getElementById("historyCountReminders");
    if (countBadge) countBadge.textContent = `${reminders.length} archived`;
    if (!container) return;

    if (reminders.length === 0) {
      container.innerHTML = `
        <div class="history-empty-box">
          No dismissed or inactive reminders in archive.
        </div>
      `;
      return;
    }

    container.innerHTML = reminders.map(rem => `
      <div class="history-item-card reminder-archive-card">
        <div style="flex: 1; min-width: 0;">
          <div style="display: flex; align-items: center; gap: 6px; margin-bottom: 2px; flex-wrap: wrap;">
            <span style="font-size: 13px;">🔔</span>
            <span class="completed-strike-title" style="font-size: 13px; font-weight: 500;">
              ${this.escapeHtml(rem.title)}
            </span>
            ${rem.task_title ? `<span style="font-size: 11px; color: var(--text-dim);">[Attached: ${this.escapeHtml(rem.task_title)}]</span>` : ''}
          </div>
          <div style="font-size: 11px; color: var(--text-dim);">
            Logged: ${rem.created_at_military || 'Earlier'} ${rem.details ? `· ${this.escapeHtml(rem.details)}` : ''}
          </div>
        </div>
        <button type="button" class="action-icon-btn" onclick="History.restoreReminder(${rem.id}, ${App.escapeJsAttr(rem.title)})" title="Restore reminder back to active tracking" style="font-size: 11px; font-weight: 600; white-space: nowrap; flex-shrink: 0;">
          <i data-lucide="rotate-ccw" style="width:11px;height:11px;"></i> <span>Restore</span>
        </button>
      </div>
    `).join("");
  },

  renderDismissedEdimension(items) {
    const container = document.getElementById("historyDismissedEdimList");
    const countBadge = document.getElementById("historyCountDismissedEdim");
    if (countBadge) countBadge.textContent = `${items.length} dismissed`;
    if (!container) return;

    if (!items || items.length === 0) {
      container.innerHTML = `
        <div class="history-empty-box">
          No dismissed eDimension assignments. Irrelevant assignments dismissed from eDimension can be restored here.
        </div>
      `;
      return;
    }

    container.innerHTML = items.map(it => {
      const courseLbl = it.tagged_course_name || it.project_name || it.course_code || "eDimension";
      return `
        <div class="history-item-card reminder-archive-card">
          <div style="flex: 1; min-width: 0;">
            <div style="display: flex; align-items: center; gap: 6px; margin-bottom: 2px; flex-wrap: wrap;">
              <span class="linked-course-pill" style="border-color:color-mix(in srgb, ${this.escapeHtml(it.tagged_course_color || "var(--accent-cyan)")} 45%, transparent);">${this.escapeHtml(courseLbl)}</span>
              <span class="completed-strike-title" style="font-size: 13px; font-weight: 500;">
                ${this.escapeHtml(it.title)}
              </span>
            </div>
            <div style="font-size: 11px; color: var(--text-dim);">
              Due: ${this.escapeHtml(it.due_date_military || it.due_or_start || "Unknown")} · Dismissed: ${this.escapeHtml(it.dismissed_at_military || "Recently")}
            </div>
          </div>
          <button type="button" class="action-icon-btn" onclick="History.restoreEdimensionItem(${it.id}, ${App.escapeJsAttr(it.title)})" title="Restore assignment back to eDimension upcoming list" style="font-size: 11px; font-weight: 600; white-space: nowrap; flex-shrink: 0;">
            <i data-lucide="rotate-ccw" style="width:11px;height:11px;"></i> <span>Restore</span>
          </button>
        </div>
      `;
    }).join("");
  },

  renderAuditLog(items) {
    const container = document.getElementById("historyTableContainer");
    const countBadge = document.getElementById("historyCountAudit");
    if (countBadge) countBadge.textContent = `${items.length} entries`;
    if (!container) return;

    if (!items || items.length === 0) {
      container.innerHTML = '<div style="color: var(--text-muted); padding: 16px 0;">No ingestion audit history yet.</div>';
      return;
    }

    let html = `
      <table style="width: 100%; border-collapse: collapse; text-align: left; font-size: 13px;">
        <thead>
          <tr style="border-bottom: 2px solid var(--card-border); color: var(--text-muted);">
            <th style="padding: 10px 8px;">Time</th>
            <th style="padding: 10px 8px;">Raw Input</th>
            <th style="padding: 10px 8px;">Extracted Date / Rule</th>
            <th style="padding: 10px 8px;">Classification &amp; Reasoning</th>
            <th style="padding: 10px 8px;">Result Entity</th>
            <th style="padding: 10px 8px;">Status</th>
            <th style="padding: 10px 8px; text-align: right;">Action</th>
          </tr>
        </thead>
        <tbody>
    `;

    items.forEach(item => {
      const timeStr = item.created_at ? item.created_at.split(".")[0] : "";
      const classification = item.llm_classification || {};
      const statusColor = item.status === "success" ? "#22c55e" : (item.status === "unorganized" ? "#f97316" : "#ef4444");

      const rawEntityType = item.target_entity_type || (classification ? classification.entity_type : null);
      let entityType = rawEntityType ? String(rawEntityType).toLowerCase() : "task";
      if (entityType === "focus" || entityType === "trivial") entityType = "task";
      const hasEntity = Boolean(item.target_entity_id);

      // Format for British English display
      const formatBritish = (str) => {
        if (!str) return "";
        return String(str).replace(/unorganized/gi, (match) => {
          if (match === "UNORGANIZED") return "UNORGANISED";
          if (match === "Unorganized") return "Unorganised";
          return "unorganised";
        });
      };

      html += `
        <tr style="border-bottom: 1px solid var(--card-border);">
          <td style="padding: 10px 8px; color: var(--text-muted); white-space: nowrap;">${timeStr}</td>
          <td style="padding: 10px 8px; font-weight: 600; max-width: 250px;">"${this.escapeHtml(item.raw_input)}"</td>
          <td style="padding: 10px 8px; color: #38bdf8;">${item.extracted_date ? `📅 ${item.extracted_date}` : '<span style="color:var(--text-muted)">None</span>'}</td>
          <td style="padding: 10px 8px; max-width: 300px;">
            <div><strong>${formatBritish(classification.entity_type || item.target_entity_type)}</strong> ${classification.task_tier ? `(${classification.task_tier})` : ''}</div>
            <div style="font-size: 11px; color: var(--text-muted);">${classification.reasoning || ''}</div>
          </td>
          <td style="padding: 10px 8px;">
            ${hasEntity ? `
              <span class="project-tag" style="cursor: pointer; display: inline-flex; align-items: center; gap: 4px;" onclick="EntityModal.open('${entityType}', ${item.target_entity_id})" title="Click to open manual edit panel">
                ${formatBritish(item.target_entity_type)} #${item.target_entity_id}
                <i data-lucide="external-link" style="width:10px;height:10px;"></i>
              </span>
            ` : `
              <span class="project-tag">${formatBritish(item.target_entity_type || 'unorganised')}</span>
            `}
          </td>
          <td style="padding: 10px 8px;">
            <span style="color: ${statusColor}; font-weight: 700; text-transform: uppercase; font-size: 11px;">
              ${formatBritish(item.status)}
            </span>
          </td>
          <td style="padding: 10px 8px; text-align: right; white-space: nowrap;">
            ${hasEntity ? `
              <button class="action-icon-btn" onclick="EntityModal.open('${entityType}', ${item.target_entity_id})" style="font-size: 11.5px; padding: 4px 10px; font-weight: 600;" title="Open manual edit panel directly">
                <i data-lucide="edit-3" style="width:11px;height:11px;display:inline-block;vertical-align:-1px;margin-right:4px;"></i>Edit
              </button>
            ` : '<span style="color: var(--text-muted); font-size: 11px;">—</span>'}
          </td>
        </tr>
      `;
    });

    html += "</tbody></table>";
    container.innerHTML = html;
    if (typeof App !== "undefined" && App.renderIcons) {
      App.renderIcons();
    }
  },

  toggleAuditLog() {
    this.auditLogVisible = !this.auditLogVisible;
    const container = document.getElementById("historyTableContainer");
    const toggleBtn = document.getElementById("auditLogToggleBtn");
    if (container) {
      container.style.display = this.auditLogVisible ? "block" : "none";
    }
    if (toggleBtn) {
      toggleBtn.textContent = this.auditLogVisible ? "▴ Hide Log" : "▾ Toggle Log";
    }
  },

  async reopenProject(id, name) {
    try {
      const res = await fetch(`/api/projects/${id}/reopen`, { method: "POST" });
      if (res.ok) {
        App.showToast(`📁 Project "${name}" restored to active projects!`);
        await this.refresh();
        if (typeof Dashboard !== "undefined") Dashboard.refresh();
        if (typeof Exploded !== "undefined") Exploded.refresh();
        if (typeof Mindmap !== "undefined") Mindmap.refresh();
      } else {
        App.showToast("Failed to reopen project", true);
      }
    } catch (err) {
      console.error(err);
      App.showToast("Network error reopening project", true);
    }
  },

  async reopenTask(id, title) {
    try {
      const res = await fetch(`/api/tasks/${id}/reopen`, { method: "POST" });
      if (res.ok) {
        App.showToast(`✓ Task "${title}" restored to pending!`);
        await this.refresh();
        if (typeof Dashboard !== "undefined") Dashboard.refresh();
        if (typeof Timeline !== "undefined") Timeline.refresh();
        if (typeof Mindmap !== "undefined") Mindmap.refresh();
      } else {
        App.showToast("Failed to restore task", true);
      }
    } catch (err) {
      console.error(err);
      App.showToast("Network error restoring task", true);
    }
  },

  async restoreReminder(id, title) {
    try {
      const res = await fetch(`/api/reminders/${id}/toggle`, { method: "PATCH" });
      if (res.ok) {
        App.showToast(`🔔 Reminder "${title}" restored to active!`);
        await this.refresh();
        if (typeof Dashboard !== "undefined") Dashboard.refresh();
        if (typeof Timeline !== "undefined") Timeline.refresh();
      } else {
        App.showToast("Failed to restore reminder", true);
      }
    } catch (err) {
      console.error(err);
      App.showToast("Network error restoring reminder", true);
    }
  },

  async restoreEdimensionItem(id, title) {
    try {
      const res = await fetch(`/api/integrations/edimension/items/${id}/restore`, { method: "POST" });
      if (res.ok) {
        const ov = await res.json().catch(() => null);
        if (ov && typeof LinkedApps !== "undefined") {
          LinkedApps.overview = ov;
          LinkedApps.renderOverview(ov);
        }
        App.showToast(`Restored eDimension item: ${title}`);
        await this.refresh();
      } else {
        App.showToast("Failed to restore assignment", true);
      }
    } catch (err) {
      console.error(err);
      App.showToast("Network error restoring assignment", true);
    }
  },

  focusDailyCompletionBreakdown() {
    const card = document.getElementById("taskCompletionDailyCard");
    if (!card) return;
    card.scrollIntoView({ behavior: "smooth", block: "nearest" });
    card.classList.remove("is-highlighted");
    void card.offsetWidth;
    card.classList.add("is-highlighted");
    window.setTimeout(() => card.classList.remove("is-highlighted"), 1300);
  },

  toggleCompletionDayDetail(dateStr) {
    if (!dateStr) return;
    if (this._selectedCompDate === dateStr) {
      this._selectedCompDate = null;
      this.renderCompletionDayDrawer(null);
    } else {
      this._selectedCompDate = dateStr;
      const dayObj = (this._lastProdWeekDays || []).find(d => d.date === dateStr) || null;
      this.renderCompletionDayDrawer(dayObj);
    }
    document.querySelectorAll("#taskCompletionDailyBars .task-comp-col").forEach(col => {
      const oc = col.getAttribute("onclick") || "";
      const active = this._selectedCompDate ? oc.includes(`'${this._selectedCompDate}'`) : false;
      col.classList.toggle("is-selected", active);
      col.setAttribute("aria-pressed", active ? "true" : "false");
    });
  },

  renderCompletionDayDrawer(dayObj) {
    const drawer = document.getElementById("taskCompDayDrawer");
    if (!drawer) return;
    if (!dayObj) {
      drawer.style.display = "none";
      drawer.innerHTML = "";
      return;
    }

    const tasks = Array.isArray(dayObj.tasks) ? dayObj.tasks : [];
    const total = Number(dayObj.total || 0);
    const done = Number(dayObj.completed || 0);
    const rateStr = (total > 0 && dayObj.rate !== null && dayObj.rate !== undefined && !dayObj.is_future)
      ? `${dayObj.rate}% (${done}/${total})`
      : `${done}/${total}`;
    const snapText = dayObj.is_sealed
      ? "Sealed"
      : (dayObj.is_eod_snapshot ? "Pre-rollover snapshot" : (dayObj.is_future ? "Upcoming" : "Live"));

    const rowsHtml = tasks.length > 0
      ? tasks.map(t => {
          const st = t.status === "completed" ? "done" : (t.status === "rolled_over" ? "rolled" : "pending");
          const stLabel = st === "done" ? "Done" : (st === "rolled" ? "Rolled over" : "Pending");
          const pinnedChip = t.reason === "pinned_daily_order"
            ? `<span class="task-comp-pinned-chip" title="Undated task committed via Daily Order">Pinned</span>`
            : "";
          const projChip = t.project_name && t.project_name !== "General"
            ? `<span class="task-comp-proj-chip">${this.escapeHtml(t.project_name)}</span>`
            : "";
          return `
            <div class="task-comp-drawer-row">
              <span class="task-comp-status-pill is-${st}">${stLabel}</span>
              <span class="task-comp-drawer-title">${this.escapeHtml(t.title)}</span>
              <div class="task-comp-drawer-tags">${pinnedChip}${projChip}</div>
            </div>
          `;
        }).join("")
      : `<div class="task-comp-drawer-empty">${dayObj.is_future ? "Upcoming day — no tasks counted yet." : "No tasks scheduled, pinned to Daily Order, or completed on this day."}</div>`;

    drawer.innerHTML = `
      <div class="task-comp-drawer-header">
        <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
          <strong>${this.escapeHtml(dayObj.short_label)}</strong>
          <span class="task-comp-drawer-rate">${this.escapeHtml(rateStr)}</span>
          <span class="task-comp-snap-pill">${this.escapeHtml(snapText)}</span>
        </div>
        <button type="button" class="action-icon-btn task-comp-drawer-close" onclick="History.toggleCompletionDayDetail('${this.escapeHtml(dayObj.date)}')" aria-label="Close day breakdown" title="Close breakdown">×</button>
      </div>
      <div class="task-comp-drawer-list">${rowsHtml}</div>
    `;
    drawer.style.display = "block";
  },

  async renderFocusTelemetry() {
    try {
      const [res, prodRes] = await Promise.all([
        fetch("/api/focus/metrics"),
        fetch("/api/productivity").catch(() => null)
      ]);
      if (!res.ok) return;
      const data = await res.json();
      let prodData = null;
      if (prodRes && prodRes.ok) {
        prodData = await prodRes.json();
      }

      const weekBadge = document.getElementById("focusTelemetryWeekBadge");
      if (weekBadge) {
        if (prodData && prodData.week) {
          weekBadge.textContent = `This Week: ${data.this_week_hours} hrs • ${prodData.week.week_average}% done`;
        } else {
          weekBadge.textContent = `This Week: ${data.this_week_hours} hrs`;
        }
      }

      const kpiThisWeek = document.getElementById("focusKpiThisWeek");
      if (kpiThisWeek) kpiThisWeek.textContent = `${data.this_week_hours}h`;

      const kpiDiff = document.getElementById("focusKpiDiff");
      if (kpiDiff) {
        const diffHours = Number(data.diff_hours || 0);
        const diffPct = Number(data.diff_pct || 0);
        const sign = diffHours >= 0 ? "+" : "";
        kpiDiff.textContent = `${sign}${diffHours}h (${sign}${diffPct}%) vs last week`;
        kpiDiff.classList.remove("is-positive", "is-negative", "is-neutral");
        if (diffHours > 0) kpiDiff.classList.add("is-positive");
        else if (diffHours < 0) kpiDiff.classList.add("is-negative");
        else kpiDiff.classList.add("is-neutral");
      }

      const kpiTaskRate = document.getElementById("focusKpiTaskRate");
      const rateRing = document.getElementById("focusTaskRingProgress");
      const rateVal = Math.max(0, Math.min(100, Number(prodData?.week?.week_average ?? 0)));
      const rateTone = rateVal >= 70 ? "var(--normal-green)" : (rateVal > 0 ? "var(--accent-cyan)" : "var(--urgent-orange)");
      if (kpiTaskRate) {
        kpiTaskRate.textContent = `${rateVal}%`;
        kpiTaskRate.style.color = rateTone;
      }
      if (rateRing) {
        const circ = 2 * Math.PI * 15; // r=15 -> ~94.25
        rateRing.style.strokeDasharray = circ.toFixed(2);
        rateRing.style.strokeDashoffset = (circ * (1 - rateVal / 100)).toFixed(2);
        rateRing.style.stroke = rateTone;
      }

      const kpiTaskSummary = document.getElementById("focusKpiTaskSummary");
      if (kpiTaskSummary) {
        const completed = prodData?.week?.total_completed ?? 0;
        const total = prodData?.week?.total_tasks ?? 0;
        kpiTaskSummary.textContent = `${completed} of ${total} committed (Mon–Today)`;
      }

      const kpiBacklogNote = document.getElementById("focusKpiBacklogNote");
      if (kpiBacklogNote) {
        const undated = Number(prodData?.week?.untracked_undated_count || 0);
        const priorOverdue = Number(prodData?.week?.prior_week_overdue_count || 0);
        const parts = [];
        if (undated > 0) parts.push(`+${undated} undated`);
        if (priorOverdue > 0) parts.push(`+${priorOverdue} prior-week overdue`);
        kpiBacklogNote.textContent = parts.length > 0 ? `${parts.join(" · ")} in Snapshot` : "";
      }

      const kpiSessions = document.getElementById("focusKpiSessions");
      if (kpiSessions) kpiSessions.textContent = `${data.this_week_sessions}`;

      const kpiDailyAvg = document.getElementById("focusKpiDailyAvg");
      if (kpiDailyAvg) kpiDailyAvg.textContent = `${data.daily_avg_hours}h`;

      const kpiActiveDays = document.getElementById("focusKpiActiveDays");
      if (kpiActiveDays) kpiActiveDays.textContent = `${data.active_days} active days`;

      const kpiAllTime = document.getElementById("focusKpiAllTime");
      if (kpiAllTime) kpiAllTime.textContent = `${data.all_time_hours}h`;

      const kpiAllTimeSessions = document.getElementById("focusKpiAllTimeSessions");
      if (kpiAllTimeSessions) kpiAllTimeSessions.textContent = `${data.all_time_sessions} sessions`;

      // Render 7-day weekly bar chart with peak summary & daily average reference line
      const barsContainer = document.getElementById("focusWeeklyBars");
      const summaryPill = document.getElementById("focusChartSummaryPill");
      if (barsContainer && Array.isArray(data.daily_breakdown)) {
        const daily = data.daily_breakdown;
        const maxDayHours = Math.max(...daily.map(d => Number(d.hours || 0)), 0);
        const maxH = Math.max(maxDayHours, 3);
        const avgHrs = Number(data.daily_avg_hours || 0);
        const avgPct = avgHrs > 0 ? Math.min(96, Math.max(4, Math.round((avgHrs / maxH) * 100))) : 0;

        if (summaryPill) {
          const peakDay = daily.reduce((best, cur) => (Number(cur.hours || 0) > Number(best?.hours || -1) ? cur : best), null);
          if (peakDay && Number(peakDay.hours || 0) > 0) {
            summaryPill.textContent = `Avg ${avgHrs}h/d · Peak ${peakDay.day_name} (${peakDay.hours}h)`;
          } else {
            summaryPill.textContent = "Avg 0.0h/d · Start a sprint to track daily flow";
          }
        }

        const avgLineHtml = avgPct > 0
          ? `<div class="focus-avg-line" id="focusAvgLine" style="bottom: calc(var(--bar-bottom-off, 22px) + var(--bar-track-h, 82px) * ${(avgPct / 100).toFixed(4)});" title="Daily average: ${avgHrs}h"><span>Avg ${avgHrs}h</span></div>`
          : "";

        barsContainer.innerHTML = `
          ${avgLineHtml}
          ${daily.map(d => {
            const hrs = Number(d.hours || 0);
            const pct = hrs > 0 ? Math.max(6, Math.min(100, Math.round((hrs / maxH) * 100))) : 0;
            const sess = Number(d.sessions || 0);
            return `
              <div class="focus-bar-col ${d.is_today ? 'is-today' : ''} ${hrs === 0 ? 'is-zero' : ''}" title="${d.label}: ${hrs} hrs (${sess} ${sess === 1 ? 'sprint' : 'sprints'})">
                <span class="focus-bar-val">${hrs > 0 ? hrs + 'h' : '·'}</span>
                <div class="focus-bar-track">
                  <div class="focus-bar-fill" style="height: ${pct}%;"></div>
                </div>
                <span class="focus-bar-day">${d.day_name}</span>
                <span class="focus-bar-meta">${sess > 0 ? `${sess}×` : '·'}</span>
              </div>
            `;
          }).join("")}
        `;
      }

      // Render 7-day pre-rollover Daily Task Completion breakdown (Mon–Sun)
      const compBarsEl = document.getElementById("taskCompletionDailyBars");
      const compSummaryEl = document.getElementById("taskCompletionSummaryPill");
      const compDays = prodData?.week?.days;
      this._lastProdWeekDays = Array.isArray(compDays) ? compDays : [];
      if (compBarsEl && Array.isArray(compDays)) {
        const totalRolled = Number(prodData?.week?.total_rolled_over || 0);
        const totalDue = Number(prodData?.week?.total_tasks || 0);
        const weekAvg = Number(prodData?.week?.week_average || 0);
        if (compSummaryEl) {
          if (totalDue > 0) {
            compSummaryEl.textContent = totalRolled > 0
              ? `Avg ${weekAvg}% · ${totalRolled} rolled · Click day to inspect`
              : `Week avg ${weekAvg}% · Click day to inspect`;
          } else {
            compSummaryEl.textContent = "No committed tasks Mon–Today";
          }
        }

        compBarsEl.innerHTML = compDays.map(d => {
          const total = Number(d.total || 0);
          const done = Number(d.completed || 0);
          const rolled = Number(d.rolled_over || 0);
          const hasTasks = total > 0 && !d.is_future && d.rate !== null && d.rate !== undefined;
          const pct = hasTasks ? Math.max(0, Math.min(100, Number(d.rate))) : 0;
          const fillH = hasTasks ? (pct > 0 ? Math.max(8, pct) : 4) : 0;
          const toneCls = !hasTasks ? "is-zero" : (pct >= 80 ? "is-high" : (pct >= 40 ? "is-mid" : "is-low"));
          const statusLabel = d.is_sealed ? "Sealed" : (d.is_eod_snapshot ? "Pre-rollover snapshot" : (d.is_future ? "Upcoming" : "Live"));
          const rolledNote = rolled > 0 ? `, ${rolled} rolled over` : "";
          const isSelected = this._selectedCompDate === d.date;
          const tip = hasTasks
            ? `${d.short_label}: ${pct}% (${done}/${total} tasks${rolledNote}) · ${statusLabel} · Click to inspect`
            : `${d.short_label}: ${d.is_future ? "Upcoming day" : "No committed tasks"}`;

          return `
            <div class="focus-bar-col task-comp-col ${d.is_today ? 'is-today' : ''} ${toneCls} ${isSelected ? 'is-selected' : ''}" role="button" tabindex="0" onclick="History.toggleCompletionDayDetail('${d.date}')" onkeydown="if(event.key==='Enter'||event.key===' '){event.preventDefault();History.toggleCompletionDayDetail('${d.date}');}" title="${this.escapeHtml(tip)}" aria-pressed="${isSelected ? 'true' : 'false'}">
              <span class="focus-bar-val">${hasTasks ? pct + '%' : '·'}</span>
              <div class="focus-bar-track">
                <div class="focus-bar-fill task-comp-fill ${toneCls}" style="height: ${fillH}%;"></div>
              </div>
              <span class="focus-bar-day">${d.day_name}</span>
              <span class="task-comp-meta">${hasTasks ? `${done}/${total}` : '·'}${rolled > 0 ? `<span class="task-comp-rolled-tag" title="${rolled} rolled over">${rolled}↻</span>` : ''}</span>
            </div>
          `;
        }).join("");

        if (this._selectedCompDate) {
          const activeDay = this._lastProdWeekDays.find(d => d.date === this._selectedCompDate);
          this.renderCompletionDayDrawer(activeDay || null);
        }
      }

      // Render weekly history comparison rows with proportional focus volume + Task Completion column
      const tableBody = document.getElementById("focusWeeksTableBody");
      if (tableBody && Array.isArray(data.weekly_history)) {
        const maxWeekHours = Math.max(...data.weekly_history.map(w => Number(w.hours || 0)), 1);
        tableBody.innerHTML = data.weekly_history.map((w, idx) => {
          const hrs = Number(w.hours || 0);
          const barPct = hrs > 0 ? Math.max(6, Math.min(100, Math.round((hrs / maxWeekHours) * 100))) : 0;
          const compTotal = Number(w.task_total || 0);
          const compDone = Number(w.task_completed || 0);
          const compRate = w.task_completion_rate !== null && w.task_completion_rate !== undefined ? Number(w.task_completion_rate) : null;
          const compTone = compRate === null ? "is-none" : (compRate >= 80 ? "is-high" : (compRate >= 40 ? "is-mid" : "is-low"));
          const compCellHtml = compTotal > 0 && compRate !== null
            ? `
                <div style="display:flex; align-items:baseline; gap:8px;">
                  <span class="font-mono font-bold focus-week-comp-pct ${compTone}">${compRate}%</span>
                  <span style="font-size: 11px; color: var(--text-muted);">${compDone}/${compTotal}</span>
                </div>
                <div class="focus-week-vol-track focus-week-comp-track"><div class="focus-week-comp-fill ${compTone}" style="width:${Math.max(4, compRate)}%;"></div></div>
              `
            : `<span style="font-size: 12px; color: var(--text-dim);">— <span style="font-size: 10.5px;">(no tasks)</span></span>`;

          let badgeClass = "trivial";
          let badgeText = "IDLE";
          if (hrs >= 12) { badgeClass = "urgent"; badgeText = "HIGH VELOCITY"; }
          else if (hrs >= 5) { badgeClass = "focus"; badgeText = "SOLID MOMENTUM"; }
          else if (hrs > 0) { badgeClass = "normal"; badgeText = "ACTIVE"; }

          return `
            <tr class="${idx === 0 ? 'is-current-week-row' : ''}">
              <td style="padding: 10px 12px;">
                <strong style="color: var(--text-main); font-size: 13px;">${w.label}</strong>
                <span style="font-size: 11px; color: var(--text-muted); display: block;">${w.range}</span>
              </td>
              <td style="padding: 10px 12px; min-width: 130px;">
                <div style="display:flex; align-items:baseline; gap:8px;">
                  <span class="font-mono font-bold" style="font-size: 13.5px; color: var(--focus-indigo);">${hrs} hrs</span>
                  <span style="font-size: 11px; color: var(--text-muted);">${Math.round(w.seconds / 60)}m</span>
                </div>
                <div class="focus-week-vol-track"><div class="focus-week-vol-fill" style="width:${barPct}%;"></div></div>
              </td>
              <td style="padding: 10px 12px; min-width: 125px;">
                ${compCellHtml}
              </td>
              <td style="padding: 10px 12px; font-size: 12.5px;">
                ${w.sessions} ${w.sessions === 1 ? 'sprint' : 'sprints'}
              </td>
              <td style="padding: 10px 12px;">
                <span class="urgency-badge ${badgeClass}" style="font-size: 10px;">${badgeText}</span>
              </td>
            </tr>
          `;
        }).join("");
      }

      // Project breakdown with proportional distribution bars
      const projContainer = document.getElementById("focusProjectBreakdown");
      if (projContainer && Array.isArray(data.project_breakdown)) {
        if (data.project_breakdown.length === 0) {
          projContainer.innerHTML = `
            <div class="focus-proj-empty">
              <span>No focus sessions logged this week yet.</span>
              <button type="button" class="action-icon-btn" onclick="if(typeof FocusCockpit!=='undefined') FocusCockpit.open();" style="font-size:11px; padding:4px 10px; font-weight:600;">
                Launch Focus
              </button>
            </div>
          `;
        } else {
          projContainer.innerHTML = data.project_breakdown.map(p => {
            const pCol = p.color || (typeof Dashboard !== "undefined" && Dashboard.getProjectColor ? Dashboard.getProjectColor(p.project_name) : "#3b82f6");
            const pct = Math.max(0, Math.min(100, Number(p.percentage || 0)));
            return `
            <div class="focus-proj-pill" title="${pct}% of weekly focus">
              <div class="focus-proj-row-top">
                <span class="project-tag" style="--tag-color: ${this.escapeHtml(pCol)};">${this.escapeHtml(p.project_name)}</span>
                <span class="font-mono font-bold" style="font-size: 11.5px; color: var(--text-main);">${p.hours}h <span style="color:var(--text-muted);font-weight:500;">(${pct}%)</span></span>
              </div>
              <div class="focus-proj-bar-track">
                <div class="focus-proj-bar-fill" style="width: ${Math.max(4, pct)}%; background: ${this.escapeHtml(pCol)};"></div>
              </div>
            </div>
          `;
          }).join("");
        }
      }
    } catch (err) {
      console.warn("Could not render focus telemetry:", err);
    }
  },

  async toggleFocusSessionsModal() {
    const modal = document.getElementById("focusSessionsModal");
    if (!modal) return;
    if (modal.style.display === "none") {
      modal.style.display = "flex";
      document.body.classList.add("modal-open");
      await this.renderSessionsHistoryList();
    } else {
      modal.style.display = "none";
      document.body.classList.remove("modal-open");
    }
  },

  async renderSessionsHistoryList() {
    const listEl = document.getElementById("focusSessionsModalList");
    if (!listEl) return;
    listEl.innerHTML = `<div style="text-align:center; padding:16px; color:var(--text-muted);">Loading focus logs...</div>`;

    try {
      const res = await fetch("/api/focus/sessions?limit=60");
      if (!res.ok) throw new Error("Failed to load sessions");
      const sessions = await res.json();

      if (sessions.length === 0) {
        listEl.innerHTML = `<div style="text-align:center; padding:24px; color:var(--text-muted); font-size:13px;">No focus periods logged yet. Run sprints in the Focus Cockpit to build your history!</div>`;
        return;
      }

      listEl.innerHTML = sessions.map(s => {
        const mins = Math.round(s.duration_seconds / 60);
        const hrs = (s.duration_seconds / 3600).toFixed(1);
        const durationStr = s.duration_seconds >= 3600 ? `${hrs} hrs (${mins}m)` : `${mins} mins`;
        const completedBadge = s.completed_task
          ? `<span class="urgency-badge normal" style="font-size:10px;"><i data-lucide="check" style="width:10px;height:10px;display:inline-block;vertical-align:-1px;"></i> Completed</span>`
          : `<span class="urgency-badge focus" style="font-size:10px;">Sprint Run</span>`;

        const sColor = s.project_color || (typeof Dashboard !== "undefined" && Dashboard.getProjectColor ? Dashboard.getProjectColor(s.project_name) : "#3b82f6");
        return `
          <div class="history-item focus-session-row">
            <div style="min-width:0; flex:1;">
              <div style="display:flex; align-items:center; gap:8px; margin-bottom:4px; flex-wrap:wrap;">
                ${s.project_name && s.project_name !== 'General' ? `<span class="project-tag" style="--tag-color: ${this.escapeHtml(sColor)};">${this.escapeHtml(s.project_name)}</span>` : ''}
                ${completedBadge}
                <span style="font-size:11px; color:var(--text-dim);">${s.completed_at || s.started_at}</span>
              </div>
              <strong style="font-size:13px; color:var(--text-main); word-break:break-word;">${this.escapeHtml(s.task_title)}</strong>
            </div>
            <div style="text-align:right; flex-shrink:0;">
              <span class="font-mono font-bold" style="font-size:14px; color:var(--focus-indigo);">${durationStr}</span>
            </div>
          </div>
        `;
      }).join("");

      if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
    } catch (e) {
      listEl.innerHTML = `<div style="text-align:center; padding:16px; color:var(--urgent-orange);">Failed to load focus sessions.</div>`;
    }
  },

  escapeHtml(text) {
    if (!text) return "";
    return text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }
};

window.History = History;
