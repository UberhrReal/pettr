/**
 * Horace 3D: Luminous White Semi-Corporeal 3D Spirit Fox Engine
 *
 * Renders an opaque-core, porcelain-white glowing spirit fox using Three.js (r128)
 * with continuous sculpted lofted geometry (seamless body-to-neck curve, sculpted
 * snout/cheek head mesh, seamless curved ears, and a live-deforming brush wisp tail)
 * paired with a studio-shaded + Fresnel-luminescent ShaderMaterial so internal geometry
 * seams never show through while emitting an ethereal semi-corporeal aura & mist trail.
 * Respects App performance profiles (Auto / High Fidelity / Eco Mode) for DPR & FPS.
 */

const Horace3D = {
  active: false,
  mood: "idle",
  busyAnim: "",
  _inited: false,
  _useFallback2D: false,
  _rafId: 0,
  _lastTs: 0,
  _lastDrawTs: 0,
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
  _trailWisps: [],
  _shaderMats: [],
  _glowTexture: null,
  _ctx2d: null,

  // Smooth physics, float-prancing gait & roaming state (z = 0 plane)
  pos: { x: -2.2, y: 0.7, z: 0 },
  vel: { x: 0, y: 0 },
  target: { x: -2.2, y: 0.7 },
  scaleSpring: { x: 1, y: 1, z: 1 },
  rotOffset: { x: 0, y: 0.55, z: 0 },
  _facingYaw: 0.65,
  _currentPitch: 0,
  _currentRoll: 0,
  _prancePhase: 0,
  _trailAccum: 0,
  _fallbackTrail2D: [],

  // Custom idle cycling
  _idleAnim: "sit",
  _idleTimer: 0,
  _idlePaused: false,

  // Interaction state
  hovered: false,
  dragging: false,
  _activePointerId: null,
  _lastTapAt: 0,
  _downPos: { x: 0, y: 0 },
  _downWorld: { offX: 0, offY: 0 },
  _dragVel: { x: 0, y: 0 },
  _lastPtr: { x: 0, y: 0, t: 0 },
  _ptrWorld: { x: 0, y: 0, active: false },
  _lastInteractAt: 0,
  _summonAge: 0,
  _boopTimer: 0,
  _flipTimer: 0,
  _petTimer: 0,
  _petEmoteCooldown: 0,
  _typingAttentionTimer: 0,
  _waypointTimer: 1.5,
  _blinkTimer: 2.8,
  _emoteTimer: 0,

  BOOP_EMOTES: ["yip", "heh", "boop?", "sup", "chill", "mrrp"],
  PET_EMOTES: ["nice", "vibes", "cosy", "heh", "soft"],
  FLING_EMOTES: ["wheee", "nyoom", "woah", "zoom"],
  IDLE_MODES: ["sit", "curious", "stretch", "chase_tail"],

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
          furCore: 0xffffff,
          furShadow: 0xcbd5e1,
          furRim: 0xbae6fd,
          rimStrength: 0.72,
          bellyCore: 0xf8fafc,
          bellyShadow: 0xdbeafe,
          bellyRim: 0xe0f2fe,
          earInnerCore: 0xdbeafe,
          earInnerShadow: 0x94a3b8,
          earInnerRim: 0xe0f2fe,
          nose: 0x1e293b,
          iris: 0x0f172a,
          glint: 0xffffff,
          auraTint: 0xbae6fd,
          mistTint: 0xf1f5f9,
          trailA: 0xe0f2fe,
          trailB: 0xc7d2fe,
          blendAdditive: false,
        }
      : {
          furCore: 0xffffff,
          furShadow: 0xcbe4ff,
          furRim: 0x7dd3fc,
          rimStrength: 1.05,
          bellyCore: 0xffffff,
          bellyShadow: 0xe0f2fe,
          bellyRim: 0xffffff,
          earInnerCore: 0xe0f2fe,
          earInnerShadow: 0x93c5fd,
          earInnerRim: 0xffffff,
          nose: 0x090d1a,
          iris: 0x090d1a,
          glint: 0xffffff,
          auraTint: 0xbae6fd,
          mistTint: 0xe0f2fe,
          trailA: 0xffffff,
          trailB: 0x7dd3fc,
          blendAdditive: true,
        };
  },

  /**
   * Opaque-core porcelain-white glowing shader: depthWrite=true and transparent=false
   * guarantees internal mesh intersections are 100% invisible (zero janky X-ray seams)
   * while producing soft volumetric pearl shading and a radiant white-ice edge glow.
   */
  _makeSpiritFoxMaterial(coreHex, shadowHex, rimHex, rimStrength = 0.95) {
    const T = THREE;
    const mat = new T.ShaderMaterial({
      uniforms: {
        uCoreColor: { value: new T.Color(coreHex) },
        uShadowColor: { value: new T.Color(shadowHex) },
        uRimColor: { value: new T.Color(rimHex) },
        uRimStrength: { value: rimStrength },
        uTime: { value: 0 },
      },
      vertexShader: [
        "varying vec3 vNormalView;",
        "varying vec3 vViewPos;",
        "void main() {",
        "  vec4 mvPos = modelViewMatrix * vec4(position, 1.0);",
        "  vViewPos = -mvPos.xyz;",
        "  vNormalView = normalize(normalMatrix * normal);",
        "  gl_Position = projectionMatrix * mvPos;",
        "}",
      ].join("\n"),
      fragmentShader: [
        "uniform vec3 uCoreColor;",
        "uniform vec3 uShadowColor;",
        "uniform vec3 uRimColor;",
        "uniform float uRimStrength;",
        "uniform float uTime;",
        "varying vec3 vNormalView;",
        "varying vec3 vViewPos;",
        "void main() {",
        "  vec3 N = normalize(vNormalView);",
        "  vec3 V = normalize(vViewPos);",
        "  vec3 L = normalize(vec3(0.45, 0.78, 0.65));",
        "  float diff = clamp(dot(N, L) * 0.5 + 0.52, 0.0, 1.0);",
        "  diff = smoothstep(0.08, 0.95, diff);",
        "  float ndotv = clamp(abs(dot(N, V)), 0.0, 1.0);",
        "  float fresnel = pow(1.0 - ndotv, 1.85);",
        "  float breath = 0.96 + 0.04 * sin(uTime * 2.2 + N.y * 2.5);",
        "  vec3 bodyCol = mix(uShadowColor, uCoreColor, diff);",
        "  vec3 col = bodyCol * breath + uRimColor * fresnel * uRimStrength;",
        "  gl_FragColor = vec4(col, 1.0);",
        "}",
      ].join("\n"),
      transparent: false,
      depthWrite: true,
      depthTest: true,
    });
    this._shaderMats.push(mat);
    return mat;
  },

  _makePropGlowMaterial(coreHex, rimHex, opacity = 0.88) {
    const T = THREE;
    const mat = new T.ShaderMaterial({
      uniforms: {
        uCoreColor: { value: new T.Color(coreHex) },
        uShadowColor: { value: new T.Color(coreHex) },
        uRimColor: { value: new T.Color(rimHex) },
        uRimStrength: { value: 0.9 },
        uTime: { value: 0 },
      },
      vertexShader: [
        "varying vec3 vNormalView;",
        "varying vec3 vViewPos;",
        "void main() {",
        "  vec4 mvPos = modelViewMatrix * vec4(position, 1.0);",
        "  vViewPos = -mvPos.xyz;",
        "  vNormalView = normalize(normalMatrix * normal);",
        "  gl_Position = projectionMatrix * mvPos;",
        "}",
      ].join("\n"),
      fragmentShader: [
        "uniform vec3 uCoreColor;",
        "uniform vec3 uRimColor;",
        "uniform float uRimStrength;",
        "varying vec3 vNormalView;",
        "varying vec3 vViewPos;",
        "void main() {",
        "  vec3 N = normalize(vNormalView);",
        "  vec3 V = normalize(vViewPos);",
        "  float ndotv = clamp(abs(dot(N, V)), 0.0, 1.0);",
        "  float fresnel = pow(1.0 - ndotv, 1.55);",
        "  vec3 col = mix(uCoreColor, uRimColor, clamp(fresnel * 1.1, 0.0, 1.0));",
        `  gl_FragColor = vec4(col, ${opacity.toFixed(2)});`,
        "}",
      ].join("\n"),
      transparent: opacity < 0.99,
      depthWrite: opacity >= 0.99,
    });
    this._shaderMats.push(mat);
    return mat;
  },

  _createGlowTexture() {
    if (this._glowTexture) return this._glowTexture;
    const c = document.createElement("canvas");
    c.width = 128;
    c.height = 128;
    const g = c.getContext("2d");
    const grad = g.createRadialGradient(64, 64, 1, 64, 64, 62);
    grad.addColorStop(0.0, "rgba(255, 255, 255, 0.96)");
    grad.addColorStop(0.28, "rgba(224, 242, 254, 0.62)");
    grad.addColorStop(0.62, "rgba(186, 230, 253, 0.22)");
    grad.addColorStop(1.0, "rgba(224, 242, 254, 0.0)");
    g.fillStyle = grad;
    g.fillRect(0, 0, 128, 128);
    const tex = new THREE.CanvasTexture(c);
    tex.needsUpdate = true;
    this._glowTexture = tex;
    return tex;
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
      const dpr = (typeof App !== "undefined" && App.getEffectiveDpr)
        ? App.getEffectiveDpr("webgl")
        : Math.min(window.devicePixelRatio || 1, 1.5);
      renderer.setPixelRatio(dpr);
      renderer.setClearColor(0x000000, 0);

      const scene = new THREE.Scene();
      const aspect = Math.max(0.5, window.innerWidth / Math.max(1, window.innerHeight));
      const camera = new THREE.PerspectiveCamera(38, aspect, 0.1, 100);
      camera.position.set(0, 0.2, 12.5);
      camera.lookAt(0, 0, 0);

      this._renderer = renderer;
      this._scene = scene;
      this._camera = camera;
      this._raycaster = new THREE.Raycaster();

      this._buildFoxRig();
      this._buildBusyProps();
      this._buildTrailPool();
      this._buildSparkPool();
      this.applyThemePalette();
    } catch (err) {
      console.warn("Horace3D WebGL init fell back to 2D spirit fox canvas:", err);
      this._initFallback2D();
    }
  },

  _initFallback2D() {
    this._useFallback2D = true;
    this._ctx2d = this._canvas ? this._canvas.getContext("2d") : null;
  },

  /**
   * Builds a continuous parametric lofted mesh from spine profile rings so
   * back, haunches, waist, puffed chest, and curved neck blend organically with zero seams.
   */
  _createSculptedTorsoGeometry() {
    const T = THREE;
    const rings = [
      // { z, yCenter, rx, ry }
      { z: -0.58, y: 0.04, rx: 0.03, ry: 0.03 },
      { z: -0.52, y: 0.03, rx: 0.16, ry: 0.15 },
      { z: -0.40, y: 0.02, rx: 0.27, ry: 0.25 },
      { z: -0.22, y: -0.01, rx: 0.30, ry: 0.27 },
      { z: -0.02, y: -0.02, rx: 0.29, ry: 0.26 },
      { z: 0.18, y: 0.02, rx: 0.32, ry: 0.30 },
      { z: 0.34, y: 0.10, rx: 0.31, ry: 0.30 },
      { z: 0.45, y: 0.22, rx: 0.25, ry: 0.26 },
      { z: 0.52, y: 0.33, rx: 0.20, ry: 0.21 },
      { z: 0.56, y: 0.40, rx: 0.11, ry: 0.11 },
    ];
    const radialSegs = 26;
    const positions = [];
    const indices = [];

    for (let r = 0; r < rings.length; r++) {
      const ring = rings[r];
      for (let s = 0; s <= radialSegs; s++) {
        const theta = (s / radialSegs) * Math.PI * 2;
        const cosT = Math.cos(theta);
        const sinT = Math.sin(theta);
        // Subtle fuller chest roundness ventrally, sleek dorsal back
        const vyScale = sinT < 0 ? 1.06 : 0.94;
        positions.push(
          cosT * ring.rx,
          ring.y + sinT * ring.ry * vyScale,
          ring.z
        );
      }
    }

    const rowLen = radialSegs + 1;
    for (let r = 0; r < rings.length - 1; r++) {
      for (let s = 0; s < radialSegs; s++) {
        const a = r * rowLen + s;
        const b = a + rowLen;
        const c = a + 1;
        const d = b + 1;
        indices.push(a, c, b);
        indices.push(c, d, b);
      }
    }

    const geo = new T.BufferGeometry();
    geo.setAttribute("position", new T.Float32BufferAttribute(positions, 3));
    geo.setIndex(indices);
    geo.computeVertexNormals();
    return geo;
  },

  /**
   * Builds a single continuous sculpted fox head (cranium + cheek tufts + tapered muzzle)
   * by smoothly displacing high-resolution sphere vertices before recomputing normals.
   */
  _createSculptedHeadGeometry() {
    const T = THREE;
    const geo = new T.SphereGeometry(0.36, 36, 26);
    const pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      let x = pos.getX(i);
      let y = pos.getY(i);
      let z = pos.getZ(i);

      // Base cranium proportions
      x *= 1.04;
      y *= 0.88;
      z *= 0.96;

      // Soft fox cheek tuft flare on lower sides
      const sideFactor = Math.max(0, Math.abs(x) - 0.10) / 0.26;
      const lowerMask = Math.max(0, 1.0 - Math.abs(y + 0.06) / 0.24);
      const backMask = z < 0.14 ? 1.0 : Math.max(0, 1.0 - (z - 0.14) / 0.22);
      x += Math.sign(x) * sideFactor * lowerMask * backMask * 0.095;

      // Smooth forward fox muzzle projection with zero cylinder joint
      if (z > 0.06) {
        const t = Math.min(1.0, (z - 0.06) / 0.30);
        const smoothT = t * t * (3.0 - 2.0 * t);
        z += smoothT * 0.30;
        const taper = 1.0 - smoothT * 0.56;
        x *= taper;
        y = y * (1.0 - smoothT * 0.42) - smoothT * 0.065;
      }

      pos.setXYZ(i, x, y, z);
    }
    pos.needsUpdate = true;
    geo.computeVertexNormals();
    return geo;
  },

  /**
   * Sculpted leaf-shaped fox ear with subtle front hollow & seamless tapered tip.
   */
  _createSculptedEarGeometry(scaleX = 1.0, scaleY = 1.0, scaleZ = 1.0) {
    const T = THREE;
    const geo = new T.SphereGeometry(0.14, 22, 18);
    const pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      let x = pos.getX(i);
      let y = pos.getY(i);
      let z = pos.getZ(i);

      // Remap sphere [-0.14..+0.14] into vertical ear height [0..0.42]
      const hNorm = (y + 0.14) / 0.28; // 0 base -> 1 tip
      const taper = Math.pow(Math.max(0.06, 1.0 - hNorm * 0.92), 0.72);
      const earY = hNorm * 0.42;
      const earX = x * taper * 1.15 * scaleX;
      // Gentle forward concave cup
      const cup = z > 0 ? Math.max(0, 1.0 - Math.abs(x) / 0.12) * Math.sin(hNorm * Math.PI) * 0.032 : 0;
      const earZ = (z * 0.58 * taper - cup) * scaleZ;

      pos.setXYZ(i, earX, earY * scaleY, earZ);
    }
    pos.needsUpdate = true;
    geo.computeVertexNormals();
    return geo;
  },

  /**
   * Continuous live-deforming brush spirit tail loft (26 spline rings × 14 radial verts).
   * Deformed smoothly along S-waves each frame so no segmented spheres ever appear.
   */
  _createSculptedTailMesh(mat) {
    const T = THREE;
    const ringCount = 26;
    const radialSegs = 14;
    const positions = new Float32Array(ringCount * (radialSegs + 1) * 3);
    const indices = [];

    const rowLen = radialSegs + 1;
    for (let r = 0; r < ringCount - 1; r++) {
      for (let s = 0; s < radialSegs; s++) {
        const a = r * rowLen + s;
        const b = a + rowLen;
        const c = a + 1;
        const d = b + 1;
        indices.push(a, c, b);
        indices.push(c, d, b);
      }
    }

    const geo = new T.BufferGeometry();
    geo.setAttribute("position", new T.BufferAttribute(positions, 3));
    geo.setIndex(indices);

    const mesh = new T.Mesh(geo, mat);
    this._tailMeta = { ringCount, radialSegs, geo };
    this._updateTailGeometry(0, 0, 0, "free");
    return mesh;
  },

  _updateTailGeometry(t, speed, wagPhase, idleMode) {
    const meta = this._tailMeta;
    if (!meta || !meta.geo) return;
    const { ringCount, radialSegs, geo } = meta;
    const pos = geo.attributes.position;
    const totalLen = 1.18;
    const rowLen = radialSegs + 1;

    let lastCenterX = 0;
    let lastCenterY = 0;
    let lastCenterZ = -totalLen;

    for (let r = 0; r < ringCount; r++) {
      const u = r / (ringCount - 1); // 0 root -> 1 wisp tip
      // Plush brush fox-tail silhouette: swells smoothly in mid-tail, tapers to fine wisp tip
      const radProfile = Math.sin(Math.pow(u, 0.72) * Math.PI) * 0.255 + (1 - u) * 0.085;
      const rad = r === ringCount - 1 ? 0.008 : Math.max(0.015, radProfile);

      const waveAmp = 0.06 + u * u * (idleMode === "chase_tail" ? 0.42 : 0.24 + Math.min(0.14, speed * 0.03));
      const sitCurl = idleMode === "sit" ? u * u * 0.48 : 0;
      const chaseCurve = idleMode === "chase_tail" ? u * 0.56 : 0;
      const cx = Math.sin(wagPhase - u * 3.1) * waveAmp + sitCurl + chaseCurve;
      const loftY = idleMode === "sit"
        ? Math.sin(u * Math.PI * 0.85) * 0.14 - u * 0.10
        : Math.sin(u * Math.PI * 0.9) * 0.26 + Math.cos(t * 2.2 - u * 2.8) * (0.04 * u);
      const cz = -u * totalLen;

      if (r === ringCount - 1) {
        lastCenterX = cx;
        lastCenterY = loftY;
        lastCenterZ = cz;
      }

      for (let s = 0; s <= radialSegs; s++) {
        const th = (s / radialSegs) * Math.PI * 2;
        const px = cx + Math.cos(th) * rad * 0.88;
        const py = loftY + Math.sin(th) * rad * 0.96;
        pos.setXYZ(r * rowLen + s, px, py, cz);
      }
    }

    pos.needsUpdate = true;
    geo.computeVertexNormals();
    if (this._rig?.tailTipMarker) {
      this._rig.tailTipMarker.position.set(lastCenterX, lastCenterY, lastCenterZ);
    }
  },

  _buildFoxRig() {
    const T = THREE;
    const p = this._getThemePalette();
    const glowTex = this._createGlowTexture();
    const root = new T.Group();
    const body = new T.Group();
    root.add(body);

    const furMat = this._makeSpiritFoxMaterial(p.furCore, p.furShadow, p.furRim, p.rimStrength);
    const bellyMat = this._makeSpiritFoxMaterial(p.bellyCore, p.bellyShadow, p.bellyRim, p.rimStrength * 0.9);
    const earInnerMat = this._makeSpiritFoxMaterial(p.earInnerCore, p.earInnerShadow, p.earInnerRim, p.rimStrength * 0.8);

    const noseMat = new T.MeshBasicMaterial({ color: p.nose });
    const irisMat = new T.MeshBasicMaterial({ color: p.iris });
    const glintMat = new T.MeshBasicMaterial({ color: p.glint });

    // Soft outer luminous halo framing the white spirit fox
    const auraSprite = new T.Sprite(
      new T.SpriteMaterial({
        map: glowTex,
        color: p.auraTint,
        transparent: true,
        opacity: p.blendAdditive ? 0.56 : 0.34,
        blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
        depthWrite: false,
      })
    );
    auraSprite.scale.set(3.4, 2.8, 1);
    auraSprite.position.set(0, 0.08, -0.55);
    root.add(auraSprite);

    // 1. Unified sculpted torso + neck
    const torsoGroup = new T.Group();
    body.add(torsoGroup);

    const torsoMesh = new T.Mesh(this._createSculptedTorsoGeometry(), furMat);
    torsoGroup.add(torsoMesh);

    // Soft semi-corporeal spirit mist under-skirt (gently dissolves lower silhouette into ethereal mist)
    const lowerMist = new T.Sprite(
      new T.SpriteMaterial({
        map: glowTex,
        color: p.mistTint,
        transparent: true,
        opacity: p.blendAdditive ? 0.42 : 0.28,
        blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
        depthWrite: false,
      })
    );
    lowerMist.scale.set(1.55, 0.95, 1);
    lowerMist.position.set(0, -0.22, 0.04);
    torsoGroup.add(lowerMist);

    // 2. Unified Sculpted Head + Muzzle + Ears + Soulful Eyes
    const head = new T.Group();
    head.position.set(0, 0.42, 0.54);
    body.add(head);

    const cranium = new T.Mesh(this._createSculptedHeadGeometry(), furMat);
    head.add(cranium);

    const nose = new T.Mesh(new T.SphereGeometry(0.044, 16, 12), noseMat);
    nose.position.set(0, -0.068, 0.625);
    nose.scale.set(1.12, 0.82, 0.92);
    head.add(nose);

    const makeEar = (sideSign) => {
      const earPivot = new T.Group();
      earPivot.position.set(sideSign * 0.165, 0.16, -0.02);
      earPivot.rotation.z = -sideSign * 0.28;
      earPivot.rotation.x = 0.08;

      const outer = new T.Mesh(this._createSculptedEarGeometry(1.0, 1.0, 1.0), furMat);
      const inner = new T.Mesh(this._createSculptedEarGeometry(0.58, 0.72, 0.45), earInnerMat);
      inner.position.set(0, 0.04, 0.032);
      earPivot.add(outer, inner);
      return earPivot;
    };
    const earL = makeEar(-1);
    const earR = makeEar(1);
    head.add(earL, earR);

    const eyesGroup = new T.Group();
    eyesGroup.position.set(0, 0.056, 0.342);
    head.add(eyesGroup);

    const makeEye = (xSign) => {
      const grp = new T.Group();
      grp.position.set(xSign * 0.145, 0, 0);
      grp.rotation.y = xSign * 0.24;
      grp.rotation.z = -xSign * 0.12;

      const iris = new T.Mesh(new T.SphereGeometry(0.052, 18, 14), irisMat);
      iris.scale.set(1.12, 0.94, 0.68);

      const glintA = new T.Mesh(new T.SphereGeometry(0.018, 10, 8), glintMat);
      glintA.position.set(xSign * -0.015, 0.018, 0.032);
      const glintB = new T.Mesh(new T.SphereGeometry(0.010, 8, 8), glintMat);
      glintB.position.set(xSign * 0.016, -0.012, 0.032);

      grp.add(iris, glintA, glintB);
      return grp;
    };
    const eyeL = makeEye(-1);
    const eyeR = makeEye(1);
    eyesGroup.add(eyeL, eyeR);

    // 3. Slender semi-corporeal tucked paws softening into mist wisps
    const makeSoftPaw = (x, y, z) => {
      const pivot = new T.Group();
      pivot.position.set(x, y, z);
      const paw = new T.Mesh(new T.SphereGeometry(0.088, 20, 16), bellyMat);
      paw.scale.set(0.58, 0.98, 0.82);
      paw.position.set(0, -0.06, 0.02);
      const wisp = new T.Sprite(
        new T.SpriteMaterial({
          map: glowTex,
          color: p.trailA,
          transparent: true,
          opacity: p.blendAdditive ? 0.34 : 0.18,
          blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
          depthWrite: false,
        })
      );
      wisp.scale.set(0.38, 0.38, 1);
      wisp.position.set(0, -0.14, 0.03);
      pivot.add(paw, wisp);
      return { pivot, paw, wisp };
    };
    const legFL = makeSoftPaw(-0.13, -0.12, 0.24);
    const legFR = makeSoftPaw(0.13, -0.12, 0.24);
    const legBL = makeSoftPaw(-0.14, -0.12, -0.26);
    const legBR = makeSoftPaw(0.14, -0.12, -0.26);
    body.add(legFL.pivot, legFR.pivot, legBL.pivot, legBR.pivot);

    // 4. Single Continuous Sculpted Wisp Tail
    const tailBase = new T.Group();
    tailBase.position.set(0, 0.04, -0.49);
    body.add(tailBase);

    const tailMesh = this._createSculptedTailMesh(bellyMat);
    tailBase.add(tailMesh);

    const tailTipMarker = new T.Group();
    tailBase.add(tailTipMarker);

    const tailTipGlow = new T.Sprite(
      new T.SpriteMaterial({
        map: glowTex,
        color: p.trailA,
        transparent: true,
        opacity: p.blendAdditive ? 0.85 : 0.55,
        blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
        depthWrite: false,
      })
    );
    tailTipGlow.scale.set(1.12, 1.12, 1);
    tailTipMarker.add(tailTipGlow);

    // 5. Subtle floating luminous spirit motes
    const motes = [];
    for (let i = 0; i < 6; i++) {
      const mote = new T.Sprite(
        new T.SpriteMaterial({
          map: glowTex,
          color: i % 2 === 0 ? p.trailA : p.trailB,
          transparent: true,
          opacity: 0.68,
          blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
          depthWrite: false,
        })
      );
      const sz = 0.18 + (i % 3) * 0.05;
      mote.scale.set(sz, sz, 1);
      root.add(mote);
      motes.push({ sprite: mote, phase: (i / 6) * Math.PI * 2, radius: 0.86 + (i % 2) * 0.24, yOff: (i % 3 - 1) * 0.18 });
    }

    this._scene.add(root);

    this._rig = {
      root,
      body,
      torsoGroup,
      torsoMesh,
      lowerMist,
      head,
      cranium,
      earL,
      earR,
      eyesGroup,
      eyeL,
      eyeR,
      legFL,
      legFR,
      legBL,
      legBR,
      tailBase,
      tailMesh,
      tailTipMarker,
      tailTipGlow,
      auraSprite,
      motes,
      hitMeshes: [torsoMesh, cranium, tailMesh],
      mats: { furMat, bellyMat, earInnerMat, noseMat, irisMat, glintMat },
    };
  },

  _buildBusyProps() {
    const T = THREE;
    const body = this._rig.body;

    // 1. Juggle: hovering luminous spirit orbs
    const juggleGrp = new T.Group();
    juggleGrp.visible = false;
    const orbColors = [
      [0xe0f2fe, 0x38bdf8],
      [0xd1fae5, 0x34d399],
      [0xf3e8ff, 0xc084fc],
    ];
    const orbs = orbColors.map(([cCore, cRim]) => {
      const m = new T.Mesh(
        new T.SphereGeometry(0.11, 18, 14),
        this._makePropGlowMaterial(cCore, cRim, 0.92)
      );
      juggleGrp.add(m);
      return m;
    });
    body.add(juggleGrp);

    // 2. Coffee: glowing teacup + soft steam wisps
    const coffeeGrp = new T.Group();
    coffeeGrp.visible = false;
    coffeeGrp.position.set(0.54, -0.26, 0.56);
    const mugMat = this._makePropGlowMaterial(0xfef3c7, 0xf59e0b, 0.92);
    const mugBody = new T.Mesh(new T.CylinderGeometry(0.14, 0.10, 0.22, 22), mugMat);
    const mugHandle = new T.Mesh(new T.TorusGeometry(0.075, 0.022, 10, 20), mugMat);
    mugHandle.position.set(0.13, 0, 0);
    const crema = new T.Mesh(new T.SphereGeometry(0.12, 16, 10), new T.MeshBasicMaterial({ color: 0xffffff }));
    crema.scale.set(1, 0.25, 1);
    crema.position.set(0, 0.1, 0);
    coffeeGrp.add(mugBody, mugHandle, crema);

    const steamPuffs = [0, 1, 2].map(() => {
      const p = new T.Mesh(
        new T.SphereGeometry(0.052, 12, 10),
        new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.72 })
      );
      coffeeGrp.add(p);
      return p;
    });
    body.add(coffeeGrp);

    // 3. Radar: serene aurora beacon rings
    const radarGrp = new T.Group();
    radarGrp.visible = false;
    const ringMat1 = new T.MeshBasicMaterial({
      color: 0xe0f2fe,
      transparent: true,
      opacity: 0.85,
      side: T.DoubleSide,
      blending: T.AdditiveBlending,
    });
    const ringMat2 = new T.MeshBasicMaterial({
      color: 0x7dd3fc,
      transparent: true,
      opacity: 0.85,
      side: T.DoubleSide,
      blending: T.AdditiveBlending,
    });
    const radarRing1 = new T.Mesh(new T.TorusGeometry(0.24, 0.022, 12, 36), ringMat1);
    radarRing1.position.set(0, 0.94, 0.45);
    radarRing1.rotation.x = Math.PI * 0.42;
    const radarRing2 = new T.Mesh(new T.TorusGeometry(0.24, 0.022, 12, 36), ringMat2);
    radarRing2.position.set(0, 0.94, 0.45);
    radarRing2.rotation.x = Math.PI * 0.42;
    const scanCrystal = new T.Mesh(
      new T.SphereGeometry(0.085, 16, 12),
      this._makePropGlowMaterial(0xffffff, 0x38bdf8, 0.94)
    );
    scanCrystal.position.set(0, 0.94, 0.45);
    radarGrp.add(radarRing1, radarRing2, scanCrystal);
    body.add(radarGrp);

    // 4. Typing: translucent luminous rune pad
    const typingGrp = new T.Group();
    typingGrp.visible = false;
    typingGrp.position.set(0, -0.26, 0.76);
    typingGrp.rotation.x = 0.48;
    const kbSlab = new T.Mesh(
      new T.CylinderGeometry(0.40, 0.40, 0.030, 24),
      this._makePropGlowMaterial(0xe0f2fe, 0x38bdf8, 0.72)
    );
    kbSlab.scale.set(1.25, 1, 0.72);
    typingGrp.add(kbSlab);
    const keyPips = [-0.26, -0.09, 0.09, 0.26].map((kx, idx) => {
      const kColor = idx % 2 === 0 ? 0xffffff : 0x7dd3fc;
      const k = new T.Mesh(new T.SphereGeometry(0.048, 14, 10), new T.MeshBasicMaterial({ color: kColor }));
      k.position.set(kx, 0.036, 0);
      typingGrp.add(k);
      return k;
    });
    body.add(typingGrp);

    // 5. Gears: counter-rotating spirit astrolabe rings
    const gearsGrp = new T.Group();
    gearsGrp.visible = false;
    gearsGrp.position.set(0, 1.02, 0.35);
    const buildAstroRing = (radius, coreHex, rimHex) => {
      const grp = new T.Group();
      const mat = this._makePropGlowMaterial(coreHex, rimHex, 0.92);
      const ring = new T.Mesh(new T.TorusGeometry(radius, 0.022, 12, 36), mat);
      grp.add(ring);
      for (let i = 0; i < 4; i++) {
        const ang = (i / 4) * Math.PI * 2;
        const node = new T.Mesh(new T.SphereGeometry(0.04, 12, 10), mat);
        node.position.set(Math.cos(ang) * radius, Math.sin(ang) * radius, 0);
        grp.add(node);
      }
      return grp;
    };
    const gear1 = buildAstroRing(0.24, 0xffffff, 0x7dd3fc);
    gear1.position.set(-0.18, 0.04, 0);
    const gear2 = buildAstroRing(0.18, 0xe0f2fe, 0xc084fc);
    gear2.position.set(0.18, -0.03, 0.05);
    gearsGrp.add(gear1, gear2);
    body.add(gearsGrp);

    // 6. Book: luminous spirit folio
    const bookGrp = new T.Group();
    bookGrp.visible = false;
    bookGrp.position.set(0, -0.20, 0.84);
    bookGrp.rotation.x = 0.44;
    const pageMatL = this._makePropGlowMaterial(0xf8fafc, 0x7dd3fc, 0.9);
    const pageMatR = this._makePropGlowMaterial(0xe0f2fe, 0xa5b4fc, 0.9);
    const pageL = new T.Mesh(new T.BoxGeometry(0.36, 0.028, 0.44), pageMatL);
    pageL.position.set(-0.18, 0, 0);
    pageL.rotation.z = -0.18;
    const pageR = new T.Mesh(new T.BoxGeometry(0.36, 0.028, 0.44), pageMatR);
    pageR.position.set(0.18, 0, 0);
    pageR.rotation.z = 0.18;
    const flipPage = new T.Mesh(
      new T.BoxGeometry(0.33, 0.018, 0.4),
      new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.85 })
    );
    flipPage.geometry.translate(0.165, 0, 0);
    bookGrp.add(pageL, pageR, flipPage);
    body.add(bookGrp);

    this._props = {
      juggle: { group: juggleGrp, orbs },
      coffee: { group: coffeeGrp, steamPuffs },
      radar: { group: radarGrp, radarRing1, radarRing2, scanCrystal },
      typing: { group: typingGrp, keyPips },
      gears: { group: gearsGrp, gear1, gear2 },
      book: { group: bookGrp, flipPage },
    };
  },

  _buildTrailPool() {
    const T = THREE;
    const glowTex = this._createGlowTexture();
    const p = this._getThemePalette();
    for (let i = 0; i < 64; i++) {
      const mat = new T.SpriteMaterial({
        map: glowTex,
        color: i % 2 === 0 ? p.trailA : p.trailB,
        transparent: true,
        opacity: 0,
        blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
        depthWrite: false,
      });
      const sprite = new T.Sprite(mat);
      sprite.visible = false;
      this._scene.add(sprite);
      this._trailWisps.push({
        sprite,
        vx: 0,
        vy: 0,
        vz: 0,
        life: 0,
        maxLife: 1.0,
        baseScale: 0.88,
      });
    }
  },

  _spawnTrailWisp(wx, wy, wz = -0.15, scale = 0.88, maxLife = 1.0) {
    if (this._useFallback2D) {
      const sp = this.worldToScreen(wx, wy);
      this._fallbackTrail2D.push({
        x: sp.x,
        y: sp.y,
        r: 14 + Math.random() * 6,
        life: maxLife,
        maxLife,
      });
      if (this._fallbackTrail2D.length > 32) this._fallbackTrail2D.shift();
      return;
    }
    const p = this._getThemePalette();
    for (const w of this._trailWisps) {
      if (w.life > 0) continue;
      w.sprite.position.set(
        wx + (Math.random() - 0.5) * 0.06,
        wy + (Math.random() - 0.5) * 0.06,
        wz
      );
      w.vx = (Math.random() - 0.5) * 0.14;
      w.vy = 0.12 + Math.random() * 0.18;
      w.vz = (Math.random() - 0.5) * 0.06;
      w.maxLife = maxLife;
      w.life = maxLife;
      w.baseScale = scale;
      w.sprite.material.color.setHex(Math.random() < 0.7 ? p.trailA : p.trailB);
      w.sprite.material.blending = p.blendAdditive ? THREE.AdditiveBlending : THREE.NormalBlending;
      w.sprite.material.opacity = 0.36;
      w.sprite.scale.set(scale, scale, 1);
      w.sprite.visible = true;
      break;
    }
  },

  _buildSparkPool() {
    const T = THREE;
    const glowTex = this._createGlowTexture();
    const palette = [0xffffff, 0xe0f2fe, 0x7dd3fc, 0xfde68a];
    for (let i = 0; i < 20; i++) {
      const mat = new T.SpriteMaterial({
        map: glowTex,
        color: palette[i % palette.length],
        transparent: true,
        opacity: 0,
        blending: T.AdditiveBlending,
        depthWrite: false,
      });
      const mesh = new T.Sprite(mat);
      mesh.visible = false;
      this._scene.add(mesh);
      this._sparks.push({ mesh, vx: 0, vy: 0, vz: 0, life: 0, maxLife: 0.65 });
    }
  },

  _emitSparks(count = 10, gentle = false) {
    if (this._useFallback2D) return;
    let spawned = 0;
    for (const s of this._sparks) {
      if (s.life > 0) continue;
      const ang = Math.random() * Math.PI * 2;
      const spd = gentle ? 0.55 + Math.random() * 1.0 : 1.7 + Math.random() * 2.6;
      s.mesh.position.set(
        this.pos.x + (Math.random() - 0.5) * 0.42,
        this.pos.y + 0.18 + (Math.random() - 0.5) * 0.22,
        0.35
      );
      s.vx = Math.cos(ang) * spd;
      s.vy = (gentle ? 1.0 : 1.15) + Math.abs(Math.sin(ang)) * spd * 0.65;
      s.vz = (Math.random() - 0.5) * 1.4;
      s.maxLife = gentle ? 0.72 + Math.random() * 0.32 : 0.48 + Math.random() * 0.32;
      s.life = s.maxLife;
      const sz = gentle ? 0.24 : 0.32;
      s.mesh.scale.set(sz, sz, 1);
      s.mesh.visible = true;
      spawned += 1;
      if (spawned >= count) break;
    }
  },

  applyThemePalette() {
    if (this._useFallback2D || !this._rig) return;
    const p = this._getThemePalette();
    const { mats, auraSprite, tailTipGlow, lowerMist } = this._rig;
    const updateMat = (mat, coreHex, shadowHex, rimHex, rimStr) => {
      if (!mat?.uniforms) return;
      mat.uniforms.uCoreColor.value.setHex(coreHex);
      if (mat.uniforms.uShadowColor) mat.uniforms.uShadowColor.value.setHex(shadowHex);
      mat.uniforms.uRimColor.value.setHex(rimHex);
      if (mat.uniforms.uRimStrength) mat.uniforms.uRimStrength.value = rimStr;
    };
    updateMat(mats.furMat, p.furCore, p.furShadow, p.furRim, p.rimStrength);
    updateMat(mats.bellyMat, p.bellyCore, p.bellyShadow, p.bellyRim, p.rimStrength * 0.9);
    updateMat(mats.earInnerMat, p.earInnerCore, p.earInnerShadow, p.earInnerRim, p.rimStrength * 0.8);

    mats.noseMat.color.setHex(p.nose);
    mats.irisMat.color.setHex(p.iris);
    mats.glintMat.color.setHex(p.glint);

    if (auraSprite?.material) {
      auraSprite.material.color.setHex(p.auraTint);
      auraSprite.material.blending = p.blendAdditive ? THREE.AdditiveBlending : THREE.NormalBlending;
      auraSprite.material.opacity = p.blendAdditive ? 0.56 : 0.34;
    }
    if (lowerMist?.material) {
      lowerMist.material.color.setHex(p.mistTint);
      lowerMist.material.blending = p.blendAdditive ? THREE.AdditiveBlending : THREE.NormalBlending;
      lowerMist.material.opacity = p.blendAdditive ? 0.42 : 0.28;
    }
    if (tailTipGlow?.material) {
      tailTipGlow.material.color.setHex(p.trailA);
      tailTipGlow.material.blending = p.blendAdditive ? THREE.AdditiveBlending : THREE.NormalBlending;
      tailTipGlow.material.opacity = p.blendAdditive ? 0.85 : 0.55;
    }
    for (const w of this._trailWisps) {
      w.sprite.material.blending = p.blendAdditive ? THREE.AdditiveBlending : THREE.NormalBlending;
    }
  },

  applyPerfProfile() {
    if (this.active) {
      this._resize();
    }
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
      x: (nx + 1) * 0.5 * w,
      y: (1 - ny) * 0.5 * h,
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
    const isNarrow = w <= 768;
    const marginX = Math.max(isNarrow ? 0.55 : 1.0, halfW - (isNarrow ? 0.72 : 1.35));
    const marginY = Math.max(0.85, halfH - (isNarrow ? 0.95 : 1.45));
    const panelRect = this._getPanelObstacleRect();
    let safeMinY = -marginY;
    if (panelRect && panelRect.top > 120) {
      const abovePanelWorld = this.screenToWorld(w * 0.5, Math.max(96, panelRect.top - (isNarrow ? 82 : 95)));
      safeMinY = Math.max(safeMinY, Math.min(marginY * 0.45, abovePanelWorld.y));
    }

    for (let attempt = 0; attempt < 18; attempt++) {
      let wx = (Math.random() * 2 - 1) * marginX;
      let wy = safeMinY + Math.random() * Math.max(0.4, marginY - safeMinY);
      if (preferNearPanel && panelRect) {
        const side = isNarrow ? (Math.random() < 0.5 ? -0.35 : 0.35) : (Math.random() < 0.5 ? -1 : 1);
        const targetSx = isNarrow
          ? Math.max(85, Math.min(w - 85, w * 0.5 + side * (w * 0.24)))
          : Math.max(110, Math.min(w - 110, (panelRect.left + panelRect.right) * 0.5 + side * (panelRect.width * 0.5 + 150)));
        const targetSy = Math.max(96, Math.min(h - 150, panelRect.top - (isNarrow ? 90 : 72)));
        const wp = this.screenToWorld(targetSx, targetSy);
        wx = Math.max(-marginX, Math.min(marginX, wp.x));
        wy = Math.max(safeMinY, Math.min(marginY, wp.y));
      }
      if (!panelRect) {
        this.target.x = wx;
        this.target.y = wy;
        return;
      }
      const sp = this.worldToScreen(wx, wy);
      const pad = isNarrow ? 58 : 110;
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
    this.target.x = (Math.random() - 0.5) * marginX * 0.7;
    this.target.y = Math.max(safeMinY, marginY * 0.48);
  },

  _cycleIdleAnimation() {
    const others = this.IDLE_MODES.filter((m) => m !== this._idleAnim);
    this._idleAnim = others[Math.floor(Math.random() * others.length)];
    this._idleTimer = 3.2 + Math.random() * 2.4;
  },

  summon() {
    this.init();
    this.applyThemePalette();
    this.active = true;
    this._summonAge = 0;
    this._idlePaused = false;
    this._idleTimer = 3.6;

    if (this._stage) this._stage.classList.add("is-active");
    this._resize();

    const { halfW, halfH, w } = this._getFrustumHalfSize();
    const isNarrow = w <= 768;
    this.pos.x = isNarrow ? -Math.max(0.6, halfW * 0.55) : -Math.max(2.4, halfW * 0.58);
    this.pos.y = -halfH * 0.45;
    this.vel.x = isNarrow ? 1.8 : 3.0;
    this.vel.y = isNarrow ? 3.2 : 4.6;
    this._facingYaw = 0.95;
    this._currentPitch = 0;
    this._currentRoll = 0;
    this.scaleSpring = { x: 0.84, y: 1.18, z: 0.92 };
    this._pickRoamWaypoint(true);
    this._emitSparks(10);

    const now = performance.now();
    this._lastTs = now;
    this._lastDrawTs = 0;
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
    this._fallbackTrail2D = [];
    for (const w of this._trailWisps) {
      w.life = 0;
      w.sprite.visible = false;
    }
    if (this._renderer && this._scene && this._camera) {
      this._renderer.clear();
    } else if (this._ctx2d && this._canvas) {
      this._ctx2d.clearRect(0, 0, this._canvas.width, this._canvas.height);
    }
  },

  setMood(mood) {
    this.mood = mood || "idle";
    if (this.mood === "thinking") {
      this._idlePaused = false;
    }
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
      this._idlePaused = false;
      this._emitSparks(8, true);
    }
  },

  notifyUserTyping() {
    this._typingAttentionTimer = 2.4;
    if (this.active && !this.dragging && this.mood !== "thinking") {
      this._idlePaused = false;
      this._pickRoamWaypoint(true);
    }
  },

  updatePanelRect() {
    if (!this.active) return;
    const pr = this._getPanelObstacleRect();
    if (!pr) return;
    const sp = this.worldToScreen(this.pos.x, this.pos.y);
    if (sp.x >= pr.left - 54 && sp.x <= pr.right + 54 && sp.y >= pr.top - 54 && sp.y <= pr.bottom + 54) {
      this._idlePaused = false;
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
    this._boopTimer = 0.78;
    this._idlePaused = false;
    this.vel.y += 2.2;
    this.scaleSpring = { x: 1.16, y: 0.86, z: 1.1 };
    this._emitSparks(10);
    this._spawnTrailWisp(this.pos.x, this.pos.y, -0.1, 1.05, 0.95);
    const emote = this.BOOP_EMOTES[Math.floor(Math.random() * this.BOOP_EMOTES.length)];
    this._showEmote(emote);
    if (typeof App !== "undefined" && App.haptic) App.haptic("medium");
  },

  reactFlip() {
    this._flipTimer = 0.76;
    this._idlePaused = false;
    this.vel.y += 3.0;
    this.scaleSpring = { x: 1.1, y: 0.92, z: 1.1 };
    this._emitSparks(14);
    this._showEmote(Math.random() < 0.5 ? "360°" : "nyoom");
    if (typeof App !== "undefined" && App.haptic) App.haptic("double");
  },

  wasRecentInteraction() {
    return Date.now() - this._lastInteractAt < 620;
  },

  isPointNearFox(clientX, clientY) {
    if (!this.active) return false;
    if (typeof clientX !== "number" || typeof clientY !== "number") return false;
    const sp = this.worldToScreen(this.pos.x, this.pos.y);
    const dx = clientX - sp.x;
    const dy = clientY - sp.y;
    return (dx * dx + dy * dy <= 125 * 125) || this._hitTest(clientX, clientY, true);
  },

  _resize() {
    if (!this._canvas) return;
    const w = Math.max(320, window.innerWidth);
    const h = Math.max(320, window.innerHeight);
    const dpr = (typeof App !== "undefined" && App.getEffectiveDpr)
      ? App.getEffectiveDpr("webgl")
      : Math.min(window.devicePixelRatio || 1, 1.5);
    if (this._renderer && this._camera) {
      this._renderer.setPixelRatio(dpr);
      this._renderer.setSize(w, h, false);
      this._camera.aspect = w / h;
      this._camera.position.z = (w / h) < 0.72 ? 14.2 : 12.5;
      this._camera.updateProjectionMatrix();
    } else if (this._ctx2d) {
      this._canvas.width = Math.round(w * dpr);
      this._canvas.height = Math.round(h * dpr);
      this._ctx2d.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
  },

  _hitTest(clientX, clientY, isTouch = false) {
    if (!this.active) return false;
    const sp = this.worldToScreen(this.pos.x, this.pos.y);
    const dx = clientX - sp.x;
    const dy = clientY - sp.y;
    const rad = isTouch ? 110 : 78;
    if (dx * dx + dy * dy <= rad * rad) return true;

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

      if (this.dragging && (this._activePointerId === null || e.pointerId === undefined || e.pointerId === this._activePointerId)) {
        const now = performance.now();
        const dt = Math.max(0.008, (now - this._lastPtr.t) / 1000);
        const newX = wp.x + this._downWorld.offX;
        const newY = wp.y + this._downWorld.offY;
        const { halfW, halfH, w } = this._getFrustumHalfSize();
        const padX = w <= 768 ? 0.55 : 0.8;
        const clampedX = Math.max(-(halfW - padX), Math.min(halfW - padX, newX));
        const clampedY = Math.max(-(halfH - 0.85), Math.min(halfH - 0.85, newY));
        this._dragVel.x = this._dragVel.x * 0.45 + ((clampedX - this.pos.x) / dt) * 0.55;
        this._dragVel.y = this._dragVel.y * 0.45 + ((clampedY - this.pos.y) / dt) * 0.55;
        this.pos.x = clampedX;
        this.pos.y = clampedY;
        this.target.x = clampedX;
        this.target.y = clampedY;
        this._lastPtr = { x: e.clientX, y: e.clientY, t: now };
        this._lastInteractAt = Date.now();
        if (e.pointerType === "touch" && e.cancelable) e.preventDefault();
        return;
      }

      if (e.target && e.target.closest && e.target.closest("#horacePanel")) {
        if (this.hovered) {
          this.hovered = false;
          document.body.classList.remove("horace-3d-hover");
        }
        return;
      }

      const over = this._hitTest(e.clientX, e.clientY, e.pointerType === "touch");
      if (over !== this.hovered) {
        this.hovered = over;
        document.body.classList.toggle("horace-3d-hover", over);
      }
      if (over) {
        this._petTimer = Math.min(0.65, this._petTimer + 0.16);
        if (this._petEmoteCooldown <= 0) {
          this._petEmoteCooldown = 2.8;
          this._emitSparks(4, true);
          if (e.pointerType === "touch" && typeof App !== "undefined" && App.haptic) {
            App.haptic("light");
          }
          if (Math.random() < 0.65) {
            this._showEmote(this.PET_EMOTES[Math.floor(Math.random() * this.PET_EMOTES.length)]);
          }
        }
      }
    }, { passive: false });

    window.addEventListener("pointerdown", (e) => {
      if (!this.active) return;
      if (e.button !== undefined && e.button !== 0 && e.pointerType === "mouse") return;
      if (e.target && e.target.closest && e.target.closest("#horacePanel, #horaceToggleBtn, .app-header")) return;
      const isTouch = e.pointerType === "touch";
      if (!this._hitTest(e.clientX, e.clientY, isTouch)) return;

      this._lastInteractAt = Date.now();
      this._activePointerId = e.pointerId !== undefined ? e.pointerId : null;
      this.dragging = true;
      this.hovered = true;
      this._idlePaused = false;
      document.body.classList.add("horace-3d-grabbing");
      const wp = this.screenToWorld(e.clientX, e.clientY);
      this._downPos = { x: e.clientX, y: e.clientY };
      this._downWorld = { offX: this.pos.x - wp.x, offY: this.pos.y - wp.y };
      this._dragVel = { x: 0, y: 0 };
      this._lastPtr = { x: e.clientX, y: e.clientY, t: performance.now() };
      this.scaleSpring = { x: 0.92, y: 1.10, z: 0.94 };
      if (isTouch && typeof App !== "undefined" && App.haptic) App.haptic("detent");
      if (e.cancelable) e.preventDefault();
    }, { passive: false });

    const releaseDrag = (e) => {
      if (!this.dragging) return;
      if (this._activePointerId !== null && e.pointerId !== undefined && e.pointerId !== this._activePointerId) return;
      this.dragging = false;
      this._activePointerId = null;
      this._lastInteractAt = Date.now();
      document.body.classList.remove("horace-3d-grabbing");

      const moved = Math.hypot(e.clientX - this._downPos.x, e.clientY - this._downPos.y);
      const tapSlop = e.pointerType === "touch" ? 14 : 8;
      if (moved < tapSlop) {
        const now = Date.now();
        if (now - this._lastTapAt < 360) {
          this._lastTapAt = 0;
          this.reactFlip();
        } else {
          this._lastTapAt = now;
          this.reactBoop();
          if (typeof window.HoraceChat !== "undefined" && HoraceChat.boopAvatar) {
            HoraceChat.boopAvatar(true);
          }
        }
      } else {
        const cap = 13;
        this.vel.x = Math.max(-cap, Math.min(cap, this._dragVel.x * 0.45));
        this.vel.y = Math.max(-cap, Math.min(cap, this._dragVel.y * 0.45));
        this.scaleSpring = { x: 1.14, y: 0.88, z: 1.06 };
        if (Math.hypot(this.vel.x, this.vel.y) > 4.2) {
          this._emitSparks(10);
          this._showEmote(this.FLING_EMOTES[Math.floor(Math.random() * this.FLING_EMOTES.length)]);
          if (e.pointerType === "touch" && typeof App !== "undefined" && App.haptic) App.haptic("light");
        }
        this._waypointTimer = 1.6;
      }
    };

    window.addEventListener("pointerup", releaseDrag);
    window.addEventListener("pointercancel", releaseDrag);

    window.addEventListener("dblclick", (e) => {
      if (!this.active) return;
      if (e.target && e.target.closest && e.target.closest("#horacePanel, .app-header")) return;
      if (this._hitTest(e.clientX, e.clientY, false)) {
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
    if (this._petTimer > 0) this._petTimer = Math.max(0, this._petTimer - dt);
    if (this._petEmoteCooldown > 0) this._petEmoteCooldown = Math.max(0, this._petEmoteCooldown - dt);
    if (this._typingAttentionTimer > 0) this._typingAttentionTimer = Math.max(0, this._typingAttentionTimer - dt);

    if (this._emoteTimer > 0) {
      this._emoteTimer = Math.max(0, this._emoteTimer - dt);
      if (this._emoteEl) {
        const sp = this.worldToScreen(this.pos.x, this.pos.y + 1.08);
        this._emoteEl.style.left = `${Math.round(sp.x)}px`;
        this._emoteEl.style.top = `${Math.round(sp.y)}px`;
        if (this._emoteTimer <= 0) this._emoteEl.classList.remove("is-visible");
      }
    }

    const scRate = Math.min(1, dt * 10);
    this.scaleSpring.x += (1 - this.scaleSpring.x) * scRate;
    this.scaleSpring.y += (1 - this.scaleSpring.y) * scRate;
    this.scaleSpring.z += (1 - this.scaleSpring.z) * scRate;

    const { halfW, halfH, w } = this._getFrustumHalfSize();
    const isNarrow = w <= 768;
    const minX = -(halfW - (isNarrow ? 0.55 : 0.95));
    const maxX = halfW - (isNarrow ? 0.55 : 0.95);
    const minY = -(halfH - (isNarrow ? 0.9 : 1.1));
    const maxY = halfH - (isNarrow ? 0.85 : 1.05);

    if (!this.dragging) {
      const distToTarget = Math.hypot(this.target.x - this.pos.x, this.target.y - this.pos.y);

      if (this._idlePaused && this.mood === "idle" && !this.busyAnim) {
        this._idleTimer -= dt;
        if (this._ptrWorld.active && this._idleTimer < 2.2) {
          const pd = Math.hypot(this._ptrWorld.x - this.pos.x, this._ptrWorld.y - this.pos.y);
          if (pd > 2.4 && pd < 3.4 && Math.random() < 0.012) {
            this._idlePaused = false;
            this.target.x = Math.max(minX, Math.min(maxX, this._ptrWorld.x * 0.72 + this.pos.x * 0.28));
            this.target.y = Math.max(minY, Math.min(maxY, this._ptrWorld.y * 0.72 + this.pos.y * 0.28));
            this._waypointTimer = 2.8;
          }
        }
        if (this._idleTimer <= 0) {
          this._idlePaused = false;
          this._pickRoamWaypoint(this._typingAttentionTimer > 0);
          this._waypointTimer = 4.0 + Math.random() * 2.5;
        }
      } else {
        this._waypointTimer -= dt;
        if (distToTarget < 0.34 && this.mood === "idle" && !this.busyAnim && this._summonAge > 1.2) {
          this._idlePaused = true;
          this._cycleIdleAnimation();
        } else if (this._waypointTimer <= 0 || distToTarget < 0.28) {
          this._pickRoamWaypoint(this._typingAttentionTimer > 0 || this.mood === "thinking");
          this._waypointTimer = this.mood === "thinking" ? 2.4 : 4.2 + Math.random() * 2.6;
        }
      }

      const pr = this._getPanelObstacleRect();
      if (pr && this._summonAge > 0.7) {
        const sp = this.worldToScreen(this.pos.x, this.pos.y);
        if (sp.x >= pr.left - 54 && sp.x <= pr.right + 54 && sp.y >= pr.top - 54 && sp.y <= pr.bottom + 54) {
          this._idlePaused = false;
          this._pickRoamWaypoint(true);
        }
      }

      const steerStrength = this._idlePaused ? 0.6 : 2.1;
      const ax = (this.target.x - this.pos.x) * steerStrength;
      const ay = (this.target.y - this.pos.y) * steerStrength;
      const damping = Math.exp(-(this._idlePaused ? 5.6 : 3.0) * dt);
      this.vel.x = (this.vel.x + ax * dt) * damping;
      this.vel.y = (this.vel.y + ay * dt) * damping;

      const speed = Math.hypot(this.vel.x, this.vel.y);
      if (speed > 13) {
        this.vel.x = (this.vel.x / speed) * 13;
        this.vel.y = (this.vel.y / speed) * 13;
      }

      this.pos.x += this.vel.x * dt;
      this.pos.y += this.vel.y * dt;

      if (this.pos.x < minX) {
        this.pos.x = minX;
        this.vel.x = Math.abs(this.vel.x) * 0.62;
        this.scaleSpring = { x: 0.88, y: 1.12, z: 1.02 };
        this._spawnTrailWisp(this.pos.x, this.pos.y, -0.1, 1.0, 0.9);
        if (Math.abs(this.vel.x) > 3.5 && typeof App !== "undefined" && App.haptic) App.haptic("tick");
      } else if (this.pos.x > maxX) {
        this.pos.x = maxX;
        this.vel.x = -Math.abs(this.vel.x) * 0.62;
        this.scaleSpring = { x: 0.88, y: 1.12, z: 1.02 };
        this._spawnTrailWisp(this.pos.x, this.pos.y, -0.1, 1.0, 0.9);
        if (Math.abs(this.vel.x) > 3.5 && typeof App !== "undefined" && App.haptic) App.haptic("tick");
      }
      if (this.pos.y < minY) {
        this.pos.y = minY;
        this.vel.y = Math.abs(this.vel.y) * 0.62;
        this.scaleSpring = { x: 1.12, y: 0.88, z: 1.04 };
      } else if (this.pos.y > maxY) {
        this.pos.y = maxY;
        this.vel.y = -Math.abs(this.vel.y) * 0.62;
        this.scaleSpring = { x: 1.12, y: 0.88, z: 1.04 };
      }
    }

    const activeSpeed = this.dragging
      ? Math.hypot(this._dragVel.x, this._dragVel.y) * 0.55
      : Math.hypot(this.vel.x, this.vel.y);
    this._prancePhase += dt * (2.5 + Math.min(6.5, activeSpeed * 1.9));

    const trailRate = activeSpeed > 0.45 ? Math.min(34, 10 + activeSpeed * 6.5) : 4.5;
    this._trailAccum += dt * trailRate;
    if (this._trailAccum >= 1) {
      this._trailAccum = 0;
      let wx = this.pos.x - Math.sin(this._facingYaw) * 0.62;
      let wy = this.pos.y + 0.04;
      if (!this._useFallback2D && this._rig?.tailTipMarker) {
        const tmp = new THREE.Vector3();
        this._rig.tailTipMarker.getWorldPosition(tmp);
        wx = tmp.x;
        wy = tmp.y;
      }
      const wScale = activeSpeed > 0.6 ? 0.92 + Math.min(0.28, activeSpeed * 0.045) : 0.76;
      this._spawnTrailWisp(wx, wy, -0.18, wScale, activeSpeed > 0.6 ? 1.02 : 0.78);
    }

    if (this._useFallback2D) {
      for (const ft of this._fallbackTrail2D) {
        ft.life -= dt;
        ft.y -= 10 * dt;
      }
      this._fallbackTrail2D = this._fallbackTrail2D.filter((ft) => ft.life > 0);
    } else {
      for (const w of this._trailWisps) {
        if (w.life <= 0) continue;
        w.life -= dt;
        if (w.life <= 0) {
          w.sprite.visible = false;
          w.sprite.material.opacity = 0;
          continue;
        }
        w.sprite.position.x += w.vx * dt;
        w.sprite.position.y += w.vy * dt;
        w.sprite.position.z += w.vz * dt;
        const u = w.life / w.maxLife;
        w.sprite.material.opacity = u * u * 0.36;
        const sc = w.baseScale * (1.32 - u * 0.32);
        w.sprite.scale.set(sc, sc, 1);
      }
    }

    this._blinkTimer -= dt;
    if (this._blinkTimer <= -0.14) {
      this._blinkTimer = 2.6 + Math.random() * 2.8;
    }

    for (const s of this._sparks) {
      if (s.life <= 0) continue;
      s.life -= dt;
      if (s.life <= 0) {
        s.mesh.visible = false;
        s.mesh.material.opacity = 0;
        continue;
      }
      s.vy -= 2.0 * dt;
      s.mesh.position.x += s.vx * dt;
      s.mesh.position.y += s.vy * dt;
      s.mesh.position.z += s.vz * dt;
      const u = s.life / s.maxLife;
      s.mesh.material.opacity = u * 0.85;
      const sc = 0.26 * u + 0.06;
      s.mesh.scale.set(sc, sc, 1);
    }
  },

  _animateRig(dt) {
    if (this._useFallback2D || !this._rig) return;
    const r = this._rig;
    const t = this._t;

    for (const sm of this._shaderMats) {
      if (sm?.uniforms?.uTime) sm.uniforms.uTime.value = t;
    }

    const speed = Math.hypot(this.vel.x, this.vel.y);
    const isMoving = !this.dragging && speed > 0.42;
    const isRestingIdle = !this.dragging && !isMoving && this.mood === "idle" && !this.busyAnim && this._idlePaused;

    // Silky harmonic glide + gentle prance buoyancy (no jerky linear bounces)
    const pranceBounce = isMoving ? (Math.sin(this._prancePhase) * 0.5 + 0.5) * (0.04 + Math.min(0.11, speed * 0.025)) : 0;
    const breathBob = Math.sin(t * 2.1) * 0.045;
    let bodyYOffset = 0;
    let bodyPitchOffset = 0;
    let extraChaseYaw = 0;
    let activeIdleMode = "free";

    if (isRestingIdle) {
      activeIdleMode = this._idleAnim;
      if (this._idleAnim === "sit") {
        bodyYOffset = -0.05;
        bodyPitchOffset = -0.14;
      } else if (this._idleAnim === "stretch") {
        bodyYOffset = -0.09;
        bodyPitchOffset = 0.20;
      } else if (this._idleAnim === "chase_tail") {
        extraChaseYaw = t * 4.8;
        bodyYOffset = Math.sin(t * 5.8) * 0.05;
      }
    }

    r.root.position.set(this.pos.x, this.pos.y + pranceBounce + breathBob + bodyYOffset, 0);
    r.root.scale.set(this.scaleSpring.x, this.scaleSpring.y, this.scaleSpring.z);

    let desiredYaw = this._facingYaw;
    if (isMoving) {
      desiredYaw = this.vel.x >= 0 ? 1.06 : -1.06;
      if (Math.abs(this.vel.x) < 0.25) {
        desiredYaw = this._facingYaw >= 0 ? 0.62 : -0.62;
      }
    } else if (this.busyAnim || this.mood === "thinking" || this._typingAttentionTimer > 0) {
      desiredYaw = 0.42;
    } else if (isRestingIdle) {
      desiredYaw = this._idleAnim === "chase_tail" ? extraChaseYaw : (this._facingYaw >= 0 ? 0.60 : -0.60);
    }

    let dyaw = desiredYaw - this._facingYaw;
    while (dyaw > Math.PI) dyaw -= Math.PI * 2;
    while (dyaw < -Math.PI) dyaw += Math.PI * 2;
    this._facingYaw += dyaw * Math.min(1, dt * (this._idleAnim === "chase_tail" ? 10 : 5.5));

    const pitchTarget = Math.max(-0.22, Math.min(0.22, -this.vel.y * 0.05)) + bodyPitchOffset;
    const rollTarget = this.dragging
      ? Math.max(-0.38, Math.min(0.38, -this._dragVel.x * 0.025))
      : Math.max(-0.16, Math.min(0.16, -this.vel.x * 0.03));

    const orientLerp = Math.min(1, dt * 8.5);
    this._currentPitch += (pitchTarget - this._currentPitch) * orientLerp;
    this._currentRoll += (rollTarget - this._currentRoll) * orientLerp;

    let extraPitch = 0;
    let extraYaw = 0;
    if (this._flipTimer > 0) {
      const p = 1 - this._flipTimer / 0.76;
      extraPitch = -p * Math.PI * 2;
      extraYaw = p * Math.PI * 2;
    }
    if (this._boopTimer > 0) {
      const p = 1 - this._boopTimer / 0.78;
      extraYaw = Math.sin(p * Math.PI * 3) * 0.30;
    }

    r.body.rotation.set(this._currentPitch + extraPitch, this._facingYaw + extraYaw, this._currentRoll);

    r.auraSprite.scale.setScalar(3.15 + Math.sin(t * 2.0) * 0.22);
    r.lowerMist.scale.set(1.55 + Math.sin(t * 2.4) * 0.12, 0.95 + Math.cos(t * 2.2) * 0.08, 1);

    r.motes.forEach((m, idx) => {
      const ang = t * 1.25 + m.phase;
      m.sprite.position.set(
        Math.cos(ang) * m.radius,
        m.yOff + Math.sin(t * 2.0 + idx) * 0.14,
        Math.sin(ang) * 0.55
      );
    });

    let headPitch = Math.sin(t * 1.8) * 0.035;
    let headYaw = 0;
    let headRoll = 0;
    if (this._ptrWorld.active && !this.dragging) {
      const pdx = this._ptrWorld.x - this.pos.x;
      const pdy = this._ptrWorld.y - this.pos.y;
      headYaw = Math.max(-0.30, Math.min(0.30, pdx * 0.065));
      headPitch += Math.max(-0.20, Math.min(0.20, -pdy * 0.055));
    }
    if (isRestingIdle && this._idleAnim === "curious") {
      headRoll = Math.sin(t * 1.4) * 0.30;
      headYaw += Math.sin(t * 1.0) * 0.14;
    } else if (isRestingIdle && this._idleAnim === "chase_tail") {
      headYaw = 0.78;
      headRoll = 0.22;
    } else if (this._petTimer > 0) {
      headRoll = Math.sin(t * 4.8) * 0.16;
      headPitch += 0.10;
    } else if (this.busyAnim === "gears") {
      headRoll = 0.22;
    }
    r.head.rotation.x += (headPitch - r.head.rotation.x) * orientLerp;
    r.head.rotation.y += (headYaw - r.head.rotation.y) * orientLerp;
    r.head.rotation.z += (headRoll - r.head.rotation.z) * orientLerp;

    const earTwitchL = Math.sin(t * 6.8) > 0.95 ? 0.14 : 0;
    const earTwitchR = Math.cos(t * 5.7) > 0.95 ? -0.14 : 0;
    const petFold = this._petTimer > 0 ? 0.22 : 0;
    r.earL.rotation.z = 0.28 + earTwitchL + petFold;
    r.earR.rotation.z = -0.28 + earTwitchR - petFold;
    r.earL.rotation.x = 0.08 - petFold * 0.7;
    r.earR.rotation.x = 0.08 - petFold * 0.7;

    let eyeScaleY = 1.0;
    let eyeYOff = 0;
    if (this._blinkTimer < 0) {
      eyeScaleY = 0.14;
    } else if (this._petTimer > 0 || this.mood === "happy" || this._boopTimer > 0) {
      eyeScaleY = 0.36;
      eyeYOff = 0.015;
    } else if (this.mood === "offline") {
      eyeScaleY = 0.28;
    } else if (this.hovered || this.dragging) {
      eyeScaleY = 1.12;
    }
    r.eyesGroup.position.y = 0.056 + eyeYOff;
    r.eyesGroup.position.x = this.busyAnim === "book" ? Math.sin(t * 4.5) * 0.03 : 0;
    r.eyeL.scale.y = eyeScaleY;
    r.eyeR.scale.y = eyeScaleY;

    const p = this._prancePhase;
    const softAmp = isMoving ? Math.min(0.45, 0.18 + speed * 0.10) : 0.04;
    r.legFL.pivot.rotation.x = Math.sin(p) * softAmp;
    r.legBR.pivot.rotation.x = Math.sin(p) * softAmp;
    r.legFR.pivot.rotation.x = Math.sin(p + Math.PI) * softAmp;
    r.legBL.pivot.rotation.x = Math.sin(p + Math.PI) * softAmp;

    // Live-deforming smooth S-wave tail
    const wagFreq = this._petTimer > 0 ? 5.2 : isMoving ? 3.8 : 2.1;
    this._updateTailGeometry(t, speed, t * wagFreq, activeIdleMode);
    r.tailTipGlow.scale.setScalar(1.06 + Math.sin(t * 3.8) * 0.14);

    if (this.busyAnim === "juggle" && this._props.juggle) {
      this._props.juggle.orbs.forEach((orb, idx) => {
        const ph = t * 3.2 + (idx * Math.PI * 2) / 3;
        orb.position.set(Math.sin(ph) * 0.54, 0.72 + Math.sin(ph * 2) * 0.22, 0.52 + Math.cos(ph) * 0.18);
      });
    } else if (this.busyAnim === "coffee" && this._props.coffee) {
      this._props.coffee.steamPuffs.forEach((puff, idx) => {
        const cycle = (t * 0.8 + idx * 0.33) % 1;
        puff.position.set(Math.sin(cycle * 6 + idx) * 0.04, 0.16 + cycle * 0.40, 0);
        puff.material.opacity = (1 - cycle) * 0.76;
        puff.scale.setScalar(0.75 + cycle * 0.62);
      });
    } else if (this.busyAnim === "radar" && this._props.radar) {
      const rp = this._props.radar;
      const c1 = (t * 0.8) % 1;
      const c2 = (t * 0.8 + 0.5) % 1;
      rp.radarRing1.scale.setScalar(0.55 + c1 * 2.1);
      rp.radarRing1.material.opacity = (1 - c1) * 0.82;
      rp.radarRing2.scale.setScalar(0.55 + c2 * 2.1);
      rp.radarRing2.material.opacity = (1 - c2) * 0.82;
      rp.scanCrystal.rotation.y = t * 2.4;
    } else if (this.busyAnim === "typing" && this._props.typing) {
      this._props.typing.keyPips.forEach((k, idx) => {
        k.scale.y = 0.7 + Math.abs(Math.sin(t * 9 + idx * 1.4)) * 0.8;
      });
    } else if (this.busyAnim === "gears" && this._props.gears) {
      this._props.gears.gear1.rotation.z = t * 2.0;
      this._props.gears.gear2.rotation.z = -t * 2.4;
    } else if (this.busyAnim === "book" && this._props.book) {
      const flip = (t * 1.0) % 1;
      this._props.book.flipPage.rotation.z = Math.PI * (0.12 + flip * 0.76);
    }
  },

  _drawFallback2D() {
    const ctx = this._ctx2d;
    if (!ctx) return;
    const w = window.innerWidth;
    const h = window.innerHeight;
    ctx.clearRect(0, 0, w, h);

    for (const ft of this._fallbackTrail2D) {
      const u = Math.max(0, ft.life / ft.maxLife);
      const grad = ctx.createRadialGradient(ft.x, ft.y, 1, ft.x, ft.y, ft.r * (1.3 - u * 0.3));
      grad.addColorStop(0, `rgba(255, 255, 255, ${(u * 0.56).toFixed(3)})`);
      grad.addColorStop(0.5, `rgba(186, 230, 253, ${(u * 0.28).toFixed(3)})`);
      grad.addColorStop(1, "rgba(186, 230, 253, 0)");
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(ft.x, ft.y, ft.r * 1.3, 0, Math.PI * 2);
      ctx.fill();
    }

    const sp = this.worldToScreen(this.pos.x, this.pos.y);
    const speed = Math.hypot(this.vel.x, this.vel.y);
    const dir = this._facingYaw >= 0 ? 1 : -1;
    const bounce = speed > 0.4 ? Math.abs(Math.sin(this._prancePhase)) * 6 : Math.sin(this._t * 2.2) * 3;
    const light = this._isLightTheme();

    ctx.save();
    ctx.translate(sp.x, sp.y - bounce);
    ctx.scale(dir * this.scaleSpring.x, this.scaleSpring.y);

    const halo = ctx.createRadialGradient(0, 0, 8, 0, 0, 74);
    halo.addColorStop(0, "rgba(255, 255, 255, 0.55)");
    halo.addColorStop(0.55, light ? "rgba(14, 165, 233, 0.22)" : "rgba(125, 211, 252, 0.30)");
    halo.addColorStop(1, "rgba(186, 230, 253, 0)");
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(0, 0, 74, 0, Math.PI * 2);
    ctx.fill();

    // Solid unified white fox silhouette
    const wag = Math.sin(this._t * 3.0) * 6;
    ctx.fillStyle = "#ffffff";
    ctx.strokeStyle = light ? "rgba(148, 163, 184, 0.65)" : "rgba(186, 230, 253, 0.85)";
    ctx.lineWidth = 1.4;

    ctx.beginPath();
    // Tail sweep
    ctx.moveTo(-16, 4);
    ctx.quadraticCurveTo(-50, -16 + wag, -56, -2 + wag);
    ctx.quadraticCurveTo(-44, 19 + wag, -14, 15);
    // Smooth torso -> chest -> neck -> cranium -> ears -> snout
    ctx.quadraticCurveTo(8, 22, 22, 6);
    ctx.quadraticCurveTo(28, -2, 42, -5);
    ctx.quadraticCurveTo(32, -13, 25, -18);
    ctx.lineTo(25, -36);
    ctx.lineTo(18, -20);
    ctx.lineTo(14, -36);
    ctx.lineTo(9, -18);
    ctx.quadraticCurveTo(2, -10, -16, 4);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = "#0b1120";
    ctx.beginPath();
    ctx.ellipse(23, -10, 3, this._blinkTimer < 0 ? 0.6 : 2.5, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#ffffff";
    ctx.beginPath();
    ctx.arc(22.3, -11, 1.0, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  },

  _loop(ts) {
    if (!this.active) {
      this._rafId = 0;
      return;
    }
    if (document.hidden) {
      this._rafId = requestAnimationFrame((nextTs) => this._loop(nextTs));
      return;
    }
    const targetFps = (typeof App !== "undefined" && App.getTargetFps)
      ? App.getTargetFps("horace")
      : 45;
    const minInterval = Math.max(15, Math.round(1000 / Math.max(15, targetFps)));
    const elapsedMs = this._lastDrawTs ? (ts - this._lastDrawTs) : minInterval;

    if (elapsedMs >= minInterval) {
      const dt = Math.min(0.05, Math.max(0.008, (ts - this._lastTs) / 1000));
      this._lastTs = ts;
      this._lastDrawTs = ts;

      this._stepPhysics(dt);
      if (this._useFallback2D) {
        this._drawFallback2D();
      } else if (this._renderer && this._scene && this._camera) {
        this._animateRig(dt);
        this._renderer.render(this._scene, this._camera);
      }
    }

    this._rafId = requestAnimationFrame((nextTs) => this._loop(nextTs));
  },
};

window.Horace3D = Horace3D;
