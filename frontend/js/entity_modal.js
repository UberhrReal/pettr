/**
 * PETTR Universal Entity Detail & Re-sorting Modal
 * Allows inspecting, adding extra details to, and reclassifying any tracked item.
 * Supports Project colour tags, School/External categories, and Unorganised Queue manual triage.
 */
const EntityModal = {
  currentEntity: null,
  fromType: null,
  fromId: null,

  async open(entityType, entityId) {
    this.fromType = entityType;
    this.fromId = entityId;

    try {
      const res = await fetch(`/api/entities/${entityType}/${entityId}`);
      if (!res.ok) {
        App.showToast("Could not load item details.");
        return;
      }
      const data = await res.json();
      this.currentEntity = data.entity;
      await this.render();
      document.getElementById("entityModalOverlay").style.display = "flex";
      App.renderIcons();
    } catch (err) {
      console.error("Error opening entity modal:", err);
    }
  },

  close() {
    const overlay = document.getElementById("entityModalOverlay");
    if (overlay) overlay.style.display = "none";
    this.currentEntity = null;
  },

  async render() {
    const e = this.currentEntity;
    const type = this.fromType;

    // Load active projects & courses for dropdowns
    const [projRes, courseRes] = await Promise.all([
      fetch("/api/projects"),
      fetch("/api/courses").catch(() => null),
    ]);
    const projects = projRes.ok ? await projRes.json() : [];
    let courses = [];
    if (courseRes && courseRes.ok) {
      const cdata = await courseRes.json().catch(() => ({}));
      courses = Array.isArray(cdata.courses) ? cdata.courses : [];
    }

    // Title & description (supporting unorganised raw input)
    const titleVal = e.title || e.name || e.raw_input || "";
    const descVal = e.description || e.details || ((type === "unorganized" || type === "unorganised") && e.reasoning ? `[Unorganised Routing Note: ${e.reasoning}]` : "");
    document.getElementById("entityModalTitle").value = titleVal;
    document.getElementById("entityModalDesc").value = descVal;
    
    // Set type switcher buttons
    let activeType = type;
    let activeTier = null;

    if (type === "task") {
      const rawTier = String(e.tier || "focus").trim().toLowerCase();
      activeTier = rawTier === "trivial" ? "trivial" : "focus";
    } else if (type === "unorganized" || type === "unorganised") {
      activeType = "unorganized";
      const rawTier = String(e.suggested_tier || e.tier || "focus").trim().toLowerCase();
      activeTier = rawTier === "trivial" ? "trivial" : "focus";
    }

    document.querySelectorAll("#entityModalOverlay .type-pill-btn").forEach(btn => {
      const targetType = btn.dataset.type;
      const targetTier = btn.dataset.tier;
      if (targetType === activeType && (!targetTier || targetTier === activeTier)) {
        btn.classList.add("active");
      } else {
        btn.classList.remove("active");
      }
    });

    // Populate projects dropdown
    const projSelect = document.getElementById("entityModalProject");
    projSelect.innerHTML = '<option value="">-- No Project (Standalone) --</option>';
    const assignedProj = e.project_name || e.suggested_project || (type === "project" ? e.name : null);
    projects.forEach(p => {
      const opt = document.createElement("option");
      opt.value = p.name;
      opt.textContent = `${(p.category || 'External') === 'School' ? '🎓' : '🌐'} ${p.name}`;
      if (assignedProj === p.name) opt.selected = true;
      projSelect.appendChild(opt);
    });

    const courseGroup = document.getElementById("entityModalCourseGroup");
    const courseSelect = document.getElementById("entityModalCourse");
    if (courseGroup && courseSelect) {
      const showCourse = (activeType === "task" || activeType === "project");
      courseGroup.style.display = showCourse ? "block" : "none";
      courseSelect.innerHTML = '<option value="">-- No Course --</option>';
      const assignedCid = e.course_id ? Number(e.course_id) : null;
      courses.forEach(c => {
        const opt = document.createElement("option");
        opt.value = String(c.id);
        opt.textContent = c.display_name || `${c.course_code || ""} ${c.course_name || ""}`.trim();
        if (assignedCid && Number(c.id) === assignedCid) opt.selected = true;
        courseSelect.appendChild(opt);
      });
    }

    // Date / Time vs Event Time Period
    const rawDate = e.due_date || e.start_time || e.reminder_date || e.parsed_date || "";
    const dateInput = document.getElementById("entityModalDueDate");
    if (dateInput) dateInput.value = this.formatForInput(rawDate);

    const taskDateCont = document.getElementById("entityModalTaskDateContainer");
    const eventPeriodCont = document.getElementById("entityModalEventPeriodContainer");
    const evStartInput = document.getElementById("entityModalEventStart");
    const evEndInput = document.getElementById("entityModalEventEnd");

    if (activeType === "event") {
      if (taskDateCont) taskDateCont.style.display = "none";
      if (eventPeriodCont) eventPeriodCont.style.display = "block";
      const startVal = this.formatForInput(e.start_time || rawDate);
      if (evStartInput) evStartInput.value = startVal;
      let endVal = this.formatForInput(e.end_time || "");
      if (!endVal && startVal) {
        endVal = this.addMinutesToDateStr(startVal, 60);
      }
      if (evEndInput) evEndInput.value = endVal;
    } else {
      if (taskDateCont) taskDateCont.style.display = "block";
      if (eventPeriodCont) eventPeriodCont.style.display = "none";
    }

    // Status
    const statusSelect = document.getElementById("entityModalStatus");
    if (activeType === "event") {
      statusSelect.innerHTML = `
        <option value="scheduled">Scheduled</option>
        <option value="completed">Completed</option>
      `;
      statusSelect.value = (e.status === "completed") ? "completed" : "scheduled";
    } else {
      statusSelect.innerHTML = `
        <option value="pending">Pending</option>
        <option value="completed">Completed</option>
      `;
      statusSelect.value = (e.status === "completed") ? "completed" : "pending";
    }

    // Recurrence
    const recurrenceSelect = document.getElementById("entityModalRecurrence");
    if (recurrenceSelect) {
      recurrenceSelect.value = e.recurrence || "";
    }

    // Time-sensitive toggle
    const tsCheckbox = document.getElementById("entityModalTimeSensitive");
    if (tsCheckbox) {
      tsCheckbox.checked = Boolean(e.is_time_sensitive);
    }

    // Project Category & Color Tag Row
    const projectOptsRow = document.getElementById("entityModalProjectOptionsRow");
    if (projectOptsRow) {
      if (activeType === "project") {
        projectOptsRow.style.display = "block";
        const catSelect = document.getElementById("entityModalCategory");
        if (catSelect) catSelect.value = e.category || "External";

        const colorPicker = document.getElementById("entityModalColorPicker");
        if (colorPicker) colorPicker.value = e.color || "#3b82f6";

        // Render Quick Color Palette
        const paletteContainer = document.getElementById("entityModalColorPalette");
        if (paletteContainer) {
          const palette = ["#3b82f6", "#10b981", "#f59e0b", "#8b5cf6", "#ec4899", "#06b6d4", "#f97316", "#14b8a6", "#e11d48", "#84cc16"];
          paletteContainer.innerHTML = palette.map(hex => `
            <button type="button" style="width: 20px; height: 20px; border-radius: 4px; border: 1px solid var(--card-border); background: ${hex}; cursor: pointer; transition: transform 0.1s ease;" onclick="document.getElementById('entityModalColorPicker').value='${hex}'; App.haptic('light');"></button>
          `).join('');
        }
      } else {
        projectOptsRow.style.display = "none";
      }
    }
  },

  formatForInput(raw) {
    if (!raw) return "";
    const str = String(raw).trim();
    if (/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}/.test(str)) {
      return str.slice(0, 16);
    }
    if (/^\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}/.test(str)) {
      return str.replace(" ", "T").slice(0, 16);
    }
    if (/^\d{4}-\d{2}-\d{2}$/.test(str)) {
      return `${str}T23:59`;
    }
    const d = new Date(str);
    if (!isNaN(d.getTime())) {
      const pad = (n) => String(n).padStart(2, "0");
      return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
    }
    return "";
  },

  addMinutesToDateStr(isoOrLocalStr, minutes) {
    if (!isoOrLocalStr) return "";
    let s = String(isoOrLocalStr).trim().replace(" ", "T");
    const d = new Date(s);
    if (isNaN(d.getTime())) return "";
    d.setMinutes(d.getMinutes() + minutes);
    const pad = (n) => String(n).padStart(2, "0");
    return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
  },

  setDuration(minutes) {
    const startInput = document.getElementById("entityModalEventStart");
    const endInput = document.getElementById("entityModalEventEnd");
    if (!startInput || !endInput) return;
    let startVal = startInput.value;
    if (!startVal) {
      const now = new Date();
      startVal = this.formatForInput(now);
      startInput.value = startVal;
    }
    endInput.value = this.addMinutesToDateStr(startVal, minutes);
    App.haptic("light");
  },

  clearEnd() {
    const endInput = document.getElementById("entityModalEventEnd");
    if (endInput) endInput.value = "";
    App.haptic("light");
  },

  getBaseDate() {
    let dateStr = "";
    if (typeof Dashboard !== "undefined" && Dashboard.selectedDate) {
      dateStr = Dashboard.selectedDate;
    } else if (typeof Timeline !== "undefined" && Timeline.currentYear) {
      dateStr = `${Timeline.currentYear}-${String(Timeline.currentMonth).padStart(2, "0")}-${String(Timeline.currentDay).padStart(2, "0")}`;
    } else if (this.currentEntity) {
      const raw = this.currentEntity.due_date || this.currentEntity.start_time || this.currentEntity.reminder_date;
      if (raw) dateStr = String(raw).split("T")[0].split(" ")[0];
    }
    if (dateStr && /^\d{4}-\d{2}-\d{2}$/.test(dateStr)) {
      const [y, m, d] = dateStr.split("-").map(Number);
      return new Date(y, m - 1, d);
    }
    return new Date();
  },

  setEventStartPreset(preset) {
    const startInput = document.getElementById("entityModalEventStart");
    const endInput = document.getElementById("entityModalEventEnd");
    if (!startInput) return;
    const base = this.getBaseDate();
    const now = new Date();
    const pad = (n) => String(n).padStart(2, "0");

    function formatDate(d, hours, minutes) {
      const target = new Date(d);
      target.setHours(hours, minutes, 0, 0);
      const yyyy = target.getFullYear();
      const mm = pad(target.getMonth() + 1);
      const dd = pad(target.getDate());
      const hh = pad(target.getHours());
      const min = pad(target.getMinutes());
      return `${yyyy}-${mm}-${dd}T${hh}:${min}`;
    }

    let newStart = "";
    if (preset === "today_now") {
      const isRealToday = base.getFullYear() === now.getFullYear() &&
                          base.getMonth() === now.getMonth() &&
                          base.getDate() === now.getDate();
      if (isRealToday) {
        newStart = this.formatForInput(now);
      } else {
        const target = new Date(base);
        target.setHours(now.getHours(), now.getMinutes(), 0, 0);
        newStart = formatDate(target, target.getHours(), target.getMinutes());
      }
    } else if (preset === "today_12") {
      newStart = formatDate(base, 12, 0);
    } else if (preset === "today_14") {
      newStart = formatDate(base, 14, 0);
    } else if (preset === "today_16") {
      newStart = formatDate(base, 16, 0);
    } else if (preset === "today_18") {
      newStart = formatDate(base, 18, 0);
    } else if (preset === "tomorrow_09") {
      const tom = new Date(base);
      tom.setDate(tom.getDate() + 1);
      newStart = formatDate(tom, 9, 0);
    }

    if (newStart) {
      startInput.value = newStart;
      if (endInput) {
        if (!endInput.value || endInput.value <= newStart) {
          endInput.value = this.addMinutesToDateStr(newStart, 60);
        }
      }
    }
    App.haptic("light");
  },

  setPreset(preset) {
    const input = document.getElementById("entityModalDueDate");
    if (!input) return;
    const base = this.getBaseDate();
    const pad = (n) => String(n).padStart(2, "0");

    function formatDate(d, hours, minutes) {
      const target = new Date(d);
      target.setHours(hours, minutes, 0, 0);
      const yyyy = target.getFullYear();
      const mm = pad(target.getMonth() + 1);
      const dd = pad(target.getDate());
      const hh = pad(target.getHours());
      const min = pad(target.getMinutes());
      return `${yyyy}-${mm}-${dd}T${hh}:${min}`;
    }

    if (preset === "clear") {
      input.value = "";
    } else if (preset === "today_12") {
      input.value = formatDate(base, 12, 0);
    } else if (preset === "today_18") {
      input.value = formatDate(base, 18, 0);
    } else if (preset === "tonight_2359") {
      input.value = formatDate(base, 23, 59);
    } else if (preset === "tomorrow_09") {
      const tom = new Date(base);
      tom.setDate(tom.getDate() + 1);
      input.value = formatDate(tom, 9, 0);
    } else if (preset === "tomorrow_18") {
      const tom = new Date(base);
      tom.setDate(tom.getDate() + 1);
      input.value = formatDate(tom, 18, 0);
    } else if (preset === "in_2_days") {
      const future = new Date(base);
      future.setDate(future.getDate() + 2);
      input.value = formatDate(future, 18, 0);
    } else if (preset === "in_3_days") {
      const future = new Date(base);
      future.setDate(future.getDate() + 3);
      input.value = formatDate(future, 18, 0);
    }
    App.haptic("light");
  },

  selectType(btn) {
    const isAlreadyActive = btn.classList.contains("active");
    const targetType = btn.dataset.type;

    const taskDateCont = document.getElementById("entityModalTaskDateContainer");
    const eventPeriodCont = document.getElementById("entityModalEventPeriodContainer");
    const dueDateInput = document.getElementById("entityModalDueDate");
    const evStartInput = document.getElementById("entityModalEventStart");
    const evEndInput = document.getElementById("entityModalEventEnd");

    if (isAlreadyActive) {
      // Unselecting the current classification sends item to Unorganised Queue
      document.querySelectorAll("#entityModalOverlay .type-pill-btn").forEach(b => b.classList.remove("active"));
      const unorgPill = document.querySelector("#entityModalOverlay .type-pill-btn[data-type='unorganized']");
      if (unorgPill && targetType !== "unorganized") {
        unorgPill.classList.add("active");
      }
      const projectOptsRow = document.getElementById("entityModalProjectOptionsRow");
      if (projectOptsRow) projectOptsRow.style.display = "none";
      if (taskDateCont) taskDateCont.style.display = "block";
      if (eventPeriodCont) eventPeriodCont.style.display = "none";
      App.showToast("Classification unselected — saving will return item to Unorganised Queue.");
      return;
    }

    document.querySelectorAll("#entityModalOverlay .type-pill-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");

    const projectOptsRow = document.getElementById("entityModalProjectOptionsRow");
    if (projectOptsRow) {
      projectOptsRow.style.display = targetType === "project" ? "block" : "none";
    }

    if (targetType === "event") {
      if (taskDateCont) taskDateCont.style.display = "none";
      if (eventPeriodCont) eventPeriodCont.style.display = "block";
      if (dueDateInput && dueDateInput.value && (!evStartInput || !evStartInput.value)) {
        evStartInput.value = dueDateInput.value;
        if (evEndInput && !evEndInput.value) {
          evEndInput.value = this.addMinutesToDateStr(dueDateInput.value, 60);
        }
      }
    } else {
      if (taskDateCont) taskDateCont.style.display = "block";
      if (eventPeriodCont) eventPeriodCont.style.display = "none";
      if (evStartInput && evStartInput.value && (!dueDateInput || !dueDateInput.value)) {
        dueDateInput.value = evStartInput.value;
      }
    }

    const statusSelect = document.getElementById("entityModalStatus");
    if (statusSelect) {
      const isCompleted = statusSelect.value === "completed";
      if (targetType === "event") {
        statusSelect.innerHTML = `
          <option value="scheduled">Scheduled</option>
          <option value="completed">Completed</option>
        `;
        statusSelect.value = isCompleted ? "completed" : "scheduled";
      } else {
        statusSelect.innerHTML = `
          <option value="pending">Pending</option>
          <option value="completed">Completed</option>
        `;
        statusSelect.value = isCompleted ? "completed" : "pending";
      }
    }
  },

  async returnToUnorganized(skipConfirm = false) {
    try {
      const fallbackDate = (document.getElementById("entityModalEventStart")?.value || document.getElementById("entityModalDueDate")?.value || "").trim() || null;
      const res = await fetch("/api/entities/reclassify", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          from_type: this.fromType,
          from_id: this.fromId,
          to_type: "unorganized",
          title: document.getElementById("entityModalTitle").value.trim() || (this.currentEntity.title || this.currentEntity.raw_input || "Untitled"),
          description: document.getElementById("entityModalDesc").value || "",
          due_date: fallbackDate,
          project_name: document.getElementById("entityModalProject").value || null
        })
      });
      if (res.ok) {
        App.showToast((this.fromType === "unorganized" || this.fromType === "unorganised") ? "Saved" : "Moved to Unorganised");
        this.close();
        if (typeof Dashboard !== "undefined") {
          Dashboard.refresh();
          const unorgModal = document.getElementById("unorganizedModal");
          if (unorgModal && unorgModal.dataset.wasOpen === "true") {
            unorgModal.dataset.wasOpen = "false";
            Dashboard.openUnorganizedModal();
          }
        }
        if (typeof Timeline !== "undefined") Timeline.refresh();
        if (typeof Mindmap !== "undefined") Mindmap.refresh();
        if (typeof Exploded !== "undefined") Exploded.refresh();
        if (typeof History !== "undefined") History.refresh();
      } else {
        App.showToast("Failed to update unorganised item", true);
      }
    } catch (e) {
      console.error(e);
      App.showToast("Network error returning item", true);
    }
  },

  async saveChanges() {
    const activeBtn = document.querySelector("#entityModalOverlay .type-pill-btn.active");
    const toType = activeBtn ? activeBtn.dataset.type : "unorganized";
    const toTier = activeBtn ? activeBtn.dataset.tier || "focus" : "focus";

    const title = document.getElementById("entityModalTitle").value.trim();
    if (!title) {
      App.showToast("Title cannot be empty.", true);
      return;
    }

    const description = document.getElementById("entityModalDesc").value;
    const projectName = document.getElementById("entityModalProject").value || null;
    let dueDate = null;
    let endTime = null;

    if (toType === "event") {
      const startRaw = (document.getElementById("entityModalEventStart")?.value || "").trim();
      const endRaw = (document.getElementById("entityModalEventEnd")?.value || "").trim();
      const fallbackRaw = (document.getElementById("entityModalDueDate")?.value || "").trim();
      
      const effectiveStart = startRaw || fallbackRaw;
      if (effectiveStart) {
        dueDate = effectiveStart.replace("T", " ");
        if (/^\d{4}-\d{2}-\d{2}\s\d{2}:\d{2}$/.test(dueDate)) {
          dueDate += ":00";
        }
      }
      if (endRaw) {
        endTime = endRaw.replace("T", " ");
        if (/^\d{4}-\d{2}-\d{2}\s\d{2}:\d{2}$/.test(endTime)) {
          endTime += ":00";
        }
      }
    } else {
      const dueDateRaw = document.getElementById("entityModalDueDate").value.trim();
      dueDate = dueDateRaw ? dueDateRaw.replace("T", " ") : null;
      if (dueDate && /^\d{4}-\d{2}-\d{2}\s\d{2}:\d{2}$/.test(dueDate)) {
        dueDate += ":00";
      }
    }

    const d = new Date();
    const todayStr = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
    if (this.fromType === "unorganized" || this.fromType === "unorganised") {
      if (!dueDate && toType === "task" && !projectName) {
        dueDate = `${todayStr} 23:59:00`;
      } else if (dueDate && dueDate.split(" ")[0] < todayStr) {
        dueDate = `${todayStr} 23:59:00`;
      }
    }

    const rawStatus = document.getElementById("entityModalStatus").value;
    const wasCompleted = Boolean(this.currentEntity && this.currentEntity.status === "completed");
    let status = rawStatus;
    if (toType === "event") {
      status = (rawStatus === "completed") ? "completed" : "scheduled";
    } else if (toType === "task") {
      status = (rawStatus === "completed") ? "completed" : "pending";
    }
    const recurrenceEl = document.getElementById("entityModalRecurrence");
    const recurrence = recurrenceEl ? (recurrenceEl.value.trim() || null) : null;

    let color = null;
    let category = null;
    if (toType === "project") {
      const catSelect = document.getElementById("entityModalCategory");
      if (catSelect) category = catSelect.value || "External";
      const colorPicker = document.getElementById("entityModalColorPicker");
      if (colorPicker) color = colorPicker.value || null;
    }

    const tsCheckbox = document.getElementById("entityModalTimeSensitive");
    const isTimeSensitive = tsCheckbox ? tsCheckbox.checked : false;
    const courseEl = document.getElementById("entityModalCourse");
    const rawCourseId = courseEl ? (courseEl.value || "").trim() : "";

    try {
      const res = await fetch("/api/entities/reclassify", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          from_type: this.fromType,
          from_id: this.fromId,
          to_type: toType,
          title: title,
          description: description,
          project_name: projectName,
          tier: toTier,
          due_date: dueDate,
          end_time: endTime,
          status: status,
          recurrence: recurrence,
          color: color,
          category: category,
          is_time_sensitive: isTimeSensitive,
          course_id: rawCourseId ? Number(rawCourseId) : null,
          clear_course: (toType === "task" || toType === "project") && !rawCourseId,
        })
      });

      const data = await res.json();
      if (res.ok) {
        const origRawDate = this.currentEntity
          ? (this.currentEntity.due_date || this.currentEntity.start_time || this.currentEntity.reminder_date || "")
          : "";
        const origDay = String(origRawDate).split("T")[0].split(" ")[0];
        const newDay = (dueDate || "").split("T")[0].split(" ")[0];
        const selectedDay = (typeof Dashboard !== "undefined" && Dashboard.selectedDate) ? Dashboard.selectedDate : "";
        let hasMovedDay = false;
        if (newDay && selectedDay && newDay !== origDay) {
          if (toType === "event") {
            hasMovedDay = (newDay !== selectedDay);
          } else {
            const isViewingToday = (typeof Dashboard !== "undefined" && typeof Dashboard.isToday === "function") ? Dashboard.isToday() : true;
            hasMovedDay = isViewingToday ? (newDay > selectedDay) : (newDay !== selectedDay);
          }
        }
        if (typeof Dashboard !== "undefined" && Dashboard.dailyOrder) {
          if (toType !== this.fromType || hasMovedDay) {
            Dashboard.dailyOrder = Dashboard.dailyOrder.filter(item => !(String(item.id) === String(this.fromId) && (item.type === this.fromType || (!item.type && this.fromType === 'task'))));
            localStorage.setItem("pettr_daily_order_" + Dashboard.selectedDate, JSON.stringify(Dashboard.dailyOrder));
            Dashboard.renderDailyOrder();
            await Dashboard.saveDailyOrder();
          } else {
            const existing = Dashboard.dailyOrder.find(item => String(item.id) === String(this.fromId) && (item.type === this.fromType || (!item.type && this.fromType === 'task')));
            if (existing) {
              existing.title = title.replace(/^\s*\[.*?\]\s*/, '');
              existing.completed = (status === "completed");
              if (toTier) existing.tier = toTier;
              if (toType === "task") {
                const milTime = dueDate ? App.formatMilitaryTime(dueDate) : "";
                existing.time = milTime ? `@ ${milTime}` : "";
              } else if (toType === "event") {
                const evStart = document.getElementById("entityModalEventStart")?.value?.trim() || dueDate;
                const evEnd = document.getElementById("entityModalEventEnd")?.value?.trim();
                existing.time = evStart ? (App.formatEventPeriod ? App.formatEventPeriod(evStart, evEnd) : App.formatMilitaryTime(evStart)) : "";
              }
              localStorage.setItem("pettr_daily_order_" + Dashboard.selectedDate, JSON.stringify(Dashboard.dailyOrder));
              Dashboard.renderDailyOrder();
              await Dashboard.saveDailyOrder();
            }
          }
        }
        App.showToast("Changes saved successfully!");
        this.close();
        if (status === "completed" && !wasCompleted) {
          const cx = window.innerWidth * 0.5;
          const cy = window.innerHeight * 0.35;
          if (typeof TactileFX !== "undefined") {
            TactileFX.onItemToggle({ completed: true, x: cx, y: cy });
          } else if (typeof WaveCanvas !== "undefined" && WaveCanvas.pulseActivity) {
            WaveCanvas.pulseActivity({ kind: "complete", x: cx, y: cy });
          }
        }
        if (typeof Dashboard !== "undefined") {
          await Dashboard.refresh();
          const unorgModal = document.getElementById("unorganizedModal");
          if (unorgModal && unorgModal.dataset.wasOpen === "true") {
            unorgModal.dataset.wasOpen = "false";
            Dashboard.openUnorganizedModal();
          } else if (this.fromType === "unorganized" || this.fromType === "unorganised") {
            Dashboard.closeUnorganizedModal();
          }
        }
        // Refresh active views
        if (typeof Timeline !== "undefined") Timeline.refresh();
        if (typeof Mindmap !== "undefined") Mindmap.refresh();
        if (typeof Exploded !== "undefined") Exploded.refresh();
        if (typeof History !== "undefined") History.refresh();
      } else {
        App.showToast(data.detail || "Could not save item", true);
      }
    } catch (err) {
      console.error(err);
      App.showToast("Network error saving item", true);
    }
  },

  async deleteEntity() {
    const ok = await App.confirmAction({
      title: "Delete item?",
      confirmLabel: "Delete",
      danger: true
    });
    if (!ok) return;
    try {
      let endpoint = `/api/tasks/${this.fromId}`;
      if (this.fromType === "event") endpoint = `/api/events/${this.fromId}`;
      else if (this.fromType === "reminder") endpoint = `/api/reminders/${this.fromId}`;
      else if (this.fromType === "project") endpoint = `/api/projects/${this.fromId}`;
      else if (this.fromType === "unorganized" || this.fromType === "unorganised") endpoint = `/api/unorganized/${this.fromId}`;

      const res = await fetch(endpoint, { method: "DELETE" });
      if (res.ok) {
        if (typeof Dashboard !== "undefined" && Dashboard.dailyOrder) {
          Dashboard.dailyOrder = Dashboard.dailyOrder.filter(item => !(String(item.id) === String(this.fromId) && (item.type === this.fromType || (!item.type && this.fromType === 'task'))));
          localStorage.setItem("pettr_daily_order_" + Dashboard.selectedDate, JSON.stringify(Dashboard.dailyOrder));
          Dashboard.renderDailyOrder();
          await Dashboard.saveDailyOrder();
        }
        App.showToast("Item deleted.");
        this.close();
        if (typeof Dashboard !== "undefined") {
          await Dashboard.refresh();
          const unorgModal = document.getElementById("unorganizedModal");
          if (unorgModal && unorgModal.dataset.wasOpen === "true") {
            unorgModal.dataset.wasOpen = "false";
            Dashboard.openUnorganizedModal();
          } else {
            Dashboard.closeUnorganizedModal();
          }
        }
        if (typeof Timeline !== "undefined") Timeline.refresh();
        if (typeof Mindmap !== "undefined") Mindmap.refresh();
        if (typeof Exploded !== "undefined") Exploded.refresh();
        if (typeof History !== "undefined") History.refresh();
      } else {
        App.showToast("Failed to delete item.", true);
      }
    } catch (err) {
      console.error(err);
      App.showToast("Network error deleting item.", true);
    }
  }
};

// Global escape key handler to safely close entity modal
window.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    const overlay = document.getElementById("entityModalOverlay");
    if (overlay && overlay.style.display !== "none") {
      e.preventDefault();
      if (e.stopImmediatePropagation) e.stopImmediatePropagation();
      EntityModal.close();
    }
  }
});

window.EntityModal = EntityModal;
