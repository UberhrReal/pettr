/**
 * PETTR Scalable Timeline Controller (Day, Month, Year)
 * Defaults to Graphic "Line" view with expandable window cards and direct check-ins,
 * while preserving Detailed List view as an option.
 */
const Timeline = {
  currentScale: "day",
  viewMode: "unified", // "unified" (default: combined ruler spine + graphic cards above & below), or "list"
  currentYear: new Date().getFullYear(),
  currentMonth: new Date().getMonth() + 1, // 1-12
  currentDay: new Date().getDate(),
  lastHapticSlot: -1,
  currentTimeInterval: null,
  gcalStatus: null,
  gcalPopoverOpen: false,
  gcalHelpOpen: false,
  gcalSyncing: false,
  gcalModeDraft: null,
  _gcalControlsBound: false,

  async init() {
    this.bindControls();
    this.initGcalControls();
    await this.refresh();
  },

  renderProjectTag(projectName, explicitColor = null, extraStyle = "", prefix = "") {
    if (!projectName) return "";
    const rawColor = explicitColor || (typeof Dashboard !== "undefined" && Dashboard.getRawProjectColor ? Dashboard.getRawProjectColor(projectName) : "#3b82f6");
    const safeColor = (typeof App !== "undefined" && App.getAccessibleAccentColor) ? App.getAccessibleAccentColor(rawColor) : rawColor;
    const styleStr = `--tag-color:${this.escapeHtml(safeColor)};${extraStyle ? " " + extraStyle : ""}`;
    return `<span class="project-tag" data-raw-tag-color="${this.escapeHtml(rawColor)}" style="${styleStr}">${prefix}${this.escapeHtml(projectName)}</span>`;
  },

  attachWheelPanHandler(scrollContainer) {
    if (!scrollContainer) return;
    scrollContainer.style.scrollBehavior = "auto";
    scrollContainer.addEventListener("wheel", (e) => {
      if (e.ctrlKey || scrollContainer.scrollWidth <= scrollContainer.clientWidth) return;
      const unitScale = e.deltaMode === 1 ? 32 : (e.deltaMode === 2 ? scrollContainer.clientWidth : 1);
      const dx = e.deltaX * unitScale;
      const dy = e.deltaY * unitScale;

      if (Math.abs(dx) > 0 && Math.abs(dx) >= Math.abs(dy) * 0.5) {
        // Two-finger trackpad horizontal slide: exact 1:1 deltaX tracking + OS momentum
        e.preventDefault();
        scrollContainer.scrollLeft += dx;
      } else if (dy !== 0) {
        // Vertical mouse wheel / steep swipe: translate smoothly to horizontal pan
        e.preventDefault();
        scrollContainer.scrollLeft += (dy * 1.45) + dx;
      }
    }, { passive: false });
  },

  bindControls() {
    // Scale switcher (Day, Month, Year)
    document.querySelectorAll(".timeline-scale-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".timeline-scale-btn").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        this.currentScale = btn.dataset.scale;
        this.refresh();
      });
    });

    // View mode switcher (Graphic Timeline vs Detailed List)
    document.querySelectorAll(".timeline-view-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".timeline-view-btn").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        this.viewMode = btn.dataset.view;
        this.refresh();
      });
    });
  },

  async refresh() {
    try {
      let url = `/api/timeline?scale=${this.currentScale}&year=${this.currentYear}&month=${this.currentMonth}&day=${this.currentDay}`;
      if (this.currentScale === "day" && this.viewMode !== "list") {
        url += "&days_around=3";
      }
      const res = await fetch(url);
      if (!res.ok) return;
      const data = await res.json();
      this.render(data);
    } catch (err) {
      console.error("Error loading timeline:", err);
    }
  },

  navigate(direction) {
    if (this.currentScale === "day") {
      const d = new Date(this.currentYear, this.currentMonth - 1, this.currentDay + direction);
      this.currentYear = d.getFullYear();
      this.currentMonth = d.getMonth() + 1;
      this.currentDay = d.getDate();

      const targetStr = `${this.currentYear}-${String(this.currentMonth).padStart(2, "0")}-${String(this.currentDay).padStart(2, "0")}`;
      const scrollContainer = document.getElementById("unifiedTimelineScrollContainer");
      if (this.viewMode !== "list" && scrollContainer && this.loadedDays && this.loadedDays.length > 0) {
        const foundIdx = this.loadedDays.findIndex(x => x.date === targetStr);
        if (foundIdx >= 0) {
          const SLOT_WIDTH = 110;
          const DAY_WIDTH = 24 * SLOT_WIDTH;
          const now = new Date();
          const todayStr = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")}`;
          const isToday = (targetStr === todayStr);
          let targetScroll = 0;
          if (isToday) {
            const currentHourFraction = now.getHours() + (now.getMinutes() / 60);
            targetScroll = (foundIdx * DAY_WIDTH) + (currentHourFraction * SLOT_WIDTH) - (scrollContainer.clientWidth / 2);
          } else {
            // Scroll to the beginning of the requested day (00:00)
            targetScroll = foundIdx * DAY_WIDTH;
          }
          scrollContainer.scrollTo({ left: Math.max(0, targetScroll), behavior: "smooth" });
          const titleEl = document.getElementById("timelineDisplayTitle");
          if (titleEl && this.loadedDays[foundIdx]) {
            titleEl.textContent = this.loadedDays[foundIdx].display_date;
          }
          this.targetDateStr = targetStr;
          return;
        }
      }
    } else if (this.currentScale === "month") {
      this.currentMonth += direction;
      if (this.currentMonth > 12) {
        this.currentMonth = 1;
        this.currentYear++;
      } else if (this.currentMonth < 1) {
        this.currentMonth = 12;
        this.currentYear--;
      }
    } else if (this.currentScale === "year") {
      this.currentYear += direction;
    }
    this.refresh();
  },

  jumpToToday() {
    const now = new Date();
    this.currentYear = now.getFullYear();
    this.currentMonth = now.getMonth() + 1;
    this.currentDay = now.getDate();

    const todayStr = `${this.currentYear}-${String(this.currentMonth).padStart(2, "0")}-${String(this.currentDay).padStart(2, "0")}`;
    const scrollContainer = document.getElementById("unifiedTimelineScrollContainer");
    if (this.currentScale === "day" && this.viewMode !== "list" && scrollContainer && this.loadedDays && this.loadedDays.length > 0) {
      const foundIdx = this.loadedDays.findIndex(x => x.date === todayStr);
      if (foundIdx >= 0) {
        const SLOT_WIDTH = 110;
        const DAY_WIDTH = 24 * SLOT_WIDTH;
        const hour = now.getHours();
        const targetScroll = (foundIdx * DAY_WIDTH) + (hour * SLOT_WIDTH) - (scrollContainer.clientWidth / 2);
        scrollContainer.scrollTo({ left: Math.max(0, targetScroll), behavior: "smooth" });
        const titleEl = document.getElementById("timelineDisplayTitle");
        if (titleEl && this.loadedDays[foundIdx]) {
          titleEl.textContent = this.loadedDays[foundIdx].display_date;
        }
        this.targetDateStr = todayStr;
        return;
      }
    }
    this.refresh();
  },

  render(data) {
    const container = document.getElementById("timelineContentContainer");
    const titleEl = document.getElementById("timelineDisplayTitle");
    container.innerHTML = "";
    if (this.currentTimeInterval) {
      clearInterval(this.currentTimeInterval);
      this.currentTimeInterval = null;
    }

    if (this.currentScale === "month") {
      if (titleEl) titleEl.textContent = `${data.month_name} ${data.year}`;
      this.renderMonthScale(container, data);
    } else if (this.currentScale === "year") {
      if (titleEl) titleEl.textContent = `Year ${data.year}`;
      this.renderYearScale(container, data);
    } else if (this.viewMode === "list") {
      if (titleEl) titleEl.textContent = data.display_date || "Today";
      this.renderDayScaleList(container, data);
    } else {
      // Graphic multi-day timeline
      if (data.days && data.days.length > 0) {
        this.renderInfiniteDays(container, data.days, data.target_date);
      } else {
        this.renderDayScaleUnified(container, data);
      }
    }
  },

  /* Unified Graphic Timeline (Merged Ruler Spine + Cards Above & Below) */
  renderDayScaleUnified(container, data) {
    if (this.currentTimeInterval) {
      clearInterval(this.currentTimeInterval);
      this.currentTimeInterval = null;
    }

    const scrollContainer = document.createElement("div");
    scrollContainer.className = "unified-timeline-container";
    scrollContainer.id = "unifiedTimelineScrollContainer";

    const track = document.createElement("div");
    track.className = "unified-timeline-track";
    track.id = "unifiedTimelineTrack";

    const SLOT_WIDTH = 110;
    const TOTAL_HOURS = 24;
    const TOTAL_WIDTH = TOTAL_HOURS * SLOT_WIDTH;
    const SPINE_TOP = 250;
    const SPINE_HEIGHT = 40;
    const CARD_WIDTH = 220;
    const CARD_HEIGHT = 76;

    // 1. Central Ruler Axis Spine
    const spine = document.createElement("div");
    spine.className = "unified-timeline-axis";
    spine.style.top = `${SPINE_TOP}px`;
    spine.style.height = `${SPINE_HEIGHT}px`;
    spine.style.width = `${TOTAL_WIDTH}px`;

    for (let h = 0; h < TOTAL_HOURS; h++) {
      const slot = document.createElement("div");
      slot.className = "unified-hour-slot";
      slot.style.left = `${h * SLOT_WIDTH}px`;
      slot.style.width = `${SLOT_WIDTH}px`;
      const hourStr = `${String(h).padStart(2, '0')}:00`;
      slot.innerHTML = `
        <span class="unified-hour-label">${hourStr}</span>
        <div class="unified-subtick quarter" title="${h}:15"></div>
        <div class="unified-subtick half" title="${h}:30"></div>
        <div class="unified-subtick three-quarter" title="${h}:45"></div>
      `;
      spine.appendChild(slot);
    }
    track.appendChild(spine);

    // 2. Real-time Live Glowing Vertical Time Beam (if today)
    const now = new Date();
    const isToday = (this.currentYear === now.getFullYear() &&
                     this.currentMonth === (now.getMonth() + 1) &&
                     this.currentDay === now.getDate());

    const isPast = (() => {
      const todayDate = new Date(now.getFullYear(), now.getMonth(), now.getDate());
      const selected = new Date(this.currentYear, this.currentMonth - 1, this.currentDay);
      return selected < todayDate;
    })();

    const isFuture = (() => {
      const todayDate = new Date(now.getFullYear(), now.getMonth(), now.getDate());
      const selected = new Date(this.currentYear, this.currentMonth - 1, this.currentDay);
      return selected > todayDate;
    })();

    if (isToday) {
      const timeLine = document.createElement("div");
      timeLine.className = "unified-time-line";
      timeLine.id = "unifiedTimeLine";

      const updatePosition = () => {
        const liveNow = new Date();
        const mins = liveNow.getHours() * 60 + liveNow.getMinutes();
        const leftPx = (mins / 60) * SLOT_WIDTH;
        timeLine.style.left = `${leftPx}px`;
        const badge = timeLine.querySelector(".unified-time-badge");
        if (badge) {
          const hh = String(liveNow.getHours()).padStart(2, "0");
          const mm = String(liveNow.getMinutes()).padStart(2, "0");
          badge.textContent = `⚡ ${hh}:${mm}`;
        }
      };

      const initialMins = now.getHours() * 60 + now.getMinutes();
      timeLine.style.left = `${(initialMins / 60) * SLOT_WIDTH}px`;
      const hh = String(now.getHours()).padStart(2, "0");
      const mm = String(now.getMinutes()).padStart(2, "0");
      timeLine.innerHTML = `<span class="unified-time-badge" style="top: ${SPINE_TOP - 14}px;">⚡ ${hh}:${mm}</span>`;
      track.appendChild(timeLine);

      this.currentTimeInterval = setInterval(updatePosition, 30000);
    }

    // 3. Extract and Sort All Items
    const items = [];
    for (let h = 0; h < TOTAL_HOURS; h++) {
      const slot = data.hours[h];
      if (!slot) continue;

      (slot.events || []).forEach(e => {
        let mins = h * 60;
        if (e.start_time) {
          const m = String(e.start_time).match(/(\d{1,2}):(\d{2})/);
          if (m) mins = parseInt(m[1], 10) * 60 + parseInt(m[2], 10);
        }
        items.push({ type: "event", data: e, minutes: mins, preferred: "above" });
      });

      (slot.tasks || []).forEach(t => {
        let mins = h * 60;
        const dStr = t.due_date_military || t.due_date;
        if (dStr) {
          const m = String(dStr).match(/(\d{1,2}):(\d{2})/);
          if (m) mins = parseInt(m[1], 10) * 60 + parseInt(m[2], 10);
        }
        items.push({
          type: "task",
          data: t,
          minutes: mins,
          preferred: t.tier === "focus" ? "above" : "below"
        });
      });
    }

    items.sort((a, b) => a.minutes - b.minutes);

    // 4. Staggered Lane Allocation (Zero-Overlap Algorithm)
    // Lanes definitions:
    // A2: Above far:   top = 45px
    // A1: Above close: top = 145px
    // B1: Below close: top = 315px
    // B2: Below far:   top = 415px
    const laneConfigs = {
      A2: { top: 45, isAbove: true },
      A1: { top: 145, isAbove: true },
      B1: { top: 315, isAbove: false },
      B2: { top: 415, isAbove: false }
    };
    const occupiedX = { A1: -999, A2: -999, B1: -999, B2: -999 };

    items.forEach((item, idx) => {
      const rankStr = String(idx + 1).padStart(2, "0");
      const idealX = (item.minutes / 60) * SLOT_WIDTH;
      let cardLeft = Math.max(10, Math.min(TOTAL_WIDTH - CARD_WIDTH - 10, idealX - (CARD_WIDTH / 2)));

      // Pick lane
      const checkOrder = item.preferred === "above" 
        ? ["A1", "A2", "B1", "B2"] 
        : ["B1", "B2", "A1", "A2"];

      let chosenLane = checkOrder[0];
      for (const lane of checkOrder) {
        if (cardLeft >= occupiedX[lane] + 12) {
          chosenLane = lane;
          break;
        }
      }

      // If collision in all, pick lane with min occupiedX and push cardLeft
      if (cardLeft < occupiedX[chosenLane] + 12) {
        let bestLane = checkOrder[0];
        let minOcc = occupiedX[bestLane];
        for (const lane of checkOrder) {
          if (occupiedX[lane] < minOcc) {
            minOcc = occupiedX[lane];
            bestLane = lane;
          }
        }
        chosenLane = bestLane;
        cardLeft = Math.max(cardLeft, occupiedX[chosenLane] + 12);
      }

      occupiedX[chosenLane] = cardLeft + CARD_WIDTH;

      const conf = laneConfigs[chosenLane];
      const cardTop = conf.top;
      const isAbove = conf.isAbove;

      // Vertical connector stem line
      const stem = document.createElement("div");
      stem.className = `timeline-stem-line ${isAbove ? 'stem-above' : 'stem-below'} type-${item.type}`;
      stem.style.left = `${idealX}px`;
      if (isAbove) {
        stem.style.top = `${cardTop + CARD_HEIGHT}px`;
        stem.style.height = `${SPINE_TOP - (cardTop + CARD_HEIGHT) + 2}px`;
      } else {
        stem.style.top = `${SPINE_TOP + SPINE_HEIGHT - 2}px`;
        stem.style.height = `${cardTop - (SPINE_TOP + SPINE_HEIGHT) + 2}px`;
      }
      track.appendChild(stem);

      // Spine Anchor Node
      const node = document.createElement("div");
      node.className = `timeline-spine-node node-${item.type} ${item.type === 'task' ? item.data.tier : ''}`;
      node.style.left = `${idealX}px`;
      node.style.top = `${SPINE_TOP + (SPINE_HEIGHT / 2) - 6}px`;
      node.title = `${App.formatMilitaryTime(item.minutes)} · #${rankStr} ${item.data.title}`;
      track.appendChild(node);

      // Timeline Card
      const card = document.createElement("div");
      card.className = `unified-timeline-card ${isAbove ? 'card-above' : 'card-below'} type-${item.type} ${isPast ? 'is-locked' : ''}`;
      card.style.left = `${cardLeft}px`;
      card.style.top = `${cardTop}px`;
      card.style.width = `${CARD_WIDTH}px`;

      if (item.type === "event") {
        const e = item.data;
        const timePart = e.start_time ? (App.formatEventPeriod ? App.formatEventPeriod(e.start_time, e.end_time) : App.formatMilitaryTime(e.start_time)) : "All Day";
        card.innerHTML = `
          <div class="ut-card-header">
            <div style="display:flex; align-items:center; gap:5px;">
              <span class="priority-num-badge" title="Priority rank #${idx + 1}">${rankStr}</span>
              <span class="ut-time-tag">📅 ${timePart}</span>
              ${this.renderEventSourceBadge(e)}
            </div>
            ${this.renderProjectTag(e.project_name, e.project_color, "font-size:9.5px; padding:1px 6px;")}
          </div>
          <div class="ut-card-title">${this.escapeHtml(e.title)}</div>
        `;
        card.addEventListener("click", () => {
          if (!isPast) EntityModal.open("event", e.id);
        });
      } else {
        const t = item.data;
        const isDone = t.status === "completed";
        if (isDone) card.classList.add("completed");

        const timePart = t.due_date_military ? App.formatMilitaryTime(t.due_date_military) : (t.due_date ? App.formatMilitaryTime(t.due_date) : "Today");
        const isTimeSensitive = Boolean(t.is_time_sensitive);
        const isOverdue = !isDone && t.urgency && (t.urgency.label === "Overdue" || t.urgency.level === "overdue");
        const badgeHtml = isDone
          ? ''
          : (isTimeSensitive
            ? `<span class="time-sensitive-badge" style="font-size:9px; padding:1px 5px;">⚡ TIME SENSITIVE</span>`
            : (isOverdue ? `<span class="urgency-badge overdue" style="font-size:9px; padding:1px 5px;">Overdue</span>` : ''));

        let cbDisabled = "";
        let cbTitle = "Check into task";
        if (isPast) {
          cbDisabled = "disabled";
          cbTitle = "Locked archive (past date)";
        } else if (isFuture) {
          cbDisabled = "disabled";
          cbTitle = "Cannot complete future tasks before date";
        }

        card.innerHTML = `
          <div class="ut-card-header">
            <div style="display:flex; align-items:center; gap:5px;">
              <span class="priority-num-badge" title="Priority rank #${idx + 1}">${rankStr}</span>
              <span class="ut-time-tag">${t.tier === 'focus' ? '🎯' : '⚡'} ${timePart}</span>
            </div>
            ${badgeHtml}
          </div>
          <div class="ut-card-body">
            <input type="checkbox" class="task-checkbox" ${isDone ? "checked" : ""} ${cbDisabled}
                   onclick="event.stopPropagation()"
                   onchange="Timeline.checkIntoTask(${t.id}, this.checked)" title="${cbTitle}">
            <div class="ut-card-title" style="${isDone ? 'text-decoration: line-through; color: var(--text-dim);' : ''}">
              ${this.escapeHtml(t.title)}
            </div>
          </div>
          ${t.project_name ? `<div class="ut-card-footer">${this.renderProjectTag(t.project_name, t.project_color, "font-size:9.5px; padding:1px 5px;", "📁 ")}</div>` : ''}
        `;

        card.addEventListener("click", (evt) => {
          if (evt.target.type !== "checkbox" && !isPast) {
            EntityModal.open("task", t.id);
          }
        });
      }

      track.appendChild(card);
    });

    scrollContainer.appendChild(track);
    container.appendChild(scrollContainer);

    // 5. Desktop Horizontal Drag-to-Scroll & Mousewheel interaction
    let isDown = false;
    let startX = 0;
    let scrollStart = 0;

    scrollContainer.addEventListener("mousedown", (e) => {
      if (e.target.closest(".unified-timeline-card")) return;
      isDown = true;
      startX = e.pageX - scrollContainer.offsetLeft;
      scrollStart = scrollContainer.scrollLeft;
      scrollContainer.classList.add("dragging");
    });

    window.addEventListener("mouseup", () => {
      isDown = false;
      scrollContainer.classList.remove("dragging");
    });

    scrollContainer.addEventListener("mousemove", (e) => {
      if (!isDown) return;
      e.preventDefault();
      const x = e.pageX - scrollContainer.offsetLeft;
      const walk = (x - startX) * 1.5;
      scrollContainer.scrollLeft = scrollStart - walk;
    });

    // Support smooth two-finger trackpad horizontal slides and mouse-wheel horizontal panning
    this.attachWheelPanHandler(scrollContainer);

    // Ratchet haptic vibration on scrolling across hour slots
    scrollContainer.addEventListener("scroll", () => {
      const currentSlot = Math.floor(scrollContainer.scrollLeft / SLOT_WIDTH);
      if (currentSlot !== this.lastHapticSlot) {
        this.lastHapticSlot = currentSlot;
        App.haptic("light");
      }
    }, { passive: true });

    // Auto-scroll: center on current time (if today) or 00:00 (beginning of day)
    scrollContainer.style.scrollBehavior = "auto";
    let targetScroll = 0;
    if (isToday) {
      const curMins = now.getHours() * 60 + now.getMinutes();
      targetScroll = Math.max(0, (curMins / 60) * SLOT_WIDTH - scrollContainer.clientWidth / 2);
    } else {
      targetScroll = 0;
    }
    scrollContainer.scrollLeft = targetScroll;
    requestAnimationFrame(() => {
      scrollContainer.scrollLeft = targetScroll;
      setTimeout(() => {
        scrollContainer.style.scrollBehavior = "";
      }, 50);
    });
  },

  shiftDateStr(dateStr, offsetDays) {
    const [y, m, d] = dateStr.split("-").map(Number);
    const dt = new Date(y, m - 1, d + offsetDays);
    const yy = dt.getFullYear();
    const mm = String(dt.getMonth() + 1).padStart(2, "0");
    const dd = String(dt.getDate()).padStart(2, "0");
    return `${yy}-${mm}-${dd}`;
  },

  /* Infinite Graphic Multi-Day Timeline with Glowing Boundaries & Milestone Badges */
  renderInfiniteDays(container, days, targetDateStr) {
    if (this.currentTimeInterval) {
      clearInterval(this.currentTimeInterval);
      this.currentTimeInterval = null;
    }

    // Always clear the container before rendering a fresh instance.
    // Without this, every call from the scroll edge handler appends a
    // second (or third…) scrollContainer on top of the existing one.
    container.innerHTML = "";

    this.loadedDays = [...days];
    this.targetDateStr = targetDateStr;

    const scrollContainer = document.createElement("div");
    scrollContainer.className = "unified-timeline-container";
    scrollContainer.id = "unifiedTimelineScrollContainer";

    const track = document.createElement("div");
    track.className = "unified-timeline-track";
    track.id = "unifiedTimelineTrack";

    const SLOT_WIDTH = 110;
    const TOTAL_HOURS = 24;
    const DAY_WIDTH = TOTAL_HOURS * SLOT_WIDTH;
    const SPINE_TOP = 250;
    const SPINE_HEIGHT = 40;
    const CARD_WIDTH = 220;
    const CARD_HEIGHT = 76;

    const laneConfigs = {
      A2: { top: 45, isAbove: true },
      A1: { top: 145, isAbove: true },
      B1: { top: 315, isAbove: false },
      B2: { top: 415, isAbove: false }
    };

    const now = new Date();
    const todayDate = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    const todayStr = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")}`;

    track.style.width = `${this.loadedDays.length * DAY_WIDTH}px`;

    this.loadedDays.forEach((dayData, dIdx) => {
      const dayStartX = dIdx * DAY_WIDTH;
      const dayDate = new Date(dayData.year, dayData.month - 1, dayData.day);
      const isToday = (dayData.date === todayStr);
      const isPast = (dayDate < todayDate);
      const isFuture = (dayDate > todayDate);

      // 1. Glowing Vertical Day Milestone Separator Line
      const sep = document.createElement("div");
      sep.className = "timeline-day-separator";
      sep.style.left = `${dayStartX}px`;
      track.appendChild(sep);

      // 2. Day Milestone Badge
      const badge = document.createElement("div");
      badge.className = "timeline-day-milestone-badge";
      badge.style.left = `${dayStartX + 120}px`;
      badge.textContent = `✦ ${dayData.display_date} ✦`;
      badge.title = "Click to jump view to this day";
      badge.addEventListener("click", () => {
        let targetLeft = dayStartX;
        if (isToday) {
          const curHourFraction = now.getHours() + (now.getMinutes() / 60);
          targetLeft = dayStartX + (curHourFraction * SLOT_WIDTH) - (scrollContainer.clientWidth / 2);
        }
        scrollContainer.scrollTo({ left: Math.max(0, targetLeft), behavior: "smooth" });
      });
      track.appendChild(badge);

      // 3. Central Axis Spine for this day
      const spine = document.createElement("div");
      spine.className = "unified-timeline-axis";
      spine.style.top = `${SPINE_TOP}px`;
      spine.style.height = `${SPINE_HEIGHT}px`;
      spine.style.left = `${dayStartX}px`;
      spine.style.width = `${DAY_WIDTH}px`;

      for (let h = 0; h < TOTAL_HOURS; h++) {
        const slot = document.createElement("div");
        slot.className = "unified-hour-slot";
        slot.style.left = `${h * SLOT_WIDTH}px`;
        slot.style.width = `${SLOT_WIDTH}px`;
        const hourStr = `${String(h).padStart(2, '0')}:00`;
        slot.innerHTML = `
          <span class="unified-hour-label">${hourStr}</span>
          <div class="unified-subtick quarter"></div>
          <div class="unified-subtick half"></div>
          <div class="unified-subtick three-quarter"></div>
        `;
        spine.appendChild(slot);
      }
      track.appendChild(spine);

      // 4. Real-time Live Glowing Vertical Time Beam (if today)
      if (isToday) {
        const timeLine = document.createElement("div");
        timeLine.className = "unified-time-line";
        const initialMins = now.getHours() * 60 + now.getMinutes();
        timeLine.style.left = `${dayStartX + (initialMins / 60) * SLOT_WIDTH}px`;
        const hh = String(now.getHours()).padStart(2, "0");
        const mm = String(now.getMinutes()).padStart(2, "0");
        timeLine.innerHTML = `<span class="unified-time-badge" style="top: ${SPINE_TOP - 14}px;">⚡ ${hh}:${mm}</span>`;
        track.appendChild(timeLine);

        const updateLive = () => {
          const liveNow = new Date();
          const mins = liveNow.getHours() * 60 + liveNow.getMinutes();
          timeLine.style.left = `${dayStartX + (mins / 60) * SLOT_WIDTH}px`;
          const b = timeLine.querySelector(".unified-time-badge");
          if (b) {
            b.textContent = `⚡ ${String(liveNow.getHours()).padStart(2, "0")}:${String(liveNow.getMinutes()).padStart(2, "0")}`;
          }
        };
        this.currentTimeInterval = setInterval(updateLive, 30000);
      }

      // 5. Day items (events & tasks)
      const items = [];
      for (let h = 0; h < TOTAL_HOURS; h++) {
        const slot = (dayData.hours || {})[h];
        if (!slot) continue;
        (slot.events || []).forEach(e => {
          let mins = h * 60;
          if (e.start_time) {
            const m = String(e.start_time).match(/(\d{1,2}):(\d{2})/);
            if (m) mins = parseInt(m[1], 10) * 60 + parseInt(m[2], 10);
          }
          items.push({ type: "event", data: e, minutes: mins, preferred: "above" });
        });
        (slot.tasks || []).forEach(t => {
          let mins = h * 60;
          const dStr = t.due_date_military || t.due_date;
          if (dStr) {
            const m = String(dStr).match(/(\d{1,2}):(\d{2})/);
            if (m) mins = parseInt(m[1], 10) * 60 + parseInt(m[2], 10);
          }
          items.push({
            type: "task",
            data: t,
            minutes: mins,
            preferred: t.tier === "focus" ? "above" : "below"
          });
        });
      }

      items.sort((a, b) => a.minutes - b.minutes);

      const occupiedX = { A1: -999, A2: -999, B1: -999, B2: -999 };
      items.forEach((item, idx) => {
        const rankStr = String(idx + 1).padStart(2, "0");
        const idealX = dayStartX + (item.minutes / 60) * SLOT_WIDTH;
        let cardLeft = Math.max(dayStartX + 10, Math.min(dayStartX + DAY_WIDTH - CARD_WIDTH - 10, idealX - (CARD_WIDTH / 2)));

        const checkOrder = item.preferred === "above" ? ["A1", "A2", "B1", "B2"] : ["B1", "B2", "A1", "A2"];
        let chosenLane = checkOrder[0];
        for (const lane of checkOrder) {
          if (cardLeft >= occupiedX[lane] + 12) {
            chosenLane = lane;
            break;
          }
        }
        if (cardLeft < occupiedX[chosenLane] + 12) {
          let bestLane = checkOrder[0];
          let minOcc = occupiedX[bestLane];
          for (const lane of checkOrder) {
            if (occupiedX[lane] < minOcc) {
              minOcc = occupiedX[lane];
              bestLane = lane;
            }
          }
          chosenLane = bestLane;
          cardLeft = Math.max(cardLeft, occupiedX[chosenLane] + 12);
        }
        occupiedX[chosenLane] = cardLeft + CARD_WIDTH;

        const conf = laneConfigs[chosenLane];
        const cardTop = conf.top;
        const isAbove = conf.isAbove;

        // Connector stem
        const stem = document.createElement("div");
        stem.className = `timeline-stem-line ${isAbove ? 'stem-above' : 'stem-below'} type-${item.type}`;
        stem.style.left = `${idealX}px`;
        if (isAbove) {
          stem.style.top = `${cardTop + CARD_HEIGHT}px`;
          stem.style.height = `${SPINE_TOP - (cardTop + CARD_HEIGHT) + 2}px`;
        } else {
          stem.style.top = `${SPINE_TOP + SPINE_HEIGHT - 2}px`;
          stem.style.height = `${cardTop - (SPINE_TOP + SPINE_HEIGHT) + 2}px`;
        }
        track.appendChild(stem);

        // Spine Anchor Node
        const node = document.createElement("div");
        node.className = `timeline-spine-node node-${item.type} ${item.type === 'task' ? item.data.tier : ''}`;
        node.style.left = `${idealX}px`;
        node.style.top = `${SPINE_TOP + (SPINE_HEIGHT / 2) - 6}px`;
        node.title = `${App.formatMilitaryTime(item.minutes)} · #${rankStr} ${item.data.title}`;
        track.appendChild(node);

        // Card
        const card = document.createElement("div");
        card.className = `unified-timeline-card ${isAbove ? 'card-above' : 'card-below'} type-${item.type} ${isPast ? 'is-locked' : ''}`;
        card.style.left = `${cardLeft}px`;
        card.style.top = `${cardTop}px`;
        card.style.width = `${CARD_WIDTH}px`;

        if (item.type === "event") {
          const e = item.data;
          const timePart = e.start_time ? (App.formatEventPeriod ? App.formatEventPeriod(e.start_time, e.end_time) : App.formatMilitaryTime(e.start_time)) : "All Day";
          card.innerHTML = `
            <div class="ut-card-header">
              <div style="display:flex; align-items:center; gap:5px;">
                <span class="priority-num-badge" title="Priority rank #${idx + 1}">${rankStr}</span>
                <span class="ut-time-tag">📅 ${timePart}</span>
                ${this.renderEventSourceBadge(e)}
              </div>
              ${this.renderProjectTag(e.project_name, e.project_color, "font-size:9.5px; padding:1px 6px;")}
            </div>
            <div class="ut-card-title">${this.escapeHtml(e.title)}</div>
          `;
          card.addEventListener("click", () => {
            if (!isPast) EntityModal.open("event", e.id);
          });
        } else {
          const t = item.data;
          const isDone = t.status === "completed";
          if (isDone) card.classList.add("completed");
          const timePart = t.due_date_military ? App.formatMilitaryTime(t.due_date_military) : (t.due_date ? App.formatMilitaryTime(t.due_date) : "Today");
          const isTimeSensitive = Boolean(t.is_time_sensitive);
          const isOverdue = !isDone && t.urgency && (t.urgency.label === "Overdue" || t.urgency.level === "overdue");
          const badgeHtml = isDone
            ? ''
            : (isTimeSensitive
              ? `<span class="time-sensitive-badge" style="font-size:9px; padding:1px 5px;">⚡ TIME SENSITIVE</span>`
              : (isOverdue ? `<span class="urgency-badge overdue" style="font-size:9px; padding:1px 5px;">Overdue</span>` : ''));

          let cbDisabled = (isPast || isFuture) ? "disabled" : "";
          let cbTitle = isPast ? "Locked archive (past date)" : (isFuture ? "Future date (locked)" : "Check into task");

          card.innerHTML = `
            <div class="ut-card-header">
              <div style="display:flex; align-items:center; gap:5px;">
                <span class="priority-num-badge" title="Priority rank #${idx + 1}">${rankStr}</span>
                <span class="ut-time-tag">${t.tier === 'focus' ? '🎯' : '⚡'} ${timePart}</span>
              </div>
              ${badgeHtml}
            </div>
            <div class="ut-card-body">
              <input type="checkbox" class="task-checkbox" ${isDone ? "checked" : ""} ${cbDisabled}
                     onclick="event.stopPropagation()"
                     onchange="Timeline.checkIntoTask(${t.id}, this.checked)" title="${cbTitle}">
              <div class="ut-card-title" style="${isDone ? 'text-decoration: line-through; color: var(--text-dim);' : ''}">
                ${this.escapeHtml(t.title)}
              </div>
            </div>
            ${t.project_name ? `<div class="ut-card-footer">${this.renderProjectTag(t.project_name, t.project_color, "font-size:9.5px; padding:1px 5px;", "📁 ")}</div>` : ''}
          `;
          card.addEventListener("click", (evt) => {
            if (evt.target.type !== "checkbox" && !isPast) {
              EntityModal.open("task", t.id);
            }
          });
        }
        track.appendChild(card);
      });
    });

    // Final boundary line at end of track
    const finalSep = document.createElement("div");
    finalSep.className = "timeline-day-separator";
    finalSep.style.left = `${this.loadedDays.length * DAY_WIDTH}px`;
    track.appendChild(finalSep);

    scrollContainer.appendChild(track);
    container.appendChild(scrollContainer);

    // Initial center positioning
    const targetIdx = this.loadedDays.findIndex(d => d.date === targetDateStr);
    const initialDayIdx = targetIdx >= 0 ? targetIdx : Math.floor(this.loadedDays.length / 2);
    const initialDay = this.loadedDays[initialDayIdx];
    const isTargetToday = (initialDay && initialDay.date === todayStr);
    let initialScroll = 0;
    if (isTargetToday) {
      const initialHourFraction = now.getHours() + (now.getMinutes() / 60);
      const targetPosition = (initialDayIdx * DAY_WIDTH) + (initialHourFraction * SLOT_WIDTH);
      initialScroll = targetPosition - (scrollContainer.clientWidth / 2);
    } else {
      // Bring view directly to the beginning of the requested day (00:00)
      initialScroll = initialDayIdx * DAY_WIDTH;
    }

    scrollContainer.style.scrollBehavior = "auto";
    const initialCenter = Math.max(0, initialScroll);
    scrollContainer.scrollLeft = initialCenter;
    requestAnimationFrame(() => {
      scrollContainer.scrollLeft = initialCenter;
    });

    // Scroll listener for dynamic title
    let scrollRaf = null;
    scrollContainer.addEventListener("scroll", () => {
      if (scrollRaf) cancelAnimationFrame(scrollRaf);
      scrollRaf = requestAnimationFrame(() => {
        const centerPx = scrollContainer.scrollLeft + (scrollContainer.clientWidth / 2);
        const currIdx = Math.max(0, Math.min(this.loadedDays.length - 1, Math.floor(centerPx / DAY_WIDTH)));
        const currDay = this.loadedDays[currIdx];
        if (currDay) {
          const titleEl = document.getElementById("timelineDisplayTitle");
          if (titleEl) titleEl.textContent = currDay.display_date;
        }
      });
    });

    // Horizontal drag-to-scroll
    let isDown = false;
    let startX = 0;
    let scrollStart = 0;
    scrollContainer.addEventListener("mousedown", (e) => {
      if (e.target.closest(".unified-timeline-card") || e.target.closest(".timeline-day-milestone-badge")) return;
      isDown = true;
      scrollContainer.classList.add("dragging");
      startX = e.pageX - scrollContainer.offsetLeft;
      scrollStart = scrollContainer.scrollLeft;
    });
    window.addEventListener("mouseup", () => {
      if (isDown) {
        isDown = false;
        scrollContainer.classList.remove("dragging");
      }
    });
    window.addEventListener("mousemove", (e) => {
      if (!isDown) return;
      e.preventDefault();
      const x = e.pageX - scrollContainer.offsetLeft;
      const walk = (x - startX) * 1.5;
      scrollContainer.scrollLeft = scrollStart - walk;
    });

    // Smooth trackpad two-finger horizontal panning and mouse-wheel horizontal navigation
    this.attachWheelPanHandler(scrollContainer);
  },

  async checkIntoTask(taskId, isCompleted) {
    try {
      await fetch(`/api/tasks/${taskId}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status: isCompleted ? "completed" : "pending" })
      });
      App.showToast(isCompleted ? "Task completed!" : "Task marked active");
      if (isCompleted) {
        const cx = window.innerWidth * 0.5;
        const cy = window.innerHeight * 0.35;
        if (typeof TactileFX !== "undefined") {
          TactileFX.onItemToggle({ completed: true, x: cx, y: cy });
        } else if (typeof WaveCanvas !== "undefined" && WaveCanvas.pulseActivity) {
          WaveCanvas.pulseActivity({ kind: "complete", x: cx, y: cy });
        }
      }
      await this.refresh();
      await Dashboard.refresh();
    } catch (err) {
      console.error(err);
    }
  },

  /* Detailed List Timeline View */
  renderDayScaleList(container, data) {
    const wrapper = document.createElement("div");
    wrapper.style.display = "flex";
    wrapper.style.flexDirection = "column";
    wrapper.style.gap = "8px";

    for (let h = 0; h < 24; h++) {
      const slot = data.hours[h];
      const hasItems = slot.tasks.length > 0 || slot.events.length > 0;
      const hourStr = `${h.toString().padStart(2, '0')}:00`;

      if (!hasItems && (h < 7 || h > 23)) continue;

      const row = document.createElement("div");
      row.className = `tl-detail-hour-row ${hasItems ? 'has-items' : 'is-clear'}`;

      const timeLabel = `<span class="tl-detail-time">${hourStr}</span>`;
      
      let itemsHtml = '<span class="tl-detail-clear-label">Clear</span>';
      if (hasItems) {
        const resolveTagColors = (projName, explicitColor) => {
          const rawColor = explicitColor || (typeof Dashboard !== "undefined" && Dashboard.getRawProjectColor ? Dashboard.getRawProjectColor(projName) : "#3b82f6");
          const safeColor = (typeof App !== "undefined" && App.getAccessibleAccentColor) ? App.getAccessibleAccentColor(rawColor) : rawColor;
          return { rawColor, safeColor };
        };
        itemsHtml = `
          <div class="tl-detail-items">
            ${slot.events.map(e => {
              const tc = e.project_name ? resolveTagColors(e.project_name, e.project_color) : null;
              return `
                <div class="tl-detail-card is-event" onclick="EntityModal.open('event', ${e.id})">
                  <div class="tl-detail-title">📅 ${this.escapeHtml(e.title)} ${this.renderEventSourceBadge(e)}</div>
                  ${e.project_name ? `<div class="tl-detail-meta"><span class="project-tag" data-raw-tag-color="${this.escapeHtml(tc.rawColor)}" style="--tag-color:${this.escapeHtml(tc.safeColor)};">${this.escapeHtml(e.project_name)}</span></div>` : ''}
                </div>
              `;
            }).join('')}
            ${slot.tasks.map(t => {
              const tc = t.project_name ? resolveTagColors(t.project_name, t.project_color) : null;
              const statusBadge = (t.status === 'completed' || t.completed)
                ? `<span class="urgency-badge completed" style="font-size:9.5px; padding:1px 6px; background:rgba(52,211,153,0.12);color:var(--accent-green);border-color:rgba(52,211,153,0.3);">✓ Done</span>`
                : (t.is_time_sensitive
                  ? `<span class="time-sensitive-badge" style="font-size:9.5px; padding:1px 6px;">⚡ TIME SENSITIVE</span>`
                  : (t.urgency && t.urgency.label === 'Overdue' ? `<span class="urgency-badge overdue" style="font-size:9.5px; padding:1px 6px;">Overdue</span>` : ''));
              const hasMeta = Boolean(t.project_name || statusBadge);
              return `
                <div class="tl-detail-card is-task ${t.status === 'completed' ? 'completed' : ''}" onclick="EntityModal.open('task', ${t.id})">
                  <div class="tl-detail-title" style="${t.status === 'completed' ? 'text-decoration: line-through; color: var(--text-muted);' : ''}">
                    ${t.tier === 'focus' ? '🎯' : '⚡'} ${this.escapeHtml(t.title)}
                  </div>
                  ${hasMeta ? `
                    <div class="tl-detail-meta">
                      ${t.project_name ? `<span class="project-tag" data-raw-tag-color="${this.escapeHtml(tc.rawColor)}" style="--tag-color:${this.escapeHtml(tc.safeColor)};">${this.escapeHtml(t.project_name)}</span>` : ''}
                      ${statusBadge}
                    </div>
                  ` : ''}
                </div>
              `;
            }).join('')}
          </div>
        `;
      }

      row.innerHTML = timeLabel + itemsHtml;
      wrapper.appendChild(row);
    }
    container.appendChild(wrapper);
  },

  renderMonthScale(container, data) {
    const grid = document.createElement("div");
    grid.style.display = "grid";
    grid.style.gridTemplateColumns = "repeat(7, 1fr)";
    grid.style.gap = "8px";

    const dayNames = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
    dayNames.forEach(d => {
      const header = document.createElement("div");
      header.style.textAlign = "center";
      header.style.fontSize = "12px";
      header.style.fontWeight = "700";
      header.style.color = "var(--text-muted)";
      header.style.padding = "6px 0";
      header.textContent = d;
      grid.appendChild(header);
    });

    for (let i = 0; i < data.start_weekday; i++) {
      const blank = document.createElement("div");
      blank.style.opacity = "0.2";
      grid.appendChild(blank);
    }

    data.days.forEach(d => {
      const cell = document.createElement("div");
      const isToday = d.date === new Date().toISOString().split("T")[0];
      cell.style.background = isToday ? "var(--bg-tertiary)" : "var(--bg-card)";
      cell.style.border = isToday ? "2px solid var(--text-main)" : "1px solid var(--card-border)";
      cell.style.borderRadius = "8px";
      cell.style.padding = "8px";
      cell.style.minHeight = "80px";
      cell.style.cursor = "pointer";
      cell.style.display = "flex";
      cell.style.flexDirection = "column";
      cell.style.justifyContent = "space-between";
      cell.style.transition = "border-color 0.15s ease, transform 0.1s ease";

      cell.onmouseover = () => cell.style.borderColor = "var(--text-main)";
      cell.onmouseout = () => {
        if (!isToday) cell.style.borderColor = "var(--card-border)";
      };

      cell.onclick = () => {
        this.currentScale = "day";
        this.currentDay = d.day;
        document.querySelectorAll(".timeline-scale-btn").forEach(b => b.classList.remove("active"));
        document.querySelector('.timeline-scale-btn[data-scale="day"]').classList.add("active");
        this.refresh();
      };

      let badgeHtml = "";
      if (d.has_urgent) {
        badgeHtml = '<span style="width: 8px; height: 8px; border-radius: 50%; background: var(--urgent-orange); display: inline-block;"></span>';
      } else if (d.has_normal) {
        badgeHtml = '<span style="width: 8px; height: 8px; border-radius: 50%; background: var(--normal-green); display: inline-block;"></span>';
      }

      cell.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <span style="font-weight: 700; font-size: 13px;">${d.day}</span>
          ${badgeHtml}
        </div>
        <div style="font-size: 11px; color: var(--text-muted); margin-top: 4px;">
          ${d.task_count > 0 ? `<span>${d.task_count} tasks</span>` : ''}
          ${d.event_count > 0 ? `<div>${d.event_count} events</div>` : ''}
        </div>
      `;
      grid.appendChild(cell);
    });

    container.appendChild(grid);
  },

  renderYearScale(container, data) {
    const grid = document.createElement("div");
    grid.style.display = "grid";
    grid.style.gridTemplateColumns = "repeat(auto-fill, minmax(220px, 1fr))";
    grid.style.gap = "14px";

    data.months.forEach(m => {
      const card = document.createElement("div");
      card.className = "project-card";
      card.style.cursor = "pointer";
      card.style.padding = "16px";

      card.onclick = () => {
        this.currentScale = "month";
        this.currentMonth = m.month_num;
        document.querySelectorAll(".timeline-scale-btn").forEach(b => b.classList.remove("active"));
        document.querySelector('.timeline-scale-btn[data-scale="month"]').classList.add("active");
        this.refresh();
      };

      const densityColor = m.density === "high" ? "var(--urgent-orange)" : (m.density === "medium" ? "var(--text-main)" : "var(--text-muted)");

      card.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 10px;">
          <h3 style="font-size: 15px; font-weight: 700; color: var(--text-main);">${m.name}</h3>
          <span style="font-size: 10px; font-weight: 700; color: ${densityColor}; text-transform: uppercase;">${m.density} Load</span>
        </div>
        <div style="display: flex; gap: 12px; font-size: 12px; color: var(--text-muted);">
          <span>📌 ${m.task_count} Tasks</span>
          <span>📅 ${m.event_count} Events</span>
        </div>
        <div style="margin-top: 12px; font-size: 11px; color: var(--text-main); font-weight: 600;">
          Inspect month →
        </div>
      `;
      grid.appendChild(card);
    });

    container.appendChild(grid);
  },

  /* --- Google Calendar Events Sync Controls (Events Only, Never Tasks) --- */

  renderEventSourceBadge(eventObj) {
    if (!eventObj) return "";
    if (eventObj.sync_source !== "google_calendar" && !eventObj.gcal_event_id) return "";
    const calName = eventObj.gcal_calendar_id || "Google Calendar";
    return `<span class="timeline-gcal-pill font-mono" title="Synced with Google Calendar (${this.escapeHtml(calName)})">GCal</span>`;
  },

  initGcalControls() {
    if (this._gcalControlsBound) return;
    this._gcalControlsBound = true;

    document.addEventListener("pointerdown", (ev) => {
      if (!this.gcalPopoverOpen) return;
      const wrap = document.getElementById("timelineGcalWrap");
      if (wrap && !wrap.contains(ev.target)) {
        this.closeGcalPopover();
      }
    });

    document.addEventListener("keydown", (ev) => {
      if (ev.key === "Escape" && this.gcalPopoverOpen) {
        this.closeGcalPopover();
      }
    });

    this.loadGcalStatus(true);
  },

  async loadGcalStatus(quiet = true) {
    try {
      const res = await fetch("/api/integrations/gcal");
      if (!res.ok) return null;
      const data = await res.json();
      const st = data.gcal || data || {};
      if (data.redirect_uri) st.redirect_uri = data.redirect_uri;
      this.gcalStatus = st;
      if (!this.gcalModeDraft) {
        this.gcalModeDraft = st.mode || "oauth";
      }
      this.updateGcalHeaderBadge();
      if (this.gcalPopoverOpen) {
        this.renderGcalPopover();
      }
      return st;
    } catch (err) {
      if (!quiet) console.error("Failed loading GCal status:", err);
      return null;
    }
  },

  updateGcalHeaderBadge() {
    const btn = document.getElementById("timelineGcalBtn");
    const dot = document.getElementById("timelineGcalDot");
    const label = document.getElementById("timelineGcalLabel");
    const syncBtn = document.getElementById("timelineGcalSyncBtn");
    if (!btn || !dot || !label) return;

    const st = this.gcalStatus || {};
    dot.classList.remove("is-idle", "is-connected", "is-warn");
    btn.classList.remove("is-connected", "is-pending");

    if (st.connected) {
      dot.classList.add("is-connected");
      btn.classList.add("is-connected");
      const shortWho = st.mode === "ics"
        ? "GCal (.ics)"
        : (st.account_email ? st.account_email.split("@")[0] : "GCal Synced");
      label.textContent = shortWho;
      if (syncBtn) syncBtn.style.display = "inline-flex";
    } else if (st.mode === "oauth" && st.has_client_creds) {
      dot.classList.add("is-warn");
      btn.classList.add("is-pending");
      label.textContent = "Connect GCal";
      if (syncBtn) syncBtn.style.display = "none";
    } else {
      dot.classList.add("is-idle");
      label.textContent = "Google Cal";
      if (syncBtn) syncBtn.style.display = "none";
    }
    if (syncBtn) {
      syncBtn.classList.toggle("is-spinning", Boolean(this.gcalSyncing));
    }
  },

  async toggleGcalPopover(ev) {
    if (ev && typeof ev.stopPropagation === "function") ev.stopPropagation();
    this.gcalPopoverOpen = !this.gcalPopoverOpen;
    const pop = document.getElementById("timelineGcalPopover");
    if (!pop) return;

    if (!this.gcalPopoverOpen) {
      pop.style.display = "none";
      return;
    }

    pop.style.display = "block";
    if (!this.gcalStatus) {
      pop.innerHTML = `<div class="timeline-gcal-loading font-mono">Loading Google Calendar settings...</div>`;
      await this.loadGcalStatus(true);
    } else {
      this.gcalModeDraft = this.gcalStatus.mode || "oauth";
      this.renderGcalPopover();
      this.loadGcalStatus(true);
    }
  },

  closeGcalPopover() {
    this.gcalPopoverOpen = false;
    const pop = document.getElementById("timelineGcalPopover");
    if (pop) pop.style.display = "none";
  },

  toggleGcalHelp() {
    this.gcalHelpOpen = !this.gcalHelpOpen;
    this.renderGcalPopover();
  },

  setGcalMode(mode) {
    this.gcalModeDraft = mode === "ics" ? "ics" : "oauth";
    this.renderGcalPopover();
  },

  renderGcalPopover() {
    const pop = document.getElementById("timelineGcalPopover");
    if (!pop) return;
    const st = this.gcalStatus || {};
    const mode = this.gcalModeDraft || st.mode || "oauth";
    const calendars = Array.isArray(st.calendars) ? st.calendars : [];
    const selectedCal = st.calendar_id || "primary";
    const pushEnabled = st.push_enabled !== false;
    const autoSyncEnabled = st.enabled !== false;
    const lastSyncText = st.last_synced_at
      ? `${st.last_synced_at.slice(0, 16).replace("T", " ")} (${st.last_status || "ok"})`
      : "Never synced";

    const statusBanner = st.connected
      ? `
        <div class="timeline-gcal-status-box is-connected">
          <div class="timeline-gcal-status-row">
            <span class="timeline-gcal-dot is-connected"></span>
            <strong>${st.mode === "ics" ? "Connected via Private .ics" : this.escapeHtml(st.account_email || "Google OAuth Connected")}</strong>
          </div>
          <div class="timeline-gcal-status-meta font-mono">
            Last: ${this.escapeHtml(lastSyncText)} · ${Number(st.events_synced_count || 0)} synced
          </div>
          ${st.last_error ? `<div class="timeline-gcal-error font-mono">${this.escapeHtml(st.last_error)}</div>` : ""}
        </div>`
      : (st.last_error
        ? `<div class="timeline-gcal-status-box is-error"><div class="timeline-gcal-error font-mono">${this.escapeHtml(st.last_error)}</div></div>`
        : "");

    const helpDrawer = this.gcalHelpOpen
      ? `
        <div class="timeline-gcal-help-box">
          <strong>Setup Guide (Events Only)</strong>
          <ol>
            <li><strong>Two-Way OAuth:</strong> In Google Cloud Console enable the <em>Google Calendar API</em>, add your email under OAuth Consent Screen &rarr; <em>Test users</em>, create an OAuth Client ID (<code>Web application</code>), and paste the Redirect URI below under <em>Authorized redirect URIs</em> (use <code>localhost:8000</code> or <code>https://&lt;host&gt;.ts.net</code>, not a raw IP).</li>
            <li><strong>Privacy boundary:</strong> Only Timeline <strong>Events</strong> sync. PETTR Tasks, Focus queues &amp; Reminders stay strictly inside PETTR.</li>
            <li><strong>Zero-OAuth Option:</strong> Switch to <em>Quick .ics</em> and paste Google Calendar's <em>Secret address in iCal format</em> for one-way pull.</li>
          </ol>
        </div>`
      : "";

    let bodyHtml = "";
    if (mode === "oauth") {
      const calField = calendars.length > 0
        ? `
          <select id="gcalCalendarSelect" class="modal-input timeline-gcal-input">
            ${calendars.map(c => `<option value="${this.escapeHtml(c.id)}" ${c.id === selectedCal ? "selected" : ""}>${this.escapeHtml(c.summary || c.id)}${c.primary ? " (Primary)" : ""}</option>`).join("")}
          </select>`
        : `<input type="text" id="gcalCalendarSelect" class="modal-input timeline-gcal-input font-mono" value="${this.escapeHtml(selectedCal)}" placeholder="primary">`;

      bodyHtml = `
        <div class="timeline-gcal-field">
          <label class="timeline-gcal-field-label">Authorized Redirect URI</label>
          <div class="timeline-gcal-copy-row">
            <input type="text" id="gcalRedirectUriInput" class="modal-input timeline-gcal-input font-mono" readonly value="${this.escapeHtml(st.redirect_uri || (window.location.origin + "/api/integrations/gcal/callback"))}">
            <button type="button" class="action-icon-btn" onclick="Timeline.copyGcalRedirectUri()" title="Copy Redirect URI">
              <i data-lucide="copy" style="width:12px;height:12px;"></i>
            </button>
          </div>
        </div>

        <div class="timeline-gcal-field">
          <label class="timeline-gcal-field-label">Google OAuth Client ID</label>
          <input type="text" id="gcalClientIdInput" class="modal-input timeline-gcal-input font-mono" value="${this.escapeHtml(st.client_id_preview || "")}" placeholder="123456-abc.apps.googleusercontent.com" autocomplete="off">
        </div>

        <div class="timeline-gcal-field">
          <label class="timeline-gcal-field-label">Google OAuth Client Secret</label>
          <input type="text" id="gcalClientSecretInput" class="modal-input timeline-gcal-input font-mono pettr-secret-mask" value="" placeholder="${st.has_client_creds ? "Saved securely (leave blank to keep)" : "GOCSPX-..."}" autocomplete="off" data-lpignore="true" data-1p-ignore="true" data-bwignore="true">
        </div>

        <div class="timeline-gcal-field">
          <label class="timeline-gcal-field-label">Target Calendar</label>
          ${calField}
        </div>

        <div class="timeline-gcal-toggles">
          <label class="timeline-gcal-check">
            <input type="checkbox" id="gcalPushToggle" ${pushEnabled ? "checked" : ""}>
            <span>Push PETTR events two-way</span>
          </label>
          <label class="timeline-gcal-check">
            <input type="checkbox" id="gcalAutoSyncToggle" ${autoSyncEnabled ? "checked" : ""}>
            <span>Auto-sync every 5 min</span>
          </label>
        </div>

        <div class="timeline-gcal-actions">
          <button type="button" class="action-icon-btn timeline-gcal-primary-btn" onclick="Timeline.connectGcalOAuth()">
            <i data-lucide="${st.connected ? "refresh-cw" : "log-in"}" style="width:12px;height:12px;"></i>
            <span>${st.connected ? "Save Settings" : "Connect Google"}</span>
          </button>
          ${st.connected ? `
            <button type="button" class="action-icon-btn" onclick="Timeline.syncGcalNow()">
              <i data-lucide="arrow-left-right" style="width:12px;height:12px;"></i>
              <span>${this.gcalSyncing ? "Syncing..." : "Sync Now"}</span>
            </button>` : ""}
          ${(st.connected || st.has_client_creds) ? `
            <button type="button" class="action-icon-btn timeline-gcal-danger-btn" onclick="Timeline.disconnectGcal()" title="Disconnect Google Calendar">
              <i data-lucide="unlink" style="width:12px;height:12px;"></i>
            </button>` : ""}
        </div>
      `;
    } else {
      bodyHtml = `
        <div class="timeline-gcal-field">
          <label class="timeline-gcal-field-label">Google Secret iCal (.ics) URL</label>
          <input type="url" id="gcalIcsUrlInput" class="modal-input timeline-gcal-input font-mono" value="${this.escapeHtml(st.ics_url || "")}" placeholder="https://calendar.google.com/calendar/ical/.../basic.ics" autocomplete="off">
        </div>
        <div class="timeline-gcal-toggles">
          <label class="timeline-gcal-check">
            <input type="checkbox" id="gcalAutoSyncToggle" ${autoSyncEnabled ? "checked" : ""}>
            <span>Auto-pull every 10 min</span>
          </label>
        </div>
        <div class="timeline-gcal-actions">
          <button type="button" class="action-icon-btn timeline-gcal-primary-btn" onclick="Timeline.saveAndSyncGcalIcs()">
            <i data-lucide="download-cloud" style="width:12px;height:12px;"></i>
            <span>${this.gcalSyncing ? "Syncing..." : "Save & Pull Events"}</span>
          </button>
          ${st.connected ? `
            <button type="button" class="action-icon-btn timeline-gcal-danger-btn" onclick="Timeline.disconnectGcal()" title="Disconnect">
              <i data-lucide="unlink" style="width:12px;height:12px;"></i>
            </button>` : ""}
        </div>
      `;
    }

    pop.innerHTML = `
      <div class="timeline-gcal-pop-header">
        <div style="display:flex; align-items:center; gap:7px; min-width:0;">
          <i data-lucide="calendar-sync" style="width:15px;height:15px;color:var(--normal-green);flex-shrink:0;"></i>
          <span class="timeline-gcal-pop-title">Google Calendar</span>
          <span class="timeline-gcal-events-pill font-mono">Events Only</span>
        </div>
        <div style="display:flex; align-items:center; gap:4px;">
          <button type="button" class="action-icon-btn timeline-gcal-help-btn ${this.gcalHelpOpen ? "active" : ""}" onclick="Timeline.toggleGcalHelp()" title="How Google Calendar sync works">?</button>
          <button type="button" class="action-icon-btn timeline-gcal-close-btn" onclick="Timeline.closeGcalPopover()" title="Close">&times;</button>
        </div>
      </div>

      ${helpDrawer}
      ${statusBanner}

      <div class="timeline-gcal-mode-tabs">
        <button type="button" class="timeline-gcal-mode-tab ${mode === "oauth" ? "active" : ""}" onclick="Timeline.setGcalMode('oauth')">Two-Way OAuth</button>
        <button type="button" class="timeline-gcal-mode-tab ${mode === "ics" ? "active" : ""}" onclick="Timeline.setGcalMode('ics')">Quick .ics (Pull)</button>
      </div>

      <div class="timeline-gcal-form">
        ${bodyHtml}
      </div>
    `;

    if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
  },

  copyGcalRedirectUri() {
    const input = document.getElementById("gcalRedirectUriInput");
    if (!input) return;
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(input.value).then(() => {
        App.showToast("Redirect URI copied!", "success");
      }).catch(() => {});
    } else {
      input.select();
      document.execCommand("copy");
      App.showToast("Redirect URI copied!", "success");
    }
  },

  async connectGcalOAuth() {
    const st = this.gcalStatus || {};
    const clientIdVal = (document.getElementById("gcalClientIdInput")?.value || "").trim();
    const clientSecretVal = (document.getElementById("gcalClientSecretInput")?.value || "").trim();
    const calendarIdVal = (document.getElementById("gcalCalendarSelect")?.value || "primary").trim();
    const pushEnabled = Boolean(document.getElementById("gcalPushToggle")?.checked);
    const autoSync = Boolean(document.getElementById("gcalAutoSyncToggle")?.checked);

    const payload = {
      mode: "oauth",
      calendar_id: calendarIdVal || "primary",
      push_enabled: pushEnabled,
      enabled: autoSync,
    };

    // Only send raw client_id/secret if the user typed non-masked credentials
    const isMaskedPlaceholder = st.has_client_creds && (clientIdVal === st.client_id_preview || clientIdVal.includes("...") || clientIdVal.includes("***"));
    if (clientIdVal && !isMaskedPlaceholder) {
      payload.client_id = clientIdVal;
    }
    if (clientSecretVal) {
      payload.client_secret = clientSecretVal;
    }

    if (!st.has_client_creds && (!payload.client_id || !payload.client_secret)) {
      App.showToast("Enter your Google OAuth Client ID and Client Secret first.", "error");
      return;
    }

    try {
      const saveRes = await fetch("/api/integrations/gcal/config", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!saveRes.ok) {
        const errData = await saveRes.json().catch(() => ({}));
        throw new Error(errData.detail || "Failed saving OAuth config");
      }
      const saveJson = await saveRes.json();
      const updated = saveJson.gcal || saveJson;
      if (st.redirect_uri) updated.redirect_uri = st.redirect_uri;
      this.gcalStatus = updated;
      this.updateGcalHeaderBadge();

      if (updated.connected && !payload.client_id && !payload.client_secret) {
        App.showToast("Google Calendar settings saved", "success");
        await this.syncGcalNow();
        return;
      }

      const authRes = await fetch("/api/integrations/gcal/auth-url");
      if (!authRes.ok) {
        const errData = await authRes.json().catch(() => ({}));
        throw new Error(errData.detail || "Could not start Google OAuth flow");
      }
      const authData = await authRes.json();
      if (authData.auth_url) {
        window.location.href = authData.auth_url;
      }
    } catch (err) {
      console.error(err);
      App.showToast(err.message || "Google Calendar OAuth failed", "error");
    }
  },

  async saveAndSyncGcalIcs() {
    const icsUrl = (document.getElementById("gcalIcsUrlInput")?.value || "").trim();
    const autoSync = Boolean(document.getElementById("gcalAutoSyncToggle")?.checked);
    if (!icsUrl) {
      App.showToast("Paste your Google Calendar .ics URL first.", "error");
      return;
    }
    try {
      const saveRes = await fetch("/api/integrations/gcal/config", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          mode: "ics",
          ics_url: icsUrl,
          enabled: autoSync,
        }),
      });
      if (!saveRes.ok) {
        const errData = await saveRes.json().catch(() => ({}));
        throw new Error(errData.detail || "Failed saving .ics URL");
      }
      await this.syncGcalNow();
    } catch (err) {
      console.error(err);
      App.showToast(err.message || "Could not save Google .ics feed", "error");
    }
  },

  async syncGcalNow() {
    if (this.gcalSyncing) return;
    this.gcalSyncing = true;
    this.updateGcalHeaderBadge();
    if (this.gcalPopoverOpen) this.renderGcalPopover();
    try {
      const res = await fetch("/api/integrations/gcal/sync", { method: "POST" });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        throw new Error(data.detail || "Google Calendar sync failed");
      }
      const syncInfo = data.sync || data || {};
      if (data.gcal) {
        if (this.gcalStatus?.redirect_uri) data.gcal.redirect_uri = this.gcalStatus.redirect_uri;
        this.gcalStatus = data.gcal;
      }
      if (syncInfo.ok === false) {
        throw new Error(syncInfo.error || "Google Calendar sync failed");
      }
      const pulled = Number(syncInfo.pulled ?? ((syncInfo.created || 0) + (syncInfo.updated || 0)));
      const pushed = Number(syncInfo.pushed || 0);
      App.showToast(`Google Calendar synced (+${pulled} pulled, ↑${pushed} pushed)`, "success");
      await this.refresh();
      if (typeof Dashboard !== "undefined" && Dashboard.refresh) Dashboard.refresh();
    } catch (err) {
      console.error(err);
      App.showToast(err.message || "Google Calendar sync failed", "error");
      await this.loadGcalStatus(true);
    } finally {
      this.gcalSyncing = false;
      this.updateGcalHeaderBadge();
      if (this.gcalPopoverOpen) this.renderGcalPopover();
    }
  },

  async disconnectGcal() {
    const ok = await App.confirmAction({
      title: "Disconnect Google Calendar?",
      sub: "Clears OAuth tokens / .ics URL. Existing PETTR Timeline events stay intact.",
      confirmLabel: "Disconnect",
      danger: true,
    });
    if (!ok) return;
    try {
      const res = await fetch("/api/integrations/gcal", { method: "DELETE" });
      if (!res.ok) throw new Error("Disconnect failed");
      const data = await res.json();
      const st = data.gcal || data || {};
      if (this.gcalStatus?.redirect_uri) st.redirect_uri = this.gcalStatus.redirect_uri;
      this.gcalStatus = st;
      this.gcalModeDraft = this.gcalStatus.mode || "oauth";
      this.updateGcalHeaderBadge();
      if (this.gcalPopoverOpen) this.renderGcalPopover();
      App.showToast("Google Calendar disconnected", "info");
    } catch (err) {
      console.error(err);
      App.showToast("Could not disconnect Google Calendar", "error");
    }
  },

  async seedSampleData() {
    try {
      const res = await fetch("/api/sample-data/seed", { method: "POST" });
      const data = await res.json();
      App.showToast(data.message || "Full-week demo data populated across all 7 days!");
      await this.refresh();
      await Dashboard.refresh();
      if (typeof Exploded !== "undefined") Exploded.refresh();
      if (typeof History !== "undefined") History.refresh();
      if (typeof Notes !== "undefined") Notes.refresh();
      if (typeof Mindmap !== "undefined") Mindmap.refresh();
      if (typeof EveningDebrief !== "undefined") EveningDebrief.updateDebriefButtonState();
    } catch (err) {
      console.error(err);
      App.showToast("Failed to populate demo data", "error");
    }
  },

  async clearSampleData() {
    const ok = await App.confirmAction({
      title: "Erase all data?",
      sub: "Deletes all tasks, projects, events, reminders, and notes.",
      confirmLabel: "Erase All",
      danger: true
    });
    if (!ok) return;
    try {
      const res = await fetch("/api/sample-data/clear", { method: "POST" });
      const data = await res.json();
      App.showToast(data.message || "Database cleared");
      await this.refresh();
      await Dashboard.refresh();
      if (typeof Mindmap !== "undefined") Mindmap.refresh();
    } catch (err) {
      console.error(err);
      App.showToast("Could not clear data", "error");
    }
  },

  escapeHtml(text) {
    if (!text) return "";
    return text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }
};

window.Timeline = Timeline;
