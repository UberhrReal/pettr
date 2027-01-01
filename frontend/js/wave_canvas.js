/**
 * PETTR High-Precision Diurnal Solar Wave Canvas
 * Top-down elevated topographic contour landscape with dynamic wave swells
 * and 4 distinct solar atmospheres:
 * - Dawn/Morning: Radiant sunrise glow, golden amber & rose mist rays
 * - Midday/Light: Serene airy celestial sky wash, drifting 3D cumulus clouds
 * - Dusk/Evening: Fiery sunset horizon, magenta/orange twilight cloud ribbons
 * - Night/Dark: Deep obsidian space with undulating Aurora Borealis curtains
 */
const WaveCanvas = {
  canvas: null,
  ctx: null,
  animationId: null,
  width: 0,
  height: 0,
  step: 0,
  _boundResize: null,
  leaves: [],
  nextGustTime: 0,
  gustActive: false,
  gustEndTime: 0,
  gustSpawnCount: 0,
  maxGustLeaves: 16,
  // Morning: Dandelion seeds / warm pollen thermals
  dandelions: [],
  nextMorningGustTime: 0,
  morningGustActive: false,
  morningGustEndTime: 0,
  morningSpawnCount: 0,
  maxMorningSeeds: 14,
  // Light/Afternoon: Soaring sky swallows / birds
  birds: [],
  nextFlockTime: 0,
  // Dark/Night: Zenith twinkling stars & shooting stars
  stars: [],
  _cloudPuffSprites: {},
  meteors: [],
  nextMeteorTime: 0,
  // v11.2 Activity-Reactive Atmospheric Ripples & Glow Boost
  ripples: [],
  auroraBoost: 0,
  // v13.8 Streamlined Diurnal Nature Reactive Flocks (6 Bird Species, Detailed 2-Segment Wings)
  NATURE_BIRD_SPECIES: ["swallow", "crane", "falcon", "heron", "albatross", "starling"],
  NATURE_PHENOMENA: ["thermal_flock"],
  naturePhenomena: [],
  _lastNaturePhenomenon: "",
  _lastBirdSpecies: "",
  natureGliders: [],
  _natureGlidersW: 0,

  _modeForHour(hour) {
    const h = ((Number(hour) % 24) + 24) % 24;
    if (h >= 6 && h < 12) return "morning";
    if (h >= 12 && h < 17) return "light";
    if (h >= 17 && h < 21) return "evening";
    return "dark";
  },

  getDiurnalHour(mode = null) {
    const activeMode = mode || this.getThemeMode();
    const defaults = { morning: 7.5, light: 13.0, evening: 18.5, dark: 23.0 };
    try {
      const storedMode = localStorage.getItem("pettr_theme_mode") || "auto";
      if (storedMode === "slider") {
        const raw = localStorage.getItem("pettr_theme_slider_hour");
        const h = parseFloat(raw);
        if (Number.isFinite(h) && this._modeForHour(h) === activeMode) {
          return ((h % 24) + 24) % 24;
        }
      } else if (storedMode === "auto") {
        const now = new Date();
        const h = now.getHours() + now.getMinutes() / 60;
        if (this._modeForHour(h) === activeMode) {
          return h;
        }
      }
    } catch (_) {}
    return defaults[activeMode] !== undefined ? defaults[activeMode] : 13.0;
  },

  getThemeMode() {
    const docTheme = document.documentElement.getAttribute("data-theme");
    const bodyTheme = document.body ? document.body.getAttribute("data-theme") : null;
    const current = docTheme || bodyTheme;
    if (current === "morning" || current === "evening" || current === "dark" || current === "light" || current === "afternoon") {
      return current === "afternoon" ? "light" : current;
    }
    const stored = localStorage.getItem("pettr_theme_mode");
    if (stored === "morning" || stored === "evening" || stored === "dark" || stored === "light") {
      return stored;
    }
    if (stored === "slider") {
      const savedHour = parseFloat(localStorage.getItem("pettr_theme_slider_hour") || new Date().getHours());
      return this._modeForHour(Number.isFinite(savedHour) ? savedHour : new Date().getHours());
    }
    return this._modeForHour(new Date().getHours());
  },

  isDarkTheme() {
    const mode = this.getThemeMode();
    return mode === "dark" || mode === "evening";
  },

  isMobileViewport() {
    if (typeof window === "undefined") return false;
    if (window.innerWidth <= 900) return true;
    return Boolean(window.matchMedia && window.matchMedia("(hover: none)").matches && window.innerWidth <= 1024);
  },

  getWorldMode() {
    if (this.isMobileViewport()) {
      return "nature";
    }
    const docWorld = document.documentElement.getAttribute("data-world");
    const bodyWorld = document.body ? document.body.getAttribute("data-world") : null;
    const current = docWorld || bodyWorld;
    if (current === "nature" || current === "gateway" || current === "deep-blue") {
      return current;
    }
    try {
      const stored = localStorage.getItem("pettr_theme_world");
      if (stored === "nature" || stored === "gateway" || stored === "deep-blue") {
        return stored;
      }
    } catch (_) {}
    return "nature";
  },

  _boundVisibility: null,
  _lastFrameTs: 0,
  _dpr: 1,
  _isResizing: false,
  _resizeSettleTimer: null,
  _natureStaticCanvas: null,
  _natureStaticKey: "",
  _mobileNatureCanvas: null,
  _mobileNatureKey: "",
  _activityBurstUntil: 0,
  _paused: false,

  _shouldPause() {
    if (typeof document !== "undefined" && document.hidden) return true;
    if (this._paused) return true;
    const pinEl = document.getElementById("pinLockOverlay");
    if (pinEl && pinEl.style.display !== "none") return true;
    if (document.body && (document.body.classList.contains("horace-summoned") || document.body.classList.contains("horace-open"))) return true;
    return false;
  },

  pause() {
    if (this.animationId) {
      cancelAnimationFrame(this.animationId);
      this.animationId = null;
    }
  },

  resume() {
    this._paused = false;
    if (!this._shouldPause() && !this.animationId) {
      this._lastFrameTs = performance.now();
      this.animate(this._lastFrameTs);
    }
  },

  notifyActivity(durationMs = 1600) {
    this._activityBurstUntil = Math.max(this._activityBurstUntil, performance.now() + durationMs);
  },

  applyPerfProfile() {
    this._natureStaticKey = "";
    this._mobileNatureKey = "";
    this.resize();
  },

  _ensureMobilePrerenderedNature(w, h, dpr, mode) {
    const key = `${Math.round(w)}x${Math.round(h)}@${dpr.toFixed(2)}:${mode}`;
    if (this._mobileNatureCanvas && this._mobileNatureKey === key) {
      return this._mobileNatureCanvas;
    }
    if (!this._mobileNatureCanvas) {
      this._mobileNatureCanvas = document.createElement("canvas");
    }
    const c = this._mobileNatureCanvas;
    c.width = Math.max(1, Math.round(w * dpr));
    c.height = Math.max(1, Math.round(h * dpr));
    const mctx = c.getContext("2d");
    mctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    // Bake base solar wash once
    const baseBg = this._ensureNatureStaticCache(w, h, dpr, mode);
    mctx.drawImage(baseBg, 0, 0, w, h);

    // Pre-bake subtle fixed topographic contour silhouette + diurnal sky gleam
    const isDark = (mode === "dark" || mode === "evening");
    if (mode === "morning") {
      const sun = mctx.createRadialGradient(w * 0.72, h * 0.16, 12, w * 0.72, h * 0.16, Math.max(w, h) * 0.55);
      sun.addColorStop(0, "rgba(251, 146, 60, 0.22)");
      sun.addColorStop(0.5, "rgba(244, 63, 94, 0.08)");
      sun.addColorStop(1, "rgba(252, 248, 245, 0)");
      mctx.fillStyle = sun;
      mctx.fillRect(0, 0, w, h);
    } else if (mode === "evening") {
      const sun = mctx.createRadialGradient(w * 0.30, 140, 14, w * 0.30, 140, Math.max(w, 280));
      sun.addColorStop(0, "rgba(254, 240, 138, 0.34)");
      sun.addColorStop(0.42, "rgba(245, 158, 11, 0.20)");
      sun.addColorStop(1, "rgba(26, 19, 14, 0)");
      mctx.fillStyle = sun;
      mctx.fillRect(0, 0, w, h);
    } else if (mode === "dark") {
      const aurora = mctx.createLinearGradient(0, 0, w, h * 0.45);
      aurora.addColorStop(0, "rgba(79, 70, 229, 0.14)");
      aurora.addColorStop(0.5, "rgba(14, 165, 233, 0.10)");
      aurora.addColorStop(1, "rgba(8, 8, 10, 0)");
      mctx.fillStyle = aurora;
      mctx.fillRect(0, 0, w, h * 0.55);
      // Pre-rendered static starfield for night battery savings
      for (let i = 0; i < 42; i++) {
        const sx = ((Math.sin(i * 127.1) * 43758.5453) % 1 + 1) % 1 * w;
        const sy = ((Math.sin(i * 311.7) * 43758.5453) % 1 + 1) % 1 * (h * 0.68);
        const sr = 0.7 + (i % 3) * 0.45;
        mctx.fillStyle = `rgba(226, 232, 240, ${(0.22 + (i % 5) * 0.09).toFixed(2)})`;
        mctx.beginPath();
        mctx.arc(sx, sy, sr, 0, Math.PI * 2);
        mctx.fill();
      }
    } else {
      const sky = mctx.createLinearGradient(0, 0, 0, 320);
      sky.addColorStop(0, "rgba(212, 228, 248, 0.45)");
      sky.addColorStop(1, "rgba(251, 251, 253, 0)");
      mctx.fillStyle = sky;
      mctx.fillRect(0, 0, w, 320);
    }

    // Fixed baked topographic contours (zero per-frame trig loops)
    const rows = 14;
    const rowSpacing = (h * 1.12) / rows;
    mctx.lineWidth = 1;
    for (let r = 0; r < rows; r++) {
      const baseY = -h * 0.04 + r * rowSpacing;
      const depth = r / rows;
      const alpha = isDark ? (0.06 + depth * 0.08) : (0.035 + depth * 0.055);
      mctx.beginPath();
      for (let x = -20; x <= w + 20; x += 28) {
        const y = baseY + Math.sin(x * 0.0055 + r * 0.7) * 16 + Math.cos(x * 0.003 - r * 0.5) * 10;
        if (x === -20) mctx.moveTo(x, y);
        else mctx.lineTo(x, y);
      }
      if (mode === "evening") mctx.strokeStyle = `rgba(251, 191, 36, ${alpha.toFixed(3)})`;
      else if (mode === "dark") mctx.strokeStyle = `rgba(148, 163, 184, ${alpha.toFixed(3)})`;
      else if (mode === "morning") mctx.strokeStyle = `rgba(245, 158, 11, ${alpha.toFixed(3)})`;
      else mctx.strokeStyle = `rgba(71, 85, 105, ${alpha.toFixed(3)})`;
      mctx.stroke();
    }

    this._mobileNatureKey = key;
    return c;
  },

  _getCloudPuffSprite(bodyRgb, shadowRgb, alpha) {
    const key = `${bodyRgb}|${shadowRgb}|${alpha.toFixed(2)}`;
    if (this._cloudPuffSprites[key]) return this._cloudPuffSprites[key];
    const size = 256;
    const c = document.createElement("canvas");
    c.width = size;
    c.height = size;
    const sctx = c.getContext("2d");
    const cx = size * 0.5;
    const cy = size * 0.456;
    const r = 104;

    const shadowGrad = sctx.createRadialGradient(
      cx, cy + r * 0.45, r * 0.05,
      cx, cy + r * 0.15, r
    );
    shadowGrad.addColorStop(0, `rgba(${shadowRgb}, ${(alpha * 0.65).toFixed(3)})`);
    shadowGrad.addColorStop(0.55, `rgba(${shadowRgb}, ${(alpha * 0.32).toFixed(3)})`);
    shadowGrad.addColorStop(1, `rgba(${shadowRgb}, 0)`);
    sctx.beginPath();
    sctx.arc(cx, cy + r * 0.2, r, 0, Math.PI * 2);
    sctx.fillStyle = shadowGrad;
    sctx.fill();

    const sunGrad = sctx.createRadialGradient(
      cx - r * 0.15, cy - r * 0.28, r * 0.05,
      cx, cy, r
    );
    sunGrad.addColorStop(0, `rgba(${bodyRgb}, ${(alpha * 0.95).toFixed(3)})`);
    sunGrad.addColorStop(0.45, `rgba(${bodyRgb}, ${(alpha * 0.72).toFixed(3)})`);
    sunGrad.addColorStop(0.8, `rgba(${bodyRgb}, ${(alpha * 0.28).toFixed(3)})`);
    sunGrad.addColorStop(1, `rgba(${bodyRgb}, 0)`);
    sctx.beginPath();
    sctx.arc(cx, cy, r, 0, Math.PI * 2);
    sctx.fillStyle = sunGrad;
    sctx.fill();

    this._cloudPuffSprites[key] = c;
    return c;
  },

  _ensureNatureStaticCache(w, h, dpr, mode) {
    const key = `${Math.round(w)}x${Math.round(h)}@${dpr.toFixed(2)}:${mode}`;
    if (this._natureStaticCanvas && this._natureStaticKey === key) {
      return this._natureStaticCanvas;
    }
    if (!this._natureStaticCanvas) {
      this._natureStaticCanvas = document.createElement("canvas");
    }
    const c = this._natureStaticCanvas;
    c.width = Math.max(1, Math.round(w * dpr));
    c.height = Math.max(1, Math.round(h * dpr));
    const sctx = c.getContext("2d");
    sctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    if (mode === "morning") {
      sctx.fillStyle = "#FCF8F5";
      sctx.fillRect(0, 0, w, h);
      const dawnWash = sctx.createLinearGradient(0, 0, 0, 420);
      dawnWash.addColorStop(0, "rgba(254, 215, 170, 0.40)");
      dawnWash.addColorStop(0.35, "rgba(253, 186, 116, 0.22)");
      dawnWash.addColorStop(0.7, "rgba(254, 205, 211, 0.12)");
      dawnWash.addColorStop(1, "rgba(252, 248, 245, 0)");
      sctx.fillStyle = dawnWash;
      sctx.fillRect(0, 0, w, 420);
    } else if (mode === "evening") {
      sctx.fillStyle = "#1A130E";
      sctx.fillRect(0, 0, w, h);
      const duskWash = sctx.createLinearGradient(0, 0, 0, 480);
      duskWash.addColorStop(0, "rgba(254, 240, 138, 0.26)");
      duskWash.addColorStop(0.3, "rgba(251, 191, 36, 0.32)");
      duskWash.addColorStop(0.6, "rgba(245, 158, 11, 0.26)");
      duskWash.addColorStop(0.85, "rgba(251, 113, 133, 0.18)");
      duskWash.addColorStop(1, "rgba(26, 19, 14, 0)");
      sctx.fillStyle = duskWash;
      sctx.fillRect(0, 0, w, 480);
      const velvetWash = sctx.createLinearGradient(0, h * 0.58, 0, h);
      velvetWash.addColorStop(0, "rgba(15, 23, 42, 0)");
      velvetWash.addColorStop(0.55, "rgba(15, 23, 42, 0.22)");
      velvetWash.addColorStop(1, "rgba(15, 23, 42, 0.48)");
      sctx.fillStyle = velvetWash;
      sctx.fillRect(0, h * 0.58, w, h * 0.42);
    } else if (mode === "dark") {
      sctx.fillStyle = "#08080A";
      sctx.fillRect(0, 0, w, h);
    } else {
      sctx.fillStyle = "#FBFBFD";
      sctx.fillRect(0, 0, w, h);
    }
    this._natureStaticKey = key;
    return c;
  },

  init() {
    this.canvas = document.getElementById("bgWaveCanvas");
    if (!this.canvas) return;
    this.ctx = this.canvas.getContext("2d");

    if (this.animationId) {
      cancelAnimationFrame(this.animationId);
      this.animationId = null;
    }

    this.resize();
    if (this._boundResize) window.removeEventListener("resize", this._boundResize);
    this._boundResize = () => this.resize();
    window.addEventListener("resize", this._boundResize);

    // Battery optimisation: pause animation completely when browser tab is hidden
    if (this._boundVisibility) document.removeEventListener("visibilitychange", this._boundVisibility);
    this._boundVisibility = () => {
      if (this._shouldPause()) {
        this.pause();
      } else {
        this.resume();
      }
    };
    document.addEventListener("visibilitychange", this._boundVisibility);

    this._lastFrameTs = performance.now();
    this.animate(this._lastFrameTs);
  },

  resize() {
    if (!this.canvas) return;
    const w = window.innerWidth;
    const h = window.innerHeight;
    // Smart DPR cap via App.getEffectiveDpr("canvas") (eco: 1.0, balanced: 1.0 mobile / 1.5 desktop, high: 2.0)
    const dpr = (typeof App !== "undefined" && App.getEffectiveDpr)
      ? App.getEffectiveDpr("canvas")
      : Math.min(window.devicePixelRatio || 1, w < 768 ? 1.0 : 1.5);
    const nextPxW = Math.max(1, Math.round(w * dpr));
    const nextPxH = Math.max(1, Math.round(h * dpr));
    const pxChanged = this.canvas.width !== nextPxW || this.canvas.height !== nextPxH;

    this._dpr = dpr;
    this.width = w;
    this.height = h;
    if (pxChanged) {
      this.canvas.width = nextPxW;
      this.canvas.height = nextPxH;
      this.stars = [];
    }
    this.canvas.style.width = `${w}px`;
    this.canvas.style.height = `${h}px`;
    if (this.ctx) {
      this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    const hadPriorFrame = Boolean(this._lastFrameTs);
    if (hadPriorFrame && pxChanged) {
      this._isResizing = true;
    }

    // Repaint synchronously right after backing buffer allocation so resize never flashes black
    this.draw(0);

    if (this._resizeSettleTimer) {
      clearTimeout(this._resizeSettleTimer);
    }
    const settleRebuild = () => {
      this._isResizing = false;
      this._resizeSettleTimer = null;
      let needsRedraw = false;
      if (typeof WorldGateway !== "undefined") {
        const gwVp = WorldGateway._getStageViewport ? WorldGateway._getStageViewport(this.width, this.height) : { stageW: this.width, stageH: this.height };
        if (WorldGateway._lastW !== gwVp.stageW || WorldGateway._lastH !== gwVp.stageH) {
          WorldGateway.cacheKey = "";
          needsRedraw = true;
        }
      }
      if (typeof WorldDeepBlue !== "undefined") {
        const dbVp = WorldDeepBlue._getStageViewport ? WorldDeepBlue._getStageViewport(this.width, this.height) : { stageW: this.width, stageH: this.height };
        if (WorldDeepBlue._lastW !== dbVp.stageW || WorldDeepBlue._lastH !== dbVp.stageH) {
          WorldDeepBlue.cacheKey = "";
          needsRedraw = true;
        }
      }
      if (needsRedraw) {
        this.draw(0);
      }
    };
    if (hadPriorFrame && pxChanged) {
      this._resizeSettleTimer = window.setTimeout(settleRebuild, 150);
    } else {
      settleRebuild();
    }
  },

  animate(ts) {
    if (this._shouldPause()) {
      this.animationId = null;
      return;
    }
    const now = typeof ts === "number" ? ts : performance.now();
    const isMob = this.isMobileViewport();
    const baseFps = (typeof App !== "undefined" && App.getTargetFps)
      ? App.getTargetFps("canvas")
      : (isMob ? 30 : 45);
    const hasActivity = this._activityBurstUntil > now || this.ripples.length > 0;
    // On mobile: fixed pre-rendered backdrop uses minimal ~2.4fps idle draw & jumps to 60fps for crisp tactile ripples
    const effectiveFps = isMob
      ? (hasActivity ? 60 : 2.4)
      : (hasActivity ? Math.max(baseFps, 55) : baseFps);
    const minInterval = Math.max(15, Math.round(1000 / Math.max(1, effectiveFps)));
    const elapsedMs = now - (this._lastFrameTs || now);

    if (elapsedMs >= minInterval || !this._lastFrameTs) {
      const dt = Math.min(0.05, Math.max(0.012, (elapsedMs || minInterval) / 1000));
      this._lastFrameTs = now;
      this.step += 0.008 * (dt * 60); // Consistent fluid propagation regardless of refresh rate
      this.draw(dt);
    }

    const reducedMotion = Boolean(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
    if (reducedMotion) {
      this.animationId = null;
      return;
    }
    this.animationId = requestAnimationFrame((nextTs) => this.animate(nextTs));
  },

  draw(dt = 0.016) {
    if (!this.ctx) return;
    const ctx = this.ctx;
    const w = this.width || window.innerWidth;
    const h = this.height || window.innerHeight;
    if (this._dpr && ctx.setTransform) {
      ctx.setTransform(this._dpr, 0, 0, this._dpr, 0, 0);
    }

    const mode = this.getThemeMode();
    const diurnalHour = this.getDiurnalHour(mode);
    const world = this.getWorldMode();
    if (this._lastWorldMode && this._lastWorldMode !== world) {
      this.ripples = [];
    }
    this._lastWorldMode = world;

    // On mobile/foldable screens: use pre-rendered static diurnal Nature backdrop (1 blit + light ripples)
    if (this.isMobileViewport()) {
      const mobileBg = this._ensureMobilePrerenderedNature(w, h, this._dpr || 1, mode);
      ctx.drawImage(mobileBg, 0, 0, w, h);
      if (this.birds.length) this.birds = [];
      if (this.leaves.length) this.leaves = [];
      if (this.dandelions.length) this.dandelions = [];
      if (this.naturePhenomena.length) this.naturePhenomena = [];
      this._renderSharedPostDraw(ctx, w, h, mode, dt);
      return;
    }

    // Delegate cleanly to alternate World renderers when selected
    if (world === "gateway" && typeof WorldGateway !== "undefined") {
      WorldGateway.draw(ctx, w, h, mode, dt, this.step, diurnalHour);
      this._renderSharedPostDraw(ctx, w, h, mode, dt);
      return;
    }
    if (world === "deep-blue" && typeof WorldDeepBlue !== "undefined") {
      WorldDeepBlue.draw(ctx, w, h, mode, dt, this.step, diurnalHour);
      this._renderSharedPostDraw(ctx, w, h, mode, dt);
      return;
    }

    const isDark = (mode === "dark" || mode === "evening");

    // Clear off-theme ambient particle engines so nothing lingers across theme transitions
    if (mode !== "evening" && (this.leaves.length > 0 || this.gustActive)) {
      this.leaves = [];
      this.gustActive = false;
      this.nextGustTime = 0;
    }
    if (mode !== "morning" && (this.dandelions.length > 0 || this.morningGustActive)) {
      this.dandelions = [];
      this.morningGustActive = false;
      this.nextMorningGustTime = 0;
    }
    if (mode !== "light" && (this.birds.length > 0 || this.nextFlockTime)) {
      this.birds = [];
      this.nextFlockTime = 0;
    }
    if (mode !== "dark" && (this.meteors.length > 0 || this.stars.length > 0 || this.nextMeteorTime)) {
      this.meteors = [];
      this.stars = [];
      this.nextMeteorTime = 0;
    }

    // 1. Cached static background fill + horizon wash (Nature layer cache)
    const cachedBg = this._ensureNatureStaticCache(w, h, this._dpr || 1, mode);
    ctx.drawImage(cachedBg, 0, 0, w, h);

    // 2. Periodic Wave Gradient Sweep Position
    const totalSpan = w + h + 800;
    const sweepSpeed = 48;
    const sweepProgress = (this.step * sweepSpeed) % totalSpan;
    const sweepCenter = sweepProgress - 400;

    const sweepWidth = 320;
    const gradAngle = Math.PI / 4;
    const cx = Math.cos(gradAngle) * sweepCenter;
    const cy = Math.sin(gradAngle) * sweepCenter;

    const waveGrad = ctx.createLinearGradient(
      cx - Math.cos(gradAngle) * sweepWidth,
      cy - Math.sin(gradAngle) * sweepWidth,
      cx + Math.cos(gradAngle) * sweepWidth,
      cy + Math.sin(gradAngle) * sweepWidth
    );

    if (mode === "morning") {
      // Sunrise Dawn Golden-Rose Wave Crest
      waveGrad.addColorStop(0, "rgba(252, 248, 245, 0)");
      waveGrad.addColorStop(0.25, "rgba(244, 63, 94, 0.08)");
      waveGrad.addColorStop(0.5, "rgba(245, 158, 11, 0.18)");
      waveGrad.addColorStop(0.75, "rgba(251, 146, 60, 0.10)");
      waveGrad.addColorStop(1, "rgba(252, 248, 245, 0)");
    } else if (mode === "evening") {
      // Golden Hour Sunset Solar Wave Crest (warm amber, honey gold, soft blush)
      waveGrad.addColorStop(0, "rgba(26, 19, 14, 0)");
      waveGrad.addColorStop(0.2, "rgba(251, 113, 133, 0.14)"); // Soft blush
      waveGrad.addColorStop(0.45, "rgba(245, 158, 11, 0.28)"); // Radiant golden amber
      waveGrad.addColorStop(0.7, "rgba(251, 191, 36, 0.24)");  // Honey yellow
      waveGrad.addColorStop(0.88, "rgba(254, 240, 138, 0.15)"); // Saffron gold highlight
      waveGrad.addColorStop(1, "rgba(26, 19, 14, 0)");
    } else if (mode === "dark") {
      // Complementing Dark Aurora Wave Sweep
      waveGrad.addColorStop(0, "rgba(8, 8, 10, 0)");
      waveGrad.addColorStop(0.25, "rgba(79, 70, 229, 0.06)");
      waveGrad.addColorStop(0.5, "rgba(99, 102, 241, 0.15)");
      waveGrad.addColorStop(0.75, "rgba(14, 165, 233, 0.08)");
      waveGrad.addColorStop(1, "rgba(8, 8, 10, 0)");
    } else {
      // Light Mode Subtle Shadow Swell
      waveGrad.addColorStop(0, "rgba(251, 251, 253, 0)");
      waveGrad.addColorStop(0.3, "rgba(15, 23, 42, 0.025)");
      waveGrad.addColorStop(0.5, "rgba(15, 23, 42, 0.07)");
      waveGrad.addColorStop(0.7, "rgba(15, 23, 42, 0.03)");
      waveGrad.addColorStop(1, "rgba(251, 251, 253, 0)");
    }

    ctx.fillStyle = waveGrad;
    ctx.fillRect(0, 0, w, h);

    // 3. Topographical contour ribs seen from an elevated perspective (decluttered on mobile)
    const numRows = w < 720 ? 15 : Math.min(34, Math.max(20, Math.floor(h / 36)));
    const rowSpacing = (h * 1.18) / numRows;
    const startY = -h * 0.08;

    ctx.lineWidth = 1;

    for (let r = 0; r < numRows; r++) {
      const baseY = startY + r * rowSpacing;
      const depthRatio = r / numRows;
      const baseAlpha = isDark ? (0.07 + depthRatio * 0.10) : (0.04 + depthRatio * 0.06);

      ctx.beginPath();
      let first = true;

      for (let x = -60; x <= w + 60; x += 20) {
        const d1 = x * 0.707 + baseY * 0.707;
        const d2 = x * 0.866 - baseY * 0.5;

        const wave1 = Math.sin(d1 * 0.003 - this.step * 1.4) * 22;
        const wave2 = Math.cos(d2 * 0.0022 - this.step * 0.85) * 16;
        const wave3 = Math.sin((x * 0.0038) + this.step * 0.6) * 8;

        let elevation = (wave1 + wave2 + wave3) * (0.65 + depthRatio * 0.75);

        const diagDist = (x + baseY) * 0.707;
        const distFromSweep = Math.abs(diagDist - sweepCenter);

        if (distFromSweep < sweepWidth) {
          const proximity = 1 - (distFromSweep / sweepWidth);
          elevation += Math.sin(proximity * Math.PI) * 38;
        }

        // Subtle topographic contour lift along active activity-ripple wavefronts
        if (this.ripples.length > 0) {
          for (let rp = 0; rp < this.ripples.length; rp++) {
            const rip = this.ripples[rp];
            const distToCenter = Math.hypot(x - rip.x, baseY - rip.y);
            const band = Math.abs(distToCenter - rip.radius);
            if (band < 72) {
              const crest = Math.cos((band / 72) * (Math.PI * 0.5));
              const fade = 1 - (rip.life / rip.maxLife);
              elevation += crest * crest * 18 * rip.strength * fade;
            }
          }
        }

        const y = baseY - elevation;

        if (first) {
          ctx.moveTo(x, y);
          first = false;
        } else {
          ctx.lineTo(x, y);
        }
      }

      const rowDiag = baseY * 0.707;
      const rowDistFromSweep = Math.abs(rowDiag - sweepCenter);
      let rowAlpha = baseAlpha;
      if (rowDistFromSweep < sweepWidth) {
        rowAlpha += (1 - rowDistFromSweep / sweepWidth) * (isDark ? 0.35 : 0.16);
      }

      if (mode === "morning") {
        ctx.strokeStyle = `rgba(217, 119, 6, ${Math.min(0.45, rowAlpha).toFixed(3)})`;
      } else if (mode === "evening") {
        ctx.strokeStyle = `rgba(251, 191, 36, ${Math.min(0.52, rowAlpha).toFixed(3)})`;
      } else if (mode === "dark") {
        ctx.strokeStyle = `rgba(224, 231, 255, ${Math.min(0.65, rowAlpha).toFixed(3)})`;
      } else {
        ctx.strokeStyle = `rgba(9, 9, 15, ${Math.min(0.4, rowAlpha).toFixed(3)})`;
      }
      ctx.stroke();
    }

    // 3b. Soft Drifting Cloud Shadows over Topographic Contours
    this._drawNatureCloudShadows(ctx, w, h, mode);

    // 4. Distinct Atmospheric Animation by Solar Theme
    if (mode === "dark") {
      // Night: Aurora Borealis undulating curtains
      ctx.save();
      ctx.globalCompositeOperation = "screen";

      const auroraTime = this.step * 0.7;
      const boostFactor = 1 + this.auroraBoost * 0.65;
      this.auroraBoost = Math.max(0, this.auroraBoost * 0.965 - 0.002);
      const auroraCurtains = [
        { r: 16, g: 185, b: 129, baseH: 260, speed: 0.8, amp: 55, alpha: 0.22 * boostFactor },
        { r: 6, g: 182, b: 212, baseH: 310, speed: 0.6, amp: 45, alpha: 0.18 * boostFactor },
        { r: 139, g: 92, b: 246, baseH: 360, speed: 0.5, amp: 65, alpha: 0.20 * boostFactor },
        { r: 236, g: 72, b: 153, baseH: 220, speed: 0.9, amp: 35, alpha: 0.14 * boostFactor }
      ];

      auroraCurtains.forEach((c, idx) => {
        ctx.beginPath();
        let firstA = true;
        for (let x = -40; x <= w + 40; x += 16) {
          const wave1 = Math.sin(x * 0.0035 + auroraTime * c.speed + idx * 1.4) * c.amp;
          const wave2 = Math.cos(x * 0.0018 - auroraTime * (c.speed * 0.7) + idx * 0.8) * (c.amp * 0.55);
          const wave3 = Math.sin(x * 0.006 + auroraTime * 0.4) * 18;
          const y = c.baseH + wave1 + wave2 + wave3;
          if (firstA) {
            ctx.moveTo(x, y);
            firstA = false;
          } else {
            ctx.lineTo(x, y);
          }
        }
        ctx.lineTo(w + 40, 0);
        ctx.lineTo(-40, 0);
        ctx.closePath();

        const aGrad = ctx.createLinearGradient(0, 0, 0, c.baseH + c.amp);
        aGrad.addColorStop(0, `rgba(${c.r}, ${c.g}, ${c.b}, ${c.alpha * 0.65})`);
        aGrad.addColorStop(0.35, `rgba(${c.r}, ${c.g}, ${c.b}, ${c.alpha})`);
        aGrad.addColorStop(0.7, `rgba(${c.r}, ${c.g}, ${c.b}, ${c.alpha * 0.4})`);
        aGrad.addColorStop(1, `rgba(${c.r}, ${c.g}, ${c.b}, 0)`);

        ctx.fillStyle = aGrad;
        ctx.fill();
      });

      ctx.restore();

      // 5. Night Zenith Star Glints & Shooting Stars
      this.updateAndDrawNightMeteors(ctx, w, h);

    } else if (mode === "morning") {
      // Dawn/Sunrise: Radiant rising morning sun rays (base dawnWash cached on _natureStaticCanvas)
      ctx.save();
      const dawnTime = this.step * 0.35;

      // Rising Sun Core Radiance
      const sunX = w * 0.68;
      const sunY = 130 + Math.sin(dawnTime * 0.8) * 8;
      const sunRadius = 260;
      const sunGrad = ctx.createRadialGradient(sunX, sunY, 15, sunX, sunY, sunRadius);
      sunGrad.addColorStop(0, "rgba(251, 191, 36, 0.42)");
      sunGrad.addColorStop(0.3, "rgba(245, 158, 11, 0.25)");
      sunGrad.addColorStop(0.65, "rgba(244, 63, 94, 0.10)");
      sunGrad.addColorStop(1, "rgba(252, 248, 245, 0)");
      ctx.fillStyle = sunGrad;
      ctx.beginPath();
      ctx.arc(sunX, sunY, sunRadius, 0, Math.PI * 2);
      ctx.fill();

      // Soft Morning Dawn Rays Sweeping Diagonally
      ctx.globalCompositeOperation = "screen";
      for (let ray = 0; ray < 5; ray++) {
        const rayAngle = (ray * 0.22) + Math.sin(dawnTime * 0.6 + ray) * 0.05;
        const rx = sunX + Math.cos(rayAngle) * 600;
        const ry = sunY + Math.sin(rayAngle) * 450;
        const rayGrad = ctx.createLinearGradient(sunX, sunY, rx, ry);
        rayGrad.addColorStop(0, "rgba(253, 230, 138, 0.24)");
        rayGrad.addColorStop(0.6, "rgba(251, 146, 60, 0.08)");
        rayGrad.addColorStop(1, "rgba(255, 255, 255, 0)");
        ctx.fillStyle = rayGrad;
        ctx.beginPath();
        ctx.moveTo(sunX, sunY);
        ctx.lineTo(rx - 80, ry);
        ctx.lineTo(rx + 80, ry);
        ctx.closePath();
        ctx.fill();
      }

      ctx.restore();

      // 5. Morning Thermal Updraft: Backlit Dandelion Seeds & Sun Motes
      this.updateAndDrawMorningSeeds(ctx, w, h);

    } else if (mode === "evening") {
      // Golden Hour: Radiant low-sun radiance & horizon ribbons (static duskWash/velvetWash cached)
      ctx.save();
      const duskTime = this.step * 0.42;

      // 3. Low Golden Sun Radiance
      const sunX = w * 0.32;
      const sunY = 160 + Math.sin(duskTime * 0.6) * 10;
      const sunRadius = 290;
      const sunGrad = ctx.createRadialGradient(sunX, sunY, 18, sunX, sunY, sunRadius);
      sunGrad.addColorStop(0, "rgba(254, 240, 138, 0.42)");    // Radiant soft yellow core
      sunGrad.addColorStop(0.3, "rgba(251, 191, 36, 0.28)");   // Honey gold halo
      sunGrad.addColorStop(0.65, "rgba(245, 158, 11, 0.16)");  // Warm amber aura
      sunGrad.addColorStop(0.88, "rgba(251, 113, 133, 0.08)"); // Soft blush rim
      sunGrad.addColorStop(1, "rgba(26, 19, 14, 0)");
      ctx.fillStyle = sunGrad;
      ctx.beginPath();
      ctx.arc(sunX, sunY, sunRadius, 0, Math.PI * 2);
      ctx.fill();

      // 4. Undulating Golden Hour Horizon Ribbons (Honey gold, amber, soft blush)
      const ribbonLayers = [
        { y: 120, amp: 26, r: 254, g: 240, b: 138, alpha: 0.28, speed: 0.35 }, // Pale honey yellow
        { y: 175, amp: 32, r: 251, g: 191, b: 36, alpha: 0.26, speed: 0.50 },  // Honey gold
        { y: 240, amp: 38, r: 245, g: 158, b: 11, alpha: 0.22, speed: 0.32 },  // Warm amber
        { y: 310, amp: 30, r: 251, g: 113, b: 133, alpha: 0.18, speed: 0.42 }  // Soft blush ribbon
      ];

      ribbonLayers.forEach((rl, rIdx) => {
        const offset = duskTime * rl.speed * 160;
        ctx.beginPath();
        let firstR = true;
        for (let x = -40; x <= w + 40; x += 18) {
          const sx = x - offset;
          const ry = rl.y + Math.sin(sx * 0.0035 + rIdx * 1.8) * rl.amp + Math.cos(sx * 0.007) * 14;
          if (firstR) {
            ctx.moveTo(x, ry);
            firstR = false;
          } else {
            ctx.lineTo(x, ry);
          }
        }
        ctx.lineTo(w + 40, 0);
        ctx.lineTo(-40, 0);
        ctx.closePath();

        const rGrad = ctx.createLinearGradient(0, 0, 0, rl.y + rl.amp + 45);
        rGrad.addColorStop(0, `rgba(${rl.r}, ${rl.g}, ${rl.b}, ${rl.alpha * 0.85})`);
        rGrad.addColorStop(0.65, `rgba(${rl.r}, ${rl.g}, ${rl.b}, ${rl.alpha * 0.35})`);
        rGrad.addColorStop(1, `rgba(${rl.r}, ${rl.g}, ${rl.b}, 0)`);
        ctx.fillStyle = rGrad;
        ctx.fill();
      });

      // 5. Blowing Leaves Wind-Gust Particle Engine (Golden Hour breeze "every once in a while")
      this.updateAndDrawLeaves(ctx, w, h);

      ctx.restore();

    } else {
      // Daytime: Soft Airy Celestial Sky Wash & Cirrus Clouds
      ctx.save();

      const skyGrad = ctx.createLinearGradient(0, 0, 0, 380);
      skyGrad.addColorStop(0, "rgba(212, 228, 248, 0.55)");
      skyGrad.addColorStop(0.4, "rgba(226, 237, 252, 0.32)");
      skyGrad.addColorStop(0.75, "rgba(242, 247, 253, 0.15)");
      skyGrad.addColorStop(1, "rgba(251, 251, 253, 0)");
      ctx.fillStyle = skyGrad;
      ctx.fillRect(0, 0, w, 380);

      const cirrusTime = this.step * 0.22;
      const cirrusLayers = [
        { y: 80, amp: 20, freq: 0.003, alpha: 0.26, speed: 0.25 },
        { y: 135, amp: 26, freq: 0.0022, alpha: 0.20, speed: 0.40 },
        { y: 190, amp: 32, freq: 0.0016, alpha: 0.15, speed: 0.55 }
      ];

      cirrusLayers.forEach((cl, cIdx) => {
        const cOffset = cirrusTime * cl.speed * 180;
        ctx.beginPath();
        let firstCirrus = true;
        for (let x = -40; x <= w + 40; x += 16) {
          const sx = x - cOffset;
          const cy = cl.y + Math.sin(sx * cl.freq + cIdx * 1.5) * cl.amp + Math.cos(sx * cl.freq * 2.1) * (cl.amp * 0.35);
          if (firstCirrus) {
            ctx.moveTo(x, cy);
            firstCirrus = false;
          } else {
            ctx.lineTo(x, cy);
          }
        }
        ctx.lineTo(w + 40, 0);
        ctx.lineTo(-40, 0);
        ctx.closePath();

        const cirrusGrad = ctx.createLinearGradient(0, 0, 0, cl.y + cl.amp + 35);
        cirrusGrad.addColorStop(0, `rgba(255, 255, 255, ${cl.alpha * 1.25})`);
        cirrusGrad.addColorStop(0.55, `rgba(240, 246, 255, ${cl.alpha * 0.7})`);
        cirrusGrad.addColorStop(1, "rgba(255, 255, 255, 0)");
        ctx.fillStyle = cirrusGrad;
        ctx.fill();
      });

      const cloudTime = this.step * 0.38;
      const cloudLayers = [
        { baseH: 150, speed: 0.32, interval: 320, radius: 100, shadow: "185, 204, 228", body: "255, 255, 255", alpha: 0.44 },
        { baseH: 220, speed: 0.55, interval: 370, radius: 120, shadow: "176, 198, 224", body: "255, 255, 255", alpha: 0.52 },
        { baseH: 290, speed: 0.80, interval: 430, radius: 135, shadow: "168, 192, 218", body: "255, 255, 255", alpha: 0.40 }
      ];

      const isEcoCloud = (typeof App !== "undefined" && App.getPerfProfile && App.getPerfProfile() === "eco") || this.isMobileViewport();
      const cloudStep = isEcoCloud ? 36 : 18;

      cloudLayers.forEach((layer, lIdx) => {
        const drift = (cloudTime * layer.speed * 180);
        const span = layer.interval;
        const totalPuffs = Math.ceil(w / span) + 3;
        const puffSprite = this._getCloudPuffSprite(layer.body, layer.shadow, layer.alpha);

        ctx.beginPath();
        let firstDeck = true;
        for (let x = -60; x <= w + 60; x += cloudStep) {
          const sampleX = x - drift;
          const dy = layer.baseH + Math.sin(sampleX * 0.0032 + lIdx * 1.4) * 24 + Math.cos(sampleX * 0.007) * 12;
          if (firstDeck) {
            ctx.moveTo(x, dy);
            firstDeck = false;
          } else {
            ctx.lineTo(x, dy);
          }
        }
        ctx.lineTo(w + 60, 0);
        ctx.lineTo(-60, 0);
        ctx.closePath();

        const deckGrad = ctx.createLinearGradient(0, 0, 0, layer.baseH + 35);
        deckGrad.addColorStop(0, `rgba(${layer.body}, ${layer.alpha * 0.75})`);
        deckGrad.addColorStop(0.5, `rgba(${layer.shadow}, ${layer.alpha * 0.45})`);
        deckGrad.addColorStop(1, `rgba(${layer.shadow}, 0)`);
        ctx.fillStyle = deckGrad;
        ctx.fill();

        for (let i = -1; i < totalPuffs; i++) {
          const cx = (((i * span + drift) % (w + span * 2)) - span);
          const cy = layer.baseH + Math.sin(cx * 0.0028 + lIdx * 2.1) * 28;
          const r = layer.radius + Math.sin(i * 3.1 + lIdx) * 20;

          const clusterPuffs = isEcoCloud
            ? [
                { ox: 0, oy: 0, scale: 1.0 },
                { ox: -r * 0.52, oy: r * 0.12, scale: 0.78 },
                { ox: r * 0.52, oy: r * 0.10, scale: 0.80 }
              ]
            : [
                { ox: 0, oy: 0, scale: 1.0 },
                { ox: -r * 0.52, oy: r * 0.12, scale: 0.76 },
                { ox: r * 0.52, oy: r * 0.10, scale: 0.80 },
                { ox: -r * 0.24, oy: -r * 0.32, scale: 0.70 },
                { ox: r * 0.26, oy: -r * 0.28, scale: 0.68 }
              ];

          for (let pIdx = 0; pIdx < clusterPuffs.length; pIdx++) {
            const cp = clusterPuffs[pIdx];
            const px = cx + cp.ox;
            const py = cy + cp.oy;
            const pr = r * cp.scale;
            const boxSize = pr * (256 / 104);
            ctx.drawImage(puffSprite, px - boxSize * 0.5, py - boxSize * 0.456, boxSize, boxSize);
          }
        }
      });

      ctx.restore();

      // 5. Daytime Celestial Wildlife: skip bird flocks on mobile for battery & minimal calm
      if (!this.isMobileViewport()) {
        this.updateAndDrawDayBirds(ctx, w, h);
      }
    }

    // 5a & 5b. Skip heavy gliders & dynamic multi-bird flocks on mobile
    if (!this.isMobileViewport()) {
      this._updateAndDrawNatureGliders(ctx, w, h, mode, dt);
      this._updateAndDrawNaturePhenomena(ctx, w, h, mode, dt);
    } else {
      if (this.birds.length) this.birds = [];
      if (this.naturePhenomena.length) this.naturePhenomena = [];
    }

    // 6. Activity-Reactive Atmospheric Light Ripples + Dashboard-Scoped Holiday Layer
    this._renderSharedPostDraw(ctx, w, h, mode, dt);
  },

  _renderSharedPostDraw(ctx, w, h, mode, dt) {
    this.updateAndDrawActivityRipples(ctx, w, h, mode);
    if (typeof HolidayThemes !== "undefined") {
      if (HolidayThemes.renderBackgroundLayer) {
        HolidayThemes.renderBackgroundLayer(ctx, w, h, this.getWorldMode(), mode, dt, this.step);
      }
      if (HolidayThemes.clearDashboardLayer) {
        HolidayThemes.clearDashboardLayer();
      }
    }
  },

  triggerLeafGust(now, w, h) {
    this.gustActive = true;
    this.gustEndTime = now + 5000 + Math.random() * 2500; // Gust lasts 5 to 7.5 seconds
    this.gustSpawnCount = 0;
    this.maxGustLeaves = 14 + Math.floor(Math.random() * 8); // 14 to 21 leaves
    // Spawn initial burst of 3-5 leaves immediately across different entry points
    const burstCount = 3 + Math.floor(Math.random() * 3);
    for (let i = 0; i < burstCount; i++) {
      this.spawnLeaf(w, h, true);
    }
  },

  spawnLeaf(w, h, isBurst) {
    // Leaf colors in Golden Hour harmony: honey gold, warm amber, radiant yellow, soft blush, russet
    const leafPalettes = [
      { r: 251, g: 191, b: 36, alpha: 0.85 },  // Honey gold
      { r: 245, g: 158, b: 11, alpha: 0.80 },  // Warm amber
      { r: 254, g: 240, b: 138, alpha: 0.88 }, // Radiant honey yellow
      { r: 251, g: 113, b: 133, alpha: 0.75 }, // Soft sunset blush
      { r: 217, g: 119, b: 6, alpha: 0.78 }    // Deep golden russet
    ];
    const color = leafPalettes[Math.floor(Math.random() * leafPalettes.length)];

    // Start offscreen to the left or top-left
    const startX = isBurst ? (-10 - Math.random() * 60) : (-30 - Math.random() * 120);
    const startY = Math.random() * (h * 0.80) - 20;

    this.leaves.push({
      x: startX,
      y: startY,
      vx: 3.0 + Math.random() * 2.8, // Drifting across screen with gust speed
      vy: 0.4 + Math.random() * 1.4, // Gentle descent
      size: 11 + Math.random() * 10, // 11px - 21px
      aspect: 0.42 + Math.random() * 0.16,
      angle: Math.random() * Math.PI * 2,
      rotSpeed: (Math.random() - 0.42) * 0.05,
      flutter: Math.random() * Math.PI * 2,
      flutterSpeed: 0.045 + Math.random() * 0.055,
      wobble: Math.random() * Math.PI * 2,
      wobbleSpeed: 0.025 + Math.random() * 0.035,
      wobbleAmp: 1.2 + Math.random() * 1.6,
      color: color
    });
    this.gustSpawnCount++;
  },

  updateAndDrawLeaves(ctx, w, h) {
    const now = performance.now();

    // Initialize or schedule gust timing
    if (!this.nextGustTime) {
      // First gust starts quickly (within 1.2s) so the user experiences it without delay
      this.nextGustTime = now + 1200;
    }

    if (!this.gustActive && now >= this.nextGustTime) {
      this.triggerLeafGust(now, w, h);
    } else if (this.gustActive) {
      // Spawn subsequent leaves gradually across the gust
      if (this.gustSpawnCount < this.maxGustLeaves && Math.random() < 0.22) {
        this.spawnLeaf(w, h, false);
      }
      if (now >= this.gustEndTime) {
        this.gustActive = false;
        // Schedule next breeze every 10 to 16 seconds ("every once in a while")
        this.nextGustTime = now + 10000 + Math.random() * 6000;
      }
    }

    if (this.leaves.length === 0) return;

    // Draw and update leaves
    const alive = [];
    for (let i = 0; i < this.leaves.length; i++) {
      const leaf = this.leaves[i];

      // Physics update
      leaf.wobble += leaf.wobbleSpeed;
      leaf.flutter += leaf.flutterSpeed;
      leaf.angle += leaf.rotSpeed;

      leaf.x += leaf.vx + Math.sin(leaf.wobble) * 0.7;
      leaf.y += leaf.vy + Math.cos(leaf.wobble) * leaf.wobbleAmp;

      // Check bounds
      if (leaf.x > w + 60 || leaf.y > h + 60) {
        continue; // Leaf blown offscreen
      }
      alive.push(leaf);

      // Render stylized fluttering leaf with 3D flip effect
      ctx.save();
      ctx.translate(leaf.x, leaf.y);
      ctx.rotate(leaf.angle);

      // 3D flip tumble factor
      const flip = Math.cos(leaf.flutter);
      ctx.scale(flip, 1);

      const hl = leaf.size;
      const hw = leaf.size * leaf.aspect;

      // Leaf body
      ctx.beginPath();
      ctx.moveTo(0, -hl);
      ctx.bezierCurveTo(hw * 1.35, -hl * 0.35, hw * 1.25, hl * 0.45, 0, hl);
      ctx.bezierCurveTo(-hw * 1.25, hl * 0.45, -hw * 1.35, -hl * 0.35, 0, -hl);
      ctx.closePath();

      const alpha = leaf.color.alpha * (0.35 + 0.65 * Math.abs(flip));
      ctx.fillStyle = `rgba(${leaf.color.r}, ${leaf.color.g}, ${leaf.color.b}, ${alpha.toFixed(3)})`;
      ctx.fill();

      // Subtle leaf spine/vein
      ctx.beginPath();
      ctx.moveTo(0, -hl * 0.85);
      ctx.lineTo(0, hl * 0.80);
      ctx.strokeStyle = `rgba(255, 255, 255, ${(0.28 * Math.abs(flip)).toFixed(3)})`;
      ctx.lineWidth = 0.8;
      ctx.stroke();

      ctx.restore();
    }
    this.leaves = alive;
  },

  // --- MORNING THEME: Backlit Dandelion Seeds & Warm Sun Motes ---
  triggerMorningThermal(now, w, h) {
    this.morningGustActive = true;
    this.morningGustEndTime = now + 5200 + Math.random() * 2400;
    this.morningSpawnCount = 0;
    this.maxMorningSeeds = 12 + Math.floor(Math.random() * 6);
    const burst = 3 + Math.floor(Math.random() * 2);
    for (let i = 0; i < burst; i++) {
      this.spawnMorningSeed(w, h, true);
    }
  },

  spawnMorningSeed(w, h, isBurst) {
    const isMote = Math.random() < 0.35;
    this.dandelions.push({
      isMote,
      x: isBurst ? (-10 + Math.random() * (w * 0.35)) : (-25 - Math.random() * 80),
      y: h * (0.28 + Math.random() * 0.56),
      vx: isMote ? (0.8 + Math.random() * 1.1) : (1.25 + Math.random() * 1.45),
      vy: -(0.22 + Math.random() * 0.52), // Rising on warm sunrise thermal updrafts
      size: isMote ? (1.8 + Math.random() * 2.2) : (6.5 + Math.random() * 4.5),
      sway: Math.random() * Math.PI * 2,
      swaySpeed: 0.02 + Math.random() * 0.025,
      tilt: (Math.random() - 0.5) * 0.45,
      alpha: isMote ? (0.42 + Math.random() * 0.30) : (0.58 + Math.random() * 0.25)
    });
    this.morningSpawnCount++;
  },

  updateAndDrawMorningSeeds(ctx, w, h) {
    const now = performance.now();
    if (!this.nextMorningGustTime) {
      this.nextMorningGustTime = now + 1300;
    }
    if (!this.morningGustActive && now >= this.nextMorningGustTime) {
      this.triggerMorningThermal(now, w, h);
    } else if (this.morningGustActive) {
      if (this.morningSpawnCount < this.maxMorningSeeds && Math.random() < 0.18) {
        this.spawnMorningSeed(w, h, false);
      }
      if (now >= this.morningGustEndTime) {
        this.morningGustActive = false;
        this.nextMorningGustTime = now + 10000 + Math.random() * 6000;
      }
    }

    if (this.dandelions.length === 0) return;

    const alive = [];
    for (let i = 0; i < this.dandelions.length; i++) {
      const p = this.dandelions[i];
      p.sway += p.swaySpeed;
      p.x += p.vx + Math.sin(p.sway * 0.8) * 0.35;
      p.y += p.vy + Math.cos(p.sway) * 0.35;

      if (p.x > w + 50 || p.y < -50) continue;
      alive.push(p);

      ctx.save();
      ctx.translate(p.x, p.y);
      const pulse = 0.78 + 0.22 * Math.sin(p.sway * 1.4);

      if (p.isMote) {
        // Warm luminous pollen / dew mote
        const g = ctx.createRadialGradient(0, 0, 0, 0, 0, p.size * 2.4);
        g.addColorStop(0, `rgba(251, 191, 36, ${(p.alpha * pulse).toFixed(3)})`);
        g.addColorStop(0.5, `rgba(244, 63, 94, ${(p.alpha * 0.35 * pulse).toFixed(3)})`);
        g.addColorStop(1, "rgba(255, 255, 255, 0)");
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(0, 0, p.size * 2.4, 0, Math.PI * 2);
        ctx.fill();
      } else {
        // Feathered dandelion seed parachute catching sunrise light
        ctx.rotate(p.tilt + Math.sin(p.sway) * 0.16);
        const s = p.size;
        const a = p.alpha * pulse;

        // Soft sunlit glow halo around pappus head
        const halo = ctx.createRadialGradient(0, -s * 0.75, 1, 0, -s * 0.75, s * 1.15);
        halo.addColorStop(0, `rgba(254, 243, 199, ${(a * 0.55).toFixed(3)})`);
        halo.addColorStop(1, "rgba(251, 191, 36, 0)");
        ctx.fillStyle = halo;
        ctx.beginPath();
        ctx.arc(0, -s * 0.75, s * 1.15, 0, Math.PI * 2);
        ctx.fill();

        // Stalk & amber seed achene
        ctx.strokeStyle = `rgba(180, 83, 9, ${(a * 0.65).toFixed(3)})`;
        ctx.lineWidth = 0.9;
        ctx.beginPath();
        ctx.moveTo(0, s * 0.55);
        ctx.lineTo(0, -s * 0.55);
        ctx.stroke();

        ctx.fillStyle = `rgba(217, 119, 6, ${(a * 0.9).toFixed(3)})`;
        ctx.beginPath();
        ctx.ellipse(0, s * 0.65, 1.3, 2.2, 0, 0, Math.PI * 2);
        ctx.fill();

        // Gossamer pappus silk filaments fanned at crown
        ctx.strokeStyle = `rgba(245, 158, 11, ${(a * 0.72).toFixed(3)})`;
        ctx.lineWidth = 0.7;
        const rays = [-0.85, -0.45, 0, 0.45, 0.85];
        rays.forEach((ang) => {
          const rx = Math.sin(ang) * (s * 0.85);
          const ry = -s * 0.55 - Math.cos(ang) * (s * 0.45);
          ctx.beginPath();
          ctx.moveTo(0, -s * 0.55);
          ctx.lineTo(rx, ry);
          ctx.stroke();
        });
      }
      ctx.restore();
    }
    this.dandelions = alive;
  },

  // --- LIGHT / AFTERNOON THEME: Multi-Flock Articulated Swallow & Seabird Formations ---
  spawnDayFlock(w, h, opts = {}) {
    const fromLeft = typeof opts.fromLeft === "boolean" ? opts.fromLeft : (Math.random() < 0.62);
    const formation = opts.formation || (Math.random() < 0.58 ? "vee" : "loose");
    const count = opts.count || (formation === "vee" ? (5 + Math.floor(Math.random() * 4)) : (6 + Math.floor(Math.random() * 5)));
    const altBand = typeof opts.altBand === "number" ? opts.altBand : Math.floor(Math.random() * 3);
    const bandFrac = altBand === 0 ? (0.09 + Math.random() * 0.08) : (altBand === 1 ? (0.18 + Math.random() * 0.09) : (0.28 + Math.random() * 0.09));
    const baseY = Math.max(46, Math.min(h * bandFrac, h * 0.40));
    const bandDepth = altBand === 0 ? 0.62 : (altBand === 1 ? 0.88 : 1.12);
    const baseSpeed = (opts.boost ? 2.55 : (1.28 + Math.random() * 0.72)) * (0.82 + bandDepth * 0.28);
    const flockId = `flk_${Date.now()}_${Math.floor(Math.random() * 999)}`;

    for (let i = 0; i < count; i++) {
      const depth = Math.max(0.52, Math.min(1.28, bandDepth + (Math.random() - 0.5) * 0.22));
      let lag = 0;
      let yOff = 0;
      if (formation === "vee") {
        // Classic aerodynamic V-formation with slight natural asymmetry
        const rank = Math.ceil(i / 2);
        const side = i === 0 ? 0 : (i % 2 === 1 ? -1 : 1);
        lag = rank * (24 + Math.random() * 7) * depth;
        yOff = side * rank * (11 + Math.random() * 4) * depth;
      } else {
        // Loose drifting murmuration arc
        lag = i * (18 + Math.random() * 20) * depth;
        yOff = (Math.sin(i * 1.15) * 24 + (Math.random() - 0.5) * 22) * depth;
      }
      this.birds.push({
        flockId,
        formation,
        dir: fromLeft ? 1 : -1,
        x: fromLeft ? (-44 - lag) : (w + 44 + lag),
        y: baseY + yOff,
        vx: (fromLeft ? 1 : -1) * baseSpeed * (0.94 + Math.random() * 0.12),
        vy: (opts.vyBias || 0) + (Math.random() - 0.52) * 0.18,
        span: (9.5 + Math.random() * 4.5) * depth,
        depth,
        flapPhase: Math.random() * Math.PI * 2,
        flapSpeed: 0.125 + Math.random() * 0.045,
        glideClock: Math.floor(Math.random() * 210),
        glideCycle: 145 + Math.floor(Math.random() * 75),
        glideBank: (Math.random() - 0.5) * 0.26,
        tailSpread: 0.8 + Math.random() * 0.35,
        alpha: 0.24 + depth * 0.24,
        hueKind: altBand === 2 ? "warm" : (altBand === 0 ? "haze" : "slate")
      });
    }
  },

  _drawNatureCloudShadows(ctx, w, h, mode) {
    if (!ctx || w <= 0 || h <= 0) return;
    const reducedMotion = Boolean(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
    const t = reducedMotion ? 0 : this.step;
    const specs = [
      { seed: 0.14, speed: 6.5, yFrac: 0.34, rxFrac: 0.20, ryFrac: 0.085, rot: -0.07, scale: 1.0 },
      { seed: 0.42, speed: 4.8, yFrac: 0.52, rxFrac: 0.25, ryFrac: 0.105, rot: 0.05, scale: 0.92 },
      { seed: 0.68, speed: 7.4, yFrac: 0.66, rxFrac: 0.18, ryFrac: 0.078, rot: -0.04, scale: 0.85 },
      { seed: 0.91, speed: 5.5, yFrac: 0.44, rxFrac: 0.22, ryFrac: 0.090, rot: 0.06, scale: 0.78 }
    ];
    let shadowRgb = "32, 62, 54";
    let baseAlpha = 0.078;
    if (mode === "morning") {
      shadowRgb = "36, 74, 68";
      baseAlpha = 0.068;
    } else if (mode === "evening") {
      shadowRgb = "44, 34, 66";
      baseAlpha = 0.072;
    } else if (mode === "dark") {
      shadowRgb = "8, 18, 30";
      baseAlpha = 0.085;
    }

    ctx.save();
    for (let i = 0; i < specs.length; i++) {
      const sp = specs[i];
      const rx = Math.max(95, w * sp.rxFrac);
      const ry = Math.max(36, h * sp.ryFrac);
      const spanW = w + rx * 2.4;
      const cx = ((sp.seed * spanW + t * sp.speed) % spanW) - rx * 1.2;
      const cy = h * sp.yFrac + Math.sin(t * 0.14 + i * 1.7) * (h * 0.014);
      const a = baseAlpha * sp.scale;

      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(sp.rot);
      ctx.scale(1, ry / Math.max(1, rx));
      const sg = ctx.createRadialGradient(0, 0, rx * 0.08, 0, 0, rx);
      sg.addColorStop(0, `rgba(${shadowRgb}, ${a.toFixed(3)})`);
      sg.addColorStop(0.55, `rgba(${shadowRgb}, ${(a * 0.52).toFixed(3)})`);
      sg.addColorStop(1, `rgba(${shadowRgb}, 0)`);
      ctx.fillStyle = sg;
      ctx.beginPath();
      ctx.arc(0, 0, rx, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
    ctx.restore();
  },

  _updateAndDrawNatureGliders(ctx, w, h, mode, dt) {
    if (!ctx || w < 720 || mode === "dark" || this.isMobileViewport()) return;
    const reducedMotion = Boolean(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
    if (reducedMotion) return;

    if (!Array.isArray(this.natureGliders) || this.natureGliders.length === 0 || Math.abs((this._natureGlidersW || 0) - w) > 260) {
      this._natureGlidersW = w;
      this.natureGliders = [
        {
          x: w * 0.22,
          y: h * 0.17,
          dir: 1,
          speed: 14.5,
          phase: 0.4,
          phaseRate: 0.42,
          span: 17.5,
          depth: 0.92
        },
        {
          x: w * 0.78,
          y: h * 0.25,
          dir: -1,
          speed: 11.2,
          phase: 2.3,
          phaseRate: 0.35,
          span: 13.8,
          depth: 0.68
        }
      ];
    }

    const safeDt = Math.min(0.05, Math.max(0.004, Number(dt) || 0.016));
    const highlightCol = mode === "evening" ? "rgba(255, 214, 170, 0.65)" : "rgba(255, 255, 255, 0.72)";
    const silhouetteCol = mode === "evening" ? "rgba(58, 48, 72, 0.44)" : "rgba(52, 78, 86, 0.42)";
    const wispCol = mode === "evening" ? "rgba(254, 215, 170, 0.18)" : "rgba(255, 255, 255, 0.20)";

    ctx.save();
    for (let i = 0; i < this.natureGliders.length; i++) {
      const g = this.natureGliders[i];
      g.phase += safeDt * g.phaseRate;
      const vx = g.dir * g.speed + Math.cos(g.phase) * 2.4;
      const vy = Math.sin(g.phase * 1.15) * 3.1;
      g.x += vx * safeDt;
      g.y += vy * safeDt;
      if (g.y < h * 0.10) g.y += 6 * safeDt;
      if (g.y > h * 0.35) g.y -= 6 * safeDt;

      if (g.dir > 0 && g.x > w + 48) {
        g.x = -48;
        g.y = h * (0.14 + ((i * 0.08 + 0.04) % 0.18));
      } else if (g.dir < 0 && g.x < -48) {
        g.x = w + 48;
        g.y = h * (0.14 + ((i * 0.08 + 0.04) % 0.18));
      }

      const bank = Math.sin(g.phase) * 0.22;
      const halfSpan = g.span * 0.72;
      const cosB = Math.cos(bank);
      const sinB = Math.sin(bank);
      // Oblique 3/4 ridge-soaring perspective: long slender gull-dihedral wings + compact streamlined nose/tail boom
      const lwX = -g.dir * 2.2 - halfSpan * cosB * 0.92;
      const lwY = -halfSpan * (0.28 + sinB * 0.34);
      const rwX = -g.dir * 1.6 + halfSpan * cosB * 0.92;
      const rwY = halfSpan * (0.22 - sinB * 0.26);
      const noseX = g.dir * 5.2 * g.depth;
      const noseY = 0.8 * g.depth;
      const tailX = -g.dir * 7.2 * g.depth;
      const tailY = -1.6 * g.depth;

      ctx.save();
      ctx.translate(g.x, g.y);
      ctx.globalAlpha = 0.62 * g.depth + 0.24;

      // Delicate fading wingtip thermal wisps
      ctx.strokeStyle = wispCol;
      ctx.lineWidth = 0.75;
      [[lwX, lwY], [rwX, rwY]].forEach(([wx, wy]) => {
        ctx.beginPath();
        ctx.moveTo(wx, wy);
        ctx.quadraticCurveTo(wx - g.dir * 9, wy - 0.6, wx - g.dir * 19, wy - 1.1);
        ctx.stroke();
      });

      // Slender sailplane main wing with gentle upward dihedral arch & tapered tips
      ctx.strokeStyle = silhouetteCol;
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      ctx.lineWidth = 1.55 * g.depth;
      ctx.beginPath();
      ctx.moveTo(lwX, lwY);
      ctx.quadraticCurveTo(-g.dir * 0.4, 0.5, rwX, rwY);
      ctx.stroke();

      // Sunlit upper-wing rim highlight
      ctx.strokeStyle = highlightCol;
      ctx.lineWidth = 0.75 * g.depth;
      ctx.beginPath();
      ctx.moveTo(lwX, lwY - 0.55);
      ctx.quadraticCurveTo(-g.dir * 0.4, -0.1, rwX, rwY - 0.55);
      ctx.stroke();

      // Streamlined fuselage pod & aft tail boom
      ctx.strokeStyle = silhouetteCol;
      ctx.lineWidth = 1.6 * g.depth;
      ctx.beginPath();
      ctx.moveTo(tailX, tailY);
      ctx.lineTo(noseX, noseY);
      ctx.stroke();
      ctx.fillStyle = silhouetteCol;
      ctx.beginPath();
      ctx.ellipse(g.dir * 2.1 * g.depth, 0.3 * g.depth, 2.2 * g.depth, 0.85 * g.depth, 0.14 * g.dir, 0, Math.PI * 2);
      ctx.fill();
      // Canopy gleam
      ctx.fillStyle = highlightCol;
      ctx.beginPath();
      ctx.ellipse(g.dir * 2.5 * g.depth, 0.0, 1.05 * g.depth, 0.42 * g.depth, 0.14 * g.dir, 0, Math.PI * 2);
      ctx.fill();

      // Swept vertical fin + T-tail stabilizer
      ctx.strokeStyle = silhouetteCol;
      ctx.lineWidth = 1.0 * g.depth;
      ctx.beginPath();
      ctx.moveTo(tailX + g.dir * 0.6, tailY);
      ctx.lineTo(tailX - g.dir * 0.6, tailY - 2.6 * g.depth);
      ctx.moveTo(tailX - g.dir * 1.9, tailY - 2.5 * g.depth);
      ctx.lineTo(tailX + g.dir * 0.8, tailY - 2.7 * g.depth);
      ctx.stroke();

      ctx.restore();
    }
    ctx.restore();
  },

  updateAndDrawDayBirds(ctx, w, h) {
    const now = performance.now();
    // Keep 2–3 staggered multi-altitude flocks alive simultaneously for a richer living sky
    const activeFlocks = new Set(this.birds.map(b => b.flockId || "legacy")).size;
    if (!this._flockSeeded) {
      this._flockSeeded = true;
      this.spawnDayFlock(w, h, { altBand: 0, formation: "vee", fromLeft: true, count: 6 });
      this.spawnDayFlock(w, h, { altBand: 2, formation: "loose", fromLeft: false, count: 5 });
      this.nextFlockTime = now + 5200 + Math.random() * 3400;
    }
    if (!this.nextFlockTime) {
      this.nextFlockTime = now + 900;
    }
    if (now >= this.nextFlockTime || activeFlocks < 2) {
      if (this.birds.length < 28 && activeFlocks < 3) {
        const altBand = (activeFlocks + Math.floor(Math.random() * 2)) % 3;
        this.spawnDayFlock(w, h, { altBand });
      }
      this.nextFlockTime = now + 5400 + Math.random() * 4800;
    }

    if (this.birds.length === 0) return;

    const mode = this.getThemeMode ? this.getThemeMode() : "light";
    const alive = [];
    for (let i = 0; i < this.birds.length; i++) {
      const b = this.birds[i];
      b.glideClock += 1;
      const cycle = b.glideCycle || 165;
      const inGlide = (b.glideClock % cycle) > (cycle * 0.44);
      const glideBlend = inGlide ? Math.min(1, ((b.glideClock % cycle) - cycle * 0.44) / 14) : 0;

      // Asymmetric realistic wingbeat: crisp snappy downstroke, slower feather-tuck recovery
      if (!inGlide) {
        b.flapPhase += b.flapSpeed * (Math.sin(b.flapPhase) > 0 ? 1.18 : 0.86);
      } else {
        const targetGlide = 0.22;
        b.flapPhase += (targetGlide - Math.sin(b.flapPhase)) * 0.09;
      }

      const thermalWave = Math.sin(b.glideClock * 0.026 + (b.depth || 1) * 1.4) * 0.16;
      const wingPower = inGlide ? 0 : Math.max(-0.18, -Math.cos(b.flapPhase) * 0.14);
      b.x += b.vx;
      b.y += b.vy + thermalWave + wingPower;

      if ((b.dir > 0 && b.x > w + 90) || (b.dir < 0 && b.x < -90) || b.y < -80 || b.y > h + 80) continue;
      alive.push(b);

      // Articulated 2-segment inner (wrist) + outer (primary tip) wing kinematics
      const flapSin = Math.sin(b.flapPhase);
      const innerLift = flapSin * b.span * 0.34;
      const outerLag = Math.sin(b.flapPhase - 0.52);
      const outerLift = outerLag * b.span * 0.56;
      const bankTilt = (b.glideBank || 0) * glideBlend + Math.sin(b.glideClock * 0.018) * 0.08;
      const d = b.dir || 1;
      const halfSpan = b.span;
      const wristX = halfSpan * 0.44;
      const tailLen = halfSpan * (0.40 + (b.tailSpread || 0.85) * 0.10);

      let strokeCol = `rgba(48, 66, 86, ${b.alpha.toFixed(3)})`;
      let rimCol = `rgba(255, 255, 255, ${(b.alpha * 0.42).toFixed(3)})`;
      if (mode === "evening") {
        strokeCol = b.hueKind === "haze"
          ? `rgba(88, 66, 92, ${(b.alpha * 0.82).toFixed(3)})`
          : `rgba(52, 34, 58, ${b.alpha.toFixed(3)})`;
        rimCol = `rgba(255, 214, 165, ${(b.alpha * 0.48).toFixed(3)})`;
      } else if (mode === "morning") {
        strokeCol = b.hueKind === "haze"
          ? `rgba(92, 108, 128, ${(b.alpha * 0.78).toFixed(3)})`
          : `rgba(60, 74, 92, ${b.alpha.toFixed(3)})`;
        rimCol = `rgba(255, 240, 220, ${(b.alpha * 0.46).toFixed(3)})`;
      } else if (b.hueKind === "haze") {
        strokeCol = `rgba(96, 118, 140, ${(b.alpha * 0.78).toFixed(3)})`;
      }

      ctx.save();
      ctx.translate(b.x, b.y);
      ctx.scale(d, 1);
      ctx.rotate(bankTilt);

      // Filled 2-segment silhouette: swept leading edge + tapered trailing edge for realistic solid wings
      const farScale = 0.86;
      const bodyLen = Math.max(2.6, halfSpan * 0.34);

      ctx.fillStyle = strokeCol;
      ctx.beginPath();
      // Left (far) wing leading edge -> tip -> trailing edge -> wrist
      ctx.moveTo(bodyLen * 0.35, -0.4);
      ctx.quadraticCurveTo(-wristX * 0.45, -innerLift * farScale - 1.3, -wristX, -innerLift * farScale - 0.6);
      ctx.quadraticCurveTo(-halfSpan * 0.78, -outerLift * farScale - 0.5, -halfSpan * 0.94, -outerLift * farScale + 0.8);
      ctx.quadraticCurveTo(-wristX * 1.15, -innerLift * farScale + 1.9, -bodyLen * 0.25, 0.95);
      // Forked swallowtail
      ctx.lineTo(-bodyLen * 0.7 - tailLen * 0.55, 1.85);
      ctx.lineTo(-bodyLen * 0.52, 0.75);
      ctx.lineTo(-bodyLen * 0.7 - tailLen * 0.48, -0.75);
      ctx.lineTo(-bodyLen * 0.22, -0.45);
      // Right (near) wing leading edge -> wrist -> primary tip -> trailing edge
      ctx.quadraticCurveTo(wristX * 0.52, -innerLift - 1.8, wristX, -innerLift - 0.8);
      ctx.quadraticCurveTo(halfSpan * 0.76, -outerLift - 0.6, halfSpan, -outerLift + 0.9);
      ctx.quadraticCurveTo(wristX * 1.12, -innerLift + 2.3, bodyLen * 0.52, 0.55);
      // Streamlined beak/head cap
      ctx.quadraticCurveTo(bodyLen * 1.05, 0.1, bodyLen * 0.35, -0.4);
      ctx.closePath();
      ctx.fill();

      // Subtle sunlit upper-wing edge glint on nearer flocks
      if ((b.depth || 1) >= 0.78) {
        ctx.strokeStyle = rimCol;
        ctx.lineWidth = Math.max(0.55, halfSpan * 0.055);
        ctx.lineCap = "round";
        ctx.beginPath();
        ctx.moveTo(-wristX * 0.85, -innerLift * farScale - 0.8);
        ctx.quadraticCurveTo(0, -1.0, wristX * 0.95, -innerLift - 0.9);
        ctx.stroke();
      }
      ctx.restore();
    }
    this.birds = alive;
  },

  // --- DARK / NIGHT THEME: Zenith Star Glints & Aurora Shooting Stars ---
  initNightStars(w, h) {
    this.stars = [];
    const starCount = 32;
    for (let i = 0; i < starCount; i++) {
      this.stars.push({
        x: Math.random() * w,
        y: Math.random() * Math.min(380, h * 0.55),
        r: 0.7 + Math.random() * 1.1,
        phase: Math.random() * Math.PI * 2,
        speed: 0.02 + Math.random() * 0.035,
        tint: Math.random() < 0.35 ? "165, 243, 252" : (Math.random() < 0.5 ? "167, 243, 208" : "226, 232, 240")
      });
    }
  },

  spawnMeteor(w, h, customColor = null) {
    const startX = w * (0.15 + Math.random() * 0.70);
    const startY = 15 + Math.random() * Math.min(180, h * 0.24);
    const dir = startX > w * 0.5 ? -1 : 1;
    const angle = dir > 0 ? (0.34 + Math.random() * 0.24) : (Math.PI - 0.34 - Math.random() * 0.24);
    const speed = 9.5 + Math.random() * 5.0;
    const isEmerald = Math.random() < 0.45;
    this.meteors.push({
      x: startX,
      y: startY,
      vx: Math.cos(angle) * speed,
      vy: Math.sin(angle) * speed,
      len: 75 + Math.random() * 65,
      life: 0,
      maxLife: 38 + Math.floor(Math.random() * 20),
      color: customColor || (isEmerald ? "110, 231, 183" : "125, 211, 252")
    });
  },

  updateAndDrawNightMeteors(ctx, w, h) {
    if (this.stars.length === 0) {
      this.initNightStars(w, h);
    }

    // Subtle twinkling high-altitude stars
    ctx.save();
    for (let i = 0; i < this.stars.length; i++) {
      const s = this.stars[i];
      s.phase += s.speed;
      const alpha = 0.14 + 0.38 * (0.5 + 0.5 * Math.sin(s.phase));
      ctx.fillStyle = `rgba(${s.tint}, ${alpha.toFixed(3)})`;
      ctx.beginPath();
      ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
      ctx.fill();
    }

    // Periodic shooting stars (every 6 to 11.5 seconds)
    const now = performance.now();
    if (!this.nextMeteorTime) {
      this.nextMeteorTime = now + 1200;
    }
    if (now >= this.nextMeteorTime) {
      this.spawnMeteor(w, h);
      if (Math.random() < 0.35) {
        // Occasional paired meteor streak shortly offset
        setTimeout(() => {
          if (this.getThemeMode() === "dark") this.spawnMeteor(this.width, this.height);
        }, 320);
      }
      this.nextMeteorTime = now + 6000 + Math.random() * 5500;
    }

    if (this.meteors.length > 0) {
      const alive = [];
      for (let i = 0; i < this.meteors.length; i++) {
        const m = this.meteors[i];
        m.x += m.vx;
        m.y += m.vy;
        m.life++;
        if (m.life >= m.maxLife) continue;
        alive.push(m);

        const progress = m.life / m.maxLife;
        const fade = progress < 0.18 ? (progress / 0.18) : (1 - (progress - 0.18) / 0.82);
        const speedMag = Math.hypot(m.vx, m.vy) || 1;
        const tailX = m.x - (m.vx / speedMag) * m.len * Math.min(1, progress * 3.5);
        const tailY = m.y - (m.vy / speedMag) * m.len * Math.min(1, progress * 3.5);

        const grad = ctx.createLinearGradient(tailX, tailY, m.x, m.y);
        grad.addColorStop(0, `rgba(${m.color}, 0)`);
        grad.addColorStop(0.65, `rgba(${m.color}, ${(fade * 0.45).toFixed(3)})`);
        grad.addColorStop(1, `rgba(255, 255, 255, ${(fade * 0.95).toFixed(3)})`);

        ctx.strokeStyle = grad;
        ctx.lineWidth = 1.8;
        ctx.lineCap = "round";
        ctx.beginPath();
        ctx.moveTo(tailX, tailY);
        ctx.lineTo(m.x, m.y);
        ctx.stroke();

        // Luminous meteor head glint
        const headGlow = ctx.createRadialGradient(m.x, m.y, 0, m.x, m.y, 6);
        headGlow.addColorStop(0, `rgba(255, 255, 255, ${(fade * 0.95).toFixed(3)})`);
        headGlow.addColorStop(0.5, `rgba(${m.color}, ${(fade * 0.45).toFixed(3)})`);
        headGlow.addColorStop(1, `rgba(${m.color}, 0)`);
        ctx.fillStyle = headGlow;
        ctx.beginPath();
        ctx.arc(m.x, m.y, 6, 0, Math.PI * 2);
        ctx.fill();
      }
      this.meteors = alive;
    }
    ctx.restore();
  },

  // --- v11.2 Activity-Reactive Background Canvas ---
  _parseActivityColor(colorStr, mode) {
    const defaults = {
      dark: "125, 211, 252",
      evening: "251, 191, 36",
      morning: "245, 158, 11",
      light: "59, 130, 246"
    };
    if (!colorStr || typeof colorStr !== "string") return defaults[mode] || defaults.light;
    const s = colorStr.trim();
    if (/^#([0-9a-f]{3}|[0-9a-f]{6})$/i.test(s)) {
      let hex = s.slice(1);
      if (hex.length === 3) hex = hex.split("").map(c => c + c).join("");
      let r = parseInt(hex.slice(0, 2), 16);
      let g = parseInt(hex.slice(2, 4), 16);
      let b = parseInt(hex.slice(4, 6), 16);
      const lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255;
      if ((mode === "dark" || mode === "evening") && lum < 0.28) {
        return defaults[mode] || "165, 243, 252";
      }
      if ((mode === "light" || mode === "morning") && lum > 0.88) {
        return defaults[mode] || "59, 130, 246";
      }
      return `${r}, ${g}, ${b}`;
    }
    return defaults[mode] || defaults.light;
  },

  pulseActivity({ kind = "complete", x = null, y = null, color = null } = {}) {
    const w = this.width || window.innerWidth;
    const h = this.height || window.innerHeight;
    const mode = this.getThemeMode();
    const rx = (typeof x === "number" && isFinite(x)) ? x : w * 0.5;
    const ry = (typeof y === "number" && isFinite(y)) ? y : h * 0.34;
    const rgb = this._parseActivityColor(color, mode);
    const isMajor = (kind === "queue_clear" || kind === "finalise");

    // 1. Expanding atmospheric light & topographic contour ripple
    this.ripples.push({
      x: rx,
      y: ry,
      radius: 18,
      maxRadius: isMajor ? Math.max(w, h) * 0.65 : Math.min(w, h) * 0.48,
      life: 0,
      maxLife: isMajor ? 78 : 54,
      color: rgb,
      strength: isMajor ? 1.35 : 0.9
    });
    if (this.ripples.length > 6) {
      this.ripples.shift();
    }

    const reducedMotion = Boolean(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
    if (reducedMotion) return;
    this.notifyActivity(2000);

    // Streamlined constant tick-off / lock-in reaction on mobile: single clean concentric light wave
    if (this.isMobileViewport()) {
      if (isMajor || kind === "complete") {
        this.ripples.push({
          x: rx,
          y: ry,
          radius: 10,
          maxRadius: Math.max(w, h) * 0.42,
          life: 6,
          maxLife: 48,
          color: rgb,
          strength: 0.72
        });
        if (this.ripples.length > 6) this.ripples.shift();
      }
      return;
    }

    const world = this.getWorldMode();
    if (world === "gateway" && typeof WorldGateway !== "undefined") {
      WorldGateway.pulseActivity({ kind, x: rx, y: ry, color });
      return;
    }
    if (world === "deep-blue" && typeof WorldDeepBlue !== "undefined") {
      WorldDeepBlue.pulseActivity({ kind, x: rx, y: ry, color });
      return;
    }

    // 1b. Streamlined Diurnal Thermal Bird Flock (6 Randomised Bird Species)
    if (kind === "complete" || isMajor) {
      this.spawnNaturePhenomenon(w, h, { mode });
    }

    // 2. Theme-authentic reactive atmospheric phenomenon (Nature)
    if (mode === "dark") {
      this.auroraBoost = Math.min(1.4, this.auroraBoost + (isMajor ? 0.95 : 0.55));
      const meteorCount = kind === "queue_clear" ? 3 : (kind === "finalise" ? 2 : 1);
      for (let i = 0; i < meteorCount; i++) {
        setTimeout(() => {
          if (this.getThemeMode() === "dark") {
            this.spawnMeteor(this.width || w, this.height || h, rgb);
          }
        }, i * 190);
      }
    } else if (mode === "morning") {
      const seedCount = isMajor ? 10 : 5;
      for (let i = 0; i < seedCount; i++) {
        this.dandelions.push({
          isMote: i % 2 === 0,
          x: Math.max(10, Math.min(w - 10, rx + (Math.random() - 0.5) * 140)),
          y: Math.max(30, Math.min(h - 20, ry + (Math.random() - 0.5) * 90)),
          vx: 0.9 + Math.random() * 1.5,
          vy: -(0.45 + Math.random() * 0.75),
          size: (i % 2 === 0) ? (2.2 + Math.random() * 2.4) : (6.5 + Math.random() * 4.5),
          sway: Math.random() * Math.PI * 2,
          swaySpeed: 0.025 + Math.random() * 0.025,
          tilt: (Math.random() - 0.5) * 0.45,
          alpha: 0.62 + Math.random() * 0.25
        });
      }
    } else if (mode === "evening") {
      const leafCount = isMajor ? 10 : 5;
      for (let i = 0; i < leafCount; i++) {
        this.spawnLeaf(w, h, true);
      }
    } else {
      // Light / Afternoon: dispatch soaring swallows gliding across the cloud deck
      const birdCount = isMajor ? 6 : 3;
      const fromLeft = rx < w * 0.6;
      const baseY = Math.max(55, Math.min(h * 0.34, ry * 0.65));
      const baseSpeed = 2.0 + Math.random() * 0.9;
      for (let i = 0; i < birdCount; i++) {
        const depth = 0.72 + Math.random() * 0.45;
        const lag = i * (22 + Math.random() * 16);
        this.birds.push({
          dir: fromLeft ? 1 : -1,
          x: fromLeft ? (-25 - lag) : (w + 25 + lag),
          y: baseY + (i - birdCount / 2) * 14 + (Math.random() - 0.5) * 14,
          vx: (fromLeft ? 1 : -1) * baseSpeed * (0.9 + depth * 0.35),
          vy: (Math.random() - 0.55) * 0.28,
          span: (9.5 + Math.random() * 4.5) * depth,
          flapPhase: Math.random() * Math.PI * 2,
          flapSpeed: 0.16 + Math.random() * 0.05,
          glideClock: Math.random() * 140,
          alpha: 0.28 + depth * 0.18
        });
      }
    }
  },

  triggerCelebration(variant = "confetti", combo = 1) {
    const w = this.width || window.innerWidth;
    const h = this.height || window.innerHeight;
    const mode = this.getThemeMode();
    const world = this.getWorldMode();
    this.notifyActivity(3200);

    // Multi-ring radial celebration wave
    this.pulseActivity({ kind: "finalise", x: w * 0.5, y: h * 0.36, color: null });
    if (world === "gateway" && typeof WorldGateway !== "undefined" && WorldGateway.triggerCelebration) {
      WorldGateway.triggerCelebration(variant, combo);
      return;
    }
    if (world === "deep-blue" && typeof WorldDeepBlue !== "undefined" && WorldDeepBlue.triggerCelebration) {
      WorldDeepBlue.triggerCelebration(variant, combo);
      return;
    }
    if (!this.isMobileViewport()) {
      // Nature celebration: joyful sweeping multi-flock + luminous atmospheric burst
      this.spawnDayFlock(w, h, { altBand: 1, formation: "vee", fromLeft: combo % 2 === 1, count: 7, boost: true, vyBias: -0.25 });
      if (mode === "dark") {
        this.auroraBoost = Math.min(1.6, (this.auroraBoost || 0) + 1.0);
        if (this.spawnMeteor) this.spawnMeteor(w, h, "254, 240, 138");
      } else if (mode === "evening") {
        for (let i = 0; i < 8; i++) this.spawnLeaf(w, h, true);
      } else if (mode === "morning") {
        for (let i = 0; i < 8; i++) {
          this.dandelions.push({
            isMote: true,
            x: w * (0.2 + Math.random() * 0.6),
            y: h * (0.3 + Math.random() * 0.4),
            vx: (Math.random() - 0.5) * 2.4,
            vy: -(0.8 + Math.random() * 1.4),
            size: 3 + Math.random() * 3.5,
            sway: Math.random() * Math.PI * 2,
            swaySpeed: 0.04,
            tilt: 0,
            alpha: 0.85
          });
        }
      }
    }
  },

  updateAndDrawActivityRipples(ctx, w, h, mode) {
    if (!this.ripples || this.ripples.length === 0) return;
    const isDark = (mode === "dark" || mode === "evening");
    const alive = [];

    ctx.save();
    if (isDark) ctx.globalCompositeOperation = "screen";

    for (let i = 0; i < this.ripples.length; i++) {
      const rp = this.ripples[i];
      rp.life++;
      if (rp.life >= rp.maxLife) continue;
      alive.push(rp);

      const t = rp.life / rp.maxLife;
      const eased = 1 - Math.pow(1 - t, 3);
      rp.radius = 18 + (rp.maxRadius - 18) * eased;
      const fade = Math.sin(Math.min(1, t * 4.5) * (Math.PI * 0.5)) * Math.pow(1 - t, 1.35);

      const outerR = rp.radius;
      const innerR = Math.max(0, outerR - 68);
      const grad = ctx.createRadialGradient(rp.x, rp.y, innerR, rp.x, rp.y, outerR + 18);
      const peakAlpha = (isDark ? 0.24 : 0.16) * fade * rp.strength;
      grad.addColorStop(0, `rgba(${rp.color}, 0)`);
      grad.addColorStop(0.68, `rgba(${rp.color}, ${(peakAlpha * 0.65).toFixed(3)})`);
      grad.addColorStop(0.86, `rgba(${rp.color}, ${peakAlpha.toFixed(3)})`);
      grad.addColorStop(1, `rgba(${rp.color}, 0)`);

      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(rp.x, rp.y, outerR + 18, 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.restore();
    this.ripples = alive;
  },

  _smooth5(t) {
    const c = t < 0 ? 0 : (t > 1 ? 1 : t);
    return c * c * c * (c * (c * 6 - 15) + 10);
  },

  spawnThermalFlock(w, h, opts = {}) {
    return this.spawnNaturePhenomenon(w, h, opts);
  },

  spawnNaturePhenomenon(w, h, opts = {}) {
    if (!w || !h) return;
    if (this.naturePhenomena.length >= 2) {
      this.naturePhenomena.shift();
    }
    const isNarrow = w < 720;
    const pool = this.NATURE_BIRD_SPECIES.filter(s => s !== this._lastBirdSpecies);
    const species = (opts.species && this.NATURE_BIRD_SPECIES.includes(opts.species))
      ? opts.species
      : (pool[Math.floor(Math.random() * pool.length)] || "crane");
    this._lastBirdSpecies = species;
    this._lastNaturePhenomenon = "thermal_flock";

    const mode = opts.mode || this.getThemeMode();
    const dir = Math.random() < 0.62 ? 1 : -1;
    const baseY = h * (0.28 + Math.random() * 0.14);
    const scaleBias = isNarrow ? 0.70 : 1.0;

    const specs = {
      swallow: {
        count: isNarrow ? 11 : 18, baseSize: 22.0, duration: 7.6, flapSpeed: 7.4,
        glideBias: 0.46, vSpreadX: 38, vSpreadY: 20, formation: "echelon"
      },
      crane: {
        count: isNarrow ? 9 : 16, baseSize: 33.0, duration: 9.0, flapSpeed: 3.9,
        glideBias: 0.28, vSpreadX: 56, vSpreadY: 28, formation: "v_form"
      },
      falcon: {
        count: isNarrow ? 8 : 13, baseSize: 27.0, duration: 7.0, flapSpeed: 6.2,
        glideBias: 0.72, vSpreadX: 46, vSpreadY: 23, formation: "echelon"
      },
      heron: {
        count: isNarrow ? 7 : 12, baseSize: 35.0, duration: 9.4, flapSpeed: 3.1,
        glideBias: 0.22, vSpreadX: 58, vSpreadY: 26, formation: "stagger"
      },
      albatross: {
        count: isNarrow ? 6 : 11, baseSize: 34.0, duration: 9.6, flapSpeed: 2.5,
        glideBias: 0.92, vSpreadX: 68, vSpreadY: 32, formation: "soar"
      },
      starling: {
        count: isNarrow ? 18 : 38, baseSize: 15.5, duration: 8.2, flapSpeed: 9.0,
        glideBias: 0.24, vSpreadX: 24, vSpreadY: 21, formation: "murmuration"
      }
    };
    const cfg = specs[species] || specs.crane;

    const birds = Array.from({ length: cfg.count }, (_, idx) => {
      const layer = idx % 4;
      const depth = 0.56 + layer * 0.24 + (Math.random() - 0.5) * 0.08;
      const arm = idx % 2 === 0 ? -1 : 1;
      const rank = Math.ceil(idx / 2);
      const jitX = (Math.random() - 0.5) * 18;
      const jitY = (Math.random() - 0.5) * 14;
      let offX = 0;
      let offY = 0;
      if (cfg.formation === "v_form") {
        // Slightly asymmetric natural V-echelon formation (one V-arm often longer than the other!)
        const asym = arm > 0 ? 1.0 : 0.86;
        offX = -dir * rank * cfg.vSpreadX * asym * (isNarrow ? 0.64 : 1) + jitX * 0.65;
        offY = arm * rank * cfg.vSpreadY * asym * (isNarrow ? 0.68 : 1) + jitY * 0.55;
      } else if (cfg.formation === "echelon") {
        offX = -dir * idx * (cfg.vSpreadX * 0.72) * (isNarrow ? 0.64 : 1) + jitX;
        offY = (idx * 15 - cfg.count * 6.5) * (isNarrow ? 0.70 : 1) + jitY;
      } else if (cfg.formation === "stagger") {
        offX = -dir * idx * (cfg.vSpreadX * 0.80) * (isNarrow ? 0.62 : 1) + jitX;
        offY = arm * (12 + rank * 16) * (isNarrow ? 0.68 : 1) + jitY;
      } else if (cfg.formation === "soar") {
        offX = -dir * rank * cfg.vSpreadX * (isNarrow ? 0.66 : 1) + (Math.random() - 0.5) * 38;
        offY = arm * (20 + rank * 28) * (isNarrow ? 0.68 : 1) + jitY;
      } else {
        // Dense organic swirling starling murmuration cloud
        const col = idx % 8;
        const row = Math.floor(idx / 8);
        offX = -dir * (col - 3.5) * (cfg.vSpreadX * 1.48) + (Math.random() - 0.5) * 26;
        offY = (row - 2.0) * (cfg.vSpreadY * 1.65) + (Math.random() - 0.5) * 24;
      }

      return {
        idx,
        depth,
        size: cfg.baseSize * scaleBias * depth,
        offX,
        offY,
        flapPhase: idx * (species === "starling" ? 0.44 : 0.76) + Math.random() * 0.8,
        flapSpeed: cfg.flapSpeed * (0.90 + Math.random() * 0.20),
        gliderBias: cfg.glideBias,
        indivPhase: Math.random() * Math.PI * 2,
        murmFreq: 2.1 + (idx % 6) * 0.42,
        burstRate: 0.75 + (idx % 4) * 0.22,
        burstOffset: idx * 1.37
      };
    });

    // Spawn drifting sculpted slipstream feathers & luminous wake motes that tumble smoothly behind the flock
    const feathers = Array.from({ length: isNarrow ? 5 : 11 }, (_, fi) => ({
      spawnU: 0.08 + fi * (0.68 / Math.max(1, isNarrow ? 5 : 11)) + Math.random() * 0.06,
      life: 2.2 + Math.random() * 1.4,
      yOff: (Math.random() - 0.5) * 58,
      driftX: (Math.random() - 0.5) * 28,
      fallSpeed: 18 + Math.random() * 20,
      swayFreq: 2.2 + Math.random() * 1.8,
      swayAmp: 12 + Math.random() * 14,
      rot: Math.random() * Math.PI * 2,
      rotSpd: (Math.random() - 0.5) * 3.0,
      sz: (isNarrow ? 6.5 : 9.2) + Math.random() * 4.5,
      isAccent: fi % 3 === 0
    }));
    const motes = Array.from({ length: isNarrow ? 10 : 22 }, (_, mi) => ({
      uOff: -0.02 - Math.random() * 0.22,
      yOff: (Math.random() - 0.5) * 95,
      sz: 1.4 + Math.random() * 2.6,
      twinkle: Math.random() * Math.PI * 2,
      freq: 3.5 + Math.random() * 3.2
    }));

    this.naturePhenomena.push({
      type: "thermal_flock",
      species,
      dir,
      elapsed: 0,
      duration: cfg.duration,
      centerY: baseY,
      wavePhase: Math.random() * Math.PI * 2,
      w,
      h,
      mode,
      birds,
      feathers,
      motes
    });
  },

  _getFlockSpeciesPalette(species, mode) {
    // Rich diurnal-aware tones while preserving iconic biological plumage accents
    const base = {
      dorsal: "#1E293B",
      ventral: "#E2E8F0",
      accent: "#38BDF8",
      tip: "#0F172A",
      rim: "rgba(255, 255, 255, 0.72)",
      ribbon: "148, 163, 184",
      crest: "#EF4444"
    };
    if (species === "swallow") {
      base.dorsal = "#1E3A5F";
      base.ventral = "#F8FAFC";
      base.accent = "#C2410C";
      base.tip = "#0F172A";
    } else if (species === "crane") {
      base.dorsal = "#DCE4EC";
      base.ventral = "#FFFFFF";
      base.accent = "#475569";
      base.tip = "#1E293B";
      base.crest = "#DC2626";
    } else if (species === "falcon") {
      base.dorsal = "#334155";
      base.ventral = "#F1E6D6";
      base.accent = "#94A3B8";
      base.tip = "#0F172A";
    } else if (species === "heron") {
      base.dorsal = "#64748B";
      base.ventral = "#CBD5E1";
      base.accent = "#334155";
      base.tip = "#1E293B";
    } else if (species === "albatross") {
      base.dorsal = "#2B3A4D";
      base.ventral = "#FFFFFF";
      base.accent = "#F8FAFC";
      base.tip = "#0F172A";
    } else {
      base.dorsal = "#1F2430";
      base.ventral = "#475569";
      base.accent = "#6366F1";
      base.tip = "#090D16";
    }

    if (mode === "morning") {
      base.rim = "rgba(254, 215, 170, 0.88)";
      base.ribbon = "251, 191, 36";
      if (species !== "crane" && species !== "albatross") {
        base.dorsal = "#4E2A38";
      }
    } else if (mode === "evening") {
      base.rim = "rgba(253, 224, 102, 0.92)";
      base.ribbon = "245, 158, 11";
      if (species === "crane" || species === "albatross") {
        base.ventral = "#FDE6C4";
      } else {
        base.dorsal = "#2E1C1A";
      }
    } else if (mode === "dark") {
      base.rim = "rgba(186, 230, 253, 0.92)";
      base.ribbon = "125, 211, 252";
      if (species !== "crane" && species !== "albatross") {
        base.dorsal = "#334155";
        base.ventral = "#94A3B8";
      } else {
        base.dorsal = "#94A3B8";
        base.ventral = "#E2E8F0";
      }
    }
    return base;
  },

  _drawThermalFlock(ctx, w, h, p, ph, mode) {
    const dir = ph.dir;
    const species = ph.species || "crane";
    const pal = this._getFlockSpeciesPalette(species, mode);
    const isNarrow = w < 720;

    // C2 smooth enter & exit fading + thermal glide arc
    const fadeIn = this._smooth5(Math.min(1, p / 0.12));
    const fadeOut = this._smooth5(Math.min(1, (1 - p) / 0.14));
    const env = fadeIn * fadeOut;
    if (env <= 0.01) return;

    const evalFlockCenter = (u) => {
      const x = dir > 0 ? (-150 + u * (w + 300)) : (w + 150 - u * (w + 300));
      const arcLift = Math.sin(u * Math.PI) * (-h * (isNarrow ? 0.085 : 0.115));
      const waveAmp = species === "albatross" ? h * 0.052 : (species === "falcon" ? h * 0.042 : h * 0.026);
      const y = ph.centerY + arcLift + Math.sin(u * Math.PI * 2.2 + ph.wavePhase) * waveAmp;
      return { x, y };
    };

    const cNow = evalFlockCenter(p);
    const cNext = evalFlockCenter(Math.min(1, p + 0.004));
    const cPrev = evalFlockCenter(Math.max(0, p - 0.004));
    const tanX = cNext.x - cPrev.x;
    const tanY = cNext.y - cPrev.y;
    const baseFlightAngle = Math.atan2(tanY, tanX);

    // Mid-crossing dynamic banking/swoop curve via C2 smooth5
    const pivotT = (p > 0.30 && p < 0.72)
      ? Math.sin(this._smooth5((p - 0.30) / 0.42) * Math.PI)
      : 0;
    const falconStoop = (species === "falcon" && p > 0.36 && p < 0.66)
      ? Math.sin(this._smooth5((p - 0.36) / 0.30) * Math.PI)
      : 0;

    // 0. Luminous sweeping silk wind-stream ribbons weaving gracefully behind and across the flock
    ctx.save();
    const ribbonCount = isNarrow ? 3 : 5;
    for (let s = 0; s < ribbonCount; s++) {
      const lagU = 0.04 + s * 0.032;
      const head = evalFlockCenter(Math.min(1, Math.max(0, p - lagU * 0.35)));
      const mid1 = evalFlockCenter(Math.min(1, Math.max(0, p - lagU * 0.95)));
      const mid2 = evalFlockCenter(Math.min(1, Math.max(0, p - lagU * 1.55)));
      const tail = evalFlockCenter(Math.min(1, Math.max(0, p - lagU * 2.25)));
      const yWave = (s - (ribbonCount - 1) * 0.5) * 24 + Math.sin(ph.elapsed * 2.1 + s * 1.2) * 14;
      const rg = ctx.createLinearGradient(tail.x, tail.y + yWave, head.x, head.y + yWave);
      rg.addColorStop(0, `rgba(${pal.ribbon}, 0)`);
      rg.addColorStop(0.55, `rgba(${pal.ribbon}, ${(env * (0.30 - s * 0.035)).toFixed(3)})`);
      rg.addColorStop(1, `rgba(255, 255, 255, ${(env * (0.34 - s * 0.04)).toFixed(3)})`);
      ctx.strokeStyle = rg;
      ctx.lineWidth = Math.max(1.1, (3.2 - s * 0.42) * (isNarrow ? 0.78 : 1));
      ctx.lineCap = "round";
      ctx.beginPath();
      ctx.moveTo(tail.x, tail.y + yWave * 1.25);
      ctx.bezierCurveTo(
        mid2.x, mid2.y + yWave + Math.sin(ph.elapsed * 2.8 + s) * 16,
        mid1.x, mid1.y + yWave - Math.cos(ph.elapsed * 2.4 + s) * 12,
        head.x + dir * (18 - s * 8), head.y + yWave * 0.65
      );
      ctx.stroke();
    }
    ctx.restore();

    // 0b. Twinkling sunlit / golden / starlit atmospheric wake motes trailing behind the flock
    if (Array.isArray(ph.motes)) {
      ctx.save();
      for (let mi = 0; mi < ph.motes.length; mi++) {
        const mt = ph.motes[mi];
        const uM = p + mt.uOff;
        if (uM < 0 || uM > 1) continue;
        const mp = evalFlockCenter(uM);
        const tw = 0.42 + 0.58 * Math.sin(ph.elapsed * mt.freq + mt.twinkle);
        const ma = env * tw * 0.68;
        if (ma <= 0.04) continue;
        const mx = mp.x + Math.sin(ph.elapsed * 1.4 + mt.twinkle) * 10;
        const my = mp.y + mt.yOff + Math.cos(ph.elapsed * 1.1 + mt.twinkle) * 8;
        const mg = ctx.createRadialGradient(mx, my, 0, mx, my, mt.sz * 2.8);
        mg.addColorStop(0, `rgba(255, 255, 255, ${ma.toFixed(3)})`);
        mg.addColorStop(0.45, `rgba(${pal.ribbon}, ${(ma * 0.55).toFixed(3)})`);
        mg.addColorStop(1, `rgba(${pal.ribbon}, 0)`);
        ctx.fillStyle = mg;
        ctx.beginPath();
        ctx.arc(mx, my, mt.sz * 2.8, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }

    // 0c. Soft sculpted feathers tumbling gracefully downward in the slipstream behind the flock
    if (Array.isArray(ph.feathers)) {
      ctx.save();
      for (let fi = 0; fi < ph.feathers.length; fi++) {
        const ft = ph.feathers[fi];
        const uAge = (p - ft.spawnU) * ph.duration;
        if (uAge < 0 || uAge > ft.life) continue;
        const tF = uAge / ft.life;
        const fEnv = Math.sin(Math.min(1, tF * 4.0) * Math.PI * 0.5) * Math.pow(1 - tF, 1.35) * env;
        if (fEnv <= 0.02) continue;
        const orig = evalFlockCenter(ft.spawnU);
        const fx = orig.x + ft.driftX * tF + Math.sin(uAge * ft.swayFreq) * ft.swayAmp;
        const fy = orig.y + ft.yOff + uAge * ft.fallSpeed;
        ctx.save();
        ctx.translate(fx, fy);
        ctx.rotate(ft.rot + uAge * ft.rotSpd);
        ctx.globalAlpha = fEnv * 0.85;
        ctx.fillStyle = ft.isAccent ? pal.accent : pal.ventral;
        ctx.beginPath();
        ctx.moveTo(-ft.sz, 0);
        ctx.quadraticCurveTo(-ft.sz * 0.15, -ft.sz * 0.42, ft.sz * 0.85, -ft.sz * 0.05);
        ctx.quadraticCurveTo(0, ft.sz * 0.36, -ft.sz, 0);
        ctx.closePath();
        ctx.fill();
        ctx.strokeStyle = pal.rim;
        ctx.lineWidth = 0.7;
        ctx.beginPath();
        ctx.moveTo(-ft.sz * 1.15, 0.02);
        ctx.lineTo(ft.sz * 0.80, -ft.sz * 0.04);
        ctx.stroke();
        ctx.restore();
      }
      ctx.restore();
    }

    // Depth-sorted rendering (far -> near) with local tangent banking, intermittent flap-glide cadence & layered feather anatomy
    const sorted = ph.birds.slice().sort((a, b) => a.depth - b.depth);
    sorted.forEach((b) => {
      const evalBirdPos = (u) => {
        const fc = evalFlockCenter(u);
        const pv = (u > 0.30 && u < 0.72) ? Math.sin(this._smooth5((u - 0.30) / 0.42) * Math.PI) : 0;
        const stp = (species === "falcon" && u > 0.36 && u < 0.66) ? Math.sin(this._smooth5((u - 0.36) / 0.30) * Math.PI) : 0;
        const el = u * ph.duration;
        let mx = 0;
        let my = Math.sin(el * 0.9 + b.indivPhase) * 5.0 * b.depth;
        if (species === "starling") {
          mx = Math.sin(u * Math.PI * b.murmFreq + b.indivPhase) * (isNarrow ? 34 : 62);
          my = Math.cos(u * Math.PI * (b.murmFreq * 0.85) + b.indivPhase) * (isNarrow ? 26 : 48);
        }
        return {
          x: fc.x + b.offX * (1 - pv * 0.18) + mx,
          y: fc.y + b.offY + my - pv * 26 * b.depth + stp * 40 * b.depth,
          pv,
          stp
        };
      };

      const posNow = evalBirdPos(p);
      const posNext = evalBirdPos(Math.min(1, p + 0.005));
      const posPrev = evalBirdPos(Math.max(0, p - 0.005));
      const localAngle = Math.atan2(posNext.y - posPrev.y, posNext.x - posPrev.x);
      const bx = posNow.x;
      const by = posNow.y;
      const localPivot = posNow.pv;
      const localStoop = posNow.stp;

      // Natural intermittent flap-burst vs soaring glide cadence per bird
      const burstWave = 0.5 + 0.5 * Math.sin(ph.elapsed * (b.burstRate || 0.85) + (b.burstOffset || 0));
      const flapBurst = species === "albatross"
        ? (0.18 + 0.82 * Math.pow(burstWave, 2.2))
        : (0.42 + 0.58 * burstWave);
      const glideFactor = (1 - Math.max(localPivot * b.gliderBias, localStoop * 0.90)) * flapBurst;
      const wingPhase = b.flapPhase + ph.elapsed * b.flapSpeed;
      const flapInner = Math.sin(wingPhase) * glideFactor;
      const flapOuter = Math.sin(wingPhase - 0.58) * glideFactor; // Realistic wrist-to-primary feather phase lag!

      const sz = b.size;
      const rotLocal = dir > 0 ? localAngle : (-localAngle + Math.PI);

      ctx.save();
      ctx.globalAlpha = env * (0.54 + b.depth * 0.44);
      ctx.translate(bx, by);
      if (dir < 0) ctx.scale(-1, 1);
      ctx.rotate(Math.max(-0.58, Math.min(0.58, rotLocal)));

      const spanMult = species === "albatross" ? 1.56 : (species === "crane" || species === "heron" ? 1.32 : (species === "falcon" ? 1.18 : 1.08));
      const tucked = species === "falcon" ? (1 - localStoop * 0.50) : 1;
      const farElbX = -sz * 0.16 * tucked;
      const farElbY = -sz * (0.48 * flapInner + 0.24);
      const farTipX = -sz * (0.84 * spanMult) * tucked;
      const farTipY = farElbY - sz * (0.34 * flapOuter + 0.07);

      const nearElbX = -sz * 0.12 * tucked;
      const nearElbY = -sz * (0.64 * flapInner + 0.18);
      const nearTipX = -sz * (1.02 * spanMult) * tucked;
      const nearTipY = nearElbY - sz * (0.48 * flapOuter + 0.09);

      // Graceful flowing wingtip vortex ribbon trailing behind every near-layer bird
      if (b.depth > 0.70) {
        const tailLen = sz * (isNarrow ? 1.85 : 2.95);
        const vg = ctx.createLinearGradient(nearTipX, nearTipY, nearTipX - tailLen, nearTipY * 0.2);
        vg.addColorStop(0, `rgba(${pal.ribbon}, ${(env * 0.34).toFixed(3)})`);
        vg.addColorStop(1, `rgba(${pal.ribbon}, 0)`);
        ctx.strokeStyle = vg;
        ctx.lineWidth = Math.max(0.9, 1.35 * b.depth);
        ctx.lineCap = "round";
        ctx.beginPath();
        ctx.moveTo(nearTipX, nearTipY);
        ctx.quadraticCurveTo(nearTipX - tailLen * 0.45, nearTipY * 0.35 + Math.sin(ph.elapsed * 4 + b.idx) * 4, nearTipX - tailLen, nearTipY * 0.08);
        ctx.stroke();
      }

      // 1. Far Articulated Wing (shaded interior depth + secondary trailing covert contour)
      ctx.fillStyle = pal.tip;
      ctx.beginPath();
      ctx.moveTo(sz * 0.15, -sz * 0.04);
      ctx.quadraticCurveTo(sz * 0.02, farElbY * 0.72, farElbX, farElbY);
      ctx.lineTo(farTipX, farTipY);
      ctx.quadraticCurveTo(farElbX * 0.88, farElbY * 0.40, -sz * 0.13, sz * 0.02);
      ctx.closePath();
      ctx.fill();

      // 2. Anatomical Body with Sunlit Dorsal-to-Ventral Shading, Head/Eye/Beak & Tail Feathers
      const bodyGrad = ctx.createLinearGradient(0, -sz * 0.18, 0, sz * 0.18);
      bodyGrad.addColorStop(0, pal.dorsal);
      bodyGrad.addColorStop(0.65, pal.dorsal);
      bodyGrad.addColorStop(1, pal.ventral);
      ctx.fillStyle = bodyGrad;
      ctx.strokeStyle = pal.rim;
      ctx.lineWidth = Math.max(0.65, 0.95 * b.depth);

      if (species === "crane") {
        // Long extended crane neck, delicate pointed bill & long trailing legs!
        ctx.beginPath();
        ctx.moveTo(sz * 0.98, -sz * 0.03); // Sharp bill tip
        ctx.lineTo(sz * 0.76, -sz * 0.08);
        ctx.quadraticCurveTo(sz * 0.42, -sz * 0.11, sz * 0.24, -sz * 0.13);
        ctx.quadraticCurveTo(0, -sz * 0.15, -sz * 0.34, -sz * 0.06);
        ctx.lineTo(-sz * 0.50, -sz * 0.10);
        ctx.lineTo(-sz * 0.43, sz * 0.08);
        ctx.quadraticCurveTo(0, sz * 0.14, sz * 0.26, sz * 0.06);
        ctx.quadraticCurveTo(sz * 0.56, -sz * 0.02, sz * 0.76, -sz * 0.03);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();

        // Trailing crane legs
        ctx.strokeStyle = pal.accent;
        ctx.lineWidth = Math.max(0.7, 0.9 * b.depth);
        ctx.beginPath();
        ctx.moveTo(-sz * 0.28, sz * 0.05);
        ctx.lineTo(-sz * 0.86, sz * 0.12);
        ctx.moveTo(-sz * 0.28, sz * 0.08);
        ctx.lineTo(-sz * 0.82, sz * 0.18);
        ctx.stroke();

        // Characteristic ruby crane crown spot & eye
        ctx.fillStyle = pal.crest;
        ctx.beginPath();
        ctx.arc(sz * 0.76, -sz * 0.065, Math.max(0.9, sz * 0.034), 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = "#0F172A";
        ctx.beginPath();
        ctx.arc(sz * 0.78, -sz * 0.05, Math.max(0.65, sz * 0.020), 0, Math.PI * 2);
        ctx.fill();
      } else if (species === "heron") {
        // S-curved retracted heron neck + long dagger bill + trailing stilts!
        ctx.beginPath();
        ctx.moveTo(sz * 0.66, -sz * 0.08); // Bill tip
        ctx.lineTo(sz * 0.36, -sz * 0.14);
        ctx.bezierCurveTo(sz * 0.14, -sz * 0.02, sz * 0.30, -sz * 0.20, sz * 0.04, -sz * 0.16);
        ctx.quadraticCurveTo(-sz * 0.20, -sz * 0.14, -sz * 0.42, -sz * 0.04);
        ctx.lineTo(-sz * 0.48, sz * 0.08);
        ctx.quadraticCurveTo(0, sz * 0.16, sz * 0.26, sz * 0.04);
        ctx.quadraticCurveTo(sz * 0.34, -sz * 0.04, sz * 0.66, -sz * 0.08);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();

        ctx.strokeStyle = pal.accent;
        ctx.lineWidth = Math.max(0.75, 0.95 * b.depth);
        ctx.beginPath();
        ctx.moveTo(-sz * 0.30, sz * 0.04);
        ctx.lineTo(-sz * 0.90, sz * 0.10);
        ctx.stroke();

        // Sweeping heron occipital plume feather & dark eye
        ctx.strokeStyle = pal.tip;
        ctx.beginPath();
        ctx.moveTo(sz * 0.26, -sz * 0.14);
        ctx.lineTo(sz * 0.10, -sz * 0.19);
        ctx.stroke();
      } else if (species === "swallow") {
        // Glossy dorsal torso + deeply forked swallow streamers + warm chestnut throat!
        ctx.beginPath();
        ctx.moveTo(sz * 0.48, -sz * 0.01);
        ctx.quadraticCurveTo(sz * 0.18, -sz * 0.15, -sz * 0.26, -sz * 0.05);
        ctx.lineTo(-sz * 0.80, -sz * 0.22); // Long upper fork streamer
        ctx.lineTo(-sz * 0.46, 0);
        ctx.lineTo(-sz * 0.80, sz * 0.21);  // Long lower fork streamer
        ctx.lineTo(-sz * 0.26, sz * 0.06);
        ctx.quadraticCurveTo(sz * 0.18, sz * 0.13, sz * 0.48, -sz * 0.01);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = pal.ventral;
        ctx.beginPath();
        ctx.ellipse(sz * 0.04, sz * 0.05, sz * 0.22, sz * 0.065, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = pal.accent;
        ctx.beginPath();
        ctx.arc(sz * 0.30, sz * 0.03, sz * 0.075, 0, Math.PI * 2);
        ctx.fill();
      } else if (species === "falcon") {
        // Sleek raptor torso, notched hooked beak silhouette & fanned barred tail
        ctx.beginPath();
        ctx.moveTo(sz * 0.50, -sz * 0.02);
        ctx.quadraticCurveTo(sz * 0.38, -sz * 0.14, sz * 0.12, -sz * 0.15);
        ctx.quadraticCurveTo(-sz * 0.16, -sz * 0.11, -sz * 0.38, -sz * 0.05);
        ctx.lineTo(-sz * 0.70, -sz * 0.12);
        ctx.lineTo(-sz * 0.68, sz * 0.12);
        ctx.lineTo(-sz * 0.38, sz * 0.06);
        ctx.quadraticCurveTo(sz * 0.12, sz * 0.15, sz * 0.50, -sz * 0.02);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();

        ctx.fillStyle = pal.ventral;
        ctx.beginPath();
        ctx.ellipse(sz * 0.04, sz * 0.06, sz * 0.24, sz * 0.065, 0, 0, Math.PI * 2);
        ctx.fill();
        // Falcon malar mustache bar
        ctx.fillStyle = pal.tip;
        ctx.beginPath();
        ctx.arc(sz * 0.34, 0, Math.max(0.8, sz * 0.038), 0, Math.PI * 2);
        ctx.fill();
      } else {
        // Streamlined Albatross / Starling body with distinct pale underbelly & clean sculpted tail fan
        ctx.beginPath();
        ctx.moveTo(sz * 0.56, 0);
        ctx.quadraticCurveTo(sz * 0.16, -sz * 0.14, -sz * 0.34, -sz * 0.05);
        ctx.lineTo(-sz * 0.58, -sz * 0.10);
        ctx.lineTo(-sz * 0.56, sz * 0.10);
        ctx.lineTo(-sz * 0.34, sz * 0.06);
        ctx.quadraticCurveTo(sz * 0.16, sz * 0.13, sz * 0.56, 0);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();

        if (species === "albatross") {
          ctx.fillStyle = pal.ventral;
          ctx.beginPath();
          ctx.ellipse(sz * 0.28, -sz * 0.01, sz * 0.16, sz * 0.08, 0, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      // 3. Near Articulated Two-Segment Wing + Inner Covert Feather Layer + 4-5 Slotted Primaries!
      const wingGrad = ctx.createLinearGradient(0, nearElbY, 0, nearTipY);
      wingGrad.addColorStop(0, species === "albatross" ? pal.ventral : pal.dorsal);
      wingGrad.addColorStop(1, species === "starling" ? pal.dorsal : pal.accent);
      ctx.fillStyle = wingGrad;
      ctx.beginPath();
      ctx.moveTo(sz * 0.19, 0);
      ctx.quadraticCurveTo(sz * 0.05, nearElbY * 0.72, nearElbX, nearElbY);
      ctx.quadraticCurveTo((nearElbX + nearTipX) * 0.5, (nearElbY + nearTipY) * 0.55 - sz * 0.04, nearTipX, nearTipY);
      if (species === "crane" || species === "falcon" || species === "heron" || species === "albatross") {
        // 4 distinctly fingered primary wingtip feathers!
        for (let pf = 0; pf < 4; pf++) {
          const stepT = (pf + 1) / 4.2;
          ctx.lineTo(nearTipX + sz * (0.04 + stepT * 0.10), nearTipY + sz * (0.04 + pf * 0.045));
          ctx.lineTo(nearTipX + sz * (0.01 + stepT * 0.04), nearTipY + sz * (0.065 + pf * 0.042));
        }
      }
      ctx.quadraticCurveTo(nearElbX * 0.90, nearElbY * 0.36 + sz * 0.08, -sz * 0.17, sz * 0.07);
      ctx.closePath();
      ctx.fill();
      ctx.strokeStyle = pal.rim;
      ctx.lineWidth = Math.max(0.65, 0.95 * b.depth);
      ctx.stroke();

      // Secondary covert feather ridge shading along upper wing cambered arc
      ctx.strokeStyle = pal.tip;
      ctx.globalAlpha = env * 0.28;
      ctx.lineWidth = Math.max(0.6, 0.85 * b.depth);
      ctx.beginPath();
      ctx.moveTo(sz * 0.08, nearElbY * 0.35);
      ctx.quadraticCurveTo(nearElbX * 0.8, nearElbY * 0.75, nearTipX * 0.55 + nearElbX * 0.45, nearTipY * 0.48 + nearElbY * 0.52 + sz * 0.05);
      ctx.stroke();
      ctx.globalAlpha = env * (0.54 + b.depth * 0.44);

      // Dark outer primary wingtip trim on Crane / Albatross / Heron
      if (species === "crane" || species === "albatross" || species === "heron") {
        ctx.fillStyle = pal.tip;
        ctx.beginPath();
        ctx.moveTo(nearElbX * 0.6 + nearTipX * 0.4, nearElbY * 0.6 + nearTipY * 0.4);
        ctx.lineTo(nearTipX, nearTipY);
        ctx.lineTo(nearTipX + sz * 0.12, nearTipY + sz * 0.17);
        ctx.lineTo(nearElbX * 0.55 + nearTipX * 0.45, nearElbY * 0.4 + nearTipY * 0.45 + sz * 0.10);
        ctx.closePath();
        ctx.fill();
      }

      if (mode === "dark") {
        ctx.fillStyle = `rgba(186, 230, 253, ${(env * 0.38).toFixed(3)})`;
        ctx.beginPath();
        ctx.arc(nearTipX, nearTipY, 1.3 * b.depth, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    });
  },

  _updateAndDrawNaturePhenomena(ctx, w, h, mode, dt) {
    if (!this.naturePhenomena || this.naturePhenomena.length === 0) return;
    const alive = [];
    for (let i = 0; i < this.naturePhenomena.length; i++) {
      const ph = this.naturePhenomena[i];
      ph.elapsed += dt;
      const p = ph.elapsed / Math.max(0.5, ph.duration);
      if (p >= 1) continue;
      this._drawThermalFlock(ctx, w, h, p, ph, mode);
      alive.push(ph);
    }
    this.naturePhenomena = alive;
  },
};

window.WaveCanvas = WaveCanvas;
window.addEventListener("DOMContentLoaded", () => {
  WaveCanvas.init();
});
