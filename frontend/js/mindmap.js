/**
 * PETTR Interactive 3D Constellation Cloud (Exploded View)
 * Renders an interactive 3D universe visualising all branches of the system:
 * - Projects & Project Subtasks
 * - Focus Tasks (Deep Work)
 * - Trivial Tasks (Quick Errands)
 * - Scheduled Events
 * - Reminders & Memos
 * - Unsorted / Unorganised Queue
 *
 * Features smooth floating-point perspective tag scaling, selectable 3D forms
 * (Torus, Massive Tree, Saturn V Rocket) with animated point morphing, clarity
 * scaling as more items accumulate, depth-of-field tooltips, and off-tab pause.
 */
const Mindmap = {
  canvas: null,
  ctx: null,
  tooltip: null,
  nodes: [],
  links: [],
  dustParticles: [],

  // 3D Viewport State
  rotX: 0.22,
  rotY: 0.45,
  zoom: 1.0,
  panX: 0,
  panY: 0,

  // Shape Form & Morph State
  SHAPES: ["sphere", "tree", "saturn_v"],
  SHAPE_LABELS: { sphere: "Sphere", tree: "Tree", saturn_v: "Saturn V" },
  shapeType: "sphere",
  shapePanelOpen: false,
  morphProgress: 1,
  morphStartTs: 0,
  morphDurationMs: 1150,

  // Orbiting & Dragging
  isOrbiting: true,
  orbitSpeed: 0.0025,
  isDragging: false,
  dragStartX: 0,
  dragStartY: 0,
  lastMouseX: 0,
  lastMouseY: 0,
  hoveredNode: null,
  activeFilter: "all",
  animFrameId: null,
  _lastFrameTs: 0,
  _dpr: 1,
  _boundDocClose: false,

  async init() {
    this.canvas = document.getElementById("mindmapCanvas");
    if (!this.canvas) return;
    this.ctx = this.canvas.getContext("2d");
    this.tooltip = document.getElementById("mindmapTooltip");

    try {
      const saved = localStorage.getItem("pettr_constellation_shape");
      const migrated = saved === "torus" ? "sphere" : saved;
      if (migrated && this.SHAPES.includes(migrated)) {
        this.shapeType = migrated;
        if (saved === "torus") localStorage.setItem("pettr_constellation_shape", "sphere");
      }
    } catch (_) {}

    this.initStardust();
    this.resize();
    window.addEventListener("resize", () => this.resize());
    this.bindEvents();
    this.syncShapePanelUI();
    await this.refresh();
    this.resumeLoop();
  },

  /**
   * Deterministic 3D coordinate generator for Torus, Massive Tree, and Saturn V Rocket.
   * Spreads points evenly along structural silhouettes so higher node counts increase form clarity.
   */
  getShapeCoordinates(shapeType, index, total, meta = {}) {
    const goldenAngle = 2.399963229728653;
    const count = Math.max(1, total);
    const u = ((index + 0.5) / count);
    const seedA = ((index * 1.6180339887) % 1);
    const seedB = ((index * 2.7182818284) % 1);
    const seedC = ((index * 3.3027756377) % 1);

    if (shapeType === "tree") {
      // Massive Sculpted World Tree: buttress roots, hyperbolic fluted trunk, sweeping boughs & 7-dome tiered canopy
      const role = meta.role || "leaf";
      let region = role;
      if (region === "dust") {
        region = u < 0.14 ? "root" : (u < 0.30 ? "trunk" : (u < 0.44 ? "bough" : "canopy"));
      } else if (role === "project") {
        region = "bough";
      } else if (role === "unorganized" || role === "reminder") {
        region = "root";
      } else if (role === "focus" && index % 4 === 0) {
        region = "trunk";
      } else {
        region = "canopy";
      }

      if (region === "root") {
        const rootIdx = index % 6;
        const baseAngle = (rootIdx / 6) * Math.PI * 2 + Math.sin(seedB * Math.PI) * 0.14;
        const frac = seedA; // 0 trunk flare -> 1 root tip
        const rad = 42 + Math.pow(frac, 0.85) * 142;
        const arch = Math.sin(frac * Math.PI) * 16;
        return {
          x: Math.cos(baseAngle) * rad,
          y: 168 + frac * 54 - arch,
          z: Math.sin(baseAngle) * rad,
          region: "buttress",
        };
      }
      if (region === "trunk") {
        const hFrac = seedA; // 0 base flare -> 1 fork under boughs
        const y = 176 - hFrac * 154;
        // Hyperbolic waist flare: wider at base roots & crown junction
        const flare = Math.pow(1 - hFrac, 2.0) * 26 + Math.pow(hFrac, 2.4) * 18;
        const flute = Math.cos((index % 7) * 2.0) * 3.5;
        const trunkR = (27 + flare + flute) * (0.90 + seedB * 0.20);
        const ang = index * goldenAngle;
        return {
          x: Math.cos(ang) * trunkR,
          y,
          z: Math.sin(ang) * trunkR,
          region: "trunk",
        };
      }
      if (region === "bough") {
        const arm = index % 6;
        const forkSign = (index % 12) >= 6 ? 1 : -1;
        const span = 0.18 + seedA * 0.82;
        const bAngle = (arm / 6) * Math.PI * 2 + span * forkSign * 0.26;
        const rad = 26 + span * 138;
        const ySweep = 26 - Math.pow(span, 0.82) * 104 + (seedB - 0.5) * 12;
        return {
          x: Math.cos(bAngle) * rad,
          y: ySweep,
          z: Math.sin(bAngle) * rad,
          region: "bough",
        };
      }
      // Sculpted 7-dome layered botanical canopy silhouette (outer dome shells stay crisp & readable)
      const clusters = [
        { cx: 0, cy: -184, cz: 0, r: 92 },     // Zenith crown dome
        { cx: 102, cy: -128, cz: 58, r: 78 },
        { cx: -102, cy: -128, cz: 58, r: 78 },
        { cx: 0, cy: -134, cz: -115, r: 82 },
        { cx: 118, cy: -86, cz: -66, r: 74 },
        { cx: -118, cy: -86, cz: -66, r: 74 },
        { cx: 0, cy: -82, cz: 118, r: 76 },
      ];
      const cl = clusters[index % clusters.length];
      const phi = index * goldenAngle;
      const elev = Math.asin(Math.max(-0.32, Math.min(0.98, 1 - 1.32 * seedA)));
      const shellR = cl.r * (meta.isDust ? (0.86 + seedC * 0.16) : (0.72 + seedC * 0.28));
      return {
        x: cl.cx + Math.cos(phi) * Math.cos(elev) * shellR,
        y: cl.cy - Math.sin(elev) * shellR * 0.74,
        z: cl.cz + Math.sin(phi) * Math.cos(elev) * shellR,
        region: "canopy",
      };
    }

    if (shapeType === "saturn_v") {
      // Iconic Apollo Saturn V Rocket (nose spire y=-274 to F-1 Mach-diamond exhaust plume y=+274)
      let p = meta.normPos !== undefined ? meta.normPos : u;
      if (!meta.isDust && meta.role === "project") {
        p = 0.14 + ((index % Math.max(1, total)) / Math.max(1, total)) * 0.64;
      }

      const ang = index * goldenAngle;

      if (p < 0.08) {
        // Launch Escape System (LES) spire & open lattice skirt
        const tFrac = p / 0.08;
        const y = -274 + tFrac * 74;
        const r = tFrac < 0.55 ? 2.5 + tFrac * 5.0 : 5.5 + (tFrac - 0.55) * 18;
        return { x: Math.cos(ang) * r, y, z: Math.sin(ang) * r, region: "les" };
      }
      if (p < 0.19) {
        // Apollo Command & Service Module (CSM) + conical SLA shroud
        const cFrac = (p - 0.08) / 0.11;
        const y = -200 + cFrac * 76;
        const r = cFrac < 0.35 ? 11 + cFrac * 24 : (cFrac < 0.65 ? 20 : 20 + ((cFrac - 0.65) / 0.35) * 16);
        return { x: Math.cos(ang) * r, y, z: Math.sin(ang) * r, region: "csm" };
      }
      if (p < 0.34) {
        // S-IVB third stage cylinder + conical interstage adapter
        const sFrac = (p - 0.19) / 0.15;
        const y = -124 + sFrac * 102;
        const r = (sFrac < 0.70 ? 36 : 36 + ((sFrac - 0.70) / 0.30) * 20);
        return { x: Math.cos(ang) * r, y, z: Math.sin(ang) * r, region: "s4b" };
      }
      if (p < 0.52) {
        // S-II second stage cylindrical hull + ullage collar
        const s2Frac = (p - 0.34) / 0.18;
        const y = -22 + s2Frac * 84;
        const r = (s2Frac > 0.90 ? 56 + (s2Frac - 0.90) * 70 : 56);
        return { x: Math.cos(ang) * r, y, z: Math.sin(ang) * r, region: "s2" };
      }
      if (p < 0.76) {
        // S-IC first stage with classic Apollo roll-pattern checkerboard markings
        const s1Frac = (p - 0.52) / 0.24;
        const y = 62 + s1Frac * 126;
        const r = 64;
        const qBand = s1Frac < 0.25 ? 0 : (s1Frac > 0.72 ? 2 : 1);
        const octant = Math.floor((((ang % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2)) / (Math.PI * 0.5));
        const isDarkRoll = (qBand === 0 && octant % 2 === 0) || (qBand === 2 && octant % 2 === 1);
        return {
          x: Math.cos(ang) * r,
          y,
          z: Math.sin(ang) * r,
          region: isDarkRoll ? "s1_dark" : "s1_light",
        };
      }
      if (p < 0.85) {
        // 4 Crisp swept-delta aft aerodynamic stabilizer fins + engine fairings
        const finIdx = index % 4;
        const finAng = finIdx * (Math.PI / 2);
        const fSpan = seedA; // 0 hull wall -> 1 swept outer tip
        const fVert = seedB; // restricted inside trailing delta wedge
        const r = 64 + fSpan * 56;
        const y = 142 + fSpan * 36 + fVert * (46 * (1 - fSpan * 0.35));
        return {
          x: Math.cos(finAng) * r,
          y,
          z: Math.sin(finAng) * r,
          region: "fin",
        };
      }
      if (p < 0.93) {
        // 5 Flared F-1 Engine Bells (1 center + 4 outer perimeter bells)
        const bellIdx = index % 5;
        const bellCenter = bellIdx === 0
          ? { bx: 0, bz: 0 }
          : {
              bx: Math.cos((bellIdx - 1) * (Math.PI / 2) + Math.PI / 4) * 39,
              bz: Math.sin((bellIdx - 1) * (Math.PI / 2) + Math.PI / 4) * 39,
            };
        const bFrac = seedA;
        const bellY = 188 + bFrac * 44;
        const bellR = 7 + Math.pow(bFrac, 0.78) * 13;
        return {
          x: bellCenter.bx + Math.cos(ang) * bellR,
          y: bellY,
          z: bellCenter.bz + Math.sin(ang) * bellR,
          region: "engine",
        };
      }
      // Subtle glowing Mach-diamond exhaust plume below the 5 F-1 bells
      const plFrac = (p - 0.93) / 0.07;
      const pinch = 0.65 + 0.35 * Math.sin(plFrac * Math.PI * 3.0);
      const plR = (10 + plFrac * 24) * pinch * (0.4 + seedB * 0.6);
      return {
        x: Math.cos(ang) * plR,
        y: 234 + plFrac * 44,
        z: Math.sin(ang) * plR,
        region: "plume",
      };
    }

    // Default: Celestial Armillary Sphere (geodesic outer shell + tilted ecliptic rings + project core)
    const R = 248;
    if (meta.isDust && u >= 0.72) {
      const bandT = ((u - 0.72) / 0.28) * Math.PI * 2 * 3.0;
      const isInclined = u >= 0.85;
      const tilt = isInclined ? 0.56 : -0.18;
      const bRad = R * (isInclined ? 1.04 : 1.07);
      const bx = Math.cos(bandT) * bRad;
      const bz = Math.sin(bandT) * bRad;
      const ry = Math.sin(tilt) * bz + (seedA - 0.5) * 8;
      const rz = Math.cos(tilt) * bz;
      return { x: bx, y: ry, z: rz, region: "band" };
    }
    const yNorm = 1 - 2 * ((index + 0.5) / count);
    const radial = Math.sqrt(Math.max(0, 1 - yNorm * yNorm));
    const phiS = (index * goldenAngle) % (Math.PI * 2);
    const shellScale = meta.isDust
      ? (0.96 + (seedA - 0.5) * 0.08)
      : (meta.role === "project" ? 0.60 : (meta.role === "event" ? 0.84 : (0.93 + (seedB - 0.5) * 0.10)));
    const radEff = R * shellScale;
    return {
      x: Math.cos(phiS) * radial * radEff,
      y: yNorm * radEff,
      z: Math.sin(phiS) * radial * radEff,
      region: meta.role === "project" ? "core" : "shell",
    };
  },

  initStardust() {
    this.dustParticles = [];
    const isEco = typeof App !== "undefined" && App.getPerfProfile && App.getPerfProfile() === "eco";
    const numStructural = isEco ? 380 : 560;

    // 1. Structural stardust forming the selected 3D sculpture
    for (let i = 0; i < numStructural; i++) {
      const phi = (i * 2.3999632) % (Math.PI * 2);
      const theta = (i * 3.883222) % (Math.PI * 2);
      const rOffset = (((i * 1.6180339) % 1) * 0.48 - 0.14) * 85;
      const coords = this.getShapeCoordinates(this.shapeType, i, numStructural, {
        isDust: true,
        role: "dust",
        phi,
        theta,
        rOffset,
      });

      this.dustParticles.push({
        x: coords.x,
        y: coords.y,
        z: coords.z,
        startX: coords.x,
        startY: coords.y,
        startZ: coords.z,
        targetX: coords.x,
        targetY: coords.y,
        targetZ: coords.z,
        region: coords.region || "shell",
        morphDelay: (i % 17) / 70,
        structuralIndex: i,
        structuralTotal: numStructural,
        phi,
        theta,
        rOffset,
        radius: 0.72 + ((i * 31) % 13) * 0.085,
        alpha: 0.17 + ((i * 17) % 19) * 0.018,
        isStructural: true,
        isTorusMesh: true,
      });
    }

    // 2. Subtle ambient outer cosmic stardust
    for (let i = 0; i < 70; i++) {
      const ax = (Math.random() - 0.5) * 850;
      const ay = (Math.random() - 0.5) * 620;
      const az = (Math.random() - 0.5) * 850;
      this.dustParticles.push({
        x: ax, y: ay, z: az,
        startX: ax, startY: ay, startZ: az,
        targetX: ax, targetY: ay, targetZ: az,
        morphDelay: 0,
        radius: Math.random() * 1.0 + 0.3,
        alpha: Math.random() * 0.20 + 0.06,
        isStructural: false,
        isTorusMesh: false,
      });
    }
  },

  resize() {
    if (!this.canvas) return;
    const parent = this.canvas.parentElement;
    const dpr = (typeof App !== "undefined" && App.getEffectiveDpr)
      ? App.getEffectiveDpr("mindmap")
      : Math.min(window.devicePixelRatio || 1, window.innerWidth < 768 ? 1.25 : 1.5);
    this._dpr = dpr;
    const displayWidth = (parent && parent.clientWidth) || 800;
    const isMob = window.innerWidth <= 768;
    const displayHeight = isMob
      ? Math.max(400, Math.min(540, window.innerHeight - 230))
      : Math.max(580, window.innerHeight - 300);

    this.canvas.width = Math.round(displayWidth * dpr);
    this.canvas.height = Math.round(displayHeight * dpr);
    this.canvas.style.width = `${displayWidth}px`;
    this.canvas.style.height = `${displayHeight}px`;

    this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  },

  bindEvents() {
    const c = this.canvas;
    if (!c) return;

    c.addEventListener("mousedown", (e) => {
      this.isDragging = true;
      this.lastMouseX = e.clientX;
      this.lastMouseY = e.clientY;
      this.hideTooltip();
    });

    window.addEventListener("mousemove", (e) => {
      if (!c) return;
      const rect = c.getBoundingClientRect();
      const mouseX = e.clientX - rect.left;
      const mouseY = e.clientY - rect.top;

      if (this.isDragging) {
        const dx = e.clientX - this.lastMouseX;
        const dy = e.clientY - this.lastMouseY;
        this.rotY += dx * 0.008;
        this.rotX += dy * 0.008;
        this.rotX = Math.max(-Math.PI / 2.2, Math.min(Math.PI / 2.2, this.rotX));
        this.lastMouseX = e.clientX;
        this.lastMouseY = e.clientY;
        return;
      }

      const node = this.findNodeAt(mouseX, mouseY);
      if (node !== this.hoveredNode) {
        this.hoveredNode = node;
        c.style.cursor = node ? "pointer" : "default";

        if (node) {
          this.showTooltip(node, mouseX, mouseY);
        } else {
          this.hideTooltip();
        }
      } else if (node && this.tooltip && this.tooltip.style.display === "block") {
        this.positionTooltip(mouseX, mouseY);
      }
    });

    window.addEventListener("mouseup", (e) => {
      if (this.isDragging) {
        this.isDragging = false;
        const rect = c.getBoundingClientRect();
        const mouseX = e.clientX - rect.left;
        const mouseY = e.clientY - rect.top;
        const clicked = this.findNodeAt(mouseX, mouseY);
        if (clicked) {
          if (clicked.type === "unorganized") {
            Dashboard.openUnorganizedModal();
          } else {
            EntityModal.open(clicked.type, clicked.id);
          }
        }
      }
    });

    c.addEventListener("wheel", (e) => {
      e.preventDefault();
      const zoomFactor = e.deltaY < 0 ? 1.08 : 0.92;
      this.zoom = Math.min(Math.max(this.zoom * zoomFactor, 0.45), 2.8);
      this.hideTooltip();
    }, { passive: false });

    c.addEventListener("mouseleave", () => {
      this.isDragging = false;
      this.hoveredNode = null;
      this.hideTooltip();
    });

    // Touch Controls (Mobile Ergonomics & Orbit Gestures)
    c.style.touchAction = "none";
    let touchStartX = 0;
    let touchStartY = 0;
    let lastTouchX = 0;
    let lastTouchY = 0;
    let touchMoved = false;
    let lastPinchDist = null;

    c.addEventListener("touchstart", (e) => {
      this.hideTooltip();
      if (e.touches.length === 1) {
        this.isDragging = true;
        touchMoved = false;
        touchStartX = e.touches[0].clientX;
        touchStartY = e.touches[0].clientY;
        lastTouchX = touchStartX;
        lastTouchY = touchStartY;
      } else if (e.touches.length === 2) {
        this.isDragging = false;
        lastPinchDist = Math.hypot(
          e.touches[0].clientX - e.touches[1].clientX,
          e.touches[0].clientY - e.touches[1].clientY
        );
      }
    }, { passive: false });

    c.addEventListener("touchmove", (e) => {
      e.preventDefault();
      if (e.touches.length === 1 && this.isDragging) {
        const curX = e.touches[0].clientX;
        const curY = e.touches[0].clientY;
        const dx = curX - lastTouchX;
        const dy = curY - lastTouchY;
        if (Math.hypot(curX - touchStartX, curY - touchStartY) > 8) {
          touchMoved = true;
        }
        this.rotY += dx * 0.01;
        this.rotX += dy * 0.01;
        this.rotX = Math.max(-Math.PI / 2.2, Math.min(Math.PI / 2.2, this.rotX));
        lastTouchX = curX;
        lastTouchY = curY;
      } else if (e.touches.length === 2 && lastPinchDist !== null) {
        touchMoved = true;
        const currentDist = Math.hypot(
          e.touches[0].clientX - e.touches[1].clientX,
          e.touches[0].clientY - e.touches[1].clientY
        );
        const factor = currentDist / (lastPinchDist || currentDist);
        this.zoom = Math.min(Math.max(this.zoom * factor, 0.45), 2.8);
        lastPinchDist = currentDist;
      }
    }, { passive: false });

    c.addEventListener("touchend", () => {
      this.isDragging = false;
      lastPinchDist = null;
      if (!touchMoved) {
        const rect = c.getBoundingClientRect();
        const tapX = lastTouchX - rect.left;
        const tapY = lastTouchY - rect.top;
        const clicked = this.findNodeAt(tapX, tapY);
        if (clicked) {
          if (clicked.type === "unorganized") {
            Dashboard.openUnorganizedModal();
          } else {
            EntityModal.open(clicked.type, clicked.id);
          }
        }
      }
    });

    c.addEventListener("touchcancel", () => {
      this.isDragging = false;
      lastPinchDist = null;
    });

    if (!this._boundDocClose) {
      this._boundDocClose = true;
      document.addEventListener("click", (e) => {
        if (!this.shapePanelOpen) return;
        const dock = document.getElementById("mindmapShapeDock");
        if (dock && !dock.contains(e.target)) {
          this.toggleShapePanel(false);
        }
      });
      document.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && this.shapePanelOpen) {
          this.toggleShapePanel(false);
          return;
        }
        if ((e.key === "s" || e.key === "S") && !e.metaKey && !e.ctrlKey && !e.altKey) {
          const ae = document.activeElement;
          const inInput = ae && (ae.tagName === "INPUT" || ae.tagName === "TEXTAREA" || ae.tagName === "SELECT" || ae.isContentEditable);
          if (inInput) return;
          const tabExp = document.getElementById("tabExploded");
          if (tabExp && tabExp.classList.contains("active") && typeof Exploded !== "undefined" && Exploded.activeView === "mindmap") {
            this.toggleShapePanel();
          }
        }
      });
    }
  },

  toggleShapePanel(forceState) {
    const panel = document.getElementById("mindmapShapePanel");
    const btn = document.getElementById("mindmapShapeToggleBtn");
    const nextOpen = typeof forceState === "boolean" ? forceState : !this.shapePanelOpen;
    this.shapePanelOpen = nextOpen;
    if (panel) panel.style.display = nextOpen ? "block" : "none";
    if (btn) btn.setAttribute("aria-expanded", nextOpen ? "true" : "false");
    this.syncShapePanelUI();
    if (nextOpen && typeof App !== "undefined" && App.renderIcons) {
      App.renderIcons();
    }
  },

  syncShapePanelUI() {
    document.querySelectorAll(".mindmap-shape-opt[data-shape]").forEach((opt) => {
      opt.classList.toggle("active", opt.dataset.shape === this.shapeType);
    });
    const clarityEl = document.getElementById("mindmapClarityMeta");
    if (clarityEl) {
      const nCount = this.nodes.length;
      clarityEl.textContent = `${nCount} pt${nCount === 1 ? "" : "s"}`;
    }
    const curLbl = document.getElementById("mindmapShapeCurrentLabel");
    if (curLbl) {
      curLbl.textContent = (this.SHAPE_LABELS && this.SHAPE_LABELS[this.shapeType]) || "Sphere";
    }
  },

  setShape(shapeName) {
    if (!this.SHAPES.includes(shapeName)) return;
    if (typeof App !== "undefined" && App.haptic) App.haptic("detent");
    if (this.shapeType === shapeName && this.morphProgress >= 1) {
      this.syncShapePanelUI();
      return;
    }
    this.shapeType = shapeName;
    try {
      localStorage.setItem("pettr_constellation_shape", shapeName);
    } catch (_) {}
    this.morphToShape(shapeName);
    this.syncShapePanelUI();
  },

  morphToShape(shapeName) {
    const totalNodes = Math.max(1, this.nodes.length);
    this.nodes.forEach((n, idx) => {
      n.startX = n.x;
      n.startY = n.y;
      n.startZ = n.z;
      const next = this.getShapeCoordinates(shapeName, idx, totalNodes, {
        isDust: false,
        role: n.shapeRole || n.cluster || "leaf",
        normPos: (idx + 0.5) / totalNodes,
        phi: n.torusPhi,
        theta: n.torusTheta,
        rOffset: n.torusROffset || 0,
      });
      n.targetX = next.x;
      n.targetY = next.y;
      n.targetZ = next.z;
      n.morphDelay = (idx % 15) / 68;
    });

    this.dustParticles.forEach((d, idx) => {
      if (!d.isStructural) return;
      d.startX = d.x;
      d.startY = d.y;
      d.startZ = d.z;
      const next = this.getShapeCoordinates(
        shapeName,
        d.structuralIndex ?? idx,
        d.structuralTotal || 420,
        {
          isDust: true,
          role: "dust",
          phi: d.phi,
          theta: d.theta,
          rOffset: d.rOffset || 0,
        }
      );
      d.targetX = next.x;
      d.targetY = next.y;
      d.targetZ = next.z;
      d.region = next.region || d.region || "shell";
      d.morphDelay = (idx % 19) / 76;
    });

    this.morphProgress = 0;
    this.morphStartTs = performance.now();
    this.resumeLoop();
  },

  stepMorphAnimation() {
    if (this.morphProgress >= 1) return;
    const elapsed = Math.max(0, performance.now() - this.morphStartTs);
    const rawT = Math.min(1, elapsed / this.morphDurationMs);
    this.morphProgress = rawT;

    const easeCubicInOut = (u) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);

    const interpolatePoint = (pt, idx) => {
      if (pt.targetX === undefined) return;
      const delay = pt.morphDelay || 0;
      const u = rawT >= 1 ? 1 : Math.min(1, Math.max(0, (rawT - delay) / Math.max(0.2, 1 - delay)));
      const e = easeCubicInOut(u);
      const swirl = Math.sin(u * Math.PI) * 26 * (idx % 2 === 0 ? 1 : -1);
      pt.x = pt.startX + (pt.targetX - pt.startX) * e + swirl;
      pt.y = pt.startY + (pt.targetY - pt.startY) * e;
      pt.z = pt.startZ + (pt.targetZ - pt.startZ) * e + swirl * 0.65;
    };

    this.nodes.forEach(interpolatePoint);
    this.dustParticles.forEach((d, idx) => {
      if (d.isStructural) interpolatePoint(d, idx);
    });
  },

  toggleRotation() {
    this.isOrbiting = !this.isOrbiting;
    const btn = document.getElementById("mindmapOrbitBtn");
    if (btn) {
      btn.innerHTML = this.isOrbiting
        ? '<i data-lucide="pause" style="width:12px;height:12px;display:inline-block;vertical-align:-1px;"></i> Pause Orbit'
        : '<i data-lucide="play" style="width:12px;height:12px;display:inline-block;vertical-align:-1px;"></i> Resume Orbit';
      if (typeof App !== "undefined" && App.renderIcons) App.renderIcons();
    }
  },

  setFilter(filterName, btnEl) {
    this.activeFilter = filterName;
    document.querySelectorAll(".cluster-filter-btn").forEach(b => b.classList.remove("active"));
    if (btnEl) btnEl.classList.add("active");
  },

  resetView() {
    this.rotX = 0.22;
    this.rotY = 0.45;
    this.zoom = 1.0;
    this.panX = 0;
    this.panY = 0;
  },

  project3D(x, y, z, centerX, centerY) {
    const cosY = Math.cos(this.rotY), sinY = Math.sin(this.rotY);
    const x1 = x * cosY + z * sinY;
    const z1 = -x * sinY + z * cosY;

    const cosX = Math.cos(this.rotX), sinX = Math.sin(this.rotX);
    const y1 = y * cosX - z1 * sinX;
    const z2 = y * sinX + z1 * cosX;

    const f = 700;
    const scale = f / (f + z2);

    return {
      screenX: centerX + this.panX + x1 * scale * this.zoom,
      screenY: centerY + this.panY + y1 * scale * this.zoom,
      scale,
      depth: z2,
      alpha: Math.min(Math.max(0.22 + (z2 + 450) / 900, 0.15), 1.0)
    };
  },

  findNodeAt(screenX, screenY) {
    if (!this.canvas) return null;
    const dpr = (typeof App !== "undefined" && App.getEffectiveDpr)
      ? App.getEffectiveDpr("canvas")
      : Math.min(window.devicePixelRatio || 1, window.innerWidth < 768 ? 1.25 : 1.5);
    const centerX = (this.canvas.width / dpr) / 2;
    const centerY = (this.canvas.height / dpr) / 2;

    const visibleNodes = this.nodes
      .filter(n => this.isNodeVisible(n))
      .map(n => {
        const p = this.project3D(n.x, n.y, n.z, centerX, centerY);
        return { node: n, p, dist: Math.hypot(p.screenX - screenX, p.screenY - screenY) };
      })
      .filter(item => item.dist <= Math.max(12, item.node.radius * item.p.scale * this.zoom + 8))
      .sort((a, b) => b.p.depth - a.p.depth);

    return visibleNodes.length > 0 ? visibleNodes[0].node : null;
  },

  isNodeVisible(node) {
    if (this.activeFilter === "all") return true;
    if (this.activeFilter === "school") {
      return node.category === "School" || node.projectCategory === "School";
    }
    if (this.activeFilter === "external") {
      return node.category === "External" || node.projectCategory === "External";
    }
    if (this.activeFilter === "projects") {
      return node.cluster === "projects";
    }
    if (this.activeFilter === "tasks") {
      return node.cluster === "focus" || node.cluster === "trivial";
    }
    if (this.activeFilter === "events") {
      return node.cluster === "events";
    }
    if (this.activeFilter === "reminders") {
      return node.cluster === "reminders";
    }
    return true;
  },

  _shouldAnimate() {
    if (document.hidden) return false;
    const tabExp = document.getElementById("tabExploded");
    if (!tabExp || !tabExp.classList.contains("active")) return false;
    if (typeof Exploded !== "undefined" && Exploded.activeView !== "mindmap") return false;
    return true;
  },

  resumeLoop() {
    if (!this.animFrameId && this._shouldAnimate()) {
      this.startAnimationLoop();
    }
  },

  pauseLoop() {
    if (this.animFrameId) {
      cancelAnimationFrame(this.animFrameId);
      this.animFrameId = null;
    }
  },

  startAnimationLoop() {
    const loop = (ts) => {
      if (!this._shouldAnimate()) {
        this.animFrameId = null;
        return;
      }
      const now = typeof ts === "number" ? ts : performance.now();
      const targetFps = (typeof App !== "undefined" && App.getTargetFps)
        ? App.getTargetFps("mindmap")
        : 45;
      const isBurst = this.isDragging || this.morphProgress < 1;
      const effFps = isBurst ? Math.max(targetFps, 55) : targetFps;
      const minInterval = Math.max(15, Math.round(1000 / Math.max(12, effFps)));
      if (!this._lastFrameTs || (now - this._lastFrameTs) >= minInterval) {
        this._lastFrameTs = now;
        if (this.isOrbiting && !this.isDragging) {
          this.rotY += this.orbitSpeed;
        }
        this.stepMorphAnimation();
        this.draw();
      }
      this.animFrameId = requestAnimationFrame(loop);
    };
    if (this.animFrameId) cancelAnimationFrame(this.animFrameId);
    if (this._shouldAnimate()) {
      this._lastFrameTs = performance.now();
      this.animFrameId = requestAnimationFrame(loop);
    } else {
      this.draw();
    }
  },

  async refresh() {
    try {
      const [explodedRes, unorgRes] = await Promise.all([
        fetch("/api/exploded"),
        fetch("/api/unorganized")
      ]);
      const data = explodedRes.ok ? await explodedRes.json() : {};
      const unorgData = unorgRes.ok ? await unorgRes.json() : [];
      this.build3DConstellation(data, unorgData);
    } catch (err) {
      console.error("Error building 3D constellation:", err);
    }
  },

  hexToRgba(hex, alpha = 1) {
    if (!hex) return `rgba(99, 102, 241, ${alpha})`;
    if (hex.startsWith("rgba")) return hex.replace(/[\d.]+\)$/, `${alpha})`);
    if (hex.startsWith("rgb")) return hex.replace("rgb", "rgba").replace(")", `, ${alpha})`);
    let c = hex.replace("#", "");
    if (c.length === 3) c = c.split("").map(x => x + x).join("");
    const num = parseInt(c, 16);
    if (isNaN(num)) return `rgba(99, 102, 241, ${alpha})`;
    const r = (num >> 16) & 255;
    const g = (num >> 8) & 255;
    const b = num & 255;
    return `rgba(${r}, ${g}, ${b}, ${alpha})`;
  },

  build3DConstellation(data, unorganizedItems) {
    this.nodes = [];
    this.links = [];

    const R = 250;
    const r = 85;
    const getTorusCoords = (phi, theta, rOffset = 0) => {
      const rEff = r + rOffset;
      return {
        x: (R + rEff * Math.cos(theta)) * Math.cos(phi),
        y: rEff * Math.sin(theta),
        z: (R + rEff * Math.cos(theta)) * Math.sin(phi),
      };
    };

    const rawNodes = [];

    // 1. Projects and Project Subtasks
    const projects = data.projects || [];
    const schoolProjects = projects.filter(p => (p.category || "External").toLowerCase() === "school");
    const externalProjects = projects.filter(p => (p.category || "External").toLowerCase() !== "school");

    const collectProjectCluster = (projList, startPhi, phiSpan, baseTheta, isSchool) => {
      const count = projList.length;
      projList.forEach((p, pIdx) => {
        const pPhi = startPhi + (pIdx / Math.max(count, 1)) * phiSpan;
        const pTheta = baseTheta;
        const tPos = getTorusCoords(pPhi, pTheta, 0);
        const pColor = p.color || (isSchool ? "#ec4899" : "#3b82f6");
        const pNode = {
          id: p.id,
          type: "project",
          cluster: "projects",
          shapeRole: "project",
          category: isSchool ? "School" : "External",
          title: p.name,
          description: p.description || "",
          projectName: p.name,
          tasksCount: (p.tasks || []).length,
          torusPhi: pPhi,
          torusTheta: pTheta,
          torusROffset: 0,
          x: tPos.x,
          y: tPos.y,
          z: tPos.z,
          radius: 9.0,
          color: pColor,
          glowColor: this.hexToRgba(pColor, 0.55)
        };
        rawNodes.push(pNode);

        (p.tasks || []).forEach((t, tIdx) => {
          const tTheta = pTheta + ((tIdx + 1) * 1.35) % (Math.PI * 2);
          const tPhi = pPhi + Math.sin(tIdx * 1.4) * 0.08;
          const tOffset = Math.cos(tIdx * 1.8) * 16;
          const tCoords = getTorusCoords(tPhi, tTheta, tOffset);
          const isCompleted = t.status === "completed";
          const isUrgent = !isCompleted && Boolean(t.urgency && (t.urgency.level === "urgent" || t.urgency.level === "high" || t.urgency.level === "overdue"));
          const tColor = isCompleted ? "#a1a1aa" : (isUrgent ? "#FF4500" : (t.tier === "focus" ? "#6366f1" : "#10b981"));

          const tNode = {
            id: t.id,
            type: "task",
            cluster: "projects",
            shapeRole: t.tier === "focus" ? "focus" : "leaf",
            category: isSchool ? "School" : "External",
            projectCategory: isSchool ? "School" : "External",
            title: t.title,
            description: t.description || "",
            dueDate: t.due_date_military || t.due_date || "",
            status: t.status || "pending",
            projectName: p.name,
            tier: t.tier,
            isUrgent,
            torusPhi: tPhi,
            torusTheta: tTheta,
            torusROffset: tOffset,
            x: tCoords.x,
            y: tCoords.y,
            z: tCoords.z,
            radius: isUrgent ? 7.0 : 5.5,
            color: tColor,
            glowColor: this.hexToRgba(tColor, isUrgent ? 0.75 : 0.45)
          };
          rawNodes.push(tNode);
          this.links.push({
            from: pNode,
            to: tNode,
            color: this.hexToRgba(pColor, 0.3),
            cluster: "projects"
          });
        });
      });
    };

    collectProjectCluster(schoolProjects, 0.12, 0.55, 0.65, true);
    collectProjectCluster(externalProjects, 0.78, 0.65, -0.65, false);

    // 2. Standalone Focus Tasks
    const standaloneTasks = data.standalone_tasks || [];
    const focusTasks = standaloneTasks.filter(t => t.tier === "focus");
    focusTasks.forEach((t, idx) => {
      const fPhi = 1.65 + (idx / Math.max(focusTasks.length, 1)) * 1.05;
      const fTheta = (idx * 2.39996) % (Math.PI * 2);
      const fOffset = Math.sin(idx * 2.8) * 18;
      const fCoords = getTorusCoords(fPhi, fTheta, fOffset);
      const isCompleted = t.status === "completed";
      const isUrgent = !isCompleted && Boolean(t.urgency && (t.urgency.level === "urgent" || t.urgency.level === "high" || t.urgency.level === "overdue"));
      const fColor = isCompleted ? "#a1a1aa" : (isUrgent ? "#FF4500" : "#6366f1");

      rawNodes.push({
        id: t.id,
        type: "task",
        cluster: "focus",
        shapeRole: "focus",
        title: t.title,
        description: t.description || "",
        dueDate: t.due_date_military || t.due_date || "",
        status: t.status || "pending",
        tier: "focus",
        isUrgent,
        torusPhi: fPhi,
        torusTheta: fTheta,
        torusROffset: fOffset,
        x: fCoords.x,
        y: fCoords.y,
        z: fCoords.z,
        radius: isUrgent ? 7.5 : 6.0,
        color: fColor,
        glowColor: this.hexToRgba(fColor, isUrgent ? 0.8 : 0.5)
      });
    });

    // 3. Standalone Trivial Tasks
    const trivialTasks = standaloneTasks.filter(t => t.tier === "trivial");
    trivialTasks.forEach((t, idx) => {
      const trPhi = 2.95 + (idx / Math.max(trivialTasks.length, 1)) * 0.98;
      const trTheta = (idx * 2.39996) % (Math.PI * 2);
      const trOffset = Math.cos(idx * 3.1) * 18;
      const trCoords = getTorusCoords(trPhi, trTheta, trOffset);
      const isCompleted = t.status === "completed";
      const isUrgent = !isCompleted && Boolean(t.urgency && (t.urgency.level === "urgent" || t.urgency.level === "high" || t.urgency.level === "overdue"));
      const trColor = isCompleted ? "#d4d4d8" : (isUrgent ? "#FF4500" : "#10b981");

      rawNodes.push({
        id: t.id,
        type: "task",
        cluster: "trivial",
        shapeRole: "leaf",
        title: t.title,
        description: t.description || "",
        dueDate: t.due_date_military || t.due_date || "",
        status: t.status || "pending",
        tier: "trivial",
        isUrgent,
        torusPhi: trPhi,
        torusTheta: trTheta,
        torusROffset: trOffset,
        x: trCoords.x,
        y: trCoords.y,
        z: trCoords.z,
        radius: isUrgent ? 7.0 : 5.0,
        color: trColor,
        glowColor: this.hexToRgba(trColor, isUrgent ? 0.75 : 0.45)
      });
    });

    // 4. Scheduled Events
    const events = data.events || [];
    events.forEach((e, idx) => {
      const ePhi = 4.15 + (idx / Math.max(events.length, 1)) * 0.98;
      const eTheta = (idx * 2.39996) % (Math.PI * 2);
      const eOffset = Math.sin(idx * 2.5) * 16;
      const eCoords = getTorusCoords(ePhi, eTheta, eOffset);
      const eColor = "#0284c7";
      rawNodes.push({
        id: e.id,
        type: "event",
        cluster: "events",
        shapeRole: "leaf",
        title: e.title,
        description: e.description || "",
        dueDate: e.start_time ? App.formatMilitaryTime(e.start_time, true) : "",
        projectName: e.project_name,
        torusPhi: ePhi,
        torusTheta: eTheta,
        torusROffset: eOffset,
        x: eCoords.x,
        y: eCoords.y,
        z: eCoords.z,
        radius: 5.5,
        color: eColor,
        glowColor: this.hexToRgba(eColor, 0.5)
      });
    });

    // 5. Reminders
    const reminders = data.reminders || [];
    reminders.forEach((r, idx) => {
      const rPhi = 5.28 + (idx / Math.max(reminders.length, 1)) * 0.50;
      const rTheta = (idx * 2.39996) % (Math.PI * 2);
      const rOffset = Math.cos(idx * 2.7) * 16;
      const rCoords = getTorusCoords(rPhi, rTheta, rOffset);
      const remColor = "#ec4899";
      rawNodes.push({
        id: r.id,
        type: "reminder",
        cluster: "reminders",
        shapeRole: "reminder",
        title: r.title,
        description: r.details || "",
        torusPhi: rPhi,
        torusTheta: rTheta,
        torusROffset: rOffset,
        x: rCoords.x,
        y: rCoords.y,
        z: rCoords.z,
        radius: 5.0,
        color: remColor,
        glowColor: this.hexToRgba(remColor, 0.45)
      });
    });

    // 6. Unorganized Queue
    if (unorganizedItems && unorganizedItems.length > 0) {
      unorganizedItems.forEach((u, idx) => {
        const uPhi = 5.88 + (idx / Math.max(unorganizedItems.length, 1)) * 0.34;
        const uTheta = (idx * 2.39996) % (Math.PI * 2);
        const uOffset = Math.sin(idx * 2.2) * 16;
        const uCoords = getTorusCoords(uPhi, uTheta, uOffset);
        const unorgColor = "#ea580c";
        rawNodes.push({
          id: u.id,
          type: "unorganized",
          cluster: "unorganized",
          shapeRole: "unorganized",
          title: u.raw_input,
          description: u.reasoning || "Pending manual triage",
          torusPhi: uPhi,
          torusTheta: uTheta,
          torusROffset: uOffset,
          x: uCoords.x,
          y: uCoords.y,
          z: uCoords.z,
          radius: 5.5,
          color: unorgColor,
          glowColor: this.hexToRgba(unorgColor, 0.5)
        });
      });
    }

    // Apply active 3D sculpture shape coordinates
    const total = Math.max(1, rawNodes.length);
    rawNodes.forEach((node, idx) => {
      const coords = this.getShapeCoordinates(this.shapeType, idx, total, {
        isDust: false,
        role: node.shapeRole,
        normPos: (idx + 0.5) / total,
      });
      node.x = coords.x;
      node.y = coords.y;
      node.z = coords.z;
      node.startX = node.x;
      node.startY = node.y;
      node.startZ = node.z;
      node.targetX = node.x;
      node.targetY = node.y;
      node.targetZ = node.z;
    });

    this.nodes = rawNodes;
    this.syncShapePanelUI();
  },

  isDarkTheme() {
    const docTheme = document.documentElement.getAttribute("data-theme") ||
                     (document.body ? document.body.getAttribute("data-theme") : "");
    if (docTheme === "dark" || docTheme === "evening") return true;
    if (docTheme === "light" || docTheme === "morning") return false;
    const bg = getComputedStyle(document.documentElement).getPropertyValue("--bg-primary").trim();
    if (bg.startsWith("#")) {
      const hex = bg.replace("#", "");
      if (hex.length === 6) {
        const r = parseInt(hex.substr(0, 2), 16);
        const g = parseInt(hex.substr(2, 2), 16);
        const b = parseInt(hex.substr(4, 2), 16);
        return (0.299 * r + 0.587 * g + 0.114 * b) < 128;
      }
    }
    return false;
  },

  drawTorusGuides(ctx, centerX, centerY, isDark, clarityAlphaScale = 1) {
    const rings = [
      { rad: 250, theta: 0, alpha: (isDark ? 0.11 : 0.14) * clarityAlphaScale },
      { rad: 250 + 85, theta: 0, alpha: (isDark ? 0.055 : 0.075) * clarityAlphaScale },
      { rad: 250 - 85, theta: 0, alpha: (isDark ? 0.055 : 0.075) * clarityAlphaScale },
    ];
    ctx.save();
    ctx.lineWidth = 1;
    ctx.setLineDash([3, 7]);
    rings.forEach((ring) => {
      ctx.beginPath();
      const steps = 48;
      for (let i = 0; i <= steps; i++) {
        const phi = (i / steps) * Math.PI * 2;
        const p = this.project3D(ring.rad * Math.cos(phi), 0, ring.rad * Math.sin(phi), centerX, centerY);
        if (i === 0) ctx.moveTo(p.screenX, p.screenY);
        else ctx.lineTo(p.screenX, p.screenY);
      }
      ctx.strokeStyle = isDark ? `rgba(148, 163, 184, ${ring.alpha})` : `rgba(51, 65, 85, ${ring.alpha})`;
      ctx.stroke();
    });
    ctx.setLineDash([]);
    ctx.restore();
  },

  drawSphereGuides(ctx, centerX, centerY, isDark, clarityAlphaScale = 1) {
    const R = 248;
    ctx.save();
    ctx.lineWidth = 1;
    ctx.setLineDash([3, 7]);
    const strokeCol = (a) => isDark
      ? `rgba(148, 163, 184, ${(a * clarityAlphaScale).toFixed(3)})`
      : `rgba(51, 65, 85, ${(a * clarityAlphaScale).toFixed(3)})`;

    // Latitude rings (equator + tropics)
    [
      { y: 0, rad: R, a: isDark ? 0.18 : 0.21 },
      { y: -R * 0.52, rad: R * Math.cos(Math.asin(0.52)), a: isDark ? 0.10 : 0.12 },
      { y: R * 0.52, rad: R * Math.cos(Math.asin(0.52)), a: isDark ? 0.10 : 0.12 },
    ].forEach((ring) => {
      ctx.beginPath();
      const steps = 48;
      for (let i = 0; i <= steps; i++) {
        const phi = (i / steps) * Math.PI * 2;
        const p = this.project3D(ring.rad * Math.cos(phi), ring.y, ring.rad * Math.sin(phi), centerX, centerY);
        if (i === 0) ctx.moveTo(p.screenX, p.screenY);
        else ctx.lineTo(p.screenX, p.screenY);
      }
      ctx.strokeStyle = strokeCol(ring.a);
      ctx.stroke();
    });

    // Inclined ecliptic armillary gimbal ring
    ctx.beginPath();
    const eTilt = 0.56;
    for (let i = 0; i <= 56; i++) {
      const th = (i / 56) * Math.PI * 2;
      const ex = Math.cos(th) * (R * 1.05);
      const ez = Math.sin(th) * (R * 1.05);
      const p = this.project3D(ex, Math.sin(eTilt) * ez, Math.cos(eTilt) * ez, centerX, centerY);
      if (i === 0) ctx.moveTo(p.screenX, p.screenY);
      else ctx.lineTo(p.screenX, p.screenY);
    }
    ctx.strokeStyle = isDark
      ? `rgba(251, 191, 36, ${(0.16 * clarityAlphaScale).toFixed(3)})`
      : `rgba(180, 83, 9, ${(0.18 * clarityAlphaScale).toFixed(3)})`;
    ctx.stroke();

    // 2 orthogonal meridian rings
    [0, Math.PI * 0.5].forEach((rotMer) => {
      ctx.beginPath();
      const cosM = Math.cos(rotMer);
      const sinM = Math.sin(rotMer);
      for (let i = 0; i <= 48; i++) {
        const theta = (i / 48) * Math.PI * 2;
        const px = Math.cos(theta) * R;
        const py = Math.sin(theta) * R;
        const p = this.project3D(px * cosM, py, px * sinM, centerX, centerY);
        if (i === 0) ctx.moveTo(p.screenX, p.screenY);
        else ctx.lineTo(p.screenX, p.screenY);
      }
      ctx.strokeStyle = strokeCol(isDark ? 0.08 : 0.10);
      ctx.stroke();
    });

    ctx.setLineDash([]);
    ctx.restore();
  },

  drawShapeGuides(ctx, centerX, centerY, isDark, clarityAlphaScale = 1) {
    if (this.shapeType === "sphere") {
      this.drawSphereGuides(ctx, centerX, centerY, isDark, clarityAlphaScale);
      return;
    }
    if (this.shapeType === "torus") {
      this.drawTorusGuides(ctx, centerX, centerY, isDark, clarityAlphaScale);
      return;
    }

    ctx.save();
    ctx.lineWidth = 1;
    ctx.setLineDash([3, 7]);
    const strokeCol = (a) => isDark
      ? `rgba(148, 163, 184, ${(a * clarityAlphaScale).toFixed(3)})`
      : `rgba(51, 65, 85, ${(a * clarityAlphaScale).toFixed(3)})`;

    if (this.shapeType === "tree") {
      // Botanical structural guide curves: 6 trunk-to-bough-to-root silhouettes + canopy crown horizons
      for (let arm = 0; arm < 6; arm++) {
        const ang = (arm / 6) * Math.PI * 2;
        const cosA = Math.cos(ang);
        const sinA = Math.sin(ang);
        const pRoot = this.project3D(cosA * 150, 212, sinA * 150, centerX, centerY);
        const pBase = this.project3D(cosA * 32, 160, sinA * 32, centerX, centerY);
        const pWaist = this.project3D(cosA * 26, 48, sinA * 26, centerX, centerY);
        const pBough = this.project3D(cosA * 145, -72, sinA * 145, centerX, centerY);
        ctx.beginPath();
        ctx.moveTo(pRoot.screenX, pRoot.screenY);
        ctx.quadraticCurveTo(pBase.screenX, pBase.screenY, pWaist.screenX, pWaist.screenY);
        ctx.lineTo(pBough.screenX, pBough.screenY);
        ctx.strokeStyle = isDark
          ? `rgba(52, 211, 153, ${(0.11 * clarityAlphaScale).toFixed(3)})`
          : `rgba(4, 120, 87, ${(0.13 * clarityAlphaScale).toFixed(3)})`;
        ctx.stroke();
      }
      const rings = [
        { rad: 205, y: -92, a: 0.09 },
        { rad: 158, y: -158, a: 0.085 },
        { rad: 34, y: 120, a: 0.075 },
      ];
      rings.forEach((rg) => {
        ctx.beginPath();
        for (let i = 0; i <= 40; i++) {
          const phi = (i / 40) * Math.PI * 2;
          const p = this.project3D(rg.rad * Math.cos(phi), rg.y, rg.rad * Math.sin(phi), centerX, centerY);
          if (i === 0) ctx.moveTo(p.screenX, p.screenY);
          else ctx.lineTo(p.screenX, p.screenY);
        }
        ctx.strokeStyle = strokeCol(rg.a);
        ctx.stroke();
      });
    } else if (this.shapeType === "saturn_v") {
      // Crisp Apollo Saturn V hull architecture: spine axis, longitudinal hull stringers, stage rings & 4 swept fins
      const axisTop = this.project3D(0, -274, 0, centerX, centerY);
      const axisBot = this.project3D(0, 240, 0, centerX, centerY);
      ctx.beginPath();
      ctx.moveTo(axisTop.screenX, axisTop.screenY);
      ctx.lineTo(axisBot.screenX, axisBot.screenY);
      ctx.strokeStyle = strokeCol(0.09);
      ctx.stroke();

      // 4 Longitudinal fuselage profile stringers (CSM -> S-IVB -> S-II -> S-IC)
      ctx.setLineDash([4, 5]);
      for (let k = 0; k < 4; k++) {
        const ang = (k / 4) * Math.PI * 2 + Math.PI / 4;
        const c = Math.cos(ang), s = Math.sin(ang);
        const pts = [
          [c * 4, -270, s * 4],
          [c * 20, -192, s * 20],
          [c * 36, -124, s * 36],
          [c * 36, -52, s * 36],
          [c * 56, -22, s * 56],
          [c * 64, 62, s * 64],
          [c * 64, 188, s * 64],
        ];
        ctx.beginPath();
        pts.forEach(([x, y, z], idx) => {
          const p = this.project3D(x, y, z, centerX, centerY);
          if (idx === 0) ctx.moveTo(p.screenX, p.screenY);
          else ctx.lineTo(p.screenX, p.screenY);
        });
        ctx.strokeStyle = strokeCol(0.11);
        ctx.stroke();
      }
      ctx.setLineDash([]);

      // 4 Swept cruciform delta fin outlines
      for (let f = 0; f < 4; f++) {
        const fa = (f / 4) * Math.PI * 2;
        const cf = Math.cos(fa), sf = Math.sin(fa);
        const fTop = this.project3D(cf * 64, 142, sf * 64, centerX, centerY);
        const fTipTop = this.project3D(cf * 120, 178, sf * 120, centerX, centerY);
        const fTipBot = this.project3D(cf * 120, 206, sf * 120, centerX, centerY);
        const fRootBot = this.project3D(cf * 64, 188, sf * 64, centerX, centerY);
        ctx.beginPath();
        ctx.moveTo(fTop.screenX, fTop.screenY);
        ctx.lineTo(fTipTop.screenX, fTipTop.screenY);
        ctx.lineTo(fTipBot.screenX, fTipBot.screenY);
        ctx.lineTo(fRootBot.screenX, fRootBot.screenY);
        ctx.strokeStyle = isDark
          ? `rgba(125, 211, 252, ${(0.18 * clarityAlphaScale).toFixed(3)})`
          : `rgba(3, 105, 161, ${(0.20 * clarityAlphaScale).toFixed(3)})`;
        ctx.stroke();
      }

      ctx.setLineDash([3, 7]);
      [
        { rad: 20, y: -196, a: 0.085 },
        { rad: 36, y: -124, a: 0.09 },
        { rad: 56, y: -22, a: 0.095 },
        { rad: 64, y: 62, a: 0.11 },
        { rad: 64, y: 188, a: 0.11 },
      ].forEach((rg) => {
        ctx.beginPath();
        for (let i = 0; i <= 32; i++) {
          const phi = (i / 32) * Math.PI * 2;
          const p = this.project3D(rg.rad * Math.cos(phi), rg.y, rg.rad * Math.sin(phi), centerX, centerY);
          if (i === 0) ctx.moveTo(p.screenX, p.screenY);
          else ctx.lineTo(p.screenX, p.screenY);
        }
        ctx.strokeStyle = strokeCol(rg.a);
        ctx.stroke();
      });
    }

    ctx.setLineDash([]);
    ctx.restore();
  },

  _getStructuralDustFill(d, finalAlpha, isDark) {
    const a = finalAlpha.toFixed(3);
    if (!d.isStructural) {
      return isDark ? `rgba(226, 232, 240, ${a})` : `rgba(71, 85, 105, ${(finalAlpha * 0.85).toFixed(3)})`;
    }
    const r = d.region;
    if (this.shapeType === "saturn_v") {
      if (r === "plume") {
        return isDark ? `rgba(251, 191, 36, ${Math.min(0.9, finalAlpha * 1.8).toFixed(3)})` : `rgba(217, 119, 6, ${Math.min(0.85, finalAlpha * 1.6).toFixed(3)})`;
      }
      if (r === "s1_dark") {
        return isDark ? `rgba(129, 140, 248, ${Math.min(0.85, finalAlpha * 1.45).toFixed(3)})` : `rgba(30, 41, 59, ${Math.min(0.82, finalAlpha * 1.55).toFixed(3)})`;
      }
      if (r === "fin" || r === "engine") {
        return isDark ? `rgba(125, 211, 252, ${a})` : `rgba(3, 105, 161, ${a})`;
      }
    } else if (this.shapeType === "tree") {
      if (r === "canopy") {
        return isDark ? `rgba(110, 231, 183, ${a})` : `rgba(5, 150, 105, ${a})`;
      }
      if (r === "trunk" || r === "buttress" || r === "bough") {
        return isDark ? `rgba(253, 186, 116, ${a})` : `rgba(146, 64, 14, ${a})`;
      }
    } else if (this.shapeType === "sphere" && r === "band") {
      return isDark ? `rgba(253, 224, 71, ${Math.min(0.85, finalAlpha * 1.4).toFixed(3)})` : `rgba(180, 83, 9, ${a})`;
    }
    return isDark ? `rgba(226, 232, 240, ${a})` : `rgba(71, 85, 105, ${(finalAlpha * 0.88).toFixed(3)})`;
  },

  draw() {
    if (!this.canvas || !this.ctx) return;
    const ctx = this.ctx;
    const dpr = this._dpr || ((typeof App !== "undefined" && App.getEffectiveDpr)
      ? App.getEffectiveDpr("mindmap")
      : Math.min(window.devicePixelRatio || 1, window.innerWidth < 768 ? 1.25 : 1.5));
    const width = this.canvas.width / dpr;
    const height = this.canvas.height / dpr;
    const centerX = width / 2;
    const centerY = height / 2;

    ctx.clearRect(0, 0, width, height);

    const isDark = this.isDarkTheme();
    const computedText = getComputedStyle(document.documentElement).getPropertyValue("--text-main").trim();
    const labelColor = isDark ? (computedText || "#f4f4f5") : (computedText || "#18181b");

    // Clarity scales upward smoothly as more tasks/projects populate the constellation
    const clarityRatio = Math.min(1, 0.24 + (this.nodes.length / 45) * 0.76);
    this.drawShapeGuides(ctx, centerX, centerY, isDark, clarityRatio);

    this.dustParticles.forEach(d => {
      const p = this.project3D(d.x, d.y, d.z, centerX, centerY);
      const dustScale = d.isStructural ? (0.35 + clarityRatio * 0.85) : 1.0;
      const finalAlpha = d.alpha * p.alpha * dustScale;
      if (finalAlpha <= 0.01) return;

      ctx.beginPath();
      ctx.arc(p.screenX, p.screenY, Math.max(0.55, d.radius * p.scale * this.zoom), 0, Math.PI * 2);
      ctx.fillStyle = this._getStructuralDustFill(d, finalAlpha, isDark);
      ctx.fill();
    });

    // 2. Project all nodes and sort by depth (farthest first)
    const projectedNodes = this.nodes
      .filter(n => this.isNodeVisible(n))
      .map(n => ({
        node: n,
        p: this.project3D(n.x, n.y, n.z, centerX, centerY)
      }))
      .sort((a, b) => a.p.depth - b.p.depth);

    const projectedMap = new Map();
    projectedNodes.forEach(item => projectedMap.set(item.node, item.p));

    const hovered = this.hoveredNode;
    const focusConnected = new Set();
    if (hovered) {
      focusConnected.add(hovered);
      this.links.forEach(link => {
        if (link.from === hovered) focusConnected.add(link.to);
        else if (link.to === hovered) focusConnected.add(link.from);
      });
    }

    // 3. Draw Constellation Links
    this.links.forEach(link => {
      if (!this.isNodeVisible(link.from) || !this.isNodeVisible(link.to)) return;
      const p1 = projectedMap.get(link.from);
      const p2 = projectedMap.get(link.to);
      if (!p1 || !p2) return;

      const isLinkFocused = hovered && (link.from === hovered || link.to === hovered);
      const dimFactor = hovered ? (isLinkFocused ? 1.0 : 0.16) : 0.7;
      const avgAlpha = ((p1.alpha + p2.alpha) / 2) * dimFactor;
      ctx.beginPath();
      ctx.moveTo(p1.screenX, p1.screenY);
      ctx.lineTo(p2.screenX, p2.screenY);
      ctx.strokeStyle = link.color;
      ctx.globalAlpha = avgAlpha;
      ctx.lineWidth = Math.max(0.8, (isLinkFocused ? 1.8 : 1.15) * ((p1.scale + p2.scale) / 2) * this.zoom);
      ctx.stroke();
      ctx.globalAlpha = 1.0;
    });

    // 4. Draw Radiant Glowing Dots & Smooth Continuous-Scale Tags
    projectedNodes.forEach(({ node, p }) => {
      const isHovered = this.hoveredNode === node;
      const isFocusNeighbor = hovered ? focusConnected.has(node) : true;
      const baseR = (node.radius || 6) * p.scale * this.zoom;
      const r = Math.max(2.5, baseR);

      ctx.save();
      ctx.globalAlpha = hovered && !isFocusNeighbor ? p.alpha * 0.28 : p.alpha;

      if (node.isUrgent) {
        const pulse = (Math.sin(Date.now() / 200) + 1) / 2;
        const pulseR = r * (1.8 + pulse * 1.4);

        ctx.beginPath();
        ctx.arc(p.screenX, p.screenY, pulseR, 0, Math.PI * 2);
        ctx.strokeStyle = `rgba(255, 69, 0, ${(0.45 * (1 - pulse)).toFixed(3)})`;
        ctx.lineWidth = 1.4;
        ctx.stroke();

        ctx.beginPath();
        ctx.arc(p.screenX, p.screenY, r * (1.2 + pulse * 0.5), 0, Math.PI * 2);
        ctx.fillStyle = `rgba(255, 69, 0, ${(0.15 * (1 - pulse)).toFixed(3)})`;
        ctx.fill();
      }

      const haloR = isHovered ? r * 3.8 : (node.isUrgent ? r * 3.0 : r * 2.4);
      const haloGrad = ctx.createRadialGradient(p.screenX, p.screenY, 0, p.screenX, p.screenY, haloR);
      const haloAlpha = isHovered ? "0.68" : (node.isUrgent ? "0.58" : "0.40");
      haloGrad.addColorStop(0, this.hexToRgba(node.color, haloAlpha));
      haloGrad.addColorStop(0.45, this.hexToRgba(node.color, (parseFloat(haloAlpha) * 0.35).toFixed(2)));
      haloGrad.addColorStop(1, this.hexToRgba(node.color, "0"));

      ctx.beginPath();
      ctx.arc(p.screenX, p.screenY, haloR, 0, Math.PI * 2);
      ctx.fillStyle = haloGrad;
      ctx.fill();

      const coreGrad = ctx.createRadialGradient(p.screenX, p.screenY, 0, p.screenX, p.screenY, r);
      coreGrad.addColorStop(0, "rgba(255, 255, 255, 0.98)");
      coreGrad.addColorStop(0.4, node.color);
      coreGrad.addColorStop(1, node.color);

      ctx.beginPath();
      ctx.arc(p.screenX, p.screenY, r, 0, Math.PI * 2);
      ctx.fillStyle = coreGrad;
      ctx.fill();

      if (isHovered) {
        ctx.beginPath();
        ctx.arc(p.screenX, p.screenY, r + 2, 0, Math.PI * 2);
        ctx.strokeStyle = isDark ? "rgba(255, 255, 255, 0.9)" : "rgba(15, 23, 42, 0.72)";
        ctx.lineWidth = 1.6;
        ctx.stroke();
      }

      // Smooth continuous perspective tag scaling (fixed 13px reference scaled continuously via ctx.scale)
      const persp = p.scale * this.zoom;
      const isHighlight = isHovered || (hovered && isFocusNeighbor && node !== hovered);
      const isLandmark = node.type === "project" || node.isUrgent;
      const smoothVisibility = isHighlight
        ? 1.0
        : (isLandmark ? Math.min(1, Math.max(0, (persp - 0.68) / 0.26)) : 0);

      if (smoothVisibility > 0.02) {
        const labelScale = Math.min(1.65, Math.max(0.56, persp * 0.84));
        const maxLen = isHovered ? 34 : 20;
        let titleText = node.title || "";
        if (titleText.length > maxLen) titleText = titleText.substring(0, maxLen) + "…";

        ctx.save();
        ctx.globalAlpha = (hovered && !isFocusNeighbor ? p.alpha * 0.28 : p.alpha) * smoothVisibility;
        ctx.font = "600 13px 'Geist', 'Inter', system-ui, sans-serif";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        const tw = ctx.measureText(titleText).width;
        const padX = 8;
        const pillW = tw + padX * 2;
        const pillH = 20;
        const labelX = p.screenX;
        const labelY = p.screenY + r + (pillH * 0.5 + 5) * labelScale;

        ctx.translate(labelX, labelY);
        ctx.scale(labelScale, labelScale);
        ctx.beginPath();
        if (ctx.roundRect) {
          ctx.roundRect(-pillW / 2, -pillH / 2, pillW, pillH, 999);
        } else {
          ctx.rect(-pillW / 2, -pillH / 2, pillW, pillH);
        }
        ctx.fillStyle = isDark
          ? (isHovered ? "rgba(10, 15, 28, 0.86)" : "rgba(10, 15, 28, 0.64)")
          : (isHovered ? "rgba(255, 255, 255, 0.92)" : "rgba(255, 255, 255, 0.78)");
        ctx.fill();
        ctx.fillStyle = labelColor;
        ctx.fillText(titleText, 0, 0.5);
        ctx.restore();
      }

      ctx.restore();
    });
  },

  showTooltip(node, mouseX, mouseY) {
    if (!this.tooltip) return;

    const titleEl = document.getElementById("mindmapTooltipTitle");
    const metaEl = document.getElementById("mindmapTooltipMeta");
    const descEl = document.getElementById("mindmapTooltipDesc");

    if (titleEl) titleEl.textContent = node.title;

    if (metaEl) {
      let typeLabel = "Item";
      if (node.type === "project") typeLabel = "Project";
      else if (node.type === "task") typeLabel = node.tier === "focus" ? "Focus Task" : "Trivial Task";
      else if (node.type === "event") typeLabel = "Event";
      else if (node.type === "reminder") typeLabel = "Reminder";
      else if (node.type === "unorganized") typeLabel = "Unsorted";

      const projLabel = node.projectName ? App.escapeHtml(node.projectName) : "";
      const statusLabel = node.status === "completed" ? "Completed" : "Active";
      const dueLabel = node.dueDate ? `Due ${App.formatMilitaryTime(node.dueDate, true)}` : "";

      metaEl.innerHTML = `
        <span class="mindmap-meta-chip">${typeLabel}</span>
        ${projLabel ? `<span class="mindmap-meta-chip">${projLabel}</span>` : ""}
        ${node.status ? `<span class="mindmap-meta-chip">${statusLabel}</span>` : ""}
        ${dueLabel ? `<span class="mindmap-meta-chip">${dueLabel}</span>` : ""}
      `;
    }

    if (descEl) {
      if (node.description && node.description.trim()) {
        descEl.style.display = "block";
        descEl.textContent = node.description;
      } else {
        descEl.style.display = "none";
      }
    }

    this.positionTooltip(mouseX, mouseY);
    this.tooltip.style.display = "block";
  },

  positionTooltip(mouseX, mouseY) {
    if (!this.tooltip || !this.canvas) return;
    const parent = this.canvas.parentElement;
    let left = mouseX + 16;
    let top = mouseY + 16;

    if (left + 300 > parent.clientWidth) {
      left = mouseX - 310;
    }
    if (top + 160 > parent.clientHeight) {
      top = mouseY - 140;
    }

    this.tooltip.style.left = `${Math.max(10, left)}px`;
    this.tooltip.style.top = `${Math.max(10, top)}px`;
  },

  hideTooltip() {
    if (this.tooltip) {
      this.tooltip.style.display = "none";
    }
  }
};

window.Mindmap = Mindmap;
