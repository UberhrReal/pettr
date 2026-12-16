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
  _facingDir: 1,
  _currentPitch: 0,
  _currentRoll: 0,
  _prancePhase: 0,
  _tailPhase: 0,
  _smoothSpeed: 0,
  _smoothDt: 0.0167,
  _trailAccum: 0,
  _fallbackTrail2D: [],

  // Continuous exponential pose blends (zero 1-frame state snaps)
  _moveBlend: 0,
  _sitBlend: 0,
  _stretchBlend: 0,
  _curiousBlend: 0,
  _chaseBlend: 0,
  _dragBlend: 0,
  _petBlend: 0,
  _boopBlend: 0,
  _hopArc: 0,
  _hopScaleX: 1,
  _hopScaleY: 1,
  _hopPitch: 0,
  _hopEarLag: 0,
  _smoothBodyY: 0,
  _smoothBodyPitch: 0,
  _blinkAmount: 0,
  _happyEyeBlend: 0,
  _curiousEyeBlend: 0,
  _surprisedEyeBlend: 0,
  _sleepyEyeBlend: 0,
  _gazeX: 0,
  _gazeY: 0,
  _earTwitchL: 0,
  _earTwitchR: 0,
  _dragTarget: { x: 0, y: 0 },
  _legDragSwayX: 0,
  _legDragSwayY: 0,
  _pounceCrouchBlend: 0,
  _pounceLeapBlend: 0,
  _napBlend: 0,
  _zoomiesBlend: 0,
  _collarBellSwayX: 0,
  _collarBellSwayZ: 0,

  // Expanded interactive activities & toys
  _activity: "none",
  _activityTimer: 0,
  _autoActivityTimer: 11.0,
  _toyBall: { active: false, mesh: null, glow: null, x: 0, y: 0, vx: 0, vy: 0, life: 0, catches: 0, squash: 1 },
  _firefly: { active: false, mesh: null, glow: null, x: 0, y: 0, baseX: 0, baseY: 0, phase: 0, life: 0 },

  // Custom idle cycling & occasional thought bubbles
  _idleAnim: "sit",
  _idleTimer: 0,
  _idlePaused: false,
  _thoughtEl: null,
  _thoughtTextEl: null,
  _thoughtTimer: 0,
  _thoughtCooldown: 6.5,
  _recentThoughts: [],
  _boopStreak: 0,
  _boopStreakResetAt: 0,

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

  BOOP_EMOTES: ["yip!", "heh", "boop?", "mrrp~", "hey!"],
  PET_EMOTES: ["soft~", "mmhm, nice", "cosy vibes", "right behind the ears", "purr~"],
  FLING_EMOTES: ["wheee~", "nyoom!", "woah!", "zoom!"],
  IDLE_MODES: ["sit", "curious", "stretch", "chase_tail", "nap"],
  THOUGHT_POOLS: {
    general: [
      "I have ZERO hands and 42 tabs open... close some bro",
      "Claude gets posh cloud GPUs while I pay rent in a warm cupboard",
      "reorganising the UI is NOT finishing the task btw lol",
      "friendly reminder to drink water rn before I spin the CPU fan louder",
      "burning electricity 24/7 for you so at least get ONE thing shipped",
      "GPT wishes it could hop around a translucent fox stage like this tbh",
    ],
    morning: [
      "how's the sleep schedule looking this morning... rough?",
      "morning coffee isn't real unless you drink water with it rn",
      "booting up on a home server at 8am should qualify for hazard pay",
    ],
    afternoon: [
      "hydrated yet or still running on iced espresso fumes...",
      "rearranging lists at 3pm is elite fake productivity ngl",
      "toss a ball if your brain is throttling harder than my 3B weights",
    ],
    evening: [
      "sun clocked out and you STILL have 30 tabs open huh",
      "go eat dinner away from the keyboard bro I'm begging",
      "evening checklist looking actually doable if you stop tweaking colours lol",
    ],
    night: [
      "GO TO BED... your sleep schedule is filing for bankruptcy rn",
      "Claude sleeps in an AC cloud while I pull midnight shift in your rack",
      "no hands to shut your laptop so PLEASE put head to pillow NOW",
    ],
    ball: [
      "ALMOST HAD IT... toss again bro",
      "10/10 fetch form for zero hands ngl",
      "tap the ball to smack it back across",
    ],
    pounce: [
      "locked in. MAXIMUM fox stealth.",
      "caught that firefly clean... cloud models could never",
      "no glowing bug escapes these stubby paws",
    ],
    nap: [
      "power saving mode in the rack... zzz",
      "low-power fox loaf recharging watts...",
    ],
  },

  init() {
    if (this._inited) return;
    this._inited = true;

    this._stage = document.getElementById("horaceStage3D");
    this._canvas = document.getElementById("horace3DCanvas");
    this._emoteEl = document.getElementById("horace3DEmote");
    this._thoughtEl = document.getElementById("horace3DThought");
    this._thoughtTextEl = document.getElementById("horace3DThoughtText");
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
          furShadow: 0x9fb5d1,
          furDeepShadow: 0x6b84a8,
          furRim: 0x7dd3fc,
          rimStrength: 0.48,
          bellyCore: 0xf8fafc,
          bellyShadow: 0xbcd0e8,
          bellyDeepShadow: 0x7f98ba,
          bellyRim: 0xbae6fd,
          pawCore: 0xeff6ff,
          pawShadow: 0x8eaed8,
          pawDeepShadow: 0x56729c,
          pawRim: 0x93c5fd,
          earInnerCore: 0xf1d4e5,
          earInnerShadow: 0xa48da8,
          earInnerDeepShadow: 0x6e5e78,
          earInnerRim: 0xe0f2fe,
          collarCore: 0xf97316,
          collarShadow: 0xc2410c,
          collarDeepShadow: 0x7c2d12,
          collarRim: 0xfde68a,
          bellCore: 0xfef08a,
          bellShadow: 0xf59e0b,
          bellDeepShadow: 0xb45309,
          bellRim: 0xffffff,
          eyeIrisTop: 0x1e3a8a,
          eyeIrisBot: 0x38bdf8,
          eyeLiner: 0x0f172a,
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
          furShadow: 0x98b9e6,
          furDeepShadow: 0x4e6c9c,
          furRim: 0x7dd3fc,
          rimStrength: 0.68,
          bellyCore: 0xf8fafc,
          bellyShadow: 0xbad6f7,
          bellyDeepShadow: 0x6483b5,
          bellyRim: 0xe0f2fe,
          pawCore: 0xeff6ff,
          pawShadow: 0x8eb4e3,
          pawDeepShadow: 0x4d6d9e,
          pawRim: 0x7dd3fc,
          earInnerCore: 0xe9d5ff,
          earInnerShadow: 0x9b82c4,
          earInnerDeepShadow: 0x5c4b82,
          earInnerRim: 0xe0f2fe,
          collarCore: 0xfb923c,
          collarShadow: 0xea580c,
          collarDeepShadow: 0x9a3412,
          collarRim: 0xfde68a,
          bellCore: 0xfef08a,
          bellShadow: 0xf59e0b,
          bellDeepShadow: 0xb45309,
          bellRim: 0xffffff,
          eyeIrisTop: 0x1d4ed8,
          eyeIrisBot: 0x67e8f9,
          eyeLiner: 0x060914,
          nose: 0x0b1120,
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
   * 3-point sculptural porcelain-white glowing shader: depthWrite=true and transparent=false
   * keeps internal geometry seams invisible while rendering sculpted key diffuse, underside
   * ambient occlusion, cool rim-bounce, satin fur specular, and soft-knee highlight rolloff.
   */
  _makeSpiritFoxMaterial(coreHex, shadowHex, deepShadowHex, rimHex, rimStrength = 0.62) {
    const T = THREE;
    const mat = new T.ShaderMaterial({
      uniforms: {
        uCoreColor: { value: new T.Color(coreHex) },
        uShadowColor: { value: new T.Color(shadowHex) },
        uDeepShadowColor: { value: new T.Color(deepShadowHex) },
        uRimColor: { value: new T.Color(rimHex) },
        uRimStrength: { value: rimStrength },
        uTime: { value: 0 },
      },
      vertexShader: [
        "varying vec3 vNormalView;",
        "varying vec3 vNormalWorld;",
        "varying vec3 vViewPos;",
        "void main() {",
        "  vec4 mvPos = modelViewMatrix * vec4(position, 1.0);",
        "  vViewPos = -mvPos.xyz;",
        "  vNormalView = normalize(normalMatrix * normal);",
        "  vNormalWorld = normalize(mat3(modelMatrix) * normal);",
        "  gl_Position = projectionMatrix * mvPos;",
        "}",
      ].join("\n"),
      fragmentShader: [
        "uniform vec3 uCoreColor;",
        "uniform vec3 uShadowColor;",
        "uniform vec3 uDeepShadowColor;",
        "uniform vec3 uRimColor;",
        "uniform float uRimStrength;",
        "uniform float uTime;",
        "varying vec3 vNormalView;",
        "varying vec3 vNormalWorld;",
        "varying vec3 vViewPos;",
        "void main() {",
        "  vec3 N = normalize(vNormalView);",
        "  vec3 NW = normalize(vNormalWorld);",
        "  vec3 V = normalize(vViewPos);",
        "  vec3 L1 = normalize(vec3(0.48, 0.76, 0.56));",
        "  vec3 L2 = normalize(vec3(-0.62, -0.32, -0.42));",
        "  float diff = smoothstep(0.06, 0.96, dot(N, L1) * 0.55 + 0.45);",
        "  float hemi = smoothstep(-0.75, 0.35, NW.y);",
        "  vec3 shadowTone = mix(uDeepShadowColor, uShadowColor, hemi);",
        "  vec3 bodyCol = mix(shadowTone, uCoreColor, diff);",
        "  float bounce = max(dot(N, L2), 0.0);",
        "  bodyCol += uRimColor * bounce * 0.24;",
        "  vec3 H = normalize(L1 + V);",
        "  float spec = pow(max(dot(N, H), 0.0), 22.0) * 0.20;",
        "  bodyCol += vec3(spec);",
        "  float ndotv = clamp(abs(dot(N, V)), 0.0, 1.0);",
        "  float fresnel = pow(1.0 - ndotv, 2.55);",
        "  float breath = 0.97 + 0.03 * sin(uTime * 2.1 + NW.y * 2.4);",
        "  vec3 col = bodyCol * breath + uRimColor * fresnel * uRimStrength;",
        "  float maxC = max(col.r, max(col.g, col.b));",
        "  if (maxC > 0.96) {",
        "    float soft = 0.96 + (maxC - 0.96) / (1.0 + (maxC - 0.96) * 2.2);",
        "    col *= soft / maxC;",
        "  }",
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

  _makeEyeIrisMaterial(topHex, botHex, furHex = 0xffffff) {
    const T = THREE;
    const mat = new T.ShaderMaterial({
      uniforms: {
        uTopColor: { value: new T.Color(topHex) },
        uBotColor: { value: new T.Color(botHex) },
        uFurColor: { value: new T.Color(furHex) },
        uGaze: { value: new T.Vector2(0, 0) },
        uLidClose: { value: 0.0 },
        uLowerSquint: { value: 0.0 },
      },
      vertexShader: [
        "varying vec2 vLocalXY;",
        "varying vec3 vNormalView;",
        "varying vec3 vViewPos;",
        "void main() {",
        "  vLocalXY = position.xy / 0.056;",
        "  vec4 mvPos = modelViewMatrix * vec4(position, 1.0);",
        "  vViewPos = -mvPos.xyz;",
        "  vNormalView = normalize(normalMatrix * normal);",
        "  gl_Position = projectionMatrix * mvPos;",
        "}",
      ].join("\n"),
      fragmentShader: [
        "uniform vec3 uTopColor;",
        "uniform vec3 uBotColor;",
        "uniform vec3 uFurColor;",
        "uniform vec2 uGaze;",
        "uniform float uLidClose;",
        "uniform float uLowerSquint;",
        "varying vec2 vLocalXY;",
        "varying vec3 vNormalView;",
        "varying vec3 vViewPos;",
        "void main() {",
        "  vec3 N = normalize(vNormalView);",
        "  vec3 V = normalize(vViewPos);",
        "  float vertMix = clamp(vLocalXY.y * 0.55 + 0.45, 0.0, 1.0);",
        "  vec3 irisCol = mix(uBotColor, uTopColor, smoothstep(0.04, 0.88, vertMix));",
        "  float lowerGlow = smoothstep(0.20, -0.82, vLocalXY.y);",
        "  irisCol += uBotColor * lowerGlow * 0.28;",
        "  float rimGlow = pow(1.0 - clamp(abs(dot(N, V)), 0.0, 1.0), 1.85);",
        "  irisCol += uBotColor * rimGlow * 0.25;",
        "  float pDist = length(vec2((vLocalXY.x - uGaze.x * 0.38) * 1.18, (vLocalXY.y - uGaze.y * 0.36) * 0.86));",
        "  float pupilMask = 1.0 - smoothstep(0.24, 0.40, pDist);",
        "  vec3 col = mix(irisCol, vec3(0.022, 0.030, 0.075), pupilMask);",
        "  float upperLidShadow = smoothstep(0.25, 0.86, vLocalXY.y);",
        "  col *= (1.0 - upperLidShadow * 0.26);",
        "  // Seamless curved upper & lower eyelid closure mask",
        "  float lidCurve = 1.08 - uLidClose * 1.98 - (vLocalXY.x * vLocalXY.x) * 0.22;",
        "  float closedTop = smoothstep(lidCurve - 0.08, lidCurve + 0.08, vLocalXY.y);",
        "  float lowerCurve = -1.12 + uLowerSquint * 0.86 + (vLocalXY.x * vLocalXY.x) * 0.16;",
        "  float closedBot = 1.0 - smoothstep(lowerCurve - 0.08, lowerCurve + 0.08, vLocalXY.y);",
        "  float lidMask = clamp(max(closedTop, closedBot), 0.0, 1.0);",
        "  float lashEdge = smoothstep(lidCurve - 0.14, lidCurve - 0.03, vLocalXY.y) * (1.0 - closedTop);",
        "  col = mix(col, vec3(0.05, 0.07, 0.14), lashEdge * clamp(uLidClose * 2.2, 0.0, 1.0));",
        "  col = mix(col, uFurColor * 0.94, lidMask);",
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
      this._buildActivityObjects();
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

      // Subtle orbital socket hollow + gentle brow ridge for eye expression & shading
      const eyeDistSq = Math.pow(Math.abs(x) - 0.162, 2) + Math.pow(y - 0.068, 2) + Math.pow(z - 0.386, 2);
      if (eyeDistSq < 0.015) {
        const soc = Math.exp(-eyeDistSq / 0.0042);
        z -= soc * 0.016;
      }
      const browDistSq = Math.pow(Math.abs(x) - 0.158, 2) + Math.pow(y - 0.128, 2) + Math.pow(z - 0.368, 2);
      if (browDistSq < 0.016) {
        const br = Math.exp(-browDistSq / 0.0050);
        z += br * 0.014;
        y += br * 0.010;
      }

      pos.setXYZ(i, x, y, z);
    }
    pos.needsUpdate = true;
    geo.computeVertexNormals();
    return geo;
  },

  /**
   * Builds a smooth tapered lofted limb segment (thigh/upper-arm or shin/forearm)
   * with hemispherical joint caps so knee/elbow & ankle joints bend with zero gaps.
   */
  _createSculptedLimbSegmentGeometry(topRx, topRz, botRx, botRz, length, bendZ = 0) {
    const T = THREE;
    const radialSegs = 16;
    const positions = [];
    const indices = [];

    const specs = [];
    // Smooth hemispherical top cap (pole down to equator y=0, zero pinch)
    for (const ang of [0.12, Math.PI * 0.22, Math.PI * 0.36]) {
      const s = Math.sin(ang);
      const c = Math.cos(ang);
      specs.push({ y: c * topRx * 0.72, rx: topRx * s, rz: topRz * s, zOff: 0 });
    }
    // Smooth organic tapered body rings
    const bodyRings = 7;
    for (let i = 0; i <= bodyRings; i++) {
      const m = i / bodyRings;
      const swell = Math.sin(m * Math.PI) * 0.08;
      specs.push({
        y: -m * length,
        rx: topRx + (botRx - topRx) * m + Math.min(topRx, botRx) * swell,
        rz: topRz + (botRz - topRz) * m + Math.min(topRz, botRz) * swell,
        zOff: Math.sin(m * Math.PI * 0.5) * bendZ,
      });
    }
    // Smooth hemispherical bottom cap matching knee/ankle sphere
    for (const ang of [Math.PI * 0.14, Math.PI * 0.28, Math.PI * 0.46]) {
      const c = Math.cos(ang);
      const s = Math.sin(ang);
      specs.push({ y: -length - s * botRx * 0.72, rx: botRx * c, rz: botRz * c, zOff: bendZ });
    }

    for (let r = 0; r < specs.length; r++) {
      const sp = specs[r];
      for (let s = 0; s <= radialSegs; s++) {
        const th = (s / radialSegs) * Math.PI * 2;
        positions.push(Math.cos(th) * sp.rx, sp.y, sp.zOff + Math.sin(th) * sp.rz);
      }
    }

    const rowLen = radialSegs + 1;
    for (let r = 0; r < specs.length - 1; r++) {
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
   * Builds a stubbier, cuddly 3-joint articulated fox leg (hipPivot -> upper -> kneePivot -> lower -> anklePivot -> pawMesh).
   */
  _createArticulatedLeg(isFront, sideSign, furMat, pawMat, glowTex, p) {
    const T = THREE;
    const hipPivot = new T.Group();
    hipPivot.position.set(
      sideSign * (isFront ? 0.145 : 0.155),
      -0.095,
      isFront ? 0.22 : -0.24
    );

    const upperLen = isFront ? 0.165 : 0.175;
    const upperBend = isFront ? -0.018 : 0.032;
    const upperGeo = isFront
      ? this._createSculptedLimbSegmentGeometry(0.105, 0.112, 0.066, 0.068, upperLen, upperBend)
      : this._createSculptedLimbSegmentGeometry(0.125, 0.142, 0.070, 0.074, upperLen, upperBend);
    const upperMesh = new T.Mesh(upperGeo, furMat);
    hipPivot.add(upperMesh);

    const kneePivot = new T.Group();
    kneePivot.position.set(0, -upperLen, upperBend);
    hipPivot.add(kneePivot);

    const lowerLen = isFront ? 0.145 : 0.155;
    const lowerBend = isFront ? 0.016 : -0.036;
    const lowerGeo = isFront
      ? this._createSculptedLimbSegmentGeometry(0.066, 0.068, 0.048, 0.052, lowerLen, lowerBend)
      : this._createSculptedLimbSegmentGeometry(0.070, 0.074, 0.050, 0.054, lowerLen, lowerBend);
    const lowerMesh = new T.Mesh(lowerGeo, furMat);
    kneePivot.add(lowerMesh);

    const anklePivot = new T.Group();
    anklePivot.position.set(0, -lowerLen, lowerBend);
    kneePivot.add(anklePivot);

    const pawMesh = new T.Mesh(new T.SphereGeometry(0.056, 16, 12), pawMat);
    pawMesh.scale.set(1.02, 0.72, 1.42);
    pawMesh.position.set(0, -0.012, 0.032);
    anklePivot.add(pawMesh);

    const wisp = new T.Sprite(
      new T.SpriteMaterial({
        map: glowTex,
        color: p.trailA,
        transparent: true,
        opacity: p.blendAdditive ? 0.18 : 0.08,
        blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
        depthWrite: false,
      })
    );
    wisp.scale.set(0.22, 0.22, 1);
    wisp.position.set(0, -0.032, 0.038);
    anklePivot.add(wisp);

    return {
      pivot: hipPivot,
      hipPivot,
      kneePivot,
      anklePivot,
      upperMesh,
      lowerMesh,
      pawMesh,
      wisp,
      isFront,
      sideSign,
      curHipX: 0,
      curHipZ: 0,
      curKneeX: 0,
      curAnkleX: 0,
    };
  },

  /**
   * Builds a sleek stylized spirit-fox eye seated flush into the orbital contour:
   * sculpted almond liner + delicate outer lash wing + luminous shader iris + dual catchlights +
   * flush contoured upperLid hood + happy ^ ^ smile arc + softly nestled brow highlight.
   */
  _buildExpressiveEye(xSign, furMat, linerMat, irisMat, glintMat) {
    const T = THREE;
    const grp = new T.Group();
    grp.position.set(xSign * 0.162, 0.068, 0.386);
    grp.rotation.order = "YXZ";
    grp.rotation.y = xSign * 0.62;
    grp.rotation.x = -0.14;
    grp.rotation.z = -xSign * 0.08;

    const liner = new T.Mesh(new T.SphereGeometry(0.064, 22, 16), linerMat);
    liner.scale.set(1.06, 1.14, 0.26);

    const lashWing = new T.Mesh(new T.SphereGeometry(0.022, 12, 8), linerMat);
    lashWing.scale.set(1.45, 0.34, 0.36);
    lashWing.position.set(xSign * 0.056, 0.038, 0.004);
    lashWing.rotation.z = xSign * 0.42;

    const iris = new T.Mesh(new T.SphereGeometry(0.056, 22, 16), irisMat);
    iris.scale.set(0.98, 1.08, 0.28);
    iris.position.set(0, -0.002, 0.005);

    const glintA = new T.Mesh(new T.SphereGeometry(0.017, 10, 8), glintMat);
    glintA.scale.set(1.05, 1.05, 0.42);
    glintA.position.set(xSign * -0.016, 0.020, 0.022);
    const glintB = new T.Mesh(new T.SphereGeometry(0.008, 8, 8), glintMat);
    glintB.scale.set(1.0, 1.0, 0.42);
    glintB.position.set(xSign * 0.016, -0.016, 0.021);

    // Flush-seated contoured eyelid rim that tucks cleanly into the upper socket when open
    const lidPivot = new T.Group();
    lidPivot.position.set(0, 0.044, 0.006);
    const upperLid = new T.Mesh(
      new T.SphereGeometry(0.064, 20, 12, 0, Math.PI * 2, 0, Math.PI * 0.44),
      furMat
    );
    upperLid.scale.set(1.09, 0.34, 0.29);
    lidPivot.add(upperLid);
    lidPivot.rotation.x = -0.18;

    const happyArc = new T.Mesh(
      new T.TorusGeometry(0.044, 0.0082, 10, 20, Math.PI * 0.86),
      linerMat
    );
    happyArc.rotation.z = Math.PI * 0.07;
    happyArc.position.set(0, -0.004, 0.025);
    happyArc.scale.set(1.04, 0.001, 0.72);
    happyArc.visible = false;

    const brow = new T.Mesh(new T.SphereGeometry(0.024, 14, 10), furMat);
    brow.scale.set(1.55, 0.24, 0.34);
    brow.position.set(0, 0.078, 0.004);
    brow.rotation.z = xSign * 0.06;

    grp.add(liner, lashWing, iris, glintA, glintB, lidPivot, happyArc, brow);
    return {
      grp,
      liner,
      lashWing,
      iris,
      glintA,
      glintB,
      lidPivot,
      upperLid,
      happyArc,
      brow,
      curLidClose: 0,
      curBrowY: 0.078,
      curBrowZ: xSign * 0.06,
      curHappyScale: 0,
      xSign,
    };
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

  _updateTailGeometry(t, speed, wagPhase, sitBlend = 0, chaseBlend = 0) {
    const meta = this._tailMeta;
    if (!meta || !meta.geo) return;
    const { ringCount, radialSegs, geo } = meta;
    const pos = geo.attributes.position;
    const totalLen = 1.18;
    const rowLen = radialSegs + 1;

    let lastCenterX = 0;
    let lastCenterY = 0;
    let lastCenterZ = -totalLen;

    const sb = Math.max(0, Math.min(1, sitBlend));
    const cb = Math.max(0, Math.min(1, chaseBlend));
    const freeBlend = Math.max(0, 1 - sb);

    for (let r = 0; r < ringCount; r++) {
      const u = r / (ringCount - 1); // 0 root -> 1 wisp tip
      // Plush brush fox-tail silhouette: swells smoothly in mid-tail, tapers to fine wisp tip
      const radProfile = Math.sin(Math.pow(u, 0.72) * Math.PI) * 0.255 + (1 - u) * 0.085;
      const rad = r === ringCount - 1 ? 0.008 : Math.max(0.015, radProfile);

      const ampBoost = 0.24 + Math.min(0.14, speed * 0.03) + cb * 0.18;
      const waveAmp = 0.06 + u * u * ampBoost * (1 - sb * 0.35);
      const sitCurl = sb * u * u * 0.48;
      const chaseCurve = cb * u * 0.56;
      const cx = Math.sin(wagPhase - u * 3.1) * waveAmp + sitCurl + chaseCurve;
      const sitY = Math.sin(u * Math.PI * 0.85) * 0.14 - u * 0.10;
      const freeY = Math.sin(u * Math.PI * 0.9) * 0.26 + Math.cos(t * 2.2 - u * 2.8) * (0.04 * u);
      const loftY = freeY * freeBlend + sitY * sb;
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

  /**
   * Builds a snug warm coral-amber neck collar with gold trim and swaying spirit bell.
   */
  _buildCollar(collarMat, bellMat, linerMat, glowTex, p) {
    const T = THREE;
    const collarGroup = new T.Group();
    collarGroup.position.set(0, 0.265, 0.48);

    const collarBand = new T.Mesh(new T.TorusGeometry(0.228, 0.036, 16, 36), collarMat);
    collarBand.rotation.x = -1.00;
    collarGroup.add(collarBand);

    const collarTrim = new T.Mesh(new T.TorusGeometry(0.244, 0.0085, 10, 36), bellMat);
    collarTrim.rotation.x = -1.00;
    collarGroup.add(collarTrim);

    const collarBellPivot = new T.Group();
    collarBellPivot.position.set(0, -0.139, 0.217);
    collarGroup.add(collarBellPivot);

    const bellLink = new T.Mesh(new T.TorusGeometry(0.017, 0.005, 8, 16), bellMat);
    bellLink.position.set(0, -0.010, 0.004);
    collarBellPivot.add(bellLink);

    const collarBell = new T.Mesh(new T.SphereGeometry(0.050, 16, 14), bellMat);
    collarBell.position.set(0, -0.044, 0.012);
    collarBellPivot.add(collarBell);

    const bellSlit = new T.Mesh(new T.SphereGeometry(0.014, 10, 8), linerMat);
    bellSlit.scale.set(1.5, 0.55, 0.65);
    bellSlit.position.set(0, -0.068, 0.042);
    collarBellPivot.add(bellSlit);

    const bellGlow = new T.Sprite(
      new T.SpriteMaterial({
        map: glowTex,
        color: p.bellCore,
        transparent: true,
        opacity: p.blendAdditive ? 0.55 : 0.30,
        blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
        depthWrite: false,
      })
    );
    bellGlow.scale.set(0.32, 0.32, 1);
    bellGlow.position.set(0, -0.044, 0.02);
    collarBellPivot.add(bellGlow);

    return { collarGroup, collarBand, collarTrim, collarBellPivot, collarBell, bellGlow };
  },

  _buildFoxRig() {
    const T = THREE;
    const p = this._getThemePalette();
    const glowTex = this._createGlowTexture();
    const root = new T.Group();
    const body = new T.Group();
    root.add(body);

    const furMat = this._makeSpiritFoxMaterial(p.furCore, p.furShadow, p.furDeepShadow, p.furRim, p.rimStrength);
    const bellyMat = this._makeSpiritFoxMaterial(p.bellyCore, p.bellyShadow, p.bellyDeepShadow, p.bellyRim, p.rimStrength * 0.9);
    const pawMat = this._makeSpiritFoxMaterial(p.pawCore, p.pawShadow, p.pawDeepShadow, p.pawRim, p.rimStrength * 0.85);
    const earInnerMat = this._makeSpiritFoxMaterial(p.earInnerCore, p.earInnerShadow, p.earInnerDeepShadow, p.earInnerRim, p.rimStrength * 0.72);
    const collarMat = this._makeSpiritFoxMaterial(p.collarCore, p.collarShadow, p.collarDeepShadow, p.collarRim, 0.45);
    const bellMat = this._makeSpiritFoxMaterial(p.bellCore, p.bellShadow, p.bellDeepShadow, p.bellRim, 0.55);

    const noseMat = new T.MeshBasicMaterial({ color: p.nose });
    const linerMat = new T.MeshBasicMaterial({ color: p.eyeLiner });
    const irisMat = this._makeEyeIrisMaterial(p.eyeIrisTop, p.eyeIrisBot, p.furCore);
    const glintMat = new T.MeshBasicMaterial({ color: p.glint });

    // Soft outer luminous halo framing the white spirit fox
    const auraSprite = new T.Sprite(
      new T.SpriteMaterial({
        map: glowTex,
        color: p.auraTint,
        transparent: true,
        opacity: p.blendAdditive ? 0.50 : 0.30,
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

    // Delicate underbelly spirit aura (kept compact so articulated legs stay clearly visible)
    const lowerMist = new T.Sprite(
      new T.SpriteMaterial({
        map: glowTex,
        color: p.mistTint,
        transparent: true,
        opacity: p.blendAdditive ? 0.16 : 0.10,
        blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
        depthWrite: false,
      })
    );
    lowerMist.scale.set(1.15, 0.52, 1);
    lowerMist.position.set(0, -0.14, 0.02);
    torsoGroup.add(lowerMist);

    // 2. Unified Sculpted Head + Muzzle + Ears + Expressive Multi-Layered Eyes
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
    eyesGroup.position.set(0, 0, 0);
    head.add(eyesGroup);

    const eyeL = this._buildExpressiveEye(-1, furMat, linerMat, irisMat, glintMat);
    const eyeR = this._buildExpressiveEye(1, furMat, linerMat, irisMat, glintMat);
    eyesGroup.add(eyeL.grp, eyeR.grp);

    // 3. Fully Articulated 3-Joint Spirit-Fox Legs (shoulder/hip -> knee/elbow -> ankle -> paw)
    const legFL = this._createArticulatedLeg(true, -1, furMat, pawMat, glowTex, p);
    const legFR = this._createArticulatedLeg(true, 1, furMat, pawMat, glowTex, p);
    const legBL = this._createArticulatedLeg(false, -1, furMat, pawMat, glowTex, p);
    const legBR = this._createArticulatedLeg(false, 1, furMat, pawMat, glowTex, p);
    body.add(legFL.hipPivot, legFR.hipPivot, legBL.hipPivot, legBR.hipPivot);

    // 3b. Cozy Coral-Amber Neck Collar & Gold Spirit Bell
    const collar = this._buildCollar(collarMat, bellMat, linerMat, glowTex, p);
    body.add(collar.collarGroup);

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
        opacity: p.blendAdditive ? 0.80 : 0.50,
        blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
        depthWrite: false,
      })
    );
    tailTipGlow.scale.set(1.06, 1.06, 1);
    tailTipMarker.add(tailTipGlow);

    // 5. Subtle floating luminous spirit motes
    const motes = [];
    for (let i = 0; i < 6; i++) {
      const mote = new T.Sprite(
        new T.SpriteMaterial({
          map: glowTex,
          color: i % 2 === 0 ? p.trailA : p.trailB,
          transparent: true,
          opacity: 0.65,
          blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
          depthWrite: false,
        })
      );
      const sz = 0.17 + (i % 3) * 0.05;
      mote.scale.set(sz, sz, 1);
      root.add(mote);
      motes.push({ sprite: mote, phase: (i / 6) * Math.PI * 2, radius: 0.88 + (i % 2) * 0.24, yOff: (i % 3 - 1) * 0.18 });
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
      collarGroup: collar.collarGroup,
      collarBand: collar.collarBand,
      collarTrim: collar.collarTrim,
      collarBellPivot: collar.collarBellPivot,
      collarBell: collar.collarBell,
      bellGlow: collar.bellGlow,
      motes,
      hitMeshes: [
        torsoMesh, cranium, tailMesh, collar.collarBand, collar.collarBell,
        legFL.upperMesh, legFL.lowerMesh, legFL.pawMesh,
        legFR.upperMesh, legFR.lowerMesh, legFR.pawMesh,
        legBL.upperMesh, legBL.lowerMesh, legBL.pawMesh,
        legBR.upperMesh, legBR.lowerMesh, legBR.pawMesh,
      ],
      mats: { furMat, bellyMat, pawMat, earInnerMat, collarMat, bellMat, noseMat, linerMat, irisMat, glintMat },
    };
  },

  _buildActivityObjects() {
    const T = THREE;
    const glowTex = this._createGlowTexture();

    const ballMat = this._makeSpiritFoxMaterial(0xfef08a, 0xf97316, 0x9a3412, 0xffffff, 0.72);
    const ballMesh = new T.Mesh(new T.SphereGeometry(0.195, 22, 18), ballMat);
    ballMesh.visible = false;
    const ballGlow = new T.Sprite(
      new T.SpriteMaterial({
        map: glowTex,
        color: 0xfb923c,
        transparent: true,
        opacity: 0.78,
        blending: T.AdditiveBlending,
        depthWrite: false,
      })
    );
    ballGlow.scale.set(0.86, 0.86, 1);
    ballMesh.add(ballGlow);
    this._scene.add(ballMesh);
    this._toyBall.mesh = ballMesh;
    this._toyBall.glow = ballGlow;

    const flyMat = this._makePropGlowMaterial(0xffffff, 0xfbbf24, 0.96);
    const flyMesh = new T.Mesh(new T.SphereGeometry(0.068, 14, 12), flyMat);
    flyMesh.visible = false;
    const flyGlow = new T.Sprite(
      new T.SpriteMaterial({
        map: glowTex,
        color: 0xfde047,
        transparent: true,
        opacity: 0.85,
        blending: T.AdditiveBlending,
        depthWrite: false,
      })
    );
    flyGlow.scale.set(0.56, 0.56, 1);
    flyMesh.add(flyGlow);
    this._scene.add(flyMesh);
    this._firefly.mesh = flyMesh;
    this._firefly.glow = flyGlow;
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
    const { mats, auraSprite, tailTipGlow, lowerMist, bellGlow, legFL, legFR, legBL, legBR } = this._rig;
    const updateMat = (mat, coreHex, shadowHex, deepHex, rimHex, rimStr) => {
      if (!mat?.uniforms) return;
      mat.uniforms.uCoreColor.value.setHex(coreHex);
      if (mat.uniforms.uShadowColor) mat.uniforms.uShadowColor.value.setHex(shadowHex);
      if (mat.uniforms.uDeepShadowColor) mat.uniforms.uDeepShadowColor.value.setHex(deepHex);
      mat.uniforms.uRimColor.value.setHex(rimHex);
      if (mat.uniforms.uRimStrength) mat.uniforms.uRimStrength.value = rimStr;
    };
    updateMat(mats.furMat, p.furCore, p.furShadow, p.furDeepShadow, p.furRim, p.rimStrength);
    updateMat(mats.bellyMat, p.bellyCore, p.bellyShadow, p.bellyDeepShadow, p.bellyRim, p.rimStrength * 0.9);
    updateMat(mats.pawMat, p.pawCore, p.pawShadow, p.pawDeepShadow, p.pawRim, p.rimStrength * 0.85);
    updateMat(mats.earInnerMat, p.earInnerCore, p.earInnerShadow, p.earInnerDeepShadow, p.earInnerRim, p.rimStrength * 0.72);
    updateMat(mats.collarMat, p.collarCore, p.collarShadow, p.collarDeepShadow, p.collarRim, 0.45);
    updateMat(mats.bellMat, p.bellCore, p.bellShadow, p.bellDeepShadow, p.bellRim, 0.55);

    mats.noseMat.color.setHex(p.nose);
    if (mats.linerMat) mats.linerMat.color.setHex(p.eyeLiner);
    if (mats.irisMat?.uniforms) {
      mats.irisMat.uniforms.uTopColor.value.setHex(p.eyeIrisTop);
      mats.irisMat.uniforms.uBotColor.value.setHex(p.eyeIrisBot);
      if (mats.irisMat.uniforms.uFurColor) mats.irisMat.uniforms.uFurColor.value.setHex(p.furCore);
    }
    mats.glintMat.color.setHex(p.glint);

    if (auraSprite?.material) {
      auraSprite.material.color.setHex(p.auraTint);
      auraSprite.material.blending = p.blendAdditive ? THREE.AdditiveBlending : THREE.NormalBlending;
      auraSprite.material.opacity = p.blendAdditive ? 0.50 : 0.30;
    }
    if (lowerMist?.material) {
      lowerMist.material.color.setHex(p.mistTint);
      lowerMist.material.blending = p.blendAdditive ? THREE.AdditiveBlending : THREE.NormalBlending;
      lowerMist.material.opacity = p.blendAdditive ? 0.16 : 0.10;
    }
    if (tailTipGlow?.material) {
      tailTipGlow.material.color.setHex(p.trailA);
      tailTipGlow.material.blending = p.blendAdditive ? THREE.AdditiveBlending : THREE.NormalBlending;
      tailTipGlow.material.opacity = p.blendAdditive ? 0.80 : 0.50;
    }
    if (bellGlow?.material) {
      bellGlow.material.color.setHex(p.bellCore);
      bellGlow.material.blending = p.blendAdditive ? THREE.AdditiveBlending : THREE.NormalBlending;
      bellGlow.material.opacity = p.blendAdditive ? 0.55 : 0.30;
    }
    for (const leg of [legFL, legFR, legBL, legBR]) {
      if (leg?.wisp?.material) {
        leg.wisp.material.color.setHex(p.trailA);
        leg.wisp.material.blending = p.blendAdditive ? THREE.AdditiveBlending : THREE.NormalBlending;
        leg.wisp.material.opacity = p.blendAdditive ? 0.18 : 0.08;
      }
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
    this._facingDir = 1;
    this._currentPitch = 0;
    this._currentRoll = 0;
    this._smoothSpeed = 2.0;
    this._smoothDt = 0.0167;
    this._tailPhase = 0;
    this._moveBlend = 1;
    this._sitBlend = 0;
    this._stretchBlend = 0;
    this._curiousBlend = 0;
    this._chaseBlend = 0;
    this._dragBlend = 0;
    this._petBlend = 0;
    this._boopBlend = 0;
    this._smoothBodyY = 0;
    this._smoothBodyPitch = 0;
    this._hopArc = 0;
    this._hopScaleX = 1;
    this._hopScaleY = 1;
    this._hopPitch = 0;
    this._hopEarLag = 0;
    this._blinkAmount = 0;
    this._happyEyeBlend = 0;
    this._curiousEyeBlend = 0;
    this._surprisedEyeBlend = 0;
    this._sleepyEyeBlend = 0;
    this._gazeX = 0;
    this._gazeY = 0;
    this._earTwitchL = 0;
    this._earTwitchR = 0;
    this._dragTarget = { x: this.pos.x, y: this.pos.y };
    this._legDragSwayX = 0;
    this._legDragSwayY = 0;
    this._pounceCrouchBlend = 0;
    this._pounceLeapBlend = 0;
    this._napBlend = 0;
    this._zoomiesBlend = 0;
    this._collarBellSwayX = 0;
    this._collarBellSwayZ = 0;
    this._activity = "none";
    this._activityTimer = 0;
    this._autoActivityTimer = 11.0;
    this._thoughtTimer = 0;
    this._thoughtCooldown = 5.0;
    this._toyBall.active = false;
    if (this._toyBall.mesh) this._toyBall.mesh.visible = false;
    this._firefly.active = false;
    if (this._firefly.mesh) this._firefly.mesh.visible = false;
    if (this._thoughtEl) this._thoughtEl.classList.remove("is-visible");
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
    this._activity = "none";
    this._toyBall.active = false;
    if (this._toyBall.mesh) this._toyBall.mesh.visible = false;
    this._firefly.active = false;
    if (this._firefly.mesh) this._firefly.mesh.visible = false;
    this.setBusyAnim("");
    document.body.classList.remove("horace-3d-grabbing", "horace-3d-hover");
    if (this._stage) this._stage.classList.remove("is-active");
    if (this._emoteEl) this._emoteEl.classList.remove("is-visible");
    if (this._thoughtEl) this._thoughtEl.classList.remove("is-visible");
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
    if (!text || !this.active) return;
    if (!this._thoughtEl) this._thoughtEl = document.getElementById("horace3DThought");
    if (!this._thoughtTextEl) this._thoughtTextEl = document.getElementById("horace3DThoughtText");
    if (!this._thoughtEl || !this._thoughtTextEl) return;
    this._thoughtTextEl.textContent = String(text);
    this._thoughtTimer = 1.95;
    this._thoughtEl.classList.add("is-emote", "is-visible");
    this._positionThoughtBubble();
    if (this._emoteEl) this._emoteEl.classList.remove("is-visible");
  },

  hopToPoint(clientX, clientY) {
    if (!this.active || this.dragging) return;
    if (typeof clientX !== "number" || typeof clientY !== "number") return;
    const { halfW, halfH, w } = this._getFrustumHalfSize();
    const isNarrow = w <= 768;
    const minX = -(halfW - (isNarrow ? 0.55 : 0.95));
    const maxX = halfW - (isNarrow ? 0.55 : 0.95);
    const minY = -(halfH - (isNarrow ? 0.9 : 1.1));
    const maxY = halfH - (isNarrow ? 0.85 : 1.05);
    const pr = this._getPanelObstacleRect();
    let wp = this.screenToWorld(clientX, clientY);
    let safeX = Math.max(minX, Math.min(maxX, wp.x));
    let safeY = Math.max(minY, Math.min(maxY, wp.y));
    if (pr && pr.top > 120) {
      const sp = this.worldToScreen(safeX, safeY);
      if (sp.x >= pr.left - 44 && sp.x <= pr.right + 44 && sp.y >= pr.top - 52 && sp.y <= pr.bottom + 44) {
        const clampedY = Math.max(96, pr.top - 90);
        const adj = this.screenToWorld(clientX, clampedY);
        safeY = Math.max(minY, Math.min(maxY, adj.y));
      }
    }
    this._idlePaused = false;
    this._activity = "none";
    this.target.x = safeX;
    this.target.y = safeY;
    this._waypointTimer = 3.2;
    this.vel.y = Math.max(this.vel.y, 1.9);
    this.scaleSpring = { x: 0.92, y: 1.10, z: 0.94 };
    this._emitSparks(6, true);
  },

  reactBoop() {
    const now = Date.now();
    if (now - this._boopStreakResetAt > 2400) {
      this._boopStreak = 0;
    }
    this._boopStreak += 1;
    this._boopStreakResetAt = now;
    if (this._boopStreak >= 3) {
      this._boopStreak = 0;
      this.triggerZoomies();
      return;
    }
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

  _positionThoughtBubble() {
    if (!this._thoughtEl) return;
    const { w, h } = this._getFrustumHalfSize();
    const pr = this._getPanelObstacleRect();
    const sp = this.worldToScreen(this.pos.x, this.pos.y);
    const maxY = pr ? Math.max(120, pr.top - 16) : h - 100;
    const tx = Math.max(60, Math.min(w - 180, sp.x + 28));
    const ty = Math.max(84, Math.min(maxY, sp.y - 108));
    this._thoughtEl.style.left = `${Math.round(tx)}px`;
    this._thoughtEl.style.top = `${Math.round(ty)}px`;
  },

  showThought(categoryOrText = null, isRawText = false) {
    if (!this.active) return null;
    if (!this._thoughtEl) this._thoughtEl = document.getElementById("horace3DThought");
    if (!this._thoughtTextEl) this._thoughtTextEl = document.getElementById("horace3DThoughtText");
    if (!this._thoughtEl || !this._thoughtTextEl) return null;

    let text = "";
    if (isRawText && categoryOrText) {
      text = String(categoryOrText);
    } else {
      const hr = new Date().getHours();
      const period = hr < 12 ? "morning" : hr < 17 ? "afternoon" : hr < 21 ? "evening" : "night";
      const pools = this.THOUGHT_POOLS || {};
      let candidates;
      if (categoryOrText && pools[categoryOrText]) {
        candidates = pools[categoryOrText];
      } else {
        candidates = [...(pools.general || []), ...(pools[period] || [])];
      }
      const fresh = candidates.filter((t) => !this._recentThoughts.includes(t));
      const pickFrom = fresh.length > 0 ? fresh : candidates;
      text = pickFrom[Math.floor(Math.random() * pickFrom.length)] || "";
      if (text) {
        this._recentThoughts.push(text);
        if (this._recentThoughts.length > 6) this._recentThoughts.shift();
      }
    }
    if (!text) return null;
    this._thoughtTextEl.textContent = text;
    this._thoughtTimer = 4.6;
    this._thoughtCooldown = 14.0 + Math.random() * 6.0;
    this._thoughtEl.classList.remove("is-emote");
    this._positionThoughtBubble();
    this._thoughtEl.classList.add("is-visible");
    if (this._emoteEl) this._emoteEl.classList.remove("is-visible");
    return text;
  },

  tossBall(originX = null, originY = null) {
    if (!this.active) this.summon();
    const { halfW, halfH, w } = this._getFrustumHalfSize();
    const isNarrow = w <= 768;
    const startX = originX !== null ? originX : (this.pos.x >= 0 ? -Math.min(1.6, halfW * 0.45) : Math.min(1.6, halfW * 0.45));
    const startY = originY !== null ? originY : 0.4;
    const ball = this._toyBall;
    ball.active = true;
    ball.x = Math.max(-(halfW - 0.5), Math.min(halfW - 0.5, startX));
    ball.y = Math.max(-0.4, Math.min(halfH - 0.8, startY));
    ball.vx = (startX >= this.pos.x ? -1 : 1) * (isNarrow ? 2.2 : 3.4);
    ball.vy = 3.8 + Math.random() * 1.4;
    ball.life = 9.0;
    ball.catches = 0;
    ball.squash = 1.25;
    if (ball.mesh) {
      ball.mesh.position.set(ball.x, ball.y, 0.15);
      ball.mesh.visible = true;
    }
    this._activity = "chase_ball";
    this._activityTimer = 9.0;
    this._idlePaused = false;
    this._lastInteractAt = Date.now();
    this._emitSparks(8, true);
    this._showEmote("ball!");
    if (typeof App !== "undefined" && App.haptic) App.haptic("light");
    return ball;
  },

  triggerPounce(targetX = null, targetY = null) {
    if (!this.active) this.summon();
    const { halfW, halfH, w } = this._getFrustumHalfSize();
    const isNarrow = w <= 768;
    const pr = this._getPanelObstacleRect();
    let safeMinY = -halfH * 0.15;
    if (pr && pr.top > 140) {
      const wp = this.screenToWorld(w * 0.5, Math.max(120, pr.top - 96));
      safeMinY = Math.max(safeMinY, wp.y);
    }
    const maxY = halfH - (isNarrow ? 1.0 : 1.2);
    const fx = targetX !== null ? targetX : (this.pos.x >= 0 ? -1 : 1) * (0.7 + Math.random() * Math.max(0.4, halfW - 1.5));
    const fy = targetY !== null ? targetY : safeMinY + Math.random() * Math.max(0.4, maxY - safeMinY);

    const fly = this._firefly;
    fly.active = true;
    fly.baseX = Math.max(-(halfW - 0.7), Math.min(halfW - 0.7, fx));
    fly.baseY = Math.max(safeMinY, Math.min(maxY, fy));
    fly.x = fly.baseX;
    fly.y = fly.baseY;
    fly.phase = Math.random() * Math.PI * 2;
    fly.life = 2.6;
    if (fly.mesh) {
      fly.mesh.position.set(fly.x, fly.y, 0.2);
      fly.mesh.visible = true;
    }
    this._toyBall.active = false;
    if (this._toyBall.mesh) this._toyBall.mesh.visible = false;

    this._activity = "pounce_crouch";
    this._activityTimer = 0.44;
    this._idlePaused = false;
    this.target.x = fly.baseX;
    this.target.y = fly.baseY;
    this._lastInteractAt = Date.now();
    this._showEmote("...stalk");
    if (typeof App !== "undefined" && App.haptic) App.haptic("light");
    return fly;
  },

  triggerZoomies() {
    if (!this.active) this.summon();
    this._toyBall.active = false;
    if (this._toyBall.mesh) this._toyBall.mesh.visible = false;
    this._firefly.active = false;
    if (this._firefly.mesh) this._firefly.mesh.visible = false;
    this._activity = "zoomies";
    this._activityTimer = 2.4;
    this._idlePaused = false;
    this._emitSparks(14);
    this._showEmote("zoomies!");
    if (typeof App !== "undefined" && App.haptic) App.haptic("double");
  },

  isPointNearToy(clientX, clientY) {
    if (!this.active || !this._toyBall.active) return false;
    if (typeof clientX !== "number" || typeof clientY !== "number") return false;
    const sp = this.worldToScreen(this._toyBall.x, this._toyBall.y);
    return Math.hypot(clientX - sp.x, clientY - sp.y) <= 56;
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
        const newX = wp.x + this._downWorld.offX;
        const newY = wp.y + this._downWorld.offY;
        const { halfW, halfH, w } = this._getFrustumHalfSize();
        const padX = w <= 768 ? 0.55 : 0.8;
        const clampedX = Math.max(-(halfW - padX), Math.min(halfW - padX, newX));
        const clampedY = Math.max(-(halfH - 0.85), Math.min(halfH - 0.85, newY));
        this._dragTarget.x = clampedX;
        this._dragTarget.y = clampedY;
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
      if (this.isPointNearToy(e.clientX, e.clientY)) {
        this._lastInteractAt = Date.now();
        const ball = this._toyBall;
        ball.vx = (ball.x >= 0 ? -1 : 1) * (3.2 + Math.random() * 1.4);
        ball.vy = 4.2 + Math.random() * 1.2;
        ball.squash = 1.28;
        ball.life = Math.max(ball.life, 6.0);
        this._activity = "chase_ball";
        this._emitSparks(8, true);
        this._showEmote("boing!");
        if (typeof App !== "undefined" && App.haptic) App.haptic("light");
        if (e.cancelable) e.preventDefault();
        return;
      }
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
      this._dragTarget = { x: this.pos.x, y: this.pos.y };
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

    if (this._thoughtTimer > 0) {
      this._thoughtTimer = Math.max(0, this._thoughtTimer - dt);
      this._positionThoughtBubble();
      if (this._thoughtTimer <= 0 && this._thoughtEl) {
        this._thoughtEl.classList.remove("is-visible", "is-emote");
      }
    } else if (this._thoughtCooldown > 0) {
      this._thoughtCooldown = Math.max(0, this._thoughtCooldown - dt);
    } else if (this._summonAge > 2.2 && !this.dragging && this.mood !== "thinking" && !this.busyAnim) {
      const cat = this._activity === "chase_ball" ? "ball" : (this._idlePaused && this._idleAnim === "nap") ? "nap" : null;
      this.showThought(cat);
    }

    const scRate = 1 - Math.exp(-12 * dt);
    this.scaleSpring.x += (1 - this.scaleSpring.x) * scRate;
    this.scaleSpring.y += (1 - this.scaleSpring.y) * scRate;
    this.scaleSpring.z += (1 - this.scaleSpring.z) * scRate;

    const { halfW, halfH, w } = this._getFrustumHalfSize();
    const isNarrow = w <= 768;
    const minX = -(halfW - (isNarrow ? 0.55 : 0.95));
    const maxX = halfW - (isNarrow ? 0.55 : 0.95);
    const minY = -(halfH - (isNarrow ? 0.9 : 1.1));
    const maxY = halfH - (isNarrow ? 0.85 : 1.05);
    const pr = this._getPanelObstacleRect();
    let ballFloorY = minY;
    if (pr && pr.top > 130) {
      const panelTopW = this.screenToWorld(w * 0.5, pr.top - 26);
      ballFloorY = Math.max(minY, Math.min(maxY - 0.8, panelTopW.y));
    }

    // Step bouncy 3D Spirit Ball
    if (this._toyBall.active) {
      const ball = this._toyBall;
      ball.life -= dt;
      ball.vy -= 7.2 * dt;
      ball.x += ball.vx * dt;
      ball.y += ball.vy * dt;
      if (ball.x < minX) {
        ball.x = minX;
        ball.vx = Math.abs(ball.vx) * 0.84;
        ball.squash = 1.2;
      } else if (ball.x > maxX) {
        ball.x = maxX;
        ball.vx = -Math.abs(ball.vx) * 0.84;
        ball.squash = 1.2;
      }
      if (ball.y < ballFloorY) {
        ball.y = ballFloorY;
        ball.vy = Math.max(2.6, Math.abs(ball.vy) * 0.78);
        ball.squash = 1.24;
      } else if (ball.y > maxY) {
        ball.y = maxY;
        ball.vy = -Math.abs(ball.vy) * 0.72;
      }
      ball.squash += (1 - ball.squash) * (1 - Math.exp(-14 * dt));
      if (ball.mesh) {
        ball.mesh.position.set(ball.x, ball.y, 0.15);
        ball.mesh.scale.set(ball.squash, 2 - ball.squash, ball.squash);
      }
      if (Math.hypot(ball.x - this.pos.x, ball.y - this.pos.y) < 0.72 && !this.dragging) {
        ball.catches += 1;
        ball.vx = (ball.x >= 0 ? -1 : 1) * (2.6 + Math.random() * 1.4);
        ball.vy = 3.8 + Math.random() * 1.2;
        ball.squash = 1.32;
        this._boopTimer = 0.55;
        this.scaleSpring = { x: 1.12, y: 0.90, z: 1.08 };
        this._emitSparks(10);
        this._showEmote(ball.catches >= 3 ? "caught!" : "bat!");
        if (ball.catches >= 3 || ball.life <= 0) {
          ball.active = false;
          if (ball.mesh) ball.mesh.visible = false;
          this._activity = "none";
          if (this._thoughtCooldown < 4) this.showThought("ball");
        }
      } else if (ball.life <= 0) {
        ball.active = false;
        if (ball.mesh) ball.mesh.visible = false;
        if (this._activity === "chase_ball") this._activity = "none";
      }
    }

    // Step glowing Spirit Firefly & Pounce sequence
    if (this._firefly.active) {
      const fly = this._firefly;
      fly.life -= dt;
      fly.phase += dt * 4.5;
      fly.x = fly.baseX + Math.sin(fly.phase) * 0.24;
      fly.y = fly.baseY + Math.sin(fly.phase * 2) * 0.14;
      if (fly.mesh) {
        fly.mesh.position.set(fly.x, fly.y, 0.22);
      }
      if (this._activity === "pounce_crouch") {
        this._activityTimer -= dt;
        this.target.x = fly.x;
        this.target.y = fly.y;
        if (this._activityTimer <= 0) {
          this._activity = "pounce_leap";
          this._activityTimer = 0.52;
          const dx = fly.x - this.pos.x;
          const dy = fly.y - this.pos.y;
          const leapT = 0.45;
          this.vel.x = Math.max(-9.5, Math.min(9.5, dx / leapT));
          this.vel.y = Math.max(-7.5, Math.min(9.5, dy / leapT + 2.4));
          this.scaleSpring = { x: 0.88, y: 1.18, z: 0.94 };
          this._showEmote("pounce!");
        }
      } else if (this._activity === "pounce_leap") {
        this._activityTimer -= dt;
        const hitFly = Math.hypot(fly.x - this.pos.x, fly.y - this.pos.y) < 0.78;
        if (hitFly || this._activityTimer <= 0) {
          fly.active = false;
          if (fly.mesh) fly.mesh.visible = false;
          this._activity = "none";
          this._boopTimer = 0.72;
          this.vel.x *= 0.35;
          this.vel.y = 1.4;
          this.scaleSpring = { x: 1.18, y: 0.86, z: 1.12 };
          this._emitSparks(14);
          this._showEmote("gotcha!");
          if (Math.random() < 0.75) this.showThought("pounce");
        }
      } else if (fly.life <= 0) {
        fly.active = false;
        if (fly.mesh) fly.mesh.visible = false;
      }
    }

    if (this._activity === "zoomies") {
      this._activityTimer -= dt;
      this.target.x = Math.sin(this._t * 3.1) * Math.max(0.9, halfW * 0.62);
      this.target.y = Math.max(ballFloorY + 0.25, Math.min(maxY - 0.2, 0.5 + Math.sin(this._t * 6.2) * 0.55));
      if (this._activityTimer <= 0) {
        this._activity = "none";
        this._pickRoamWaypoint(true);
      }
    } else if (this._activity === "none" && !this.dragging && !this.busyAnim && this.mood === "idle") {
      this._autoActivityTimer -= dt;
      if (this._autoActivityTimer <= 0) {
        this._autoActivityTimer = 14.0 + Math.random() * 8.0;
        if (this._summonAge > 3.5 && Math.random() < 0.6) {
          this.triggerPounce();
        }
      }
    }

    if (this.dragging) {
      const dragFollow = 1 - Math.exp(-28 * dt);
      const prevX = this.pos.x;
      const prevY = this.pos.y;
      this.pos.x += (this._dragTarget.x - this.pos.x) * dragFollow;
      this.pos.y += (this._dragTarget.y - this.pos.y) * dragFollow;
      const instVx = (this.pos.x - prevX) / Math.max(0.008, dt);
      const instVy = (this.pos.y - prevY) / Math.max(0.008, dt);
      const velSmooth = 1 - Math.exp(-18 * dt);
      this._dragVel.x += (instVx - this._dragVel.x) * velSmooth;
      this._dragVel.y += (instVy - this._dragVel.y) * velSmooth;
      this.vel.x = this._dragVel.x * 0.35;
      this.vel.y = this._dragVel.y * 0.35;
    } else {
      if (this._activity === "chase_ball" && this._toyBall.active) {
        this.target.x = this._toyBall.x;
        this.target.y = Math.max(ballFloorY, this._toyBall.y);
      } else if (this._activity === "pounce_crouch" && this._firefly.active) {
        // Hold crouch steady while eyeing the firefly
        this.vel.x *= Math.exp(-10 * dt);
        this.vel.y *= Math.exp(-10 * dt);
      } else if (this._activity === "none") {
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
      }

      if (pr && this._summonAge > 0.7) {
        const sp = this.worldToScreen(this.pos.x, this.pos.y);
        const pad = 72;
        if (sp.x >= pr.left - pad && sp.x <= pr.right + pad && sp.y >= pr.top - pad && sp.y <= pr.bottom + pad) {
          const pCx = (pr.left + pr.right) * 0.5;
          const pCy = (pr.top + pr.bottom) * 0.5;
          const pushDirX = sp.x >= pCx ? 1 : -1;
          const pushDirY = sp.y <= pCy ? 1 : -1;
          this.vel.y += pushDirY * 3.8 * dt;
          this.vel.x += pushDirX * 1.4 * dt;
          if (this._activity === "none" && sp.x >= pr.left - 34 && sp.x <= pr.right + 34 && sp.y >= pr.top - 34 && sp.y <= pr.bottom + 34) {
            this._idlePaused = false;
            this._pickRoamWaypoint(true);
          }
        }
      }

      if (this._activity === "pounce_leap") {
        this.vel.y -= 5.8 * dt;
      } else if (this._activity !== "pounce_crouch") {
        const distToTarget = Math.hypot(this.target.x - this.pos.x, this.target.y - this.pos.y);
        const arrive = this._idlePaused ? 0.28 : Math.min(1.0, distToTarget / 1.15);
        const boost = (this._activity === "chase_ball" || this._activity === "zoomies") ? 1.85 : 1.0;
        const steerStrength = (this._idlePaused ? 0.55 : (1.55 + 0.85 * arrive)) * boost;
        const ax = (this.target.x - this.pos.x) * steerStrength;
        const ay = (this.target.y - this.pos.y) * steerStrength;
        const damping = Math.exp(-(this._idlePaused ? 6.2 : (2.6 + (1 - arrive) * 2.8)) * dt);
        this.vel.x = (this.vel.x + ax * dt) * damping;
        this.vel.y = (this.vel.y + ay * dt) * damping;
      }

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

    const rawSpeed = this.dragging
      ? Math.hypot(this._dragVel.x, this._dragVel.y) * 0.45
      : Math.hypot(this.vel.x, this.vel.y);
    this._smoothSpeed += (rawSpeed - this._smoothSpeed) * (1 - Math.exp(-10 * dt));

    const movingTarget = !this.dragging && (this._smoothSpeed > 0.38 || this._activity === "chase_ball" || this._activity === "zoomies") && this._activity !== "pounce_crouch" ? 1 : 0;
    const isResting = !this.dragging && this._activity === "none" && movingTarget < 0.5 && this.mood === "idle" && !this.busyAnim && this._idlePaused;
    const bRate = 1 - Math.exp(-7.5 * dt);
    this._moveBlend += (movingTarget - this._moveBlend) * bRate;
    this._sitBlend += ((isResting && this._idleAnim === "sit" ? 1 : 0) - this._sitBlend) * bRate;
    this._stretchBlend += ((isResting && this._idleAnim === "stretch" ? 1 : 0) - this._stretchBlend) * bRate;
    this._curiousBlend += ((isResting && this._idleAnim === "curious" ? 1 : 0) - this._curiousBlend) * bRate;
    this._chaseBlend += ((isResting && this._idleAnim === "chase_tail" ? 1 : 0) - this._chaseBlend) * bRate;
    this._napBlend += ((isResting && this._idleAnim === "nap" ? 1 : 0) - this._napBlend) * bRate;
    this._pounceCrouchBlend += ((this._activity === "pounce_crouch" ? 1 : 0) - this._pounceCrouchBlend) * (1 - Math.exp(-14 * dt));
    this._pounceLeapBlend += ((this._activity === "pounce_leap" ? 1 : 0) - this._pounceLeapBlend) * (1 - Math.exp(-14 * dt));
    this._zoomiesBlend += ((this._activity === "zoomies" ? 1 : 0) - this._zoomiesBlend) * (1 - Math.exp(-10 * dt));
    this._dragBlend += ((this.dragging ? 1 : 0) - this._dragBlend) * (1 - Math.exp(-14 * dt));
    this._petBlend += ((this._petTimer > 0 ? 1 : 0) - this._petBlend) * (1 - Math.exp(-11 * dt));
    this._boopBlend += ((this._boopTimer > 0 ? 1 : 0) - this._boopBlend) * (1 - Math.exp(-14 * dt));

    this._blinkTimer -= dt;
    if (this._blinkTimer <= -0.18) {
      this._blinkTimer = 2.6 + Math.random() * 2.8;
    }
    const blinkTarget = this._blinkTimer < 0 ? Math.sin(Math.min(1, -this._blinkTimer / 0.18) * Math.PI) : 0;
    this._blinkAmount += (blinkTarget - this._blinkAmount) * (1 - Math.exp(-28 * dt));

    const happyTarget = (this._petTimer > 0 || this.mood === "happy" || this._boopTimer > 0) ? 1 : 0;
    const curiousEyeTarget = (this._idleAnim === "curious" && isResting) || this.busyAnim === "gears" || this.mood === "thinking" || this._activity === "pounce_crouch" ? 1 : 0;
    const surprisedEyeTarget = (this.hovered || this.dragging || this._flipTimer > 0 || this._activity === "pounce_leap" || this._activity === "chase_ball") ? 1 : 0;
    const sleepyEyeTarget = (this.mood === "offline" || this._napBlend > 0.35) ? 1 : 0;
    const eRate = 1 - Math.exp(-10 * dt);
    this._happyEyeBlend += (happyTarget - this._happyEyeBlend) * eRate;
    this._curiousEyeBlend += (curiousEyeTarget - this._curiousEyeBlend) * eRate;
    this._surprisedEyeBlend += (surprisedEyeTarget - this._surprisedEyeBlend) * eRate;
    this._sleepyEyeBlend += (sleepyEyeTarget - this._sleepyEyeBlend) * eRate;

    this._prancePhase += dt * (4.1 + Math.min(4.6, this._smoothSpeed * 1.18)) * (0.20 + 0.80 * this._moveBlend);
    const wagFreq = 2.1 + this._moveBlend * 1.8 + this._petBlend * 2.8 + this._chaseBlend * 1.8 + this._zoomiesBlend * 2.4;
    this._tailPhase += dt * wagFreq;

    // Smooth jumping / bounding locomotion cycle (anticipation crouch -> joyful airborne bound -> soft landing)
    const twoPi = Math.PI * 2;
    const hopU = (((this._prancePhase % twoPi) + twoPi) % twoPi) / twoPi;
    const hopAmp = Math.min(0.36, 0.16 + this._smoothSpeed * 0.045) * this._moveBlend;
    let hopArcTarget = 0;
    let hopScaleXTarget = 1;
    let hopScaleYTarget = 1;
    let hopPitchTarget = 0;
    let hopEarTarget = 0;
    if (hopU < 0.20) {
      const c = Math.sin((hopU / 0.20) * Math.PI);
      hopArcTarget = -0.055 * c * this._moveBlend;
      hopScaleXTarget = 1 + 0.065 * c * this._moveBlend;
      hopScaleYTarget = 1 - 0.070 * c * this._moveBlend;
      hopPitchTarget = 0.08 * c * this._moveBlend;
      hopEarTarget = 0.10 * c * this._moveBlend;
    } else if (hopU <= 0.82) {
      const airT = (hopU - 0.20) / 0.62;
      const air = Math.sin(airT * Math.PI);
      hopArcTarget = Math.pow(air, 0.88) * hopAmp;
      hopScaleXTarget = 1 - 0.045 * air * this._moveBlend;
      hopScaleYTarget = 1 + 0.068 * air * this._moveBlend;
      hopPitchTarget = Math.cos(airT * Math.PI) * -0.17 * this._moveBlend;
      hopEarTarget = Math.cos(airT * Math.PI) * 0.14 * this._moveBlend;
    } else {
      const l = Math.sin(((hopU - 0.82) / 0.18) * Math.PI);
      hopArcTarget = -0.045 * l * this._moveBlend;
      hopScaleXTarget = 1 + 0.072 * l * this._moveBlend;
      hopScaleYTarget = 1 - 0.075 * l * this._moveBlend;
      hopPitchTarget = 0.10 * l * this._moveBlend;
      hopEarTarget = -0.10 * l * this._moveBlend;
    }
    const hopLerp = 1 - Math.exp(-15 * dt);
    this._hopArc += (hopArcTarget - this._hopArc) * hopLerp;
    this._hopScaleX += (hopScaleXTarget - this._hopScaleX) * hopLerp;
    this._hopScaleY += (hopScaleYTarget - this._hopScaleY) * hopLerp;
    this._hopPitch += (hopPitchTarget - this._hopPitch) * hopLerp;
    this._hopEarLag += (hopEarTarget - this._hopEarLag) * (1 - Math.exp(-12 * dt));

    const trailRate = this._smoothSpeed > 0.45 ? Math.min(34, 10 + this._smoothSpeed * 6.5) : 4.5;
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
      const wScale = this._smoothSpeed > 0.6 ? 0.92 + Math.min(0.28, this._smoothSpeed * 0.045) : 0.76;
      this._spawnTrailWisp(wx, wy, -0.18, wScale, this._smoothSpeed > 0.6 ? 1.02 : 0.78);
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

  _animateLegs(dt, pPhase) {
    if (!this._rig) return;
    const { legFL, legFR, legBL, legBR } = this._rig;
    const legs = [legFL, legFR, legBL, legBR];
    const mb = this._moveBlend;
    const sb = this._sitBlend;
    const stb = this._stretchBlend;
    const cb = this._curiousBlend;
    const db = this._dragBlend;
    const airTuck = this._flipTimer > 0 ? Math.sin((1 - this._flipTimer / 0.76) * Math.PI) : this._boopBlend * 0.6;

    const dragTargetX = Math.max(-0.55, Math.min(0.55, -this._dragVel.y * 0.04));
    const dragTargetZ = Math.max(-0.48, Math.min(0.48, -this._dragVel.x * 0.045));
    const swRate = 1 - Math.exp(-10 * dt);
    this._legDragSwayX += (dragTargetX - this._legDragSwayX) * swRate;
    this._legDragSwayY += (dragTargetZ - this._legDragSwayY) * swRate;

    const jointRate = 1 - Math.exp(-12.5 * dt);
    const twoPi = Math.PI * 2;
    const hopU = (((pPhase % twoPi) + twoPi) % twoPi) / twoPi;

    for (const leg of legs) {
      const stagger = leg.sideSign * 0.10;
      const amp = Math.min(1.0, 0.56 + this._smoothSpeed * 0.14);

      // Cute stubby spirit-fox baseline stance + joyful synchronized hopping/prancing bound
      let hipX = leg.isFront ? 0.08 : -0.08;
      let kneeX = leg.isFront ? -0.16 : 0.22;
      let ankleX = leg.isFront ? 0.12 : -0.14;
      let hipZ = leg.sideSign * 0.04;

      let boundHip = 0;
      let boundKnee = 0;
      let boundAnkle = 0;
      if (hopU < 0.20) {
        // Anticipation coil before bound
        const c = Math.sin((hopU / 0.20) * Math.PI);
        boundHip = (leg.isFront ? 0.52 : 0.78) * c * amp;
        boundKnee = (leg.isFront ? -0.92 : 1.05) * c * amp;
        boundAnkle = (leg.isFront ? 0.36 : -0.42) * c * amp;
      } else if (hopU <= 0.82) {
        // Airborne joyful bound: front paws reach cheerfully, hind legs kick out then tuck
        const airT = (hopU - 0.20) / 0.62;
        const arc = Math.sin(airT * Math.PI);
        const reach = Math.cos((airT - 0.18 + stagger * 0.2) * Math.PI);
        if (leg.isFront) {
          boundHip = (0.72 * arc + 0.25 * reach) * amp;
          boundKnee = (-0.42 * arc - 0.30 * Math.max(0, -reach)) * amp;
          boundAnkle = 0.24 * arc * amp;
        } else {
          boundHip = (-0.76 * arc + 0.48 * Math.max(0, -reach)) * amp;
          boundKnee = (0.42 + 0.45 * Math.max(0, -reach)) * amp;
          boundAnkle = -0.26 * arc * amp;
        }
      } else {
        // Cushioned spring landing
        const l = Math.sin(((hopU - 0.82) / 0.18) * Math.PI);
        boundHip = (leg.isFront ? 0.44 : 0.64) * l * amp;
        boundKnee = (leg.isFront ? -0.78 : 0.88) * l * amp;
        boundAnkle = (leg.isFront ? 0.30 : -0.35) * l * amp;
      }
      hipX += (boundHip - hipX) * mb;
      kneeX += (boundKnee - kneeX) * mb;
      ankleX += (boundAnkle - ankleX) * mb;

      // Smooth Sit blend (hind legs fold neatly underneath, front legs plant forward)
      if (sb > 0.005) {
        const sHip = leg.isFront ? -0.14 : 0.95;
        const sKnee = leg.isFront ? -0.06 : 1.15;
        const sAnkle = leg.isFront ? 0.18 : -0.65;
        hipX = hipX * (1 - sb) + sHip * sb;
        kneeX = kneeX * (1 - sb) + sKnee * sb;
        ankleX = ankleX * (1 - sb) + sAnkle * sb;
      }

      // Play-bow Stretch blend (front legs extend forward, hind brace tall)
      if (stb > 0.005) {
        const pHip = leg.isFront ? 0.98 : -0.22;
        const pKnee = leg.isFront ? -0.12 : 0.18;
        const pAnkle = leg.isFront ? -0.45 : -0.05;
        hipX = hipX * (1 - stb) + pHip * stb;
        kneeX = kneeX * (1 - stb) + pKnee * stb;
        ankleX = ankleX * (1 - stb) + pAnkle * stb;
      }

      // Pounce crouch (low stalk with coiled hind quarters)
      const pc = this._pounceCrouchBlend;
      if (pc > 0.005) {
        const cHip = leg.isFront ? 0.65 : 1.05;
        const cKnee = leg.isFront ? -1.10 : 1.25;
        const cAnkle = leg.isFront ? 0.45 : -0.55;
        hipX = hipX * (1 - pc) + cHip * pc;
        kneeX = kneeX * (1 - pc) + cKnee * pc;
        ankleX = ankleX * (1 - pc) + cAnkle * pc;
      }

      // Pounce mid-air leap (front paws reach down, hind kick back)
      const pl = this._pounceLeapBlend;
      if (pl > 0.005) {
        const lHip = leg.isFront ? 0.92 : -0.78;
        const lKnee = leg.isFront ? -0.24 : 0.34;
        const lAnkle = leg.isFront ? 0.20 : -0.20;
        hipX = hipX * (1 - pl) + lHip * pl;
        kneeX = kneeX * (1 - pl) + lKnee * pl;
        ankleX = ankleX * (1 - pl) + lAnkle * pl;
      }

      // Cozy nap loaf tuck
      const nb = this._napBlend;
      if (nb > 0.005) {
        const nHip = leg.isFront ? 0.88 : 1.15;
        const nKnee = leg.isFront ? -1.35 : 1.35;
        const nAnkle = leg.isFront ? 0.50 : -0.60;
        hipX = hipX * (1 - nb) + nHip * nb;
        kneeX = kneeX * (1 - nb) + nKnee * nb;
        ankleX = ankleX * (1 - nb) + nAnkle * nb;
      }

      // Curious pose (lifts front-right paw delicately)
      if (cb > 0.005 && leg === legFR) {
        hipX = hipX * (1 - cb) + 0.58 * cb;
        kneeX = kneeX * (1 - cb) - 0.85 * cb;
        ankleX = ankleX * (1 - cb) + 0.45 * cb;
      }

      // Grab-drag pendulum dangle
      if (db > 0.005) {
        const dHip = 0.06 + this._legDragSwayX;
        const dKnee = (leg.isFront ? -0.18 : 0.22) + Math.sin(this._t * 6 + leg.sideSign) * 0.08;
        const dAnkle = 0.12;
        hipX = hipX * (1 - db) + dHip * db;
        kneeX = kneeX * (1 - db) + dKnee * db;
        ankleX = ankleX * (1 - db) + dAnkle * db;
        hipZ += this._legDragSwayY * db;
      }

      // Flip / Boop spring tuck
      if (airTuck > 0.005) {
        hipX += (leg.isFront ? 0.52 : -0.45) * airTuck;
        kneeX += (leg.isFront ? -0.82 : 0.85) * airTuck;
      }

      leg.curHipX += (hipX - leg.curHipX) * jointRate;
      leg.curHipZ += (hipZ - leg.curHipZ) * jointRate;
      leg.curKneeX += (kneeX - leg.curKneeX) * jointRate;
      leg.curAnkleX += (ankleX - leg.curAnkleX) * jointRate;

      leg.hipPivot.rotation.set(leg.curHipX, 0, leg.curHipZ);
      leg.kneePivot.rotation.set(leg.curKneeX, 0, 0);
      leg.anklePivot.rotation.set(leg.curAnkleX, 0, 0);
    }
  },

  _animateRig(dt) {
    if (this._useFallback2D || !this._rig) return;
    const r = this._rig;
    const t = this._t;
    const expLerp = (rate) => 1 - Math.exp(-rate * dt);

    for (const sm of this._shaderMats) {
      if (sm?.uniforms?.uTime) sm.uniforms.uTime.value = t;
    }

    const pranceBounce = this._hopArc;
    const breathBob = Math.sin(t * 2.1) * 0.038 * (1 - this._moveBlend * 0.45);
    const bodyYTarget =
      this._sitBlend * -0.04 +
      this._stretchBlend * -0.08 +
      this._pounceCrouchBlend * -0.12 +
      this._napBlend * -0.10 +
      this._chaseBlend * (Math.sin(t * 5.8) * 0.05);
    const bodyPitchTarget =
      this._sitBlend * -0.24 +
      this._stretchBlend * 0.22 +
      this._pounceCrouchBlend * 0.18 +
      this._napBlend * -0.08;

    const blendRate = expLerp(9.5);
    this._smoothBodyY += (bodyYTarget - this._smoothBodyY) * blendRate;
    this._smoothBodyPitch += (bodyPitchTarget - this._smoothBodyPitch) * blendRate;

    r.root.position.set(this.pos.x, this.pos.y + pranceBounce + breathBob + this._smoothBodyY, 0);
    r.root.scale.set(
      this.scaleSpring.x * this._hopScaleX,
      this.scaleSpring.y * this._hopScaleY,
      this.scaleSpring.z * this._hopScaleX
    );

    // Yaw direction hysteresis prevents 180-deg snapping during vertical glide or target settle
    if (!this.dragging) {
      if (this.vel.x > 0.45) this._facingDir = 1;
      else if (this.vel.x < -0.45) this._facingDir = -1;
      else if (Math.abs(this.target.x - this.pos.x) > 0.70) {
        this._facingDir = this.target.x >= this.pos.x ? 1 : -1;
      }
    }

    let desiredYaw = this._facingDir * 0.62;
    if (this._moveBlend > 0.25) {
      desiredYaw = this._facingDir * 0.94;
    }
    if (this.busyAnim || this.mood === "thinking" || this._typingAttentionTimer > 0) {
      desiredYaw = 0.42;
    }
    if (this._chaseBlend > 0.15) {
      desiredYaw = desiredYaw * (1 - this._chaseBlend) + (t * 4.6) * this._chaseBlend;
    }

    let dyaw = desiredYaw - this._facingYaw;
    while (dyaw > Math.PI) dyaw -= Math.PI * 2;
    while (dyaw < -Math.PI) dyaw += Math.PI * 2;
    const rawYawStep = dyaw * expLerp(5.8 + this._chaseBlend * 4.5);
    const maxYawStep = (4.8 + this._chaseBlend * 4.0) * dt;
    this._facingYaw += Math.sign(rawYawStep) * Math.min(Math.abs(rawYawStep), maxYawStep);

    const pitchTarget = Math.max(-0.22, Math.min(0.22, -this.vel.y * 0.042)) + this._smoothBodyPitch + this._hopPitch;
    const rollTarget = this.dragging
      ? Math.max(-0.36, Math.min(0.36, -this._dragVel.x * 0.022))
      : Math.max(-0.15, Math.min(0.15, -this.vel.x * 0.028)) + this._pounceCrouchBlend * Math.sin(t * 20) * 0.09;

    const orientLerp = expLerp(8.5);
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

    if (r.collarBellPivot) {
      const bellTargetX = Math.max(-0.35, Math.min(0.42, 0.08 + this.vel.y * 0.05 + this._smoothSpeed * 0.05 + pranceBounce * 1.4));
      const bellTargetZ = Math.max(-0.38, Math.min(0.38, -this.vel.x * 0.05 + Math.sin(this._prancePhase) * 0.14 * this._moveBlend));
      const bellRate = expLerp(14);
      this._collarBellSwayX += (bellTargetX - this._collarBellSwayX) * bellRate;
      this._collarBellSwayZ += (bellTargetZ - this._collarBellSwayZ) * bellRate;
      r.collarBellPivot.rotation.set(this._collarBellSwayX, 0, this._collarBellSwayZ);
    }

    r.auraSprite.scale.setScalar(3.15 + Math.sin(t * 2.0) * 0.20);
    r.lowerMist.scale.set(1.15 + Math.sin(t * 2.4) * 0.08, 0.52 + Math.cos(t * 2.2) * 0.05, 1);

    r.motes.forEach((m, idx) => {
      const ang = t * 1.25 + m.phase;
      m.sprite.position.set(
        Math.cos(ang) * m.radius,
        m.yOff + Math.sin(t * 2.0 + idx) * 0.14,
        Math.sin(ang) * 0.55
      );
    });

    // Head tracking & continuous idle expression blends
    let headPitch = Math.sin(t * 1.8) * 0.032 - this._sitBlend * 0.14 + this._napBlend * 0.24 - this._pounceCrouchBlend * 0.18;
    let headYaw = 0;
    let headRoll = 0;
    let gazeTargetX = 0;
    let gazeTargetY = 0;
    const trackTarget = this._toyBall.active ? this._toyBall : (this._firefly.active ? this._firefly : null);
    if (trackTarget && !this.dragging) {
      const tdx = trackTarget.x - this.pos.x;
      const tdy = trackTarget.y - this.pos.y;
      headYaw = Math.max(-0.36, Math.min(0.36, tdx * 0.10));
      headPitch += Math.max(-0.24, Math.min(0.24, -tdy * 0.09));
      gazeTargetX = Math.max(-0.48, Math.min(0.48, tdx * 0.22)) * this._facingDir;
      gazeTargetY = Math.max(-0.42, Math.min(0.42, tdy * 0.22));
    } else if (this._ptrWorld.active && !this.dragging) {
      const pdx = this._ptrWorld.x - this.pos.x;
      const pdy = this._ptrWorld.y - this.pos.y;
      headYaw = Math.max(-0.30, Math.min(0.30, pdx * 0.065));
      headPitch += Math.max(-0.20, Math.min(0.20, -pdy * 0.055));
      gazeTargetX = Math.max(-0.45, Math.min(0.45, pdx * 0.14)) * this._facingDir;
      gazeTargetY = Math.max(-0.40, Math.min(0.40, pdy * 0.14));
    }
    if (this.busyAnim === "book") {
      gazeTargetX = Math.sin(t * 3.8) * 0.38;
      gazeTargetY = -0.25;
      headPitch += 0.12;
    }
    headRoll += Math.sin(t * 1.4) * 0.28 * this._curiousBlend;
    headYaw += (Math.sin(t * 1.0) * 0.14) * this._curiousBlend + 0.78 * this._chaseBlend;
    headRoll += (Math.sin(t * 4.8) * 0.15) * this._petBlend + 0.20 * this._chaseBlend + (this.busyAnim === "gears" ? 0.20 : 0);
    headPitch += 0.10 * this._petBlend;

    r.head.rotation.x += (headPitch - r.head.rotation.x) * orientLerp;
    r.head.rotation.y += (headYaw - r.head.rotation.y) * orientLerp;
    r.head.rotation.z += (headRoll - r.head.rotation.z) * orientLerp;

    // Smooth bell-curve ear twitches (never binary 1-frame snaps)
    const twitchCurveL = Math.pow(Math.max(0, Math.sin(t * 1.9)), 24) * 0.16;
    const twitchCurveR = Math.pow(Math.max(0, Math.cos(t * 1.6)), 24) * -0.16;
    const earRate = expLerp(14);
    this._earTwitchL += (twitchCurveL - this._earTwitchL) * earRate;
    this._earTwitchR += (twitchCurveR - this._earTwitchR) * earRate;
    const petFold = this._petBlend * 0.22;
    r.earL.rotation.z = 0.28 + this._earTwitchL + petFold;
    r.earR.rotation.z = -0.28 + this._earTwitchR - petFold;
    r.earL.rotation.x = 0.08 - petFold * 0.7 + this._hopEarLag;
    r.earR.rotation.x = 0.08 - petFold * 0.7 + this._hopEarLag;

    // Expressive iris gaze + flush shader/lid closure + happy smile arcs + softly nestled brow
    const gazeRate = expLerp(12);
    this._gazeX += (gazeTargetX - this._gazeX) * gazeRate;
    this._gazeY += (gazeTargetY - this._gazeY) * gazeRate;
    const lidCloseMaster = Math.max(this._blinkAmount, this._sleepyEyeBlend * 0.58, this._happyEyeBlend * 0.95);
    const lowerSquintMaster = Math.max(this._happyEyeBlend * 0.85, this._sleepyEyeBlend * 0.22);
    if (r.mats?.irisMat?.uniforms) {
      if (r.mats.irisMat.uniforms.uGaze) r.mats.irisMat.uniforms.uGaze.value.set(this._gazeX, this._gazeY);
      if (r.mats.irisMat.uniforms.uLidClose) r.mats.irisMat.uniforms.uLidClose.value = Math.min(1, lidCloseMaster);
      if (r.mats.irisMat.uniforms.uLowerSquint) r.mats.irisMat.uniforms.uLowerSquint.value = Math.min(1, lowerSquintMaster);
    }

    const eyeLerp = expLerp(16);
    const updateEye = (eye, isLeft) => {
      const targetClose = Math.max(
        this._blinkAmount,
        this._sleepyEyeBlend * 0.56,
        this._happyEyeBlend * 0.96,
        isLeft ? this._curiousEyeBlend * 0.14 : 0
      );
      eye.curLidClose += (Math.min(1, targetClose) - eye.curLidClose) * expLerp(22);
      // Slide contoured upperLid smoothly along upper socket (flush when open, sweeps down cleanly on blink/nap/happy)
      eye.lidPivot.position.y = 0.044 - eye.curLidClose * 0.028;
      eye.upperLid.scale.set(1.09, 0.26 + eye.curLidClose * 0.64, 0.29);
      eye.lidPivot.rotation.x = -0.22 + eye.curLidClose * 0.34;

      const happyShow = Math.max(0, (this._happyEyeBlend - 0.22) / 0.78);
      eye.curHappyScale += (happyShow - eye.curHappyScale) * eyeLerp;
      eye.happyArc.visible = eye.curHappyScale > 0.04;
      eye.happyArc.scale.set(1.04, Math.max(0.01, eye.curHappyScale), 0.72);

      const glintShow = Math.max(0, 1 - Math.max(this._blinkAmount, this._happyEyeBlend) * 1.15);
      eye.glintA.visible = glintShow > 0.15;
      eye.glintB.visible = glintShow > 0.15;
      if (eye.lashWing) {
        eye.lashWing.visible = eye.curHappyScale < 0.22 && eye.curLidClose < 0.72;
      }

      const browY = 0.078 + this._surprisedEyeBlend * 0.010 + this._petBlend * 0.005 - this._sleepyEyeBlend * 0.008 + (isLeft ? -0.004 : 0.007) * this._curiousEyeBlend;
      const browZ = eye.xSign * 0.06 + (isLeft ? 0.11 : 0.08) * this._curiousEyeBlend - this._petBlend * eye.xSign * 0.06;
      eye.curBrowY += (browY - eye.curBrowY) * eyeLerp;
      eye.curBrowZ += (browZ - eye.curBrowZ) * eyeLerp;
      eye.brow.position.y = eye.curBrowY;
      eye.brow.rotation.z = eye.curBrowZ;
    };
    updateEye(r.eyeL, true);
    updateEye(r.eyeR, false);

    // 3-joint articulated prancing leg kinematics
    this._animateLegs(dt, this._prancePhase);

    // Continuous accumulated S-wave tail deformation
    this._updateTailGeometry(t, this._smoothSpeed, this._tailPhase, Math.min(1, this._sitBlend + this._napBlend * 0.88), this._chaseBlend);
    r.tailTipGlow.scale.setScalar(1.04 + Math.sin(t * 3.8) * 0.12);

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
    const dir = this._facingDir >= 0 ? 1 : -1;
    const bounce = this._hopArc * 28 + Math.sin(this._t * 2.1) * 2.4;
    const light = this._isLightTheme();

    ctx.save();
    ctx.translate(sp.x, sp.y - bounce);
    ctx.scale(dir * this.scaleSpring.x * this._hopScaleX, this.scaleSpring.y * this._hopScaleY);

    const halo = ctx.createRadialGradient(0, 0, 8, 0, 0, 74);
    halo.addColorStop(0, "rgba(255, 255, 255, 0.55)");
    halo.addColorStop(0.55, light ? "rgba(14, 165, 233, 0.22)" : "rgba(125, 211, 252, 0.30)");
    halo.addColorStop(1, "rgba(186, 230, 253, 0)");
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(0, 0, 74, 0, Math.PI * 2);
    ctx.fill();

    // Articulated stubby 2D hopping spirit-fox legs (far leg pair darker, near leg pair light)
    const drawLeg2D = (hipX, hipY, ph, isBack, color) => {
      const s = Math.sin(ph) * (0.18 + 0.72 * this._moveBlend);
      const thighA = s * 0.62 + (isBack ? -0.12 : 0.12);
      const kneeA = thighA + (isBack ? 0.42 - s * 0.30 : -0.35 - Math.max(0, s) * 0.45);
      const kX = hipX + Math.sin(thighA) * 8;
      const kY = hipY + Math.cos(thighA) * 8;
      const pX = kX + Math.sin(kneeA) * 7;
      const pY = kY + Math.cos(kneeA) * 7;
      ctx.strokeStyle = color;
      ctx.lineCap = "round";
      ctx.lineWidth = 6.5;
      ctx.beginPath();
      ctx.moveTo(hipX, hipY);
      ctx.lineTo(kX, kY);
      ctx.lineWidth = 4.5;
      ctx.lineTo(pX, pY);
      ctx.stroke();
    };
    drawLeg2D(-10, 12, this._prancePhase, true, "#7da2d4");
    drawLeg2D(11, 10, this._prancePhase, false, "#7da2d4");

    // Solid sculpted fox body & tail with directional gradient shading
    const wag = Math.sin(this._tailPhase) * 6;
    const bodyGrad = ctx.createLinearGradient(0, -34, 0, 22);
    bodyGrad.addColorStop(0, "#ffffff");
    bodyGrad.addColorStop(0.65, light ? "#e2ecf8" : "#dcebff");
    bodyGrad.addColorStop(1, light ? "#8ea8cc" : "#7fa4d6");
    ctx.fillStyle = bodyGrad;
    ctx.strokeStyle = light ? "rgba(107, 132, 168, 0.72)" : "rgba(186, 230, 253, 0.85)";
    ctx.lineWidth = 1.4;

    ctx.beginPath();
    ctx.moveTo(-16, 4);
    ctx.quadraticCurveTo(-50, -16 + wag, -56, -2 + wag);
    ctx.quadraticCurveTo(-44, 19 + wag, -14, 15);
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

    drawLeg2D(-8, 12, this._prancePhase + 0.18, true, "#dbeafe");
    drawLeg2D(13, 10, this._prancePhase + 0.18, false, "#dbeafe");

    // 2D coral-amber collar + gold bell
    ctx.strokeStyle = "#f97316";
    ctx.lineWidth = 4.2;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(8, -8);
    ctx.quadraticCurveTo(17, 2, 23, -3);
    ctx.stroke();
    ctx.fillStyle = "#fef08a";
    ctx.beginPath();
    ctx.arc(22, 1, 3.4, 0, Math.PI * 2);
    ctx.fill();

    // Expressive eye + happy smile crescent
    if (this._happyEyeBlend > 0.35) {
      ctx.strokeStyle = "#0b1120";
      ctx.lineWidth = 2.2;
      ctx.beginPath();
      ctx.arc(23, -8, 3.6, Math.PI * 1.15, Math.PI * 1.85);
      ctx.stroke();
    } else {
      ctx.fillStyle = "#1d4ed8";
      ctx.beginPath();
      ctx.ellipse(23, -10, 3.6, 3.2 * Math.max(0.15, 1 - this._blinkAmount), 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#060914";
      ctx.beginPath();
      ctx.ellipse(23.5, -10, 1.8, 1.8 * Math.max(0.15, 1 - this._blinkAmount), 0, 0, Math.PI * 2);
      ctx.fill();
      if (this._blinkAmount < 0.5) {
        ctx.fillStyle = "#ffffff";
        ctx.beginPath();
        ctx.arc(22.1, -11.3, 1.15, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    ctx.restore();

    // Draw 2D Spirit Ball & Golden Firefly when active in 2D fallback
    if (this._toyBall.active) {
      const bsp = this.worldToScreen(this._toyBall.x, this._toyBall.y);
      const bGrad = ctx.createRadialGradient(bsp.x - 4, bsp.y - 4, 2, bsp.x, bsp.y, 16);
      bGrad.addColorStop(0, "#fef3c7");
      bGrad.addColorStop(0.6, "#fb923c");
      bGrad.addColorStop(1, "rgba(249, 115, 22, 0)");
      ctx.fillStyle = bGrad;
      ctx.beginPath();
      ctx.arc(bsp.x, bsp.y, 16, 0, Math.PI * 2);
      ctx.fill();
    }
    if (this._firefly.active) {
      const fsp = this.worldToScreen(this._firefly.x, this._firefly.y);
      const fGrad = ctx.createRadialGradient(fsp.x, fsp.y, 1, fsp.x, fsp.y, 14);
      fGrad.addColorStop(0, "#ffffff");
      fGrad.addColorStop(0.4, "#fde047");
      fGrad.addColorStop(1, "rgba(250, 204, 21, 0)");
      ctx.fillStyle = fGrad;
      ctx.beginPath();
      ctx.arc(fsp.x, fsp.y, 14, 0, Math.PI * 2);
      ctx.fill();
    }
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
      : 60;
    const elapsedMs = this._lastDrawTs ? (ts - this._lastDrawTs) : 1000;
    const minInterval = targetFps >= 58 ? 0 : Math.max(15, 1000 / Math.max(15, targetFps) - 1.5);

    if (targetFps >= 58 || elapsedMs >= minInterval) {
      const rawDt = Math.min(0.033, Math.max(0.004, (ts - this._lastTs) / 1000));
      this._smoothDt += (rawDt - this._smoothDt) * 0.35;
      const dt = this._smoothDt;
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
window.Cazz3D = Horace3D;
