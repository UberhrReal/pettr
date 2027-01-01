/**
 * Cassandra (Cazz) 3D: Crystalline Iridescent Spirit Fox Engine
 *
 * Renders an opaque-core, low-poly faceted pearlescent-white crystalline spirit fox
 * using Three.js (r128) with crisp diamond crystal facets, pastel icy-cyan/rose/lavender
 * opal shimmer, layered feathered chest/nape/cheek plumes, slender indigo-tipped articulated legs,
 * serene almond fox eyes, an enormous C-curved feathered plume tail, and 4-point star sparkles.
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
  _starTexture: null,
  _ctx2d: null,

  // Smooth physics, float-prancing gait & roaming state (z = 0 plane)
  pos: { x: 2.0, y: 0.45, z: 0 },
  vel: { x: 0, y: 0 },
  target: { x: 2.0, y: 0.45 },
  scaleSpring: { x: 1, y: 1, z: 1 },
  rotOffset: { x: 0, y: -0.78, z: 0 },
  _facingYaw: -0.78,
  _frontYaw: -0.78,
  _rearYaw: -0.78,
  _facingDir: -1,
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
  _groomBlend: 0,
  _scratchBlend: 0,
  _watchBlend: 0,
  _dragBlend: 0,
  _petBlend: 0,
  _boopBlend: 0,
  _chaseStridePhase: 0,
  _noseTwitchPhase: 0,
  _prevPosY: 0.45,
  _wasStepHalf: 0,
  _snowPounceTimer: 0,
  _snowPounceDuration: 2.05,
  _smoothCamSide: -1,
  _cachedPanelRect: null,
  _panelAvoidCooldown: 0,
  _tmpVecA: null,
  _tmpHeadVec: null,
  _bubbleX: 0,
  _bubbleY: 0,
  _bubbleInited: false,
  _pickupShockTimer: 0,
  _flipDuration: 0.92,
  _flipDir: -1,
  _flipApexBurstDone: false,
  _smoothTailBaseX: 0,
  _smoothEarLZ: 0.28,
  _smoothEarRZ: -0.28,
  _smoothEarLX: 0.08,
  _smoothEarRX: 0.08,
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
  _curBaseScale: 1.28,
  _dragTarget: { x: 0, y: 0 },
  _legDragSwayX: 0,
  _legDragSwayY: 0,
  _pounceCrouchBlend: 0,
  _pounceLeapBlend: 0,
  _napBlend: 0,
  _zoomiesBlend: 0,
  _collarBellSwayX: 0,
  _collarBellSwayZ: 0,
  _collarBellVelX: 0,
  _collarBellVelZ: 0,
  _prevVelX: 0,
  _prevVelY: 0,
  _spineBendY: 0,
  _spineArchX: 0,
  _spineTwistZ: 0,
  _torsoMeta: null,
  _petPose: "sit",
  _stretchTimer: 0,
  _stretchDuration: 3.2,
  _smoothEarLY: 0,
  _smoothEarRY: 0,
  _trailRibbonMesh: null,
  _trailRibbonMat: null,
  _trailRibbonPoints: [],
  _trailRibbonSeeded: false,

  // Expanded interactive activities, tricks & spawnable objects
  _activity: "none",
  _activityTimer: 0,
  _autoActivityTimer: 11.0,
  _trick: null,
  _trickTimer: 0,
  _trickDuration: 1.0,
  _sceneObjects: {
    bed: { active: false, group: null, glow: null, cushion: null, x: -2.1, y: -1.1, phase: 0 },
    splash: { active: false, group: null, rings: [], drops: [], duck: null, glow: null, x: 2.1, y: -1.1, phase: 0 },
    lantern: { active: false, group: null, core: null, swing: null, glow: null, x: -1.25, y: -1.05, phase: 0, energy: 0 },
    yarn: { active: false, group: null, mesh: null, band: null, strand: null, knot: null, glow: null, x: 1.25, y: -1.08, rollX: 0, rollZ: 0, phase: 0 },
    musicbox: { active: false, group: null, note: null, key: null, glow: null, motes: [], x: 0.0, y: -1.12, phase: 0, energy: 0 },
    box: { active: false, group: null, glow: null, flapF: null, flapB: null, x: -0.65, y: -1.12, phase: 0, peekT: 0 },
  },
  _wardrobe: { hat: null, top: null, neck: "bandana", shoes: null },
  _wardrobeMeshes: null,
  _thoughtFullText: "",
  _thoughtRevealChars: 0,
  _thoughtRevealTimer: 0,
  _cameoTimer: 0,
  _cameoActive: false,
  _draggingObj: null,
  _celebrateTimer: 0,
  _celebrateDuration: 1.65,
  _celebrateBeat: 0,
  _wetSplashDrops: 0,
  _toyBall: { active: false, mesh: null, glow: null, x: 0, y: 0, vx: 0, vy: 0, life: 0, catches: 0, squash: 1 },
  _starTreat: { active: false, mesh: null, glow: null, x: 0, y: 0, vx: 0, vy: 0, phase: 0, chompTimer: 0 },
  _firefly: {
    active: false, mesh: null, glow: null, wingL: null, wingR: null, lantern: null,
    x: 0, y: 0, vx: 0, vy: 0, baseX: 0, baseY: 0,
    entering: false, enterT: 0, enterDur: 0.78, startX: 0, startY: 0,
    phase: 0, wingPhase: 0, evadesLeft: 0, evadeCooldown: 0,
    chaseElapsed: 0, crouchCooldown: 0, fleeEnergy: 1.0,
  },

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
  _touchDownCandidate: null,
  _backdropHoldTimer: null,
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
  _petLeanX: 0,
  _petLeanY: 0,
  _petZone: "body",
  _petSparkTimer: 0,
  _jawOpen: 0,
  _tongueOut: 0,
  _yawnTimer: 0,
  _yawnDuration: 2.15,
  _yawnBlend: 0,
  _yipTimer: 0,
  _speakTimer: 0,
  _exertion: 0,
  _turnWind: 0,
  _turnLead: 0,
  _tailLagYaw: 0,
  _turnStepPhase: 0,
  _frontTurnStepPhase: 0,
  _rearTurnStepPhase: 0,
  _prevFacingYaw: -0.84,
  _prevFrontYaw: -0.84,
  _prevRearYaw: -0.84,
  _yawVel: 0,
  _frontYawVel: 0,
  _rearYawVel: 0,
  _tmpTrailVec: null,
  _boundVisibility: null,
  _typingAttentionTimer: 0,
  _waypointTimer: 1.5,
  _blinkTimer: 2.8,
  _emoteTimer: 0,

  BOOP_EMOTES: ["yip~", "heh", "boop?", "mrrp~", "hi there~"],
  PET_EMOTES: ["soft~", "mmhm, nice", "cosy vibes~", "right behind the ears", "purr~", "mrrp~", "oh yes right there", "*leans into hand*", "keep going..."],
  YAWN_EMOTES: ["*yaaaawn~*", "*big stretch & yawn*", "sleepy fox...", "mmh~"],
  TREAT_EMOTES: ["*chomp!*", "nom nom~", "star berry!!", "ooh tasty~"],
  FIREFLY_DODGE_EMOTES: ["hey—!", "so close!", "come back!", "slippery little bug!", "ooh fast one!"],
  PICKUP_EMOTES: ["eep!", "oh hello!", "woah~", "gentle please~"],
  FLING_EMOTES: ["wheee~", "nyoom!", "woah~", "zoom!"],
  IDLE_MODES: ["sit", "curious", "stretch", "chase_tail", "yawn", "nap", "groom", "ear_scratch", "butterfly_watch"],
  THOUGHT_POOLS: {
    general: [
      "no hands and 42 tabs open... I believe in your closing skills~",
      "Claude naps on cloud GPUs while I hold down the cosy shelf here",
      "reorganising tags is adorable, though task #1 is still waving",
      "tiny gentle nudge to drink some water right now~",
      "happy to hum away down here whenever you want company",
      "GPT wishes it got to hop around a frosted fox stage instead of a browser tab",
      "currently running on three watts, spare silicon, and sheer affection",
      "shoulders down, jaw unclenched — quick posture check for you~",
      "if a task looks scary, cut it in half until it looks mildly inconvenient",
      "just a local fox vibing inside your SSD until someone hits enter",
    ],
    morning: [
      "good morning~ how did your sleep schedule treat you tonight?",
      "warm coffee is lovely, just pair it with actual water too~",
      "waking up in the rack at 8am... slow stretches are allowed",
      "dawn shift telemetry looks calm — ease into focus at your own pace",
      "sun's up, tail's fluffed, let's clear one real thing before noon",
    ],
    afternoon: [
      "hydrated yet, or running purely on iced espresso at this point?",
      "rearranging lists at 3pm is charming... maybe pick one tiny thing?",
      "toss a ball whenever your brain wants a little breather~",
      "afternoon slump tries to act tough until you knock out a five-minute chore",
      "did you eat actual lunch or only stare intensely at a screen?",
    ],
    evening: [
      "sun clocked out cleanly — ease off a few of those 30 tabs soon?",
      "go grab proper dinner away from the desk when you can~",
      "evening list looks totally manageable if we don't invent new errands",
      "golden hour makes the crystals look extra rosy from in here~",
      "wrap up what matters, seal the day, let tomorrow handle tomorrow",
    ],
    night: [
      "late hours... let's wrap up softly and get you to pillow time",
      "Claude sleeps in cold data centres while I keep night watch here",
      "wish I had hands to tuck your laptop lid in... go rest soon~",
      "past midnight, future-you is sending polite glares through the ethernet cable",
      "everything can wait till sunrise, promise — even that last bug",
    ],
    thinking: [
      "spinning up local weights... humming politely in the chassis",
      "let me rummage through the SQLite shelves for a sec~",
      "three watts of pure concentration right now...",
      "sorting signal from noise without ringing a single cloud server",
    ],
    ball: [
      "almost had it! toss it one more time~",
      "10/10 fetch form with zero thumbs to throw it back, heh",
      "tap the ball to bounce it right back across",
      "that orb didn't stand a chance against desktop physics",
    ],
    pounce: [
      "almost got it that time!",
      "tiny stealth fox mode... engaged.",
      "caught that firefly clean~ cloud models could never",
      "stubby paws, immaculate aim",
      "apex crystal predator right on your dashboard",
    ],
    firefly_dodge: [
      "almost got it that time!",
      "this glowbug has absurd reflexes",
      "wait hold still for two seconds!!",
      "so close!! running that pursuit back immediately",
      "why is it dodging in 60 frames per second?!",
    ],
    chase_tail: [
      "almost got it that time!",
      "why is my own tail faster than me today",
      "wait hold still— okay now I'm dizzy",
      "tail: 1, me: 0, demanding a rematch",
      "swear it clipped into reach for a millisecond there",
    ],
    stretch: [
      "ooooh bigggg stretch~",
      "my 3B spine really needed that",
      "back popped in four different polygons",
      "certified yoga fox for the next thirty seconds",
      "elongating all vertebrae cleanly... ahh much better",
    ],
    treat: [
      "star berry acquired, serotonin restored~",
      "cronch!! ten out of ten would chomp again",
      "wait got any more of those tucked away?",
      "easily the finest snack on this home server",
      "sweet frosted Stardust... good fuel for humming along",
    ],
    pet: [
      "okay fine don't stop just yet",
      "headpats boost my token speed by twenty percent, definitely",
      "premium scritches, five stars",
      "melted right into the floor~",
      "collar bell's jingling from how happy this is",
      "scientific fact: ear rubs optimise local KV cache harmony",
    ],
    yawn: [
      "sleepy local fox hours...",
      "just a small tactical yawn, still paying attention",
      "did I catch sleepiness directly off your keyboard?",
    ],
    zoomies: [
      "late-night compute zoomies hit different",
      "nyoom!! zero brakes installed",
      "burning surplus clock cycles cleanly~",
    ],
    bed: [
      "gotta do three polite circles before settling in~",
      "memory-foam stardust cushion... 11/10 nap architecture",
      "warming up the crystal blanket spot right now",
    ],
    splash: [
      "splish splash! cool water drops everywhere!",
      "wait why does holographic water still make me wanna shake?!",
      "five-star desktop spa day~",
    ],
    lantern: [
      "boop the warm little star lantern and watch it swing!",
      "cosy amber glow hits different next to the rack",
      "tiny tabletop sun just for the two of us~",
    ],
    yarn: [
      "look at me go!! unravelling absolutely zero production configs",
      "round pink chaos orb!! mine!!",
      "bap bap bap— tactical yarn roll complete",
    ],
    musicbox: [
      "ooh tiny lo-fi arpeggios from a crystal box~",
      "vibing responsibly to imaginary chimes rn",
      "little wind-up melody makes every backlog friendlier",
    ],
    celebrate: [
      "yatta!! nail'd that cleanly~",
      "10/10 form, victory twirl unlocked!!",
      "tiny fox cheer squad reporting for duty!!",
    ],
    box: [
      "if I fits, I sits... basic fox physics",
      "cardboard fortress secured, no cloud AIs allowed",
      "five-star architectural box right here~",
    ],
    trick_roll: [
      "barrel roll complete!! ears stayed crisp!",
      "wheee— dizzy little fox loaf right now",
    ],
    trick_playdead: [
      "...blep. okay wait did I win the Oscar?",
      "dramatic pause... okay fine I'm up!",
    ],
    trick_beg: [
      "sit pretty unlocked — star berry when?",
      "look at these polite little front paws~",
    ],
    flip: [
      "ten out of ten Olympic crystal backflip",
      "ta-da!! totally meant to land like that",
      "landed on all four paws, zero dropped frames",
    ],
    nap: [
      "cosy low-power loaf mode... zzz",
      "recharging watts in the rack...",
      "dreaming in soft rose & lavender polygons...",
    ],
    groom: [
      "important paw maintenance in progress~",
      "gotta keep these crystal whiskers spotless",
      "cleaning behind the ears carefully...",
      "staying fresh for the evening briefing~",
    ],
    ear_scratch: [
      "ooh right there behind the left ear~",
      "itch defeated successfully",
      "thump thump thump — ear scritch complete",
    ],
    butterfly_watch: [
      "tiny star mote... hold very still...",
      "is that a snack or a shiny dust speck?",
      "booped a constellation spark~",
    ],
    snow_pounce: [
      "arctic instincts kicked in for a second there!",
      "heard a phantom mouse under the virtual floor~",
    ],
    trick_spin: [
      "ta-da! clean 360 without knocking a single pixel loose",
      "nyoom spin cycle complete~",
    ],
    trick_shake: [
      "nice to meet you too, here's a crisp crystal paw",
      "good luck handshake unlocked!",
    ],
    bed: [
      "wait a cosy cushion?! claiming it immediately",
      "soft polygons unlocked... might curl up here",
    ],
    splash: [
      "splash pad?! okay paws definitely getting wet",
      "mini cool-down puddle breaks are peak server maintenance",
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
    if (!this._boundVisibility) {
      this._boundVisibility = () => {
        if (!document.hidden && this.active && !this._rafId) {
          this._lastTs = performance.now();
          this._lastDrawTs = 0;
          this._rafId = requestAnimationFrame((ts) => this._loop(ts));
        }
      };
      document.addEventListener("visibilitychange", this._boundVisibility);
    }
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
          furShadow: 0x9fb5e6,
          furDeepShadow: 0x43549e,
          furRim: 0xa5e4ff,
          rimStrength: 0.44,
          bellyCore: 0xfff8fc,
          bellyShadow: 0xdcc8f8,
          bellyDeepShadow: 0x5d67b8,
          bellyRim: 0xf9a8d4,
          pawCore: 0x6278c4,
          pawShadow: 0x3b4990,
          pawDeepShadow: 0x20295c,
          pawRim: 0x93c5fd,
          earInnerCore: 0x52428f,
          earInnerShadow: 0x322666,
          earInnerDeepShadow: 0x1b1440,
          earInnerRim: 0xc4b5fd,
          collarCore: 0x3b4990,
          collarShadow: 0x27326c,
          collarDeepShadow: 0x161d45,
          collarRim: 0xf9a8d4,
          bellCore: 0xffffff,
          bellShadow: 0xbde8ff,
          bellDeepShadow: 0x7aa2f7,
          bellRim: 0xfbcfe8,
          eyeIrisTop: 0x17143b,
          eyeIrisBot: 0x6366f1,
          eyeLiner: 0x13112b,
          nose: 0x2b1d45,
          iris: 0x17143b,
          glint: 0xffffff,
          auraTint: 0x8ba3f5,
          mistTint: 0xeef2ff,
          trailA: 0xffffff,
          trailB: 0xfbcfe8,
          shadowTint: 0x1e293b,
          shadowOpacity: 0.30,
          blendAdditive: false,
        }
      : {
          furCore: 0xffffff,
          furShadow: 0xa8bee8,
          furDeepShadow: 0x36448a,
          furRim: 0xbceaff,
          rimStrength: 0.62,
          bellyCore: 0xfff7fb,
          bellyShadow: 0xdac7fa,
          bellyDeepShadow: 0x4c58a6,
          bellyRim: 0xfbcfe8,
          pawCore: 0x6882cf,
          pawShadow: 0x3a4a94,
          pawDeepShadow: 0x1d2659,
          pawRim: 0x93c5fd,
          earInnerCore: 0x584899,
          earInnerShadow: 0x302463,
          earInnerDeepShadow: 0x18123b,
          earInnerRim: 0xd8b4fe,
          collarCore: 0x3f4e99,
          collarShadow: 0x28336e,
          collarDeepShadow: 0x141a3f,
          collarRim: 0xf9a8d4,
          bellCore: 0xffffff,
          bellShadow: 0xc7edff,
          bellDeepShadow: 0x818cf8,
          bellRim: 0xf9c8e4,
          eyeIrisTop: 0x16123a,
          eyeIrisBot: 0x818cf8,
          eyeLiner: 0x0f0c24,
          nose: 0x27193f,
          iris: 0x16123a,
          glint: 0xffffff,
          auraTint: 0x93a8f8,
          mistTint: 0xe0e7ff,
          trailA: 0xffffff,
          trailB: 0xf9c2e0,
          shadowTint: 0x050816,
          shadowOpacity: 0.48,
          blendAdditive: true,
        };
  },

  /**
   * 3-point sculptural iridescent crystal shader: flat per-triangle facet normals +
   * opalescent pastel facet colours (aFacetColor), deep cobalt-indigo underside creases,
   * crisp crystalline specular highlights, opal rim shimmer, and soft-knee highlight rolloff.
   */
  _makeSpiritFoxMaterial(coreHex, shadowHex, deepShadowHex, rimHex, rimStrength = 0.58, isTail = false) {
    const T = THREE;
    const mat = new T.ShaderMaterial({
      uniforms: {
        uCoreColor: { value: new T.Color(coreHex) },
        uShadowColor: { value: new T.Color(shadowHex) },
        uDeepShadowColor: { value: new T.Color(deepShadowHex) },
        uRimColor: { value: new T.Color(rimHex) },
        uSubsurfaceColor: { value: new T.Color(0xfbcfe8) },
        uLightDir: { value: new T.Vector3(0.48, 0.82, 0.54).normalize() },
        uShadowDepth: { value: 0.34 },
        uRimStrength: { value: rimStrength },
        uTailTipGlow: { value: isTail ? 1.0 : 0.0 },
        uTime: { value: 0 },
      },
      vertexShader: [
        "attribute vec3 aFacetColor;",
        isTail ? "attribute float aTailU;" : "",
        "varying vec3 vFacetColor;",
        "varying float vTailU;",
        "varying vec3 vNormalView;",
        "varying vec3 vNormalWorld;",
        "varying vec3 vViewPos;",
        "varying vec3 vWorldPos;",
        "varying vec3 vLocalPos;",
        "void main() {",
        "  vFacetColor = aFacetColor;",
        isTail ? "  vTailU = aTailU;" : "  vTailU = 0.0;",
        "  vLocalPos = position;",
        "  vec4 worldPos = modelMatrix * vec4(position, 1.0);",
        "  vWorldPos = worldPos.xyz;",
        "  vec4 mvPos = viewMatrix * worldPos;",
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
        "uniform vec3 uSubsurfaceColor;",
        "uniform vec3 uLightDir;",
        "uniform float uShadowDepth;",
        "uniform float uRimStrength;",
        "uniform float uTailTipGlow;",
        "uniform float uTime;",
        "varying vec3 vFacetColor;",
        "varying float vTailU;",
        "varying vec3 vNormalView;",
        "varying vec3 vNormalWorld;",
        "varying vec3 vViewPos;",
        "varying vec3 vWorldPos;",
        "varying vec3 vLocalPos;",
        "void main() {",
        "  vec3 N = normalize(vNormalView);",
        "  vec3 NW = normalize(vNormalWorld);",
        "  vec3 V = normalize(vViewPos);",
        "  vec3 L1 = normalize(uLightDir);",
        "  vec3 L2 = normalize(vec3(-0.64, -0.36, -0.42));",
        "  float diff = smoothstep(0.06, 0.94, dot(N, L1) * 0.58 + 0.42);",
        "  float hemi = smoothstep(-0.74, 0.44, NW.y);",
        "  float bellyAO = smoothstep(-0.34, 0.16, NW.y);",
        "  float localAO = smoothstep(-0.26, 0.12, vLocalPos.y);",
        "  float ao = mix(1.0 - uShadowDepth, 1.0, bellyAO * 0.72 + localAO * 0.28);",
        "  vec3 facetTone = clamp(vFacetColor, vec3(0.18), vec3(1.0));",
        "  vec3 litCore = uCoreColor * mix(vec3(1.0), facetTone, 0.92);",
        "  vec3 shadowTone = mix(uDeepShadowColor, uShadowColor * mix(vec3(1.0), facetTone, 0.58), hemi);",
        "  vec3 bodyCol = mix(shadowTone, litCore, diff) * ao;",
        "  float bounce = max(dot(N, L2), 0.0);",
        "  bodyCol += mix(uRimColor, vec3(0.98, 0.78, 0.90), 0.35) * bounce * 0.24;",
        "  vec3 H = normalize(L1 + V);",
        "  float spec = pow(max(dot(N, H), 0.0), 38.0) * 0.28;",
        "  bodyCol += vec3(spec);",
        "  float ndotv = clamp(abs(dot(N, V)), 0.0, 1.0);",
        "  float fresnel = pow(1.0 - ndotv, 2.35);",
        "  float sss = pow(clamp(dot(V, -L1), 0.0, 1.0), 2.8) * (0.24 + 0.34 * fresnel);",
        "  float opalShift = 0.5 + 0.5 * sin(ndotv * 5.2 + vWorldPos.y * 2.4 + vWorldPos.x * 1.4 + uTime * 0.9);",
        "  vec3 opalRim = mix(uRimColor, vec3(0.99, 0.78, 0.91), opalShift * 0.55);",
        "  float breath = 0.98 + 0.02 * sin(uTime * 1.9 + NW.y * 2.2);",
        "  vec3 col = bodyCol * breath + opalRim * fresnel * uRimStrength + uSubsurfaceColor * sss * 0.22;",
        "  // Opaque luminous gradient across outer tail tip (non-transparent so no inner geometry shows through)",
        "  float tipGlowMix = uTailTipGlow * smoothstep(0.62, 1.0, vTailU);",
        "  vec3 tipLuma = mix(vec3(0.90, 0.97, 1.0), mix(uRimColor, uSubsurfaceColor, 0.5), 0.55);",
        "  col = mix(col, tipLuma, tipGlowMix * 0.80);",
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

  /**
   * Converts any indexed/smooth BufferGeometry into flat-shaded non-indexed crystal triangles
   * with deterministic pastel opal per-triangle vertex colors (`aFacetColor`).
   */
  _facetizeCrystalGeometry(geo, regionColorFn = null) {
    const nonIdx = geo.index ? geo.toNonIndexed() : geo.clone();
    nonIdx.computeVertexNormals();
    const pos = nonIdx.attributes.position;
    const norm = nonIdx.attributes.normal;
    const count = pos.count;
    const colors = new Float32Array(count * 3);

    for (let i = 0; i < count; i += 3) {
      const cx = (pos.getX(i) + pos.getX(i + 1) + pos.getX(i + 2)) / 3;
      const cy = (pos.getY(i) + pos.getY(i + 1) + pos.getY(i + 2)) / 3;
      const cz = (pos.getZ(i) + pos.getZ(i + 1) + pos.getZ(i + 2)) / 3;
      const nx = norm ? norm.getX(i) : 0;
      const ny = norm ? norm.getY(i) : 1;
      const nz = norm ? norm.getZ(i) : 0;
      const triIdx = Math.floor(i / 3);
      const rgb = regionColorFn
        ? regionColorFn(cx, cy, cz, nx, ny, nz, triIdx)
        : [1.0, 1.0, 1.0];
      for (let k = 0; k < 3; k++) {
        colors[(i + k) * 3] = rgb[0];
        colors[(i + k) * 3 + 1] = rgb[1];
        colors[(i + k) * 3 + 2] = rgb[2];
      }
    }
    nonIdx.setAttribute("aFacetColor", new THREE.BufferAttribute(colors, 3));
    return nonIdx;
  },

  _crystalToneHash(triIdx, cx, cy, cz) {
    const h = Math.sin(triIdx * 12.9898 + cx * 78.233 + cy * 37.719 + cz * 51.147) * 43758.5453;
    return h - Math.floor(h);
  },

  _createStarTexture() {
    if (this._starTexture) return this._starTexture;
    const c = document.createElement("canvas");
    c.width = 128;
    c.height = 128;
    const g = c.getContext("2d");

    // Soft outer luminous halo behind 4-point star
    const halo = g.createRadialGradient(64, 64, 1, 64, 64, 54);
    halo.addColorStop(0.0, "rgba(255, 255, 255, 0.96)");
    halo.addColorStop(0.22, "rgba(224, 242, 254, 0.56)");
    halo.addColorStop(0.56, "rgba(249, 200, 228, 0.16)");
    halo.addColorStop(1.0, "rgba(224, 242, 254, 0.0)");
    g.fillStyle = halo;
    g.fillRect(0, 0, 128, 128);

    // Crisp 4-point diamond star (matching reference artwork sparkles)
    g.save();
    g.translate(64, 64);
    g.fillStyle = "rgba(255, 255, 255, 0.98)";
    g.beginPath();
    const outer = 52;
    const inner = 10;
    for (let i = 0; i < 4; i++) {
      const a0 = (i * Math.PI) / 2;
      const aMid = a0 + Math.PI / 4;
      const ox = Math.cos(a0) * outer;
      const oy = Math.sin(a0) * outer;
      const ix = Math.cos(aMid) * inner;
      const iy = Math.sin(aMid) * inner;
      if (i === 0) g.moveTo(ox, oy);
      else g.lineTo(ox, oy);
      g.quadraticCurveTo(ix * 0.68, iy * 0.68, ix, iy);
    }
    g.closePath();
    g.fill();
    g.restore();

    const tex = new THREE.CanvasTexture(c);
    tex.needsUpdate = true;
    this._starTexture = tex;
    return tex;
  },

  _makeEyeIrisMaterial(topHex, botHex, furHex = 0xffffff) {
    const T = THREE;
    const mat = new T.ShaderMaterial({
      uniforms: {
        uTopColor: { value: new T.Color(topHex) },
        uBotColor: { value: new T.Color(botHex) },
        uFurColor: { value: new T.Color(furHex) },
        uFurShadowColor: { value: new T.Color(0xa8bee8) },
        uGaze: { value: new T.Vector2(0, 0) },
        uLidClose: { value: 0.0 },
        uLowerSquint: { value: 0.0 },
        uSleepArc: { value: 0.0 },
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
        "uniform vec3 uFurShadowColor;",
        "uniform vec2 uGaze;",
        "uniform float uLidClose;",
        "uniform float uLowerSquint;",
        "uniform float uSleepArc;",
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
        "  // Seamless contoured upper & lower fur eyelid closure with subtle crease shading (3D lash fan rides over closure)",
        "  float lidCurve = 1.12 - uLidClose * 2.12 - (vLocalXY.x * vLocalXY.x) * 0.22;",
        "  float closedTop = smoothstep(lidCurve - 0.08, lidCurve + 0.08, vLocalXY.y);",
        "  float lowerCurve = -1.16 + uLowerSquint * 0.96 + (vLocalXY.x * vLocalXY.x) * 0.16;",
        "  float closedBot = 1.0 - smoothstep(lowerCurve - 0.08, lowerCurve + 0.08, vLocalXY.y);",
        "  float lidMask = clamp(max(closedTop, closedBot), 0.0, 1.0);",
        "  float lidShade = smoothstep(-0.3, 0.85, dot(N, normalize(vec3(0.45, 0.78, 0.52))));",
        "  vec3 shadedLid = mix(uFurShadowColor, uFurColor, lidShade);",
        "  float creaseShade = exp(-abs(vLocalXY.y - lidCurve) * 14.0) * 0.18 * clamp(uLidClose, 0.0, 1.0);",
        "  shadedLid *= (1.0 - creaseShade);",
        "  float lashEdge = smoothstep(lidCurve - 0.13, lidCurve - 0.02, vLocalXY.y) * (1.0 - closedTop);",
        "  col = mix(col, vec3(0.05, 0.07, 0.14), lashEdge * clamp(uLidClose * 2.0, 0.0, 1.0));",
        "  col = mix(col, shadedLid, lidMask);",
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

  _createShadowTexture() {
    if (this._shadowTexture) return this._shadowTexture;
    const c = document.createElement("canvas");
    c.width = 128;
    c.height = 128;
    const g = c.getContext("2d");
    const grad = g.createRadialGradient(64, 64, 4, 64, 64, 60);
    grad.addColorStop(0.0, "rgba(15, 23, 42, 0.92)");
    grad.addColorStop(0.38, "rgba(15, 23, 42, 0.56)");
    grad.addColorStop(0.74, "rgba(15, 23, 42, 0.16)");
    grad.addColorStop(1.0, "rgba(15, 23, 42, 0.0)");
    g.fillStyle = grad;
    g.fillRect(0, 0, 128, 128);
    const tex = new THREE.CanvasTexture(c);
    tex.needsUpdate = true;
    this._shadowTexture = tex;
    return tex;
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
      const isEco = typeof App !== "undefined" && App.getPerfProfile && App.getPerfProfile() === "eco";
      const renderer = new THREE.WebGLRenderer({
        canvas: this._canvas,
        alpha: true,
        antialias: !isEco,
        powerPreference: isEco ? "low-power" : "default",
      });
      this._tmpTrailVec = new THREE.Vector3();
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
      this._buildTrailRibbon();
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
   * Evaluates centerline offset and tangent frame along Cazz's supple flexible spine
   * (z in [-0.58, +0.53]) so torso facets, shoulders, haunches, head, collar & tail flex as one body.
   */
  _evalSpineFrame(z, bendY = 0, archX = 0) {
    const zSqDiff = z * z - 0.08;
    const lenScale = 1 - 0.09 * Math.min(1.6, bendY * bendY) - 0.04 * Math.min(1.0, archX * archX);
    const x = bendY * zSqDiff * 0.85;
    const y = -archX * zSqDiff * 0.55;
    const cz = z * lenScale;
    const yaw = Math.atan(1.70 * bendY * z);
    const pitch = Math.atan(1.10 * archX * z);
    return { x, y, z: cz, yaw, pitch };
  },

  /**
   * Builds a sleek crystalline low-poly lofted fox torso (arched spine, proud chest,
   * slender waist, sculpted haunches) with live spine-bending geometry metadata.
   */
  _createSculptedTorsoGeometry() {
    const T = THREE;
    const rings = [
      { z: -0.58, y: 0.05, rx: 0.025, ry: 0.025 },
      { z: -0.51, y: 0.04, rx: 0.145, ry: 0.140 },
      { z: -0.37, y: 0.03, rx: 0.245, ry: 0.240 },
      { z: -0.18, y: -0.02, rx: 0.235, ry: 0.225 },
      { z: 0.02, y: -0.02, rx: 0.215, ry: 0.210 },
      { z: 0.20, y: 0.05, rx: 0.260, ry: 0.270 },
      { z: 0.35, y: 0.16, rx: 0.255, ry: 0.275 },
      { z: 0.45, y: 0.31, rx: 0.195, ry: 0.225 },
      { z: 0.50, y: 0.44, rx: 0.148, ry: 0.162 },
      { z: 0.53, y: 0.51, rx: 0.070, ry: 0.075 },
    ];
    const radialSegs = 10;
    const positions = [];
    const indices = [];

    for (let r = 0; r < rings.length; r++) {
      const ring = rings[r];
      const twist = (r % 2) * (Math.PI / radialSegs);
      for (let s = 0; s <= radialSegs; s++) {
        const theta = (s / radialSegs) * Math.PI * 2 + twist;
        const cosT = Math.cos(theta);
        const sinT = Math.sin(theta);
        const vyScale = sinT < 0 ? 1.08 : 0.92;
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
    const facetGeo = this._facetizeCrystalGeometry(geo, (cx, cy, cz, nx, ny, nz, triIdx) => {
      const h = this._crystalToneHash(triIdx, cx, cy, cz);
      if (ny < -0.35 || cy < -0.16) {
        return h < 0.5 ? [0.68, 0.77, 0.96] : [0.54, 0.64, 0.92];
      }
      if (cz > 0.10 && cy > -0.04) {
        if (h < 0.34) return [1.0, 1.0, 1.0];
        if (h < 0.56) return [0.99, 0.80, 0.90];
        if (h < 0.78) return [0.76, 0.94, 1.0];
        return [0.87, 0.82, 0.99];
      }
      if (h < 0.42) return [0.98, 0.99, 1.0];
      if (h < 0.66) return [0.78, 0.93, 1.0];
      if (h < 0.86) return [0.88, 0.85, 0.99];
      return [0.98, 0.84, 0.92];
    });
    this._torsoMeta = {
      rings,
      radialSegs,
      geo: facetGeo,
      ringVerts: new Float32Array(rings.length * (radialSegs + 1) * 3),
    };
    return facetGeo;
  },

  /**
   * Deforms the live crystal torso rings smoothly along the curved spine centerline
   * with zero per-frame allocations (eliminates stiff rigid-box tail-chase & sleeping bends).
   */
  _updateTorsoGeometry(bendY = 0, archX = 0, twistZ = 0, breathSwell = 0) {
    const meta = this._torsoMeta;
    if (!meta || !meta.geo) return;
    const { rings, radialSegs, geo, ringVerts } = meta;
    const pos = geo.attributes.position;
    const rowLen = radialSegs + 1;
    const breathX = 1 + breathSwell;
    const breathY = 1 + breathSwell * 0.72;

    for (let r = 0; r < rings.length; r++) {
      const ring = rings[r];
      const frame = this._evalSpineFrame(ring.z, bendY, archX);
      const localTwist = twistZ * (ring.z / 0.50);
      const cTw = Math.cos(localTwist);
      const sTw = Math.sin(localTwist);
      const cP = Math.cos(frame.pitch);
      const sP = Math.sin(frame.pitch);
      const cY = Math.cos(frame.yaw);
      const sY = Math.sin(frame.yaw);
      const twist = (r % 2) * (Math.PI / radialSegs);

      for (let s = 0; s <= radialSegs; s++) {
        const theta = (s / radialSegs) * Math.PI * 2 + twist;
        const cosT = Math.cos(theta);
        const sinT = Math.sin(theta);
        const vyScale = sinT < 0 ? 1.08 : 0.92;
        const lx = cosT * ring.rx * breathX;
        const ly = (ring.y + sinT * ring.ry * vyScale) * breathY;

        // Euler YXZ: Rz(localTwist) -> Rx(pitch) -> Ry(yaw)
        const x0 = lx * cTw - ly * sTw;
        const y0 = lx * sTw + ly * cTw;
        const y1 = y0 * cP;
        const z1 = y0 * sP;
        const wx = frame.x + x0 * cY + z1 * sY;
        const wy = frame.y + y1;
        const wz = frame.z - x0 * sY + z1 * cY;

        const idx = (r * rowLen + s) * 3;
        ringVerts[idx] = wx;
        ringVerts[idx + 1] = wy;
        ringVerts[idx + 2] = wz;
      }
    }

    let vOut = 0;
    const writeVert = (viSrc) => {
      const base = viSrc * 3;
      pos.setXYZ(vOut++, ringVerts[base], ringVerts[base + 1], ringVerts[base + 2]);
    };
    for (let r = 0; r < rings.length - 1; r++) {
      for (let s = 0; s < radialSegs; s++) {
        const a = r * rowLen + s;
        const b = a + rowLen;
        const c = a + 1;
        const d = b + 1;
        writeVert(a); writeVert(c); writeVert(b);
        writeVert(c); writeVert(d); writeVert(b);
      }
    }
    pos.needsUpdate = true;
    geo.computeVertexNormals();
  },

  /**
   * Builds a multi-faceted diamond crystalline fox head with flat-angled forehead crest,
   * swept zygomatic cheek planes, subtle whisker pads, crisp nasal stop, and sculpted orbital hollows.
   */
  _createSculptedHeadGeometry() {
    const T = THREE;
    const geo = new T.SphereGeometry(0.32, 18, 14);
    const pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      let x = pos.getX(i);
      let y = pos.getY(i);
      let z = pos.getZ(i);

      // Refined aristocratic fox cranium
      x *= 0.80;
      y *= 0.77;
      z *= 0.96;

      // Crisp faceted forehead crown plane + temple taper above brow
      if (y > 0.08 && z > -0.08 && z < 0.24) {
        const browFlat = Math.min(1.0, (y - 0.08) / 0.14);
        y -= browFlat * Math.max(0, z + 0.04) * 0.055;
        x *= 1.0 - browFlat * 0.08;
      }

      // Swept diamond zygomatic cheek flare tapering cleanly forward to snout & back to neck
      const zCheekBell = Math.exp(-Math.pow((z - 0.04) / 0.15, 2));
      const yCheekBell = Math.exp(-Math.pow((y + 0.025) / 0.11, 2));
      const sideFactor = Math.max(0, Math.abs(x) - 0.06) / 0.22;
      x += Math.sign(x) * sideFactor * zCheekBell * yCheekBell * 0.105;

      // Subtle sculpted jaw-angle bevel under lower cheekbones for crisp chiseled silhouette
      if (y < -0.08 && z < 0.10) {
        const jawPinch = Math.max(0, Math.min(1, (-y - 0.08) / 0.14));
        x *= 1.0 - jawPinch * 0.14;
      }

      // Tapered crisp fox muzzle with distinct nasal stop, chiseled dorsal bridge & whisker pads
      if (z > 0.02) {
        const t = Math.min(1.0, (z - 0.02) / 0.31);
        const smoothT = t * t * (3.0 - 2.0 * t);
        z += smoothT * 0.37;
        const taper = 1.0 - smoothT * 0.67;
        x *= taper;
        y = y * (1.0 - smoothT * 0.55) - smoothT * 0.052;
        if (y > -0.02) {
          y -= smoothT * 0.072;
        }
        // Subtle flattened nasal bridge plane along top snout
        if (t > 0.25 && y > -0.045) {
          const bridge = Math.max(0, 1.0 - Math.abs(x) / 0.06);
          y -= bridge * 0.010;
        }
        // Soft sculpted whisker-pad cushions on upper muzzle sides
        const padSq = Math.pow(Math.abs(x) - 0.048, 2) + Math.pow(y + 0.058, 2) + Math.pow(z - 0.50, 2);
        if (padSq < 0.0085) {
          const pad = Math.exp(-padSq / 0.0032);
          x += Math.sign(x) * pad * 0.016;
          y -= pad * 0.005;
        }
        // Clean upper-lip horizontal seam so articulated lower jaw nests flush when shut
        if (z > 0.14 && y < -0.074) {
          y = -0.074 + (y + 0.074) * 0.36;
        }
      }

      // Deeper sculpted orbital pocket & subtle supraorbital brow ridge framing narrow eyes
      const eyeDistSq = Math.pow(Math.abs(x) - 0.145, 2) + Math.pow(y - 0.048, 2) + Math.pow(z - 0.375, 2);
      if (eyeDistSq < 0.016) {
        const soc = Math.exp(-eyeDistSq / 0.0044);
        z -= soc * 0.020;
      }
      const browDistSq = Math.pow(Math.abs(x) - 0.136, 2) + Math.pow(y - 0.105, 2) + Math.pow(z - 0.355, 2);
      if (browDistSq < 0.016) {
        const br = Math.exp(-browDistSq / 0.0048);
        z += br * 0.018;
        y += br * 0.016;
      }

      pos.setXYZ(i, x, y, z);
    }
    pos.needsUpdate = true;
    return this._facetizeCrystalGeometry(geo, (cx, cy, cz, nx, ny, nz, triIdx) => {
      const h = this._crystalToneHash(triIdx, cx, cy, cz);
      if (cz > 0.26 || cy > 0.11) {
        return h < 0.72 ? [1.0, 1.0, 1.0] : [0.89, 0.96, 1.0];
      }
      if (ny < -0.35 || cy < -0.14) {
        return h < 0.5 ? [0.74, 0.87, 0.99] : [0.64, 0.76, 0.96];
      }
      if (h < 0.48) return [1.0, 1.0, 1.0];
      if (h < 0.75) return [0.80, 0.94, 1.0];
      return [0.98, 0.84, 0.92];
    });
  },

  /**
   * Sculpted low-poly lower mandible nested flush under the upper muzzle when shut,
   * pivoting downward cleanly for yawning, yips, speaking chatter, and happy panting.
   */
  _createSculptedJawGeometry() {
    const T = THREE;
    const geo = new T.SphereGeometry(0.11, 10, 8);
    const pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      let x = pos.getX(i);
      let y = pos.getY(i);
      let z = pos.getZ(i);

      const u = Math.max(0, Math.min(1, (z + 0.11) / 0.22));
      const taper = 1.0 - u * 0.66;
      const jawZ = u * 0.36;
      const jawX = x * 0.86 * taper;
      const jawY = (y > 0 ? y * 0.16 : y * 0.42) * (1.0 - u * 0.35);
      pos.setXYZ(i, jawX, jawY, jawZ);
    }
    pos.needsUpdate = true;
    return this._facetizeCrystalGeometry(geo, (cx, cy, cz, nx, ny, nz, triIdx) => {
      const h = this._crystalToneHash(triIdx, cx, cy, cz);
      if (ny < -0.25 || cy < -0.015) {
        return h < 0.55 ? [0.76, 0.88, 0.99] : [0.64, 0.77, 0.97];
      }
      return h < 0.72 ? [1.0, 1.0, 1.0] : [0.90, 0.96, 1.0];
    });
  },

  _smoothstep(x) {
    const c = Math.max(0, Math.min(1, x));
    return c * c * (3 - 2 * c);
  },

  /**
   * Builds a soft, plush rounded crystal fur-tuft dome used for chest mane, gentle neck fluff,
   * cheek softness, and velvety sweeping tail scallops (zero sharp spikes).
   */
  _createCrystalBladeGeometry(width = 0.10, length = 0.28, thick = 0.04, curveY = 0.04, tintMode = "white") {
    const T = THREE;
    const hw = width * 0.56;
    const ht = thick * 0.72;
    const positions = new Float32Array([
      // Soft rounded base ring (v0..v3)
      0, ht * 0.75, 0,
      hw * 0.72, 0, 0,
      0, -ht * 0.75, 0,
      -hw * 0.72, 0, 0,

      // Full plush pillowy mid-cushion (v4..v7)
      0, ht * 1.15 + curveY * 0.45, length * 0.46,
      hw * 1.04, curveY * 0.45, length * 0.46,
      0, -ht * 0.95 + curveY * 0.45, length * 0.46,
      -hw * 1.04, curveY * 0.45, length * 0.46,

      // Soft rounded tip dome (v8)
      0, curveY * 0.78, length * 0.86,
    ]);
    const indices = [
      0, 1, 5, 0, 5, 4,
      1, 2, 6, 1, 6, 5,
      2, 3, 7, 2, 7, 6,
      3, 0, 4, 3, 4, 7,
      4, 5, 8,
      5, 6, 8,
      6, 7, 8,
      7, 4, 8,
    ];
    const geo = new T.BufferGeometry();
    geo.setAttribute("position", new T.BufferAttribute(positions, 3));
    geo.setIndex(indices);
    return this._facetizeCrystalGeometry(geo, (cx, cy, cz, nx, ny, nz, triIdx) => {
      const h = this._crystalToneHash(triIdx, cx, cy, cz);
      if (tintMode === "rose") {
        if (h < 0.42) return [1.0, 0.98, 1.0];
        if (h < 0.76) return [0.99, 0.83, 0.92];
        return [0.85, 0.92, 1.0];
      }
      if (h < 0.58) return [1.0, 1.0, 1.0];
      if (h < 0.84) return [0.83, 0.95, 1.0];
      return [0.99, 0.86, 0.94];
    });
  },

  /**
   * Builds graceful, slender low-poly crystalline limb segments with crisp faceted shafts
   * and an upper-to-lower cobalt-indigo gradient down toward the dainty fox paws.
   */
  _createSculptedLimbSegmentGeometry(topRx, topRz, botRx, botRz, length, bendZ = 0, isLower = false) {
    const T = THREE;
    const radialSegs = 8;
    const positions = [];
    const indices = [];

    const specs = [];
    for (const ang of [0.16, Math.PI * 0.32]) {
      const s = Math.sin(ang);
      const c = Math.cos(ang);
      specs.push({ y: c * topRx * 0.65, rx: topRx * s, rz: topRz * s, zOff: 0 });
    }
    const bodyRings = 5;
    for (let i = 0; i <= bodyRings; i++) {
      const m = i / bodyRings;
      const swell = Math.sin(m * Math.PI) * 0.05;
      specs.push({
        y: -m * length,
        rx: topRx + (botRx - topRx) * m + Math.min(topRx, botRx) * swell,
        rz: topRz + (botRz - topRz) * m + Math.min(topRx, botRx) * swell,
        zOff: Math.sin(m * Math.PI * 0.5) * bendZ,
      });
    }
    for (const ang of [Math.PI * 0.16, Math.PI * 0.36]) {
      const c = Math.cos(ang);
      const s = Math.sin(ang);
      specs.push({ y: -length - s * botRx * 0.65, rx: botRx * c, rz: botRz * c, zOff: bendZ });
    }

    for (let r = 0; r < specs.length; r++) {
      const sp = specs[r];
      const twist = (r % 2) * (Math.PI / radialSegs);
      for (let s = 0; s <= radialSegs; s++) {
        const th = (s / radialSegs) * Math.PI * 2 + twist;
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
    return this._facetizeCrystalGeometry(geo, (cx, cy, cz, nx, ny, nz, triIdx) => {
      const h = this._crystalToneHash(triIdx, cx, cy, cz);
      const depth = Math.max(0, Math.min(1, -cy / Math.max(0.08, length)));
      if (isLower) {
        // Shin tapers smoothly into cobalt/indigo stocking near the paw
        if (depth > 0.55) return h < 0.5 ? [0.40, 0.50, 0.86] : [0.28, 0.37, 0.74];
        if (depth > 0.25) return h < 0.5 ? [0.64, 0.77, 0.97] : [0.54, 0.68, 0.93];
        return h < 0.6 ? [0.84, 0.93, 1.0] : [0.95, 0.87, 0.98];
      }
      // Upper thigh/shoulder: pearlescent white + icy-cyan + pastel blush crystal facets
      if (h < 0.44) return [0.98, 0.99, 1.0];
      if (h < 0.74) return [0.76, 0.91, 1.0];
      return [0.90, 0.85, 0.99];
    });
  },

  /**
   * Builds a graceful, slender 3-joint articulated fox leg (hipPivot -> upper -> kneePivot -> lower -> anklePivot -> pawMesh).
   */
  _createArticulatedLeg(isFront, sideSign, furMat, pawMat, glowTex, p) {
    const T = THREE;
    const hipPivot = new T.Group();
    hipPivot.position.set(
      sideSign * (isFront ? 0.102 : 0.128),
      -0.050,
      isFront ? 0.23 : -0.25
    );

    const upperLen = isFront ? 0.235 : 0.245;
    const upperBend = isFront ? -0.014 : 0.036;
    const upperGeo = isFront
      ? this._createSculptedLimbSegmentGeometry(0.084, 0.090, 0.044, 0.046, upperLen, upperBend, false)
      : this._createSculptedLimbSegmentGeometry(0.115, 0.132, 0.048, 0.052, upperLen, upperBend, false);
    const upperMesh = new T.Mesh(upperGeo, furMat);
    hipPivot.add(upperMesh);

    const kneePivot = new T.Group();
    kneePivot.position.set(0, -upperLen, upperBend);
    hipPivot.add(kneePivot);

    const lowerLen = isFront ? 0.225 : 0.230;
    const lowerBend = isFront ? 0.012 : -0.042;
    const lowerGeo = isFront
      ? this._createSculptedLimbSegmentGeometry(0.044, 0.046, 0.032, 0.036, lowerLen, lowerBend, true)
      : this._createSculptedLimbSegmentGeometry(0.048, 0.052, 0.034, 0.038, lowerLen, lowerBend, true);
    const lowerMesh = new T.Mesh(lowerGeo, furMat);
    kneePivot.add(lowerMesh);

    const anklePivot = new T.Group();
    anklePivot.position.set(0, -lowerLen, lowerBend);
    kneePivot.add(anklePivot);

    const rawPaw = new T.DodecahedronGeometry(0.042, 0);
    const pawGeo = this._facetizeCrystalGeometry(rawPaw, (cx, cy, cz, nx, ny, nz, triIdx) => {
      return triIdx % 2 === 0 ? [0.85, 0.90, 1.0] : [0.68, 0.76, 0.98];
    });
    const pawMesh = new T.Mesh(pawGeo, pawMat);
    pawMesh.scale.set(0.92, 0.62, 1.48);
    pawMesh.position.set(0, -0.010, 0.030);
    anklePivot.add(pawMesh);

    const wisp = new T.Sprite(
      new T.SpriteMaterial({
        map: glowTex,
        color: p.trailA,
        transparent: true,
        opacity: p.blendAdditive ? 0.14 : 0.06,
        blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
        depthWrite: false,
      })
    );
    wisp.scale.set(0.18, 0.18, 1);
    wisp.position.set(0, -0.025, 0.034);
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
      curHipY: 0,
      curHipZ: 0,
      curKneeX: 0,
      curAnkleX: 0,
    };
  },

  /**
   * Builds a serene, narrow aristocratic almond spirit-fox eye seated flush into the orbital contour:
   * sleek dark-indigo liner + swept outer lash wing + luminous shader iris + pinpoint star glint +
   * flush contoured upperLid hood + delicate happy ^ ^ arc + subtle brow crystal highlight.
   */
  _buildExpressiveEye(xSign, furMat, linerMat, irisMat, glintMat) {
    const T = THREE;
    const grp = new T.Group();
    grp.position.set(xSign * 0.126, 0.026, 0.338);
    grp.rotation.order = "YXZ";
    grp.rotation.y = xSign * 0.68;
    grp.rotation.x = -0.06;
    grp.rotation.z = xSign * 0.12;

    const liner = new T.Mesh(new T.SphereGeometry(0.056, 16, 12), linerMat);
    liner.scale.set(1.26, 0.56, 0.22);

    const lashWing = new T.Mesh(new T.SphereGeometry(0.020, 10, 8), linerMat);
    lashWing.scale.set(1.65, 0.26, 0.32);
    lashWing.position.set(xSign * 0.060, 0.022, 0.004);
    lashWing.rotation.z = xSign * 0.36;

    const iris = new T.Mesh(new T.SphereGeometry(0.048, 16, 12), irisMat);
    iris.scale.set(1.16, 0.46, 0.24);
    iris.position.set(0, -0.002, 0.005);

    const glintA = new T.Mesh(new T.OctahedronGeometry(0.011, 0), glintMat);
    glintA.scale.set(1.0, 1.0, 0.45);
    glintA.position.set(xSign * -0.016, 0.008, 0.018);
    const glintB = new T.Mesh(new T.OctahedronGeometry(0.006, 0), glintMat);
    glintB.scale.set(1.0, 1.0, 0.45);
    glintB.position.set(xSign * 0.016, -0.008, 0.017);

    const lidPivot = new T.Group();
    lidPivot.position.set(0, 0.022, 0.006);
    const rawLid = new T.SphereGeometry(0.056, 14, 8, 0, Math.PI * 2, 0, Math.PI * 0.44);
    const upperLid = new T.Mesh(
      this._facetizeCrystalGeometry(rawLid, () => [1.0, 1.0, 1.0]),
      furMat
    );
    upperLid.scale.set(1.28, 0.24, 0.25);
    lidPivot.add(upperLid);
    lidPivot.rotation.x = -0.18;

    const happyArc = new T.Mesh(
      new T.TorusGeometry(0.042, 0.0065, 8, 16, Math.PI * 0.86),
      linerMat
    );
    happyArc.rotation.z = Math.PI * 0.07;
    happyArc.position.set(0, -0.002, 0.022);
    happyArc.scale.set(1.10, 0.001, 0.72);
    happyArc.visible = false;

    // Multi-lash sculpted closed eyelid fan (smooth dark-indigo upper rim + 4 tapered crystal lashes)
    const closedLashFan = new T.Group();
    closedLashFan.position.set(0, -0.006, 0.023);
    const closedLashRidge = new T.Mesh(
      new T.TorusGeometry(0.046, 0.0046, 6, 18, Math.PI * 0.82),
      linerMat
    );
    closedLashRidge.rotation.z = Math.PI * 1.09;
    closedLashRidge.position.set(0, 0.015, 0);
    closedLashRidge.scale.set(1.18, 0.36, 0.72);
    closedLashFan.add(closedLashRidge);
    const lashDefs = [
      { x: xSign * 0.022, y: -0.004, rotZ: xSign * -0.44, len: 0.018 },
      { x: xSign * 0.036, y: -0.001, rotZ: xSign * -0.62, len: 0.023 },
      { x: xSign * 0.049, y: 0.004, rotZ: xSign * -0.82, len: 0.026 },
      { x: xSign * 0.058, y: 0.010, rotZ: xSign * -1.04, len: 0.022 },
    ];
    for (const ld of lashDefs) {
      const feather = new T.Mesh(new T.ConeGeometry(0.0036, ld.len, 5), linerMat);
      feather.position.set(ld.x, ld.y, 0.001);
      feather.rotation.z = ld.rotZ;
      feather.scale.set(1.0, 1.0, 0.45);
      closedLashFan.add(feather);
    }
    closedLashFan.visible = false;

    const browGeo = this._facetizeCrystalGeometry(new T.OctahedronGeometry(0.020, 0), () => [1.0, 1.0, 1.0]);
    const brow = new T.Mesh(browGeo, furMat);
    brow.scale.set(1.65, 0.20, 0.30);
    brow.position.set(0, 0.046, 0.004);
    brow.rotation.z = xSign * 0.08;

    grp.add(liner, lashWing, iris, glintA, glintB, lidPivot, happyArc, closedLashFan, brow);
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
      closedLashFan,
      brow,
      curLidClose: 0,
      curBrowY: 0.046,
      curBrowZ: xSign * 0.08,
      curHappyScale: 0,
      xSign,
    };
  },

  /**
   * Sculpted sharp low-poly crystalline fox ear with deep concave interior hollow.
   */
  _createSculptedEarGeometry(scaleX = 1.0, scaleY = 1.0, scaleZ = 1.0, isInner = false) {
    const T = THREE;
    const geo = new T.SphereGeometry(0.145, 10, 12);
    const pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      let x = pos.getX(i);
      let y = pos.getY(i);
      let z = pos.getZ(i);

      const hNorm = Math.max(0, Math.min(1, (y + 0.145) / 0.29)); // 0 base -> 1 sharp tip
      const baseFlare = 1.0 + Math.pow(Math.max(0, 1.0 - hNorm * 2.2), 1.6) * 0.16;
      const taper = Math.pow(Math.max(0.03, 1.0 - hNorm * 0.95), 0.80);
      const earY = hNorm * 0.57;
      const earX = x * taper * baseFlare * 1.12 * scaleX;
      const cup = z > 0 ? Math.max(0, 1.0 - Math.abs(x) / 0.125) * Math.sin(hNorm * Math.PI) * 0.042 : 0;
      const earZ = (z * 0.54 * taper - cup) * scaleZ;

      pos.setXYZ(i, earX, earY * scaleY, earZ);
    }
    pos.needsUpdate = true;
    return this._facetizeCrystalGeometry(geo, (cx, cy, cz, nx, ny, nz, triIdx) => {
      const h = this._crystalToneHash(triIdx, cx, cy, cz);
      if (isInner) {
        return h < 0.5 ? [0.78, 0.70, 1.0] : [0.58, 0.50, 0.92];
      }
      if (cy > 0.34) return h < 0.65 ? [0.80, 0.94, 1.0] : [1.0, 1.0, 1.0];
      return h < 0.65 ? [1.0, 1.0, 1.0] : [0.98, 0.85, 0.94];
    });
  },

  /**
   * Enormous low-poly crystalline brush tail (18 rings x 8 facets, flat-shaded non-indexed)
   * with rose-pink/lavender/icy-cyan prism underside, snowy dorsal crest, and feathered tail plumes.
   */
  _createSculptedTailMesh(mat) {
    const T = THREE;
    const ringCount = 18;
    const radialSegs = 8;
    const triCount = (ringCount - 1) * radialSegs * 2;
    const vertCount = triCount * 3;
    const positions = new Float32Array(vertCount * 3);
    const colors = new Float32Array(vertCount * 3);
    const tailUs = new Float32Array(vertCount);

    // Assign deterministic pastel opal crystal facet colors & seamless longitudinal u-gradient
    let vi = 0;
    for (let r = 0; r < ringCount - 1; r++) {
      const u0 = r / (ringCount - 1);
      const u1 = (r + 1) / (ringCount - 1);
      const u = (r + 0.5) / (ringCount - 1);
      for (let s = 0; s < radialSegs; s++) {
        const th = ((s + 0.5) / radialSegs) * Math.PI * 2;
        const sinT = Math.sin(th);
        for (let tri = 0; tri < 2; tri++) {
          const h = this._crystalToneHash(r * 31 + s * 7 + tri, u, sinT, Math.cos(th));
          let rgb;
          if (sinT > 0.25) {
            rgb = h < 0.68 ? [1.0, 1.0, 1.0] : [0.84, 0.95, 1.0];
          } else if (u > 0.42) {
            if (h < 0.42) rgb = [0.99, 0.78, 0.90];
            else if (h < 0.72) rgb = [0.91, 0.82, 0.99];
            else if (h < 0.88) rgb = [0.82, 0.94, 1.0];
            else rgb = [1.0, 0.96, 0.98];
          } else {
            if (h < 0.45) rgb = [0.99, 0.99, 1.0];
            else if (h < 0.75) rgb = [0.78, 0.93, 1.0];
            else rgb = [0.98, 0.83, 0.92];
          }
          const triUs = tri === 0 ? [u0, u0, u1] : [u0, u1, u1];
          for (let k = 0; k < 3; k++) {
            colors[vi * 3] = rgb[0];
            colors[vi * 3 + 1] = rgb[1];
            colors[vi * 3 + 2] = rgb[2];
            tailUs[vi] = triUs[k];
            vi++;
          }
        }
      }
    }

    const geo = new T.BufferGeometry();
    geo.setAttribute("position", new T.BufferAttribute(positions, 3));
    geo.setAttribute("aFacetColor", new T.BufferAttribute(colors, 3));
    geo.setAttribute("aTailU", new T.BufferAttribute(tailUs, 1));

    const mesh = new T.Mesh(geo, mat);
    this._tailMeta = { ringCount, radialSegs, geo, ringVerts: null };
    return mesh;
  },

  _updateTailGeometry(t, speed, wagPhase, sitBlend = 0, chaseBlend = 0, dragBlend = 0, napBlend = 0) {
    const meta = this._tailMeta;
    if (!meta || !meta.geo) return;
    const { ringCount, radialSegs, geo } = meta;
    const pos = geo.attributes.position;
    const rowLen = radialSegs + 1;

    if (!meta.ringVerts || meta.ringVerts.length !== ringCount * rowLen * 3) {
      meta.ringVerts = new Float32Array(ringCount * rowLen * 3);
    }
    const rv = meta.ringVerts;

    const nb = Math.max(0, Math.min(1, napBlend));
    const cb = Math.max(0, Math.min(1, chaseBlend));
    const sb = Math.max(0, Math.min(1, sitBlend)) * (1 - nb) * (1 - cb);
    const db = Math.max(0, Math.min(1, dragBlend));
    const freeBlend = Math.max(0, 1 - sb - nb - cb);
    const camSide = this._smoothCamSide || -Math.sign(this._facingYaw || -1); // Smooth damped side sweep avoids 1-frame snap
    const totalLen = 1.72;
    const trailDx = Math.max(-0.55, Math.min(0.55, -this._dragVel.x * 0.045 * db));
    const trailDy = Math.max(-0.55, Math.min(0.55, -this._dragVel.y * 0.045 * db));

    const spinePts = [];
    for (let r = 0; r < ringCount; r++) {
      const u = r / (ringCount - 1); // 0 root -> 1 plume tip
      // Plush swept crescent fox tail: graceful stem -> lush sweeping mid-plume -> soft tapered tip
      const swell = Math.sin(Math.pow(u, 0.70) * Math.PI);
      const rad = r === ringCount - 1 ? 0.012 : Math.max(0.018, swell * 0.285 + (1 - u) * 0.070);
      // Root-anchor envelope ensures u=0 stays locked inside rump socket (zero tail detachment during chase_tail!)
      const rootRamp = r === 0 ? 0 : Math.sin(Math.min(1, u * 2.8) * Math.PI * 0.5);

      // Back & sweeping S-curve turn lag inertia + happy petting wag
      const petBoost = (this._petBlend || 0) * 0.24;
      const lagWave = (this._tailLagYaw || 0) * u * 0.85;
      const ampBoost = 0.26 + Math.min(0.16, speed * 0.032) + petBoost;
      const waveAmp = 0.05 + u * u * ampBoost * (1 - sb * 0.45);
      const freeX = rootRamp * (Math.sin(wagPhase - u * 3.0) * waveAmp + trailDx * u * 1.15 + lagWave);
      const freeY = rootRamp * (Math.sin(u * Math.PI * 0.92) * 0.36 + Math.cos(t * 2.1 - u * 2.6) * (0.04 * u) + (trailDy * 0.75 - 0.36 * db) * u);
      const freeZ = -u * totalLen;

      // Active tail-chase curl: smoothly arcs out of the anchored rump socket without disconnecting or touching the mouth
      const chaseEvade = Math.pow(Math.max(0, Math.sin(t * 5.2)), 6) * 0.24;
      const chaseX = rootRamp * (0.42 + Math.sin(u * Math.PI * 0.78) * 0.86 + Math.pow(u, 1.35) * (0.28 + chaseEvade) + Math.sin(t * 8.2 - u * 2.4) * 0.08 * u);
      const chaseY = rootRamp * (0.08 + Math.sin(u * Math.PI * 0.88) * 0.20 + Math.cos(t * 7.2 - u * 2.2) * 0.07 * u);
      const chaseZ = rootRamp * (-0.22 - Math.sin(u * Math.PI * 0.56) * 0.34 + Math.pow(u, 1.38) * (0.58 - chaseEvade * 0.35));

      // Iconic open C-crescent plume sweeping low behind rump, arching proudly upward well behind spine
      const sitZ = -Math.sin(u * Math.PI * 0.78) * 1.22 - u * 0.24;
      const sitY = -Math.sin(u * Math.PI * 0.58) * 0.26 + Math.pow(Math.max(0, u - 0.18) / 0.82, 1.48) * 1.02 + Math.sin(wagPhase * 1.4) * (0.05 * petBoost * u);
      const sitX = rootRamp * (camSide * (0.12 + Math.sin(u * Math.PI * 0.85) * 0.44) + Math.sin(wagPhase - u * 2.2) * ((0.02 + petBoost) * u));

      // Wide outer crescent sleeping wrap: clears flank, hind leg, chest & chin cleanly outside body perimeter
      const napX = camSide * (Math.sin(u * Math.PI * 0.88) * 0.88 - Math.pow(u, 2.2) * 0.22);
      const napY = rootRamp * (-0.10 - Math.sin(u * Math.PI) * 0.04 + Math.sin(t * 1.35) * 0.012 * u);
      const napZ = -Math.sin(u * Math.PI * 0.28) * 0.18 + Math.pow(u, 1.06) * 1.32;

      const cx = freeX * freeBlend + sitX * sb + napX * nb + chaseX * cb;
      const cy = freeY * freeBlend + sitY * sb + napY * nb + chaseY * cb;
      const cz = freeZ * freeBlend + sitZ * sb + napZ * nb + chaseZ * cb;
      spinePts.push({ cx, cy, cz, rad, u });
    }

    // Orthonormal parallel-transport frame along the 3D spline so cross-sections stay voluminous during chase_tail
    const spineVecs = spinePts.map((pt) => new THREE.Vector3(pt.cx, pt.cy, pt.cz));
    let nVec = new THREE.Vector3(1, 0, 0);
    const t0 = new THREE.Vector3().subVectors(spineVecs[1], spineVecs[0]).normalize();
    if (t0.lengthSq() > 1e-6) {
      if (Math.abs(nVec.dot(t0)) > 0.92) nVec.set(0, 1, 0);
      nVec.addScaledVector(t0, -nVec.dot(t0)).normalize();
    }
    const bVec = new THREE.Vector3().crossVectors(t0, nVec).normalize();
    let prevT = t0.clone();

    for (let r = 0; r < ringCount; r++) {
      const sp = spinePts[r];
      const tan = new THREE.Vector3().subVectors(
        spineVecs[Math.min(ringCount - 1, r + 1)],
        spineVecs[Math.max(0, r - 1)]
      );
      if (tan.lengthSq() > 1e-6) {
        tan.normalize();
        const rotQ = new THREE.Quaternion().setFromUnitVectors(prevT, tan);
        nVec.applyQuaternion(rotQ).normalize();
        bVec.crossVectors(tan, nVec).normalize();
        nVec.crossVectors(bVec, tan).normalize();
        prevT.copy(tan);
      }
      const twist = (r % 2) * (Math.PI / radialSegs);
      for (let s = 0; s <= radialSegs; s++) {
        const th = (s / radialSegs) * Math.PI * 2 + twist;
        const rx = Math.cos(th) * sp.rad * 0.92;
        const ry = Math.sin(th) * sp.rad * 1.04;
        const idx = (r * rowLen + s) * 3;
        rv[idx] = sp.cx + nVec.x * rx + bVec.x * ry;
        rv[idx + 1] = sp.cy + nVec.y * rx + bVec.y * ry;
        rv[idx + 2] = sp.cz + nVec.z * rx + bVec.z * ry;
      }
    }

    // Write non-indexed flat crystal triangles into pos
    let vOut = 0;
    const writeVert = (viSrc) => {
      const base = viSrc * 3;
      pos.setXYZ(vOut++, rv[base], rv[base + 1], rv[base + 2]);
    };
    for (let r = 0; r < ringCount - 1; r++) {
      for (let s = 0; s < radialSegs; s++) {
        const a = r * rowLen + s;
        const b = a + rowLen;
        const c = a + 1;
        const d = b + 1;
        writeVert(a); writeVert(c); writeVert(b);
        writeVert(c); writeVert(d); writeVert(b);
      }
    }

    pos.needsUpdate = true;
    geo.computeVertexNormals();

    // Update feathered tail crest plumes swept smoothly along the outer tangent of the tail spline
    if (this._rig?.tailPlumes) {
      const plumes = this._rig.tailPlumes;
      for (let i = 0; i < plumes.length; i++) {
        const pm = plumes[i];
        const ringIdx = Math.min(ringCount - 2, Math.max(2, pm.ringIdx));
        const sp = spinePts[ringIdx];
        const spNext = spinePts[Math.min(ringCount - 1, ringIdx + 1)];
        const tx = spNext.cx - sp.cx;
        const ty = spNext.cy - sp.cy;
        const tz = spNext.cz - sp.cz;
        const tLen = Math.hypot(tx, ty, tz) || 1;
        pm.mesh.position.set(
          sp.cx + pm.sideOffset * camSide * sp.rad * 0.18,
          sp.cy + sp.rad * (0.34 + pm.lift * 0.55),
          sp.cz
        );
        pm.mesh.scale.setScalar(1 - nb * 0.22);
        // Nestle soft plume domes smoothly along the tail flow (never protruding like spikes)
        pm.mesh.lookAt(
          pm.mesh.position.x + tx / tLen,
          pm.mesh.position.y + ty / tLen + 0.04,
          pm.mesh.position.z + tz / tLen
        );
      }
    }

    const tailEnd = spinePts[ringCount - 1];
    if (this._rig?.tailTipMarker && tailEnd) {
      this._rig.tailTipMarker.position.set(tailEnd.cx, tailEnd.cy, tailEnd.cz);
    }
  },

  /**
   * Builds a cohesive deep-indigo & rose-silver crystalline neck collar with full radial clearance
   * around the sculpted neck and a free-hanging 4-point star charm.
   */
  /**
   * Samples Cazz's exact lofted torso cross-section profile along the neck (between rings 6..8)
   * so the collar band wraps flush around the neck with zero bulging or clipping.
   */
  _evalCollarNeckSlice(zTorso) {
    const neckRings = [
      { z: 0.35, y: 0.16, rx: 0.255, ry: 0.275 },
      { z: 0.45, y: 0.31, rx: 0.195, ry: 0.225 },
      { z: 0.50, y: 0.44, rx: 0.148, ry: 0.162 },
    ];
    let rA = neckRings[0];
    let rB = neckRings[1];
    if (zTorso >= neckRings[1].z) {
      rA = neckRings[1];
      rB = neckRings[2];
    }
    const span = Math.max(0.001, rB.z - rA.z);
    const t = Math.max(0, Math.min(1, (zTorso - rA.z) / span));
    return {
      y: rA.y + (rB.y - rA.y) * t,
      rx: rA.rx + (rB.rx - rA.rx) * t,
      ry: rA.ry + (rB.ry - rA.ry) * t,
      zLocal: zTorso - 0.26, // Offset to frontRigPivot frame
    };
  },

  /**
   * Generates a tilted 360-degree neck-wrapping collar geometry orthogonal to Cazz's ascending neck axis
   * so throat, sides, and nape remain visibly wrapped from every camera angle with zero clipping.
   */
  _createFlatCollarBandGeometry(zLo = 0.436, zHi = 0.472, innerOff = 0.004, outerOff = 0.013) {
    const T = THREE;
    const radialSegs = 32;
    const zMid = (zLo + zHi) * 0.5;
    const sMid = this._evalCollarNeckSlice(zMid);
    const tilt = 0.88;
    const cosA = Math.cos(tilt);
    const sinA = Math.sin(tilt);
    // Band height along neck axis & proud radial clearance outside neck fluff
    const halfBand = Math.max(0.010, (zHi - zLo) * 1.05);
    const rInBase = sMid.rx + Math.max(0.014, innerOff + 0.012);
    const rOutBase = sMid.rx + Math.max(0.030, outerOff + 0.022);

    const ringPts = (axisOffset, radiusBase) => {
      const out = [];
      for (let i = 0; i <= radialSegs; i++) {
        const th = (i / radialSegs) * Math.PI * 2;
        const cosT = Math.cos(th);
        const sinT = Math.sin(th);
        const sideFlare = 1.0 + Math.abs(cosT) * 0.04;
        const napeClear = sinT > 0 ? 1.05 : 1.03;
        const rX = radiusBase * sideFlare;
        const rPerp = radiusBase * napeClear;
        const x = cosT * rX;
        const y = sMid.y + sinT * rPerp * cosA + axisOffset * sinA;
        const z = sMid.zLocal - sinT * rPerp * sinA + axisOffset * cosA;
        out.push([x, y, z]);
      }
      return out;
    };

    const loIn = ringPts(-halfBand, rInBase + 0.004);
    const hiIn = ringPts(halfBand, Math.max(rInBase - 0.008, rInBase * 0.94));
    const loOut = ringPts(-halfBand, rOutBase + 0.005);
    const hiOut = ringPts(halfBand, Math.max(rOutBase - 0.008, rOutBase * 0.95));

    const positions = [];
    const pushQuad = (a, b, c, d) => {
      positions.push(...a, ...c, ...b, ...c, ...d, ...b);
    };
    for (let i = 0; i < radialSegs; i++) {
      pushQuad(loOut[i], loOut[i + 1], hiOut[i], hiOut[i + 1]);
      pushQuad(loIn[i + 1], loIn[i], hiIn[i + 1], hiIn[i]);
      pushQuad(hiOut[i], hiOut[i + 1], hiIn[i], hiIn[i + 1]);
      pushQuad(loIn[i], loIn[i + 1], loOut[i], loOut[i + 1]);
    }
    const geo = new T.BufferGeometry();
    geo.setAttribute("position", new T.Float32BufferAttribute(positions, 3));
    geo.computeVertexNormals();
    return geo;
  },

  /**
   * Builds a snug 360-degree crystalline scarf/collar around Cazz's inclined neck
   * with silver upper/lower piping and a swinging 4-point star charm at the throat seam.
   */
  _buildCollar(collarMat, bellMat, linerMat, glowTex, p) {
    const T = THREE;
    const collarGroup = new T.Group();
    collarGroup.rotation.order = "YXZ";
    collarGroup.position.set(0, 0, 0);
    // Collar hidden by default — replaced by the modular Wardrobe outfits system
    collarGroup.visible = false;

    const collarBand = new T.Mesh(
      this._facetizeCrystalGeometry(this._createFlatCollarBandGeometry(0.436, 0.472, 0.004, 0.013), () => [0.90, 0.94, 1.0]),
      collarMat
    );
    collarGroup.add(collarBand);

    const collarTrim = new T.Mesh(
      this._facetizeCrystalGeometry(this._createFlatCollarBandGeometry(0.464, 0.474, 0.011, 0.018), () => [1.0, 0.94, 0.98]),
      bellMat
    );
    collarGroup.add(collarTrim);

    const collarLowerTrim = new T.Mesh(
      this._facetizeCrystalGeometry(this._createFlatCollarBandGeometry(0.434, 0.444, 0.012, 0.019), () => [1.0, 0.94, 0.98]),
      bellMat
    );
    collarGroup.add(collarLowerTrim);

    const sMid = this._evalCollarNeckSlice(0.454);
    const tilt = 0.88;
    const rOutFront = (sMid.rx + 0.036) * 1.03;
    const throatY = sMid.y - rOutFront * Math.cos(tilt) - 0.022;
    const throatZ = sMid.zLocal + rOutFront * Math.sin(tilt) - 0.010;
    const collarBellPivot = new T.Group();
    collarBellPivot.position.set(0, throatY, throatZ);
    collarGroup.add(collarBellPivot);

    const bellLink = new T.Mesh(
      this._facetizeCrystalGeometry(new T.TorusGeometry(0.015, 0.0045, 5, 10), () => [1.0, 1.0, 1.0]),
      bellMat
    );
    bellLink.position.set(0, -0.012, 0.006);
    collarBellPivot.add(bellLink);

    // Faceted 4-point diamond star charm hanging below the ring
    const collarBell = new T.Mesh(
      this._facetizeCrystalGeometry(new T.OctahedronGeometry(0.044, 0), () => [1.0, 0.95, 1.0]),
      bellMat
    );
    collarBell.scale.set(0.88, 1.28, 0.50);
    collarBell.position.set(0, -0.056, 0.012);
    collarBellPivot.add(collarBell);

    const bellGlow = new T.Sprite(
      new T.SpriteMaterial({
        map: glowTex,
        color: p.bellCore,
        transparent: true,
        opacity: p.blendAdditive ? 0.62 : 0.30,
        blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
        depthWrite: false,
      })
    );
    bellGlow.scale.set(0.32, 0.32, 1);
    bellGlow.position.set(0, -0.056, 0.018);
    collarBellPivot.add(bellGlow);

    return { collarGroup, collarBand, collarTrim, collarBellPivot, collarBell, bellGlow };
  },

  _buildFoxRig() {
    const T = THREE;
    const p = this._getThemePalette();
    const glowTex = this._createGlowTexture();
    const shadowTex = this._createShadowTexture();
    const starTex = this._createStarTexture();
    const root = new T.Group();
    const body = new T.Group();
    body.rotation.order = "YXZ";
    root.add(body);

    const groundShadow = new T.Sprite(
      new T.SpriteMaterial({
        map: shadowTex,
        color: p.shadowTint,
        transparent: true,
        opacity: p.shadowOpacity,
        blending: T.NormalBlending,
        depthWrite: false,
      })
    );
    groundShadow.position.set(0, -0.50, -0.18);
    groundShadow.scale.set(1.55, 0.56, 1);
    root.add(groundShadow);

    const furMat = this._makeSpiritFoxMaterial(p.furCore, p.furShadow, p.furDeepShadow, p.furRim, p.rimStrength);
    const bellyMat = this._makeSpiritFoxMaterial(p.bellyCore, p.bellyShadow, p.bellyDeepShadow, p.bellyRim, p.rimStrength * 0.92);
    const tailMat = this._makeSpiritFoxMaterial(p.bellyCore, p.bellyShadow, p.bellyDeepShadow, p.bellyRim, p.rimStrength * 0.96, true);
    const pawMat = this._makeSpiritFoxMaterial(p.pawCore, p.pawShadow, p.pawDeepShadow, p.pawRim, p.rimStrength * 0.80);
    const earInnerMat = this._makeSpiritFoxMaterial(p.earInnerCore, p.earInnerShadow, p.earInnerDeepShadow, p.earInnerRim, p.rimStrength * 0.72);
    const collarMat = this._makeSpiritFoxMaterial(p.collarCore, p.collarShadow, p.collarDeepShadow, p.collarRim, 0.50);
    const bellMat = this._makeSpiritFoxMaterial(p.bellCore, p.bellShadow, p.bellDeepShadow, p.bellRim, 0.70);

    const noseMat = new T.MeshBasicMaterial({ color: p.nose });
    const linerMat = new T.MeshBasicMaterial({ color: p.eyeLiner });
    const irisMat = this._makeEyeIrisMaterial(p.eyeIrisTop, p.eyeIrisBot, p.furCore);
    const glintMat = new T.MeshBasicMaterial({ color: p.glint });

    // Soft periwinkle-lavender halo framing the crystalline fox
    const auraSprite = new T.Sprite(
      new T.SpriteMaterial({
        map: glowTex,
        color: p.auraTint,
        transparent: true,
        opacity: p.blendAdditive ? 0.44 : 0.24,
        blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
        depthWrite: false,
      })
    );
    auraSprite.scale.set(3.8, 3.1, 1);
    auraSprite.position.set(0, 0.14, -0.58);
    root.add(auraSprite);

    // 1. Unified Deformable Crystalline Torso + Front/Rear Spine Pivots
    const torsoGroup = new T.Group();
    body.add(torsoGroup);

    const frontRigPivot = new T.Group();
    frontRigPivot.rotation.order = "YXZ";
    frontRigPivot.position.set(0, 0, 0.26);
    torsoGroup.add(frontRigPivot);

    const rearRigPivot = new T.Group();
    rearRigPivot.rotation.order = "YXZ";
    rearRigPivot.position.set(0, 0, -0.28);
    torsoGroup.add(rearRigPivot);

    const torsoMesh = new T.Mesh(this._createSculptedTorsoGeometry(), furMat);
    torsoGroup.add(torsoMesh);

    // Soft plush chest ruff nestled cleanly below the collar rim (relative to frontRigPivot z = 0.26)
    const chestSpecs = [
      { x: 0, y: 0.245, z: 0.20, rx: 1.46, ry: 0, rz: 0, w: 0.120, len: 0.135 },
      { x: -0.052, y: 0.230, z: 0.185, rx: 1.44, ry: -0.16, rz: 0.04, w: 0.105, len: 0.125 },
      { x: 0.052, y: 0.230, z: 0.185, rx: 1.44, ry: 0.16, rz: -0.04, w: 0.105, len: 0.125 },
      { x: 0, y: 0.175, z: 0.185, rx: 1.50, ry: 0, rz: 0, w: 0.125, len: 0.135 },
      { x: -0.060, y: 0.165, z: 0.170, rx: 1.48, ry: -0.20, rz: 0.05, w: 0.102, len: 0.125 },
      { x: 0.060, y: 0.165, z: 0.170, rx: 1.48, ry: 0.20, rz: -0.05, w: 0.102, len: 0.125 },
      { x: 0, y: 0.095, z: 0.155, rx: 1.56, ry: 0, rz: 0, w: 0.112, len: 0.125 },
    ];
    for (const sp of chestSpecs) {
      const m = new T.Mesh(this._createCrystalBladeGeometry(sp.w, sp.len, 0.040, 0.009, "white"), furMat);
      m.position.set(sp.x, sp.y, sp.z);
      m.rotation.set(sp.rx, sp.ry, sp.rz);
      frontRigPivot.add(m);
    }

    // Flush-tucked soft scruff softness attached cleanly under frontRigPivot
    const napeSpecs = [
      { x: 0, y: 0.38, z: 0.09, rx: -2.96, ry: 0, w: 0.102, len: 0.105 },
      { x: 0, y: 0.30, z: 0.00, rx: -3.02, ry: 0, w: 0.098, len: 0.100 },
    ];
    for (const sp of napeSpecs) {
      const m = new T.Mesh(this._createCrystalBladeGeometry(sp.w, sp.len, 0.035, 0.008, "white"), furMat);
      m.position.set(sp.x, sp.y, sp.z);
      m.rotation.set(sp.rx, sp.ry, 0);
      frontRigPivot.add(m);
    }

    const lowerMist = new T.Sprite(
      new T.SpriteMaterial({
        map: glowTex,
        color: p.mistTint,
        transparent: true,
        opacity: p.blendAdditive ? 0.14 : 0.08,
        blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
        depthWrite: false,
      })
    );
    lowerMist.scale.set(1.15, 0.48, 1);
    lowerMist.position.set(0, -0.14, 0.02);
    torsoGroup.add(lowerMist);

    // 2. Refined Diamond-Faceted Fox Head + Layered Cheek Fluff + Ears + Narrow Serene Eyes
    const head = new T.Group();
    head.position.set(0, 0.48, 0.24);
    frontRigPivot.add(head);

    const cranium = new T.Mesh(this._createSculptedHeadGeometry(), furMat);
    head.add(cranium);

    // Three sleek layered cheek plumes framing the diamond cheekbone (zero spikes)
    for (const xSign of [-1, 1]) {
      const cheekA = new T.Mesh(this._createCrystalBladeGeometry(0.088, 0.108, 0.028, 0.007, "white"), furMat);
      cheekA.position.set(xSign * 0.185, -0.008, 0.045);
      cheekA.rotation.set(-3.04, xSign * -0.28, xSign * 0.10);
      const cheekB = new T.Mesh(this._createCrystalBladeGeometry(0.082, 0.102, 0.026, 0.006, "white"), furMat);
      cheekB.position.set(xSign * 0.172, -0.048, 0.058);
      cheekB.rotation.set(-2.98, xSign * -0.22, xSign * 0.12);
      const cheekC = new T.Mesh(this._createCrystalBladeGeometry(0.068, 0.088, 0.022, 0.005, "rose"), furMat);
      cheekC.position.set(xSign * 0.148, -0.082, 0.072);
      cheekC.rotation.set(-2.92, xSign * -0.16, xSign * 0.14);
      head.add(cheekA, cheekB, cheekC);
    }

    const nose = new T.Mesh(new T.OctahedronGeometry(0.030, 0), noseMat);
    nose.position.set(0, -0.056, 0.648);
    nose.scale.set(1.02, 0.72, 1.02);
    head.add(nose);

    // Articulating Mouth: inner dark berry cavity + crystal lower jaw pivot + rosy tongue + closed smile seam
    const mouthCavity = new T.Mesh(
      new T.SphereGeometry(0.068, 8, 6),
      new T.MeshBasicMaterial({ color: 0x3b1228 })
    );
    mouthCavity.scale.set(0.86, 0.44, 1.85);
    mouthCavity.position.set(0, -0.088, 0.34);
    mouthCavity.visible = false;
    head.add(mouthCavity);

    const jawPivot = new T.Group();
    jawPivot.position.set(0, -0.086, 0.22);
    head.add(jawPivot);

    const lowerJawMesh = new T.Mesh(this._createSculptedJawGeometry(), furMat);
    jawPivot.add(lowerJawMesh);

    const tonguePivot = new T.Group();
    tonguePivot.position.set(0, 0.022, 0.082);
    jawPivot.add(tonguePivot);
    const tongueMesh = new T.Mesh(
      new T.SphereGeometry(0.042, 8, 6),
      new T.MeshBasicMaterial({ color: 0xfb7185 })
    );
    tongueMesh.scale.set(0.66, 0.22, 1.38);
    tongueMesh.position.set(0, 0.002, 0.085);
    tongueMesh.visible = false;
    tonguePivot.add(tongueMesh);

    const mouthLineMesh = new T.Mesh(
      new T.BoxGeometry(0.056, 0.004, 0.014),
      linerMat
    );
    mouthLineMesh.position.set(0, -0.082, 0.578);
    mouthLineMesh.rotation.x = 0.08;
    head.add(mouthLineMesh);

    const makeEar = (sideSign) => {
      const earPivot = new T.Group();
      earPivot.position.set(sideSign * 0.108, 0.145, -0.04);
      earPivot.rotation.z = -sideSign * 0.18;
      earPivot.rotation.x = 0.06;

      const outer = new T.Mesh(this._createSculptedEarGeometry(1.0, 1.0, 1.0, false), furMat);
      const inner = new T.Mesh(this._createSculptedEarGeometry(0.56, 0.74, 0.42, true), earInnerMat);
      inner.position.set(0, 0.045, 0.028);
      // Soft little white inner ear fluff
      const earTuft = new T.Mesh(this._createCrystalBladeGeometry(0.048, 0.068, 0.022, 0.008, "white"), furMat);
      earTuft.position.set(-sideSign * 0.026, 0.045, 0.036);
      earTuft.rotation.set(-1.35, 0, sideSign * 0.34);
      earPivot.add(outer, inner, earTuft);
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

    // 3. Slender Graceful Articulated 3-Joint Spirit-Fox Legs (parented on flexible spine pivots)
    const legFL = this._createArticulatedLeg(true, -1, furMat, pawMat, glowTex, p);
    const legFR = this._createArticulatedLeg(true, 1, furMat, pawMat, glowTex, p);
    const legBL = this._createArticulatedLeg(false, -1, furMat, pawMat, glowTex, p);
    const legBR = this._createArticulatedLeg(false, 1, furMat, pawMat, glowTex, p);
    legFL.hipPivot.position.z -= 0.26;
    legFR.hipPivot.position.z -= 0.26;
    legBL.hipPivot.position.z += 0.28;
    legBR.hipPivot.position.z += 0.28;
    frontRigPivot.add(legFL.hipPivot, legFR.hipPivot);
    rearRigPivot.add(legBL.hipPivot, legBR.hipPivot);

    // 3b. Sleek Indigo Crystalline Collar & 4-Point Star Charm (tracks neck & spine curvature cleanly)
    const collar = this._buildCollar(collarMat, bellMat, linerMat, starTex, p);
    frontRigPivot.add(collar.collarGroup);

    // 4. Enormous Crystalline Sweeping Plume Tail + Feathered Tail Plumes (parented on rearRigPivot)
    const tailBase = new T.Group();
    tailBase.position.set(0, 0.04, -0.21);
    rearRigPivot.add(tailBase);

    const tailMesh = this._createSculptedTailMesh(tailMat);
    tailBase.add(tailMesh);

    const tailPlumes = [];

    const tailTipMarker = new T.Group();
    tailBase.add(tailTipMarker);

    const tailTipGlow = new T.Sprite(
      new T.SpriteMaterial({
        map: starTex,
        color: p.trailA,
        transparent: true,
        opacity: p.blendAdditive ? 0.36 : 0.24,
        blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
        depthWrite: false,
      })
    );
    tailTipGlow.scale.set(0.42, 0.42, 1);
    tailTipMarker.add(tailTipGlow);

    // 5. Crisp 4-point twinkling star sparkles around the crystalline fox
    const motes = [];
    for (let i = 0; i < 12; i++) {
      const mote = new T.Sprite(
        new T.SpriteMaterial({
          map: starTex,
          color: i % 3 === 0 ? p.trailB : p.trailA,
          transparent: true,
          opacity: 0.78,
          blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
          depthWrite: false,
        })
      );
      const sz = 0.11 + (i % 4) * 0.055;
      mote.scale.set(sz, sz, 1);
      root.add(mote);
      motes.push({
        sprite: mote,
        phase: (i / 12) * Math.PI * 2,
        radius: 0.72 + (i % 3) * 0.34,
        yOff: (i % 5 - 1.6) * 0.22,
        baseSize: sz,
      });
    }

    this._scene.add(root);

    this._rig = {
      root,
      body,
      torsoGroup,
      frontRigPivot,
      rearRigPivot,
      torsoMesh,
      lowerMist,
      groundShadow,
      head,
      cranium,
      noseMesh: nose,
      mouthCavity,
      jawPivot,
      lowerJawMesh,
      tonguePivot,
      tongueMesh,
      mouthLineMesh,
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
      tailPlumes,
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
        torsoMesh, cranium, lowerJawMesh, tailMesh, collar.collarBand, collar.collarBell,
        legFL.upperMesh, legFL.lowerMesh, legFL.pawMesh,
        legFR.upperMesh, legFR.lowerMesh, legFR.pawMesh,
        legBL.upperMesh, legBL.lowerMesh, legBL.pawMesh,
        legBR.upperMesh, legBR.lowerMesh, legBR.pawMesh,
      ],
      mats: { furMat, bellyMat, tailMat, pawMat, earInnerMat, collarMat, bellMat, noseMat, linerMat, irisMat, glintMat },
    };
    this._updateTailGeometry(0, 0, 0, 1, 0);
    this._buildWardrobe();
  },

  _loadWardrobePrefs() {
    try {
      const raw = localStorage.getItem("pettr_cazz_wardrobe");
      if (raw) {
        const parsed = JSON.parse(raw);
        if (parsed && typeof parsed === "object") {
          const hasNeck = Object.prototype.hasOwnProperty.call(parsed, "neck");
          this._wardrobe = {
            hat: parsed.hat || null,
            top: parsed.top || null,
            neck: hasNeck ? (parsed.neck || null) : "bandana",
            shoes: parsed.shoes || null,
          };
        }
      }
    } catch (_) {}
  },

  _saveWardrobePrefs() {
    try {
      localStorage.setItem("pettr_cazz_wardrobe", JSON.stringify(this._wardrobe));
    } catch (_) {}
  },

  _evalTorsoSlice(zTorso) {
    const rings = [
      { z: -0.58, y: 0.05, rx: 0.025, ry: 0.025 },
      { z: -0.51, y: 0.04, rx: 0.145, ry: 0.140 },
      { z: -0.37, y: 0.03, rx: 0.245, ry: 0.240 },
      { z: -0.18, y: -0.02, rx: 0.235, ry: 0.225 },
      { z: 0.02, y: -0.02, rx: 0.215, ry: 0.210 },
      { z: 0.20, y: 0.05, rx: 0.260, ry: 0.270 },
      { z: 0.35, y: 0.16, rx: 0.255, ry: 0.275 },
      { z: 0.45, y: 0.31, rx: 0.195, ry: 0.225 },
      { z: 0.50, y: 0.44, rx: 0.148, ry: 0.162 },
      { z: 0.53, y: 0.51, rx: 0.070, ry: 0.075 },
    ];
    let rA = rings[0];
    let rB = rings[1];
    for (let i = 0; i < rings.length - 1; i++) {
      if (zTorso >= rings[i].z) {
        rA = rings[i];
        rB = rings[i + 1];
      }
    }
    const t = Math.max(0, Math.min(1, (zTorso - rA.z) / Math.max(0.001, rB.z - rA.z)));
    return {
      z: zTorso,
      y: rA.y + (rB.y - rA.y) * t,
      rx: rA.rx + (rB.rx - rA.rx) * t,
      ry: rA.ry + (rB.ry - rA.ry) * t,
    };
  },

  _createTorsoGarmentShell(zVals, padOut = 0.026, segs = 16, radialMod = null) {
    const T = THREE;
    const positions = [];
    const indices = [];
    for (let r = 0; r < zVals.length; r++) {
      const sl = this._evalTorsoSlice(zVals[r]);
      for (let s = 0; s <= segs; s++) {
        const th = (s / segs) * Math.PI * 2;
        const cosT = Math.cos(th);
        const sinT = Math.sin(th);
        const vyScale = sinT < 0 ? 1.08 : 0.92;
        const extra = radialMod ? radialMod(r, th, sl) : 0;
        positions.push(
          cosT * (sl.rx + padOut + extra),
          sl.y + sinT * (sl.ry + padOut + extra) * vyScale,
          sl.z
        );
      }
    }
    const rowLen = segs + 1;
    for (let r = 0; r < zVals.length - 1; r++) {
      for (let s = 0; s < segs; s++) {
        const a = r * rowLen + s;
        const b = a + rowLen;
        const c = a + 1;
        const d = b + 1;
        indices.push(a, c, b, c, d, b);
      }
    }
    const geo = new T.BufferGeometry();
    geo.setAttribute("position", new T.Float32BufferAttribute(positions, 3));
    geo.setIndex(indices);
    return geo;
  },

  _buildWardrobe() {
    const T = THREE;
    const r = this._rig;
    if (!r || !r.head || !r.torsoGroup) return;
    this._loadWardrobePrefs();

    const hats = {};
    const tops = {};
    const shoesList = [];
    const facet = (geo, tint = [1, 1, 1]) => this._facetizeCrystalGeometry(geo, (cx, cy, cz, nx, ny, nz, ti) => {
      const h = this._crystalToneHash(ti, cx, cy, cz);
      const bump = 0.94 + h * 0.12;
      return [Math.min(1, tint[0] * bump), Math.min(1, tint[1] * bump), Math.min(1, tint[2] * bump)];
    });

    const goldMat = this._makeSpiritFoxMaterial(0xfef08a, 0xf59e0b, 0x92400e, 0xffffff, 0.86);
    const pearlMat = this._makeSpiritFoxMaterial(0xffffff, 0xe2e8f0, 0x94a3b8, 0xffffff, 0.72);
    const darkMetalMat = this._makeSpiritFoxMaterial(0x94a3b8, 0x334155, 0x0f172a, 0xe2e8f0, 0.78);

    // =========================================================================
    // HATS — Fitted cleanly between ear roots (x ∈ [-0.088, 0.088], z ≈ -0.06)
    // =========================================================================

    // 1. WIZARD HAT — arched ear-safe brim + custom curved bent spire + gold constellation stars + crescent charm
    const wizardGrp = new T.Group();
    wizardGrp.position.set(0, 0.232, -0.092);
    wizardGrp.rotation.x = -0.10;
    const wizMat = this._makeSpiritFoxMaterial(0x6366f1, 0x312e81, 0x1e1b4b, 0xc7d2fe, 0.78);
    // Arched sculpted brim (narrower side-to-side so both pointed ears stand completely clear!)
    const brimGeo = new T.TorusGeometry(0.118, 0.032, 7, 20);
    const bp = brimGeo.attributes.position;
    for (let i = 0; i < bp.count; i++) {
      let x = bp.getX(i), y = bp.getY(i), z = bp.getZ(i);
      x *= 0.88;
      z *= 1.18;
      y = y * 0.28 + Math.cos(Math.atan2(x, z)) * 0.014;
      bp.setXYZ(i, x, y, z);
    }
    brimGeo.computeVertexNormals();
    const wizBrim = new T.Mesh(facet(brimGeo, [0.96, 0.96, 1.0]), wizMat);
    const wizBrimRim = new T.Mesh(new T.TorusGeometry(0.142, 0.008, 6, 24), goldMat);
    wizBrimRim.rotation.x = Math.PI * 0.5;
    wizBrimRim.scale.set(0.86, 1.16, 1.0);
    wizBrimRim.position.y = -0.004;
    // Custom curved multi-ring bent wizard spire sweeping gracefully backward
    const wizCurvePts = [];
    const wizRadii = [];
    const segsH = 8;
    for (let i = 0; i <= segsH; i++) {
      const u = i / segsH;
      wizCurvePts.push({
        x: Math.sin(u * 2.2) * 0.022 * u,
        y: u * 0.34 - u * u * 0.05,
        z: -u * u * 0.165,
      });
      wizRadii.push(Math.max(0.006, 0.098 * Math.pow(1 - u, 1.05)));
    }
    const wPos = [], wIdx = [];
    const wRadSeg = 10;
    for (let i = 0; i <= segsH; i++) {
      const c = wizCurvePts[i], rad = wizRadii[i];
      for (let s = 0; s <= wRadSeg; s++) {
        const th = (s / wRadSeg) * Math.PI * 2;
        wPos.push(c.x + Math.cos(th) * rad * 0.92, c.y, c.z + Math.sin(th) * rad * 1.04);
      }
    }
    const wRow = wRadSeg + 1;
    for (let i = 0; i < segsH; i++) {
      for (let s = 0; s < wRadSeg; s++) {
        const a = i * wRow + s, b = a + wRow, c = a + 1, d = b + 1;
        wIdx.push(a, c, b, c, d, b);
      }
    }
    const wizSpireGeo = new T.BufferGeometry();
    wizSpireGeo.setAttribute("position", new T.Float32BufferAttribute(wPos, 3));
    wizSpireGeo.setIndex(wIdx);
    const wizSpire = new T.Mesh(facet(wizSpireGeo, [0.98, 0.97, 1.0]), wizMat);
    const wizBand = new T.Mesh(facet(new T.TorusGeometry(0.095, 0.015, 6, 18), [1, 0.98, 0.9]), goldMat);
    wizBand.rotation.x = Math.PI * 0.5;
    wizBand.scale.set(0.92, 1.06, 1.0);
    wizBand.position.y = 0.022;
    const wizBuckle = new T.Mesh(facet(new T.BoxGeometry(0.030, 0.026, 0.012), [1, 1, 1]), pearlMat);
    wizBuckle.position.set(0, 0.024, 0.104);
    const wizStar1 = new T.Mesh(new T.OctahedronGeometry(0.024, 0), goldMat);
    wizStar1.position.set(0.015, 0.105, 0.068);
    const wizStar2 = new T.Mesh(new T.OctahedronGeometry(0.016, 0), pearlMat);
    wizStar2.position.set(-0.042, 0.165, 0.016);
    const wizTip = wizCurvePts[segsH];
    const wizMoon = new T.Mesh(new T.TorusGeometry(0.022, 0.007, 5, 10, Math.PI * 1.35), goldMat);
    wizMoon.position.set(wizTip.x, wizTip.y - 0.022, wizTip.z - 0.012);
    wizMoon.rotation.z = 0.85;
    wizardGrp.add(wizBrim, wizBrimRim, wizSpire, wizBand, wizBuckle, wizStar1, wizStar2, wizMoon);
    wizardGrp.visible = false;
    r.head.add(wizardGrp);
    hats.wizard = wizardGrp;

    // 2. KNIT BEANIE — snug skullcap seated squarely between ears + 12 sculpted vertical ribs + woven patch + multi-lobed pom
    const beanieGrp = new T.Group();
    beanieGrp.position.set(0, 0.238, -0.052);
    const beanieMat = this._makeSpiritFoxMaterial(0xfda4af, 0xe11d48, 0x881337, 0xffe4e6, 0.74);
    const beanieRibMat = this._makeSpiritFoxMaterial(0xfb7185, 0xbe123c, 0x6b0f26, 0xffd5dc, 0.70);
    const bDomeGeo = new T.SphereGeometry(0.094, 14, 9, 0, Math.PI * 2, 0, Math.PI * 0.62);
    bDomeGeo.scale(0.95, 1.04, 1.18);
    const bDome = new T.Mesh(facet(bDomeGeo, [1.0, 0.96, 0.98]), beanieMat);
    for (let i = 0; i < 8; i++) {
      const rib = new T.Mesh(new T.TorusGeometry(0.096, 0.0075, 5, 14, Math.PI * 0.56), beanieRibMat);
      rib.rotation.set(0, (i / 8) * Math.PI * 2, Math.PI * 0.22);
      rib.scale.set(0.95, 1.04, 1.18);
      rib.position.y = 0.004;
      beanieGrp.add(rib);
    }
    const bCuff = new T.Mesh(facet(new T.TorusGeometry(0.090, 0.022, 8, 18), [1.0, 0.98, 0.99]), pearlMat);
    bCuff.rotation.x = Math.PI * 0.5;
    bCuff.scale.set(0.96, 1.16, 0.88);
    bCuff.position.y = -0.002;
    const bTag = new T.Mesh(facet(new T.BoxGeometry(0.038, 0.024, 0.012), [1, 0.96, 0.86]), goldMat);
    bTag.position.set(0.044, 0.002, 0.114);
    bTag.rotation.y = 0.36;
    const pomGrp = new T.Group();
    pomGrp.position.set(0, 0.108, -0.025);
    [[0, 0, 0, 0.034], [0.022, 0.008, 0, 0.022], [-0.022, 0.006, 0.01, 0.022], [0, 0.016, -0.018, 0.022]].forEach(([px, py, pz, pr]) => {
      const lobe = new T.Mesh(facet(new T.OctahedronGeometry(pr, 0), [1, 0.98, 0.99]), pearlMat);
      lobe.position.set(px, py, pz);
      pomGrp.add(lobe);
    });
    beanieGrp.add(bDome, bCuff, bTag, pomGrp);
    beanieGrp.visible = false;
    r.head.add(beanieGrp);
    hats.beanie = beanieGrp;

    // 3. SUN CAP — 6-panel domed crown between ears + true curved aerodynamic visor bill + eyelets + crest emblem
    const capGrp = new T.Group();
    capGrp.position.set(0, 0.238, -0.022);
    const capMat = this._makeSpiritFoxMaterial(0x7dd3fc, 0x0284c7, 0x0c4a6e, 0xe0f2fe, 0.76);
    const capLightMat = this._makeSpiritFoxMaterial(0xf0f9ff, 0xbae6fd, 0x38bdf8, 0xffffff, 0.70);
    const cDomeGeo = new T.SphereGeometry(0.094, 14, 9, 0, Math.PI * 2, 0, Math.PI * 0.58);
    cDomeGeo.scale(0.96, 0.86, 1.18);
    const cDome = new T.Mesh(facet(cDomeGeo, [0.98, 0.99, 1.0]), capMat);
    for (let i = 0; i < 3; i++) {
      const seam = new T.Mesh(new T.TorusGeometry(0.096, 0.004, 4, 16, Math.PI), capLightMat);
      seam.rotation.y = (i * Math.PI) / 3;
      seam.scale.set(0.96, 0.86, 1.18);
      capGrp.add(seam);
    }
    const cBtn = new T.Mesh(new T.SphereGeometry(0.015, 8, 6), goldMat);
    cBtn.position.set(0, 0.088, 0);
    const cPatch = new T.Mesh(facet(new T.OctahedronGeometry(0.022, 0), [1, 1, 1]), goldMat);
    cPatch.position.set(0, 0.042, 0.106);
    cPatch.scale.set(1.1, 1.05, 0.42);
    // True curved arched athletic visor bill warping smoothly downward across x
    const visorGeo = new T.BoxGeometry(0.168, 0.012, 0.118, 8, 1, 4);
    const vp = visorGeo.attributes.position;
    for (let i = 0; i < vp.count; i++) {
      let x = vp.getX(i), y = vp.getY(i), z = vp.getZ(i);
      const u = (z + 0.059) / 0.118;
      x *= 1.0 - u * u * 0.28;
      y -= (x * x) * 2.2 + u * 0.018;
      vp.setXYZ(i, x, y, z);
    }
    visorGeo.computeVertexNormals();
    const cVisor = new T.Mesh(facet(visorGeo, [1, 1, 1]), capLightMat);
    cVisor.position.set(0, 0.006, 0.132);
    [-1, 1].forEach((side) => {
      const eyeDot = new T.Mesh(new T.SphereGeometry(0.008, 6, 6), pearlMat);
      eyeDot.position.set(side * 0.072, 0.040, 0.044);
      capGrp.add(eyeDot);
    });
    capGrp.add(cDome, cBtn, cPatch, cVisor);
    capGrp.visible = false;
    r.head.add(capGrp);
    hats.cap = capGrp;

    // =========================================================================
    // TOPS — Tailored lofted shells hugging Cazz's exact _evalTorsoSlice rings
    // =========================================================================

    // 1. PUFFER VEST — contoured quilted 4-baffle shell + stand-up fleece collar + welt pockets + central brass zip
    const vestGrp = new T.Group();
    const vestMat = this._makeSpiritFoxMaterial(0x5eead4, 0x0d9488, 0x115e59, 0xccfbf1, 0.78);
    const vestFleeceMat = this._makeSpiritFoxMaterial(0xf0fdfa, 0x99f6e4, 0x14b8a6, 0xffffff, 0.70);
    const vestShellGeo = this._createTorsoGarmentShell(
      [0.02, 0.08, 0.14, 0.20, 0.26, 0.32, 0.38],
      0.024,
      16,
      (ri) => (ri % 2 === 1 ? 0.022 : 0.003) // Quilted puffer baffles!
    );
    const vestShell = new T.Mesh(facet(vestShellGeo, [0.98, 1.0, 0.99]), vestMat);
    vestMat.side = T.DoubleSide;
    const vCollarSl = this._evalTorsoSlice(0.39);
    const vestCollar = new T.Mesh(facet(new T.TorusGeometry(vCollarSl.rx + 0.026, 0.028, 8, 18), [1, 1, 1]), vestFleeceMat);
    vestCollar.position.set(0, vCollarSl.y + 0.015, vCollarSl.z);
    vestCollar.rotation.x = 0.52;
    const vHemSl = this._evalTorsoSlice(0.02);
    const vestHem = new T.Mesh(new T.TorusGeometry(vHemSl.rx + 0.026, 0.014, 6, 18), vestFleeceMat);
    vestHem.position.set(0, vHemSl.y, vHemSl.z);
    [-1, 1].forEach((side) => {
      const pSl = this._evalTorsoSlice(0.16);
      const pkt = new T.Mesh(facet(new T.BoxGeometry(0.018, 0.072, 0.088), [1, 1, 1]), vestFleeceMat);
      pkt.position.set(side * (pSl.rx + 0.036), pSl.y - 0.02, pSl.z);
      const pull = new T.Mesh(new T.OctahedronGeometry(0.013, 0), goldMat);
      pull.position.set(side * (pSl.rx + 0.048), pSl.y + 0.01, pSl.z + 0.03);
      vestGrp.add(pkt, pull);
    });
    const zipPts = [0.02, 0.14, 0.26, 0.36].map((z) => {
      const s = this._evalTorsoSlice(z);
      return new T.Vector3(0, s.y - (s.ry + 0.034) * 1.08, s.z);
    });
    const zipGeo = new T.TubeGeometry(new T.CatmullRomCurve3(zipPts), 10, 0.009, 6, false);
    const vestZip = new T.Mesh(zipGeo, goldMat);
    vestGrp.add(vestShell, vestCollar, vestHem, vestZip);
    vestGrp.visible = false;
    r.torsoGroup.add(vestGrp);
    tops.vest = vestGrp;

    // 2. DENIM / PILOT JACKET — tailored lofted coat + shearling lapels + shoulder epaulets + waist hem + chest flap pockets
    const jacketGrp = new T.Group();
    const jktMat = this._makeSpiritFoxMaterial(0x818cf8, 0x3730a3, 0x1e1b4b, 0xe0e7ff, 0.76);
    const jktShearMat = this._makeSpiritFoxMaterial(0xfffbeb, 0xe2e8f0, 0x94a3b8, 0xffffff, 0.68);
    const jktShellGeo = this._createTorsoGarmentShell([-0.08, 0.02, 0.12, 0.22, 0.32, 0.38], 0.025, 16);
    const jktShell = new T.Mesh(facet(jktShellGeo, [0.97, 0.97, 1.0]), jktMat);
    jktMat.side = T.DoubleSide;
    const jHemSl = this._evalTorsoSlice(-0.08);
    const jktHem = new T.Mesh(facet(new T.TorusGeometry(jHemSl.rx + 0.026, 0.017, 6, 18), [1, 1, 1]), jktShearMat);
    jktHem.position.set(0, jHemSl.y, jHemSl.z);
    const jColSl = this._evalTorsoSlice(0.36);
    [-1, 1].forEach((side) => {
      const lapel = new T.Mesh(facet(new T.BoxGeometry(0.082, 0.022, 0.125), [1, 1, 1]), jktShearMat);
      lapel.position.set(side * 0.095, jColSl.y + jColSl.ry * 0.88, jColSl.z - 0.04);
      lapel.rotation.set(0.32, side * -0.18, side * -0.52);
      const epaulet = new T.Mesh(facet(new T.BoxGeometry(0.068, 0.014, 0.085), [1, 1, 1]), jktShearMat);
      epaulet.position.set(side * 0.175, jColSl.y + jColSl.ry * 0.66, jColSl.z - 0.10);
      epaulet.rotation.z = side * -0.58;
      const eBtn = new T.Mesh(new T.SphereGeometry(0.012, 6, 6), goldMat);
      eBtn.position.set(side * 0.195, jColSl.y + jColSl.ry * 0.64, jColSl.z - 0.06);
      const pkSl = this._evalTorsoSlice(0.18);
      const pkt = new T.Mesh(facet(new T.BoxGeometry(0.018, 0.068, 0.088), [1, 1, 1]), jktShearMat);
      pkt.position.set(side * (pkSl.rx + 0.032), pkSl.y + 0.01, pkSl.z);
      const stud = new T.Mesh(new T.SphereGeometry(0.011, 6, 6), goldMat);
      stud.position.set(side * (pkSl.rx + 0.044), pkSl.y + 0.03, pkSl.z);
      jacketGrp.add(lapel, epaulet, eBtn, pkt, stud);
    });
    const backSeam = new T.Mesh(new T.BoxGeometry(0.014, 0.014, 0.42), jktShearMat);
    backSeam.position.set(0, 0.255, 0.14);
    backSeam.rotation.x = -0.34;
    jacketGrp.add(jktShell, jktHem, backSeam);
    jacketGrp.visible = false;
    r.torsoGroup.add(jacketGrp);
    tops.jacket = jacketGrp;

    // 3. CHUNKY KNIT SCARF — double-wrapped neck ring + dual curved draped chest tails hugging chest slope + fringe tassels
    const scarfGrp = new T.Group();
    const scarfMat = this._makeSpiritFoxMaterial(0xfb7185, 0xe11d48, 0x881337, 0xffe4e6, 0.76);
    const scarfCreamMat = this._makeSpiritFoxMaterial(0xfff1f2, 0xfecdd3, 0xf43f5e, 0xffffff, 0.68);
    const sSl = this._evalTorsoSlice(0.43);
    const sWrapA = new T.Mesh(facet(new T.TorusGeometry(sSl.rx + 0.025, 0.040, 8, 20), [1, 0.96, 0.98]), scarfMat);
    sWrapA.position.set(0, sSl.y - 0.01, sSl.z + 0.01);
    sWrapA.rotation.x = 0.88;
    const sWrapB = new T.Mesh(facet(new T.TorusGeometry(sSl.rx + 0.040, 0.032, 7, 20), [1, 0.98, 0.98]), scarfCreamMat);
    sWrapB.position.set(0, sSl.y - 0.045, sSl.z - 0.015);
    sWrapB.rotation.set(0.88, 0, 0.35);
    // Curved draped front tails hugging chest slope smoothly
    const buildScarfTail = (xOff, endZ, width, lenScale) => {
      const curvePts = [0.43, 0.37, 0.31, 0.25].map((z, idx) => {
        const ts = this._evalTorsoSlice(z);
        return new T.Vector3(
          xOff * (1 + idx * 0.14),
          ts.y - (ts.ry + 0.048) * 1.02 - idx * 0.028 * lenScale,
          z + 0.022
        );
      });
      const tailGeo = new T.TubeGeometry(new T.CatmullRomCurve3(curvePts), 10, width, 6, false);
      tailGeo.scale(1.25, 0.45, 1.0);
      const tailMesh = new T.Mesh(facet(tailGeo, [1, 0.97, 0.98]), scarfMat);
      const endPt = curvePts[curvePts.length - 1];
      const stripe = new T.Mesh(facet(new T.BoxGeometry(width * 2.4, 0.028, 0.028), [1, 0.99, 0.99]), scarfCreamMat);
      stripe.position.set(endPt.x * 1.25, endPt.y * 0.45 + 0.01, endPt.z);
      const grp = new T.Group();
      grp.add(tailMesh, stripe);
      for (let f = -1; f <= 1; f++) {
        const fr = new T.Mesh(new T.CylinderGeometry(0.007, 0.004, 0.046, 5), scarfCreamMat);
        fr.position.set(endPt.x * 1.25 + f * 0.022, endPt.y * 0.45 - 0.032, endPt.z);
        grp.add(fr);
      }
      return grp;
    };
    scarfGrp.add(sWrapA, sWrapB, buildScarfTail(0.068, 0.24, 0.036, 1.05), buildScarfTail(-0.048, 0.27, 0.030, 0.78));
    scarfGrp.visible = false;
    r.torsoGroup.add(scarfGrp);
    tops.scarf = scarfGrp;

    // =========================================================================
    // SHOES — Sculpted Chelsea Rain Boots & Low-Top Athletic Sneakers (all 4 paws)
    // =========================================================================
    const bootMat = this._makeSpiritFoxMaterial(0xfef08a, 0xeab308, 0xa16207, 0xffffff, 0.80);
    const bootDarkMat = this._makeSpiritFoxMaterial(0x92400e, 0x451a03, 0x1c0a00, 0xd97706, 0.65);
    const snkMat = this._makeSpiritFoxMaterial(0xfda4af, 0xf43f5e, 0x9f1239, 0xffe4e6, 0.76);
    const snkSoleMat = this._makeSpiritFoxMaterial(0xffffff, 0xe2e8f0, 0x94a3b8, 0xffffff, 0.65);
    [r.legFL, r.legFR, r.legBL, r.legBR].forEach((leg) => {
      if (!leg || !leg.anklePivot) return;
      const bootGrp = new T.Group();
      const bVamp = new T.Mesh(facet(new T.SphereGeometry(0.046, 10, 8), [1, 0.98, 0.92]), bootMat);
      bVamp.scale.set(0.98, 0.68, 1.56);
      bVamp.position.set(0, -0.008, 0.036);
      const bShaft = new T.Mesh(facet(new T.CylinderGeometry(0.045, 0.048, 0.095, 10), [1, 0.98, 0.92]), bootMat);
      bShaft.position.set(0, 0.038, 0.004);
      const bCuff = new T.Mesh(facet(new T.TorusGeometry(0.046, 0.008, 6, 14), [1, 1, 1]), snkSoleMat);
      bCuff.rotation.x = Math.PI * 0.5;
      bCuff.position.set(0, 0.084, 0.004);
      [-1, 1].forEach((gs) => {
        const gore = new T.Mesh(new T.BoxGeometry(0.008, 0.046, 0.036), bootDarkMat);
        gore.position.set(gs * 0.044, 0.046, 0.004);
        bootGrp.add(gore);
      });
      const bStrap = new T.Mesh(new T.TorusGeometry(0.049, 0.007, 5, 14), bootDarkMat);
      bStrap.rotation.x = Math.PI * 0.5;
      bStrap.position.set(0, 0.028, 0.006);
      const bBuckle = new T.Mesh(new T.BoxGeometry(0.014, 0.022, 0.020), goldMat);
      bBuckle.position.set(0.050, 0.028, 0.010);
      const bPull = new T.Mesh(new T.BoxGeometry(0.018, 0.028, 0.012), bootDarkMat);
      bPull.position.set(0, 0.092, -0.040);
      const bSole = new T.Mesh(facet(new T.CylinderGeometry(0.048, 0.050, 0.018, 12), [1, 1, 1]), bootDarkMat);
      bSole.scale.set(0.98, 1.0, 1.54);
      bSole.position.set(0, -0.036, 0.036);
      bootGrp.add(bVamp, bShaft, bCuff, bStrap, bBuckle, bPull, bSole);
      bootGrp.visible = false;
      leg.anklePivot.add(bootGrp);

      const snkGrp = new T.Group();
      const sUpper = new T.Mesh(facet(new T.SphereGeometry(0.046, 10, 8), [1, 0.96, 0.98]), snkMat);
      sUpper.scale.set(0.96, 0.64, 1.56);
      sUpper.position.set(0, -0.004, 0.034);
      const sCollar = new T.Mesh(facet(new T.TorusGeometry(0.041, 0.010, 6, 12), [1, 1, 1]), snkSoleMat);
      sCollar.rotation.x = Math.PI * 0.5;
      sCollar.position.set(0, 0.022, 0.004);
      const sSole = new T.Mesh(facet(new T.CylinderGeometry(0.048, 0.051, 0.022, 12), [1, 1, 1]), snkSoleMat);
      sSole.scale.set(0.98, 1.0, 1.58);
      sSole.position.set(0, -0.030, 0.038);
      const sToe = new T.Mesh(new T.SphereGeometry(0.044, 10, 7), snkSoleMat);
      sToe.scale.set(0.95, 0.52, 0.68);
      sToe.position.set(0, -0.016, 0.088);
      [0.016, 0.038, 0.058].forEach((lz, li) => {
        const lace = new T.Mesh(new T.BoxGeometry(0.048, 0.006, 0.010), snkSoleMat);
        lace.position.set(0, 0.026 - li * 0.006, lz);
        lace.rotation.z = li % 2 === 0 ? 0.14 : -0.14;
        snkGrp.add(lace);
      });
      [-1, 1].forEach((ss) => {
        const stripe = new T.Mesh(new T.BoxGeometry(0.008, 0.016, 0.072), snkSoleMat);
        stripe.position.set(ss * 0.044, -0.006, 0.036);
        stripe.rotation.x = 0.14;
        snkGrp.add(stripe);
      });
      const sHeel = new T.Mesh(new T.BoxGeometry(0.038, 0.028, 0.016), goldMat);
      sHeel.position.set(0, -0.002, -0.036);
      snkGrp.add(sUpper, sCollar, sSole, sToe, sHeel);
      snkGrp.visible = false;
      leg.anklePivot.add(snkGrp);

      shoesList.push({ boots: bootGrp, sneakers: snkGrp });
    });

    // =========================================================================
    // NECKWEAR — Anatomically contoured around _evalCollarNeckSlice(0.45)
    // =========================================================================
    const necks = {};
    const neckMount = r.collarGroup?.parent || r.torsoGroup;
    const sNeck = this._evalCollarNeckSlice(0.445);
    const neckTilt = 0.88;

    // 1. DEFAULT DOG BANDANA — snug folded collar wrap + chest-hugging curved triangular bib + flush gold hem + nape knot tails
    const bandanaGrp = new T.Group();
    const bandanaMat = this._makeSpiritFoxMaterial(0xfb7185, 0xe11d48, 0x881337, 0xffe4e6, 0.78);
    const sBand = this._evalCollarNeckSlice(0.456);
    const bandanaBand = new T.Mesh(
      facet(this._createFlatCollarBandGeometry(0.440, 0.474, -0.002, 0.009), [1.0, 0.94, 0.95]),
      bandanaMat
    );
    // Compute exact front-lower anchor directly on the collar ring so bib joins seamlessly with ZERO gap
    const rColFront = sBand.rx + 0.028;
    const bibTopY = sBand.y - rColFront * Math.cos(neckTilt) + 0.006;
    const bibTopZ = sBand.zLocal + rColFront * Math.sin(neckTilt);
    const bibRows = [
      { y: bibTopY, z: bibTopZ + 0.004, halfW: 0.145, curve: 0.026 },
      { y: bibTopY - 0.052, z: bibTopZ + 0.026, halfW: 0.122, curve: 0.028 },
      { y: bibTopY - 0.106, z: bibTopZ + 0.036, halfW: 0.086, curve: 0.024 },
      { y: bibTopY - 0.158, z: bibTopZ + 0.030, halfW: 0.044, curve: 0.016 },
      { y: bibTopY - 0.200, z: bibTopZ + 0.016, halfW: 0.006, curve: 0.004 },
    ];
    const bibCols = 6;
    const bPos = [], bIdx = [];
    const evalBibPt = (row, u) => {
      const x = u * row.halfW;
      const arch = Math.cos(u * Math.PI * 0.5);
      return [x, row.y, row.z + arch * row.curve];
    };
    for (let ri = 0; ri < bibRows.length; ri++) {
      for (let ci = 0; ci <= bibCols; ci++) {
        const u = (ci / bibCols) * 2 - 1;
        bPos.push(...evalBibPt(bibRows[ri], u));
      }
    }
    const bRow = bibCols + 1;
    for (let ri = 0; ri < bibRows.length - 1; ri++) {
      for (let ci = 0; ci < bibCols; ci++) {
        const a = ri * bRow + ci, b = a + bRow, c = a + 1, d = b + 1;
        bIdx.push(a, b, c, c, b, d);
      }
    }
    const bibGeo = new T.BufferGeometry();
    bibGeo.setAttribute("position", new T.Float32BufferAttribute(bPos, 3));
    bibGeo.setIndex(bIdx);
    bandanaMat.side = T.DoubleSide;
    const bandanaBib = new T.Mesh(facet(bibGeo, [1.0, 0.96, 0.96]), bandanaMat);
    // Flush gold stitched hem trim tracing the exact outer V-edge of the bib
    const hemPtsL = bibRows.map((rw) => {
      const p0 = evalBibPt(rw, -1);
      return new T.Vector3(p0[0], p0[1], p0[2] + 0.004);
    });
    const hemPtsR = bibRows.slice().reverse().map((rw) => {
      const p0 = evalBibPt(rw, 1);
      return new T.Vector3(p0[0], p0[1], p0[2] + 0.004);
    });
    const hemGeo = new T.TubeGeometry(new T.CatmullRomCurve3([...hemPtsL, ...hemPtsR]), 22, 0.007, 6, false);
    const bandanaHem = new T.Mesh(hemGeo, goldMat);
    // Crisp knotted ribbon tails sitting naturally at the back nape
    const napeBase = { y: sBand.y + sBand.ry * 0.88, z: sBand.zLocal - 0.13 };
    const knotCenter = new T.Mesh(facet(new T.OctahedronGeometry(0.032, 0), [1, 0.95, 0.96]), bandanaMat);
    knotCenter.position.set(0, napeBase.y, napeBase.z);
    [-1, 1].forEach((side) => {
      const tail = new T.Mesh(facet(new T.ConeGeometry(0.024, 0.115, 4), [1, 0.95, 0.95]), bandanaMat);
      tail.scale.set(1.0, 1.0, 0.34);
      tail.position.set(side * 0.038, napeBase.y - 0.020, napeBase.z - 0.048);
      tail.rotation.set(-1.12, side * 0.32, side * 0.42);
      bandanaGrp.add(tail);
    });
    bandanaGrp.add(bandanaBand, bandanaBib, bandanaHem, knotCenter);
    bandanaGrp.visible = false;
    neckMount.add(bandanaGrp);
    necks.bandana = bandanaGrp;

    // 2. ROYAL RUFF — sculpted wavy sinusoidal pleated Elizabethan collar sitting proud & clear outside the neck
    const ruffGrp = new T.Group();
    const ruffMat = this._makeSpiritFoxMaterial(0xfffbeb, 0xfef08a, 0xd97706, 0xffffff, 0.80);
    const ruffVelvetMat = this._makeSpiritFoxMaterial(0x818cf8, 0x4338ca, 0x1e1b4b, 0xe0e7ff, 0.72);
    const ruffPivot = new T.Group();
    ruffPivot.position.set(0, sBand.y + 0.012, sBand.zLocal + 0.012);
    ruffPivot.rotation.x = neckTilt - 0.10;
    const rSegs = 48, rRings = 4, pleats = 12;
    const rPos = [], rIdx = [];
    for (let ri = 0; ri < rRings; ri++) {
      const u = ri / (rRings - 1);
      const rad = 0.195 + u * 0.175;
      for (let s = 0; s <= rSegs; s++) {
        const th = (s / rSegs) * Math.PI * 2;
        const wave = Math.sin(th * pleats) * (0.014 + u * 0.048);
        const flareR = rad * (1.0 + Math.cos(th * pleats) * 0.045 * u);
        rPos.push(Math.cos(th) * flareR, Math.sin(th) * flareR * 0.98, wave);
      }
    }
    const rRow = rSegs + 1;
    for (let ri = 0; ri < rRings - 1; ri++) {
      for (let s = 0; s < rSegs; s++) {
        const a = ri * rRow + s, b = a + rRow, c = a + 1, d = b + 1;
        rIdx.push(a, c, b, c, d, b);
      }
    }
    const ruffGeo = new T.BufferGeometry();
    ruffGeo.setAttribute("position", new T.Float32BufferAttribute(rPos, 3));
    ruffGeo.setIndex(rIdx);
    ruffMat.side = T.DoubleSide;
    const ruffMesh = new T.Mesh(facet(ruffGeo, [1, 0.99, 0.95]), ruffMat);
    const ruffBand = new T.Mesh(new T.TorusGeometry(0.198, 0.024, 7, 20), ruffVelvetMat);
    ruffPivot.add(ruffMesh, ruffBand);
    for (let i = 0; i < pleats; i++) {
      const th = (i / pleats) * Math.PI * 2 + Math.PI / (pleats * 2);
      const bead = new T.Mesh(new T.SphereGeometry(0.014, 6, 6), pearlMat);
      bead.position.set(Math.cos(th) * 0.375, Math.sin(th) * 0.368, Math.sin(th * pleats) * 0.062);
      ruffPivot.add(bead);
    }
    ruffGrp.add(ruffPivot);
    ruffGrp.visible = false;
    neckMount.add(ruffGrp);
    necks.ruff = ruffGrp;

    // 3. CONE OF SHAME — translucent frosted acrylic vet cone + padded white inner neck cuff + radial snap fasteners + double lip rim
    const coneGrp = new T.Group();
    const coneMat = new T.MeshBasicMaterial({
      color: 0xbae6fd,
      transparent: true,
      opacity: 0.38,
      side: T.DoubleSide,
      depthWrite: false,
    });
    const coneRimMat = this._makeSpiritFoxMaterial(0xf0f9ff, 0x38bdf8, 0x0369a1, 0xffffff, 0.82);
    const conePivot = new T.Group();
    conePivot.position.set(0, sBand.y + 0.025, sBand.zLocal + 0.075);
    conePivot.rotation.x = Math.PI * 0.5 - 0.36;
    const coneShell = new T.Mesh(new T.CylinderGeometry(0.455, 0.198, 0.43, 24, 1, true), coneMat);
    const coneRim = new T.Mesh(new T.TorusGeometry(0.455, 0.013, 6, 28), coneRimMat);
    coneRim.rotation.x = Math.PI * 0.5;
    coneRim.position.y = 0.215;
    const coneRimInner = new T.Mesh(new T.TorusGeometry(0.440, 0.007, 5, 28), pearlMat);
    coneRimInner.rotation.x = Math.PI * 0.5;
    coneRimInner.position.y = 0.205;
    const coneNeckPad = new T.Mesh(new T.TorusGeometry(0.198, 0.022, 8, 22), pearlMat);
    coneNeckPad.rotation.x = Math.PI * 0.5;
    coneNeckPad.position.y = -0.215;
    [0, 1, 2].forEach((k) => {
      const snap = new T.Mesh(new T.CylinderGeometry(0.014, 0.014, 0.010, 8), darkMetalMat);
      const u = 0.24 + k * 0.25;
      const rr = 0.198 + u * (0.455 - 0.198);
      snap.position.set(0, -0.215 + u * 0.43, -rr);
      snap.rotation.x = Math.PI * 0.5;
      conePivot.add(snap);
    });
    conePivot.add(coneShell, coneRim, coneRimInner, coneNeckPad);
    coneGrp.add(conePivot);
    coneGrp.visible = false;
    neckMount.add(coneGrp);
    necks.cone = coneGrp;

    this._wardrobeMeshes = { hats, tops, necks, shoesList };
    this._applyWardrobeVisibility();
  },

  _applyWardrobeVisibility() {
    const wm = this._wardrobeMeshes;
    if (!wm) return;
    const w = this._wardrobe || {};
    Object.entries(wm.hats || {}).forEach(([id, mesh]) => {
      if (mesh) mesh.visible = w.hat === id;
    });
    Object.entries(wm.tops || {}).forEach(([id, mesh]) => {
      if (mesh) mesh.visible = w.top === id;
    });
    Object.entries(wm.necks || {}).forEach(([id, mesh]) => {
      if (mesh) mesh.visible = w.neck === id;
    });
    if (this._rig?.collarGroup) {
      this._rig.collarGroup.visible = w.neck === "collar";
    }
    (wm.shoesList || []).forEach((pair) => {
      if (pair.boots) pair.boots.visible = w.shoes === "boots";
      if (pair.sneakers) pair.sneakers.visible = w.shoes === "sneakers";
    });
    if (typeof HoraceChat !== "undefined" && HoraceChat.syncPlayDrawerState) {
      HoraceChat.syncPlayDrawerState();
    }
  },

  toggleOutfitItem(slot, itemId) {
    if (!this.active) this.summon();
    if (!["hat", "top", "neck", "shoes"].includes(slot)) return null;
    this._wardrobe[slot] = this._wardrobe[slot] === itemId ? null : itemId;
    this._saveWardrobePrefs();
    this._applyWardrobeVisibility();
    this._emitSparks(9, true);

    const reactions = {
      bandana: ["ready for adventure!", "classic dog bandana energy"],
      collar: ["jingle check~ hear that star?", "fancy collar mode unlocked"],
      ruff: ["thou shall complete thy tasks!", "feeling slightly dramatic now"],
      cone: ["hey... why is everything echoing", "i promise i won't chew the cables"],
      wizard: ["local model casting focus spells", "+3 arcane ram bonus"],
      beanie: ["maximum cozy rack vibes", "ear warmers deployed"],
      cap: ["sunlight? never heard of it", "casual walk-mode engaged"],
      vest: ["puffer armor ready", "toasty silicon core"],
      jacket: ["denim chic~", "feeling unreasonably cool"],
      scarf: ["wrapped up snug!", "winter compile protection"],
      boots: ["puddle-proof paws!", "stomp stomp"],
      sneakers: ["zoomies speed +15%", "fresh kicks check"],
    };
    const activeId = this._wardrobe[slot];
    if (activeId && reactions[activeId]) {
      const pool = reactions[activeId];
      this._showEmote(pool[Math.floor(Math.random() * pool.length)]);
      if (activeId === "cone") this._yawnTimer = 0.0;
    } else if (activeId) {
      this._showEmote("ooh cozy!");
    } else {
      this._showEmote("poof~");
    }
    this.scaleSpring = { x: 0.94, y: 1.09, z: 0.94 };
    if (typeof App !== "undefined" && App.haptic) App.haptic("light", true);
    return this._wardrobe[slot];
  },

  clearWardrobe() {
    this._wardrobe = { hat: null, top: null, neck: null, shoes: null };
    this._saveWardrobePrefs();
    this._applyWardrobeVisibility();
    this._showEmote("all clear~");
    if (typeof App !== "undefined" && App.haptic) App.haptic("tick", true);
  },

  _buildActivityObjects() {
    const T = THREE;
    const p = this._getThemePalette();
    const glowTex = this._createGlowTexture();
    const starTex = this._createStarTexture();

    const ballMat = this._makeSpiritFoxMaterial(0xfef08a, 0xf97316, 0x9a3412, 0xffffff, 0.72);
    const ballGeo = this._facetizeCrystalGeometry(new T.SphereGeometry(0.195, 14, 10), (cx, cy, cz, nx, ny, nz, triIdx) => {
      return triIdx % 2 === 0 ? [1.0, 0.96, 0.85] : [1.0, 0.84, 0.72];
    });
    const ballMesh = new T.Mesh(ballGeo, ballMat);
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

    // Winged bioluminescent 3D firefly (head, thorax, glowing lantern abdomen, fluttering translucent wings)
    const flyGroup = new T.Group();
    flyGroup.visible = false;

    const chitinMat = new T.MeshBasicMaterial({ color: 0x2c1b12 });
    const flyHead = new T.Mesh(new T.SphereGeometry(0.032, 8, 6), chitinMat);
    flyHead.position.set(0, 0.008, 0.058);
    const flyThorax = new T.Mesh(new T.SphereGeometry(0.042, 8, 6), chitinMat);
    flyThorax.scale.set(0.92, 0.85, 1.35);
    flyThorax.position.set(0, 0.005, 0.012);

    const antennaGeo = new T.CylinderGeometry(0.003, 0.005, 0.048, 5);
    for (const s of [-1, 1]) {
      const ant = new T.Mesh(antennaGeo, chitinMat);
      ant.position.set(s * 0.015, 0.032, 0.075);
      ant.rotation.set(0.75, 0, s * -0.42);
      flyGroup.add(ant);
    }

    const flyLanternMat = this._makePropGlowMaterial(0xfef9c3, 0xa3e635, 0.98);
    const flyLantern = new T.Mesh(new T.SphereGeometry(0.056, 10, 8), flyLanternMat);
    flyLantern.scale.set(0.92, 0.88, 1.42);
    flyLantern.position.set(0, -0.004, -0.058);

    const wingMat = new T.MeshBasicMaterial({
      color: 0xecfccb,
      transparent: true,
      opacity: 0.80,
      side: T.DoubleSide,
      blending: T.AdditiveBlending,
      depthWrite: false,
    });
    const wingGeo = new T.SphereGeometry(0.068, 8, 6);
    const wingL = new T.Group();
    wingL.position.set(-0.022, 0.024, 0.015);
    const wingLMesh = new T.Mesh(wingGeo, wingMat);
    wingLMesh.scale.set(0.62, 0.028, 1.32);
    wingLMesh.position.set(-0.044, 0, -0.020);
    wingLMesh.rotation.y = 0.25;
    wingL.add(wingLMesh);

    const wingR = new T.Group();
    wingR.position.set(0.022, 0.024, 0.015);
    const wingRMesh = new T.Mesh(wingGeo, wingMat);
    wingRMesh.scale.set(0.62, 0.028, 1.32);
    wingRMesh.position.set(0.044, 0, -0.020);
    wingRMesh.rotation.y = -0.25;
    wingR.add(wingRMesh);

    const flyGlow = new T.Sprite(
      new T.SpriteMaterial({
        map: glowTex,
        color: 0xd9f99d,
        transparent: true,
        opacity: 0.90,
        blending: T.AdditiveBlending,
        depthWrite: false,
      })
    );
    flyGlow.scale.set(0.58, 0.58, 1);
    flyLantern.add(flyGlow);

    flyGroup.add(flyHead, flyThorax, flyLantern, wingL, wingR);
    this._scene.add(flyGroup);
    this._firefly.mesh = flyGroup;
    this._firefly.glow = flyGlow;
    this._firefly.wingL = wingL;
    this._firefly.wingR = wingR;
    this._firefly.lantern = flyLantern;

    // Glowing Crystal Star Berry Treat (tossed on backdrop right-click / hold or chat prompt)
    const treatMat = this._makePropGlowMaterial(0xfecdd3, 0xf59e0b, 0.96);
    const treatMesh = new T.Mesh(new T.OctahedronGeometry(0.115, 0), treatMat);
    treatMesh.scale.set(1.05, 0.88, 1.05);
    treatMesh.visible = false;
    const treatGlow = new T.Sprite(
      new T.SpriteMaterial({
        map: starTex,
        color: 0xfb7185,
        transparent: true,
        opacity: 0.88,
        blending: T.AdditiveBlending,
        depthWrite: false,
      })
    );
    treatGlow.scale.set(0.56, 0.56, 1);
    treatMesh.add(treatGlow);
    this._scene.add(treatMesh);
    this._starTreat.mesh = treatMesh;
    this._starTreat.glow = treatGlow;

    // 4. Spawnable Pet Bed (larger plush tiered bolster + compressible cushion + quilted pom-tassels)
    const bedGrp = new T.Group();
    bedGrp.visible = false;
    bedGrp.scale.setScalar(1.14);
    const bedMat = this._makeSpiritFoxMaterial(0xede9fe, 0x8b5cf6, 0x4c1d95, 0xfbcfe8, 0.65);
    const bedCushionMat = this._makeSpiritFoxMaterial(0xfff1f2, 0xf9a8d4, 0x9d174d, 0xffffff, 0.55);
    const bedBlanketMat = this._makeSpiritFoxMaterial(0xf5d0fe, 0xc084fc, 0x6b21a8, 0xfef08a, 0.52);
    const bedRim = new T.Mesh(
      this._facetizeCrystalGeometry(new T.TorusGeometry(0.66, 0.16, 8, 18), () => [0.96, 0.92, 1.0]),
      bedMat
    );
    bedRim.rotation.x = Math.PI * 0.5;
    bedRim.scale.set(1.24, 0.90, 0.68);
    bedRim.position.y = 0.07;
    const bedCushion = new T.Mesh(
      this._facetizeCrystalGeometry(new T.CylinderGeometry(0.64, 0.68, 0.12, 16), () => [1.0, 0.96, 0.98]),
      bedCushionMat
    );
    bedCushion.scale.set(1.16, 1.0, 0.84);
    bedCushion.position.y = 0.02;
    const bedPillow = new T.Mesh(
      this._facetizeCrystalGeometry(new T.SphereGeometry(0.22, 10, 8), () => [1.0, 0.95, 1.0]),
      bedBlanketMat
    );
    bedPillow.scale.set(1.35, 0.42, 0.82);
    bedPillow.position.set(-0.34, 0.09, -0.06);
    bedPillow.rotation.z = -0.14;
    const bedGlow = new T.Sprite(
      new T.SpriteMaterial({
        map: glowTex,
        color: 0xc4b5fd,
        transparent: true,
        opacity: 0.42,
        blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
        depthWrite: false,
      })
    );
    bedGlow.scale.set(2.4, 1.25, 1);
    bedGlow.position.y = -0.02;
    const tasselMat = this._makeSpiritFoxMaterial(0xfef9c3, 0xfbbf24, 0x92400e, 0xffffff, 0.80);
    [[-0.78, 0.04, 0.36], [0.78, 0.04, 0.36], [-0.76, 0.04, -0.36], [0.76, 0.04, -0.36]].forEach(([tx, ty, tz]) => {
      const tassel = new T.Mesh(new T.OctahedronGeometry(0.055, 0), tasselMat);
      tassel.position.set(tx, ty, tz);
      bedGrp.add(tassel);
    });
    bedGrp.add(bedGlow, bedCushion, bedRim, bedPillow);
    // Gold bolster piping seam + secondary plush mini star-pillow
    const bedPiping = new T.Mesh(new T.TorusGeometry(0.66, 0.018, 6, 22), tasselMat);
    bedPiping.rotation.x = Math.PI * 0.5;
    bedPiping.scale.set(1.24, 0.90, 1.0);
    bedPiping.position.y = 0.165;
    const starPillow = new T.Mesh(
      this._facetizeCrystalGeometry(new T.OctahedronGeometry(0.115, 0), () => [1.0, 0.96, 0.88]),
      tasselMat
    );
    starPillow.scale.set(1.15, 0.44, 1.15);
    starPillow.position.set(0.32, 0.095, -0.14);
    starPillow.rotation.y = 0.42;
    bedGrp.add(bedPiping, starPillow);
    this._scene.add(bedGrp);
    this._sceneObjects.bed.group = bedGrp;
    this._sceneObjects.bed.glow = bedGlow;
    this._sceneObjects.bed.cushion = bedCushion;

    // 5. Spawnable Splash Pad (crystal aquatic pad + shimmering rim + ripples + fountain mist)
    const splashGrp = new T.Group();
    splashGrp.visible = false;
    const padRimMat = this._makeSpiritFoxMaterial(0xbae6fd, 0x0284c7, 0x0c4a6e, 0xe0f2fe, 0.72);
    const padWaterMat = new T.MeshBasicMaterial({
      color: 0x38bdf8,
      transparent: true,
      opacity: 0.68,
      side: T.DoubleSide,
    });
    const padRim = new T.Mesh(
      this._facetizeCrystalGeometry(new T.TorusGeometry(0.68, 0.09, 7, 18), () => [0.92, 0.98, 1.0]),
      padRimMat
    );
    padRim.rotation.x = Math.PI * 0.5;
    padRim.scale.set(1.24, 0.88, 0.58);
    padRim.position.y = 0.025;
    const padPool = new T.Mesh(new T.CircleGeometry(0.66, 22), padWaterMat);
    padPool.rotation.x = -Math.PI * 0.5;
    padPool.scale.set(1.22, 0.86, 1);
    padPool.position.y = 0.028;
    const padGlow = new T.Sprite(
      new T.SpriteMaterial({
        map: glowTex,
        color: 0x38bdf8,
        transparent: true,
        opacity: 0.36,
        blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
        depthWrite: false,
      })
    );
    padGlow.scale.set(2.3, 1.15, 1);
    // Scalloped bumper ribs + centre aquatic starfish emblem
    for (let i = 0; i < 8; i++) {
      const ba = (i / 8) * Math.PI * 2;
      const rib = new T.Mesh(new T.SphereGeometry(0.085, 8, 6), padRimMat);
      rib.position.set(Math.cos(ba) * 0.68 * 1.22, 0.045, Math.sin(ba) * 0.68 * 0.86);
      rib.scale.set(1.0, 0.65, 1.0);
      splashGrp.add(rib);
    }
    const starDecal = new T.Mesh(
      new T.OctahedronGeometry(0.11, 0),
      new T.MeshBasicMaterial({ color: 0xfde047, transparent: true, opacity: 0.72 })
    );
    starDecal.scale.set(1.2, 0.14, 1.2);
    starDecal.position.set(-0.12, 0.032, 0.08);
    // Cute floating rubber ducky toy bobbing along the ripple ring
    const duckGrp = new T.Group();
    const duckMat = new T.MeshBasicMaterial({ color: 0xfde047 });
    const duckBody = new T.Mesh(new T.SphereGeometry(0.09, 10, 8), duckMat);
    duckBody.scale.set(1.0, 0.72, 1.24);
    const duckHead = new T.Mesh(new T.SphereGeometry(0.058, 10, 8), duckMat);
    duckHead.position.set(0, 0.072, 0.068);
    const duckBeak = new T.Mesh(new T.ConeGeometry(0.024, 0.048, 6), new T.MeshBasicMaterial({ color: 0xf97316 }));
    duckBeak.rotation.x = Math.PI * 0.5;
    duckBeak.position.set(0, 0.068, 0.125);
    // Duck eyes + folded wings for storybook charm
    const duckEyeMat = new T.MeshBasicMaterial({ color: 0x0f172a });
    const duckWingMat = new T.MeshBasicMaterial({ color: 0xfacc15 });
    [-1, 1].forEach((s) => {
      const eye = new T.Mesh(new T.SphereGeometry(0.010, 6, 6), duckEyeMat);
      eye.position.set(s * 0.032, 0.088, 0.106);
      const wing = new T.Mesh(new T.SphereGeometry(0.042, 6, 6), duckWingMat);
      wing.scale.set(0.42, 0.62, 1.25);
      wing.position.set(s * 0.078, 0.016, -0.008);
      duckGrp.add(eye, wing);
    });
    duckGrp.add(duckBody, duckHead, duckBeak);
    duckGrp.position.set(0.32, 0.075, -0.14);
    // Concentric pool mosaic accent ring inside splash floor
    const poolMosaic = new T.Mesh(
      new T.RingGeometry(0.36, 0.40, 22),
      new T.MeshBasicMaterial({ color: 0x7dd3fc, transparent: true, opacity: 0.45, side: T.DoubleSide })
    );
    poolMosaic.rotation.x = -Math.PI * 0.5;
    poolMosaic.scale.set(1.22, 0.86, 1);
    poolMosaic.position.y = 0.030;
    splashGrp.add(padGlow, padPool, poolMosaic, padRim, starDecal, duckGrp);
    this._sceneObjects.splash.duck = duckGrp;

    const splashRings = [];
    for (let i = 0; i < 3; i++) {
      const rm = new T.Mesh(
        new T.RingGeometry(0.16, 0.21, 20),
        new T.MeshBasicMaterial({ color: 0xe0f2fe, transparent: true, opacity: 0.65, side: T.DoubleSide, depthWrite: false })
      );
      rm.rotation.x = -Math.PI * 0.5;
      rm.position.y = 0.036;
      splashGrp.add(rm);
      splashRings.push({ mesh: rm, phase: i / 3 });
    }
    const splashDrops = [];
    for (let i = 0; i < 10; i++) {
      const dm = new T.Mesh(
        new T.OctahedronGeometry(0.052, 0),
        new T.MeshBasicMaterial({ color: i % 2 === 0 ? 0xe0f2fe : 0x7dd3fc, transparent: true, opacity: 0 })
      );
      splashGrp.add(dm);
      splashDrops.push({ mesh: dm, ang: (i / 10) * Math.PI * 2, phase: i * 0.35 });
    }
    this._scene.add(splashGrp);
    this._sceneObjects.splash.group = splashGrp;
    this._sceneObjects.splash.rings = splashRings;
    this._sceneObjects.splash.drops = splashDrops;
    this._sceneObjects.splash.glow = padGlow;

    // 6. Spawnable Star Lantern (arched tabletop stand + swinging golden star core)
    const lanternGrp = new T.Group();
    lanternGrp.visible = false;
    const standMat = this._makeSpiritFoxMaterial(0xe0e7ff, 0x6366f1, 0x1e1b4b, 0xfef08a, 0.78);
    const lanternCoreMat = new T.MeshBasicMaterial({ color: 0xfde047 });
    const lBase = new T.Mesh(
      this._facetizeCrystalGeometry(new T.CylinderGeometry(0.24, 0.30, 0.07, 10), () => [0.95, 0.95, 1.0]),
      standMat
    );
    lBase.position.y = 0.035;
    const lPost = new T.Mesh(
      this._facetizeCrystalGeometry(new T.CylinderGeometry(0.032, 0.044, 0.78, 8), () => [0.92, 0.95, 1.0]),
      standMat
    );
    lPost.position.set(-0.14, 0.42, 0);
    const lArm = new T.Mesh(
      this._facetizeCrystalGeometry(new T.CylinderGeometry(0.024, 0.028, 0.28, 8), () => [0.92, 0.95, 1.0]),
      standMat
    );
    lArm.rotation.z = -Math.PI * 0.44;
    lArm.position.set(-0.02, 0.79, 0);
    const lSwing = new T.Group();
    lSwing.position.set(0.11, 0.76, 0);
    const lCord = new T.Mesh(
      new T.CylinderGeometry(0.008, 0.008, 0.18, 6),
      standMat
    );
    lCord.position.y = -0.09;
    const lCore = new T.Mesh(
      this._facetizeCrystalGeometry(new T.OctahedronGeometry(0.14, 0), () => [1.0, 0.98, 0.85]),
      lanternCoreMat
    );
    lCore.scale.set(0.95, 1.25, 0.95);
    lCore.position.y = -0.24;
    const lGlow = new T.Sprite(
      new T.SpriteMaterial({
        map: glowTex,
        color: 0xfef08a,
        transparent: true,
        opacity: 0.78,
        blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
        depthWrite: false,
      })
    );
    lGlow.scale.set(1.25, 1.25, 1);
    lGlow.position.y = -0.24;
    const brassCapMat = this._makeSpiritFoxMaterial(0xfef9c3, 0xfbbf24, 0x78350f, 0xffffff, 0.88);
    const lCap = new T.Mesh(
      this._facetizeCrystalGeometry(new T.ConeGeometry(0.13, 0.10, 6), () => [1.0, 0.96, 0.85]),
      brassCapMat
    );
    lCap.position.y = -0.09;
    const lTassel = new T.Mesh(
      this._facetizeCrystalGeometry(new T.ConeGeometry(0.042, 0.13, 6), () => [1.0, 0.82, 0.85]),
      new T.MeshBasicMaterial({ color: 0xfb7185 })
    );
    lTassel.rotation.x = Math.PI;
    lTassel.position.y = -0.45;
    // Delicate wrought-iron cage ribs framing the glowing crystal star core
    const lCageRing = new T.Mesh(new T.TorusGeometry(0.145, 0.011, 5, 12), brassCapMat);
    lCageRing.rotation.x = Math.PI * 0.5;
    lCageRing.position.y = -0.355;
    for (let i = 0; i < 4; i++) {
      const ang = (i / 4) * Math.PI * 2;
      const strut = new T.Mesh(new T.CylinderGeometry(0.008, 0.008, 0.27, 5), brassCapMat);
      strut.position.set(Math.cos(ang) * 0.14, -0.23, Math.sin(ang) * 0.14);
      lSwing.add(strut);
    }
    lSwing.add(lCord, lCap, lCageRing, lGlow, lCore, lTassel);
    lanternGrp.add(lBase, lPost, lArm, lSwing);
    this._scene.add(lanternGrp);
    this._sceneObjects.lantern.group = lanternGrp;
    this._sceneObjects.lantern.swing = lSwing;
    this._sceneObjects.lantern.core = lCore;
    this._sceneObjects.lantern.glow = lGlow;

    // 7. Spawnable Yarn Ball (wound coral-rose crystal yarn orb + trailing thread curl)
    const yarnGrp = new T.Group();
    yarnGrp.visible = false;
    const yarnMat = this._makeSpiritFoxMaterial(0xffe4e6, 0xf43f5e, 0x881337, 0xfbcfe8, 0.62);
    const yarnStripeMat = this._makeSpiritFoxMaterial(0xfef2f2, 0xfb7185, 0x9f1239, 0xffffff, 0.56);
    const yarnSphere = new T.Mesh(
      this._facetizeCrystalGeometry(new T.SphereGeometry(0.24, 14, 10), () => [1.0, 0.93, 0.96]),
      yarnMat
    );
    yarnSphere.position.y = 0.24;
    const yarnBand = new T.Mesh(
      this._facetizeCrystalGeometry(new T.TorusGeometry(0.23, 0.036, 6, 18), () => [1.0, 0.96, 1.0]),
      yarnStripeMat
    );
    yarnBand.rotation.set(0.75, 0.45, 0.2);
    yarnSphere.add(yarnBand);
    const yarnBand2 = yarnBand.clone();
    yarnBand2.rotation.set(-0.65, 1.15, 0.4);
    yarnSphere.add(yarnBand2);
    const yarnBand3 = yarnBand.clone();
    yarnBand3.rotation.set(0.18, -0.82, 1.18);
    yarnSphere.add(yarnBand3);
    // Crossed wooden knitting needles with pastel bead stoppers tucked into the yarn
    const needleMat = this._makeSpiritFoxMaterial(0xfde68a, 0xd97706, 0x78350f, 0xffffff, 0.65);
    const beadMat = new T.MeshBasicMaterial({ color: 0xf9a8d4 });
    [[-0.08, 0.34, 0.04, 0.58], [0.09, 0.35, -0.04, -0.52]].forEach(([nx, ny, nz, rz]) => {
      const nGrp = new T.Group();
      const shaft = new T.Mesh(new T.CylinderGeometry(0.011, 0.016, 0.56, 6), needleMat);
      const knob = new T.Mesh(new T.SphereGeometry(0.032, 8, 6), beadMat);
      knob.position.y = 0.29;
      nGrp.add(shaft, knob);
      nGrp.position.set(nx, ny, nz);
      nGrp.rotation.set(0.16, 0.10, rz);
      yarnSphere.add(nGrp);
    });
    const yarnGlow = new T.Sprite(
      new T.SpriteMaterial({
        map: glowTex,
        color: 0xfb7185,
        transparent: true,
        opacity: 0.42,
        blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
        depthWrite: false,
      })
    );
    yarnGlow.scale.set(1.25, 0.72, 1);
    yarnGlow.position.y = 0.06;
    const strandMat = new T.MeshBasicMaterial({ color: 0xfb7185, transparent: true, opacity: 0.92 });
    const strandGeo = new T.BufferGeometry().setFromPoints([
      new T.Vector3(0, 0.06, 0),
      new T.Vector3(0.22, 0.04, 0.12),
      new T.Vector3(0.45, 0.03, 0.08),
    ]);
    const yarnStrand = new T.Line(strandGeo, strandMat);
    const yarnKnot = new T.Mesh(new T.SphereGeometry(0.04, 8, 6), strandMat);
    yarnKnot.position.set(0.45, 0.035, 0.08);
    yarnGrp.add(yarnGlow, yarnStrand, yarnKnot, yarnSphere);
    this._scene.add(yarnGrp);
    this._sceneObjects.yarn.group = yarnGrp;
    this._sceneObjects.yarn.mesh = yarnSphere;
    this._sceneObjects.yarn.band = yarnBand;
    this._sceneObjects.yarn.strand = yarnStrand;
    this._sceneObjects.yarn.knot = yarnKnot;
    this._sceneObjects.yarn.glow = yarnGlow;

    // 8. Spawnable Music Box (faceted jewel case + brass wind-up key + floating spinning crystal note)
    const mbGrp = new T.Group();
    mbGrp.visible = false;
    const mbBodyMat = this._makeSpiritFoxMaterial(0xfae8ff, 0xa855f7, 0x3b0764, 0xfde047, 0.74);
    const mbGoldMat = this._makeSpiritFoxMaterial(0xfef9c3, 0xfbbf24, 0x78350f, 0xffffff, 0.85);
    const mbBox = new T.Mesh(
      this._facetizeCrystalGeometry(new T.CylinderGeometry(0.28, 0.32, 0.24, 8), () => [0.96, 0.92, 1.0]),
      mbBodyMat
    );
    mbBox.position.y = 0.14;
    const mbLid = new T.Mesh(
      this._facetizeCrystalGeometry(new T.CylinderGeometry(0.29, 0.29, 0.05, 8), () => [1.0, 0.97, 1.0]),
      mbGoldMat
    );
    mbLid.position.set(0, 0.27, -0.02);
    mbLid.rotation.x = -0.35;
    // Glossy pale-silver inner mirror plate inside the hinged lid + corner gold studs
    const mbMirror = new T.Mesh(
      new T.CircleGeometry(0.22, 8),
      new T.MeshBasicMaterial({ color: 0xe0f2fe, transparent: true, opacity: 0.78, side: T.DoubleSide })
    );
    mbMirror.rotation.x = Math.PI * 0.5;
    mbMirror.position.set(0, -0.028, 0);
    mbLid.add(mbMirror);
    const mbBaseRim = new T.Mesh(new T.TorusGeometry(0.30, 0.016, 6, 8), mbGoldMat);
    mbBaseRim.rotation.x = Math.PI * 0.5;
    mbBaseRim.position.y = 0.03;
    mbGrp.add(mbBaseRim);
    const mbKey = new T.Mesh(
      this._facetizeCrystalGeometry(new T.TorusGeometry(0.065, 0.016, 5, 10), () => [1.0, 0.98, 0.90]),
      mbGoldMat
    );
    mbKey.position.set(0.32, 0.14, 0);
    mbKey.rotation.y = Math.PI * 0.5;
    const mbNote = new T.Mesh(
      this._facetizeCrystalGeometry(new T.OctahedronGeometry(0.11, 0), () => [1.0, 0.96, 1.0]),
      mbGoldMat
    );
    mbNote.scale.set(0.72, 1.35, 0.72);
    mbNote.position.y = 0.44;
    const mbGlow = new T.Sprite(
      new T.SpriteMaterial({
        map: glowTex,
        color: 0xe879f9,
        transparent: true,
        opacity: 0.55,
        blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
        depthWrite: false,
      })
    );
    mbGlow.scale.set(1.4, 1.4, 1);
    mbGlow.position.y = 0.44;
    const mbMotes = [];
    for (let i = 0; i < 4; i++) {
      const sp = new T.Sprite(
        new T.SpriteMaterial({
          map: starTex,
          color: i % 2 === 0 ? 0xfef08a : 0xf0abfc,
          transparent: true,
          opacity: 0,
          blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
          depthWrite: false,
        })
      );
      sp.scale.setScalar(0.18);
      mbGrp.add(sp);
      mbMotes.push({ sprite: sp, phase: i * 0.25 });
    }
    mbGrp.add(mbGlow, mbBox, mbLid, mbKey, mbNote);
    this._scene.add(mbGrp);
    this._sceneObjects.musicbox.group = mbGrp;
    this._sceneObjects.musicbox.note = mbNote;
    this._sceneObjects.musicbox.key = mbKey;
    this._sceneObjects.musicbox.glow = mbGlow;
    this._sceneObjects.musicbox.motes = mbMotes;

    // 9. Spawnable Hollow Cardboard Box (4 real thin outer walls + solid floor + flaps using warm kraft crystal shader!)
    const boxGrp = new T.Group();
    boxGrp.visible = false;
    const kraftMat = this._makeSpiritFoxMaterial(0xe3b888, 0xc78f56, 0x8f5d2d, 0xfef3c7, 0.52);
    const kraftDarkMat = this._makeSpiritFoxMaterial(0xc99662, 0xa8713c, 0x714720, 0xfde68a, 0.44);
    const boxInnerMat = new T.MeshBasicMaterial({ color: 0x5c381c });
    const tapeMat = new T.MeshBasicMaterial({ color: 0xf7e7c5, transparent: true, opacity: 0.90 });

    const bW = 1.24, bH = 0.62, bD = 0.88, wT = 0.036;
    const boxFloor = new T.Mesh(new T.BoxGeometry(bW, wT, bD), boxInnerMat);
    boxFloor.position.y = wT * 0.5;
    const wallB = new T.Mesh(this._facetizeCrystalGeometry(new T.BoxGeometry(bW, bH, wT), () => [0.95, 0.90, 0.84]), kraftDarkMat);
    wallB.position.set(0, bH * 0.5, -bD * 0.5 + wT * 0.5);
    const wallL = new T.Mesh(this._facetizeCrystalGeometry(new T.BoxGeometry(wT, bH, bD), () => [0.96, 0.92, 0.86]), kraftDarkMat);
    wallL.position.set(-bW * 0.5 + wT * 0.5, bH * 0.5, 0);
    const wallR = new T.Mesh(this._facetizeCrystalGeometry(new T.BoxGeometry(wT, bH, bD), () => [0.98, 0.94, 0.88]), kraftDarkMat);
    wallR.position.set(bW * 0.5 - wT * 0.5, bH * 0.5, 0);
    // Slightly lower front wall with clear lip so Cazz's chest, chin, eyes & ears peek crisply over the rim
    const frontH = bH * 0.80;
    const wallF = new T.Mesh(this._facetizeCrystalGeometry(new T.BoxGeometry(bW, frontH, wT), () => [1.0, 0.96, 0.90]), kraftMat);
    wallF.position.set(0, frontH * 0.5, bD * 0.5 - wT * 0.5);
    wallF.renderOrder = 3;
    const boxTape = new T.Mesh(new T.PlaneGeometry(bW + 0.01, 0.08), tapeMat);
    boxTape.position.set(0, frontH * 0.62, bD * 0.5 + 0.004);
    boxTape.renderOrder = 4;
    const boxStamp = new T.Mesh(
      new T.CircleGeometry(0.105, 14),
      new T.MeshBasicMaterial({ color: 0x8a4f25, transparent: true, opacity: 0.72 })
    );
    boxStamp.position.set(0.32, frontH * 0.34, bD * 0.5 + 0.005);
    boxStamp.renderOrder = 4;
    // Crisp high-DPI shipping label decal ("CAZZ · ↑") & side carry-handle cutouts
    const lblCv = document.createElement("canvas");
    lblCv.width = 160; lblCv.height = 96;
    const lctx = lblCv.getContext("2d");
    lctx.fillStyle = "#fffbeb";
    lctx.fillRect(0, 0, 160, 96);
    lctx.strokeStyle = "#92400e";
    lctx.lineWidth = 4;
    lctx.strokeRect(4, 4, 152, 88);
    lctx.fillStyle = "#78350f";
    lctx.font = "bold 26px sans-serif";
    lctx.fillText("CAZZ", 18, 42);
    lctx.font = "bold 14px sans-serif";
    lctx.fillText("FRAGILE · ↑↑", 18, 70);
    const lblTex = new T.CanvasTexture(lblCv);
    if (typeof T.SRGBColorSpace !== "undefined") lblTex.colorSpace = T.SRGBColorSpace;
    const boxLabel = new T.Mesh(new T.PlaneGeometry(0.34, 0.20), new T.MeshBasicMaterial({ map: lblTex }));
    boxLabel.position.set(-0.30, frontH * 0.36, bD * 0.5 + 0.006);
    boxLabel.renderOrder = 4;
    const handleMat = new T.MeshBasicMaterial({ color: 0x452610 });
    const handleL = new T.Mesh(new T.BoxGeometry(0.012, 0.08, 0.28), handleMat);
    handleL.position.set(-bW * 0.5 - 0.004, bH * 0.72, 0);
    const handleR = handleL.clone();
    handleR.position.x = bW * 0.5 + 0.004;
    boxGrp.add(boxLabel, handleL, handleR);

    const makeFlap = (wF, dF, pivotPos, rotAxis, angle, mat) => {
      const piv = new T.Group();
      piv.position.set(pivotPos[0], pivotPos[1], pivotPos[2]);
      const mesh = new T.Mesh(this._facetizeCrystalGeometry(new T.BoxGeometry(wF, 0.025, dF), () => [1.0, 0.95, 0.88]), mat);
      if (rotAxis === "x") mesh.position.z = dF * 0.5 * (angle > 0 ? 1 : -1);
      else mesh.position.x = wF * 0.5 * (angle > 0 ? -1 : 1);
      piv.add(mesh);
      if (rotAxis === "x") piv.rotation.x = angle;
      else piv.rotation.z = angle;
      return piv;
    };
    const flapF = makeFlap(bW - 0.02, 0.24, [0, frontH, bD * 0.5], "x", 1.15, kraftMat);
    const flapB = makeFlap(bW - 0.02, 0.25, [0, bH, -bD * 0.5], "x", -0.78, kraftDarkMat);
    const flapL = makeFlap(0.24, bD - 0.04, [-bW * 0.5, bH, 0], "z", 2.25, kraftDarkMat);
    const flapR = makeFlap(0.24, bD - 0.04, [bW * 0.5, bH, 0], "z", -2.25, kraftDarkMat);

    const boxGlow = new T.Sprite(
      new T.SpriteMaterial({
        map: glowTex,
        color: 0xfde68a,
        transparent: true,
        opacity: 0.30,
        blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
        depthWrite: false,
      })
    );
    boxGlow.scale.set(2.3, 1.05, 1);
    boxGlow.position.y = 0.02;
    boxGrp.add(boxGlow, boxFloor, wallB, wallL, wallR, wallF, boxTape, boxStamp, flapF, flapB, flapL, flapR);
    this._scene.add(boxGrp);
    this._sceneObjects.box.group = boxGrp;
    this._sceneObjects.box.glow = boxGlow;
    this._sceneObjects.box.flapF = flapF;
    this._sceneObjects.box.flapB = flapB;

    // Grounding soft contact shadows beneath all 6 spawnable objects so nothing floats visually
    const shadowTex = this._createShadowTexture();
    const shadowSpecs = [
      ["bed", 2.15, 0.72, -0.02],
      ["splash", 2.05, 0.68, -0.01],
      ["lantern", 0.92, 0.34, -0.01],
      ["yarn", 0.78, 0.30, -0.01],
      ["musicbox", 0.95, 0.36, -0.01],
      ["box", 1.75, 0.56, -0.02],
    ];
    shadowSpecs.forEach(([key, sx, sy, oy]) => {
      const g = this._sceneObjects[key]?.group;
      if (!g) return;
      const sh = new T.Sprite(
        new T.SpriteMaterial({
          map: shadowTex,
          color: p.shadowTint,
          transparent: true,
          opacity: Math.min(0.46, (p.shadowOpacity || 0.34) * 1.15),
          blending: T.NormalBlending,
          depthWrite: false,
        })
      );
      sh.scale.set(sx, sy, 1);
      sh.position.set(0, oy, 0.04);
      sh.renderOrder = -2;
      g.add(sh);
    });
  },

  _makeGearGeometry(outerR, innerR, teeth, thickness = 0.036, holeR = 0.0) {
    const T = THREE;
    const shape = new T.Shape();
    const rootR = outerR * 0.78;
    const step = (Math.PI * 2) / teeth;
    for (let i = 0; i < teeth; i++) {
      const a0 = i * step;
      const a1 = a0 + step * 0.16;
      const a2 = a0 + step * 0.28;
      const a3 = a0 + step * 0.56;
      const a4 = a0 + step * 0.68;
      const pts = [
        [Math.cos(a0) * rootR, Math.sin(a0) * rootR],
        [Math.cos(a1) * rootR, Math.sin(a1) * rootR],
        [Math.cos(a2) * outerR, Math.sin(a2) * outerR],
        [Math.cos(a3) * outerR, Math.sin(a3) * outerR],
        [Math.cos(a4) * rootR, Math.sin(a4) * rootR],
      ];
      if (i === 0) shape.moveTo(pts[0][0], pts[0][1]);
      else shape.lineTo(pts[0][0], pts[0][1]);
      for (let j = 1; j < pts.length; j++) shape.lineTo(pts[j][0], pts[j][1]);
    }
    shape.closePath();
    if (holeR > 0.005) {
      const hole = new T.Path();
      hole.absarc(0, 0, holeR, 0, Math.PI * 2, true);
      shape.holes.push(hole);
    } else if (innerR > 0.04) {
      const spokeCount = teeth >= 10 ? 5 : 4;
      for (let s = 0; s < spokeCount; s++) {
        const sa = (s * Math.PI * 2) / spokeCount;
        const win = new T.Path();
        win.absarc(
          Math.cos(sa) * (innerR * 0.68),
          Math.sin(sa) * (innerR * 0.68),
          innerR * 0.24,
          0,
          Math.PI * 2,
          true
        );
        shape.holes.push(win);
      }
    }
    const geo = new T.ExtrudeGeometry(shape, {
      depth: thickness,
      bevelEnabled: true,
      bevelThickness: 0.007,
      bevelSize: 0.006,
      bevelSegments: 2,
    });
    geo.translate(0, 0, -thickness * 0.5);
    return this._facetizeCrystalGeometry(geo, () => [1.0, 0.98, 0.94]);
  },

  _drawTypingScreen(ctx, W, H, t) {
    ctx.clearRect(0, 0, W, H);
    const bg = ctx.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, "#101730");
    bg.addColorStop(1, "#1e1b4b");
    ctx.fillStyle = bg;
    ctx.beginPath();
    ctx.roundRect(0, 0, W, H, 18);
    ctx.fill();
    ctx.fillStyle = "rgba(129, 140, 248, 0.22)";
    ctx.fillRect(0, 0, W, 34);
    ["#fb7185", "#fde047", "#34d399"].forEach((col, i) => {
      ctx.fillStyle = col;
      ctx.beginPath();
      ctx.arc(22 + i * 20, 17, 6, 0, Math.PI * 2);
      ctx.fill();
    });
    ctx.fillStyle = "rgba(226, 232, 240, 0.72)";
    ctx.font = "600 13px sans-serif";
    ctx.fillText("cazz://thinking", 92, 22);
    const rows = [
      [0.44, "#818cf8", 0.26, "#38bdf8"],
      [0.62, "#34d399", 0.20, "#c084fc"],
      [0.34, "#fb7185", 0.38, "#fde047"],
      [0.54, "#38bdf8", 0.16, "#a5b4fc"],
    ];
    const lineProg = (t * 0.85) % 4;
    rows.forEach(([w1, c1, w2, c2], idx) => {
      const y = 54 + idx * 28;
      const rev = Math.max(0, Math.min(1, lineProg - idx * 0.75 + 0.55));
      ctx.fillStyle = c1;
      ctx.beginPath();
      ctx.roundRect(18, y, W * w1 * rev, 11, 5);
      ctx.fill();
      if (rev > 0.72) {
        const rev2 = (rev - 0.72) / 0.28;
        ctx.fillStyle = c2;
        ctx.beginPath();
        ctx.roundRect(28 + W * w1, y, W * w2 * rev2, 11, 5);
        ctx.fill();
      }
      if (idx === Math.floor(lineProg) % 4 && Math.sin(t * 10) > 0) {
        ctx.fillStyle = "#f8fafc";
        ctx.fillRect(24 + W * w1 * rev, y - 2, 7, 15);
      }
    });
    const grad = ctx.createLinearGradient(0, 0, W, H);
    grad.addColorStop(0.2, "rgba(255,255,255,0.08)");
    grad.addColorStop(0.42, "rgba(255,255,255,0.0)");
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, W, H);
    const pw = (W - 36) * (0.35 + 0.55 * (0.5 + 0.5 * Math.sin(t * 2.2)));
    ctx.fillStyle = "rgba(148, 163, 184, 0.25)";
    ctx.beginPath();
    ctx.roundRect(18, H - 20, W - 36, 7, 4);
    ctx.fill();
    ctx.fillStyle = "#38bdf8";
    ctx.beginPath();
    ctx.roundRect(18, H - 20, pw, 7, 4);
    ctx.fill();
  },

  _drawRadarScreen(ctx, W, H, t) {
    ctx.clearRect(0, 0, W, H);
    const cx = W * 0.5, cy = H * 0.5, R = W * 0.45;
    const bg = ctx.createRadialGradient(cx, cy, 8, cx, cy, R);
    bg.addColorStop(0, "rgba(13, 148, 136, 0.65)");
    bg.addColorStop(0.75, "rgba(15, 23, 42, 0.90)");
    bg.addColorStop(1, "rgba(15, 23, 42, 0.98)");
    ctx.fillStyle = bg;
    ctx.beginPath();
    ctx.arc(cx, cy, R, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "rgba(94, 234, 212, 0.42)";
    ctx.lineWidth = 2.2;
    [0.33, 0.66, 0.96].forEach((f) => {
      ctx.beginPath();
      ctx.arc(cx, cy, R * f, 0, Math.PI * 2);
      ctx.stroke();
    });
    ctx.beginPath();
    ctx.moveTo(cx - R * 0.96, cy);
    ctx.lineTo(cx + R * 0.96, cy);
    ctx.moveTo(cx, cy - R * 0.96);
    ctx.lineTo(cx, cy + R * 0.96);
    ctx.stroke();
    for (let i = 0; i < 24; i++) {
      const a = (i * Math.PI * 2) / 24;
      const r0 = i % 3 === 0 ? R * 0.84 : R * 0.90;
      ctx.beginPath();
      ctx.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0);
      ctx.lineTo(cx + Math.cos(a) * R * 0.96, cy + Math.sin(a) * R * 0.96);
      ctx.stroke();
    }
    const sw = t * 2.15;
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.arc(cx, cy, R * 0.95, sw - 0.92, sw);
    ctx.closePath();
    ctx.fillStyle = "rgba(45, 212, 191, 0.36)";
    ctx.fill();
    ctx.strokeStyle = "#99f6e4";
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(cx + Math.cos(sw) * R * 0.95, cy + Math.sin(sw) * R * 0.95);
    ctx.stroke();
    ctx.restore();
    [[0.7, 0.56], [2.45, 0.42], [4.35, 0.72]].forEach(([ba, bf], idx) => {
      let diff = ((sw - ba) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2);
      const ping = Math.max(0.25, Math.exp(-diff * 1.4));
      const bx = cx + Math.cos(ba) * R * bf;
      const by = cy + Math.sin(ba) * R * bf;
      ctx.fillStyle = `rgba(253, 224, 71, ${ping.toFixed(2)})`;
      ctx.beginPath();
      ctx.arc(bx, by, 6 + ping * 6, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = idx === 0 ? "#fb7185" : "#fef08a";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(bx, by, 10 + (1 - ping) * 10, 0, Math.PI * 2);
      ctx.stroke();
    });
    ctx.fillStyle = "#f0fdfa";
    ctx.beginPath();
    ctx.arc(cx, cy, 6, 0, Math.PI * 2);
    ctx.fill();
  },

  _drawBookPage(ctx, W, H, isRight) {
    ctx.fillStyle = "#fef9ec";
    ctx.fillRect(0, 0, W, H);
    const edgeGrad = ctx.createLinearGradient(isRight ? 0 : W, 0, isRight ? 42 : W - 42, 0);
    edgeGrad.addColorStop(0, "rgba(120, 82, 42, 0.24)");
    edgeGrad.addColorStop(1, "rgba(120, 82, 42, 0.0)");
    ctx.fillStyle = edgeGrad;
    ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = "rgba(161, 98, 7, 0.35)";
    ctx.lineWidth = 4;
    ctx.strokeRect(16, 16, W - 32, H - 32);
    if (!isRight) {
      ctx.fillStyle = "#6366f1";
      ctx.beginPath();
      ctx.roundRect(34, 38, 52, 52, 8);
      ctx.fill();
      ctx.fillStyle = "#fef08a";
      ctx.font = "700 32px Georgia, serif";
      ctx.fillText("C", 48, 76);
      ctx.fillStyle = "#64748b";
      for (let i = 0; i < 8; i++) {
        const y = 46 + i * 26;
        const x0 = i < 2 ? 98 : 36;
        const lw = (i === 7 ? 0.45 : (0.76 + Math.sin(i * 2.1) * 0.14)) * (W - x0 - 34);
        ctx.fillRect(x0, y, lw, 6);
      }
    } else {
      ctx.strokeStyle = "#818cf8";
      ctx.lineWidth = 2.6;
      const pts = [[62, 74], [116, 52], [164, 96], [122, 138], [76, 126]];
      ctx.beginPath();
      pts.forEach(([px, py], i) => (i === 0 ? ctx.moveTo(px, py) : ctx.lineTo(px, py)));
      ctx.closePath();
      ctx.stroke();
      pts.forEach(([px, py], i) => {
        ctx.fillStyle = i % 2 === 0 ? "#f59e0b" : "#6366f1";
        ctx.beginPath();
        ctx.arc(px, py, 7, 0, Math.PI * 2);
        ctx.fill();
      });
      ctx.fillStyle = "#64748b";
      for (let i = 0; i < 4; i++) {
        ctx.fillRect(36, 174 + i * 24, (W - 72) * (i === 3 ? 0.52 : 0.85), 6);
      }
    }
  },

  _drawLatteArt(ctx, W, H) {
    const cx = W * 0.5, cy = H * 0.5, R = W * 0.48;
    const crema = ctx.createRadialGradient(cx, cy, 8, cx, cy, R);
    crema.addColorStop(0, "#7c3f1d");
    crema.addColorStop(0.78, "#52270f");
    crema.addColorStop(1, "#2f1507");
    ctx.fillStyle = crema;
    ctx.beginPath();
    ctx.arc(cx, cy, R, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#fef3c7";
    ctx.beginPath();
    ctx.moveTo(cx, cy + R * 0.44);
    ctx.bezierCurveTo(cx - R * 0.55, cy + R * 0.05, cx - R * 0.45, cy - R * 0.48, cx, cy - R * 0.14);
    ctx.bezierCurveTo(cx + R * 0.45, cy - R * 0.48, cx + R * 0.55, cy + R * 0.05, cx, cy + R * 0.44);
    ctx.fill();
    ctx.fillStyle = "#fde68a";
    ctx.beginPath();
    ctx.arc(cx, cy - R * 0.06, R * 0.14, 0, Math.PI * 2);
    ctx.fill();
  },

  _buildBusyProps() {
    const T = THREE;
    const body = this._rig.body;
    const p = this._getThemePalette();
    const glowTex = this._createGlowTexture();
    const starTex = this._createStarTexture();
    const facet = (geo, tint = [1, 1, 1]) => this._facetizeCrystalGeometry(geo, () => tint);
    const props = {};

    // 1. TYPING — Sleek crystal laptop with live CanvasTexture terminal + glowing keys right in front of paws
    {
      const grp = new T.Group();
      grp.visible = false;
      grp.position.set(0, -0.54, 1.02);
      grp.scale.setScalar(0.86);
      const deckMat = this._makeSpiritFoxMaterial(0xe0e7ff, 0xa5b4fc, 0x4338ca, 0xffffff, 0.74);
      const trimMat = this._makeSpiritFoxMaterial(0x94a3b8, 0x475569, 0x1e293b, 0xe2e8f0, 0.65);
      const deck = new T.Mesh(facet(new T.BoxGeometry(0.68, 0.038, 0.46), [0.98, 0.99, 1.0]), deckMat);
      const trackpad = new T.Mesh(new T.BoxGeometry(0.18, 0.012, 0.11), trimMat);
      // Trackpad near Cazz (-Z edge) so paws sit naturally over keys facing the screen at +Z
      trackpad.position.set(0, 0.020, -0.145);
      grp.add(deck, trackpad);
      const keys = [];
      const keyGeo = facet(new T.BoxGeometry(0.066, 0.016, 0.056), [1, 1, 1]);
      for (let r = 0; r < 3; r++) {
        for (let c = 0; c < 7; c++) {
          const km = new T.MeshBasicMaterial({ color: r === 1 && c === 3 ? 0x7dd3fc : 0x312e81 });
          const kMesh = new T.Mesh(keyGeo, km);
          kMesh.position.set(-0.234 + c * 0.078, 0.024, -0.02 + r * 0.072);
          grp.add(kMesh);
          keys.push({ mesh: kMesh, mat: km, row: r, col: c });
        }
      }
      // Hinge at FAR edge (+Z) so the glowing screen faces BACK toward Cazz's reading eyes!
      const lidPivot = new T.Group();
      lidPivot.position.set(0, 0.022, 0.22);
      lidPivot.rotation.x = 0.24;
      const lidShell = new T.Mesh(facet(new T.BoxGeometry(0.68, 0.42, 0.028), [0.96, 0.98, 1.0]), deckMat);
      lidShell.position.set(0, 0.21, 0);
      const cv = document.createElement("canvas");
      cv.width = 320; cv.height = 200;
      const ctx = cv.getContext("2d");
      this._drawTypingScreen(ctx, cv.width, cv.height, 0);
      const tex = new T.CanvasTexture(cv);
      if (typeof T.SRGBColorSpace !== "undefined") tex.colorSpace = T.SRGBColorSpace;
      const screen = new T.Mesh(new T.PlaneGeometry(0.61, 0.35), new T.MeshBasicMaterial({ map: tex, side: T.DoubleSide }));
      screen.position.set(0, 0.21, -0.017);
      screen.rotation.y = Math.PI;
      const screenFront = new T.Mesh(new T.PlaneGeometry(0.61, 0.35), new T.MeshBasicMaterial({ map: tex, transparent: true, opacity: 0.90 }));
      screenFront.position.set(0, 0.21, 0.017);
      lidPivot.add(lidShell, screen, screenFront);
      grp.add(lidPivot);
      const sparks = [];
      for (let i = 0; i < 4; i++) {
        const sp = new T.Sprite(new T.SpriteMaterial({ map: starTex, color: i % 2 === 0 ? 0x7dd3fc : 0xc4b5fd, transparent: true, opacity: 0, blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending, depthWrite: false }));
        sp.scale.setScalar(0.11);
        grp.add(sp);
        sparks.push({ sprite: sp, phase: i * 0.25 });
      }
      body.add(grp);
      props.typing = { group: grp, keys, canvas: cv, ctx, tex, sparks, lastDrawT: -1, appear: 0, baseRx: 0.0, baseY: -0.54, baseScale: 0.86 };
    }

    // 2. COFFEE — Artisan lathe-sculpted porcelain mug on saucer + latte heart + rising steam wisps
    {
      const grp = new T.Group();
      grp.visible = false;
      grp.position.set(0.58, -0.50, 0.96);
      grp.scale.setScalar(0.86);
      const mugGrp = new T.Group();
      const ceramicMat = this._makeSpiritFoxMaterial(0xfef3c7, 0xfb923c, 0x9a3412, 0xffffff, 0.78);
      const porcelainMat = this._makeSpiritFoxMaterial(0xffffff, 0xffedd5, 0xfed7aa, 0xffffff, 0.68);
      const saucer = new T.Mesh(facet(new T.CylinderGeometry(0.26, 0.17, 0.036, 16), [1, 0.98, 0.95]), porcelainMat);
      saucer.position.y = -0.02;
      const goldTrim = new T.Mesh(new T.TorusGeometry(0.245, 0.009, 6, 20), new T.MeshBasicMaterial({ color: 0xfde047 }));
      goldTrim.rotation.x = Math.PI * 0.5;
      goldTrim.position.y = -0.004;
      const mugPts = [
        new T.Vector2(0.0, 0.0),
        new T.Vector2(0.125, 0.0),
        new T.Vector2(0.155, 0.12),
        new T.Vector2(0.165, 0.28),
        new T.Vector2(0.145, 0.29),
        new T.Vector2(0.130, 0.25),
      ];
      const mugBody = new T.Mesh(facet(new T.LatheGeometry(mugPts, 16), [1, 0.97, 0.93]), ceramicMat);
      const band = new T.Mesh(facet(new T.CylinderGeometry(0.163, 0.156, 0.085, 16, 1, true), [1, 1, 1]), porcelainMat);
      band.position.y = 0.16;
      const handle = new T.Mesh(facet(new T.TorusGeometry(0.088, 0.020, 7, 14, Math.PI * 1.15), [1, 0.98, 0.95]), porcelainMat);
      handle.position.set(0.152, 0.155, 0);
      handle.rotation.z = -Math.PI * 0.56;
      const cv = document.createElement("canvas");
      cv.width = 128; cv.height = 128;
      this._drawLatteArt(cv.getContext("2d"), 128, 128);
      const lTex = new T.CanvasTexture(cv);
      if (typeof T.SRGBColorSpace !== "undefined") lTex.colorSpace = T.SRGBColorSpace;
      const liquid = new T.Mesh(new T.CircleGeometry(0.142, 16), new T.MeshBasicMaterial({ map: lTex }));
      liquid.rotation.x = -Math.PI * 0.5;
      liquid.position.y = 0.268;
      mugGrp.add(mugBody, band, handle, liquid);
      const steams = [];
      for (let i = 0; i < 4; i++) {
        const sp = new T.Sprite(new T.SpriteMaterial({ map: glowTex, color: 0xfff7ed, transparent: true, opacity: 0.45, depthWrite: false }));
        sp.scale.set(0.18, 0.26, 1);
        mugGrp.add(sp);
        steams.push({ sprite: sp, phase: i * 0.25 });
      }
      grp.add(saucer, goldTrim, mugGrp);
      body.add(grp);
      props.coffee = { group: grp, mugGrp, steams, appear: 0, baseRx: 0.0, baseY: -0.50, baseScale: 0.86 };
    }

    // 3. JUGGLE — 3 sculpted faceted gems orbiting in figure-8 cascade above alternating batting paws with arc trails
    {
      const grp = new T.Group();
      grp.visible = false;
      grp.position.set(0, 0.14, 1.12);
      grp.scale.setScalar(0.88);
      const gemSpecs = [
        { geo: new T.OctahedronGeometry(0.105, 0), mat: this._makeSpiritFoxMaterial(0xfef08a, 0xf59e0b, 0xb45309, 0xffffff, 0.85), glow: 0xfde047 },
        { geo: new T.OctahedronGeometry(0.095, 1), mat: this._makeSpiritFoxMaterial(0xbae6fd, 0x0ea5e9, 0x0369a1, 0xffffff, 0.85), glow: 0x38bdf8 },
        { geo: new T.DodecahedronGeometry(0.092, 0), mat: this._makeSpiritFoxMaterial(0xfecdd3, 0xf43f5e, 0x9f1239, 0xffffff, 0.85), glow: 0xfb7185 },
      ];
      const gems = gemSpecs.map((spec, idx) => {
        const gGrp = new T.Group();
        const mesh = new T.Mesh(facet(spec.geo, [1, 0.99, 1]), spec.mat);
        if (idx === 0) mesh.scale.set(1.0, 1.25, 0.85);
        const aura = new T.Sprite(new T.SpriteMaterial({ map: glowTex, color: spec.glow, transparent: true, opacity: 0.55, blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending, depthWrite: false }));
        aura.scale.setScalar(0.42);
        gGrp.add(aura, mesh);
        grp.add(gGrp);
        const trail = [];
        for (let k = 0; k < 5; k++) {
          const ts = new T.Sprite(new T.SpriteMaterial({ map: starTex, color: spec.glow, transparent: true, opacity: 0.45 * (1 - k / 5), blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending, depthWrite: false }));
          ts.scale.setScalar(0.14 * (1 - k * 0.14));
          grp.add(ts);
          trail.push(ts);
        }
        return { group: gGrp, mesh, trail, offset: (idx * Math.PI * 2) / 3 };
      });
      body.add(grp);
      props.juggle = { group: grp, gems, appear: 0, baseRx: 0.0, baseY: 0.14, baseScale: 0.88 };
    }

    // 4. BOOK — Illuminated open grimoire with leather boards, bookmark tassel, high-DPI pages & vertex-curved flipping page
    {
      const grp = new T.Group();
      grp.visible = false;
      grp.position.set(0, -0.44, 1.08);
      grp.scale.setScalar(0.88);
      grp.rotation.x = 0.48;
      const coverMat = this._makeSpiritFoxMaterial(0x818cf8, 0x4338ca, 0x1e1b4b, 0xe0e7ff, 0.78);
      const goldMat = this._makeSpiritFoxMaterial(0xfef08a, 0xeab308, 0xa16207, 0xffffff, 0.82);
      const coverL = new T.Mesh(facet(new T.BoxGeometry(0.44, 0.032, 0.54), [1, 0.98, 1]), coverMat);
      coverL.position.set(-0.22, -0.016, 0);
      coverL.rotation.z = -0.18;
      const coverR = new T.Mesh(facet(new T.BoxGeometry(0.44, 0.032, 0.54), [1, 0.98, 1]), coverMat);
      coverR.position.set(0.22, -0.016, 0);
      coverR.rotation.z = 0.18;
      const spine = new T.Mesh(facet(new T.CylinderGeometry(0.034, 0.034, 0.55, 8), [1, 0.98, 0.92]), goldMat);
      spine.rotation.x = Math.PI * 0.5;
      spine.position.set(0, -0.045, 0);
      const makePageTex = (isRight) => {
        const cv = document.createElement("canvas");
        cv.width = 220; cv.height = 280;
        this._drawBookPage(cv.getContext("2d"), cv.width, cv.height, isRight);
        const tx = new T.CanvasTexture(cv);
        if (typeof T.SRGBColorSpace !== "undefined") tx.colorSpace = T.SRGBColorSpace;
        return tx;
      };
      const pageBlockMat = new T.MeshBasicMaterial({ color: 0xfef3c7 });
      const blockL = new T.Mesh(new T.BoxGeometry(0.39, 0.040, 0.49), pageBlockMat);
      blockL.position.set(-0.20, 0.016, 0);
      blockL.rotation.z = -0.18;
      const blockR = new T.Mesh(new T.BoxGeometry(0.39, 0.040, 0.49), pageBlockMat);
      blockR.position.set(0.20, 0.016, 0);
      blockR.rotation.z = 0.18;
      const pageL = new T.Mesh(new T.PlaneGeometry(0.38, 0.47), new T.MeshBasicMaterial({ map: makePageTex(false) }));
      pageL.rotation.set(-Math.PI * 0.5, 0, 0);
      pageL.position.set(-0.20, 0.040, 0);
      const pageLWrap = new T.Group();
      pageLWrap.rotation.z = -0.18;
      pageLWrap.add(pageL);
      const pageR = new T.Mesh(new T.PlaneGeometry(0.38, 0.47), new T.MeshBasicMaterial({ map: makePageTex(true) }));
      pageR.rotation.set(-Math.PI * 0.5, 0, 0);
      pageR.position.set(0.20, 0.040, 0);
      const pageRWrap = new T.Group();
      pageRWrap.rotation.z = 0.18;
      pageRWrap.add(pageR);
      const turnGeo = new T.PlaneGeometry(0.36, 0.46, 8, 1);
      turnGeo.translate(0.18, 0, 0);
      turnGeo.rotateX(-Math.PI * 0.5);
      const turningPage = new T.Mesh(
        turnGeo,
        new T.MeshBasicMaterial({ color: 0xfffbeb, side: T.DoubleSide })
      );
      turningPage.position.set(0, 0.046, 0);
      const ribbon = new T.Mesh(new T.BoxGeometry(0.036, 0.008, 0.24), new T.MeshBasicMaterial({ color: 0xf43f5e }));
      ribbon.position.set(0, 0.010, 0.30);
      ribbon.rotation.x = 0.35;
      const motes = [];
      for (let i = 0; i < 4; i++) {
        const sp = new T.Sprite(new T.SpriteMaterial({ map: starTex, color: 0xfde047, transparent: true, opacity: 0, blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending, depthWrite: false }));
        sp.scale.setScalar(0.11);
        grp.add(sp);
        motes.push({ sprite: sp, phase: i * 0.25 });
      }
      grp.add(coverL, coverR, spine, blockL, blockR, pageLWrap, pageRWrap, turningPage, ribbon);
      body.add(grp);
      props.book = { group: grp, turningPage, turnGeo, motes, appear: 0, baseRx: 0.36, baseY: -0.44, baseScale: 0.88 };
    }

    // 5. GEARS — Interlocking extruded toothed clockwork escapement right above Cazz's nudging paw
    {
      const grp = new T.Group();
      grp.visible = false;
      grp.position.set(0.68, 0.06, 0.96);
      grp.scale.setScalar(0.88);
      grp.rotation.y = -0.35;
      const goldMat = this._makeSpiritFoxMaterial(0xfef08a, 0xeab308, 0x92400e, 0xffffff, 0.80);
      const copperMat = this._makeSpiritFoxMaterial(0xfed7aa, 0xf97316, 0x9a3412, 0xffffff, 0.78);
      const silverMat = this._makeSpiritFoxMaterial(0xe0f2fe, 0x7dd3fc, 0x0369a1, 0xffffff, 0.82);
      const gMain = new T.Mesh(this._makeGearGeometry(0.24, 0.16, 12, 0.042), goldMat);
      gMain.position.set(-0.08, 0.02, 0);
      const gMed = new T.Mesh(this._makeGearGeometry(0.16, 0.10, 8, 0.038), copperMat);
      gMed.position.set(0.25, 0.14, 0.008);
      const gPin = new T.Mesh(this._makeGearGeometry(0.12, 0.0, 6, 0.044, 0.028), silverMat);
      gPin.position.set(0.19, -0.14, -0.006);
      [[-0.08, 0.02], [0.25, 0.14], [0.19, -0.14]].forEach(([gx, gy]) => {
        const pin = new T.Mesh(new T.CylinderGeometry(0.028, 0.028, 0.085, 8), silverMat);
        pin.rotation.x = Math.PI * 0.5;
        pin.position.set(gx, gy, 0);
        grp.add(pin);
      });
      const brace = new T.Mesh(new T.BoxGeometry(0.36, 0.022, 0.014), silverMat);
      brace.position.set(0.085, 0.08, -0.034);
      brace.rotation.z = 0.34;
      const brace2 = new T.Mesh(new T.BoxGeometry(0.31, 0.020, 0.014), silverMat);
      brace2.position.set(0.055, -0.06, -0.034);
      brace2.rotation.z = -0.52;
      const sparks = [];
      for (let i = 0; i < 3; i++) {
        const sp = new T.Sprite(new T.SpriteMaterial({ map: starTex, color: 0xfef08a, transparent: true, opacity: 0, blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending, depthWrite: false }));
        sp.scale.setScalar(0.13);
        grp.add(sp);
        sparks.push({ sprite: sp, phase: i * 0.33 });
      }
      grp.add(brace, brace2, gMain, gMed, gPin);
      body.add(grp);
      props.gears = { group: grp, gMain, gMed, gPin, sparks, appear: 0, baseRx: 0.0, baseY: 0.06, baseScale: 0.88 };
    }

    // 6. RADAR — Holographic orbital astrolabe & live phosphor sweep console right in front of swiveling ears
    {
      const grp = new T.Group();
      grp.visible = false;
      grp.position.set(0, -0.10, 1.28);
      grp.scale.setScalar(0.86);
      const frameMat = this._makeSpiritFoxMaterial(0x99f6e4, 0x0d9488, 0x115e59, 0xf0fdfa, 0.80);
      const rim = new T.Mesh(facet(new T.TorusGeometry(0.34, 0.024, 8, 28), [1, 1, 1]), frameMat);
      const cv = document.createElement("canvas");
      cv.width = 256; cv.height = 256;
      const ctx = cv.getContext("2d");
      this._drawRadarScreen(ctx, cv.width, cv.height, 0);
      const rTex = new T.CanvasTexture(cv);
      if (typeof T.SRGBColorSpace !== "undefined") rTex.colorSpace = T.SRGBColorSpace;
      const disc = new T.Mesh(
        new T.CircleGeometry(0.325, 28),
        new T.MeshBasicMaterial({ map: rTex, transparent: true, opacity: 0.90, side: T.DoubleSide })
      );
      const orb1 = new T.Group();
      const ring1 = new T.Mesh(new T.TorusGeometry(0.41, 0.011, 6, 32), new T.MeshBasicMaterial({ color: 0x5eead4, transparent: true, opacity: 0.65 }));
      const bead1 = new T.Mesh(new T.OctahedronGeometry(0.032, 0), new T.MeshBasicMaterial({ color: 0xfde047 }));
      bead1.position.set(0.41, 0, 0);
      orb1.add(ring1, bead1);
      orb1.rotation.set(0.65, 0.35, 0);
      const orb2 = new T.Group();
      const ring2 = new T.Mesh(new T.TorusGeometry(0.46, 0.008, 6, 32), new T.MeshBasicMaterial({ color: 0xa5b4fc, transparent: true, opacity: 0.48 }));
      const bead2 = new T.Mesh(new T.SphereGeometry(0.022, 8, 6), new T.MeshBasicMaterial({ color: 0xfb7185 }));
      bead2.position.set(-0.46, 0, 0);
      orb2.add(ring2, bead2);
      orb2.rotation.set(-0.52, -0.45, 0.3);
      grp.add(rim, disc, orb1, orb2);
      body.add(grp);
      props.radar = { group: grp, orb1, orb2, canvas: cv, ctx, tex: rTex, lastDrawT: -1, appear: 0, baseRx: 0.0, baseY: -0.10, baseScale: 0.86 };
    }

    // 7. TELESCOPE — Brass & crystal celestial spyglass scanning for distant ideas
    {
      const grp = new T.Group();
      grp.visible = false;
      grp.position.set(0.06, -0.06, 1.24);
      grp.scale.setScalar(0.84);
      const brassMat = this._makeSpiritFoxMaterial(0xfef08a, 0xd97706, 0x78350f, 0xffffff, 0.82);
      const tubeMat = this._makeSpiritFoxMaterial(0xe0e7ff, 0x4338ca, 0x1e1b4b, 0x93c5fd, 0.78);
      const lensMat = new T.MeshBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0.92 });
      const scope = new T.Group();
      const barrel = new T.Mesh(facet(new T.CylinderGeometry(0.115, 0.072, 0.62, 12), [1, 1, 1]), tubeMat);
      barrel.rotation.x = Math.PI * 0.5;
      const band1 = new T.Mesh(new T.TorusGeometry(0.114, 0.016, 6, 16), brassMat);
      band1.position.z = 0.28;
      const band2 = new T.Mesh(new T.TorusGeometry(0.095, 0.014, 6, 16), brassMat);
      band2.position.z = 0.02;
      const eyepiece = new T.Mesh(new T.CylinderGeometry(0.060, 0.068, 0.14, 10), brassMat);
      eyepiece.rotation.x = Math.PI * 0.5;
      eyepiece.position.z = -0.34;
      const lens = new T.Mesh(new T.CircleGeometry(0.105, 16), lensMat);
      lens.position.z = 0.312;
      scope.add(barrel, band1, band2, eyepiece, lens);
      scope.rotation.set(-0.34, 0.42, 0);
      const stars = [];
      for (let i = 0; i < 4; i++) {
        const sp = new T.Sprite(
          new T.SpriteMaterial({
            map: starTex,
            color: i % 2 === 0 ? 0xfef08a : 0x7dd3fc,
            transparent: true,
            opacity: 0.85,
            blending: T.AdditiveBlending,
            depthWrite: false,
          })
        );
        sp.scale.setScalar(0.18);
        grp.add(sp);
        stars.push({ sprite: sp, phase: i * 0.25 });
      }
      grp.add(scope);
      body.add(grp);
      props.telescope = { group: grp, scope, stars, appear: 0, baseRx: 0.0, baseY: -0.06, baseScale: 0.84 };
    }

    // 8. HOURGLASS — Floating crystal hourglass with gently cascading golden sand particles
    {
      const grp = new T.Group();
      grp.visible = false;
      grp.position.set(0, -0.06, 1.24);
      grp.scale.setScalar(0.86);
      const frameMat = this._makeSpiritFoxMaterial(0xfef9c3, 0xf59e0b, 0x92400e, 0xffffff, 0.84);
      const glassMat = new T.MeshBasicMaterial({ color: 0xe0f2fe, transparent: true, opacity: 0.34, side: T.DoubleSide, depthWrite: false });
      const sandMat = new T.MeshBasicMaterial({ color: 0xfde047 });
      const hgPivot = new T.Group();
      const capTop = new T.Mesh(facet(new T.CylinderGeometry(0.24, 0.24, 0.044, 12), [1, 1, 1]), frameMat);
      capTop.position.y = 0.31;
      const capBot = capTop.clone();
      capBot.position.y = -0.31;
      const bulbTop = new T.Mesh(new T.ConeGeometry(0.20, 0.29, 14, 1, true), glassMat);
      bulbTop.rotation.x = Math.PI;
      bulbTop.position.y = 0.145;
      const bulbBot = new T.Mesh(new T.ConeGeometry(0.20, 0.29, 14, 1, true), glassMat);
      bulbBot.position.y = -0.145;
      const sandTop = new T.Mesh(new T.ConeGeometry(0.14, 0.14, 10), sandMat);
      sandTop.rotation.x = Math.PI;
      sandTop.position.y = 0.09;
      const sandBot = new T.Mesh(new T.ConeGeometry(0.15, 0.12, 10), sandMat);
      sandBot.position.y = -0.23;
      const grains = [];
      for (let i = 0; i < 6; i++) {
        const g = new T.Mesh(new T.OctahedronGeometry(0.018, 0), sandMat);
        hgPivot.add(g);
        grains.push({ mesh: g, phase: i / 6 });
      }
      hgPivot.add(capTop, capBot, bulbTop, bulbBot, sandTop, sandBot);
      grp.add(hgPivot);
      body.add(grp);
      props.hourglass = { group: grp, pivot: hgPivot, sandTop, sandBot, grains, appear: 0, baseRx: 0.0, baseY: -0.06, baseScale: 0.86 };
    }

    this._props = props;
  },

  _buildTrailRibbon() {
    const T = THREE;
    const count = 24;
    this._trailRibbonPoints = [];
    for (let i = 0; i < count; i++) {
      this._trailRibbonPoints.push({ x: 0, y: 0, z: -0.2 });
    }
    this._trailRibbonSeeded = false;

    const positions = new Float32Array(count * 2 * 3);
    const uvs = new Float32Array(count * 2 * 2);
    const indices = [];
    for (let i = 0; i < count; i++) {
      const s = i / (count - 1);
      uvs[i * 4] = s;
      uvs[i * 4 + 1] = -1.0;
      uvs[i * 4 + 2] = s;
      uvs[i * 4 + 3] = 1.0;
      if (i < count - 1) {
        const a = i * 2;
        const b = a + 1;
        const c = a + 2;
        const d = a + 3;
        indices.push(a, c, b, c, d, b);
      }
    }
    const geo = new T.BufferGeometry();
    geo.setAttribute("position", new T.BufferAttribute(positions, 3));
    geo.setAttribute("uv", new T.BufferAttribute(uvs, 2));
    geo.setIndex(indices);

    const p = this._getThemePalette();
    const mat = new T.ShaderMaterial({
      uniforms: {
        uColorA: { value: new T.Color(p.trailA) },
        uColorB: { value: new T.Color(p.trailB) },
        uGlowAlpha: { value: p.blendAdditive ? 0.56 : 0.40 },
      },
      vertexShader: [
        "varying float vS;",
        "varying float vAcross;",
        "void main() {",
        "  vS = uv.x;",
        "  vAcross = uv.y;",
        "  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);",
        "}",
      ].join("\n"),
      fragmentShader: [
        "uniform vec3 uColorA;",
        "uniform vec3 uColorB;",
        "uniform float uGlowAlpha;",
        "varying float vS;",
        "varying float vAcross;",
        "void main() {",
        "  float edge = 1.0 - abs(vAcross) * abs(vAcross);",
        "  float fade = pow(max(0.0, 1.0 - vS), 2.15);",
        "  float headSoft = smoothstep(0.0, 0.08, vS) * 0.45 + 0.55;",
        "  vec3 col = mix(uColorA, uColorB, smoothstep(0.08, 0.85, vS));",
        "  gl_FragColor = vec4(col, fade * edge * headSoft * uGlowAlpha);",
        "}",
      ].join("\n"),
      transparent: true,
      depthWrite: false,
      side: T.DoubleSide,
      blending: p.blendAdditive ? T.AdditiveBlending : T.NormalBlending,
    });
    this._trailRibbonMat = mat;
    const mesh = new T.Mesh(geo, mat);
    mesh.frustumCulled = false;
    this._scene.add(mesh);
    this._trailRibbonMesh = mesh;
  },

  _updateTrailRibbon(dt, speed) {
    const mesh = this._trailRibbonMesh;
    const pts = this._trailRibbonPoints;
    if (!mesh || !pts.length) return;

    let tx = this.pos.x - Math.sin(this._facingYaw) * 0.62;
    let ty = this.pos.y + 0.04;
    let tz = -0.22;
    if (!this._useFallback2D && this._rig?.tailTipMarker) {
      const tmp = this._tmpTrailVec || (this._tmpTrailVec = new THREE.Vector3());
      this._rig.tailTipMarker.getWorldPosition(tmp);
      tx = tmp.x;
      ty = tmp.y;
      tz = tmp.z - 0.08;
    }

    if (!this._trailRibbonSeeded) {
      this._trailRibbonSeeded = true;
      for (let i = 0; i < pts.length; i++) {
        pts[i].x = tx;
        pts[i].y = ty;
        pts[i].z = tz;
      }
    }

    pts[0].x = tx;
    pts[0].y = ty;
    pts[0].z = tz;
    const followRate = 1 - Math.exp(-Math.min(48, 22 + speed * 4.5) * dt);
    const count = pts.length;
    let totalLen = 0;
    for (let i = 1; i < count; i++) {
      const prev = pts[i - 1];
      const cur = pts[i];
      cur.x += (prev.x - cur.x) * followRate;
      cur.y += (prev.y - cur.y) * followRate;
      cur.z += (prev.z - cur.z) * followRate;
      totalLen += Math.hypot(prev.x - cur.x, prev.y - cur.y);
    }

    const pos = mesh.geometry.attributes.position;
    for (let i = 0; i < count; i++) {
      const s = i / (count - 1);
      const p0 = i > 0 ? pts[i - 1] : pts[i];
      const p1 = i < count - 1 ? pts[i + 1] : pts[i];
      let dx = p1.x - p0.x;
      let dy = p1.y - p0.y;
      const dLen = Math.hypot(dx, dy);
      let nx = 0;
      let ny = 1;
      if (dLen > 0.0004) {
        nx = -dy / dLen;
        ny = dx / dLen;
      }
      // Seamless match at tail tip (s=0) tapering smoothly away as trail disperses
      const hw = (0.145 * Math.sin(Math.pow(1 - s, 0.72) * Math.PI * 0.5) + 0.016) * (0.82 + Math.min(0.45, totalLen * 0.16));
      pos.setXYZ(i * 2, pts[i].x - nx * hw, pts[i].y - ny * hw, pts[i].z);
      pos.setXYZ(i * 2 + 1, pts[i].x + nx * hw, pts[i].y + ny * hw, pts[i].z);
    }
    pos.needsUpdate = true;
    mesh.visible = true;
    if (this._trailRibbonMat?.uniforms?.uGlowAlpha) {
      const p = this._getThemePalette();
      const baseAlpha = p.blendAdditive ? 0.56 : 0.40;
      const motionBoost = Math.max(0.28, Math.min(1.0, totalLen * 1.45));
      this._trailRibbonMat.uniforms.uGlowAlpha.value = baseAlpha * motionBoost;
    }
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
      w.sprite.material.opacity = 0.22;
      w.sprite.scale.set(scale * 0.55, scale * 0.55, 1);
      w.sprite.visible = true;
      break;
    }
  },

  _buildSparkPool() {
    const T = THREE;
    const starTex = this._createStarTexture();
    const palette = [0xffffff, 0xbceaff, 0xf9c2e0, 0xc7d2fe];
    for (let i = 0; i < 20; i++) {
      const mat = new T.SpriteMaterial({
        map: starTex,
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

  _emitStepPuff() {
    if (this._useFallback2D) return;
    this._spawnTrailWisp(
      this.pos.x + (Math.random() - 0.5) * 0.34,
      this.pos.y - 0.44,
      0.06,
      0.34,
      0.42
    );
  },

  applyThemePalette() {
    if (this._useFallback2D || !this._rig) return;
    const p = this._getThemePalette();
    const { mats, auraSprite, tailTipGlow, lowerMist, groundShadow, bellGlow, legFL, legFR, legBL, legBR } = this._rig;
    const lightTheme = this._isLightTheme();
    const updateMat = (mat, coreHex, shadowHex, deepHex, rimHex, rimStr) => {
      if (!mat?.uniforms) return;
      mat.uniforms.uCoreColor.value.setHex(coreHex);
      if (mat.uniforms.uShadowColor) mat.uniforms.uShadowColor.value.setHex(shadowHex);
      if (mat.uniforms.uDeepShadowColor) mat.uniforms.uDeepShadowColor.value.setHex(deepHex);
      mat.uniforms.uRimColor.value.setHex(rimHex);
      if (mat.uniforms.uRimStrength) mat.uniforms.uRimStrength.value = rimStr;
      if (mat.uniforms.uLightDir) {
        mat.uniforms.uLightDir.value.set(lightTheme ? 0.42 : 0.52, lightTheme ? 0.88 : 0.76, lightTheme ? 0.50 : 0.56).normalize();
      }
      if (mat.uniforms.uShadowDepth) {
        mat.uniforms.uShadowDepth.value = lightTheme ? 0.40 : 0.32;
      }
    };
    updateMat(mats.furMat, p.furCore, p.furShadow, p.furDeepShadow, p.furRim, p.rimStrength);
    updateMat(mats.bellyMat, p.bellyCore, p.bellyShadow, p.bellyDeepShadow, p.bellyRim, p.rimStrength * 0.9);
    updateMat(mats.tailMat, p.bellyCore, p.bellyShadow, p.bellyDeepShadow, p.bellyRim, p.rimStrength * 0.96);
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
      if (mats.irisMat.uniforms.uFurShadowColor) mats.irisMat.uniforms.uFurShadowColor.value.setHex(p.furShadow);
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
    if (groundShadow?.material) {
      groundShadow.material.color.setHex(p.shadowTint);
      groundShadow.material.opacity = p.shadowOpacity;
    }
    if (tailTipGlow?.material) {
      tailTipGlow.material.color.setHex(p.trailA);
      tailTipGlow.material.blending = p.blendAdditive ? THREE.AdditiveBlending : THREE.NormalBlending;
      tailTipGlow.material.opacity = p.blendAdditive ? 0.36 : 0.24;
    }
    if (this._trailRibbonMat) {
      this._trailRibbonMat.uniforms.uColorA.value.setHex(p.trailA);
      this._trailRibbonMat.uniforms.uColorB.value.setHex(p.trailB);
      this._trailRibbonMat.blending = p.blendAdditive ? THREE.AdditiveBlending : THREE.NormalBlending;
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

  _refreshPanelRect() {
    const panel = document.getElementById("horacePanel");
    if (!panel || panel.style.display === "none") {
      this._cachedPanelRect = null;
      return null;
    }
    const r = panel.getBoundingClientRect();
    if (!r.width || !r.height) {
      this._cachedPanelRect = null;
      return null;
    }
    this._cachedPanelRect = {
      left: r.left,
      top: r.top,
      right: r.right,
      bottom: r.bottom,
      width: r.width,
      height: r.height,
    };
    return this._cachedPanelRect;
  },

  _getPanelObstacleRect() {
    return this._cachedPanelRect || this._refreshPanelRect();
  },

  _isMobileStationary() {
    return typeof window !== "undefined" && window.innerWidth <= 768;
  },

  _getMobileAnchor() {
    const { halfH, w, h } = this._getFrustumHalfSize();
    const pr = this._getPanelObstacleRect();
    let y = halfH * 0.25;
    if (pr && pr.top > 110) {
      const targetSy = Math.max(94, Math.min(h * 0.42, pr.top * 0.56));
      y = this.screenToWorld(w * 0.5, targetSy).y;
    }
    return { x: 0, y };
  },

  _pickRoamWaypoint(preferNearPanel = false) {
    if (this._isMobileStationary()) {
      const anchor = this._getMobileAnchor();
      this.target.x = anchor.x;
      this.target.y = anchor.y;
      return;
    }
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

  _choosePetPose() {
    if (this._idleAnim === "nap" || this._napBlend > 0.45) {
      this._petPose = "lie";
    } else if (this._idleAnim === "sit" || this._sitBlend > 0.35) {
      this._petPose = "sit";
    } else {
      const r = Math.random();
      this._petPose = r < 0.58 ? "sit" : (r < 0.84 ? "stand" : "lie");
    }
    return this._petPose;
  },

  _cycleIdleAnimation() {
    const prev = this._idleAnim;
    const pool = this._isMobileStationary()
      ? this.IDLE_MODES.filter((m) => m !== "chase_tail")
      : this.IDLE_MODES;
    const others = pool.filter((m) => m !== prev);
    const next = others[Math.floor(Math.random() * others.length)];
    if (next === "yawn" || (next === "nap" && prev !== "nap")) {
      this._yawnTimer = this._yawnDuration;
      if (next === "yawn" && Math.random() < 0.72) {
        this._showEmote(this.YAWN_EMOTES[Math.floor(Math.random() * this.YAWN_EMOTES.length)]);
        if (Math.random() < 0.40 && this._thoughtCooldown <= 0) this.showThought("yawn");
      }
    } else if (next === "stretch") {
      this._stretchTimer = this._stretchDuration;
      if (Math.random() < 0.55) this.showThought("stretch");
    } else if (next === "chase_tail") {
      if (Math.random() < 0.55) this.showThought("chase_tail");
    } else if (next === "groom") {
      if (Math.random() < 0.50) this.showThought("groom");
    } else if (next === "ear_scratch") {
      if (Math.random() < 0.45) this.showThought("ear_scratch");
    } else if (next === "butterfly_watch") {
      if (Math.random() < 0.55) this.showThought("butterfly_watch");
    } else if (prev === "chase_tail" && Math.random() < 0.65) {
      this.showThought("chase_tail");
    }
    this._idleAnim = next;
    this._idleTimer = next === "yawn" ? 3.2 : (next === "stretch" ? 3.4 : (3.4 + Math.random() * 2.4));
  },

  triggerGroom() {
    if (!this.active) this.summon();
    this._idlePaused = true;
    this._idleAnim = "groom";
    this._idleTimer = 3.8;
    this._emitSparks(6, true);
    this.showThought("groom");
    if (typeof App !== "undefined" && App.haptic) App.haptic("light");
  },

  triggerSnowPounce() {
    if (!this.active) this.summon();
    this._toyBall.active = false;
    if (this._toyBall.mesh) this._toyBall.mesh.visible = false;
    this._firefly.active = false;
    if (this._firefly.mesh) this._firefly.mesh.visible = false;
    this._petTimer = 0;
    this._idlePaused = false;
    this._activity = "snow_pounce";
    this._snowPounceDuration = 2.05;
    this._snowPounceTimer = this._snowPounceDuration;
    this._showEmote("*ears perk*");
    this.showThought("snow_pounce");
    if (typeof App !== "undefined" && App.haptic) App.haptic("light");
  },

  triggerStretch() {
    if (!this.active) this.summon();
    this._idlePaused = true;
    this._idleAnim = "stretch";
    this._stretchTimer = this._stretchDuration;
    this._idleTimer = 3.4;
    this._emitSparks(8, true);
    this.showThought("stretch");
    if (typeof App !== "undefined" && App.haptic) App.haptic("light");
  },

  triggerYawn() {
    if (!this.active) this.summon();
    this._idlePaused = true;
    this._idleAnim = "yawn";
    this._idleTimer = 3.2;
    this._yawnTimer = this._yawnDuration;
    this._petTimer = Math.max(this._petTimer, 0.4);
    this._showEmote(this.YAWN_EMOTES[Math.floor(Math.random() * this.YAWN_EMOTES.length)]);
    if (typeof App !== "undefined" && App.haptic) App.haptic("light");
  },

  notifySpeaking(duration = 1.25) {
    if (!this.active || this.mood === "offline") return;
    this._speakTimer = Math.max(this._speakTimer, duration);
  },

  reactAffection() {
    if (!this.active) return;
    if (this._petTimer <= 0.04) this._choosePetPose();
    this._petTimer = Math.max(this._petTimer, 1.35);
    this._yipTimer = 0.28;
    this._emitSparks(8, true);
    this._showEmote(this.PET_EMOTES[Math.floor(Math.random() * this.PET_EMOTES.length)]);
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
    const mobileAnchor = isNarrow ? this._getMobileAnchor() : null;
    this.pos.x = isNarrow ? mobileAnchor.x : Math.max(2.0, halfW * 0.48);
    this.pos.y = isNarrow ? mobileAnchor.y : -halfH * 0.40;
    this.vel.x = isNarrow ? 0 : -2.2;
    this.vel.y = isNarrow ? 0.6 : 3.8;
    this._curBaseScale = isNarrow ? 1.48 : 1.28;
    this._facingYaw = -0.84;
    this._frontYaw = -0.84;
    this._rearYaw = -0.84;
    this._prevFacingYaw = -0.84;
    this._prevFrontYaw = -0.84;
    this._prevRearYaw = -0.84;
    this._yawVel = 0;
    this._frontYawVel = 0;
    this._rearYawVel = 0;
    this._facingDir = -1;
    this._petLeanX = 0;
    this._petLeanY = 0;
    this._petSparkTimer = 0;
    this._touchDownCandidate = null;
    this._smoothCamSide = 1;
    this._smoothTailBaseX = 0;
    this._smoothEarLZ = 0.28;
    this._smoothEarRZ = -0.28;
    this._smoothEarLX = 0.08;
    this._smoothEarRX = 0.08;
    this._smoothEarLY = 0;
    this._smoothEarRY = 0;
    this._pickupShockTimer = 0;
    this._stretchTimer = 0;
    this._petPose = "sit";
    this._collarBellVelX = 0;
    this._collarBellVelZ = 0;
    this._prevVelX = 0;
    this._prevVelY = 0;
    this._trailRibbonSeeded = false;
    if (this._trailRibbonMesh) this._trailRibbonMesh.visible = true;
    this._panelAvoidCooldown = 0;
    this._bubbleInited = false;
    this._refreshPanelRect();
    const isOfflineStart = typeof window.HoraceChat !== "undefined" && !HoraceChat.isOnline;
    if (isOfflineStart) this.mood = "offline";
    this._idleAnim = isOfflineStart ? "nap" : "sit";
    this._currentPitch = 0;
    this._currentRoll = 0;
    this._smoothSpeed = 2.0;
    this._smoothDt = 0.0167;
    this._tailPhase = 0;
    this._moveBlend = this._isMobileStationary() ? 0 : 1;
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
    this._jawOpen = 0;
    this._tongueOut = 0;
    this._yawnTimer = 0;
    this._yawnBlend = 0;
    this._yipTimer = 0;
    this._speakTimer = 0;
    this._exertion = 0;
    this._turnWind = 0;
    this._turnLead = 0;
    this._tailLagYaw = 0;
    this._turnStepPhase = 0;
    this._frontTurnStepPhase = 0;
    this._rearTurnStepPhase = 0;
    this._petZone = "body";
    this._spineBendY = 0;
    this._spineArchX = 0;
    this._spineTwistZ = 0;
    this._starTreat.active = false;
    if (this._starTreat.mesh) this._starTreat.mesh.visible = false;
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
    this._touchDownCandidate = null;
    this._petTimer = 0;
    this._petBlend = 0;
    this._yawnTimer = 0;
    this._yipTimer = 0;
    this._speakTimer = 0;
    this._exertion = 0;
    this._activity = "none";
    this._starTreat.active = false;
    if (this._starTreat.mesh) this._starTreat.mesh.visible = false;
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
    this._trailRibbonSeeded = false;
    if (this._trailRibbonMesh) this._trailRibbonMesh.visible = false;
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
    const prev = this.mood;
    this.mood = mood || "idle";
    if (this.mood === "offline") {
      const inPlay = this._activity !== "none" && (this._firefly.active || this._toyBall.active || this._activity === "zoomies");
      if (!inPlay) {
        this._idleAnim = "nap";
        this._idlePaused = true;
        this._activity = "none";
        this.target.x = this.pos.x;
        this.target.y = this.pos.y;
        this.vel.x *= 0.2;
        this.vel.y *= 0.2;
      }
      return;
    }
    if (this.mood === "thinking" && prev !== "thinking" && this.active && !this.dragging) {
      this._idlePaused = false;
      this._pickRoamWaypoint(true);
      this._waypointTimer = 7.0;
    } else if (prev === "offline" && this.mood === "idle") {
      this._idleAnim = "sit";
    }
  },

  setBusyAnim(animId) {
    this.busyAnim = animId || "";
    if (!this._useFallback2D && this._props) {
      Object.keys(this._props).forEach((k) => {
        if (this._props[k]?.group) {
          const active = k === this.busyAnim;
          this._props[k].group.visible = active;
          if (active) this._props[k].appear = 0;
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

  updatePanelRect(recheckRoam = true) {
    if (!this.active) return;
    const pr = this._refreshPanelRect();
    if (!pr || !recheckRoam) return;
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
    this._thoughtEl.classList.remove("is-pop");
    void this._thoughtEl.offsetWidth;
    this._thoughtEl.classList.add("is-pop");
    this._positionThoughtBubble(true);
    if (this._emoteEl) this._emoteEl.classList.remove("is-visible");
  },

  hopToPoint(clientX, clientY) {
    if (!this.active || this.dragging || this._isMobileStationary()) return;
    const inChase = Boolean(
      this._toyBall?.active ||
      this._firefly?.active ||
      this._starTreat?.active ||
      ["chase_ball", "firefly_notice", "firefly_chase", "pounce_crouch", "pounce_leap", "chase_treat", "snow_pounce", "zoomies"].includes(this._activity)
    );
    if (inChase) return;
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
    this._yipTimer = 0.34;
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
    this._flipDuration = 0.92;
    this._flipTimer = this._flipDuration;
    this._flipDir = this._facingDir || -1;
    this._flipApexBurstDone = false;
    this._idlePaused = false;
    this.vel.y += 1.6;
    this.scaleSpring = { x: 1.14, y: 0.86, z: 1.08 };
    this._emitSparks(12, true);
    const emotes = ["ta-da~", "nyoom~", "watch this~"];
    this._showEmote(emotes[Math.floor(Math.random() * emotes.length)]);
    if (Math.random() < 0.45 && this._thoughtCooldown < 5) this.showThought("flip");
    if (typeof App !== "undefined" && App.haptic) App.haptic("double");
  },

  _positionThoughtBubble(snap = false, dt = 0.016) {
    if (!this._thoughtEl) return;
    const { w, h } = this._getFrustumHalfSize();
    const pr = this._getPanelObstacleRect();
    const shell = this._thoughtEl.firstElementChild;
    const bw = Math.min(244, Math.max(84, (shell && shell.offsetWidth) || 190));
    const bh = Math.min(110, Math.max(24, (shell && shell.offsetHeight) || 38));
    const isNarrow = w <= 768;

    // Anchor stably to the root body position (NOT the whipping head bone) so spins & tail-chasing never jitter text
    let anchorX;
    let anchorY;
    let sidePad = isNarrow ? 64 : 88;
    if (!this._useFallback2D && this._rig?.root && this._camera && typeof THREE !== "undefined") {
      if (!this._tmpVecA) this._tmpVecA = new THREE.Vector3();
      this._rig.root.getWorldPosition(this._tmpVecA);
      // Float beside her upper head/ears clear of snout & cheek without inheriting head yaw/roll whip
      const baseX = this._tmpVecA.x;
      this._tmpVecA.y += isNarrow ? 0.74 : 0.90;
      this._tmpVecA.project(this._camera);
      anchorX = (this._tmpVecA.x * 0.5 + 0.5) * w;
      anchorY = (-this._tmpVecA.y * 0.5 + 0.5) * h;

      // Measure camera-scale horizontal clearance in pixels so thoughts stay clear at any zoom/viewport
      this._rig.root.getWorldPosition(this._tmpVecA);
      this._tmpVecA.x = baseX + (isNarrow ? 0.92 : 1.15);
      this._tmpVecA.y += isNarrow ? 0.74 : 0.90;
      this._tmpVecA.project(this._camera);
      const edgeX = (this._tmpVecA.x * 0.5 + 0.5) * w;
      sidePad = Math.max(isNarrow ? 60 : 88, Math.abs(edgeX - anchorX));
    } else {
      const sp = this.worldToScreen(this.pos.x, this.pos.y);
      anchorX = sp.x;
      anchorY = sp.y - (isNarrow ? 76 : 92);
    }

    // Lock horizontal side on spawn (zero side-flipping strobe when chasing tail near screen center!)
    if (snap || typeof this._thoughtSideRight !== "boolean") {
      if (anchorX > w * 0.56) {
        this._thoughtSideRight = true;
      } else if (anchorX < w * 0.44) {
        this._thoughtSideRight = false;
      } else {
        this._thoughtSideRight = this._facingDir < 0;
      }
    } else {
      // Hysteresis: flip ONLY if the current side would push text off-screen
      if (this._thoughtSideRight && anchorX - sidePad - bw < 16) {
        this._thoughtSideRight = false;
      } else if (!this._thoughtSideRight && anchorX + sidePad + bw > w - 16) {
        this._thoughtSideRight = true;
      }
    }

    const tailRight = this._thoughtSideRight;
    let targetX = tailRight ? (anchorX - sidePad - bw) : (anchorX + sidePad);
    let targetY = anchorY - (isNarrow ? 10 : 8);

    // Keep comfortably inside safe viewport & clear of chat dock
    const topSafe = Math.max(58 + bh * 0.5, 86);
    if (pr && targetY + bh * 0.5 > pr.top - 10 && targetX + bw > pr.left - 12 && targetX < pr.right + 12) {
      targetY = Math.max(topSafe, pr.top - bh * 0.5 - 14);
    }

    targetX = Math.max(16, Math.min(w - bw - 16, targetX));
    targetY = Math.max(topSafe, Math.min(h - bh * 0.5 - 24, targetY));

    this._thoughtEl.classList.toggle("is-tail-right", tailRight);
    this._thoughtEl.classList.toggle("is-tail-left", !tailRight);

    const rapidMotion = ["chase_tail", "zoomies", "flip", "firefly_chase", "snow_pounce", "chase_ball"].includes(this._activity) || this._flipTimer > 0;
    if (snap || !this._bubbleInited) {
      this._bubbleX = targetX;
      this._bubbleY = targetY;
      this._bubbleInited = true;
    } else {
      // Pin thought completely still when Cazz isn't actively translating (easy to read during spins, pets, idle!)
      const moveSpeed = Math.hypot(this.vel.x || 0, this.vel.y || 0);
      if (moveSpeed >= 0.35 || this.dragging) {
        const safeDt = Math.min(0.05, Math.max(0.004, dt || 0.016));
        const rate = 2.6;
        const alpha = 1 - Math.exp(-rate * safeDt);
        this._bubbleX += (targetX - this._bubbleX) * alpha;
        this._bubbleY += (targetY - this._bubbleY) * alpha;
      }
    }
    this._thoughtEl.style.transform = `translate3d(${this._bubbleX.toFixed(2)}px, ${this._bubbleY.toFixed(2)}px, 0)`;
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
        if (this._recentThoughts.length > 12) this._recentThoughts.shift();
      }
    }
    if (!text) return null;
    // Letter-by-letter typewriter reveal (keeps reading hold generous after forming)
    this._thoughtFullText = text;
    this._thoughtRevealChars = 1;
    this._thoughtRevealTimer = 0;
    this._thoughtStartMs = (typeof performance !== "undefined" && performance.now) ? performance.now() : Date.now();
    this._thoughtTextEl.textContent = text.slice(0, 1);
    const revealDur = Math.min(2.2, text.length * 0.032);
    this._thoughtTimer = revealDur + 3.8;
    this._thoughtCooldown = 14.0 + Math.random() * 6.0;
    this._thoughtEl.classList.remove("is-emote", "is-pop");
    this._positionThoughtBubble(true);
    void this._thoughtEl.offsetWidth;
    this._thoughtEl.classList.add("is-visible", "is-pop");
    if (this._emoteEl) this._emoteEl.classList.remove("is-visible");
    return text;
  },

  triggerCameoCelebration(line = "clean sweep! proud of you~") {
    const wasOpen = typeof HoraceChat !== "undefined" && HoraceChat.isOpen;
    if (!this.active) {
      this._cameoActive = true;
      this.summon();
    }
    this._cameoTimer = wasOpen ? 0 : 5.4;
    if (this.triggerCelebration) this.triggerCelebration(1.85);
    this._emitSparks(18, true);
    this.showThought(line, true);
  },

  tossBall(originX = null, originY = null) {
    if (this._isMobileStationary()) {
      this.reactAffection();
      return null;
    }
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

  _getFireflyFlightBounds() {
    const { halfW, halfH, w } = this._getFrustumHalfSize();
    const isNarrow = w <= 768;
    const pr = this._getPanelObstacleRect();
    let chaseFloorY = Math.max(-halfH + 1.05, -1.42);
    if (pr && pr.top > 140) {
      const wp = this.screenToWorld(w * 0.5, Math.max(120, pr.top - 96));
      chaseFloorY = Math.max(chaseFloorY, wp.y);
    }
    const maxY = Math.max(chaseFloorY + 0.95, halfH - (isNarrow ? 0.95 : 1.15));
    const evadesZero = this._firefly && this._firefly.evadesLeft <= 0;
    const flyMinX = -(halfW - 0.65);
    const flyMaxX = halfW - 0.65;
    let flyMinY = chaseFloorY + (evadesZero ? 0.54 : 0.64);
    if (pr && pr.top > 135) {
      const panelSafe = this.screenToWorld(w * 0.5, Math.max(108, pr.top - 78));
      flyMinY = Math.max(flyMinY, Math.min(maxY - 0.85, panelSafe.y));
    }
    const flyMaxY = Math.max(flyMinY + 0.35, Math.min(maxY, chaseFloorY + 1.55));
    return { flyMinX, flyMaxX, flyMinY, flyMaxY, halfW, halfH, w, isNarrow };
  },

  triggerCelebration(duration = 1.65) {
    if (!this.active) this.summon();
    this._celebrateDuration = Math.max(0.95, duration);
    this._celebrateTimer = this._celebrateDuration;
    this._celebrateBeat = 0;
    this._yipTimer = Math.max(this._yipTimer, 0.45);
    this._emitSparks(16, true);
    if (Math.random() < 0.45 && this._thoughtCooldown <= 2.5) this.showThought("celebrate");
  },

  triggerPounce(targetX = null, targetY = null) {
    if (this._isMobileStationary()) {
      this.reactAffection();
      return null;
    }
    if (!this.active) this.summon();
    const { flyMinX, flyMaxX, flyMinY, flyMaxY, halfW } = this._getFireflyFlightBounds();
    const spanX = Math.max(0.6, flyMaxX - 0.35);
    let fx = targetX !== null ? targetX : (this.pos.x >= 0 ? -1 : 1) * (0.9 + Math.random() * Math.max(0.4, spanX - 0.9));
    let fy = targetY !== null ? targetY : flyMinY + Math.random() * Math.max(0.35, flyMaxY - flyMinY);
    if (targetX === null && Math.hypot(fx - this.pos.x, fy - this.pos.y) < 1.9) {
      fx = (this.pos.x >= 0 ? -1 : 1) * spanX * 0.82;
    }

    const fly = this._firefly;
    fly.active = true;
    fly.baseX = Math.max(flyMinX, Math.min(flyMaxX, fx));
    fly.baseY = Math.max(flyMinY, Math.min(flyMaxY, fy));
    const entrySide = this.pos.x >= 0 ? -1 : 1;
    fly.entering = true;
    fly.enterT = 0;
    fly.enterDur = 0.80;
    fly.startX = entrySide * (halfW + 1.35);
    fly.startY = Math.max(flyMinY, Math.min(flyMaxY, fly.baseY + (Math.random() - 0.5) * 0.55));
    fly.x = fly.startX;
    fly.y = fly.startY;
    fly.vx = -entrySide * 1.4;
    fly.vy = 0.25;
    fly.phase = Math.random() * Math.PI * 2;
    fly.wingPhase = 0;
    fly.evadesLeft = 2 + Math.floor(Math.random() * 2);
    fly.evadeCooldown = 0.35;
    fly.chaseElapsed = 0;
    fly.crouchCooldown = 0.55;
    fly.fleeEnergy = 1.0;
    if (fly.mesh) {
      fly.mesh.position.set(fly.x, fly.y, 0.24);
      fly.mesh.visible = true;
    }
    this._toyBall.active = false;
    if (this._toyBall.mesh) this._toyBall.mesh.visible = false;

    this._petTimer = 0;
    this._starTreat.active = false;
    if (this._starTreat.mesh) this._starTreat.mesh.visible = false;
    // Watch firefly flutter in from off-screen before dashing after it
    this._activity = "firefly_notice";
    this._activityTimer = 0.82;
    this._idlePaused = false;
    this.vel.x *= 0.25;
    this.vel.y *= 0.25;
    this.target.x = this.pos.x;
    this.target.y = this.pos.y;
    this._lastInteractAt = Date.now();
    this._showEmote("*oooh, firefly?*");
    if (typeof App !== "undefined" && App.haptic) App.haptic("light");
    return fly;
  },

  triggerTrick(trickName = "spin") {
    if (!this.active) this.summon();
    if (this._firefly.active) {
      this._firefly.active = false;
      this._firefly.entering = false;
      if (this._firefly.mesh) this._firefly.mesh.visible = false;
    }
    if (this._toyBall.active) {
      this._toyBall.active = false;
      if (this._toyBall.mesh) this._toyBall.mesh.visible = false;
    }
    this._activity = "none";
    this._petTimer = 0;
    this._stretchTimer = 0;
    this._yawnTimer = 0;
    const validTricks = ["spin", "shake", "roll", "playdead", "beg"];
    this._trick = validTricks.includes(trickName) ? trickName : "spin";
    const durMap = { spin: 1.05, shake: 1.65, roll: 1.45, playdead: 2.8, beg: 2.2 };
    this._trickDuration = durMap[this._trick] || 1.25;
    this._trickTimer = this._trickDuration;
    this._lastInteractAt = Date.now();
    if (this._trick === "spin") {
      this._idlePaused = false;
      this.vel.y += 0.9;
      this._emitSparks(12, true);
      this._showEmote("wheee~");
      if (this._thoughtCooldown < 4) this.showThought("trick_spin");
    } else if (this._trick === "roll") {
      this._idlePaused = false;
      this._emitSparks(10, true);
      this._showEmote("barrel roll!");
      if (this._thoughtCooldown < 4) this.showThought("trick_roll");
    } else if (this._trick === "playdead") {
      this._idlePaused = true;
      this._idleAnim = "sit";
      this._idleTimer = 3.6;
      this._showEmote("*flop!*");
      if (this._thoughtCooldown < 4) this.showThought("trick_playdead");
    } else if (this._trick === "beg") {
      this._idlePaused = true;
      this._idleAnim = "sit";
      this._idleTimer = 3.5;
      this._emitSparks(6, true);
      this._showEmote("pretty please~");
      if (this._thoughtCooldown < 4) this.showThought("trick_beg");
    } else {
      this._idlePaused = true;
      this._idleAnim = "sit";
      this._idleTimer = 3.5;
      this._emitSparks(8);
      this._showEmote("*shakes paw*");
      if (this._thoughtCooldown < 4) this.showThought("trick_shake");
    }
    if (typeof App !== "undefined" && App.haptic) App.haptic("light");
    return this._trick;
  },

  _hitTestSceneObject(clientX, clientY) {
    if (!this.active || !this._sceneObjects) return null;
    const keys = ["box", "musicbox", "yarn", "lantern", "splash", "bed"];
    let bestKind = null;
    let bestDist = 48;
    for (const k of keys) {
      const obj = this._sceneObjects[k];
      if (!obj || !obj.active) continue;
      const sp = this.worldToScreen(obj.x, obj.y);
      const d = Math.hypot(clientX - sp.x, clientY - sp.y);
      if (d <= bestDist) {
        bestDist = d;
        bestKind = k;
      }
    }
    return bestKind;
  },

  toggleSceneObject(kind = "bed") {
    const obj = this._sceneObjects?.[kind];
    if (!obj) return false;
    if (this._isMobileStationary()) {
      this.reactAffection();
      return false;
    }
    if (!this.active) this.summon();
    const { halfW, halfH, w } = this._getFrustumHalfSize();
    const pr = this._getPanelObstacleRect();
    let floorY = Math.max(-halfH + 1.15, -1.35);
    if (pr && pr.top > 135) {
      const wp = this.screenToWorld(w * 0.5, Math.max(108, pr.top - 78));
      floorY = Math.max(floorY, Math.min(halfH - 1.35, wp.y)) - 0.16;
    }
    obj.active = !obj.active;
    if (obj.active) {
      const xPresets = {
        bed: -Math.min(halfW - 1.15, 3.05),
        splash: Math.min(halfW - 1.15, 3.05),
        lantern: -Math.min(halfW - 1.05, 1.85),
        yarn: Math.min(halfW - 1.05, 1.85),
        musicbox: 0.0,
        box: -Math.min(halfW - 1.05, 0.72),
      };
      const rawX = xPresets[kind] !== undefined ? xPresets[kind] : 0;
      obj.x = Math.max(-(halfW - 0.95), Math.min(halfW - 0.95, rawX));
      obj.y = floorY;
      obj.phase = 0;
      if (obj.group) {
        obj.group.position.set(obj.x, obj.y - 0.44, 0.08);
        obj.group.visible = true;
      }
      this._idlePaused = false;
      this._trick = null;
      this._trickTimer = 0;
      const gotoMap = {
        bed: "goto_bed",
        splash: "goto_splash",
        lantern: "goto_lantern",
        yarn: "goto_yarn",
        musicbox: "goto_musicbox",
        box: "goto_box",
      };
      const emoteMap = {
        bed: "oooh comfy!",
        splash: "splash pad!",
        lantern: "warm starlight~",
        yarn: "yarn ball!!",
        musicbox: "ooh music box~",
        box: "a box!! mine!!",
      };
      this._activity = gotoMap[kind] || "none";
      this._activityTimer = 8.0;
      this.target.x = obj.x;
      this.target.y = floorY + 0.16;
      this._emitSparks(10);
      this._showEmote(emoteMap[kind] || "ooh!");
      if (Math.random() < 0.72) this.showThought(kind);
    } else {
      if (obj.group) obj.group.visible = false;
      if (
        this._activity === `goto_${kind}` ||
        (kind === "bed" && (this._activity === "bed_circle" || this._activity === "bed_knead")) ||
        (kind === "splash" && (this._activity === "splash_play" || this._activity === "splash_shake")) ||
        (kind === "lantern" && this._activity === "lantern_bat") ||
        (kind === "yarn" && this._activity === "yarn_play") ||
        (kind === "musicbox" && this._activity === "music_sway") ||
        (kind === "box" && (this._activity === "box_sniff" || this._activity === "box_peek"))
      ) {
        this._activity = "none";
      }
      if (kind === "bed" && this._idlePaused && this._idleAnim === "nap") {
        this._idlePaused = false;
      }
      this._showEmote("poof~");
    }
    if (typeof HoraceChat !== "undefined" && HoraceChat.syncPlayDrawerState) {
      HoraceChat.syncPlayDrawerState();
    }
    if (typeof App !== "undefined" && App.haptic) App.haptic("light");
    return obj.active;
  },

  triggerZoomies() {
    if (this._isMobileStationary()) {
      this.reactFlip();
      return;
    }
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
    if (Math.random() < 0.55) this.showThought("zoomies");
    if (typeof App !== "undefined" && App.haptic) App.haptic("double");
  },

  tossTreat(originX = null, originY = null) {
    if (this._isMobileStationary()) {
      this.reactAffection();
      return null;
    }
    if (!this.active) this.summon();
    const { halfW, halfH, w } = this._getFrustumHalfSize();
    const isNarrow = w <= 768;
    const pr = this._getPanelObstacleRect();
    let safeMinY = -(halfH - (isNarrow ? 0.95 : 1.15));
    if (pr && pr.top > 135) {
      const wp = this.screenToWorld(w * 0.5, Math.max(108, pr.top - 78));
      safeMinY = Math.max(safeMinY, wp.y);
    }
    const maxY = halfH - (isNarrow ? 0.95 : 1.15);
    const tx = originX !== null ? originX : (this.pos.x >= 0 ? -1 : 1) * (1.0 + Math.random() * Math.max(0.4, halfW - 1.8));
    const ty = originY !== null ? originY : safeMinY + Math.random() * Math.max(0.4, maxY - safeMinY);

    const treat = this._starTreat;
    treat.active = true;
    treat.x = Math.max(-(halfW - 0.65), Math.min(halfW - 0.65, tx));
    treat.y = Math.max(safeMinY, Math.min(maxY, ty));
    treat.vx = (treat.x >= this.pos.x ? -0.4 : 0.4);
    treat.vy = 2.6;
    treat.phase = 0;
    treat.chompTimer = 0;
    if (treat.mesh) {
      treat.mesh.position.set(treat.x, treat.y, 0.18);
      treat.mesh.visible = true;
    }
    this._toyBall.active = false;
    if (this._toyBall.mesh) this._toyBall.mesh.visible = false;
    this._firefly.active = false;
    if (this._firefly.mesh) this._firefly.mesh.visible = false;

    this._petTimer = 0;
    this._idlePaused = false;
    this._activity = "chase_treat";
    this.target.x = treat.x;
    this.target.y = safeMinY;
    this._lastInteractAt = Date.now();
    this._emitSparks(8, true);
    this._showEmote("ooh a treat!");
    if (typeof App !== "undefined" && App.haptic) App.haptic("light");
    return treat;
  },

  isPointNearFirefly(clientX, clientY) {
    if (!this.active || !this._firefly.active) return false;
    if (typeof clientX !== "number" || typeof clientY !== "number") return false;
    const sp = this.worldToScreen(this._firefly.x, this._firefly.y);
    return Math.hypot(clientX - sp.x, clientY - sp.y) <= 52;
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
    this._refreshPanelRect();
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

      if (this._touchDownCandidate && !this.dragging && (this._touchDownCandidate.pointerId === null || e.pointerId === undefined || e.pointerId === this._touchDownCandidate.pointerId)) {
        const cand = this._touchDownCandidate;
        const moveDist = Math.hypot(e.clientX - cand.startX, e.clientY - cand.startY);
        const heldMs = performance.now() - cand.startT;
        if ((moveDist > 26 || (heldMs > 280 && moveDist > 10)) && !this._isMobileStationary()) {
          this._touchDownCandidate = null;
          this._activePointerId = cand.pointerId;
          this.dragging = true;
          this.hovered = true;
          this._idlePaused = false;
          document.body.classList.add("horace-3d-grabbing");
          this._downPos = { x: cand.startX, y: cand.startY };
          this._downWorld = { offX: this.pos.x - wp.x, offY: this.pos.y - wp.y };
          this._dragTarget = { x: this.pos.x, y: this.pos.y };
          this._dragVel = { x: 0, y: 0 };
          this._lastPtr = { x: e.clientX, y: e.clientY, t: performance.now() };
          this._pickupShockTimer = 0.55;
          this.scaleSpring = { x: 0.88, y: 1.14, z: 0.92 };
          this._emitSparks(8, true);
          if (e.cancelable) e.preventDefault();
          return;
        }
      }

      if (this._draggingObj && (this._draggingObj.pointerId === null || e.pointerId === undefined || e.pointerId === this._draggingObj.pointerId)) {
        const dObj = this._draggingObj;
        const obj = this._sceneObjects?.[dObj.kind];
        if (obj) {
          const { halfW, halfH, w } = this._getFrustumHalfSize();
          const pr = this._getPanelObstacleRect();
          let minFloorY = Math.max(-halfH + 0.95, -halfH * 0.75);
          if (pr && pr.top > 135) {
            const pWp = this.screenToWorld(w * 0.5, Math.max(108, pr.top - 78));
            minFloorY = Math.max(minFloorY, Math.min(halfH - 1.25, pWp.y) - 0.18);
          }
          obj.x = Math.max(-(halfW - 0.75), Math.min(halfW - 0.75, wp.x + dObj.offX));
          obj.y = Math.max(minFloorY, Math.min(halfH - 0.95, wp.y + dObj.offY));
          if (obj.group) {
            obj.group.position.set(obj.x, obj.y - 0.44, 0.08);
          }
          if (Math.hypot(e.clientX - dObj.downX, e.clientY - dObj.downY) > 6) {
            dObj.moved = true;
          }
          if (this._activity === `goto_${dObj.kind}`) {
            this.target.x = obj.x;
            this.target.y = obj.y + 0.16;
          }
        }
        if (e.cancelable) e.preventDefault();
        return;
      }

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
        if (this._petTimer <= 0.04) this._choosePetPose();
        this._petTimer = 0.85;
        this._petLeanX = Math.max(-1, Math.min(1, (wp.x - this.pos.x) * 1.1));
        this._petLeanY = Math.max(-1, Math.min(1, (wp.y - this.pos.y) * 0.9));
        this._petZone = (wp.y - this.pos.y) > 0.22 ? "ears" : "body";
        if (this._petEmoteCooldown <= 0) {
          this._petEmoteCooldown = 2.6;
          if (typeof App !== "undefined" && App.haptic) App.haptic("petPurr", true);
          this._emitSparks(6, true);
          if (e.pointerType === "touch" && typeof App !== "undefined" && App.haptic) {
            App.haptic("light");
          }
          if (Math.random() < 0.35 && this._thoughtCooldown <= 2.0) {
            this.showThought("pet");
          } else if (Math.random() < 0.72) {
            const zonePool = this._petZone === "ears"
              ? ["right behind the ears", "*leans into hand*", "ear scritches~", "mrrp~"]
              : this.PET_EMOTES;
            this._showEmote(zonePool[Math.floor(Math.random() * zonePool.length)]);
          }
        }
      }
    }, { passive: false });

    window.addEventListener("pointerdown", (e) => {
      if (!this.active) return;
      if (e.button !== undefined && e.button !== 0 && e.pointerType === "mouse") return;
      if (e.target && e.target.closest && e.target.closest("#horacePanel, #horaceToggleBtn, .app-header")) return;
      const isTouch = e.pointerType === "touch";
      if (this.isPointNearFirefly(e.clientX, e.clientY)) {
        this._lastInteractAt = Date.now();
        const fly = this._firefly;
        fly.vx = (Math.random() < 0.5 ? -1 : 1) * (4.2 + Math.random() * 1.8);
        fly.vy = 2.4 + (Math.random() - 0.3) * 2.4;
        fly.crouchCooldown = 0.45;
        this._emitSparks(6, true);
        this._showEmote("zip!");
        if (typeof App !== "undefined" && App.haptic) App.haptic("tick");
        if (e.cancelable) e.preventDefault();
        return;
      }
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
      const hitCazz = this._hitTest(e.clientX, e.clientY, isTouch);
      if (!hitCazz && !this._isMobileStationary()) {
        const hitObjKind = this._hitTestSceneObject(e.clientX, e.clientY);
        if (hitObjKind) {
          const obj = this._sceneObjects[hitObjKind];
          const wpObj = this.screenToWorld(e.clientX, e.clientY);
          this._draggingObj = {
            kind: hitObjKind,
            pointerId: e.pointerId !== undefined ? e.pointerId : null,
            downX: e.clientX,
            downY: e.clientY,
            offX: obj.x - wpObj.x,
            offY: obj.y - wpObj.y,
            moved: false,
          };
          document.body.classList.add("horace-3d-grabbing");
          this._emitSparks(4, true);
          if (typeof App !== "undefined" && App.haptic) App.haptic("tick", true);
          if (e.cancelable) e.preventDefault();
          return;
        }
      }
      if (!hitCazz) return;

      this._lastInteractAt = Date.now();
      const wp = this.screenToWorld(e.clientX, e.clientY);
      if (isTouch) {
        // Touch: start cozy in-place petting first; promote to drag only if finger moves deliberately
        this._touchDownCandidate = {
          pointerId: e.pointerId !== undefined ? e.pointerId : null,
          startX: e.clientX,
          startY: e.clientY,
          startT: performance.now(),
        };
        this.hovered = true;
        if (this._petTimer <= 0.04) this._choosePetPose();
        this._petTimer = 0.85;
        this._petLeanX = Math.max(-1, Math.min(1, (wp.x - this.pos.x) * 1.1));
        this._petLeanY = Math.max(-1, Math.min(1, (wp.y - this.pos.y) * 0.9));
        if (this._petEmoteCooldown <= 0) {
          this._petEmoteCooldown = 2.4;
          if (typeof App !== "undefined" && App.haptic) App.haptic("petPurr", true);
          this._emitSparks(5, true);
          this._showEmote(this.PET_EMOTES[Math.floor(Math.random() * this.PET_EMOTES.length)]);
        }
        if (typeof App !== "undefined" && App.haptic) App.haptic("light");
        if (e.cancelable) e.preventDefault();
        return;
      }

      this._activePointerId = e.pointerId !== undefined ? e.pointerId : null;
      this.dragging = true;
      this.hovered = true;
      this._idlePaused = false;
      document.body.classList.add("horace-3d-grabbing");
      this._downPos = { x: e.clientX, y: e.clientY };
      this._downWorld = { offX: this.pos.x - wp.x, offY: this.pos.y - wp.y };
      this._dragTarget = { x: this.pos.x, y: this.pos.y };
      this._dragVel = { x: 0, y: 0 };
      this._lastPtr = { x: e.clientX, y: e.clientY, t: performance.now() };
      this._pickupShockTimer = 0.55;
      this.scaleSpring = { x: 0.88, y: 1.14, z: 0.92 };
      this._emitSparks(8, true);
      if (this._thoughtCooldown < 2.5 || Math.random() < 0.72) {
        this._showEmote(this.PICKUP_EMOTES[Math.floor(Math.random() * this.PICKUP_EMOTES.length)]);
      }
      if (isTouch && typeof App !== "undefined" && App.haptic) App.haptic("detent");
      if (e.cancelable) e.preventDefault();
    }, { passive: false });

    const releaseDrag = (e) => {
      if (this._draggingObj && (this._draggingObj.pointerId === null || e.pointerId === undefined || e.pointerId === this._draggingObj.pointerId)) {
        const dObj = this._draggingObj;
        this._draggingObj = null;
        document.body.classList.remove("horace-3d-grabbing");
        const obj = this._sceneObjects?.[dObj.kind];
        if (obj && obj.active) {
          if (!dObj.moved) {
            this._idlePaused = false;
            this._activity = `goto_${dObj.kind}`;
            this._activityTimer = 7.5;
            this.target.x = obj.x;
            this.target.y = obj.y + 0.16;
            if (Math.random() < 0.55) this.showThought(dObj.kind);
          } else {
            this._emitSparks(6, true);
            if (this._idlePaused && this._idleAnim === "nap" && dObj.kind === "bed") {
              this._idlePaused = false;
              this._activity = "goto_bed";
              this._activityTimer = 7.5;
            }
          }
          if (typeof App !== "undefined" && App.haptic) App.haptic("light", true);
        }
        return;
      }
      if (this._touchDownCandidate && (this._touchDownCandidate.pointerId === null || e.pointerId === undefined || e.pointerId === this._touchDownCandidate.pointerId)) {
        const cand = this._touchDownCandidate;
        this._touchDownCandidate = null;
        this._lastInteractAt = Date.now();
        const movedTouch = Math.hypot(e.clientX - cand.startX, e.clientY - cand.startY);
        const heldMs = performance.now() - cand.startT;
        if (movedTouch < 14 && heldMs < 240) {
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
        }
        return;
      }
      if (!this.dragging) return;
      if (this._activePointerId !== null && e.pointerId !== undefined && e.pointerId !== this._activePointerId) return;
      this.dragging = false;
      this._activePointerId = null;
      this._lastInteractAt = Date.now();
      document.body.classList.remove("horace-3d-grabbing");
      const throwVx = this._dragVel.x;
      const throwVy = this._dragVel.y;
      this._dragVel.x = 0;
      this._dragVel.y = 0;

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
        this.vel.x = Math.max(-cap, Math.min(cap, throwVx * 0.45));
        this.vel.y = Math.max(-cap, Math.min(cap, throwVy * 0.45));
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

    const bd = document.getElementById("horaceBackdrop");
    if (bd) {
      bd.addEventListener("contextmenu", (e) => {
        if (!this.active) return;
        e.preventDefault();
        const wp = this.screenToWorld(e.clientX, e.clientY);
        this.tossTreat(wp.x, wp.y);
      });
    }
  },

  _stepPhysics(dt) {
    this._t += dt;
    this._summonAge += dt;
    if (this._boopTimer > 0) this._boopTimer = Math.max(0, this._boopTimer - dt);
    if (this._flipTimer > 0) this._flipTimer = Math.max(0, this._flipTimer - dt);
    if (this._yawnTimer > 0) this._yawnTimer = Math.max(0, this._yawnTimer - dt);
    if (this._stretchTimer > 0) this._stretchTimer = Math.max(0, this._stretchTimer - dt);
    if (this._snowPounceTimer > 0) this._snowPounceTimer = Math.max(0, this._snowPounceTimer - dt);
    if (this._yipTimer > 0) this._yipTimer = Math.max(0, this._yipTimer - dt);
    if (this._speakTimer > 0) this._speakTimer = Math.max(0, this._speakTimer - dt);
    if (this._celebrateTimer > 0) this._celebrateTimer = Math.max(0, this._celebrateTimer - dt);
    const activePlay = this._activity === "firefly_chase" || this._activity === "chase_ball" || this._activity === "zoomies";
    this._exertion = activePlay || this._smoothSpeed > 2.2
      ? Math.min(1, this._exertion + dt * 0.28)
      : Math.max(0, this._exertion - dt * 0.085);
    const rawYawnTarget = this._yawnTimer > 0 ? 1 : 0;
    this._yawnBlend += (rawYawnTarget - this._yawnBlend) * (1 - Math.exp(-8 * dt));
    if (this._petTimer > 0) {
      this._petTimer = Math.max(0, this._petTimer - dt);
      this._petSparkTimer -= dt;
      if (this._petSparkTimer <= 0) {
        this._petSparkTimer = 0.24;
        this._emitSparks(2, true);
      }
    } else {
      const leanDecay = Math.exp(-8 * dt);
      this._petLeanX *= leanDecay;
      this._petLeanY *= leanDecay;
    }
    if (this._petEmoteCooldown > 0) this._petEmoteCooldown = Math.max(0, this._petEmoteCooldown - dt);
    if (this._typingAttentionTimer > 0) this._typingAttentionTimer = Math.max(0, this._typingAttentionTimer - dt);
    if (this._pickupShockTimer > 0) this._pickupShockTimer = Math.max(0, this._pickupShockTimer - dt);
    if (this._panelAvoidCooldown > 0) this._panelAvoidCooldown = Math.max(0, this._panelAvoidCooldown - dt);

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
      if (this._thoughtFullText && this._thoughtRevealChars < this._thoughtFullText.length && this._thoughtTextEl && !this._thoughtEl?.classList.contains("is-emote")) {
        const nowMs = (typeof performance !== "undefined" && performance.now) ? performance.now() : Date.now();
        const elapsedMs = Math.max(0, nowMs - (this._thoughtStartMs || nowMs));
        const targetChars = Math.min(this._thoughtFullText.length, Math.max(1, 1 + Math.floor(elapsedMs / 28)));
        if (targetChars !== this._thoughtRevealChars) {
          this._thoughtRevealChars = targetChars;
          this._thoughtTextEl.textContent = this._thoughtFullText.slice(0, this._thoughtRevealChars);
        }
      }
      this._positionThoughtBubble(false, dt);
      if (this._thoughtTimer <= 0 && this._thoughtEl) {
        this._thoughtEl.classList.remove("is-visible", "is-emote", "is-pop");
        this._thoughtFullText = "";
      }
    } else if (this._thoughtCooldown > 0) {
      this._thoughtCooldown = Math.max(0, this._thoughtCooldown - dt);
    } else if (this._summonAge > 2.2 && !this.dragging && this.mood !== "thinking" && !this.busyAnim) {
      const cat = this._activity === "chase_ball" ? "ball" : (this._idlePaused && this._idleAnim === "nap") ? "nap" : null;
      this.showThought(cat);
    }

    if (this._cameoTimer > 0) {
      const chatOpen = typeof HoraceChat !== "undefined" && HoraceChat.isOpen;
      if (chatOpen) {
        this._cameoTimer = 0;
        this._cameoActive = false;
      } else {
        this._cameoTimer = Math.max(0, this._cameoTimer - dt);
        if (this._cameoTimer <= 0 && this._cameoActive) {
          this._cameoActive = false;
          this.dismiss();
          return;
        }
      }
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
    // Dedicated grounded stage floor for prancing firefly pursuit (safely above Cazz dock with leap headroom above)
    const chaseFloorY = Math.max(minY + 0.24, Math.min(maxY - 1.35, ballFloorY + 0.16));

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
          const won = ball.catches >= 3;
          ball.active = false;
          if (ball.mesh) ball.mesh.visible = false;
          this._activity = "none";
          if (won) this.triggerCelebration(1.55);
          if (this._thoughtCooldown < 4) this.showThought("ball");
        }
      } else if (ball.life <= 0) {
        ball.active = false;
        if (ball.mesh) ball.mesh.visible = false;
        if (this._activity === "chase_ball") this._activity = "none";
      }
    }

    // Step Winged Spirit Firefly & Evasive Chase Sequence (flies in from off-screen, chases until caught!)
    if (this._firefly.active) {
      const fly = this._firefly;
      fly.chaseElapsed += dt;
      fly.phase += dt * (4.2 + fly.fleeEnergy * 2.2);
      fly.wingPhase += dt * (44 + fly.fleeEnergy * 18);

      if (fly.entering) {
        const prevFx = fly.x;
        const prevFy = fly.y;
        const safeFlyDt = Math.max(0.008, dt);
        fly.enterT = Math.min(1, (fly.enterT || 0) + dt / Math.max(0.25, fly.enterDur || 0.8));
        const ease = 1 - Math.pow(1 - fly.enterT, 3);
        const arcY = Math.sin(fly.enterT * Math.PI * 2) * (1 - fly.enterT) * 0.28;
        fly.x = fly.startX + (fly.baseX - fly.startX) * ease;
        fly.y = fly.startY + (fly.baseY - fly.startY) * ease + arcY;
        fly.vx = (fly.x - prevFx) / safeFlyDt;
        fly.vy = (fly.y - prevFy) / safeFlyDt;
        if (fly.mesh) {
          fly.mesh.position.set(fly.x, fly.y, 0.24);
          fly.mesh.rotation.set(0, Math.atan2(fly.vx, Math.max(0.45, Math.abs(fly.vy) + 0.5)), 0);
          const flap = Math.sin(fly.wingPhase) * 0.88;
          if (fly.wingL) fly.wingL.rotation.z = 0.22 + flap;
          if (fly.wingR) fly.wingR.rotation.z = -0.22 - flap;
        }
        if (fly.enterT >= 1) {
          fly.x = fly.baseX;
          fly.y = fly.baseY;
          fly.vx = Math.max(-4.5, Math.min(4.5, fly.vx * 0.45));
          fly.vy = Math.max(-3.0, Math.min(3.0, fly.vy * 0.45));
          fly.entering = false;
          this._activity = "firefly_chase";
          this._activityTimer = 0;
        }
      } else {
      if (fly.evadeCooldown > 0) fly.evadeCooldown = Math.max(0, fly.evadeCooldown - dt);
      if (fly.crouchCooldown > 0) fly.crouchCooldown = Math.max(0, fly.crouchCooldown - dt);
      if (fly.chaseElapsed > 7.5 && fly.evadesLeft > 0) {
        fly.evadesLeft = 0;
      }
      if (fly.evadesLeft <= 0 || fly.chaseElapsed > 7.5) {
        fly.fleeEnergy = Math.max(0.14, fly.fleeEnergy - dt * 0.44);
      }

      const { flyMinX, flyMaxX, flyMinY, flyMaxY } = this._getFireflyFlightBounds();

      const fdx = fly.x - this.pos.x;
      const fdy = fly.y - this.pos.y;
      const fDist = Math.hypot(fdx, fdy);

      // Gentle evasive juke when Cazz closes in (so dodge burst catches reliably instead of infinite kiting)
      if (fDist < 1.95 && this._activity !== "pounce_crouch" && fly.fleeEnergy > 0.22) {
        const safeD = Math.max(0.18, fDist);
        const ux = fdx / safeD;
        const uy = fdy / safeD;
        const perpX = -uy * Math.sin(fly.phase * 1.45);
        const perpY = ux * Math.sin(fly.phase * 1.45);
        const fleeAccel = (fly.evadesLeft > 0 ? 2.1 : 0.35) * fly.fleeEnergy;
        fly.vx += (ux * fleeAccel + perpX * 1.9 - fly.x * 0.65) * dt;
        fly.vy += (uy * fleeAccel + perpY * 1.6 - (fly.y - (flyMinY + flyMaxY) * 0.5) * 0.75) * dt;
      }

      // Dramatic darting dodge burst right before Cazz's paws land!
      if (
        (fDist < 1.35 || (this._activity === "pounce_leap" && fDist < 1.55)) &&
        fly.evadesLeft > 0 &&
        fly.evadeCooldown <= 0
      ) {
        fly.evadesLeft -= 1;
        fly.evadeCooldown = 0.82;
        fly.crouchCooldown = 0.72;
        const safeD = Math.max(0.15, fDist);
        let escapeX = (fdx / safeD) * 0.7 + (-Math.sign(fly.x || 1)) * 0.65;
        let escapeY = (fdy / safeD) * 0.55 + (Math.random() - 0.35) * 0.9;
        const eLen = Math.max(0.2, Math.hypot(escapeX, escapeY));
        const burstSpd = 6.0 + Math.random() * 1.3;
        fly.vx = (escapeX / eLen) * burstSpd;
        fly.vy = (escapeY / eLen) * burstSpd;
        this._spawnTrailWisp(fly.x, fly.y, 0.16, 0.95, 1.0);
        if (this._activity === "pounce_leap" || this._activity === "pounce_crouch") {
          this._activity = "firefly_chase";
          this.vel.x *= 0.45;
          this.vel.y = Math.max(-1.0, this.vel.y * 0.45);
          this._showEmote(this.FIREFLY_DODGE_EMOTES[Math.floor(Math.random() * this.FIREFLY_DODGE_EMOTES.length)]);
          if (Math.random() < 0.48 && this._thoughtCooldown <= 2.0) this.showThought("firefly_dodge");
          if (typeof App !== "undefined" && App.haptic) App.haptic("tick");
        }
      }

      // Organic hovering buzz & air damping (slows cleanly once tired)
      fly.vx += Math.cos(fly.phase * 1.7) * (fly.evadesLeft <= 0 ? 1.2 : 2.2) * dt;
      fly.vy += Math.sin(fly.phase * 2.3) * (fly.evadesLeft <= 0 ? 1.0 : 1.7) * dt;
      const flyDrag = Math.exp(-(fly.evadesLeft <= 0 ? 4.2 : 2.8) * dt);
      fly.vx *= flyDrag;
      fly.vy *= flyDrag;
      fly.x += fly.vx * dt;
      fly.y += fly.vy * dt;

      if (fly.x < flyMinX) {
        fly.x += (flyMinX - fly.x) * Math.min(1, dt * 8);
        fly.vx = Math.abs(fly.vx) * 0.55 + 0.65;
      } else if (fly.x > flyMaxX) {
        fly.x += (flyMaxX - fly.x) * Math.min(1, dt * 8);
        fly.vx = -Math.abs(fly.vx) * 0.55 - 0.65;
      }
      if (fly.y < flyMinY) {
        fly.y += (flyMinY - fly.y) * Math.min(1, dt * 8);
        fly.vy = Math.abs(fly.vy) * 0.55 + 0.55;
      } else if (fly.y > flyMaxY) {
        fly.y += (flyMaxY - fly.y) * Math.min(1, dt * 8);
        fly.vy = -Math.abs(fly.vy) * 0.55 - 0.45;
      }

      if (fly.mesh) {
        fly.mesh.position.set(fly.x, fly.y, 0.24);
        const yawFly = Math.atan2(fly.vx, Math.max(0.45, Math.abs(fly.vy) + 0.55));
        fly.mesh.rotation.set(
          Math.max(-0.45, Math.min(0.45, fly.vy * 0.08)),
          yawFly,
          Math.max(-0.5, Math.min(0.5, -fly.vx * 0.08))
        );
        const flap = Math.sin(fly.wingPhase) * 0.88;
        if (fly.wingL) fly.wingL.rotation.z = 0.22 + flap;
        if (fly.wingR) fly.wingR.rotation.z = -0.22 - flap;
        if (fly.glow) {
          const lanternPulse = 0.78 + 0.22 * Math.sin(fly.phase * 3.1);
          fly.glow.scale.setScalar(0.50 + lanternPulse * 0.16);
          fly.glow.material.opacity = 0.72 + lanternPulse * 0.24;
        }
      }

      const catchDist = Math.hypot(fly.x - this.pos.x, fly.y - this.pos.y);
      const catchReady = fly.evadesLeft <= 0 && (catchDist < (this._activity === "pounce_leap" ? 1.32 : 0.54) || (fly.chaseElapsed > 9.2 && catchDist < 1.35));
      const horizAlign = Math.abs(fly.x - this.pos.x);
      if (this._activity === "firefly_notice") {
        this._activityTimer -= dt;
        if (this._activityTimer <= 0) {
          this._activity = "firefly_chase";
          this._activityTimer = 0;
        }
      } else if (this._activity === "firefly_chase") {
        if (catchReady) {
          fly.active = false;
          if (fly.mesh) fly.mesh.visible = false;
          this._activity = "none";
          this._yipTimer = 0.42;
          this._boopTimer = 0.85;
          this.vel.x *= 0.35;
          this.vel.y = 1.4;
          this.scaleSpring = { x: 1.18, y: 0.86, z: 1.12 };
          this._emitSparks(18);
          this._showEmote("gotcha!");
          this.triggerCelebration(1.55);
          if (Math.random() < 0.82) this.showThought("pounce");
          if (typeof App !== "undefined" && App.haptic) App.haptic("double");
        } else if (horizAlign <= 1.85 && Math.abs(this.pos.y - chaseFloorY) < 0.52 && fly.crouchCooldown <= 0) {
          this._activity = "pounce_crouch";
          this._activityTimer = 0.32;
          if (fly.chaseElapsed < 2.2) this._showEmote("...stalk");
        }
      } else if (this._activity === "pounce_crouch") {
        this._activityTimer -= dt;
        this.target.x = fly.x;
        this.target.y = chaseFloorY;
        if (this._activityTimer <= 0) {
          this._activity = "pounce_leap";
          this._activityTimer = 0.54;
          const dx = fly.x + fly.vx * 0.22 - this.pos.x;
          const dy = fly.y + fly.vy * 0.22 - this.pos.y;
          const leapT = 0.44;
          const leapG = 9.2;
          this.vel.x = Math.max(-10.5, Math.min(10.5, dx / leapT));
          this.vel.y = Math.max(-4.5, Math.min(11.8, dy / leapT + 0.5 * leapG * leapT));
          this.scaleSpring = { x: 0.86, y: 1.20, z: 0.92 };
          this._showEmote("pounce!");
        }
      } else if (this._activity === "pounce_leap") {
        this._activityTimer -= dt;
        if (catchReady) {
          fly.active = false;
          if (fly.mesh) fly.mesh.visible = false;
          this._activity = "none";
          this._yipTimer = 0.42;
          this._boopTimer = 0.85;
          this.vel.x *= 0.35;
          this.vel.y = 1.2;
          this.scaleSpring = { x: 1.18, y: 0.86, z: 1.12 };
          this._emitSparks(18);
          this._showEmote("gotcha!");
          this.triggerCelebration(1.55);
          if (Math.random() < 0.82) this.showThought("pounce");
          if (typeof App !== "undefined" && App.haptic) App.haptic("double");
        } else if (this._activityTimer <= 0 || (this.vel.y < 0 && this.pos.y <= chaseFloorY + 0.04)) {
          // Firefly evaded or leap touched back down on floor — cushion-land & resume grounded prance pursuit
          if (this.pos.y < chaseFloorY) this.pos.y = chaseFloorY;
          this.vel.y = Math.max(0, this.vel.y * 0.15);
          this.scaleSpring = { x: 1.14, y: 0.86, z: 1.08 };
          this._activity = "firefly_chase";
          fly.crouchCooldown = 0.58;
        }
      }
      } // end !fly.entering
    }

    // Step Crystal Star Berry Treat (falls briskly onto chaseFloorY, Cazz runs along floor & chomps)
    if (this._starTreat.active) {
      const tr = this._starTreat;
      tr.phase += dt * 5.0;
      tr.vy -= 9.2 * dt;
      tr.x += tr.vx * dt;
      tr.y += tr.vy * dt;
      const trFloorY = chaseFloorY;
      if (tr.y < trFloorY) {
        tr.y = trFloorY;
        tr.vy = Math.abs(tr.vy) * 0.36;
        tr.vx *= 0.70;
      }
      if (tr.x < minX) { tr.x = minX; tr.vx = Math.abs(tr.vx) * 0.7; }
      if (tr.x > maxX) { tr.x = maxX; tr.vx = -Math.abs(tr.vx) * 0.7; }
      if (tr.mesh) {
        tr.mesh.position.set(tr.x, tr.y + Math.sin(tr.phase) * 0.04, 0.18);
        tr.mesh.rotation.y += dt * 2.8;
      }
      if (Math.abs(tr.x - this.pos.x) < 0.72 && Math.abs(tr.y - this.pos.y) < 0.85 && !this.dragging) {
        tr.active = false;
        if (tr.mesh) tr.mesh.visible = false;
        this._activity = "none";
        this._yipTimer = 0.46;
        this._boopTimer = 0.65;
        this._choosePetPose();
        this._petTimer = 1.1;
        this.vel.x *= 0.25;
        this.vel.y = tr.y > chaseFloorY + 0.18 ? 1.5 : 0.4;
        this.scaleSpring = { x: 1.16, y: 0.88, z: 1.12 };
        this._emitSparks(14, true);
        this._showEmote(this.TREAT_EMOTES[Math.floor(Math.random() * this.TREAT_EMOTES.length)]);
        if (Math.random() < 0.65) this.showThought("treat");
        if (typeof App !== "undefined" && App.haptic) App.haptic("double");
      }
    }

    if (this._activity === "snow_pounce") {
      this.target.x = this.pos.x;
      this.target.y = this.pos.y;
      if (this._snowPounceTimer <= 0) {
        this._activity = "none";
        this._pickRoamWaypoint(true);
      }
    } else if (this._activity === "zoomies") {
      this._activityTimer -= dt;
      this.target.x = Math.sin(this._t * 3.1) * Math.max(0.9, halfW * 0.62);
      this.target.y = Math.max(ballFloorY + 0.25, Math.min(maxY - 0.2, 0.5 + Math.sin(this._t * 6.2) * 0.55));
      if (this._activityTimer <= 0) {
        this._activity = "none";
        this._pickRoamWaypoint(true);
      }
    } else if (this._activity === "none" && !this.dragging && !this.busyAnim && this.mood === "idle") {
      const busyRest = this._idlePaused && (this._idleAnim === "nap" || this._idleAnim === "stretch" || this._idleAnim === "yawn" || this._idleAnim === "groom" || this._idleAnim === "ear_scratch" || this._idleAnim === "chase_tail");
      if (!busyRest) {
        this._autoActivityTimer -= dt;
        if (this._autoActivityTimer <= 0) {
          this._autoActivityTimer = 15.0 + Math.random() * 8.0;
          if (this._summonAge > 4.0) {
            if (Math.random() < 0.65) {
              this.triggerPounce();
            } else {
              this.triggerSnowPounce();
            }
          }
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
      if (this._activity === "firefly_notice" && this._firefly.active) {
        // Hold smoothly in place & damp velocity during the brief ear-perk orient lead-in
        this.target.x = this.pos.x;
        this.target.y = this.pos.y;
        this.vel.x *= Math.exp(-12 * dt);
        this.vel.y *= Math.exp(-12 * dt);
      } else if (this._activity === "chase_ball" && this._toyBall.active) {
        this.target.x = this._toyBall.x;
        this.target.y = chaseFloorY;
      } else if (this._activity === "chase_treat" && this._starTreat.active) {
        // Always stay grounded along chaseFloorY when sprinting toward a tossed treat
        this.target.x = this._starTreat.x;
        this.target.y = chaseFloorY;
      } else if (this._activity === "firefly_chase" && this._firefly.active) {
        // Track horizontally beneath the hovering firefly along chaseFloorY so Cazz prances instead of floating
        this.target.x = this._firefly.x + this._firefly.vx * 0.14;
        this.target.y = chaseFloorY;
      } else if (this._activity === "pounce_crouch" && this._firefly.active) {
        // Hold crouch steady while eyeing the firefly
        this.vel.x *= Math.exp(-10 * dt);
        this.vel.y *= Math.exp(-10 * dt);
      } else if ((this._activity === "goto_bed" || this._activity === "bed_circle" || this._activity === "bed_knead") && this._sceneObjects?.bed?.active) {
        const bed = this._sceneObjects.bed;
        if (this._activity === "goto_bed") {
          this.target.x = bed.x;
          this.target.y = bed.y + 0.16;
          if (Math.hypot(bed.x - this.pos.x, (bed.y + 0.16) - this.pos.y) < 0.38) {
            this._activity = "bed_circle";
            this._activityTimer = 2.4;
            bed.phase = 0;
            this._showEmote("sniff sniff~");
          }
        } else if (this._activity === "bed_circle") {
          bed.phase = (bed.phase || 0) + dt * 3.45;
          const circR = 0.36 * Math.max(0.2, Math.min(1, this._activityTimer / 1.0));
          this.target.x = bed.x + Math.cos(bed.phase) * circR;
          this.target.y = bed.y + 0.16 + Math.sin(bed.phase) * circR * 0.42;
          this._activityTimer -= dt;
          if (this._activityTimer <= 0) {
            this._activity = "bed_knead";
            this._activityTimer = 1.2;
            this.target.x = bed.x;
            this.target.y = bed.y + 0.16;
            this._showEmote("*knead knead~*");
          }
        } else {
          this.pos.x += (bed.x - this.pos.x) * Math.min(1, dt * 6);
          this.pos.y += (bed.y + 0.16 - this.pos.y) * Math.min(1, dt * 6);
          this._activityTimer -= dt;
          if (this._activityTimer <= 0) {
            this.pos.x = bed.x;
            this.pos.y = bed.y + 0.16;
            this.vel.x *= 0.2;
            this.vel.y *= 0.2;
            this._activity = "none";
            this._idlePaused = true;
            this._idleAnim = "nap";
            this._idleTimer = 15.0;
            this._showEmote("zzz~");
          }
        }
      } else if ((this._activity === "goto_splash" || this._activity === "splash_play" || this._activity === "splash_shake") && this._sceneObjects?.splash?.active) {
        const spPad = this._sceneObjects.splash;
        if (this._activity === "goto_splash") {
          this.target.x = spPad.x;
          this.target.y = spPad.y + 0.18;
          if (Math.hypot(spPad.x - this.pos.x, (spPad.y + 0.18) - this.pos.y) < 0.34) {
            this._activity = "splash_play";
            this._activityTimer = 3.2;
            this._showEmote("splish splash!");
          }
        } else if (this._activity === "splash_play") {
          this.target.x = spPad.x + Math.sin(this._t * 6.5) * 0.22;
          this.target.y = spPad.y + 0.18;
          this._activityTimer -= dt;
          if (this._activityTimer <= 0) {
            this._activity = "splash_shake";
            this._activityTimer = 1.35;
            this._wetSplashDrops = 1.0;
            this._showEmote("brrr~ shake off!");
            this._emitSparks(12, true);
          }
        } else {
          const sideX = spPad.x >= 0 ? -0.68 : 0.68;
          this.target.x = spPad.x + sideX;
          this.target.y = spPad.y + 0.18;
          this._activityTimer -= dt;
          this._wetSplashDrops = Math.max(0, this._wetSplashDrops - dt * 0.72);
          if (Math.random() < dt * 10) this._emitSparks(2, true);
          if (this._activityTimer <= 0) {
            this._activity = "none";
            this._idlePaused = false;
            this._stretchTimer = 0.85;
            this._showEmote("all refreshed!");
          }
        }
      } else if ((this._activity === "goto_lantern" || this._activity === "lantern_bat") && this._sceneObjects?.lantern?.active) {
        const lt = this._sceneObjects.lantern;
        const standX = lt.x + (this.pos.x >= lt.x ? 0.72 : -0.72);
        this.target.x = standX;
        this.target.y = lt.y + 0.16;
        if (this._activity === "goto_lantern") {
          if (Math.hypot(standX - this.pos.x, (lt.y + 0.16) - this.pos.y) < 0.42) {
            this._activity = "lantern_bat";
            this._activityTimer = 3.4;
            lt.energy = 1.0;
            this._showEmote("boop!");
            this._emitSparks(8, true);
          }
        } else {
          this._activityTimer -= dt;
          lt.energy = Math.max(lt.energy || 0, 0.55 + Math.sin(this._t * 3.8) * 0.35);
          if (this._activityTimer <= 0) {
            this._activity = "none";
            this._idlePaused = false;
          }
        }
      } else if ((this._activity === "goto_yarn" || this._activity === "yarn_play") && this._sceneObjects?.yarn?.active) {
        const yn = this._sceneObjects.yarn;
        const nearX = yn.x + (this.pos.x >= yn.x ? 0.52 : -0.52);
        if (this._activity === "goto_yarn") {
          this.target.x = nearX;
          this.target.y = yn.y + 0.14;
          if (Math.hypot(nearX - this.pos.x, (yn.y + 0.14) - this.pos.y) < 0.42) {
            this._activity = "yarn_play";
            this._activityTimer = 3.6;
            yn.phase = 0;
            this._showEmote("bap bap~");
          }
        } else {
          yn.phase = (yn.phase || 0) + dt * 4.2;
          const rollOff = Math.sin(yn.phase) * 0.42;
          this.target.x = yn.x + rollOff * 0.72 + (this.pos.x >= yn.x ? 0.36 : -0.36);
          this.target.y = yn.y + 0.14;
          yn.rollZ = rollOff * 3.8;
          this._activityTimer -= dt;
          if (this._activityTimer <= 0) {
            this._activity = "none";
            this._idlePaused = false;
            yn.rollZ = 0;
            this._showEmote("mine~");
          }
        }
      } else if ((this._activity === "goto_musicbox" || this._activity === "music_sway") && this._sceneObjects?.musicbox?.active) {
        const mb = this._sceneObjects.musicbox;
        const sitX = mb.x + (this.pos.x >= mb.x ? 0.62 : -0.62);
        this.target.x = sitX;
        this.target.y = mb.y + 0.16;
        if (this._activity === "goto_musicbox") {
          if (Math.hypot(sitX - this.pos.x, (mb.y + 0.16) - this.pos.y) < 0.42) {
            this._activity = "music_sway";
            this._activityTimer = 4.8;
            mb.energy = 1.0;
            this._showEmote("♪~");
          }
        } else {
          this._activityTimer -= dt;
          mb.energy = 1.0;
          if (this._activityTimer <= 0) {
            this._activity = "none";
            this._idlePaused = false;
          }
        }
      } else if ((this._activity === "goto_box" || this._activity === "box_sniff" || this._activity === "box_peek") && this._sceneObjects?.box?.active) {
        const bx = this._sceneObjects.box;
        if (this._activity === "goto_box") {
          const edgeX = bx.x + (this.pos.x >= bx.x ? 0.68 : -0.68);
          this.target.x = edgeX;
          this.target.y = bx.y + 0.16;
          if (Math.hypot(edgeX - this.pos.x, (bx.y + 0.16) - this.pos.y) < 0.42) {
            this._activity = "box_sniff";
            this._activityTimer = 1.05;
            this._showEmote("*sniff flap*");
          }
        } else if (this._activity === "box_sniff") {
          this._activityTimer -= dt;
          if (this._activityTimer <= 0) {
            this._activity = "box_peek";
            this._activityTimer = 4.8;
            bx.peekT = 0;
            this._emitSparks(8, true);
            this._showEmote("if I fits...");
          }
        } else {
          bx.peekT = (bx.peekT || 0) + dt;
          const duck = Math.sin(bx.peekT * 2.2) < -0.55 ? -0.06 : 0.04;
          this.pos.x += (bx.x - this.pos.x) * Math.min(1, dt * 8);
          // Rest all 4 paws cleanly inside the hollow box above boxFloor (no paws poking underneath!)
          this.pos.y += (bx.y + 0.58 + duck - this.pos.y) * Math.min(1, dt * 7);
          this.vel.x *= Math.exp(-10 * dt);
          this.vel.y *= Math.exp(-10 * dt);
          this._activityTimer -= dt;
          if (this._activityTimer <= 0) {
            this._activity = "none";
            this._idlePaused = false;
            this.vel.y += 1.6;
            this._showEmote("boop!");
          }
        }
      } else if (!this.dragging && this._petTimer > 0 && this._activity === "none" && this.mood !== "offline") {
        // Stay anchored in place while being petted so user can rub happily without Cazz roaming away
        this.target.x = this.pos.x;
        this.target.y = this.pos.y;
        const petBrake = Math.exp(-18 * dt);
        this.vel.x *= petBrake;
        this.vel.y *= petBrake;
        this._idlePaused = true;
        this._idleTimer = Math.max(this._idleTimer, 2.2);
        this._waypointTimer = Math.max(this._waypointTimer, 2.4);
        this._autoActivityTimer = Math.max(this._autoActivityTimer, 6.0);
      } else if (this._activity === "none" && !this.dragging) {
        if (this._isMobileStationary()) {
          const anchor = this._getMobileAnchor();
          this.target.x = anchor.x;
          this.target.y = anchor.y;
          const mobileFollow = 1 - Math.exp(-6.0 * dt);
          this.pos.x += (anchor.x - this.pos.x) * mobileFollow;
          this.pos.y += (anchor.y - this.pos.y) * mobileFollow;
          this.vel.x *= Math.exp(-12 * dt);
          this.vel.y *= Math.exp(-12 * dt);
          if (this.mood === "offline") {
            this._idlePaused = true;
            this._idleAnim = "nap";
          } else if (this.mood === "thinking" || this.busyAnim) {
            this._idlePaused = true;
            this._idleAnim = "sit";
          } else if (!this._idlePaused) {
            this._idlePaused = true;
            this._cycleIdleAnimation();
          } else {
            this._idleTimer -= dt;
            if (this._idleTimer <= 0) {
              this._cycleIdleAnimation();
            }
          }
        } else {
          const distToTarget = Math.hypot(this.target.x - this.pos.x, this.target.y - this.pos.y);

          if (this.mood === "offline" && !this.busyAnim && this._boopTimer <= 0 && this._flipTimer <= 0) {
            // Remain peacefully curled up sleeping whenever LLM is disconnected / offline
            this._idlePaused = true;
            this._idleAnim = "nap";
            this.target.x = this.pos.x;
            this.target.y = this.pos.y;
          } else if (this._idlePaused && this.mood === "idle" && !this.busyAnim) {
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
            if (distToTarget < 0.42 && (this.mood === "thinking" || this.busyAnim)) {
              this._idlePaused = true;
              this._idleAnim = "sit";
              this._idleTimer = 10.0;
            } else if (distToTarget < 0.34 && this.mood === "idle" && !this.busyAnim && this._summonAge > 1.2) {
              this._idlePaused = true;
              this._cycleIdleAnimation();
            } else if (this._waypointTimer <= 0 || distToTarget < 0.28) {
              this._pickRoamWaypoint(this._typingAttentionTimer > 0 || this.mood === "thinking");
              this._waypointTimer = this.mood === "thinking" ? 8.0 : 4.2 + Math.random() * 2.6;
            }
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
          if (this._panelAvoidCooldown <= 0 && this._activity === "none" && sp.x >= pr.left - 34 && sp.x <= pr.right + 34 && sp.y >= pr.top - 34 && sp.y <= pr.bottom + 34) {
            this._panelAvoidCooldown = 1.4;
            this._idlePaused = false;
            this._pickRoamWaypoint(true);
          }
        }
      }

      const isGroundedPursuit = this._activity === "firefly_chase" || this._activity === "chase_treat" || this._activity === "chase_ball";
      if (this._activity === "firefly_notice" || this._activity === "snow_pounce") {
        const holdBrake = Math.exp(-10 * dt);
        this.vel.x *= holdBrake;
        this.vel.y *= holdBrake;
      } else if (this._activity === "pounce_leap") {
        this.vel.y -= 9.2 * dt;
      } else if (this._activity !== "pounce_crouch") {
        const distToTarget = Math.hypot(this.target.x - this.pos.x, this.target.y - this.pos.y);
        const arrive = this._idlePaused ? 0.28 : Math.min(1.0, distToTarget / 1.15);
        const boost = this._activity === "firefly_chase"
          ? 2.25
          : ((this._activity === "chase_ball" || this._activity === "zoomies" || this._activity === "chase_treat") ? 1.85 : 1.0);
        // Stride-locked push-off surge during grounded firefly / treat pursuit so every gallop stride lands crisply
        const chaseStrideU = (((this._prancePhase % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2)) / (Math.PI * 2);
        const prancePushSurge = isGroundedPursuit
          ? (chaseStrideU < 0.16 ? 0.62 : (chaseStrideU <= 0.74 ? 1.44 : 0.56))
          : 1.0;
        const steerStrength = (this._idlePaused ? 0.55 : (1.55 + 0.85 * arrive)) * boost * prancePushSurge;
        const ax = (this.target.x - this.pos.x) * steerStrength;
        const flyTiredHoming = this._activity === "firefly_chase" && this._firefly.evadesLeft <= 0;
        const damping = Math.exp(-(this._idlePaused ? 6.2 : (isGroundedPursuit ? (flyTiredHoming ? 3.8 : 2.8) : (2.6 + (1 - arrive) * 2.8))) * dt);
        this.vel.x = (this.vel.x + ax * dt) * damping;

        if (isGroundedPursuit) {
          // Smoothly guide pos.y onto chaseFloorY without a 1-frame teleport when transitioning from below
          if (this.pos.y > chaseFloorY + 0.06) {
            this.vel.y -= 10.5 * dt;
          } else if (this.pos.y < chaseFloorY - 0.03) {
            this.vel.y = (this.vel.y + (chaseFloorY - this.pos.y) * 18.0 * dt) * Math.exp(-7.5 * dt);
          } else {
            this.vel.y = (this.vel.y + (chaseFloorY - this.pos.y) * 14.0 * dt) * Math.exp(-9.0 * dt);
          }
          const maxPursuitVx = this._activity === "firefly_chase" ? 6.0 : 5.5;
          if (Math.abs(this.vel.x) > maxPursuitVx) {
            this.vel.x = Math.sign(this.vel.x) * maxPursuitVx;
          }
        } else {
          const ay = (this.target.y - this.pos.y) * steerStrength;
          this.vel.y = (this.vel.y + ay * dt) * damping;
        }
      }

      const speed = Math.hypot(this.vel.x, this.vel.y);
      if (speed > 13) {
        this.vel.x = (this.vel.x / speed) * 13;
        this.vel.y = (this.vel.y / speed) * 13;
      }

      const prevVyFloor = this.vel.y;
      const prevPosY = this.pos.y;
      this._prevPosY = prevPosY;
      this.pos.x += this.vel.x * dt;
      this.pos.y += this.vel.y * dt;
      if (isGroundedPursuit && prevPosY >= chaseFloorY - 0.03 && prevVyFloor <= 0 && this.pos.y < chaseFloorY) {
        this.pos.y = chaseFloorY;
        if (prevVyFloor < -2.4) {
          this.scaleSpring = { x: 1.12, y: 0.88, z: 1.06 };
          this._emitStepPuff();
        }
        this.vel.y = 0;
      }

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

    if (this._trickTimer > 0) {
      this._trickTimer = Math.max(0, this._trickTimer - dt);
      if (this._trickTimer <= 0) {
        this._trick = null;
      }
    }

    // Animate all 5 spawnable interactive scene objects
    if (this._sceneObjects?.bed?.active && this._sceneObjects.bed.group) {
      const bed = this._sceneObjects.bed;
      if (bed.glow) {
        bed.glow.material.opacity = 0.36 + 0.10 * Math.sin(this._t * 2.2);
      }
      if (bed.cushion) {
        const kneading = this._activity === "bed_knead";
        const napping = this._idlePaused && this._idleAnim === "nap" && Math.hypot(bed.x - this.pos.x, bed.y - this.pos.y) < 0.7;
        bed.cushion.scale.y = kneading ? (0.80 + Math.sin(this._t * 7.5) * 0.10) : (napping ? 0.82 : 1.0);
      }
    }
    if (this._sceneObjects?.splash?.active && this._sceneObjects.splash.group) {
      const sp = this._sceneObjects.splash;
      const playingHere = this._activity === "splash_play" || (Math.hypot(sp.x - this.pos.x, (sp.y + 0.18) - this.pos.y) < 0.72 && this._smoothSpeed > 0.2);
      if (sp.glow) sp.glow.material.opacity = playingHere ? 0.56 + 0.14 * Math.sin(this._t * 5.0) : 0.32;
      if (sp.duck) {
        const da = this._t * (playingHere ? 1.8 : 0.55);
        sp.duck.position.set(Math.cos(da) * 0.34, 0.068 + Math.sin(this._t * (playingHere ? 6.0 : 2.5)) * 0.018, Math.sin(da) * 0.22);
        sp.duck.rotation.y = -da + Math.PI * 0.5;
      }
      sp.rings.forEach((rg) => {
        const u = ((this._t * (playingHere ? 1.55 : 0.65) + rg.phase) % 1);
        const sc = 0.6 + u * 2.4;
        rg.mesh.scale.set(sc * 1.2, sc * 0.86, 1);
        rg.mesh.material.opacity = (1 - u) * (playingHere ? 0.78 : 0.32);
      });
      sp.drops.forEach((dr) => {
        if (!playingHere) {
          dr.mesh.material.opacity = 0;
          return;
        }
        const du = ((this._t * 2.8 + dr.phase) % 1);
        const arc = Math.sin(du * Math.PI);
        const rad = 0.18 + du * 0.54;
        dr.mesh.position.set(Math.cos(dr.ang) * rad, 0.04 + arc * 0.36, Math.sin(dr.ang) * rad * 0.78);
        dr.mesh.material.opacity = arc * 0.90;
      });
    }
    if (this._sceneObjects?.lantern?.active && this._sceneObjects.lantern.group) {
      const lt = this._sceneObjects.lantern;
      lt.energy = Math.max(0.18, (lt.energy || 0.2) * Math.exp(-0.45 * dt));
      if (lt.swing) {
        lt.swing.rotation.z = Math.sin(this._t * 3.1) * 0.16 * lt.energy;
        lt.swing.rotation.x = Math.cos(this._t * 2.3) * 0.08 * lt.energy;
      }
      if (lt.core) lt.core.rotation.y = this._t * 1.4;
      if (lt.glow) {
        const p = 0.68 + 0.28 * Math.sin(this._t * 2.8) * lt.energy;
        lt.glow.material.opacity = Math.min(0.95, p);
        lt.glow.scale.setScalar(1.15 + lt.energy * 0.35);
      }
    }
    if (this._sceneObjects?.yarn?.active && this._sceneObjects.yarn.group) {
      const yn = this._sceneObjects.yarn;
      const playRoll = this._activity === "yarn_play" ? Math.sin(yn.phase || 0) * 0.42 : 0;
      yn.group.position.x = yn.x + playRoll;
      if (yn.mesh) {
        yn.mesh.rotation.z = -(yn.rollZ || 0) + (this._activity === "yarn_play" ? Math.sin(this._t * 7.0) * 0.4 : 0);
        yn.mesh.rotation.x = (this._activity === "yarn_play" ? this._t * 2.4 : 0);
        yn.mesh.position.y = 0.24 + (this._activity === "yarn_play" ? Math.abs(Math.sin(this._t * 8.0)) * 0.06 : 0);
      }
      if (yn.strand && yn.knot) {
        const kx = 0.45 - playRoll * 0.85;
        yn.knot.position.x = kx;
        const posAttr = yn.strand.geometry.attributes.position;
        if (posAttr) {
          posAttr.setXYZ(0, 0, 0.08, 0);
          posAttr.setXYZ(1, kx * 0.5, 0.05 + Math.sin(this._t * 4) * 0.015, 0.14);
          posAttr.setXYZ(2, kx, 0.035, 0.08);
          posAttr.needsUpdate = true;
        }
      }
    }
    if (this._sceneObjects?.box?.active && this._sceneObjects.box.group) {
      const bx = this._sceneObjects.box;
      const rustle = (this._activity === "box_peek" || this._activity === "box_sniff") ? Math.sin(this._t * 8.0) * 0.06 : 0;
      if (bx.flapF) bx.flapF.rotation.x = 0.92 + rustle;
      if (bx.flapB) bx.flapB.rotation.x = -0.78 - rustle;
    }
    if (this._sceneObjects?.musicbox?.active && this._sceneObjects.musicbox.group) {
      const mb = this._sceneObjects.musicbox;
      const playing = this._activity === "music_sway" ? 1 : 0;
      mb.energy = playing ? 1.0 : Math.max(0.2, (mb.energy || 0.2) * Math.exp(-0.5 * dt));
      if (mb.key) mb.key.rotation.x = this._t * (playing ? 3.8 : 0.8);
      if (mb.note) {
        mb.note.rotation.y = this._t * (playing ? 3.2 : 1.1);
        mb.note.position.y = 0.44 + Math.sin(this._t * 2.8) * 0.06;
      }
      if (mb.glow) mb.glow.material.opacity = 0.42 + 0.26 * mb.energy + 0.08 * Math.sin(this._t * 3.5);
      (mb.motes || []).forEach((m, idx) => {
        const u = (this._t * (playing ? 0.72 : 0.28) + m.phase) % 1;
        m.sprite.position.set(
          Math.sin(this._t * 2.2 + idx * 1.7) * (0.14 + u * 0.24),
          0.38 + u * 0.72,
          Math.cos(this._t * 1.9 + idx) * 0.14
        );
        m.sprite.material.opacity = Math.sin(u * Math.PI) * (playing ? 0.92 : 0.35);
      });
    }

    this._hopArcTargetOverride = this._activity === "splash_play" ? Math.abs(Math.sin(this._t * 14.0)) * 0.14 : 0;

    const rawSpeed = this.dragging
      ? Math.hypot(this._dragVel.x, this._dragVel.y) * 0.45
      : Math.hypot(this.vel.x, this.vel.y);
    this._smoothSpeed += (rawSpeed - this._smoothSpeed) * (1 - Math.exp(-10 * dt));

    const isPetting = !this.dragging && this._petTimer > 0 && this._activity === "none" && this.mood !== "offline";
    const movingTarget = !this.dragging && !isPetting && (this._smoothSpeed > 0.38 || this._activity === "chase_ball" || this._activity === "zoomies" || this._activity === "firefly_chase" || this._activity === "chase_treat" || this._activity === "goto_bed" || this._activity === "bed_circle" || this._activity === "goto_splash" || this._activity === "splash_play" || this._activity === "goto_lantern" || this._activity === "goto_yarn" || this._activity === "goto_musicbox" || this._activity === "goto_box") && this._activity !== "pounce_crouch" && this._activity !== "firefly_notice" && this._activity !== "snow_pounce" && this._activity !== "box_peek" && this._activity !== "bed_knead" ? 1 : 0;
    const isOfflineSleep = !this.dragging && this._activity === "none" && movingTarget < 0.5 && this.mood === "offline" && !this.busyAnim && this._boopTimer <= 0 && this._flipTimer <= 0;
    const isResting = !this.dragging && !isPetting && this._activity === "none" && movingTarget < 0.5 && this.mood === "idle" && !this.busyAnim && this._idlePaused;
    const isThinkingCalm = !this.dragging && !isPetting && this._activity === "none" && movingTarget < 0.5 && (this.mood === "thinking" || Boolean(this.busyAnim));
    const bRate = 1 - Math.exp(-3.8 * dt);
    this._moveBlend += (movingTarget - this._moveBlend) * (1 - Math.exp(-6.5 * dt));
    const groomTarget = !isPetting && isResting && this._idleAnim === "groom" ? 1 : 0;
    const scratchTarget = !isPetting && isResting && this._idleAnim === "ear_scratch" ? 1 : 0;
    const watchTarget = !isPetting && isResting && this._idleAnim === "butterfly_watch" ? 1 : 0;
    const sitTarget = !isOfflineSleep && (isPetting ? (this._petPose === "sit" ? 1 : 0) : ((isResting && (this._idleAnim === "sit" || this._idleAnim === "groom" || this._idleAnim === "ear_scratch" || this._idleAnim === "butterfly_watch")) || isThinkingCalm || this._activity === "music_sway" || this._activity === "lantern_bat" || this._activity === "box_peek" || this._trick === "beg" ? 1 : 0));
    const stretchTarget = !isPetting && ((isResting && this._idleAnim === "stretch") || this._stretchTimer > 0) ? 1 : 0;
    const curiousTarget = !isPetting && isResting && this._idleAnim === "curious" ? 1 : 0;
    const chaseTarget = !isPetting && isResting && this._idleAnim === "chase_tail" ? 1 : 0;
    const napTarget = (isOfflineSleep || (isPetting ? this._petPose === "lie" : (isResting && this._idleAnim === "nap"))) ? 1 : 0;
    this._sitBlend += (sitTarget - this._sitBlend) * bRate;
    this._stretchBlend += (stretchTarget - this._stretchBlend) * bRate;
    this._curiousBlend += (curiousTarget - this._curiousBlend) * bRate;
    this._chaseBlend += (chaseTarget - this._chaseBlend) * bRate;
    this._groomBlend += (groomTarget - this._groomBlend) * bRate;
    this._scratchBlend += (scratchTarget - this._scratchBlend) * bRate;
    this._watchBlend += (watchTarget - this._watchBlend) * bRate;
    this._napBlend += (napTarget - this._napBlend) * bRate;
    if (this._chaseBlend > 0.02) {
      this._chaseStridePhase += dt * (11.2 + Math.sin(this._t * 2.5) * 1.8);
    }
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

    const happyTarget = (this._petTimer > 0 || this.mood === "happy" || this._boopTimer > 0 || this._celebrateTimer > 0 || this._activity === "music_sway") ? 1 : 0;
    const curiousEyeTarget = (this._idleAnim === "curious" && isResting) || this._idleAnim === "butterfly_watch" || this.busyAnim === "gears" || this.busyAnim === "radar" || this.mood === "thinking" || this._activity === "pounce_crouch" || this._activity === "firefly_notice" ? 1 : 0;
    const surprisedEyeTarget = (this.hovered || this.dragging || this._pickupShockTimer > 0 || this._flipTimer > 0 || this._activity === "pounce_leap" || this._activity === "chase_ball" || this._activity === "firefly_notice") ? 1 : 0;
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
    const chaseHopGain = this._activity === "firefly_chase" ? 1.35 : 1.0;
    const hopAmp = Math.min(0.42, (0.16 + this._smoothSpeed * 0.045) * chaseHopGain) * this._moveBlend;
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

      // Subtle fading stardust motes flaking smoothly off the ribbon (only when actively bounding/playing)
      const isEcoPerf = typeof App !== "undefined" && App.getPerfProfile && App.getPerfProfile() === "eco";
      const trailRate = this._smoothSpeed > 1.2 ? Math.min(isEcoPerf ? 10 : 18, 4 + this._smoothSpeed * 2.5) : 0;
      this._trailAccum += dt * trailRate;
      if (trailRate > 0 && this._trailAccum >= 1) {
        this._trailAccum = 0;
        let wx = this.pos.x - Math.sin(this._facingYaw) * 0.62;
        let wy = this.pos.y + 0.04;
        if (!this._useFallback2D && this._rig?.tailTipMarker) {
          const tmp = this._tmpTrailVec || (this._tmpTrailVec = new THREE.Vector3());
          this._rig.tailTipMarker.getWorldPosition(tmp);
          wx = tmp.x;
          wy = tmp.y;
        }
        const wScale = 0.42 + Math.min(0.18, this._smoothSpeed * 0.03);
        this._spawnTrailWisp(wx, wy, -0.20, wScale, 0.72);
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
        w.sprite.material.opacity = u * u * 0.20;
        const sc = w.baseScale * (0.45 + 0.55 * u);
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

  _animateLegs(dt, pPhase, stretchU = 0.35) {
    if (!this._rig) return;
    const { legFL, legFR, legBL, legBR } = this._rig;
    const legs = [legFL, legFR, legBL, legBR];
    const mb = Math.max(this._moveBlend, this._pounceLeapBlend * 0.65);
    const sb = this._sitBlend;
    const stb = this._stretchBlend;
    const cb = this._curiousBlend;
    const gb = this._smoothstep(this._groomBlend);
    const scb = this._smoothstep(this._scratchBlend);
    const wb = this._smoothstep(this._watchBlend);
    const chb = this._smoothstep(this._chaseBlend);
    const db = this._dragBlend;
    let airTuck = this._boopBlend * 0.6;
    if (this._flipTimer > 0) {
      const fp = 1 - this._flipTimer / (this._flipDuration || 0.92);
      if (fp < 0.15) {
        airTuck = Math.sin((fp / 0.15) * Math.PI) * 0.42;
      } else if (fp <= 0.82) {
        const airU = (fp - 0.15) / 0.67;
        airTuck = Math.sin(airU * Math.PI) * 1.15;
      } else {
        const landU = (fp - 0.82) / 0.18;
        airTuck = Math.sin(landU * Math.PI) * 0.36;
      }
    }

    const dragTargetX = Math.max(-0.55, Math.min(0.55, -this._dragVel.y * 0.04));
    const dragTargetZ = Math.max(-0.48, Math.min(0.48, -this._dragVel.x * 0.045));
    const swRate = 1 - Math.exp(-10 * dt);
    this._legDragSwayX += (dragTargetX - this._legDragSwayX) * swRate;
    this._legDragSwayY += (dragTargetZ - this._legDragSwayY) * swRate;

    const jointRate = 1 - Math.exp(-12.5 * dt);
    const twoPi = Math.PI * 2;
    const gallopMix = this._smoothstep((this._smoothSpeed - 1.8) / 2.4);
    const turnStep = (this._napBlend < 0.25 && mb < 0.35) ? Math.min(1, Math.abs(this._yawVel || 0) * 0.45) : 0;
    const frontTurnStep = (this._napBlend < 0.25 && mb < 0.35) ? Math.min(1, Math.abs(this._frontYawVel || 0) * 0.42) : 0;
    const rearTurnStep = (this._napBlend < 0.25 && mb < 0.35) ? Math.min(1, Math.abs(this._rearYawVel || 0) * 0.52) : 0;
    if (turnStep > 0.05) {
      this._turnStepPhase += dt * (6.2 + Math.abs(this._yawVel || 0) * 3.0);
    }
    if (frontTurnStep > 0.05) {
      this._frontTurnStepPhase += dt * (7.2 + Math.abs(this._frontYawVel || 0) * 3.4);
    }
    if (rearTurnStep > 0.05) {
      this._rearTurnStepPhase += dt * (6.0 + Math.abs(this._rearYawVel || 0) * 3.0);
    }

    for (const leg of legs) {
      const amp = Math.min(1.0, 0.56 + this._smoothSpeed * 0.14);

      // Diagonal trot offsets vs asymmetric 4-beat rotary gallop offsets
      const trotOff = leg === legFL ? 0.0 : (leg === legBR ? 0.03 : (leg === legFR ? 0.50 : 0.53));
      const gallopOff = leg === legFL ? 0.0 : (leg === legFR ? 0.16 : (leg === legBL ? 0.54 : 0.69));
      const uTrot = (((pPhase / twoPi + trotOff) % 1) + 1) % 1;
      const uGallop = (((pPhase / twoPi + gallopOff) % 1) + 1) % 1;

      // Biomechanical 4-phase trot cycle (stance sweep -> pushoff -> swing knee fold -> forward reach)
      let tHip = 0, tKnee = 0, tAnkle = 0;
      if (uTrot < 0.52) {
        const sU = uTrot / 0.52;
        tHip = (-0.42 + sU * 0.84) * amp;
        tKnee = (0.14 + Math.sin(sU * Math.PI) * 0.22) * amp;
        tAnkle = (-0.08 - Math.sin(sU * Math.PI) * 0.14) * amp;
      } else {
        const swU = (uTrot - 0.52) / 0.48;
        const arc = Math.sin(swU * Math.PI);
        tHip = (0.42 - swU * 0.84) * amp;
        tKnee = (0.28 + arc * (leg.isFront ? 0.86 : 0.96)) * amp;
        tAnkle = (-0.18 - arc * 0.32) * amp;
      }

      // Dynamic springy fox bound / canter cycle
      let gHip = 0, gKnee = 0, gAnkle = 0;
      if (uGallop < 0.22) {
        const c = Math.sin((uGallop / 0.22) * Math.PI);
        gHip = (leg.isFront ? -0.52 : -0.82) * c * amp;
        gKnee = (leg.isFront ? 0.88 : 1.12) * c * amp;
        gAnkle = -0.34 * c * amp;
      } else if (uGallop <= 0.82) {
        const airT = (uGallop - 0.22) / 0.60;
        const arc = Math.sin(airT * Math.PI);
        const reach = Math.cos((airT - 0.16) * Math.PI);
        if (leg.isFront) {
          gHip = (-0.72 * arc - 0.24 * reach) * amp;
          gKnee = (0.36 * arc + 0.34 * Math.max(0, -reach)) * amp;
          gAnkle = -0.22 * arc * amp;
        } else {
          gHip = (0.80 * arc - 0.52 * Math.max(0, -reach)) * amp;
          gKnee = (0.38 + 0.48 * Math.max(0, -reach)) * amp;
          gAnkle = -0.26 * arc * amp;
        }
      } else {
        const l = Math.sin(((uGallop - 0.82) / 0.18) * Math.PI);
        gHip = (leg.isFront ? -0.44 : -0.64) * l * amp;
        gKnee = (leg.isFront ? 0.74 : 0.88) * l * amp;
        gAnkle = -0.28 * l * amp;
      }

      let hipX = leg.isFront ? -0.06 : 0.06;
      let kneeX = leg.isFront ? 0.12 : -0.18;
      let ankleX = leg.isFront ? -0.08 : 0.12;
      let hipZ = leg.sideSign * 0.03 + Math.sin(uTrot * twoPi) * 0.045 * mb;
      let hipY = 0;

      const boundHip = tHip * (1 - gallopMix) + gHip * gallopMix;
      const boundKnee = tKnee * (1 - gallopMix) + gKnee * gallopMix;
      const boundAnkle = tAnkle * (1 - gallopMix) + gAnkle * gallopMix;
      hipX += (boundHip - hipX) * mb;
      kneeX += (boundKnee - kneeX) * mb;
      ankleX += (boundAnkle - ankleX) * mb;

      // Front-first staggered pivot stepping when turning (front paws step first, hind paws follow)
      const legTurnStep = leg.isFront ? frontTurnStep : rearTurnStep;
      const legTurnPhase = leg.isFront ? this._frontTurnStepPhase : this._rearTurnStepPhase;
      if (legTurnStep > 0.05 || turnStep > 0.05) {
        const effStep = Math.max(legTurnStep, turnStep * 0.55);
        const effPhase = legTurnStep > 0.05 ? legTurnPhase : this._turnStepPhase;
        const diag = (leg === legFL || leg === legBR) ? 0 : Math.PI;
        const tLift = Math.max(0, Math.sin(effPhase + diag));
        hipX -= tLift * 0.26 * effStep;
        kneeX += tLift * 0.40 * effStep;
        ankleX -= tLift * 0.18 * effStep;
      }

      // Grounded rotary turn-scurry gait during chase_tail: outer legs sweep wider lateral strides, inner legs pivot crisply
      if (chb > 0.005) {
        const isOuter = (leg === legFL || leg === legBL);
        const phaseOff = leg === legFL ? 0.0 : (leg === legBR ? 0.45 : (leg === legFR ? Math.PI : Math.PI + 0.45));
        const stU = (((((this._chaseStridePhase + phaseOff) / twoPi) % 1) + 1) % 1);
        const legAmp = isOuter ? 1.05 : 0.62;
        let cHip, cKnee, cAnkle;
        if (stU < 0.50) {
          const s = stU / 0.50;
          cHip = (-0.40 + s * 0.80) * legAmp;
          cKnee = (0.16 + Math.sin(s * Math.PI) * 0.18) * legAmp;
          cAnkle = -0.10 * legAmp;
        } else {
          const sw = (stU - 0.50) / 0.50;
          const lift = Math.sin(sw * Math.PI);
          cHip = (0.40 - sw * 0.80) * legAmp;
          cKnee = (0.28 + lift * (leg.isFront ? 0.74 : 0.84)) * legAmp;
          cAnkle = (-0.18 - lift * 0.26) * legAmp;
        }
        hipX = hipX * (1 - chb) + cHip * chb;
        kneeX = kneeX * (1 - chb) + cKnee * chb;
        ankleX = ankleX * (1 - chb) + cAnkle * chb;
        hipZ += leg.sideSign * (isOuter ? 0.14 : -0.05) * chb + Math.sin(this._chaseStridePhase + phaseOff) * 0.08 * chb;
      }

      // Iconic seated pose (YXZ order, body pitched -0.58 upright):
      // Front legs reach down vertically to floor (+0.58 counters torso pitch);
      // Hind legs fold tucked neatly forward at hip (-0.88) & sharply back at knee (+2.12)
      if (sb > 0.005) {
        const sHip = leg.isFront ? 0.56 : -0.88;
        const sKnee = leg.isFront ? 0.04 : 2.12;
        const sAnkle = leg.isFront ? -0.02 : -0.66;
        hipX = hipX * (1 - sb) + sHip * sb;
        kneeX = kneeX * (1 - sb) + sKnee * sb;
        ankleX = ankleX * (1 - sb) + sAnkle * sb;
        if (!leg.isFront) hipZ += leg.sideSign * 0.12 * sb;
      }

      // Multi-phase Big Stretch legs: forward play-bow reach -> upright cat/fox counter-arch
      if (stb > 0.005) {
        const bowWeight = stretchU < 0.62 ? 1 : Math.max(0, 1 - (stretchU - 0.62) / 0.14);
        const archWeight = stretchU >= 0.60 && stretchU < 0.88 ? Math.sin(((stretchU - 0.60) / 0.28) * Math.PI) : 0;
        const pHipBow = leg.isFront ? -1.22 : 0.18;
        const pKneeBow = leg.isFront ? 0.08 : 0.14;
        const pAnkleBow = leg.isFront ? 0.90 : -0.04;
        const pHipArch = leg.isFront ? -0.18 : 0.48;
        const pKneeArch = leg.isFront ? 0.08 : -0.10;
        const pAnkleArch = leg.isFront ? 0.06 : 0.08;
        const totalSt = Math.max(0.001, bowWeight + archWeight);
        const sHipTarget = (pHipBow * bowWeight + pHipArch * archWeight) / totalSt;
        const sKneeTarget = (pKneeBow * bowWeight + pKneeArch * archWeight) / totalSt;
        const sAnkleTarget = (pAnkleBow * bowWeight + pAnkleArch * archWeight) / totalSt;
        hipX = hipX * (1 - stb) + sHipTarget * stb;
        kneeX = kneeX * (1 - stb) + sKneeTarget * stb;
        ankleX = ankleX * (1 - stb) + sAnkleTarget * stb;
      }

      // Pounce crouch
      const pc = this._pounceCrouchBlend;
      if (pc > 0.005) {
        const cHip = leg.isFront ? -0.62 : -1.02;
        const cKnee = leg.isFront ? 1.05 : 1.25;
        const cAnkle = leg.isFront ? -0.40 : -0.45;
        hipX = hipX * (1 - pc) + cHip * pc;
        kneeX = kneeX * (1 - pc) + cKnee * pc;
        ankleX = ankleX * (1 - pc) + cAnkle * pc;
      }

      // Pounce mid-air leap
      const pl = this._pounceLeapBlend;
      if (pl > 0.005) {
        const lHip = leg.isFront ? -0.90 : 0.78;
        const lKnee = leg.isFront ? 0.22 : 0.34;
        const lAnkle = leg.isFront ? -0.18 : -0.20;
        hipX = hipX * (1 - pl) + lHip * pl;
        kneeX = kneeX * (1 - pl) + lKnee * pl;
        ankleX = ankleX * (1 - pl) + lAnkle * pl;
      }

      // Cozy sleeping curl: front paws extend horizontally forward beneath chin; hind legs fold flat along outer flank (zero stilts)
      const nb = this._smoothstep(this._napBlend);
      if (nb > 0.005) {
        const nHip = leg.isFront ? -1.32 : -1.42;
        const nKnee = leg.isFront ? 0.12 : 2.68;
        const nAnkle = leg.isFront ? 1.15 : -1.20;
        hipX = hipX * (1 - nb) + nHip * nb;
        kneeX = kneeX * (1 - nb) + nKnee * nb;
        ankleX = ankleX * (1 - nb) + nAnkle * nb;
        hipZ += leg.sideSign * (leg.isFront ? 0.16 : 0.34) * nb;
      }

      // Curious pose (lifts front-right paw delicately)
      if (cb > 0.005 && leg === legFR) {
        hipX = hipX * (1 - cb) - 0.56 * cb;
        kneeX = kneeX * (1 - cb) + 0.85 * cb;
        ankleX = ankleX * (1 - cb) - 0.35 * cb;
      }

      // Trick: Shake Paw greeting (lifts front-right paw proudly forward & waves happily)
      if (this._trick === "shake" && this._trickTimer > 0 && leg === legFR) {
        const shakeEnv = Math.sin(Math.min(1, 1 - this._trickTimer / (this._trickDuration || 1.65)) * Math.PI);
        const wave = Math.sin(this._t * 14.0) * 0.22;
        hipX = hipX * (1 - shakeEnv) + (-1.22 + wave) * shakeEnv;
        kneeX = kneeX * (1 - shakeEnv) + (-0.28 - wave * 0.5) * shakeEnv;
        ankleX = ankleX * (1 - shakeEnv) + 0.18 * shakeEnv;
        hipY = hipY * (1 - shakeEnv) + (-0.14) * shakeEnv;
      }

      // Multi-beat celebration cheer waves (alternating joyful front-paw waves)
      if (this._celebrateTimer > 0 && leg.isFront) {
        const cu = 1 - this._celebrateTimer / (this._celebrateDuration || 1.65);
        if (cu >= 0.48 && cu <= 0.88) {
          const ce = Math.sin(((cu - 0.48) / 0.40) * Math.PI);
          const alt = leg === legFR ? Math.sin(this._t * 16.0) : -Math.sin(this._t * 16.0);
          hipX = hipX * (1 - ce * 0.72) + (-1.05 + alt * 0.28) * (ce * 0.72);
          kneeX = kneeX * (1 - ce * 0.72) + (-0.32 - alt * 0.22) * (ce * 0.72);
        }
      }

      // Playful paw bat for Star Lantern & Yarn Ball, kneading for Bed, beg wave for Sit Pretty
      if ((this._activity === "lantern_bat" || this._activity === "yarn_play") && leg === legFR) {
        const batWave = Math.sin(this._t * 9.5);
        const batAmt = Math.max(0, batWave) * 0.65;
        hipX = hipX * (1 - batAmt) + (-1.18) * batAmt;
        kneeX = kneeX * (1 - batAmt) + (-0.24) * batAmt;
      } else if (this._activity === "bed_knead" && leg.isFront) {
        const knead = Math.max(0, Math.sin(this._t * 7.5 + (leg === legFL ? 0 : Math.PI)));
        hipX = hipX * (1 - knead * 0.55) + (-0.75) * (knead * 0.55);
        kneeX = kneeX * (1 - knead * 0.55) + (0.65) * (knead * 0.55);
      } else if (this._trick === "beg" && this._trickTimer > 0 && leg.isFront) {
        const be = Math.sin(Math.min(1, 1 - this._trickTimer / (this._trickDuration || 2.2)) * Math.PI);
        const wave = Math.sin(this._t * 10.0) * 0.14;
        hipX = hipX * (1 - be) + (-1.12 + wave) * be;
        kneeX = kneeX * (1 - be) + (0.95) * be;
      } else if (this._trick === "roll" && this._trickTimer > 0) {
        const kick = Math.sin(this._t * 18.0 + (leg.isFront ? 0 : Math.PI)) * 0.35;
        hipX += kick;
        kneeX += 0.25;
      }

      // Seated paw-groom wash: paw lifted snug beneath lowered snout so extended tongue meets the paw directly
      if (gb > 0.005 && leg === legFR) {
        const wipe = Math.sin(this._t * 5.6);
        hipX = hipX * (1 - gb) + (-2.06 + wipe * 0.08) * gb;
        kneeX = kneeX * (1 - gb) + (-0.66 - wipe * 0.10) * gb;
        ankleX = ankleX * (1 - gb) + (0.14 + wipe * 0.08) * gb;
        hipY = hipY * (1 - gb) + (-0.32) * gb;
      }

      // Seated hind-paw ear-scratch (back-right leg lifted high behind tilted right ear)
      if (scb > 0.005 && leg === legBR) {
        const scr = Math.sin(this._t * 17.0);
        hipX = hipX * (1 - scb) + (-1.62 + scr * 0.14) * scb;
        kneeX = kneeX * (1 - scb) + (0.58 - scr * 0.22) * scb;
        ankleX = ankleX * (1 - scb) + (-0.18 + scr * 0.14) * scb;
        hipZ += 0.22 * scb;
      }

      // Butterfly/mote watch delicate forepaw bat
      if (wb > 0.005 && leg === legFL) {
        const bat = Math.pow(Math.max(0, Math.sin(this._t * 2.6)), 4);
        hipX = hipX * (1 - wb) + (-0.42 - bat * 0.52) * wb;
        kneeX = kneeX * (1 - wb) + (0.76 - bat * 0.42) * wb;
        ankleX = ankleX * (1 - wb) + (-0.24 - bat * 0.18) * wb;
      }

      // Active thinking prop paw choreography (seated typing taps, juggling bats, page-turning reach)
      if (this.busyAnim && this._sitBlend > 0.35 && this._moveBlend < 0.35 && db < 0.1) {
        const tp = this._smoothstep((this._sitBlend - 0.35) / 0.65);
        if (this.busyAnim === "typing" && leg.isFront) {
          const tap = Math.max(0, Math.sin(this._t * 11.5 + (leg === legFL ? 0 : Math.PI)));
          hipX = hipX * (1 - tp) + (0.14 - tap * 0.36) * tp;
          kneeX = kneeX * (1 - tp) + (0.42 + tap * 0.28) * tp;
          ankleX = ankleX * (1 - tp) + (0.28 - tap * 0.12) * tp;
        } else if (this.busyAnim === "juggle" && leg.isFront) {
          const bat = Math.max(0, Math.sin(this._t * 3.8 + (leg === legFL ? 0 : Math.PI)));
          hipX = hipX * (1 - tp) + (0.18 - bat * 0.56) * tp;
          kneeX = kneeX * (1 - tp) + (0.22 + bat * 0.34) * tp;
          ankleX = ankleX * (1 - tp) + (-0.12 - bat * 0.15) * tp;
        } else if (this.busyAnim === "book" && leg === legFR) {
          const reach = Math.pow(Math.max(0, Math.sin(this._t * 1.15 * Math.PI)), 3);
          hipX = hipX * (1 - tp) + (0.18 - reach * 0.58) * tp;
          kneeX = kneeX * (1 - tp) + (0.26 + reach * 0.32) * tp;
          hipZ -= 0.12 * reach * tp;
        } else if (this.busyAnim === "gears" && leg === legFR) {
          hipX = hipX * (1 - tp) + (-0.42 + Math.sin(this._t * 1.8) * 0.08) * tp;
          kneeX = kneeX * (1 - tp) + 0.92 * tp;
          ankleX = ankleX * (1 - tp) - 0.22 * tp;
          hipZ -= 0.10 * tp;
        } else if (this.busyAnim === "coffee" && leg === legFR) {
          hipX = hipX * (1 - tp) + (0.10 + Math.sin(this._t * 1.6) * 0.06) * tp;
          kneeX = kneeX * (1 - tp) + 0.44 * tp;
          hipZ -= 0.10 * tp;
        }
      }

      // Snow-pounce dive leg pose (high dive reach -> paws buried forward wiggle)
      if (this._activity === "snow_pounce" && this._snowPounceTimer > 0) {
        const spU = 1 - this._snowPounceTimer / (this._snowPounceDuration || 2.05);
        if (spU >= 0.25 && spU < 0.62) {
          const diveArm = Math.sin(((spU - 0.25) / 0.37) * Math.PI);
          const dHip = leg.isFront ? -1.05 : 0.72;
          const dKnee = leg.isFront ? 0.16 : 0.28;
          hipX = hipX * (1 - diveArm) + dHip * diveArm;
          kneeX = kneeX * (1 - diveArm) + dKnee * diveArm;
        }
      }

      // Grab-drag playful air-paddling dangle & inertia sway
      if (db > 0.005) {
        const kickFreq = 10.5 + this._pickupShockTimer * 6.0;
        const legPhase = leg.sideSign * 1.4 + (leg.isFront ? 0 : Math.PI * 0.85);
        const airKick = Math.sin(this._t * kickFreq + legPhase) * (0.20 + this._pickupShockTimer * 0.25);
        const dHip = 0.08 + this._legDragSwayX + airKick;
        const dKnee = (leg.isFront ? -0.22 : 0.26) + Math.cos(this._t * kickFreq + legPhase) * 0.24;
        const dAnkle = 0.14 + Math.sin(this._t * kickFreq + legPhase) * 0.14;
        hipX = hipX * (1 - db) + dHip * db;
        kneeX = kneeX * (1 - db) + dKnee * db;
        ankleX = ankleX * (1 - db) + dAnkle * db;
        hipZ += (this._legDragSwayY + leg.sideSign * 0.09) * db;
      }

      // Paws remain firmly planted during stationary petting (no leg bobbing)

      // Flip / Boop spring tuck
      if (airTuck > 0.005) {
        hipX += (leg.isFront ? 0.52 : -0.45) * airTuck;
        kneeX += (leg.isFront ? -0.82 : 0.85) * airTuck;
      }

      leg.curHipX += (hipX - leg.curHipX) * jointRate;
      leg.curHipY = (leg.curHipY || 0) + (hipY - (leg.curHipY || 0)) * jointRate;
      leg.curHipZ += (hipZ - leg.curHipZ) * jointRate;
      leg.curKneeX += (kneeX - leg.curKneeX) * jointRate;
      leg.curAnkleX += (ankleX - leg.curAnkleX) * jointRate;

      leg.hipPivot.rotation.set(leg.curHipX, leg.curHipY, leg.curHipZ);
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

    const sitS = this._smoothstep(this._sitBlend);
    const stretchS = this._smoothstep(this._stretchBlend);
    const curiousS = this._smoothstep(this._curiousBlend);
    const chaseS = this._smoothstep(this._chaseBlend);
    const groomS = this._smoothstep(this._groomBlend);
    const scratchS = this._smoothstep(this._scratchBlend);
    const watchS = this._smoothstep(this._watchBlend);
    const napS = this._smoothstep(this._napBlend);
    const pounceCrouchS = this._smoothstep(this._pounceCrouchBlend);
    const dragS = this._smoothstep(this._dragBlend);
    const petS = this._smoothstep(this._petBlend);
    const huntAlert = (this._activity === "firefly_chase" || this._activity === "firefly_notice" || this._activity === "pounce_crouch") ? 1 : 0;

    // Articulated Snow Pounce arc (listen -> high dive leap -> face-first wiggle)
    let snowPounceY = 0;
    let snowPouncePitch = 0;
    if (this._activity === "snow_pounce" && this._snowPounceTimer > 0) {
      const spU = 1 - this._snowPounceTimer / (this._snowPounceDuration || 2.05);
      if (spU < 0.25) {
        const c = Math.sin((spU / 0.25) * Math.PI);
        snowPounceY = -0.08 * c;
        snowPouncePitch = 0.20 * c;
      } else if (spU < 0.62) {
        const air = (spU - 0.25) / 0.37;
        snowPounceY = Math.sin(air * Math.PI) * 0.92;
        snowPouncePitch = (air < 0.5 ? -0.45 : 0.72 * ((air - 0.5) * 2));
      } else {
        const w = Math.sin(((spU - 0.62) / 0.38) * Math.PI);
        snowPounceY = -0.14 * w;
        snowPouncePitch = 0.42 * w;
      }
    }

    const stretchU = this._stretchTimer > 0
      ? Math.max(0, Math.min(1, 1 - this._stretchTimer / (this._stretchDuration || 3.2)))
      : 0.40;
    const stretchBowEnv = stretchS * (stretchU < 0.20
      ? this._smoothstep(stretchU / 0.20)
      : (stretchU < 0.62 ? 1.0 : Math.max(0, 1 - (stretchU - 0.62) / 0.16)));
    const stretchArchEnv = stretchS * (stretchU >= 0.58 && stretchU < 0.88
      ? Math.sin(((stretchU - 0.58) / 0.30) * Math.PI)
      : 0);
    const stretchShakeEnv = stretchS * (stretchU >= 0.84
      ? Math.sin(((stretchU - 0.84) / 0.16) * Math.PI)
      : 0);

    const pranceBounce = this._hopArc;
    const sleepBreath = Math.sin(t * 1.35) * 0.022 * napS;
    const breathBob = Math.sin(t * 2.1) * 0.036 * (1 - this._moveBlend * 0.45) * (1 - napS) + sleepBreath;
    const chaseAng = t * 4.4;
    const chaseR = 0.26 * chaseS;
    const chaseOffsetX = Math.cos(chaseAng) * chaseR;
    // Stay grounded with tiny footstep cadence instead of vertical jumping during tail chase
    const chaseOffsetY = Math.sin(chaseAng) * chaseR * 0.16 + Math.abs(Math.sin(this._chaseStridePhase)) * 0.022 * chaseS;
    const bodyYTarget =
      sitS * -0.02 +
      stretchBowEnv * -0.15 +
      stretchArchEnv * 0.04 +
      pounceCrouchS * -0.12 +
      napS * -0.28 +
      dragS * 0.05 +
      snowPounceY;
    const bodyPitchTarget =
      sitS * -0.58 +
      stretchBowEnv * 0.32 -
      stretchArchEnv * 0.14 +
      pounceCrouchS * 0.18 +
      napS * 0.05 +
      dragS * -0.18 +
      snowPouncePitch;

    const blendRate = expLerp(7.2);
    this._smoothBodyY += (bodyYTarget - this._smoothBodyY) * blendRate;
    this._smoothBodyPitch += (bodyPitchTarget - this._smoothBodyPitch) * blendRate;
    const targetCamSide = this._facingDir >= 0 ? -1 : 1;
    this._smoothCamSide += (targetCamSide - this._smoothCamSide) * expLerp(5.5);

    // Acrobatic double-click flip trajectory (anticipation crouch -> parabolic backflip arc -> soft cushioned landing)
    let flipY = 0;
    let flipScaleX = 1;
    let flipScaleY = 1;
    let flipExtraPitch = 0;
    let flipExtraYaw = 0;
    let flipExtraRoll = 0;
    if (this._flipTimer > 0) {
      const fp = 1 - this._flipTimer / (this._flipDuration || 0.92);
      if (fp < 0.15) {
        const c = Math.sin((fp / 0.15) * Math.PI);
        flipY = -0.14 * c;
        flipScaleX = 1 + 0.18 * c;
        flipScaleY = 1 - 0.18 * c;
        flipExtraPitch = 0.24 * c;
      } else if (fp <= 0.82) {
        const airU = (fp - 0.15) / 0.67;
        const arc = Math.sin(airU * Math.PI);
        const eased = airU < 0.5
          ? 4 * airU * airU * airU
          : 1 - Math.pow(-2 * airU + 2, 3) / 2;
        flipY = arc * 1.18;
        flipScaleX = 1 - 0.08 * arc;
        flipScaleY = 1 + 0.10 * arc;
        flipExtraPitch = -eased * Math.PI * 2;
        flipExtraYaw = Math.sin(airU * Math.PI) * 0.42 * this._flipDir;
        flipExtraRoll = Math.sin(airU * Math.PI) * 0.28 * this._flipDir;
        if (airU >= 0.48 && !this._flipApexBurstDone) {
          this._flipApexBurstDone = true;
          this._emitSparks(14, true);
          this._spawnTrailWisp(this.pos.x, this.pos.y + flipY, -0.05, 1.25, 1.1);
        }
      } else {
        const landU = (fp - 0.82) / 0.18;
        const cushion = Math.sin(landU * Math.PI);
        flipY = -0.11 * cushion;
        flipScaleX = 1 + 0.15 * cushion;
        flipScaleY = 1 - 0.15 * cushion;
        flipExtraPitch = 0.14 * cushion;
      }
    }

    const targetScale = this._isMobileStationary() ? 1.48 : 1.28;
    this._curBaseScale += (targetScale - (this._curBaseScale || targetScale)) * expLerp(8);
    let spinYaw = 0;
    let spinBounceY = 0;
    if (this._trick === "spin" && this._trickTimer > 0) {
      const su = 1 - this._trickTimer / (this._trickDuration || 1.05);
      const easedSpin = su < 0.5 ? 2 * su * su : 1 - Math.pow(-2 * su + 2, 2) / 2;
      spinYaw = easedSpin * Math.PI * 2;
      spinBounceY = Math.sin(su * Math.PI) * 0.24;
    }

    // Multi-beat Celebration: crouch anticipation -> high joyful hop + 360 twirl -> double landing bounce -> settle
    let celY = 0;
    let celYaw = 0;
    let celScaleX = 1;
    let celScaleY = 1;
    if (this._celebrateTimer > 0) {
      const cu = Math.max(0, Math.min(1, 1 - this._celebrateTimer / (this._celebrateDuration || 1.65)));
      if (cu < 0.15) {
        const c = Math.sin((cu / 0.15) * Math.PI);
        celY = -0.10 * c;
        celScaleX = 1 + 0.12 * c;
        celScaleY = 1 - 0.12 * c;
      } else if (cu <= 0.52) {
        const au = (cu - 0.15) / 0.37;
        const easedC = au < 0.5 ? 4 * au * au * au : 1 - Math.pow(-2 * au + 2, 3) / 2;
        celY = Math.sin(au * Math.PI) * 0.64;
        celYaw = easedC * Math.PI * 2;
        celScaleX = 1 - 0.06 * Math.sin(au * Math.PI);
        celScaleY = 1 + 0.09 * Math.sin(au * Math.PI);
        if (au > 0.45 && this._celebrateBeat < 1) {
          this._celebrateBeat = 1;
          this._emitSparks(12, true);
        }
      } else if (cu <= 0.84) {
        const bu = (cu - 0.52) / 0.32;
        const hop = Math.abs(Math.sin(bu * Math.PI * 2));
        celY = hop * 0.20 * (1 - bu * 0.4);
        celScaleX = 1 + (1 - hop) * 0.07;
        celScaleY = 1 - (1 - hop) * 0.07;
      }
    }

    const baseScale = this._curBaseScale;
    r.root.position.set(
      this.pos.x + chaseOffsetX,
      this.pos.y + pranceBounce + breathBob + this._smoothBodyY + chaseOffsetY + flipY + spinBounceY + celY + (this._hopArcTargetOverride || 0),
      0
    );
    r.root.scale.set(
      this.scaleSpring.x * this._hopScaleX * flipScaleX * celScaleX * baseScale,
      this.scaleSpring.y * this._hopScaleY * flipScaleY * celScaleY * baseScale,
      this.scaleSpring.z * this._hopScaleX * flipScaleX * celScaleX * baseScale
    );

    // Yaw direction hysteresis prevents 180-deg snapping during vertical glide or target settle
    if (!this.dragging) {
      if (this.vel.x > 0.45) this._facingDir = 1;
      else if (this.vel.x < -0.45) this._facingDir = -1;
      else if (Math.abs(this.target.x - this.pos.x) > 0.70) {
        this._facingDir = this.target.x >= this.pos.x ? 1 : -1;
      }
    }

    const moveWeight = this._smoothstep(Math.min(1, this._moveBlend * 1.15));
    let desiredYaw = this._facingDir * (0.86 + 0.10 * moveWeight);
    if ((this.busyAnim || this.mood === "thinking" || this._typingAttentionTimer > 0) && moveWeight < 0.25 && this._smoothSpeed < 0.42) {
      const atten = 1 - Math.min(1, moveWeight * 4);
      desiredYaw = desiredYaw * (1 - atten) + (-0.50) * atten;
    }
    if (chaseS > 0.01) {
      let cTarget = (chaseAng + Math.PI * 0.5);
      while (cTarget - desiredYaw > Math.PI) cTarget -= Math.PI * 2;
      while (cTarget - desiredYaw < -Math.PI) cTarget += Math.PI * 2;
      desiredYaw = desiredYaw * (1 - chaseS) + cTarget * chaseS;
    }

    const wrapAng = (a) => {
      while (a > Math.PI) a -= Math.PI * 2;
      while (a < -Math.PI) a += Math.PI * 2;
      return a;
    };
    const dFront = wrapAng(desiredYaw - this._frontYaw);
    const frontStep = dFront * expLerp(8.6 + chaseS * 5.0);
    const maxFrontStep = (6.8 + chaseS * 4.5) * dt;
    this._prevFrontYaw = this._frontYaw;
    this._frontYaw = wrapAng(this._frontYaw + Math.sign(frontStep) * Math.min(Math.abs(frontStep), maxFrontStep));

    // Hindquarters trail smoothly behind shoulders so the body bends into turns like a real fox
    const dRear = wrapAng(this._frontYaw - this._rearYaw);
    const rearStep = dRear * expLerp(3.6 + chaseS * 4.5);
    const maxRearStep = (3.8 + chaseS * 4.2) * dt;
    this._prevRearYaw = this._rearYaw;
    this._rearYaw = wrapAng(this._rearYaw + Math.sign(rearStep) * Math.min(Math.abs(rearStep), maxRearStep));

    const rawLead = wrapAng(this._frontYaw - this._rearYaw);
    this._turnLead += (Math.max(-1.35, Math.min(1.35, rawLead)) - this._turnLead) * expLerp(14);
    this._prevFacingYaw = this._facingYaw;
    this._facingYaw = wrapAng(this._rearYaw + this._turnLead * 0.46);

    const safeYawDt = Math.max(0.004, dt);
    const instFrontVel = wrapAng(this._frontYaw - this._prevFrontYaw) / safeYawDt;
    const instRearVel = wrapAng(this._rearYaw - this._prevRearYaw) / safeYawDt;
    const instYawVel = wrapAng(this._facingYaw - this._prevFacingYaw) / safeYawDt;
    this._frontYawVel += (instFrontVel - this._frontYawVel) * expLerp(11);
    this._rearYawVel += (instRearVel - this._rearYawVel) * expLerp(10);
    this._yawVel += (instYawVel - this._yawVel) * expLerp(10);

    const yawWindTarget = Math.max(-1.35, Math.min(1.35, this._turnLead * 1.45));
    this._turnWind += (yawWindTarget - this._turnWind) * expLerp(11);
    const tailLagTarget = Math.max(-0.95, Math.min(0.95, -this._rearYawVel * 0.34 - this._turnLead * 0.42));
    this._tailLagYaw += (tailLagTarget - this._tailLagYaw) * expLerp(6.5);

    const turnBank = Math.max(-0.16, Math.min(0.16, -this._yawVel * 0.045)) * (1 - napS);
    const dragPitchTilt = Math.max(-0.24, Math.min(0.24, -this._dragVel.y * 0.025)) * dragS;
    const pitchTarget = Math.max(-0.22, Math.min(0.22, -this.vel.y * 0.042)) + this._smoothBodyPitch + this._hopPitch + dragPitchTilt;
    const sleepRoll = this._smoothCamSide * -0.16 * napS;
    const splashShakeWave = this._activity === "splash_shake" ? Math.sin(t * 36.0) : 0;
    const musicSwayWave = this._activity === "music_sway" ? Math.sin(t * 3.8) : 0;
    let trickRollExtra = 0;
    let trickPitchExtra = 0;
    if (this._trick === "roll" && this._trickTimer > 0) {
      const ru = 1 - this._trickTimer / (this._trickDuration || 1.45);
      const easedR = ru < 0.5 ? 2 * ru * ru : 1 - Math.pow(-2 * ru + 2, 2) / 2;
      trickRollExtra = easedR * Math.PI * 2;
    } else if (this._trick === "playdead" && this._trickTimer > 0) {
      const pu = 1 - this._trickTimer / (this._trickDuration || 2.8);
      const env = pu < 0.16 ? pu / 0.16 : (pu > 0.86 ? (1 - pu) / 0.14 : 1.0);
      trickRollExtra = env * 1.48;
      trickPitchExtra = env * 0.08;
    } else if (this._trick === "beg" && this._trickTimer > 0) {
      const bu = 1 - this._trickTimer / (this._trickDuration || 2.2);
      const env = Math.sin(bu * Math.PI);
      trickPitchExtra = -env * 0.24;
    }
    // Root body stays stationary during petting (all reaction lives in spine, head, ears, eyes & tail)
    const rollTarget = this.dragging
      ? Math.max(-0.42, Math.min(0.42, -this._dragVel.x * 0.036 + Math.sin(t * 7.5) * 0.08))
      : Math.max(-0.15, Math.min(0.15, -this.vel.x * 0.028)) + turnBank + pounceCrouchS * Math.sin(t * 20) * 0.09 + chaseS * 0.22 + sleepRoll + stretchShakeEnv * Math.sin(t * 32) * 0.10 + splashShakeWave * 0.24 + musicSwayWave * 0.09;

    const orientLerp = expLerp(8.5);
    this._currentPitch += (pitchTarget - this._currentPitch) * orientLerp;
    this._currentRoll += (rollTarget - this._currentRoll) * orientLerp;

    let extraYaw = flipExtraYaw;
    if (this._boopTimer > 0) {
      const p = 1 - this._boopTimer / 0.78;
      extraYaw = Math.sin(p * Math.PI * 3) * 0.30;
    }

    r.body.rotation.set(this._currentPitch + flipExtraPitch + trickPitchExtra, this._facingYaw + extraYaw + spinYaw + celYaw, this._currentRoll + flipExtraRoll + trickRollExtra);

    // Yawn progression envelope (gentle open -> wide peak yawn -> cosy close)
    let yawnEnv = 0;
    if (this._yawnTimer > 0) {
      const yp = 1 - this._yawnTimer / (this._yawnDuration || 2.15);
      yawnEnv = Math.sin(Math.pow(Math.max(0, Math.min(1, yp)), 0.82) * Math.PI);
    }

    // Dynamic ground contact shadow reacting to height, yaw & curl pose
    if (r.groundShadow) {
      const airHeight = Math.max(0, pranceBounce + flipY + (this.dragging ? 0.42 : 0));
      const baseAlpha = this._isLightTheme() ? 0.30 : 0.48;
      const airFade = Math.exp(-airHeight * 1.15);
      r.groundShadow.material.opacity = baseAlpha * airFade;
      r.groundShadow.position.set(-0.08 - airHeight * 0.10, -0.50 - airHeight * 0.85, -0.18);
      const sw = (1.55 + napS * 0.32 - sitS * 0.14) * (1 + airHeight * 0.22);
      const sh = (0.56 + napS * 0.20) * (1 + airHeight * 0.16);
      r.groundShadow.scale.set(sw, sh, 1);
    }

    const huntGaitFlex = this._activity === "firefly_chase" ? 1.25 : 1.0;
    const gallopMixLocal = this._smoothstep((this._smoothSpeed - 1.8) / 2.4);

    // Fluid spine deformation, supple C-curl in tail-chase & sleep, and shoulder/hip pivot alignment
    if (r.torsoGroup) {
      const breathFreq = petS > 0.1 ? 3.8 : (napS > 0.4 ? 1.35 : 2.1);
      const breathSwell = Math.sin(t * breathFreq) * (0.016 + petS * 0.014) + yawnEnv * 0.038;

      const spineBendTarget =
        (chaseS * (1.26 + Math.sin(t * 7.5) * 0.14)) +
        (napS * this._smoothCamSide * 0.96) +
        (this._petLeanX * 0.34 * petS) +
        (this._turnLead * 1.18 * (1 - napS));
      const spineArchTarget =
        (Math.sin(this._prancePhase - 0.45) * (0.14 + 0.24 * gallopMixLocal) * this._moveBlend * huntGaitFlex) -
        (stretchBowEnv * 0.46) +
        (stretchArchEnv * 0.46) +
        (petS * (0.14 + this._petLeanY * 0.12 + Math.sin(t * 3.6) * 0.06)) +
        (pounceCrouchS * 0.26) +
        (napS * 0.24) -
        (yawnEnv * 0.18);
      const spineTwistTarget =
        (Math.sin(this._prancePhase) * 0.07 * this._moveBlend) +
        (petS * (Math.sin(t * 4.0) * 0.09 + this._petLeanX * 0.14)) +
        (stretchShakeEnv * Math.sin(t * 34) * 0.18) +
        (this._activity === "splash_shake" ? Math.sin(t * 36) * 0.28 : 0) +
        (this._activity === "music_sway" ? Math.sin(t * 3.8) * 0.10 : 0) +
        (this._turnWind * 0.12 * (1 - napS));

      const spineRate = expLerp(9.0);
      this._spineBendY += (spineBendTarget - this._spineBendY) * spineRate;
      this._spineArchX += (spineArchTarget - this._spineArchX) * spineRate;
      this._spineTwistZ += (spineTwistTarget - this._spineTwistZ) * spineRate;

      this._updateTorsoGeometry(this._spineBendY, this._spineArchX, this._spineTwistZ, breathSwell);

      if (r.frontRigPivot) {
        const fFr = this._evalSpineFrame(0.26, this._spineBendY, this._spineArchX);
        r.frontRigPivot.position.set(fFr.x, fFr.y, fFr.z);
        r.frontRigPivot.rotation.set(fFr.pitch, fFr.yaw, this._spineTwistZ * 0.45);
      }
      if (r.rearRigPivot) {
        const rFr = this._evalSpineFrame(-0.28, this._spineBendY, this._spineArchX);
        r.rearRigPivot.position.set(rFr.x, rFr.y, rFr.z);
        r.rearRigPivot.rotation.set(rFr.pitch, rFr.yaw, -this._spineTwistZ * 0.45);
      }

      // Subtle global body sway remains light while spine mesh + pivots carry true skeletal curvature
      const globalArch = Math.sin(this._prancePhase) * 0.04 * this._moveBlend;
      const globalTwist = this._turnWind * 0.06 * (1 - napS);
      const globalSway = Math.sin(this._prancePhase) * 0.03 * this._moveBlend;
      r.torsoGroup.rotation.set(globalArch, globalTwist, globalSway);
    }

    if (r.collarGroup) {
      // Locked flush at frontRigPivot origin so flat neck band matches torso contours cleanly at every angle
      r.collarGroup.position.set(0, 0, 0);
      r.collarGroup.rotation.set(0, 0, 0);
    }

    if (r.collarBellPivot) {
      const safeDt = Math.max(0.004, dt);
      const ax = (this.vel.x - (this._prevVelX || 0)) / safeDt;
      const ay = (this.vel.y - (this._prevVelY || 0)) / safeDt;
      this._prevVelX = this.vel.x;
      this._prevVelY = this.vel.y;

      // Lively underdamped pendulum star charm reacting clearly to steps, velocity, turns, and shakes
      const gravityHangX = -this._currentPitch * 0.92;
      const eqX = Math.max(
        -0.95,
        Math.min(
          1.05,
          gravityHangX +
            0.08 +
            this._hopArc * 1.65 -
            ay * 0.055 +
            this._smoothSpeed * 0.085 +
            Math.cos(this._prancePhase) * 0.22 * this._moveBlend
        )
      );
      const eqZ = Math.max(
        -0.95,
        Math.min(
          0.95,
          -ax * 0.085 -
            this._yawVel * 0.38 -
            (this._frontYawVel || 0) * 0.32 +
            Math.sin(this._prancePhase) * 0.26 * this._moveBlend +
            stretchShakeEnv * Math.sin(t * 34) * 0.55 +
            petS * Math.sin(t * 5.2) * 0.12
        )
      );
      const k = 34;
      const d = 3.1;
      this._collarBellVelX += ((eqX - this._collarBellSwayX) * k - this._collarBellVelX * d) * safeDt;
      this._collarBellVelZ += ((eqZ - this._collarBellSwayZ) * k - this._collarBellVelZ * d) * safeDt;
      this._collarBellSwayX = Math.max(-0.95, Math.min(1.05, this._collarBellSwayX + this._collarBellVelX * safeDt));
      this._collarBellSwayZ = Math.max(-0.95, Math.min(0.95, this._collarBellSwayZ + this._collarBellVelZ * safeDt));
      r.collarBellPivot.rotation.set(this._collarBellSwayX, 0, this._collarBellSwayZ);
      if (r.collarBell) {
        const starPulse = 1 + Math.sin(t * 3.4) * (0.04 + petS * 0.08);
        r.collarBell.scale.set(0.88 * starPulse, 1.28 * starPulse, 0.50 * starPulse);
        r.collarBell.rotation.y = Math.max(-0.55, Math.min(0.55, this._collarBellVelZ * 0.35));
      }
    }

    r.auraSprite.scale.setScalar(3.15 + petS * 0.38 + Math.sin(t * 2.0) * 0.20);
    r.lowerMist.scale.set(1.15 + Math.sin(t * 2.4) * 0.08, 0.52 + Math.cos(t * 2.2) * 0.05, 1);

    r.motes.forEach((m, idx) => {
      if (watchS > 0.25 && idx === 0) {
        // Bring one glowing mote playfully right in front of Cazz's muzzle for butterfly_watch
        const watchX = Math.sin(t * 2.4) * 0.42;
        const watchY = 0.58 + Math.sin(t * 3.8) * 0.14;
        m.sprite.position.set(watchX, watchY, 0.72);
        const sz = (m.baseSize || 0.16) * (1.25 + 0.35 * Math.sin(t * 4.2));
        m.sprite.scale.set(sz, sz, 1);
        m.sprite.material.opacity = 0.92;
        return;
      }
      const ang = t * 0.95 + m.phase;
      m.sprite.position.set(
        Math.cos(ang) * m.radius,
        m.yOff + Math.sin(t * 1.8 + idx) * 0.16,
        Math.sin(ang) * 0.45 - 0.12
      );
      const twinkle = 0.68 + 0.32 * Math.sin(t * 3.1 + idx * 1.7);
      const sz = (m.baseSize || 0.16) * (0.82 + 0.36 * twinkle);
      m.sprite.scale.set(sz, sz, 1);
      m.sprite.material.opacity = 0.45 + 0.45 * twinkle;
    });

    // Subtle crystal nose-sniff twitch during coffee, butterfly_watch, treats, or notice
    if (r.noseMesh) {
      const sniffAmp = (this.busyAnim === "coffee" || watchS > 0.2 || this._starTreat.active || this._activity === "firefly_notice") ? 1 : 0.15;
      const sn = Math.sin(t * 14.0) * 0.004 * sniffAmp;
      r.noseMesh.position.y = -0.056 + Math.abs(sn);
      r.noseMesh.scale.set(1.02 + sn * 8, 0.72 - sn * 6, 1.02);
    }

    // Smooth damped tail root & curled sleeping posture
    if (r.tailBase) {
      const targetTailX = -this._smoothBodyPitch * sitS - 0.14 * napS;
      this._smoothTailBaseX += (targetTailX - this._smoothTailBaseX) * orientLerp;
      r.tailBase.rotation.x = this._smoothTailBaseX;
    }

    // Head tracking & continuous idle expression blends (rests cleanly forward onto paws during nap)
    let headPitch = Math.sin(t * 1.8) * 0.024 * (1 - napS) + sitS * 0.54 + napS * 0.42 - pounceCrouchS * 0.22;
    let headYaw = this._smoothCamSide * 0.48 * napS;
    let headRoll = this._smoothCamSide * 0.18 * napS;
    let gazeTargetX = 0;
    let gazeTargetY = 0;
    const trackTarget = this._toyBall.active ? this._toyBall : (this._firefly.active ? this._firefly : null);
    if (trackTarget && !this.dragging && napS < 0.4) {
      const tdx = trackTarget.x - this.pos.x;
      const tdy = trackTarget.y - this.pos.y;
      headYaw += Math.max(-0.36, Math.min(0.36, tdx * 0.10)) * (1 - napS);
      headPitch += Math.max(-0.34, Math.min(0.24, -tdy * (this._firefly.active ? 0.18 : 0.09))) * (1 - napS);
      gazeTargetX = Math.max(-0.48, Math.min(0.48, tdx * 0.22)) * this._facingDir;
      gazeTargetY = Math.max(-0.42, Math.min(0.42, tdy * 0.22));
    } else if (this._ptrWorld.active && !this.dragging && napS < 0.4) {
      const pdx = this._ptrWorld.x - this.pos.x;
      const pdy = this._ptrWorld.y - this.pos.y;
      headYaw += Math.max(-0.30, Math.min(0.30, pdx * 0.065)) * (1 - napS);
      headPitch += Math.max(-0.20, Math.min(0.20, -pdy * 0.055)) * (1 - napS);
      gazeTargetX = Math.max(-0.45, Math.min(0.45, pdx * 0.14)) * this._facingDir;
      gazeTargetY = Math.max(-0.40, Math.min(0.40, pdy * 0.14));
    }
    if (this._activity === "lantern_bat" && this._sceneObjects?.lantern?.active) {
      const lt = this._sceneObjects.lantern;
      const swingX = Math.sin(t * 3.1) * 0.16 * (lt.energy || 0.3);
      gazeTargetX = Math.max(-0.45, Math.min(0.45, swingX * 2.2));
      gazeTargetY = 0.24;
      headYaw += swingX * 1.4;
      headPitch -= 0.18;
    } else if (this._activity === "bed_circle" || this._activity === "box_sniff") {
      headPitch += 0.36;
      gazeTargetY = -0.28;
    }
    if (this.busyAnim === "book") {
      gazeTargetX = Math.sin(t * 3.8) * 0.38;
      gazeTargetY = -0.25;
      headPitch += 0.16 + Math.sin(t * 3.8) * 0.04;
      headYaw += Math.sin(t * 3.8) * 0.14;
    } else if (this.busyAnim === "juggle") {
      const orbFollow = Math.sin(t * 3.2);
      gazeTargetX = orbFollow * 0.42;
      gazeTargetY = 0.28 + Math.abs(Math.cos(t * 3.2)) * 0.12;
      headPitch -= 0.18 + Math.sin(t * 6.4) * 0.06;
      headYaw += orbFollow * 0.24;
    } else if (this.busyAnim === "coffee") {
      const dip = Math.sin(t * 1.7) * 0.08;
      headPitch += 0.22 + dip;
      headYaw += 0.22;
      headRoll += 0.08;
      gazeTargetY = -0.22;
    } else if (this.busyAnim === "radar") {
      const scanAngle = Math.sin(t * 2.1);
      gazeTargetX = scanAngle * 0.46;
      headYaw += scanAngle * 0.28;
      headPitch -= 0.08;
    } else if (this.busyAnim === "typing") {
      headPitch += 0.24 + Math.sin(t * 11.5) * 0.04;
      headYaw += Math.sin(t * 4.5) * 0.10;
      gazeTargetX = Math.sin(t * 4.5) * 0.26;
      gazeTargetY = -0.28;
    } else if (this.busyAnim === "gears") {
      headRoll += 0.22 + Math.sin(t * 1.6) * 0.06;
      headPitch -= 0.14;
      gazeTargetY = 0.24;
    }

    headRoll += Math.sin(t * 1.4) * 0.28 * curiousS + stretchShakeEnv * Math.sin(t * 30) * 0.26 + (this._activity === "splash_shake" ? Math.sin(t * 36) * 0.34 : 0) + (this._activity === "music_sway" ? Math.sin(t * 3.8) * 0.18 : 0) - 0.34 * scratchS + 0.12 * groomS;
    headYaw += (Math.sin(t * 1.0) * 0.14) * curiousS + 0.86 * chaseS + Math.max(-0.56, Math.min(0.56, this._turnLead * 0.55)) * (1 - napS) + 0.18 * groomS - 0.24 * scratchS;
    if (watchS > 0.05) {
      const lookX = Math.sin(t * 2.4) * 0.36 * watchS;
      gazeTargetX += lookX;
      headYaw += lookX * 0.65;
      headRoll += Math.sin(t * 2.4) * 0.14 * watchS;
    }
    headYaw += this._petLeanX * 0.42 * petS;
    headRoll += (Math.sin(t * 4.2) * 0.20 + this._petLeanX * 0.28) * petS + 0.22 * chaseS;
    headPitch += (0.16 + this._petLeanY * 0.16) * petS + 0.18 * chaseS + 0.12 * dragS - yawnEnv * 0.22 - stretchBowEnv * 0.22 + (0.65 + Math.sin(t * 5.6) * 0.08) * groomS + 0.16 * scratchS;

    // Rest head cleanly forward above tucked front paws during nap, and lower snout toward lifted paw during groom
    const headRate = expLerp(7.4);
    r.head.position.set(this._smoothCamSide * 0.04 * napS, 0.48 - 0.15 * napS - 0.085 * groomS, 0.24 + 0.09 * napS + 0.025 * groomS);
    r.head.rotation.x += (headPitch - r.head.rotation.x) * headRate;
    r.head.rotation.y += (headYaw - r.head.rotation.y) * headRate;
    r.head.rotation.z += (headRoll - r.head.rotation.z) * headRate;

    // Articulating Mouth & Tongue: yawn, happy yips, playful tail-chase nips, groom paw-licks & panting
    const speakTarget = (this._speakTimer > 0 || (this.busyAnim === "typing" && Math.sin(t * 4.5) > 0.3)) ? (0.08 + Math.abs(Math.sin(t * 13.5)) * 0.18) : 0;
    const groomLick = groomS > 0.25 ? Math.max(0, Math.sin(t * 5.6)) * 0.34 * groomS : 0;
    const chaseNipTarget = chaseS > 0.45 ? Math.pow(Math.max(0, Math.sin(t * 5.2)), 10) * 0.26 * chaseS : 0;
    const yipTarget = this._yipTimer > 0 ? Math.sin((1 - this._yipTimer / 0.45) * Math.PI) * 0.38 : 0;
    const pantMix = napS < 0.3 ? Math.max(this._exertion * 0.85, petS * 0.45) : 0;
    const pantTarget = pantMix > 0.15 ? (0.10 + Math.abs(Math.sin(t * 9.8)) * 0.14) * pantMix : 0;
    const jawTarget = Math.min(0.68, Math.max(yawnEnv * 0.64, yipTarget, speakTarget, chaseNipTarget, pantTarget, groomLick));
    const tongueTarget = Math.min(1, yawnEnv * 0.88 + pantMix * 0.65 + groomLick * 2.8);
    this._jawOpen += (jawTarget - this._jawOpen) * expLerp(18);
    this._tongueOut += (tongueTarget - this._tongueOut) * expLerp(14);
    if (r.jawPivot) {
      r.jawPivot.rotation.x = this._jawOpen;
      if (r.mouthCavity) r.mouthCavity.visible = this._jawOpen > 0.03;
      if (r.mouthLineMesh) r.mouthLineMesh.visible = this._jawOpen <= 0.04;
      if (r.tonguePivot) {
        // Keep tongue tucked inside open mouth cavity resting along lower jaw (never below chin!)
        r.tonguePivot.position.set(0, 0.022, 0.072 + this._tongueOut * 0.074);
        r.tonguePivot.rotation.x = -this._jawOpen * 0.38 + this._tongueOut * 0.16;
        if (r.tongueMesh) {
          r.tongueMesh.scale.z = 1.38 + groomS * 0.32;
          r.tongueMesh.visible = this._jawOpen > 0.05;
        }
      }
    }

    // 3-Axis Expressive Ears: radar swivel toward sound/target, curious asymmetry, pet airplane fold, stretch flare, & alert pin
    const twitchCurveL = Math.pow(Math.max(0, Math.sin(t * 1.9)), 24) * 0.14 * (1 - napS);
    const twitchCurveR = Math.pow(Math.max(0, Math.cos(t * 1.6)), 24) * -0.14 * (1 - napS);
    const earRate = expLerp(10);
    this._earTwitchL += (twitchCurveL - this._earTwitchL) * earRate;
    this._earTwitchR += (twitchCurveR - this._earTwitchR) * earRate;
    const zoneBonus = this._petZone === "ears" ? 1.28 : 0.96;
    const petFold = petS * 0.38 * zoneBonus + Math.sin(t * 9.5) * 0.04 * petS + yawnEnv * 0.26;
    const huntForward = huntAlert * 0.16;
    const dragSplay = dragS * 0.28 + (this._pickupShockTimer > 0 ? 0.22 : 0);
    const stretchEarBack = stretchBowEnv * 0.28 + stretchShakeEnv * Math.sin(t * 34) * 0.28;
    const napDroopZ = napS * 0.24;
    const napDroopX = -napS * 0.18;
    const earSwivelTarget = (this.busyAnim === "radar" ? Math.sin(t * 3.8) * 0.46 : Math.max(-0.42, Math.min(0.42, gazeTargetX * 0.65))) * (1 - napS) * (1 - petS * 0.6);
    const curiousSwivelL = curiousS * 0.22 + (this.busyAnim === "radar" ? Math.cos(t * 3.8) * 0.20 : 0);
    const curiousSwivelR = curiousS * -0.28 + (this.busyAnim === "radar" ? -Math.cos(t * 3.8) * 0.20 : 0);

    const earLZT = 0.28 + this._earTwitchL + petFold + dragSplay + stretchEarBack * 0.55 + napDroopZ - huntAlert * 0.06;
    const earRZT = -0.28 + this._earTwitchR - petFold - dragSplay - stretchEarBack * 0.55 - napDroopZ + huntAlert * 0.06 - scratchS * 0.58;
    const earLXT = 0.08 - petFold * 0.72 - dragSplay * 0.35 - stretchEarBack * 0.8 + napDroopX + huntForward + this._hopEarLag + curiousS * 0.14;
    const earRXT = 0.08 - petFold * 0.72 - dragSplay * 0.35 - stretchEarBack * 0.8 + napDroopX + huntForward + this._hopEarLag - curiousS * 0.12 - scratchS * 0.42;
    const earLYT = earSwivelTarget + curiousSwivelL + petS * 0.28 - dragSplay * 0.25 + stretchBowEnv * 0.34;
    const earRYT = earSwivelTarget + curiousSwivelR - petS * 0.28 + dragSplay * 0.25 - stretchBowEnv * 0.34;

    this._smoothEarLZ += (earLZT - this._smoothEarLZ) * earRate;
    this._smoothEarRZ += (earRZT - this._smoothEarRZ) * earRate;
    this._smoothEarLX += (earLXT - this._smoothEarLX) * earRate;
    this._smoothEarRX += (earRXT - this._smoothEarRX) * earRate;
    this._smoothEarLY += (earLYT - this._smoothEarLY) * earRate;
    this._smoothEarRY += (earRYT - this._smoothEarRY) * earRate;
    r.earL.rotation.z = this._smoothEarLZ;
    r.earR.rotation.z = this._smoothEarRZ;
    r.earL.rotation.x = this._smoothEarLX;
    r.earR.rotation.x = this._smoothEarRX;
    r.earL.rotation.y = this._smoothEarLY;
    r.earR.rotation.y = this._smoothEarRY;

    // Expressive iris gaze + seamless shaded closed eyelids + happy smile arcs + stretch bliss squint
    const gazeRate = expLerp(12);
    this._gazeX += (gazeTargetX - this._gazeX) * gazeRate;
    this._gazeY += (gazeTargetY - this._gazeY) * gazeRate;
    const yawnEyeSquint = yawnEnv * 0.92;
    const stretchSquint = stretchBowEnv * 0.76 + (this.busyAnim === "coffee" ? 0.64 : 0) + (groomS + scratchS) * 0.68;
    const sereneLid = Math.max(0, (sitS * 0.34) * (1 - this._surprisedEyeBlend * 0.9));
    const lidCloseMaster = Math.max(this._blinkAmount, sereneLid, napS * 0.99, yawnEyeSquint, stretchSquint, this._sleepyEyeBlend * 0.96, this._happyEyeBlend * 0.96);
    const lowerSquintMaster = Math.max(this._happyEyeBlend * 0.85, napS * 0.48, yawnEyeSquint * 0.65, stretchSquint * 0.55, this._sleepyEyeBlend * 0.38, sereneLid * 0.35, scratchS * 0.52);
    const sleepArcStrength = Math.max(0, Math.min(1, (Math.max(napS, this._blinkAmount, yawnEyeSquint, this._sleepyEyeBlend) - this._happyEyeBlend * 0.8) * 1.15));
    if (r.mats?.irisMat?.uniforms) {
      if (r.mats.irisMat.uniforms.uGaze) r.mats.irisMat.uniforms.uGaze.value.set(this._gazeX, this._gazeY);
      if (r.mats.irisMat.uniforms.uLidClose) r.mats.irisMat.uniforms.uLidClose.value = Math.min(1, lidCloseMaster);
      if (r.mats.irisMat.uniforms.uLowerSquint) r.mats.irisMat.uniforms.uLowerSquint.value = Math.min(1, lowerSquintMaster);
      if (r.mats.irisMat.uniforms.uSleepArc) r.mats.irisMat.uniforms.uSleepArc.value = sleepArcStrength;
    }

    const eyeLerp = expLerp(16);
    const updateEye = (eye, isLeft) => {
      const targetClose = Math.max(
        this._blinkAmount,
        sereneLid,
        napS * 0.99,
        yawnEyeSquint,
        stretchSquint,
        this._sleepyEyeBlend * 0.96,
        this._happyEyeBlend * 0.96,
        isLeft ? this._curiousEyeBlend * 0.14 : 0
      );
      eye.curLidClose += (Math.min(1, targetClose) - eye.curLidClose) * expLerp(22);
      // Recessed flush upperLid hood + smoothly hidden liner ring when closed (zero dark-rim artifacts when sleeping!)
      eye.lidPivot.position.set(0, 0.024 - eye.curLidClose * 0.008, 0.001);
      eye.upperLid.scale.set(1.20, 0.16 + eye.curLidClose * 0.14, 0.16);
      eye.lidPivot.rotation.x = -0.14 + eye.curLidClose * 0.14;
      eye.liner.visible = eye.curLidClose < 0.84;
      eye.liner.scale.set(1.26, Math.max(0.10, 0.56 * (1 - eye.curLidClose * 0.78)), 0.22);

      const happyShow = Math.max(0, (this._happyEyeBlend - 0.22) / 0.78);
      eye.curHappyScale += (happyShow - eye.curHappyScale) * eyeLerp;
      if (eye.happyArc) {
        eye.happyArc.visible = false;
      }
      if (eye.closedLashFan) {
        const fanShow = Math.max(eye.curHappyScale, Math.max(0, (eye.curLidClose - 0.56) / 0.44));
        eye.closedLashFan.visible = fanShow > 0.05;
        const flipHappy = eye.curHappyScale > 0.35 ? -1 : 1;
        eye.closedLashFan.scale.set(1.0, Math.max(0.08, fanShow) * flipHappy, 1.0);
        eye.closedLashFan.position.y = eye.curHappyScale > 0.35 ? 0.002 : -0.005;
      }

      const glintShow = Math.max(0, 1 - Math.max(this._blinkAmount, this._happyEyeBlend, napS, stretchSquint) * 1.15);
      eye.glintA.visible = glintShow > 0.15;
      eye.glintB.visible = glintShow > 0.15;
      if (eye.lashWing) {
        eye.lashWing.visible = eye.curHappyScale < 0.22 && eye.curLidClose < 0.65;
      }

      const browY = 0.046 + this._surprisedEyeBlend * 0.008 + this._petBlend * 0.004 - Math.max(napS, this._sleepyEyeBlend) * 0.006 + (isLeft ? -0.003 : 0.005) * this._curiousEyeBlend;
      const browZ = eye.xSign * 0.08 + (isLeft ? 0.09 : 0.06) * this._curiousEyeBlend - this._petBlend * eye.xSign * 0.05;
      eye.curBrowY += (browY - eye.curBrowY) * eyeLerp;
      eye.curBrowZ += (browZ - eye.curBrowZ) * eyeLerp;
      eye.brow.position.y = eye.curBrowY;
      eye.brow.rotation.z = eye.curBrowZ;
    };
    updateEye(r.eyeL, true);
    updateEye(r.eyeR, false);

    // 3-joint articulated prancing leg kinematics
    this._animateLegs(dt, this._prancePhase, stretchU);

    // Smoothly curled/S-wave tail deformation + seamless ethereal glow ribbon trail
    this._updateTailGeometry(t, this._smoothSpeed, this._tailPhase, Math.min(1, sitS), chaseS, dragS, napS);
    r.tailTipGlow.scale.setScalar(0.42 + Math.sin(t * 3.8) * 0.06);
    this._updateTrailRibbon(dt, this._smoothSpeed);

    // Animate sophisticated interactive 3D thinking props mounted directly on Cazz's body (world-levelled!)
    if (this.busyAnim && this._props && this._props[this.busyAnim]) {
      if (this._thoughtTimer > 0 && this._thoughtEl) {
        this._thoughtTimer = 0;
        this._thoughtEl.classList.remove("is-visible", "is-emote");
      }
      const kind = this.busyAnim;
      const prop = this._props[kind];
      if (prop.group) {
        prop.appear = Math.min(1, (prop.appear || 0) + dt * 5.2);
        const sPop = 1 - Math.pow(1 - prop.appear, 3);
        const targetSc = prop.baseScale || 1.0;
        prop.group.scale.setScalar(targetSc * (0.76 + sPop * 0.24));
        // Keep props horizontally level in world space while seated torso pitches backward
        prop.group.rotation.x = (prop.baseRx || 0) - r.body.rotation.x * 0.94;
      }
      if (kind === "typing") {
        (prop.keys || []).forEach((k) => {
          const hit = Math.sin(t * 11.5 + k.col * 1.45 + k.row * 2.1) > 0.72;
          k.mesh.position.y = hit ? 0.017 : 0.024;
          k.mat.color.setHex(hit ? 0x38bdf8 : (k.row === 1 && k.col === 3 ? 0x6366f1 : 0x312e81));
        });
        (prop.sparks || []).forEach((s, i) => {
          const u = (t * 1.6 + s.phase) % 1;
          s.sprite.position.set(Math.sin(t * 3 + i * 2.1) * 0.22, 0.06 + u * 0.28, -0.05 + Math.cos(t * 2.5 + i) * 0.12);
          s.sprite.material.opacity = Math.sin(u * Math.PI) * 0.85;
        });
        if (prop.lastDrawT < 0 || Math.abs(t - prop.lastDrawT) >= 0.05) {
          prop.lastDrawT = t;
          this._drawTypingScreen(prop.ctx, prop.canvas.width, prop.canvas.height, t);
          prop.tex.needsUpdate = true;
        }
      } else if (kind === "coffee") {
        if (prop.mugGrp) {
          const lift = 0.03 + Math.sin(t * 1.7) * 0.035;
          prop.mugGrp.position.y = Math.max(0, lift);
          prop.mugGrp.rotation.z = Math.sin(t * 1.7) * 0.06;
        }
        (prop.steams || []).forEach((s, i) => {
          const u = (t * 0.55 + s.phase) % 1;
          s.sprite.position.set(Math.sin(t * 2.6 + i * 1.9) * 0.055 * (0.5 + u), 0.30 + u * 0.48, Math.cos(t * 2.1 + i) * 0.03);
          s.sprite.scale.set(0.14 + u * 0.16, 0.20 + u * 0.22, 1);
          s.sprite.material.opacity = Math.sin(u * Math.PI) * 0.52;
        });
      } else if (kind === "juggle") {
        (prop.gems || []).forEach((g) => {
          const ph = t * 3.1 + g.offset;
          const x = Math.sin(ph) * 0.52;
          const y = Math.abs(Math.cos(ph)) * 0.44 - 0.14;
          const z = Math.cos(ph * 2) * 0.06;
          g.group.position.set(x, y, z);
          g.mesh.rotation.set(t * 2.6 + g.offset, t * 3.4, 0);
          (g.trail || []).forEach((ts, k) => {
            const pBack = ph - (k + 1) * 0.16;
            ts.position.set(Math.sin(pBack) * 0.52, Math.abs(Math.cos(pBack)) * 0.44 - 0.14, Math.cos(pBack * 2) * 0.06);
          });
        });
      } else if (kind === "book") {
        if (prop.turningPage && prop.turnGeo) {
          const u = (t * 0.57) % 1;
          const sweep = Math.pow(u, 0.92);
          prop.turningPage.rotation.z = 0.18 + sweep * (Math.PI - 0.36);
          const arch = Math.sin(sweep * Math.PI) * 0.09;
          const attr = prop.turnGeo.attributes.position;
          for (let i = 0; i < attr.count; i++) {
            const vx = attr.getX(i);
            const tSpan = Math.max(0, Math.min(1, vx / 0.36));
            attr.setY(i, Math.sin(tSpan * Math.PI) * arch);
          }
          attr.needsUpdate = true;
        }
        (prop.motes || []).forEach((m, i) => {
          const u = (t * 0.68 + m.phase) % 1;
          m.sprite.position.set(Math.sin(t * 1.9 + i * 2.2) * 0.24, 0.08 + u * 0.38, Math.cos(t * 1.6 + i) * 0.16);
          m.sprite.material.opacity = Math.sin(u * Math.PI) * 0.78;
        });
      } else if (kind === "gears") {
        const baseRot = t * 1.25;
        if (prop.gMain) prop.gMain.rotation.z = baseRot;
        if (prop.gMed) prop.gMed.rotation.z = -baseRot * (12 / 8) + 0.32;
        if (prop.gPin) prop.gPin.rotation.z = baseRot * (12 / 6) + 0.18;
        (prop.sparks || []).forEach((s, i) => {
          const u = (t * 1.45 + s.phase) % 1;
          s.sprite.position.set(0.08 + Math.sin(t * 3 + i * 2) * 0.16, 0.08 + u * 0.22, 0.08);
          s.sprite.material.opacity = Math.sin(u * Math.PI) * 0.80;
        });
      } else if (kind === "radar") {
        if (prop.orb1) prop.orb1.rotation.z = t * 1.35;
        if (prop.orb2) prop.orb2.rotation.z = -t * 1.05;
        prop.group.position.y = (prop.baseY ?? -0.10) + Math.sin(t * 1.9) * 0.025;
        if (prop.lastDrawT < 0 || Math.abs(t - prop.lastDrawT) >= 0.05) {
          prop.lastDrawT = t;
          this._drawRadarScreen(prop.ctx, prop.canvas.width, prop.canvas.height, t);
          prop.tex.needsUpdate = true;
        }
      } else if (kind === "telescope") {
        if (prop.scope) {
          prop.scope.rotation.y = 0.35 + Math.sin(t * 0.9) * 0.36;
          prop.scope.rotation.x = -0.32 + Math.cos(t * 0.7) * 0.14;
        }
        (prop.stars || []).forEach((s, i) => {
          const u = (t * 0.8 + s.phase) % 1;
          s.sprite.position.set(Math.sin(t * 1.1 + i * 1.7) * 0.42, 0.24 + Math.cos(t * 1.3 + i) * 0.16, 0.22);
          s.sprite.material.opacity = 0.35 + Math.sin(u * Math.PI) * 0.65;
          s.sprite.scale.setScalar(0.14 + Math.sin(u * Math.PI) * 0.08);
        });
      } else if (kind === "hourglass") {
        const cycle = (t * 0.22) % 1;
        if (prop.pivot) {
          prop.pivot.rotation.z = cycle > 0.88 ? Math.sin(((cycle - 0.88) / 0.12) * Math.PI * 0.5) * Math.PI : 0;
          prop.group.position.y = (prop.baseY ?? -0.06) + Math.sin(t * 2.0) * 0.025;
        }
        const prog = Math.min(1, cycle / 0.88);
        if (prop.sandTop) prop.sandTop.scale.setScalar(Math.max(0.22, 1 - prog * 0.75));
        if (prop.sandBot) prop.sandBot.scale.set(0.35 + prog * 0.65, 0.25 + prog * 0.75, 0.35 + prog * 0.65);
        (prop.grains || []).forEach((g) => {
          const u = (t * 1.85 + g.phase) % 1;
          g.mesh.position.set(Math.sin(t * 8 + g.phase * 12) * 0.014, 0.02 - u * 0.22, 0);
          g.mesh.visible = cycle <= 0.88;
        });
      }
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

    // Graceful slender crystalline legs with cobalt-indigo paws
    const drawLeg2D = (hipX, hipY, ph, isBack, upperCol, shinCol) => {
      const s = Math.sin(ph) * (0.14 + 0.65 * this._moveBlend);
      const thighA = s * 0.55 + (isBack ? -0.14 : 0.08);
      const kneeA = thighA + (isBack ? 0.36 - s * 0.28 : -0.18 - Math.max(0, s) * 0.35);
      const kX = hipX + Math.sin(thighA) * 11;
      const kY = hipY + Math.cos(thighA) * 11;
      const pX = kX + Math.sin(kneeA) * 10;
      const pY = kY + Math.cos(kneeA) * 10;
      ctx.lineCap = "round";
      ctx.strokeStyle = upperCol;
      ctx.lineWidth = 4.6;
      ctx.beginPath();
      ctx.moveTo(hipX, hipY);
      ctx.lineTo(kX, kY);
      ctx.stroke();
      ctx.strokeStyle = shinCol;
      ctx.lineWidth = 3.2;
      ctx.beginPath();
      ctx.moveTo(kX, kY);
      ctx.lineTo(pX, pY);
      ctx.stroke();
    };
    drawLeg2D(-9, 10, this._prancePhase, true, "#8ba6e3", "#2b3878");
    drawLeg2D(10, 8, this._prancePhase, false, "#9cb6eb", "#36458f");

    // Low-poly crystalline sweeping rose-pink & white fox body + feathered ruff
    const wag = Math.sin(this._tailPhase) * 5;
    const tailGrad = ctx.createLinearGradient(-56, -26, 20, 26);
    tailGrad.addColorStop(0, "#ffffff");
    tailGrad.addColorStop(0.55, "#fbcfe8");
    tailGrad.addColorStop(1, "#a5b4fc");
    ctx.fillStyle = tailGrad;
    ctx.strokeStyle = light ? "rgba(76, 92, 164, 0.72)" : "rgba(188, 234, 255, 0.85)";
    ctx.lineWidth = 1.3;
    ctx.beginPath();
    ctx.moveTo(-14, 4);
    ctx.lineTo(-42, -22 + wag);
    ctx.lineTo(-64, -10 + wag);
    ctx.lineTo(-50, 18 + wag);
    ctx.lineTo(-10, 22);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    const bodyGrad = ctx.createLinearGradient(0, -36, 0, 22);
    bodyGrad.addColorStop(0, "#ffffff");
    bodyGrad.addColorStop(0.55, light ? "#dbeafe" : "#e0f2fe");
    bodyGrad.addColorStop(1, light ? "#8ea8cc" : "#7c94db");
    ctx.fillStyle = bodyGrad;

    ctx.beginPath();
    ctx.moveTo(-16, 4);
    ctx.lineTo(2, -10);
    ctx.lineTo(10, -22);
    ctx.lineTo(14, -40);
    ctx.lineTo(20, -24);
    ctx.lineTo(27, -40);
    ctx.lineTo(27, -20);
    ctx.lineTo(44, -9);
    ctx.lineTo(28, -2);
    ctx.lineTo(26, 8);
    ctx.lineTo(16, 16);
    ctx.lineTo(-10, 14);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    drawLeg2D(-7, 10, this._prancePhase + 0.16, true, "#e0f2fe", "#3b4990");
    drawLeg2D(12, 8, this._prancePhase + 0.16, false, "#ffffff", "#3b4990");

    // Deep indigo crystalline collar + diamond charm
    ctx.strokeStyle = "#3b4990";
    ctx.lineWidth = 3.2;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(10, -8);
    ctx.quadraticCurveTo(18, 0, 25, -5);
    ctx.stroke();
    ctx.fillStyle = "#ffffff";
    ctx.beginPath();
    ctx.arc(23, -1, 2.6, 0, Math.PI * 2);
    ctx.fill();

    // Serene narrow fox almond eye + dark-plum nose
    ctx.fillStyle = "#27193f";
    ctx.beginPath();
    ctx.arc(43, -9, 2.2, 0, Math.PI * 2);
    ctx.fill();

    ctx.strokeStyle = "#13112b";
    ctx.lineWidth = 2.0;
    ctx.beginPath();
    if (this._happyEyeBlend > 0.35) {
      ctx.arc(24, -10, 3.6, Math.PI * 1.15, Math.PI * 1.85);
    } else {
      ctx.moveTo(20, -11);
      ctx.quadraticCurveTo(24, -12.5, 28, -10);
    }
    ctx.stroke();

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
    if (this._starTreat.active) {
      const tsp = this.worldToScreen(this._starTreat.x, this._starTreat.y);
      const tGrad = ctx.createRadialGradient(tsp.x, tsp.y, 1, tsp.x, tsp.y, 14);
      tGrad.addColorStop(0, "#fff1f2");
      tGrad.addColorStop(0.5, "#fb7185");
      tGrad.addColorStop(1, "rgba(245, 158, 11, 0)");
      ctx.fillStyle = tGrad;
      ctx.beginPath();
      ctx.arc(tsp.x, tsp.y, 14, 0, Math.PI * 2);
      ctx.fill();
    }
    if (this._firefly.active) {
      const fsp = this.worldToScreen(this._firefly.x, this._firefly.y);
      const wingSpread = 4 + Math.abs(Math.sin(this._firefly.wingPhase || this._t * 36)) * 8;
      ctx.save();
      ctx.translate(fsp.x, fsp.y);
      const fGrad = ctx.createRadialGradient(-4, 2, 1, -2, 1, 16);
      fGrad.addColorStop(0, "#fef9c3");
      fGrad.addColorStop(0.45, "#bef264");
      fGrad.addColorStop(1, "rgba(163, 230, 53, 0)");
      ctx.fillStyle = fGrad;
      ctx.beginPath();
      ctx.arc(-2, 1, 16, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "rgba(236, 252, 203, 0.72)";
      ctx.beginPath();
      ctx.ellipse(-2, -wingSpread * 0.45, 7, 3, -0.35, 0, Math.PI * 2);
      ctx.ellipse(-2, wingSpread * 0.45, 7, 3, 0.35, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#2c1b12";
      ctx.beginPath();
      ctx.ellipse(3, 0, 4, 2.8, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
  },

  _loop(ts) {
    if (!this.active || document.hidden) {
      this._rafId = 0;
      return;
    }
    const targetFps = (typeof App !== "undefined" && App.getTargetFps)
      ? App.getTargetFps("horace")
      : 60;
    const elapsedMs = this._lastDrawTs ? (ts - this._lastDrawTs) : 1000;
    const minInterval = targetFps >= 58 ? 0 : Math.max(15, 1000 / Math.max(15, targetFps) - 1.5);

    if (targetFps >= 58 || elapsedMs >= minInterval) {
      const deltaMs = this._lastTs ? (ts - this._lastTs) : 16.7;
      const rawDt = deltaMs > 120 ? 0.0167 : Math.min(0.033, Math.max(0.004, deltaMs / 1000));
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
