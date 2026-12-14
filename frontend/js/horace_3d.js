/**
 * Horace 3D: Embodied, Low-Poly, Free-Roaming Companion Engine
 *
 * Uses Three.js (r128) for a faceted minimalist 3D character that roams the
 * frosted viewport, avoids the free-drag panel, tracks cursor/typing gaze,
 * reacts physically to hover/click/double-click/drag/fling, and performs 6
 * animated thinking/busy props while waiting on local LLM output.
 * Includes a deterministic 2D faceted fallback if WebGL is unavailable.
 */

const Horace3D = {
  active: false,
  mood: "idle",
  busyAnim: "",
  _inited: false,
  _useFallback2D: false,
  _rafId: 0,
  _lastTs: 0,
  _t: 0,

  // Three.js objects
  _canvas: null,
  _stage: null,
  _emoteEl: null,
  _renderer: null,
  _scene: null,
  _camera: null,
  _raycaster: null,
  _rig: null,
  _props: {},
  _sparks: [],
  _ctx2d: null,

  // Physics & roaming state (in world coordinates on z = 0 plane)
  pos: { x: -2.2, y: 0.7, z: 0 },
  vel: { x: 0, y: 0 },
  target: { x: -2.2, y: 0.7 },
  scaleSpring: { x: 1, y: 1, z: 1 },
  rotOffset: { x: 0, y: 0, z: 0 },

  // Interaction state
  hovered: false,
  dragging: false,
  _downPos: { x: 0, y: 0 },
  _downWorld: { x: 0, y: 0 },
  _dragVel: { x: 0, y: 0 },
  _lastPtr: { x: 0, y: 0, t: 0 },
  _ptrWorld: { x: 0, y: 0, active: false },
  _lastInteractAt: 0,
  _summonAge: 0,
  _boopTimer: 0,
  _flipTimer: 0,
  _typingAttentionTimer: 0,
  _waypointTimer: 1.5,
  _blinkTimer: 2.8,
  _emoteTimer: 0,
  _hitCenterScreen: { x: 0, y: 0 },

  BOOP_EMOTES: ["boop", "oi", "hey!", "sup", "chill", "heh"],
  FLING_EMOTES: ["wheee", "yeet!", "woah", "zoom"],

  init() {
    if (this._inited) return;
    this._inited = true;

    this._stage = document.getElementById("horaceStage3D");
    this._canvas = document.getElementById("horace3DCanvas");
    this._emoteEl = document.getElementById("horace3DEmote");
    if (!this._canvas) return;

    this._initRenderer();
    this._bindEvents();
    this._resize();
    if (typeof MutationObserver !== "undefined") {
      new MutationObserver(() => {
        if (this.active) this.applyThemePalette();
      }).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
    }
  },

  _isLightTheme() {
    const t = document.documentElement.getAttribute("data-theme") || "dark";
    return t === "light" || t === "morning" || t === "afternoon";
  },

  _getThemePalette() {
    const light = this._isLightTheme();
    return light
      ? {
          shell: 0xe6eefc,
          shellEmissive: 0x0ea5e9,
          shellEmissiveInt: 0.1,
          torso: 0xd6e4fa,
          visor: 0x0c182c,
          limb: 0x0284c7,
          eye: 0x38bdf8,
          core: 0x6366f1,
          trim: 0x0284c7,
          edgeColor: 0x0284c7,
        }
      : {
          shell: 0x1e293b,
          shellEmissive: 0x0e7490,
          shellEmissiveInt: 0.22,
          torso: 0x172033,
          visor: 0x050914,
          limb: 0x38bdf8,
          eye: 0x38bdf8,
          core: 0x818cf8,
          trim: 0x22d3ee,
          edgeColor: 0x38bdf8,
        };
  },

  _initRenderer() {
    if (typeof window.THREE === "undefined") {
      this._initFallback2D();
      return;
    }

    try {
      const renderer = new THREE.WebGLRenderer({
        canvas: this._canvas,
        alpha: true,
        antialias: true,
        powerPreference: "high-performance",
      });
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      renderer.setClearColor(0x000000, 0);

      const scene = new THREE.Scene();
      const aspect = Math.max(0.5, window.innerWidth / Math.max(1, window.innerHeight));
      const camera = new THREE.PerspectiveCamera(38, aspect, 0.1, 100);
      camera.position.set(0, 0.2, 12.5);
      camera.lookAt(0, 0, 0);

      // Soft sculpted studio lighting for clean low-poly facets
      const hemi = new THREE.HemisphereLight(0xe0f2fe, 0x0f172a, 0.95);
      scene.add(hemi);

      const keyLight = new THREE.DirectionalLight(0xffffff, 1.05);
      keyLight.position.set(4.5, 6.5, 8);
      scene.add(keyLight);

      const rimLight = new THREE.DirectionalLight(0x38bdf8, 0.95);
      rimLight.position.set(-5.5, 2.5, -4);
      scene.add(rimLight);

      const accentLight = new THREE.PointLight(0x818cf8, 0.85, 16);
      accentLight.position.set(3, -3, 5);
      scene.add(accentLight);

      this._renderer = renderer;
      this._scene = scene;
      this._camera = camera;
      this._raycaster = new THREE.Raycaster();
      this._hemiLight = hemi;
      this._rimLight = rimLight;

      this._buildLowPolyRig();
      this._buildBusyProps();
      this._buildSparkPool();
      this.applyThemePalette();
    } catch (err) {
      console.warn("Horace3D WebGL init fell back to 2D low-poly canvas:", err);
      this._initFallback2D();
    }
  },

  _initFallback2D() {
    this._useFallback2D = true;
    this._ctx2d = this._canvas ? this._canvas.getContext("2d") : null;
  },

  _buildLowPolyRig() {
    const T = THREE;
    const root = new T.Group();
    const body = new T.Group();
    root.add(body);

    const shellMat = new T.MeshStandardMaterial({
      color: 0x1e293b,
      emissive: 0x0e7490,
      emissiveIntensity: 0.22,
      roughness: 0.34,
      metalness: 0.28,
      flatShading: true,
    });
    const torsoMat = new T.MeshStandardMaterial({
      color: 0x172033,
      emissive: 0x1e1b4b,
      emissiveIntensity: 0.22,
      roughness: 0.4,
      metalness: 0.32,
      flatShading: true,
    });
    const visorMat = new T.MeshStandardMaterial({
      color: 0x050914,
      emissive: 0x071526,
      emissiveIntensity: 0.3,
      roughness: 0.18,
      metalness: 0.65,
      flatShading: true,
    });
    const eyeMat = new T.MeshStandardMaterial({
      color: 0x7dd3fc,
      emissive: 0x38bdf8,
      emissiveIntensity: 1.35,
      roughness: 0.15,
      flatShading: true,
    });
    const coreMat = new T.MeshStandardMaterial({
      color: 0xa5b4fc,
      emissive: 0x6366f1,
      emissiveIntensity: 1.25,
      roughness: 0.2,
      flatShading: true,
    });
    const limbMat = new T.MeshStandardMaterial({
      color: 0x38bdf8,
      emissive: 0x0284c7,
      emissiveIntensity: 0.45,
      roughness: 0.28,
      metalness: 0.35,
      flatShading: true,
    });
    const glowRingMat = new T.MeshBasicMaterial({
      color: 0x38bdf8,
      transparent: true,
      opacity: 0.55,
      side: T.DoubleSide,
    });

    // 1. Head group
    const head = new T.Group();
    head.position.set(0, 0.36, 0);
    body.add(head);

    const headGeo = new T.IcosahedronGeometry(0.58, 1);
    const headMesh = new T.Mesh(headGeo, shellMat);
    headMesh.scale.set(1.16, 0.9, 0.94);
    head.add(headMesh);

    const edgeGeo = new T.EdgesGeometry(headGeo, 20);
    const edgeMat = new T.LineBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0.32 });
    const headWire = new T.LineSegments(edgeGeo, edgeMat);
    headWire.scale.set(1.165, 0.905, 0.945);
    head.add(headWire);

    // Visor plate
    const visorMesh = new T.Mesh(new T.BoxGeometry(0.84, 0.34, 0.22), visorMat);
    visorMesh.position.set(0, 0.01, 0.48);
    head.add(visorMesh);

    // Expressive eyes
    const eyesGroup = new T.Group();
    eyesGroup.position.set(0, 0.01, 0.60);
    head.add(eyesGroup);

    const eyeGeo = new T.BoxGeometry(0.15, 0.14, 0.07);
    const eyeL = new T.Mesh(eyeGeo, eyeMat);
    eyeL.position.set(-0.2, 0, 0);
    const eyeR = new T.Mesh(eyeGeo, eyeMat);
    eyeR.position.set(0.2, 0, 0);
    eyesGroup.add(eyeL, eyeR);

    // Side ear pods
    const earGeo = new T.CylinderGeometry(0.11, 0.14, 0.24, 6);
    const earL = new T.Mesh(earGeo, limbMat);
    earL.rotation.z = Math.PI / 2;
    earL.position.set(-0.68, 0, 0);
    const earR = new T.Mesh(earGeo, limbMat);
    earR.rotation.z = Math.PI / 2;
    earR.position.set(0.68, 0, 0);
    head.add(earL, earR);

    // Antenna stem + floating diamond beacon
    const antStem = new T.Mesh(new T.CylinderGeometry(0.032, 0.045, 0.26, 6), limbMat);
    antStem.position.set(0, 0.58, 0);
    head.add(antStem);

    const antTip = new T.Mesh(new T.OctahedronGeometry(0.12, 0), eyeMat);
    antTip.position.set(0, 0.77, 0);
    head.add(antTip);

    // 2. Torso group (low-poly tapered hexagon + diamond chest core)
    const torso = new T.Group();
    torso.position.set(0, -0.48, 0);
    body.add(torso);

    const torsoMesh = new T.Mesh(new T.CylinderGeometry(0.42, 0.26, 0.64, 6), torsoMat);
    torso.add(torsoMesh);

    const collar = new T.Mesh(new T.CylinderGeometry(0.32, 0.38, 0.09, 6), limbMat);
    collar.position.set(0, 0.34, 0);
    torso.add(collar);

    const core = new T.Mesh(new T.OctahedronGeometry(0.14, 0), coreMat);
    core.position.set(0, 0.03, 0.34);
    core.scale.set(0.9, 1.15, 0.6);
    torso.add(core);

    // 3. Detached floating servo hands
    const handGeo = new T.OctahedronGeometry(0.16, 0);
    const handL = new T.Mesh(handGeo, limbMat);
    handL.scale.set(0.92, 1.15, 0.88);
    handL.position.set(-0.66, -0.45, 0.14);

    const handR = new T.Mesh(handGeo, limbMat);
    handR.scale.set(0.92, 1.15, 0.88);
    handR.position.set(0.66, -0.45, 0.14);
    body.add(handL, handR);

    // 4. Low-poly hover thruster boots + under-glow halo
    const footGeo = new T.ConeGeometry(0.14, 0.24, 4);
    const footL = new T.Mesh(footGeo, limbMat);
    footL.rotation.y = Math.PI / 4;
    footL.position.set(-0.22, -0.96, 0.04);

    const footR = new T.Mesh(footGeo, limbMat);
    footR.rotation.y = Math.PI / 4;
    footR.position.set(0.22, -0.96, 0.04);

    const hoverHalo = new T.Mesh(new T.RingGeometry(0.26, 0.42, 6), glowRingMat);
    hoverHalo.rotation.x = Math.PI / 2;
    hoverHalo.position.set(0, -1.16, 0);
    body.add(footL, footR, hoverHalo);

    this._scene.add(root);

    this._rig = {
      root,
      body,
      head,
      torso,
      eyesGroup,
      eyeL,
      eyeR,
      antTip,
      core,
      handL,
      handR,
      footL,
      footR,
      hoverHalo,
      hitMeshes: [headMesh, visorMesh, torsoMesh, handL, handR, footL, footR],
      mats: { shellMat, torsoMat, visorMat, eyeMat, coreMat, limbMat, glowRingMat, edgeMat },
    };
  },

  _buildCogMesh(outerR, innerR, colorHex) {
    const T = THREE;
    const grp = new T.Group();
    const mat = new T.MeshStandardMaterial({
      color: colorHex,
      emissive: colorHex,
      emissiveIntensity: 0.7,
      roughness: 0.25,
      flatShading: true,
    });
    const ring = new T.Mesh(new T.TorusGeometry(outerR * 0.72, (outerR - innerR) * 0.35, 6, 12), mat);
    grp.add(ring);
    const toothGeo = new T.BoxGeometry(outerR * 0.28, outerR * 0.28, 0.08);
    for (let i = 0; i < 8; i++) {
      const ang = (i / 8) * Math.PI * 2;
      const tooth = new T.Mesh(toothGeo, mat);
      tooth.position.set(Math.cos(ang) * outerR * 0.88, Math.sin(ang) * outerR * 0.88, 0);
      tooth.rotation.z = ang;
      grp.add(tooth);
    }
    return grp;
  },

  _buildBusyProps() {
    const T = THREE;
    const body = this._rig.body;

    // 1. Juggle orbs
    const juggleGrp = new T.Group();
    juggleGrp.visible = false;
    const orbColors = [0x38bdf8, 0x34d399, 0xfbbf24];
    const orbs = orbColors.map((c) => {
      const m = new T.Mesh(
        new T.OctahedronGeometry(0.11, 0),
        new T.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: 1.0, flatShading: true })
      );
      juggleGrp.add(m);
      return m;
    });
    body.add(juggleGrp);

    // 2. Steaming silicon espresso mug
    const coffeeGrp = new T.Group();
    coffeeGrp.visible = false;
    coffeeGrp.position.set(0.84, -0.32, 0.25);
    const mugMat = new T.MeshStandardMaterial({
      color: 0xfbbf24,
      emissive: 0xd97706,
      emissiveIntensity: 0.55,
      flatShading: true,
    });
    const mugBody = new T.Mesh(new T.CylinderGeometry(0.14, 0.11, 0.24, 6), mugMat);
    const mugHandle = new T.Mesh(new T.TorusGeometry(0.08, 0.025, 5, 8), mugMat);
    mugHandle.position.set(0.13, 0, 0);
    const crema = new T.Mesh(
      new T.CylinderGeometry(0.12, 0.12, 0.03, 6),
      new T.MeshBasicMaterial({ color: 0xfef3c7 })
    );
    crema.position.set(0, 0.11, 0);
    coffeeGrp.add(mugBody, mugHandle, crema);

    const steamPuffs = [0, 1, 2].map(() => {
      const p = new T.Mesh(
        new T.TetrahedronGeometry(0.055, 0),
        new T.MeshBasicMaterial({ color: 0xfde68a, transparent: true, opacity: 0.75 })
      );
      coffeeGrp.add(p);
      return p;
    });
    body.add(coffeeGrp);

    // 3. Antenna sonar rings + visor scanner
    const radarGrp = new T.Group();
    radarGrp.visible = false;
    const ringMat1 = new T.MeshBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0.8, side: T.DoubleSide });
    const ringMat2 = new T.MeshBasicMaterial({ color: 0x34d399, transparent: true, opacity: 0.8, side: T.DoubleSide });
    const radarRing1 = new T.Mesh(new T.RingGeometry(0.16, 0.22, 16), ringMat1);
    radarRing1.position.set(0, 1.13, 0);
    const radarRing2 = new T.Mesh(new T.RingGeometry(0.16, 0.22, 16), ringMat2);
    radarRing2.position.set(0, 1.13, 0);
    const scanBar = new T.Mesh(
      new T.BoxGeometry(0.12, 0.26, 0.06),
      new T.MeshBasicMaterial({ color: 0x34d399, transparent: true, opacity: 0.7 })
    );
    scanBar.position.set(0, 0.37, 0.61);
    radarGrp.add(radarRing1, radarRing2, scanBar);
    body.add(radarGrp);

    // 4. Floating low-poly holo-keyboard
    const typingGrp = new T.Group();
    typingGrp.visible = false;
    typingGrp.position.set(0, -0.58, 0.62);
    typingGrp.rotation.x = 0.45;
    const kbSlab = new T.Mesh(
      new T.BoxGeometry(0.94, 0.05, 0.36),
      new T.MeshStandardMaterial({
        color: 0x0ea5e9,
        emissive: 0x38bdf8,
        emissiveIntensity: 0.6,
        transparent: true,
        opacity: 0.55,
        flatShading: true,
      })
    );
    typingGrp.add(kbSlab);
    const keyPips = [-0.3, -0.1, 0.1, 0.3].map((kx, idx) => {
      const kColor = idx % 2 === 0 ? 0x34d399 : 0xfbbf24;
      const k = new T.Mesh(
        new T.BoxGeometry(0.12, 0.045, 0.12),
        new T.MeshBasicMaterial({ color: kColor })
      );
      k.position.set(kx, 0.045, 0);
      typingGrp.add(k);
      return k;
    });
    body.add(typingGrp);

    // 5. Counter-rotating overhead cogwheels
    const gearsGrp = new T.Group();
    gearsGrp.visible = false;
    gearsGrp.position.set(0, 1.24, 0);
    const gear1 = this._buildCogMesh(0.26, 0.15, 0x38bdf8);
    gear1.position.set(-0.22, 0.04, 0);
    const gear2 = this._buildCogMesh(0.2, 0.11, 0xfbbf24);
    gear2.position.set(0.22, -0.02, 0.04);
    gearsGrp.add(gear1, gear2);
    body.add(gearsGrp);

    // 6. Open glowing dossier book
    const bookGrp = new T.Group();
    bookGrp.visible = false;
    bookGrp.position.set(0, -0.38, 0.64);
    bookGrp.rotation.x = 0.42;
    const pageMatL = new T.MeshStandardMaterial({ color: 0x38bdf8, emissive: 0x0284c7, emissiveIntensity: 0.6, flatShading: true });
    const pageMatR = new T.MeshStandardMaterial({ color: 0x34d399, emissive: 0x059669, emissiveIntensity: 0.55, flatShading: true });
    const pageL = new T.Mesh(new T.BoxGeometry(0.42, 0.04, 0.52), pageMatL);
    pageL.position.set(-0.21, 0, 0);
    pageL.rotation.z = -0.18;
    const pageR = new T.Mesh(new T.BoxGeometry(0.42, 0.04, 0.52), pageMatR);
    pageR.position.set(0.21, 0, 0);
    pageR.rotation.z = 0.18;
    const flipPage = new T.Mesh(
      new T.BoxGeometry(0.38, 0.025, 0.48),
      new T.MeshBasicMaterial({ color: 0xfbbf24 })
    );
    flipPage.geometry.translate(0.19, 0, 0);
    bookGrp.add(pageL, pageR, flipPage);
    body.add(bookGrp);

    this._props = {
      juggle: { group: juggleGrp, orbs },
      coffee: { group: coffeeGrp, steamPuffs },
      radar: { group: radarGrp, radarRing1, radarRing2, scanBar },
      typing: { group: typingGrp, keyPips },
      gears: { group: gearsGrp, gear1, gear2 },
      book: { group: bookGrp, flipPage },
    };
  },

  _buildSparkPool() {
    const T = THREE;
    const geo = new T.TetrahedronGeometry(0.08, 0);
    const palette = [0x38bdf8, 0x34d399, 0xfbbf24, 0xa855f7];
    for (let i = 0; i < 20; i++) {
      const mat = new T.MeshBasicMaterial({
        color: palette[i % palette.length],
        transparent: true,
        opacity: 0,
      });
      const mesh = new T.Mesh(geo, mat);
      mesh.visible = false;
      this._scene.add(mesh);
      this._sparks.push({ mesh, vx: 0, vy: 0, vz: 0, life: 0, maxLife: 0.65 });
    }
  },

  _emitSparks(count = 10) {
    if (this._useFallback2D) return;
    let spawned = 0;
    for (const s of this._sparks) {
      if (s.life > 0) continue;
      const ang = Math.random() * Math.PI * 2;
      const spd = 2.0 + Math.random() * 3.4;
      s.mesh.position.set(this.pos.x, this.pos.y + 0.1, 0.35);
      s.vx = Math.cos(ang) * spd;
      s.vy = Math.sin(ang) * spd + 1.2;
      s.vz = (Math.random() - 0.5) * 2.2;
      s.maxLife = 0.5 + Math.random() * 0.35;
      s.life = s.maxLife;
      s.mesh.visible = true;
      spawned += 1;
      if (spawned >= count) break;
    }
  },

  applyThemePalette() {
    if (this._useFallback2D || !this._rig) return;
    const p = this._getThemePalette();
    const { mats } = this._rig;
    mats.shellMat.color.setHex(p.shell);
    mats.shellMat.emissive.setHex(p.shellEmissive);
    mats.shellMat.emissiveIntensity = p.shellEmissiveInt;
    mats.torsoMat.color.setHex(p.torso);
    mats.visorMat.color.setHex(p.visor);
    mats.limbMat.color.setHex(p.limb);
    mats.eyeMat.emissive.setHex(p.eye);
    mats.coreMat.emissive.setHex(p.core);
    mats.glowRingMat.color.setHex(p.trim);
    mats.edgeMat.color.setHex(p.edgeColor);
  },

  _getFrustumHalfSize() {
    const w = Math.max(320, window.innerWidth);
    const h = Math.max(320, window.innerHeight);
    const aspect = w / h;
    if (this._camera) {
      const vFov = (this._camera.fov * Math.PI) / 180;
      const halfH = Math.tan(vFov / 2) * this._camera.position.z;
      return { halfW: halfH * aspect, halfH, w, h };
    }
    const halfH = 4.28;
    return { halfW: halfH * aspect, halfH, w, h };
  },

  screenToWorld(clientX, clientY) {
    const { halfW, halfH, w, h } = this._getFrustumHalfSize();
    const nx = (clientX / w) * 2 - 1;
    const ny = -((clientY / h) * 2 - 1);
    const camY = this._camera ? this._camera.position.y : 0.2;
    return { x: nx * halfW, y: ny * halfH + camY * 0.1 };
  },

  worldToScreen(wx, wy) {
    const { halfW, halfH, w, h } = this._getFrustumHalfSize();
    const camY = this._camera ? this._camera.position.y : 0.2;
    const nx = wx / halfW;
    const ny = (wy - camY * 0.1) / halfH;
    return {
      x: ((nx + 1) * 0.5) * w,
      y: ((1 - ny) * 0.5) * h,
    };
  },

  _getPanelObstacleRect() {
    const panel = document.getElementById("horacePanel");
    if (!panel || panel.style.display === "none") return null;
    const r = panel.getBoundingClientRect();
    if (!r.width || !r.height) return null;
    return r;
  },

  _pickRoamWaypoint(preferNearPanel = false) {
    const { halfW, halfH, w, h } = this._getFrustumHalfSize();
    const marginX = Math.max(1.0, halfW - 1.25);
    const marginY = Math.max(1.0, halfH - 1.45);
    const panelRect = this._getPanelObstacleRect();

    for (let attempt = 0; attempt < 18; attempt++) {
      let wx = (Math.random() * 2 - 1) * marginX;
      let wy = (Math.random() * 2 - 1) * marginY;
      if (preferNearPanel && panelRect) {
        const side = Math.random() < 0.5 ? -1 : 1;
        const targetSx = Math.max(100, Math.min(w - 100, (panelRect.left + panelRect.right) * 0.5 + side * (panelRect.width * 0.5 + 145)));
        const targetSy = Math.max(115, Math.min(h - 165, panelRect.top - 75));
        const wp = this.screenToWorld(targetSx, targetSy);
        wx = Math.max(-marginX, Math.min(marginX, wp.x));
        wy = Math.max(-marginY, Math.min(marginY, wp.y));
      }
      if (!panelRect) {
        this.target.x = wx;
        this.target.y = wy;
        return;
      }
      const sp = this.worldToScreen(wx, wy);
      const pad = 115;
      const overlaps =
        sp.x >= panelRect.left - pad &&
        sp.x <= panelRect.right + pad &&
        sp.y >= panelRect.top - pad &&
        sp.y <= panelRect.bottom + pad;
      if (!overlaps) {
        this.target.x = wx;
        this.target.y = wy;
        return;
      }
    }
    // Safe fallback above upper center
    this.target.x = (Math.random() - 0.5) * marginX * 0.8;
    this.target.y = marginY * 0.52;
  },

  summon() {
    this.init();
    this.applyThemePalette();
    this.active = true;
    this._summonAge = 0;

    if (this._stage) this._stage.classList.add("is-active");
    this._resize();

    // Start off bottom-left and swoop onto stage cleanly beside/above the dock
    const { halfW, halfH } = this._getFrustumHalfSize();
    this.pos.x = -Math.max(2.4, halfW * 0.55);
    this.pos.y = -halfH - 1.2;
    this.vel.x = 2.8;
    this.vel.y = 4.6;
    this.scaleSpring = { x: 0.72, y: 1.26, z: 0.85 };
    this._pickRoamWaypoint(true);
    this._emitSparks(12);

    this._lastTs = performance.now();
    if (!this._rafId) {
      this._rafId = requestAnimationFrame((ts) => this._loop(ts));
    }
  },

  dismiss() {
    this.active = false;
    this.dragging = false;
    this.hovered = false;
    this.setBusyAnim("");
    document.body.classList.remove("horace-3d-grabbing", "horace-3d-hover");
    if (this._stage) this._stage.classList.remove("is-active");
    if (this._emoteEl) this._emoteEl.classList.remove("is-visible");
    if (this._rafId) {
      cancelAnimationFrame(this._rafId);
      this._rafId = 0;
    }
    if (this._renderer && this._scene && this._camera) {
      this._renderer.clear();
    } else if (this._ctx2d && this._canvas) {
      this._ctx2d.clearRect(0, 0, this._canvas.width, this._canvas.height);
    }
  },

  setMood(mood) {
    this.mood = mood || "idle";
  },

  setBusyAnim(animId) {
    this.busyAnim = animId || "";
    if (!this._useFallback2D && this._props) {
      Object.keys(this._props).forEach((k) => {
        if (this._props[k]?.group) {
          this._props[k].group.visible = k === this.busyAnim;
        }
      });
    }
    if (animId) {
      this._emitSparks(8);
    }
  },

  notifyUserTyping() {
    this._typingAttentionTimer = 2.4;
    if (this.active && !this.dragging && this.mood !== "thinking") {
      this._pickRoamWaypoint(true);
    }
  },

  _showEmote(text) {
    if (!this._emoteEl || !text) return;
    this._emoteEl.textContent = text;
    this._emoteTimer = 1.25;
    this._emoteEl.classList.add("is-visible");
  },

  reactBoop() {
    this._boopTimer = 0.75;
    this.vel.y += 2.2;
    this.scaleSpring = { x: 1.22, y: 0.78, z: 1.12 };
    this._emitSparks(12);
    const emote = this.BOOP_EMOTES[Math.floor(Math.random() * this.BOOP_EMOTES.length)];
    this._showEmote(emote);
  },

  reactFlip() {
    this._flipTimer = 0.72;
    this.vel.y += 3.2;
    this.scaleSpring = { x: 1.14, y: 0.88, z: 1.14 };
    this._emitSparks(16);
    this._showEmote(Math.random() < 0.5 ? "360°" : "wheee");
  },

  wasRecentInteraction() {
    return Date.now() - this._lastInteractAt < 260;
  },

  _resize() {
    if (!this._canvas) return;
    const w = Math.max(320, window.innerWidth);
    const h = Math.max(320, window.innerHeight);
    if (this._renderer && this._camera) {
      this._renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      this._renderer.setSize(w, h, false);
      this._camera.aspect = w / h;
      this._camera.updateProjectionMatrix();
    } else if (this._ctx2d) {
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      this._canvas.width = Math.round(w * dpr);
      this._canvas.height = Math.round(h * dpr);
      this._ctx2d.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
  },

  _hitTest(clientX, clientY) {
    if (!this.active) return false;
    // Direct screen-space proximity check synced with Three.js projected rig center
    const sp = this.worldToScreen(this.pos.x, this.pos.y - 0.1);
    const dx = clientX - sp.x;
    const dy = clientY - sp.y;
    if (dx * dx + dy * dy <= 76 * 76) return true;

    if (!this._useFallback2D && this._raycaster && this._camera && this._rig) {
      const w = Math.max(1, window.innerWidth);
      const h = Math.max(1, window.innerHeight);
      const ndc = new THREE.Vector2((clientX / w) * 2 - 1, -((clientY / h) * 2 - 1));
      this._raycaster.setFromCamera(ndc, this._camera);
      const hits = this._raycaster.intersectObjects(this._rig.hitMeshes, false);
      if (hits.length > 0) return true;
    }
    return false;
  },

  _bindEvents() {
    window.addEventListener("resize", () => {
      if (this.active) this._resize();
    });

    window.addEventListener("pointermove", (e) => {
      if (!this.active) return;
      const wp = this.screenToWorld(e.clientX, e.clientY);
      this._ptrWorld.x = wp.x;
      this._ptrWorld.y = wp.y;
      this._ptrWorld.active = true;

      if (this.dragging) {
        const now = performance.now();
        const dt = Math.max(0.008, (now - this._lastPtr.t) / 1000);
        const newX = wp.x + this._downWorld.offX;
        const newY = wp.y + this._downWorld.offY;
        const { halfW, halfH } = this._getFrustumHalfSize();
        const clampedX = Math.max(-(halfW - 0.8), Math.min(halfW - 0.8, newX));
        const clampedY = Math.max(-(halfH - 0.9), Math.min(halfH - 0.9, newY));
        this._dragVel.x = this._dragVel.x * 0.45 + ((clampedX - this.pos.x) / dt) * 0.55;
        this._dragVel.y = this._dragVel.y * 0.45 + ((clampedY - this.pos.y) / dt) * 0.55;
        this.pos.x = clampedX;
        this.pos.y = clampedY;
        this.target.x = clampedX;
        this.target.y = clampedY;
        this._lastPtr = { x: e.clientX, y: e.clientY, t: now };
        this._lastInteractAt = Date.now();
        return;
      }

      if (e.target && e.target.closest && e.target.closest("#horacePanel")) {
        if (this.hovered) {
          this.hovered = false;
          document.body.classList.remove("horace-3d-hover");
        }
        return;
      }

      const over = this._hitTest(e.clientX, e.clientY);
      if (over !== this.hovered) {
        this.hovered = over;
        document.body.classList.toggle("horace-3d-hover", over);
      }
    });

    window.addEventListener("pointerdown", (e) => {
      if (!this.active) return;
      if (e.button !== undefined && e.button !== 0 && e.pointerType === "mouse") return;
      if (e.target && e.target.closest && e.target.closest("#horacePanel, #horaceToggleBtn")) return;
      if (!this._hitTest(e.clientX, e.clientY)) return;

      this._lastInteractAt = Date.now();
      this.dragging = true;
      this.hovered = true;
      document.body.classList.add("horace-3d-grabbing");
      const wp = this.screenToWorld(e.clientX, e.clientY);
      this._downPos = { x: e.clientX, y: e.clientY };
      this._downWorld = { offX: this.pos.x - wp.x, offY: this.pos.y - wp.y };
      this._dragVel = { x: 0, y: 0 };
      this._lastPtr = { x: e.clientX, y: e.clientY, t: performance.now() };
      this.scaleSpring = { x: 0.92, y: 1.12, z: 0.92 };
      if (e.cancelable) e.preventDefault();
    });

    const releaseDrag = (e) => {
      if (!this.dragging) return;
      this.dragging = false;
      this._lastInteractAt = Date.now();
      document.body.classList.remove("horace-3d-grabbing");

      const moved = Math.hypot(e.clientX - this._downPos.x, e.clientY - this._downPos.y);
      if (moved < 8) {
        this.reactBoop();
        if (typeof window.HoraceChat !== "undefined" && HoraceChat.boopAvatar) {
          HoraceChat.boopAvatar(true);
        }
      } else {
        // Impart capped fling velocity
        const cap = 14;
        this.vel.x = Math.max(-cap, Math.min(cap, this._dragVel.x * 0.45));
        this.vel.y = Math.max(-cap, Math.min(cap, this._dragVel.y * 0.45));
        this.scaleSpring = { x: 1.14, y: 0.88, z: 1.08 };
        if (Math.hypot(this.vel.x, this.vel.y) > 4.2) {
          this._emitSparks(8);
          this._showEmote(this.FLING_EMOTES[Math.floor(Math.random() * this.FLING_EMOTES.length)]);
        }
        this._waypointTimer = 1.4;
      }
    };

    window.addEventListener("pointerup", releaseDrag);
    window.addEventListener("pointercancel", releaseDrag);

    window.addEventListener("dblclick", (e) => {
      if (!this.active) return;
      if (e.target && e.target.closest && e.target.closest("#horacePanel")) return;
      if (this._hitTest(e.clientX, e.clientY)) {
        this._lastInteractAt = Date.now();
        this.reactFlip();
      }
    });
  },

  _stepPhysics(dt) {
    this._t += dt;
    this._summonAge += dt;
    if (this._boopTimer > 0) this._boopTimer = Math.max(0, this._boopTimer - dt);
    if (this._flipTimer > 0) this._flipTimer = Math.max(0, this._flipTimer - dt);
    if (this._typingAttentionTimer > 0) this._typingAttentionTimer = Math.max(0, this._typingAttentionTimer - dt);

    // Emote pill fade timer + position sync
    if (this._emoteTimer > 0) {
      this._emoteTimer = Math.max(0, this._emoteTimer - dt);
      if (this._emoteEl) {
        const sp = this.worldToScreen(this.pos.x, this.pos.y + 1.18);
        this._emoteEl.style.left = `${Math.round(sp.x)}px`;
        this._emoteEl.style.top = `${Math.round(sp.y)}px`;
        if (this._emoteTimer <= 0) this._emoteEl.classList.remove("is-visible");
      }
    }

    // Spring scale back toward 1,1,1
    const scRate = Math.min(1, dt * 11);
    this.scaleSpring.x += (1 - this.scaleSpring.x) * scRate;
    this.scaleSpring.y += (1 - this.scaleSpring.y) * scRate;
    this.scaleSpring.z += (1 - this.scaleSpring.z) * scRate;

    const { halfW, halfH } = this._getFrustumHalfSize();
    const minX = -(halfW - 0.9);
    const maxX = halfW - 0.9;
    const minY = -(halfH - 1.1);
    const maxY = halfH - 1.0;

    if (!this.dragging) {
      // Autonomous roaming waypoint progression
      this._waypointTimer -= dt;
      const distToTarget = Math.hypot(this.target.x - this.pos.x, this.target.y - this.pos.y);
      if (this._waypointTimer <= 0 || distToTarget < 0.25) {
        this._pickRoamWaypoint(this._typingAttentionTimer > 0 || this.mood === "thinking");
        this._waypointTimer = this.mood === "thinking" ? 2.4 : 4.2 + Math.random() * 2.8;
      }

      // If panel was dragged right onto Horace, nudge waypoint away cleanly
      const pr = this._getPanelObstacleRect();
      if (pr && this._summonAge > 0.7) {
        const sp = this.worldToScreen(this.pos.x, this.pos.y);
        if (sp.x >= pr.left - 54 && sp.x <= pr.right + 54 && sp.y >= pr.top - 54 && sp.y <= pr.bottom + 54) {
          this._pickRoamWaypoint(true);
        }
      }

      // Spring-steer toward target
      const ax = (this.target.x - this.pos.x) * 2.1;
      const ay = (this.target.y - this.pos.y) * 2.1;
      const damping = Math.exp(-2.8 * dt);
      this.vel.x = (this.vel.x + ax * dt) * damping;
      this.vel.y = (this.vel.y + ay * dt) * damping;

      // Gentle speed cap unless recently flung
      const speed = Math.hypot(this.vel.x, this.vel.y);
      if (speed > 14) {
        this.vel.x = (this.vel.x / speed) * 14;
        this.vel.y = (this.vel.y / speed) * 14;
      }

      this.pos.x += this.vel.x * dt;
      this.pos.y += this.vel.y * dt;

      // Viewport edge bounce with squash
      if (this.pos.x < minX) {
        this.pos.x = minX;
        this.vel.x = Math.abs(this.vel.x) * 0.65;
        this.scaleSpring = { x: 0.84, y: 1.18, z: 1.05 };
      } else if (this.pos.x > maxX) {
        this.pos.x = maxX;
        this.vel.x = -Math.abs(this.vel.x) * 0.65;
        this.scaleSpring = { x: 0.84, y: 1.18, z: 1.05 };
      }
      if (this.pos.y < minY) {
        this.pos.y = minY;
        this.vel.y = Math.abs(this.vel.y) * 0.65;
        this.scaleSpring = { x: 1.18, y: 0.82, z: 1.08 };
      } else if (this.pos.y > maxY) {
        this.pos.y = maxY;
        this.vel.y = -Math.abs(this.vel.y) * 0.65;
        this.scaleSpring = { x: 1.18, y: 0.82, z: 1.08 };
      }
    }

    // Update blink timer
    this._blinkTimer -= dt;
    if (this._blinkTimer <= -0.14) {
      this._blinkTimer = 2.8 + Math.random() * 2.6;
    }

    // Update sparks
    for (const s of this._sparks) {
      if (s.life <= 0) continue;
      s.life -= dt;
      if (s.life <= 0) {
        s.mesh.visible = false;
        s.mesh.material.opacity = 0;
        continue;
      }
      s.vy -= 5.2 * dt;
      s.mesh.position.x += s.vx * dt;
      s.mesh.position.y += s.vy * dt;
      s.mesh.position.z += s.vz * dt;
      s.mesh.rotation.x += dt * 7;
      s.mesh.rotation.y += dt * 9;
      const u = s.life / s.maxLife;
      s.mesh.material.opacity = u;
      s.mesh.scale.setScalar(u);
    }
  },

  _animateRig(dt) {
    if (this._useFallback2D || !this._rig) return;
    const r = this._rig;
    const t = this._t;
    const bob = Math.sin(t * 2.5) * 0.08;

    r.root.position.set(this.pos.x, this.pos.y + bob, 0);
    r.root.scale.set(this.scaleSpring.x, this.scaleSpring.y, this.scaleSpring.z);

    // Velocity banking + cursor look
    let aimYaw = Math.max(-0.48, Math.min(0.48, this.vel.x * 0.14));
    let aimPitch = Math.max(-0.28, Math.min(0.28, -this.vel.y * 0.07));
    if (this._ptrWorld.active && !this.dragging) {
      const pdx = this._ptrWorld.x - this.pos.x;
      const pdy = this._ptrWorld.y - this.pos.y;
      aimYaw += Math.max(-0.32, Math.min(0.32, pdx * 0.08));
      aimPitch += Math.max(-0.22, Math.min(0.22, -pdy * 0.06));
    }
    const targetRoll = this.dragging
      ? Math.max(-0.55, Math.min(0.55, -this._dragVel.x * 0.035))
      : Math.max(-0.24, Math.min(0.24, -this.vel.x * 0.065));

    const rRate = Math.min(1, dt * 8);
    this.rotOffset.y += (aimYaw - this.rotOffset.y) * rRate;
    this.rotOffset.x += (aimPitch - this.rotOffset.x) * rRate;
    this.rotOffset.z += (targetRoll - this.rotOffset.z) * rRate;

    let extraPitch = 0;
    let extraYaw = 0;
    if (this._flipTimer > 0) {
      const p = 1 - this._flipTimer / 0.72;
      extraPitch = -p * Math.PI * 2;
    }
    if (this._boopTimer > 0) {
      const p = 1 - this._boopTimer / 0.75;
      extraYaw = Math.sin(p * Math.PI * 3) * 0.35;
    }

    r.body.rotation.set(this.rotOffset.x + extraPitch, this.rotOffset.y + extraYaw, this.rotOffset.z);

    // Head subtle counter-nod & eye expression
    r.head.rotation.y = this.rotOffset.y * 0.35;
    r.head.rotation.x = this.rotOffset.x * 0.45;
    r.core.rotation.y = t * (this.mood === "thinking" ? 4.2 : 1.4);
    r.antTip.position.y = 0.77 + Math.sin(t * 4) * 0.03;
    r.antTip.rotation.y = t * 2.2;
    r.hoverHalo.scale.setScalar(0.95 + Math.sin(t * 4) * 0.08);
    r.hoverHalo.rotation.z = t * 0.8;

    // Eye blinking / mood scale
    let eyeScaleY = 1;
    let eyeX = 0;
    let eyeY = 0;
    if (this._blinkTimer < 0) {
      eyeScaleY = 0.14;
    } else if (this.mood === "happy" || this._boopTimer > 0) {
      eyeScaleY = 0.42;
      eyeY = 0.018;
    } else if (this.mood === "offline") {
      eyeScaleY = 0.3;
      eyeY = -0.02;
    } else if (this.hovered || this.dragging) {
      eyeScaleY = 1.18;
    }

    if (this._ptrWorld.active) {
      eyeX = Math.max(-0.06, Math.min(0.06, (this._ptrWorld.x - this.pos.x) * 0.025));
      eyeY += Math.max(-0.04, Math.min(0.04, (this._ptrWorld.y - this.pos.y) * 0.02));
    }
    r.eyesGroup.position.x = eyeX;
    r.eyesGroup.position.y = 0.01 + eyeY;
    r.eyeL.scale.y = eyeScaleY;
    r.eyeR.scale.y = eyeScaleY;

    // Default floating limb cadence
    let lPos = [-0.66, -0.45 + Math.sin(t * 3.1) * 0.06, 0.14];
    let rPos = [0.66, -0.45 + Math.sin(t * 3.1 + 1.2) * 0.06, 0.14];

    if (this.dragging) {
      lPos = [-0.74, -0.25 + Math.sin(t * 18) * 0.16, 0.22];
      rPos = [0.74, -0.25 + Math.cos(t * 18) * 0.16, 0.22];
      r.footL.position.y = -0.96 + Math.sin(t * 16) * 0.09;
      r.footR.position.y = -0.96 + Math.cos(t * 16) * 0.09;
    } else {
      r.footL.position.y = -0.96 + Math.sin(t * 3.4) * 0.03;
      r.footR.position.y = -0.96 + Math.sin(t * 3.4 + 0.8) * 0.03;
    }

    // Summon wave in first 1.2s
    if (this._summonAge < 1.2 && !this.busyAnim) {
      rPos = [0.74, 0.02 + Math.sin(t * 14) * 0.14, 0.28];
    }

    // Animate active 3D busy props
    if (this.busyAnim === "juggle" && this._props.juggle) {
      lPos = [-0.68, -0.28 + Math.sin(t * 6) * 0.14, 0.25];
      rPos = [0.68, -0.28 + Math.sin(t * 6 + Math.PI) * 0.14, 0.25];
      this._props.juggle.orbs.forEach((orb, idx) => {
        const ph = t * 3.4 + (idx * Math.PI * 2) / 3;
        orb.position.set(Math.sin(ph) * 0.72, 0.92 + Math.sin(ph * 2) * 0.26, Math.cos(ph) * 0.22);
        orb.rotation.y = t * 4;
      });
    } else if (this.busyAnim === "coffee" && this._props.coffee) {
      rPos = [0.72, -0.34, 0.26];
      r.body.rotation.z += Math.sin(t * 2.2) * 0.06;
      this._props.coffee.steamPuffs.forEach((p, idx) => {
        const cycle = ((t * 0.9 + idx * 0.33) % 1);
        p.position.set(Math.sin(cycle * 6 + idx) * 0.05, 0.18 + cycle * 0.44, 0);
        p.material.opacity = (1 - cycle) * 0.85;
        p.scale.setScalar(0.7 + cycle * 0.7);
      });
    } else if (this.busyAnim === "radar" && this._props.radar) {
      const rp = this._props.radar;
      const c1 = (t * 0.9) % 1;
      const c2 = (t * 0.9 + 0.5) % 1;
      rp.radarRing1.scale.setScalar(0.6 + c1 * 2.6);
      rp.radarRing1.material.opacity = (1 - c1) * 0.85;
      rp.radarRing2.scale.setScalar(0.6 + c2 * 2.6);
      rp.radarRing2.material.opacity = (1 - c2) * 0.85;
      rp.scanBar.position.x = Math.sin(t * 4.2) * 0.28;
    } else if (this.busyAnim === "typing" && this._props.typing) {
      lPos = [-0.28, -0.44 + Math.abs(Math.sin(t * 16)) * 0.08, 0.58];
      rPos = [0.28, -0.44 + Math.abs(Math.cos(t * 16)) * 0.08, 0.58];
      this._props.typing.keyPips.forEach((k, idx) => {
        k.scale.y = 0.6 + Math.abs(Math.sin(t * 10 + idx * 1.4)) * 0.9;
      });
    } else if (this.busyAnim === "gears" && this._props.gears) {
      this._props.gears.gear1.rotation.z = t * 2.6;
      this._props.gears.gear2.rotation.z = -t * 3.1;
      lPos = [-0.62, 0.05 + Math.sin(t * 4) * 0.08, 0.25];
    } else if (this.busyAnim === "book" && this._props.book) {
      lPos = [-0.36, -0.42, 0.52];
      rPos = [0.36, -0.42, 0.52];
      const flip = ((t * 1.1) % 1);
      this._props.book.flipPage.rotation.z = Math.PI * (0.1 + flip * 0.8);
      r.eyesGroup.position.x = Math.sin(t * 5) * 0.045;
    }

    r.handL.position.set(lPos[0], lPos[1], lPos[2]);
    r.handR.position.set(rPos[0], rPos[1], rPos[2]);
  },

  _drawFallback2D() {
    const ctx = this._ctx2d;
    if (!ctx) return;
    const w = window.innerWidth;
    const h = window.innerHeight;
    ctx.clearRect(0, 0, w, h);

    const sp = this.worldToScreen(this.pos.x, this.pos.y);
    const scale = 42;
    ctx.save();
    ctx.translate(sp.x, sp.y + Math.sin(this._t * 2.5) * 4);
    ctx.rotate(this.rotOffset.z);
    ctx.scale(this.scaleSpring.x, this.scaleSpring.y);

    // Low-poly hexagon torso
    ctx.fillStyle = "#172033";
    ctx.strokeStyle = "#38bdf8";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(-18, 8);
    ctx.lineTo(18, 8);
    ctx.lineTo(12, 34);
    ctx.lineTo(-12, 34);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // Faceted low-poly head
    ctx.fillStyle = "#1e293b";
    ctx.beginPath();
    ctx.moveTo(-24, -22);
    ctx.lineTo(0, -32);
    ctx.lineTo(24, -22);
    ctx.lineTo(26, 2);
    ctx.lineTo(0, 10);
    ctx.lineTo(-26, 2);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // Visor & glowing eyes
    ctx.fillStyle = "#050914";
    ctx.fillRect(-17, -17, 34, 15);
    ctx.fillStyle = "#38bdf8";
    const eyeH = this._blinkTimer < 0 ? 2 : 6;
    ctx.fillRect(-10, -12, 6, eyeH);
    ctx.fillRect(4, -12, 6, eyeH);

    // Hands
    ctx.beginPath();
    ctx.arc(-32, 16 + Math.sin(this._t * 3) * 3, 6, 0, Math.PI * 2);
    ctx.arc(32, 16 + Math.cos(this._t * 3) * 3, 6, 0, Math.PI * 2);
    ctx.fill();

    // Hover thruster glow
    ctx.strokeStyle = "rgba(56, 189, 248, 0.6)";
    ctx.beginPath();
    ctx.ellipse(0, 44, scale * 0.42, 6, 0, 0, Math.PI * 2);
    ctx.stroke();

    ctx.restore();
  },

  _loop(ts) {
    if (!this.active) return;
    const dt = Math.min(0.05, Math.max(0.001, (ts - this._lastTs) / 1000));
    this._lastTs = ts;

    this._stepPhysics(dt);
    if (this._useFallback2D) {
      this._drawFallback2D();
    } else if (this._renderer && this._scene && this._camera) {
      this._animateRig(dt);
      this._renderer.render(this._scene, this._camera);
    }

    this._rafId = requestAnimationFrame((nextTs) => this._loop(nextTs));
  },
};

window.Horace3D = Horace3D;
