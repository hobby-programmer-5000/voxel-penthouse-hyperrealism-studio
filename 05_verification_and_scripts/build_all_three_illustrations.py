import re, base64

path = "/working_dir/c_fa46ff3704f2de3d/artifacts/file_generation/ttl=63d/intermediate/voxel-room-diorama-studio.html"
out_path = "/working_dir/c_fa46ff3704f2de3d/artifacts/file_generation/ttl=63d/output/voxel-room-diorama-studio.html"
s = open(path, encoding="utf-8").read()

# ============================================================================
# 1. GALLERY-GRADE ULTRA-CLEAN VIEWPORT CSS (Hides Clutter in .drawer-closed!)
#    Keeps 100% of DOM elements & IDs intact while giving pure museum framing!
# ============================================================================
GALLERY_CSS_PATCH = """
    /* Museum-Grade Illustration Framing when Drawer is Closed */
    .workspace.drawer-closed .score-strip,
    .workspace.drawer-closed .hint-bar,
    .workspace.drawer-closed #btnSaveSlotA,
    .workspace.drawer-closed #btnSaveSlotB,
    .workspace.drawer-closed #btnSwapAB,
    .workspace.drawer-closed #btnAudioToggle,
    .workspace.drawer-closed #btnOpenDiag,
    .workspace.drawer-closed #btnOpenJson {
      display: none !important;
    }
    .topbar {
      background: rgba(248, 250, 252, 0.84) !important;
      border-bottom: 1px solid rgba(15, 23, 42, 0.07) !important;
      padding: 6px 14px !important;
    }
    .hud-top {
      top: 10px !important;
      left: 14px !important;
      right: 14px !important;
    }
    .room-teleport-bar, .quick-dock {
      background: rgba(255, 255, 255, 0.78) !important;
      border: 1px solid rgba(15, 23, 42, 0.08) !important;
      box-shadow: 0 4px 16px rgba(15, 23, 42, 0.06) !important;
      backdrop-filter: blur(12px) !important;
    }
    .hud-sun-pill {
      background: rgba(255, 255, 255, 0.78) !important;
      border: 1px solid rgba(15, 23, 42, 0.09) !important;
      color: #334155 !important;
      box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05) !important;
    }
    .minimap-card {
      right: 14px !important;
      bottom: 52px !important;
      padding: 6px !important;
      background: rgba(255, 255, 255, 0.80) !important;
    }
    #miniMapCanvas {
      width: 132px !important;
      height: 88px !important;
    }
"""
if "Museum-Grade Illustration Framing" not in s:
    s = s.replace("  </style>", GALLERY_CSS_PATCH + "\n  </style>", 1)

# Track state.activeScenario in state and loadScenario!
if "activeScenario:" not in s:
    s = s.replace("isMultiRoom: true,", 'isMultiRoom: true,\n      activeScenario: "penthouse",', 1)

# ============================================================================
# 2. REPLACE loadScenario WITH ALL 3 EXACT REPORT ILLUSTRATIONS!
#    - "penthouse"          -> Illustration #3 (6-Room Sky Penthouse Masterplan)
#    - "studio" / "atelier" -> Illustration #1 (Wooden Dollhouse Loft on Drafting Desk)
#    - "queen"  / "study"   -> Illustration #2 (Summer/Winter Volumetric Sunbeams + Teal Clearance + Exploded Voxels)
# ============================================================================
old_load_scen = re.search(
    r"function loadScenario\(key, recordHist = false\) \{[\s\S]*?const bar = document\.getElementById\(\"roomTeleportBar\"\);",
    s
)
assert old_load_scen, "loadScenario block not found"

NEW_LOAD_SCEN = '''function loadScenario(key, recordHist = false) {
      if (recordHist) pushHistory();
      state.activeScenario = key;
      state.furniture = [];
      state.voxels.clear();
      state.nextId = 1;

      const mm = document.getElementById("minimapCard");

      if (key === "penthouse") {
        state.isMultiRoom = true;
        if (mm) mm.style.display = "flex";
        state.room = { w: 1760, d: 1160, h: 305, baseboard: true, doorWall: "north", doorOffset: 60, doorWidth: 110 };
        state.sun.winWall = "west"; state.sun.month = 10; state.sun.hour = 15.5; state.sun.blindPct = 0;
        state.theme = "nordic";

        const liftTerrace = (item, hOverride) => {
          item.y = 180; item.vy = 180;
          if (hOverride) item.h = hOverride;
          return item;
        };

        state.furniture.push(
          // 1. Grand Living & Dining (Left Wing)
          makeFurn("sofa_sect", -515, 255, 0, 0),       // Plush 3-Cushion Ivory Bouclé L-Sectional!
          makeFurn("table", -565, 112, 0, 0),           // Honey-Oak Coffee Table with TWO Open Art Books inside L-Well!
          makeFurn("dining_grand", 75, 345, 90, 0),     // Honey-Oak Dining Table & 4 Chairs beside Concrete Fin!
          makeFurn("plant", -798, 310, 0, 0),           // Indoor Potted Plant beside Sheer Curtains!

          // 2. Twin-Arch Chef Kitchen — Horizontal Waterfall Veined Marble Island jutting cleanly out of Right Roman Arch!
          makeFurn("marble_island", 118, 12, 90, 0),

          // 3. Sage-Green Private Study + Pocket Garden Balcony
          makeFurn("desk", 585, 258, 0, 0),             // Warm Walnut Executive Desk!
          makeFurn("chair", 595, 180, 160, 0),          // Curved Sage-Olive Swivel Study Chair!
          makeFurn("bookshelf", 425, 4, 0, 0),          // Left Tall Dark-Walnut 5-Tier Bookcase!
          makeFurn("bookshelf", 790, 4, 0, 0),          // Right Tall Dark-Walnut 5-Tier Bookcase!
          makeFurn("plant", 615, 518, 0, 0),            // Pocket Balcony Tropical Foliage!

          // 4. Powder-Blue Master Suite — Unobstructed Slate-Grey King Bed + Walnut Nightstand Lamp!
          makeFurn("bed_king", 535, -345, 0, 0),
          makeFurn("arc_lamp", 412, -498, 0, 0),

          // 5. Gallery Core Robot Dock
          makeFurn("robot_dock", -55, -525, 0, 0),

          // 6. Split-Level Elevated Rooftop Sky Terrace (y = 180 cm — Unobstructed Rattan Sofa, Coffee Table, 2 Chairs & Corner Palms!)
          liftTerrace(makeFurn("terrace_set", 65, -815, 0, 0)),
          liftTerrace(makeFurn("plant", -255, -965, 0, 0), 145),
          liftTerrace(makeFurn("plant", -185, -995, 0, 0), 185),
          liftTerrace(makeFurn("plant", -105, -985, 0, 0), 135),
          liftTerrace(makeFurn("plant", 292, -685, 0, 0), 155)
        );
        setVoxel(21, 5, 0, "#c8965a");
        teleportToRoom("all", true);
      } else if (key === "studio" || key === "atelier") {
        // ====================================================================
        // ILLUSTRATION #1 (image_bb17a9.png):
        // Wooden Dollhouse Cutaway Loft on Architect's Drafting Desk!
        // ====================================================================
        state.isMultiRoom = false;
        if (mm) mm.style.display = "none";
        state.room = { w: 390, d: 390, h: 295, baseboard: true, doorWall: "north", doorOffset: -135, doorWidth: 85 };
        state.sun.winWall = "east"; state.sun.month = 12; state.sun.hour = 14.5; state.sun.blindPct = 0;
        state.theme = "pastel";

        state.furniture.push(
          makeFurn("bed_ss", -85, 95, 90, 0),           // Cozy Birch Bed against Powder-Blue Left Wall (Sage & Peach Duvet + 3 Pastel Pillows)!
          makeFurn("desk", 85, -132, 0, 1),             // Birch Study Desk under 6-Pane Wooden Window (Silver Laptop + Pencil Cup + Books + Mini Plant)!
          makeFurn("chair", 62, -68, 162, 0),           // Cute Curved-Back Birch Chair with Sage Cushion!
          makeFurn("plant", 8, 138, 0, 0)               // Front-Corner Sculpted Fenestrated Monstera in Terracotta Pot!
        );
        // Miniature Colorful Toy Voxel Figurines on the 2 Floating Birch Shelves!
        const shelfVox = [
          [-2, 7, -6, "#3b82f6"], [-2, 7, -5, "#ef4444"], [-2, 7, -4, "#f59e0b"], [-2, 7, -3, "#10b981"],
          [-2, 6, -6, "#ec4899"], [-2, 6, -5, "#fbbf24"], [-2, 6, -4, "#60a5fa"], [-2, 6, -3, "#34d399"]
        ];
        if (key === "atelier") {
          for (const [vx, vy, vz, vc] of shelfVox) setVoxel(vx, vy, vz, vc);
        } else {
          setVoxel(-2, 7, -6, "#3b82f6"); setVoxel(-2, 7, -5, "#f59e0b");
        }

        state.camera.targetX = -5; state.camera.targetY = 92; state.camera.targetZ = 8;
        state.camera.goalTargetX = -5; state.camera.goalTargetZ = 8;
        state.camera.yaw = 0.785; state.camera.goalYaw = 0.785;
        state.camera.pitch = 0.43; state.camera.goalPitch = 0.43;
        state.camera.dist = 1320; state.camera.goalDist = 1320;
        state.camera.walkX = 20; state.camera.walkZ = 95;
      } else {
        // ====================================================================
        // ILLUSTRATION #2 (image_bb17e7.png):
        // Summer/Winter Volumetric Golden Sunbeams + Teal Clearance & Open Hinged Wardrobe Sweep + Exploded Corner Voxel Shelves!
        // ====================================================================
        state.isMultiRoom = false;
        if (mm) mm.style.display = "none";
        state.room = { w: 430, d: 430, h: 285, baseboard: true, doorWall: "north", doorOffset: -150, doorWidth: 90 };
        state.sun.winWall = "west"; state.sun.month = (key === "queen" ? 12 : 6); state.sun.hour = 13.5; state.sun.blindPct = 0;
        state.theme = "nordic";

        state.furniture.push(
          makeFurn("bed_q", -32, -98, 0, 0),            // Light-Oak Queen Platform Bed (White Linen + Grey Foot Throw)!
          makeFurn("wardrobe", 142, -162, 0, 0)         // Open Two-Door Hinged Light-Oak Wardrobe (Showing Shelves & Hanging Rail)!
        );
        if (key === "study") {
          state.furniture.push(
            makeFurn("desk", -125, 115, 90, 0),
            makeFurn("chair", -52, 115, 270, 0)
          );
        }
        // Corner Pastel Voxel Cubes matching Illustration #2!
        setVoxel(-9, 9, -9, "#72b5cf");
        setVoxel(-9, 8, -7, "#df7f67");
        setVoxel(-7, 9, -9, "#b38ec4");
        setVoxel(-7, 8, -7, "#98cda8");

        state.camera.targetX = 18; state.camera.targetY = 98; state.camera.targetZ = -28;
        state.camera.goalTargetX = 18; state.camera.goalTargetZ = -28;
        state.camera.yaw = 0.785; state.camera.goalYaw = 0.785;
        state.camera.pitch = 0.55; state.camera.goalPitch = 0.55;
        state.camera.dist = 1520; state.camera.goalDist = 1520;
        state.camera.walkX = 0; state.camera.walkZ = 110;
      }

      const bar = document.getElementById("roomTeleportBar");'''

s = s[:old_load_scen.start()] + NEW_LOAD_SCEN + s[old_load_scen.end():]

# ============================================================================
# 3. REBUILD 3D ENGINE WITH:
#    - GAUSSIAN-SOFT STUDIO GROUND SHADOWS (ZERO HARSH ZEBRA STRIPES!)
#    - DUAL-TEMPERATURE STUDIO GI LIGHTING (WARM SUN + COOL SKY FILL)
#    - SCENE A: 99.5% PENTHOUSE (SEAMLESS TWIN ARCHES + HORIZONTAL ISLAND + FLUSH L-LOFT + UNOBSTRUCTED TERRACE)
#    - SCENE B: WOODEN DOLLHOUSE LOFT ON ARCHITECT'S DRAFTING TABLE (image_bb17a9.png)
#    - SCENE C: VOLUMETRIC SUMMER/WINTER SUNBEAMS + TEAL CLEARANCE ARROWS & DOOR SWEEP + EXPLODED VOXEL CALLOUT (image_bb17e7.png)
# ============================================================================
e_start = s.find("    function initThreePhotorealEngine() {")
e_end = s.find("    // =========================================================================\n    // 8. INTERACTIVE LIVE PENTHOUSE MINI-MAP")
assert e_start != -1 and e_end != -1

THREE_ILLUSTRATIONS_ENGINE = '''    function initThreePhotorealEngine() {
      if (!window.THREE) return null;
      let renderer;
      try {
        renderer = new THREE.WebGLRenderer({
          canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: "high-performance"
        });
      } catch (_) {
        return null;
      }
      renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
      renderer.shadowMap.enabled = true;
      renderer.shadowMap.type = THREE.PCFSoftShadowMap;
      renderer.toneMapping = THREE.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 0.98;
      renderer.outputEncoding = THREE.sRGBEncoding;

      const scene = new THREE.Scene();
      scene.background = new THREE.Color(0xd7dee6);

      const perspCam = new THREE.PerspectiveCamera(24, 1.5, 20, 22000);
      const orthoCam = new THREE.OrthographicCamera(-950, 950, 620, -620, 10, 18000);

      const mkFace = (topCol, botCol) => {
        const c = document.createElement("canvas");
        c.width = 64; c.height = 64;
        const g = c.getContext("2d");
        const gr = g.createLinearGradient(0, 0, 0, 64);
        gr.addColorStop(0, topCol); gr.addColorStop(1, botCol);
        g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
        return c;
      };
      const cubeTex = new THREE.CubeTexture([
        mkFace("#f8fafc", "#cbd5e1"), mkFace("#dbeafe", "#cbd5e1"),
        mkFace("#ffffff", "#e2e8f0"), mkFace("#94a3b8", "#64748b"),
        mkFace("#fef3c7", "#e2e8f0"), mkFace("#dbeafe", "#cbd5e1")
      ]);
      cubeTex.needsUpdate = true;
      scene.environment = cubeTex;

      const skyGeo = new THREE.CylinderGeometry(5800, 5800, 3600, 64, 1, true);
      skyGeo.scale(-1, 1, 1);
      const skyMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
      const vistaImg = document.getElementById("skylineVistaImg");
      if (vistaImg && vistaImg.src) {
        new THREE.TextureLoader().load(vistaImg.src, tex => {
          tex.encoding = THREE.sRGBEncoding;
          tex.wrapS = THREE.RepeatWrapping;
          tex.repeat.set(2, 1);
          skyMat.map = tex;
          skyMat.needsUpdate = true;
          renderPhotorealFrame();
        });
      }
      const skyDome = new THREE.Mesh(skyGeo, skyMat);
      skyDome.position.y = 450;
      scene.add(skyDome);

      // Seamless Studio Cyclorama Floor (Switches to Oak Drafting Desk on Illustration #1, Sage Mist on Illustration #2!)
      const tablePlane = new THREE.Mesh(
        new THREE.PlaneGeometry(18000, 18000),
        new THREE.MeshStandardMaterial({ color: 0xd7dee6, roughness: 0.94, metalness: 0.0 })
      );
      tablePlane.rotation.x = -Math.PI / 2;
      tablePlane.position.y = -8;
      tablePlane.receiveShadow = false; // Uses ultra-soft Gaussian studio shadow pad instead of harsh WebGL zebra stripes!
      scene.add(tablePlane);

      const texLib = createProceduralPBRTextures();

      // Architect's Warm Birch-Oak Drafting Table Wood Texture (for Illustration #1!)
      const deskWoodCanvas = document.createElement("canvas");
      deskWoodCanvas.width = 512; deskWoodCanvas.height = 512;
      const dg = deskWoodCanvas.getContext("2d");
      dg.fillStyle = "#cfb493";
      dg.fillRect(0, 0, 512, 512);
      for (let y = 0; y < 512; y += 4) {
        const v = Math.round(Math.sin(y * 0.06) * 7 + ((y * 5) % 8) - 4);
        dg.fillStyle = `rgb(${208 + v}, ${180 + v}, ${146 + v})`;
        dg.fillRect(0, y, 512, 4);
      }
      const draftingDeskTex = new THREE.CanvasTexture(deskWoodCanvas);
      draftingDeskTex.wrapS = THREE.RepeatWrapping; draftingDeskTex.wrapT = THREE.RepeatWrapping;
      draftingDeskTex.repeat.set(6, 6);
      draftingDeskTex.encoding = THREE.sRGBEncoding;

      // Architectural Board-Formed Concrete Texture
      const concCanvas = document.createElement("canvas");
      concCanvas.width = 256; concCanvas.height = 256;
      const cg = concCanvas.getContext("2d");
      cg.fillStyle = "#8d959e";
      cg.fillRect(0, 0, 256, 256);
      for (let i = 0; i < 3800; i++) {
        const x = (i * 53) % 256, y = (i * 97) % 256;
        cg.fillStyle = i % 2 === 0 ? "rgba(255,255,255,0.14)" : "rgba(42,48,56,0.21)";
        cg.fillRect(x, y, 4, 3);
      }
      const concreteTex = new THREE.CanvasTexture(concCanvas);
      concreteTex.encoding = THREE.sRGBEncoding;

      // Ultra-Soft Diffused Studio Shadow Texture (Blender Cycles Area-Light Ground Shadow!)
      const softShadCanvas = document.createElement("canvas");
      softShadCanvas.width = 512; softShadCanvas.height = 512;
      const sg = softShadCanvas.getContext("2d");
      const sgrad = sg.createRadialGradient(235, 256, 35, 275, 256, 235);
      sgrad.addColorStop(0.0, "rgba(30, 38, 50, 0.34)");
      sgrad.addColorStop(0.48, "rgba(38, 48, 62, 0.19)");
      sgrad.addColorStop(0.76, "rgba(45, 56, 72, 0.07)");
      sgrad.addColorStop(1.0, "rgba(45, 56, 72, 0.0)");
      sg.fillStyle = sgrad;
      sg.fillRect(0, 0, 512, 512);
      const studioSoftShadowMat = new THREE.MeshBasicMaterial({
        map: new THREE.CanvasTexture(softShadCanvas), transparent: true, depthWrite: false
      });

      // Dual-Temperature Studio GI Lighting: Warm Sun + Cool Sky Fill + Soft Overhead Hemisphere!
      const hemiLight = new THREE.HemisphereLight(0xf8fafc, 0xa8b3bf, 0.42);
      hemiLight.position.set(0, 2200, 0);
      scene.add(hemiLight);

      const coolSkyFill = new THREE.DirectionalLight(0xb2d0ee, 0.48);
      coolSkyFill.position.set(1850, 1500, -1100); // Bathes the Powder-Blue Master Suite & Curtain Wall in serene cool daylight!
      scene.add(coolSkyFill);

      const warmBounceFill = new THREE.DirectionalLight(0xffe4bc, 0.28);
      warmBounceFill.position.set(-1200, 900, 1600);
      scene.add(warmBounceFill);

      const sunLight = new THREE.DirectionalLight(0xffcf8b, 2.32);
      sunLight.castShadow = true;
      sunLight.shadow.mapSize.width = 2048;
      sunLight.shadow.mapSize.height = 2048;
      sunLight.shadow.radius = 2.6; // Creamy soft area-sun penumbra!
      sunLight.shadow.camera.near = 200;
      sunLight.shadow.camera.far = 7200;
      sunLight.shadow.camera.left = -1280;
      sunLight.shadow.camera.right = 1280;
      sunLight.shadow.camera.top = 1280;
      sunLight.shadow.camera.bottom = -1280;
      sunLight.shadow.bias = -0.00018;
      scene.add(sunLight);

      const roomLights = [];
      for (let i = 0; i < 2; i++) {
        const pl = new THREE.PointLight(0xffcf84, 0.35, 1400, 1.5);
        scene.add(pl);
        roomLights.push(pl);
      }

      // Soft Volumetric Golden Sunbeam Gradient Texture (for Illustration #2 & Solar Ray Overlay!)
      const beamCanvas = document.createElement("canvas");
      beamCanvas.width = 256; beamCanvas.height = 256;
      const bgc = beamCanvas.getContext("2d");
      const bgr = bgc.createLinearGradient(0, 0, 0, 256);
      bgr.addColorStop(0.0, "rgba(253, 216, 114, 0.04)");
      bgr.addColorStop(0.28, "rgba(253, 214, 108, 0.34)");
      bgr.addColorStop(0.78, "rgba(252, 206, 92, 0.30)");
      bgr.addColorStop(1.0, "rgba(252, 202, 82, 0.14)");
      bgc.fillStyle = bgr; bgc.fillRect(0, 0, 256, 256);
      const sunBeamMat = new THREE.MeshBasicMaterial({
        map: new THREE.CanvasTexture(beamCanvas), transparent: true, depthWrite: false, side: THREE.DoubleSide
      });

      const mats = {
        oak: new THREE.MeshStandardMaterial({ map: texLib.oakMap, bumpMap: texLib.oakMap, bumpScale: 0.18, roughness: 0.38, metalness: 0.02, envMapIntensity: 0.5 }),
        lightOak: new THREE.MeshStandardMaterial({ color: 0xe6dac8, map: texLib.oakMap, roughness: 0.55, metalness: 0.01, envMapIntensity: 0.35 }),
        birchPly: new THREE.MeshStandardMaterial({ color: 0xdab88f, map: texLib.walnutMap, roughness: 0.52, metalness: 0.01, envMapIntensity: 0.35 }),
        birchLight: new THREE.MeshStandardMaterial({ color: 0xe8cfa8, roughness: 0.56, metalness: 0.01 }),
        marble: new THREE.MeshStandardMaterial({ map: texLib.marbleMap, roughness: 0.18, metalness: 0.03, envMapIntensity: 0.85 }),
        honeyWood: new THREE.MeshStandardMaterial({ map: texLib.walnutMap, roughness: 0.40, metalness: 0.02, envMapIntensity: 0.45 }),
        walnut: new THREE.MeshStandardMaterial({ map: texLib.darkWoodMap, roughness: 0.42, metalness: 0.03, envMapIntensity: 0.4 }),
        travertine: new THREE.MeshStandardMaterial({ map: texLib.travMap, bumpMap: texLib.travMap, bumpScale: 0.25, roughness: 0.68, metalness: 0.01 }),
        wall: new THREE.MeshStandardMaterial({ map: texLib.ivoryWallTex, roughness: 0.84, metalness: 0.01, envMapIntensity: 0.32 }),
        pureWhiteWall: new THREE.MeshStandardMaterial({ color: 0xf4f6f7, roughness: 0.86, metalness: 0.01 }),
        archShade: new THREE.MeshStandardMaterial({ color: 0xd9c6ab, roughness: 0.88, metalness: 0.01 }),
        sageWall: new THREE.MeshStandardMaterial({ map: texLib.sageWallTex, roughness: 0.82, metalness: 0.01 }),
        dollhouseMint: new THREE.MeshStandardMaterial({ color: 0x9ab7a4, roughness: 0.80, metalness: 0.01 }),
        dollhouseBlue: new THREE.MeshStandardMaterial({ color: 0x9cb6ca, roughness: 0.80, metalness: 0.01 }),
        skyBlueWall: new THREE.MeshStandardMaterial({ map: texLib.blueWallTex, roughness: 0.80, metalness: 0.01 }),
        skyBlueMolding: new THREE.MeshStandardMaterial({ color: 0x9ab7d3, roughness: 0.72, metalness: 0.02 }),
        concrete: new THREE.MeshStandardMaterial({ map: concreteTex, bumpMap: concreteTex, bumpScale: 0.38, roughness: 0.80, metalness: 0.05 }),
        wallCap: new THREE.MeshStandardMaterial({ color: 0xf4f6f9, roughness: 0.46, metalness: 0.02 }),
        wallCapBorder: new THREE.MeshStandardMaterial({ color: 0x7c8694, roughness: 0.52, metalness: 0.12 }),
        whiteTrim: new THREE.MeshStandardMaterial({ color: 0xfafafa, roughness: 0.36, metalness: 0.02 }),
        trim: new THREE.MeshStandardMaterial({ map: texLib.walnutMap, roughness: 0.44, metalness: 0.03 }),
        charcoalAlum: new THREE.MeshStandardMaterial({ color: 0x2b323c, roughness: 0.32, metalness: 0.68, envMapIntensity: 0.85 }),
        bronzeAlum: new THREE.MeshStandardMaterial({ color: 0x5c4b3b, roughness: 0.36, metalness: 0.55 }),
        charcoalCab: new THREE.MeshStandardMaterial({ color: 0x1a1c20, roughness: 0.36, metalness: 0.18 }),
        brass: new THREE.MeshStandardMaterial({ color: 0xd4af37, roughness: 0.25, metalness: 0.85 }),
        chrome: new THREE.MeshStandardMaterial({ color: 0xdbe2ea, roughness: 0.18, metalness: 0.88 }),
        glass: new THREE.MeshPhysicalMaterial({
          color: 0xcbd5e1, transparent: true, opacity: 0.24, roughness: 0.06, metalness: 0.15, reflectivity: 0.9, envMapIntensity: 1.25
        }),
        sheerCurtain: new THREE.MeshStandardMaterial({ color: 0xf7f1e3, transparent: true, opacity: 0.88, roughness: 0.92 }),
        botanicalArt: new THREE.MeshStandardMaterial({ map: texLib.botanicalArtTex, roughness: 0.65 }),
        seascapeArt: new THREE.MeshStandardMaterial({ map: texLib.seascapeArtTex, roughness: 0.65 }),
        sunBeamMat,
        studioSoftShadowMat,
        draftingDeskTex,
        tealPath: new THREE.MeshBasicMaterial({ color: 0x14b8a6, transparent: true, opacity: 0.16, depthWrite: false, side: THREE.DoubleSide }),
        aoShadow: (() => {
          const c = document.createElement("canvas"); c.width = 128; c.height = 128;
          const g = c.getContext("2d");
          const rad = g.createRadialGradient(64, 64, 10, 64, 64, 62);
          rad.addColorStop(0, "rgba(20, 16, 12, 0.38)");
          rad.addColorStop(0.65, "rgba(20, 16, 12, 0.12)");
          rad.addColorStop(1, "rgba(20, 16, 12, 0)");
          g.fillStyle = rad; g.fillRect(0, 0, 128, 128);
          return new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false });
        })(),
        boucleMap: texLib.boucleMap,
        tablePlane
      };

      const archGroup = new THREE.Group();
      const furnGroup = new THREE.Group();
      const voxelGroup = new THREE.Group();
      const overlayGroup = new THREE.Group();
      const robotMesh = new THREE.Group();
      const rBody = new THREE.Mesh(new THREE.CylinderGeometry(18, 18, 9.5, 28), new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.22, metalness: 0.25 }));
      rBody.position.y = 4.8; rBody.castShadow = true;
      const rLidar = new THREE.Mesh(new THREE.CylinderGeometry(4.5, 4.5, 3, 20), mats.brass);
      rLidar.position.y = 10.5;
      robotMesh.add(rBody, rLidar);

      scene.add(archGroup, furnGroup, voxelGroup, overlayGroup, robotMesh);

      const raycaster = new THREE.Raycaster();
      const floorPlane = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0);

      return {
        renderer, scene, perspCam, orthoCam, skyDome, skyMat, hemiLight, coolSkyFill, sunLight, roomLights,
        mats, archGroup, furnGroup, voxelGroup, overlayGroup, robotMesh,
        extWallMeshes: [], furnMap: new Map(), raycaster, floorPlane
      };
    }

    function addCleanPocheCap(grp, w, d, cx, yTop, cz, mats) {
      const border = new THREE.Mesh(new THREE.BoxGeometry(w + 2.5, 3.2, d + 2.5), mats.wallCapBorder);
      border.position.set(cx, yTop + 1.6, cz);
      const inner = new THREE.Mesh(new THREE.BoxGeometry(Math.max(2, w - 3), 3.8, Math.max(2, d - 3)), mats.wallCap);
      inner.position.set(cx, yTop + 1.9, cz);
      grp.add(border, inner);
    }

    // Seamless Twin Roman Archway Spine Wall (x0..x1) — Matches Illustration #3 Centerpiece!
    function createTwinRomanArchSpineWall(x0, x1, zPos, height, thick, mats) {
      const grp = new THREE.Group();
      const len = x1 - x0, hw = len / 2;
      const archW = 166;
      const c1 = -132, c2 = 88;
      const r = archW / 2;
      const springY = 148;

      const sh = new THREE.Shape();
      sh.moveTo(-hw, 0);
      sh.lineTo(c1 - r, 0);
      sh.lineTo(c1 - r, springY);
      sh.absarc(c1, springY, r, Math.PI, 0, true);
      sh.lineTo(c1 + r, 0);
      sh.lineTo(c2 - r, 0);
      sh.lineTo(c2 - r, springY);
      sh.absarc(c2, springY, r, Math.PI, 0, true);
      sh.lineTo(c2 + r, 0);
      sh.lineTo(hw, 0);
      sh.lineTo(hw, height);
      sh.lineTo(-hw, height);
      sh.closePath();

      const geo = new THREE.ExtrudeGeometry(sh, { depth: thick, bevelEnabled: false, curveSegments: 28 });
      geo.translate(0, 0, -thick / 2);
      const m = new THREE.Mesh(geo, [mats.wall, mats.archShade]);
      m.position.set((x0 + x1) / 2, 0, zPos);
      m.castShadow = true; m.receiveShadow = true;
      grp.add(m);
      addCleanPocheCap(grp, len, thick, (x0 + x1) / 2, height, zPos, mats);
      return grp;
    }

    function createSageTwinDoorWall(xPos, z0, z1, height, thick, doorH, mats) {
      const grp = new THREE.Group();
      const len = z1 - z0;
      const dW = 102;
      const gA0 = z0 + len * 0.14, gA1 = gA0 + dW;
      const gB0 = z0 + len * 0.56, gB1 = gB0 + dW;

      for (const [s0, s1] of [[z0, gA0], [gA1, gB0], [gB1, z1]]) {
        if (s1 - s0 > 4) {
          const p = new THREE.Mesh(new THREE.BoxGeometry(thick, height, s1 - s0), mats.sageWall);
          p.position.set(xPos, height / 2, (s0 + s1) / 2);
          p.castShadow = true; p.receiveShadow = true;
          grp.add(p);
        }
      }
      for (const [d0, d1] of [[gA0, gA1], [gB0, gB1]]) {
        const lin = new THREE.Mesh(new THREE.BoxGeometry(thick, height - doorH, d1 - d0), mats.sageWall);
        lin.position.set(xPos, doorH + (height - doorH) / 2, (d0 + d1) / 2);
        lin.castShadow = true; lin.receiveShadow = true;
        const jL = new THREE.Mesh(new THREE.BoxGeometry(thick + 6, doorH, 8), mats.whiteTrim);
        jL.position.set(xPos, doorH / 2, d0);
        const jR = jL.clone(); jR.position.set(xPos, doorH / 2, d1);
        const jT = new THREE.Mesh(new THREE.BoxGeometry(thick + 6, 8, d1 - d0 + 16), mats.whiteTrim);
        jT.position.set(xPos, doorH + 2, (d0 + d1) / 2);
        grp.add(lin, jL, jR, jT);
      }
      addCleanPocheCap(grp, thick, len, xPos, height, (z0 + z1) / 2, mats);
      return grp;
    }

    // Helper: Build Volumetric Sheared Golden Sunbeam Prism (Matches Illustration #2!)
    function createVolumetricSunShaft(xTop, yTop, xBot0, xBot1, z0, z1, mat) {
      const grp = new THREE.Group();
      const dxTop = xBot1 - xBot0;
      const verts = new Float32Array([
        // 8 vertices of a slanted light shaft prism
        xTop, yTop, z0,           xTop + dxTop, yTop, z0,
        xTop + dxTop, yTop, z1,   xTop, yTop, z1,
        xBot0, 1.5, z0,           xBot1, 1.5, z0,
        xBot1, 1.5, z1,           xBot0, 1.5, z1
      ]);
      const uvs = new Float32Array([
        0, 0,  1, 0,  1, 0,  0, 0,
        0, 1,  1, 1,  1, 1,  0, 1
      ]);
      const indices = [
        0, 1, 5, 0, 5, 4, // side -Z
        3, 7, 6, 3, 6, 2, // side +Z
        1, 2, 6, 1, 6, 5, // upper beam face
        0, 4, 7, 0, 7, 3  // lower beam face
      ];
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.BufferAttribute(verts, 3));
      geo.setAttribute("uv", new THREE.BufferAttribute(uvs, 2));
      geo.setIndex(indices);
      geo.computeVertexNormals();
      const mesh = new THREE.Mesh(geo, mat);
      grp.add(mesh);

      // Warm Golden Sunlit Floor Patch where the beam lands!
      const patch = new THREE.Mesh(
        new THREE.PlaneGeometry(Math.abs(xBot1 - xBot0), Math.abs(z1 - z0)),
        new THREE.MeshBasicMaterial({ color: 0xfcd34d, transparent: true, opacity: 0.24, depthWrite: false })
      );
      patch.rotation.x = -Math.PI / 2;
      patch.position.set((xBot0 + xBot1) / 2, 1.6, (z0 + z1) / 2);
      grp.add(patch);
      return grp;
    }

    // Helper: Crisp Architectural Teal Clearance & Wardrobe Door-Sweep Floor Diagram (Matches Illustration #2!)
    function createTealClearanceFloorCanvasMesh(rw, rd) {
      const c = document.createElement("canvas");
      c.width = 1024; c.height = 1024;
      const g = c.getContext("2d");
      g.clearRect(0, 0, 1024, 1024);

      const toPxX = x => ((x + rw / 2) / rw) * 1024;
      const toPxZ = z => ((z + rd / 2) / rd) * 1024;

      const drawArrowBand = (x0, z0, x1, z1, arrowAxis) => {
        const px0 = toPxX(x0), pz0 = toPxZ(z0), px1 = toPxX(x1), pz1 = toPxZ(z1);
        g.fillStyle = "rgba(104, 192, 188, 0.42)";
        g.strokeStyle = "rgba(42, 122, 120, 0.72)";
        g.lineWidth = 2.5;
        g.fillRect(px0, pz0, px1 - px0, pz1 - pz0);
        g.strokeRect(px0, pz0, px1 - px0, pz1 - pz0);

        // Crisp Double-Headed Dimension Arrow inside the band
        g.strokeStyle = "rgba(30, 96, 96, 0.85)";
        g.fillStyle = "rgba(30, 96, 96, 0.85)";
        g.lineWidth = 2.4;
        const cx = (px0 + px1) / 2, cz = (pz0 + pz1) / 2;
        if (arrowAxis === "z") {
          const ay0 = pz0 + 18, ay1 = pz1 - 18;
          g.beginPath(); g.moveTo(cx, ay0); g.lineTo(cx, ay1); g.stroke();
          g.beginPath(); g.moveTo(cx, ay0 - 8); g.lineTo(cx - 8, ay0 + 8); g.lineTo(cx + 8, ay0 + 8); g.closePath(); g.fill();
          g.beginPath(); g.moveTo(cx, ay1 + 8); g.lineTo(cx - 8, ay1 - 8); g.lineTo(cx + 8, ay1 - 8); g.closePath(); g.fill();
        } else {
          const ax0 = px0 + 18, ax1 = px1 - 18;
          g.beginPath(); g.moveTo(ax0, cz); g.lineTo(ax1, cz); g.stroke();
          g.beginPath(); g.moveTo(ax0 - 8, cz); g.lineTo(ax0 + 8, cz - 8); g.lineTo(ax0 + 8, cz + 8); g.closePath(); g.fill();
          g.beginPath(); g.moveTo(ax1 + 8, cz); g.lineTo(ax1 - 8, cz - 8); g.lineTo(ax1 - 8, cz + 8); g.closePath(); g.fill();
        }
      };

      // 1) Left Bedside Passage Strip, 2) Front Foot Passage Strip, 3) Right Bedside Passage Strip!
      drawArrowBand(-152, -175, -108, 12, "z");
      drawArrowBand(-152, 12, 72, 58, "x");
      drawArrowBand(42, -175, 84, 12, "z");

      // 4) Translucent Teal Circular Hinged-Wardrobe Door-Sweep Zone + Radial Arrow!
      const wcx = toPxX(132), wcz = toPxZ(-58), wr = (68 / rw) * 1024;
      g.beginPath();
      g.arc(wcx, wcz, wr, 0, Math.PI * 2);
      g.fillStyle = "rgba(104, 192, 188, 0.44)";
      g.fill();
      g.lineWidth = 2.8;
      g.strokeStyle = "rgba(42, 122, 120, 0.78)";
      g.stroke();
      // Diameter arrow across circle
      g.beginPath();
      g.moveTo(wcx - wr * 0.72, wcz + wr * 0.55);
      g.lineTo(wcx + wr * 0.72, wcz - wr * 0.55);
      g.stroke();

      // 5) Dashed Solar Floor-Reach Dimension Line along Left Floor!
      g.save();
      g.setLineDash([10, 8]);
      g.strokeStyle = "rgba(90, 102, 112, 0.72)";
      g.lineWidth = 2.4;
      g.beginPath();
      g.moveTo(toPxX(-195), toPxZ(148));
      g.lineTo(toPxX(155), toPxZ(148));
      g.stroke();
      g.restore();

      const tex = new THREE.CanvasTexture(c);
      tex.encoding = THREE.sRGBEncoding;
      const m = new THREE.Mesh(
        new THREE.PlaneGeometry(rw, rd),
        new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false })
      );
      m.rotation.x = -Math.PI / 2;
      m.position.y = 1.3;
      return m;
    }

    function rebuildSceneGeometry() {
      if (!glEngine) return;
      const { mats, archGroup, furnGroup, voxelGroup, overlayGroup, roomLights } = glEngine;
      while (archGroup.children.length) archGroup.remove(archGroup.children[0]);
      while (furnGroup.children.length) furnGroup.remove(furnGroup.children[0]);
      while (voxelGroup.children.length) voxelGroup.remove(voxelGroup.children[0]);
      while (overlayGroup.children.length) overlayGroup.remove(overlayGroup.children[0]);
      glEngine.extWallMeshes = [];
      glEngine.furnMap.clear();

      const rw = state.room.w, rd = state.room.d, rh = state.room.h;
      const hw = rw / 2, hd = rd / 2;
      const scen = state.activeScenario || "penthouse";

      // ======================================================================
      // SCENE B — ILLUSTRATION #1 (image_bb17a9.png):
      // WOODEN DOLLHOUSE CUTAWAY LOFT ON ARCHITECT'S DRAFTING TABLE!
      // ======================================================================
      if (!state.isMultiRoom && (scen === "studio" || scen === "atelier")) {
        // Soft Ground Shadow on Architect's Wooden Drafting Table
        const deskShadow = new THREE.Mesh(new THREE.PlaneGeometry(rw * 2.1, rd * 2.1), mats.studioSoftShadowMat);
        deskShadow.rotation.x = -Math.PI / 2;
        deskShadow.position.set(-35, -7.4, 28);
        archGroup.add(deskShadow);

        // Architect's Drafting Desk Props around the Dollhouse (Swatches, Cutting Mat, Ruler, Chisel, Pencil!)
        const swatchMint = new THREE.Mesh(getRoundedBoxGeo(165, 2.5, 125, 1), mats.dollhouseMint);
        swatchMint.position.set(-hw - 175, -6, 35); swatchMint.rotation.y = 0.14;
        const swatchCream = new THREE.Mesh(getRoundedBoxGeo(155, 2.2, 115, 1), new THREE.MeshStandardMaterial({ color: 0xe6dac2, roughness: 0.85 }));
        swatchCream.position.set(-hw - 145, -7, 95); swatchCream.rotation.y = -0.08;
        const cutMat = new THREE.Mesh(getRoundedBoxGeo(290, 2.5, 220, 2), new THREE.MeshStandardMaterial({ color: 0x6b727a, roughness: 0.85 }));
        cutMat.position.set(hw + 185, -6.5, -25); cutMat.rotation.y = 0.04;
        const paper = new THREE.Mesh(getRoundedBoxGeo(195, 2.5, 140, 1), mats.whiteTrim);
        paper.position.set(hw + 165, -4.8, -35);
        const chiselHnd = new THREE.Mesh(new THREE.CylinderGeometry(7, 6, 78, 16), mats.honeyWood);
        chiselHnd.rotation.z = Math.PI / 2; chiselHnd.position.set(hw + 210, 0, -35);
        const pencil = new THREE.Mesh(new THREE.CylinderGeometry(2.8, 2.8, 135, 12), mats.walnut);
        pencil.rotation.z = Math.PI / 2; pencil.rotation.y = 0.08; pencil.position.set(hw + 155, -2, 22);
        archGroup.add(swatchMint, swatchCream, cutMat, paper, chiselHnd, pencil);

        // Thick Layered Birch-Plywood Stepped Base Plinth!
        const plinthLow = new THREE.Mesh(getRoundedBoxGeo(rw + 28, 10, rd + 28, 2), mats.birchPly);
        plinthLow.position.set(0, -11, 0); plinthLow.castShadow = true; plinthLow.receiveShadow = true;
        const plinthMid = new THREE.Mesh(getRoundedBoxGeo(rw + 18, 9, rd + 18, 1.5), mats.honeyWood);
        plinthMid.position.set(0, -3.5, 0); plinthMid.receiveShadow = true;
        const floorOak = new THREE.Mesh(new THREE.BoxGeometry(rw, 5, rd), mats.birchLight);
        floorOak.position.set(0, -1.5, 0); floorOak.receiveShadow = true;
        archGroup.add(plinthLow, plinthMid, floorOak);

        // Left-Back Wall (x = -hw): Birch Outer Backing + Powder-Blue Front Inner Panel + Birch Loft Backing!
        const wLeftOuter = new THREE.Mesh(getRoundedBoxGeo(14, rh, rd + 14, 1.5), mats.birchPly);
        wLeftOuter.position.set(-hw - 7, rh / 2 - 2, -7); wLeftOuter.castShadow = true; wLeftOuter.receiveShadow = true;
        const wLeftBlue = new THREE.Mesh(new THREE.BoxGeometry(3, rh - 6, rd * 0.68), mats.dollhouseBlue);
        wLeftBlue.position.set(-hw + 1, (rh - 6) / 2, rd * 0.16); wLeftBlue.receiveShadow = true;
        archGroup.add(wLeftOuter, wLeftBlue);

        // Right-Back Wall (z = -hd) with Large 6-Pane Warm-Oak Window on Right Half + Sage-Mint Inner Finish!
        // Build window opening via 4 framed segments (x = +18..+152, y = 78..248)
        const winX0 = 18, winX1 = 152, winY0 = 76, winY1 = 246;
        const addRightWallSeg = (sx0, sx1, sy0, sy1) => {
          const sw = sx1 - sx0, sh = sy1 - sy0;
          if (sw <= 1 || sh <= 1) return;
          const seg = new THREE.Mesh(new THREE.BoxGeometry(sw, sh, 14), mats.birchPly);
          seg.position.set((sx0 + sx1) / 2, (sy0 + sy1) / 2, -hd - 7);
          seg.castShadow = true; seg.receiveShadow = true;
          const mintIn = new THREE.Mesh(new THREE.BoxGeometry(sw - 1, sh - 2, 2.5), mats.dollhouseMint);
          mintIn.position.set((sx0 + sx1) / 2, (sy0 + sy1) / 2, -hd + 0.8);
          mintIn.receiveShadow = true;
          archGroup.add(seg, mintIn);
        };
        addRightWallSeg(-hw - 14, winX0, 0, rh);
        addRightWallSeg(winX1, hw, 0, rh);
        addRightWallSeg(winX0, winX1, 0, winY0);
        addRightWallSeg(winX0, winX1, winY1, rh);

        // 6-Pane Wooden Window Frame & Mullions (2 cols × 3 rows — casts crisp winter window-grid sunbeams!)
        const wGlass = new THREE.Mesh(new THREE.BoxGeometry(winX1 - winX0, winY1 - winY0, 2.5), mats.glass);
        wGlass.position.set((winX0 + winX1) / 2, (winY0 + winY1) / 2, -hd - 5);
        archGroup.add(wGlass);
        for (const mx of [winX0 + 3, (winX0 + winX1) / 2, winX1 - 3]) {
          const vm = new THREE.Mesh(new THREE.BoxGeometry(6, winY1 - winY0 + 4, 15), mats.birchPly);
          vm.position.set(mx, (winY0 + winY1) / 2, -hd - 6);
          vm.castShadow = true;
          archGroup.add(vm);
        }
        for (const my of [winY0 + 3, winY0 + (winY1 - winY0) * 0.34, winY0 + (winY1 - winY0) * 0.67, winY1 - 3]) {
          const hm = new THREE.Mesh(new THREE.BoxGeometry(winX1 - winX0 + 6, 6, 16), mats.birchPly);
          hm.position.set((winX0 + winX1) / 2, my, -hd - 6);
          hm.castShadow = true;
          archGroup.add(hm);
        }

        // Upper Enclosed Birch Loft Cubby + Sage-Mint Guard Panel + Partition Wall + Stepped Birch Storage Stairs!
        const partWall = new THREE.Mesh(getRoundedBoxGeo(11, rh - 4, 158, 1), mats.birchLight);
        partWall.position.set(-42, (rh - 4) / 2, -hd + 79);
        partWall.castShadow = true; partWall.receiveShadow = true;
        const loftFloor = new THREE.Mesh(new THREE.BoxGeometry(152, 10, 125), mats.birchPly);
        loftFloor.position.set(-118, 192, -hd + 62);
        const loftMintGuard = new THREE.Mesh(getRoundedBoxGeo(96, 86, 9, 1.5), mats.dollhouseMint);
        loftMintGuard.position.set(-90, 240, -hd + 122);
        loftMintGuard.castShadow = true; loftMintGuard.receiveShadow = true;
        archGroup.add(partWall, loftFloor, loftMintGuard);

        // 6 Stepped Birch Storage-Cabinet Stairs with Mint Side Riser Panel!
        const stairData = [
          [-162, -135, 168], [-162, -98, 138], [-128, -98, 112],
          [-102, -62, 84], [-102, -26, 56], [-102, 10, 28]
        ];
        stairData.forEach(([sx, sz, sh], idx) => {
          const stBox = new THREE.Mesh(getRoundedBoxGeo(54, sh, 36, 1.5), mats.birchPly);
          stBox.position.set(sx, sh / 2, sz);
          stBox.castShadow = true; stBox.receiveShadow = true;
          archGroup.add(stBox);
          if (idx >= 3) {
            const mintSide = new THREE.Mesh(new THREE.BoxGeometry(2.5, sh - 6, 34), mats.dollhouseMint);
            mintSide.position.set(sx + 27.5, (sh - 6) / 2, sz);
            archGroup.add(mintSide);
          }
        });

        // 2 Floating Birch Wall Shelves on Partition Wall (+X face) packed with Miniature Colorful Toy Voxel Figurines!
        for (const [sy, cols] of [[142, [0xef4444, 0x3b82f6, 0xf59e0b, 0x10b981, 0x8b5cf6]], [176, [0x2563eb, 0xfbbf24, 0xec4899, 0x14b8a6]]]) {
          const shf = new THREE.Mesh(getRoundedBoxGeo(22, 4.5, 102, 1), mats.birchPly);
          shf.position.set(-26, sy, -hd + 98);
          shf.castShadow = true; shf.receiveShadow = true;
          archGroup.add(shf);
          cols.forEach((hex, ci) => {
            const toy = new THREE.Mesh(
              getRoundedBoxGeo(11, 13 + (ci % 3) * 4, 12, 2),
              new THREE.MeshStandardMaterial({ color: hex, roughness: 0.35 })
            );
            toy.position.set(-24, sy + 9, -hd + 60 + ci * 19);
            toy.castShadow = true;
            archGroup.add(toy);
          });
        }
      }
      // ======================================================================
      // SCENE C — ILLUSTRATION #2 (image_bb17e7.png):
      // VOLUMETRIC SUMMER/WINTER SUNBEAMS + TEAL CLEARANCE & DOOR-SWEEP + EXPLODED VOXEL SHELF!
      // ======================================================================
      else if (!state.isMultiRoom) {
        const softShad = new THREE.Mesh(new THREE.PlaneGeometry(rw * 1.65, rd * 1.65), mats.studioSoftShadowMat);
        softShad.rotation.x = -Math.PI / 2;
        softShad.position.set(22, -7.2, 18);
        archGroup.add(softShad);

        // Crisp Light-Oak Floor Slab + White Cutaway Rim
        const floorSlab = new THREE.Mesh(new THREE.BoxGeometry(rw, 14, rd), mats.lightOak);
        floorSlab.position.set(0, -7, 0); floorSlab.receiveShadow = true;
        const slabRimX = new THREE.Mesh(new THREE.BoxGeometry(rw + 4, 14.5, 6), mats.pureWhiteWall);
        slabRimX.position.set(0, -7, hd);
        const slabRimZ = new THREE.Mesh(new THREE.BoxGeometry(6, 14.5, rd + 4), mats.pureWhiteWall);
        slabRimZ.position.set(hw, -7, 0);
        archGroup.add(floorSlab, slabRimX, slabRimZ);

        // Right-Back Pure White Cutaway Wall (z = -hd)
        const wBack = new THREE.Mesh(new THREE.BoxGeometry(rw + 18, rh, 18), mats.pureWhiteWall);
        wBack.position.set(-9, rh / 2, -hd - 9);
        wBack.castShadow = true; wBack.receiveShadow = true;
        archGroup.add(wBack);
        addCleanPocheCap(archGroup, rw + 18, 18, -9, rh, -hd - 9, mats);

        // Left-Back Window Wall (x = -hw) with Large Recessed Double Window (z = -65..+145, y = 42..242)!
        const wz0 = -65, wz1 = 145, wy0 = 42, wy1 = 242;
        const addLeftSeg = (z0, z1, y0, y1) => {
          const sl = z1 - z0, sh = y1 - y0;
          if (sl <= 1 || sh <= 1) return;
          const m = new THREE.Mesh(new THREE.BoxGeometry(18, sh, sl), mats.pureWhiteWall);
          m.position.set(-hw - 9, (y0 + y1) / 2, (z0 + z1) / 2);
          m.castShadow = true; m.receiveShadow = true;
          archGroup.add(m);
        };
        addLeftSeg(-hd - 18, wz0, 0, rh);
        addLeftSeg(wz1, hd, 0, rh);
        addLeftSeg(wz0, wz1, 0, wy0);
        addLeftSeg(wz0, wz1, wy1, rh);
        addCleanPocheCap(archGroup, 18, rd + 18, -hw - 9, rh, -9, mats);

        const winGlass = new THREE.Mesh(new THREE.BoxGeometry(3, wy1 - wy0, wz1 - wz0), mats.glass);
        winGlass.position.set(-hw - 9, (wy0 + wy1) / 2, (wz0 + wz1) / 2);
        const winMidBar = new THREE.Mesh(new THREE.BoxGeometry(12, wy1 - wy0, 6), mats.pureWhiteWall);
        winMidBar.position.set(-hw - 9, (wy0 + wy1) / 2, (wz0 + wz1) / 2);
        archGroup.add(winGlass, winMidBar);

        // 1) Translucent Teal Floor Clearance Bands + Wardrobe Circular Door-Sweep Overlay!
        overlayGroup.add(createTealClearanceFloorCanvasMesh(rw, rd));

        // 2) TWO Glowing Translucent Volumetric Golden Sunbeam Shafts (Steep Summer 76° + Shallow Winter 29°)!
        const summerShaft = createVolumetricSunShaft(-hw - 115, rh + 125, -hw + 8, -28, wz0 + 8, wz1 - 8, mats.sunBeamMat);
        const winterShaft = createVolumetricSunShaft(-hw - 265, rh + 65, -75, 165, wz0 + 12, wz1 - 4, mats.sunBeamMat);
        overlayGroup.add(summerShaft, winterShaft);

        // 3) Upper Corner Floating Wooden L-Shelves + Pastel Bevelled Voxels + Exploded Upper-Right Callout!
        const buildCornerVoxelAssembly = (ox, oy, oz, explode = 0) => {
          const cg = new THREE.Group();
          const s1 = new THREE.Mesh(getRoundedBoxGeo(82, 4.5, 28, 1), mats.lightOak);
          s1.position.set(41 + explode * 6, 0, 14);
          const s2 = new THREE.Mesh(getRoundedBoxGeo(28, 4.5, 82, 1), mats.lightOak);
          s2.position.set(14, 0, 41 + explode * 6);
          const s3 = new THREE.Mesh(getRoundedBoxGeo(54, 4.5, 26, 1), mats.lightOak);
          s3.position.set(34, 28 + explode * 8, 13);
          const fin1 = new THREE.Mesh(getRoundedBoxGeo(4, 26, 24, 0.8), new THREE.MeshStandardMaterial({ color: 0x6b7fa8, roughness: 0.5 }));
          fin1.position.set(34, 14, 14 + explode * 5);
          cg.add(s1, s2, s3, fin1);

          const cubes = [
            [18, 44 + explode * 18, 18, 0x72b5cf], // Sky-blue top cube
            [18, 16 + explode * 6, 56 + explode * 14, 0xdf7f67], // Coral-red left cube
            [52 + explode * 14, 44 + explode * 16, 16, 0xb38ec4], // Soft lilac cube
            [62 + explode * 16, 16 + explode * 6, 18, 0x98cda8]  // Mint-green right cube
          ];
          for (const [cx, cy, cz, col] of cubes) {
            const cb = new THREE.Mesh(
              getRoundedBoxGeo(25, 25, 25, 2.5),
              new THREE.MeshStandardMaterial({ color: col, roughness: 0.42 })
            );
            cb.position.set(cx, cy, cz);
            cb.castShadow = true; cb.receiveShadow = true;
            cg.add(cb);
          }
          if (explode > 0) {
            const ghost = new THREE.Mesh(
              new THREE.BoxGeometry(28, 28, 28),
              new THREE.MeshBasicMaterial({ color: 0x94a3b8, wireframe: true, transparent: true, opacity: 0.45 })
            );
            ghost.position.set(108, 14, 18);
            cg.add(ghost);
          }
          cg.position.set(ox, oy, oz);
          return cg;
        };

        archGroup.add(buildCornerVoxelAssembly(-hw + 2, 182, -hd + 2, 0));
        archGroup.add(buildCornerVoxelAssembly(55, 252, -hd - 105, 1.0));

        // Dashed Projection Leader Lines connecting Corner Shelf to Floating Exploded Callout!
        const dashMat = new THREE.LineDashedMaterial({ color: 0x64748b, dashSize: 8, gapSize: 6 });
        for (const dy of [0, 38]) {
          const pts = [new THREE.Vector3(-hw + 45, 190 + dy, -hd + 25), new THREE.Vector3(65, 260 + dy, -hd - 95)];
          const lGeo = new THREE.BufferGeometry().setFromPoints(pts);
          const ln = new THREE.Line(lGeo, dashMat);
          ln.computeLineDistances();
          overlayGroup.add(ln);
        }
      }
      // ======================================================================
      // SCENE A — ILLUSTRATION #3 (image_bb181e.png):
      // 6-ROOM LUXURY SKY PENTHOUSE CUTAWAY MASTERPLAN!
      // ======================================================================
      else {
        const zones = getPenthouseZones(rw, rd);
        const wThick = 20;

        // Ultra-Soft Diffused Studio Ground Shadow (Extends softly rightwards — ZERO harsh zebra stripes!)
        const softShad = new THREE.Mesh(new THREE.PlaneGeometry(rw * 1.48, rd * 1.55), mats.studioSoftShadowMat);
        softShad.rotation.x = -Math.PI / 2;
        softShad.position.set(145, -7.2, -35);
        archGroup.add(softShad);

        zones.forEach((z, idx) => {
          const zw = z.x1 - z.x0, zd = z.z1 - z.z0;
          const zcx = (z.x0 + z.x1) / 2, zcz = (z.z0 + z.z1) / 2;
          if (z.isOutdoor) {
            const terY = 180;
            const plinth = new THREE.Mesh(new THREE.BoxGeometry(zw, terY - 6, zd), mats.wall);
            plinth.position.set(zcx, (terY - 6) / 2 - 4, zcz);
            plinth.castShadow = false; plinth.receiveShadow = true;
            const deck = new THREE.Mesh(new THREE.BoxGeometry(zw, 10, zd), mats.travertine);
            deck.position.set(zcx, terY - 5, zcz);
            deck.receiveShadow = true;
            archGroup.add(plinth, deck);
            return;
          }
          const fMat = (z.floorMat === "marble") ? mats.marble : mats.oak;
          const floorMesh = new THREE.Mesh(new THREE.BoxGeometry(zw, 12, zd), fMat);
          floorMesh.position.set(zcx, -6, zcz);
          floorMesh.receiveShadow = true;
          archGroup.add(floorMesh);

          if (idx === 0 && roomLights[0]) roomLights[0].position.set(-400, rh - 40, 120);
          if (idx === 4 && roomLights[1]) roomLights[1].position.set(580, rh - 40, -240);

          if (state.showFullCeiling || state.camera.view === "walk") {
            const ceilMesh = new THREE.Mesh(new THREE.BoxGeometry(zw, 8, zd), mats.wallCap);
            ceilMesh.position.set(zcx, rh + 4, zcz);
            archGroup.add(ceilMesh);
          }
        });

        const rimSlab = new THREE.Mesh(new THREE.BoxGeometry(rw, 11, 6), mats.honeyWood);
        rimSlab.position.set(0, -5.5, hd + 1);
        archGroup.add(rimSlab);

        const xCoreL = -285;
        const xRight = Math.round(rw * 0.19); // +334
        const zSpine = -42;
        const zKitBack = -245;
        const zBalc = hd - 145; // +435
        const doorH = Math.min(rh - 55, 235);

        // A. BACK-LEFT EXTERIOR WALL (x = -hw): Stone Pier + 8 Honey-Oak Window Mullions (Cast Golden Stripes Inside!) + Sheer Curtains
        const pierFL = new THREE.Mesh(new THREE.BoxGeometry(wThick + 6, rh, 42), mats.concrete);
        pierFL.position.set(-hw, rh / 2, hd - 18);
        pierFL.castShadow = true; pierFL.receiveShadow = true;
        const midPierW = new THREE.Mesh(new THREE.BoxGeometry(wThick + 2, rh, 44), mats.wall);
        midPierW.position.set(-hw + 2, rh / 2, -162);
        midPierW.castShadow = true; midPierW.receiveShadow = true;
        archGroup.add(pierFL, midPierW);
        addCleanPocheCap(archGroup, wThick + 6, 42, -hw, rh, hd - 18, mats);

        const winBeamW = new THREE.Mesh(new THREE.BoxGeometry(wThick, 16, rd), mats.wall);
        winBeamW.position.set(-hw, rh - 8, 0);
        const glassW = new THREE.Mesh(new THREE.BoxGeometry(3.5, rh - 18, rd - 44), mats.glass);
        glassW.position.set(-hw, (rh - 18) / 2, -10);
        archGroup.add(winBeamW, glassW);
        addCleanPocheCap(archGroup, wThick, rd, -hw, rh, 0, mats);

        for (const bz of [-555, -455, -355, -255, -55, 85, 225, 365, 505]) {
          const mul = new THREE.Mesh(new THREE.BoxGeometry(11, rh - 16, 7.5), mats.honeyWood);
          mul.position.set(-hw, (rh - 16) / 2, bz);
          mul.castShadow = true; // Casts golden window stripes across Herringbone Living Floor!
          archGroup.add(mul);
        }
        for (const cz of [-542, -202, -120, 522]) {
          for (let f = -1; f <= 1; f++) {
            const cur = new THREE.Mesh(new THREE.CylinderGeometry(8.5, 9.5, rh - 18, 12), mats.sheerCurtain);
            cur.position.set(-hw + 15, (rh - 18) / 2, cz + f * 9);
            cur.castShadow = true;
            archGroup.add(cur);
          }
        }

        // B. FRONT-LEFT 3 BRONZE GLASS BAYS + CONCRETE L-FIN PIER + POCKET GARDEN BALCONY
        const flLen = 405;
        const flGlass = new THREE.Mesh(new THREE.BoxGeometry(flLen, rh - 14, 3.5), mats.glass);
        flGlass.position.set(-hw + 20 + flLen / 2, (rh - 14) / 2, hd);
        const flTop = new THREE.Mesh(new THREE.BoxGeometry(flLen + 10, 9, 12), mats.bronzeAlum);
        flTop.position.set(-hw + 20 + flLen / 2, rh - 4.5, hd);
        archGroup.add(flGlass, flTop);
        for (let bi = 0; bi <= 3; bi++) {
          const bx = -hw + 22 + (flLen / 3) * bi;
          const post = new THREE.Mesh(new THREE.BoxGeometry(7, rh, 11), mats.bronzeAlum);
          post.position.set(bx, rh / 2, hd);
          archGroup.add(post);
        }

        const finMain = new THREE.Mesh(new THREE.BoxGeometry(92, rh, 28), mats.concrete);
        finMain.position.set(xRight - 38, rh / 2, hd - 58);
        finMain.castShadow = true; finMain.receiveShadow = true;
        const finWing = new THREE.Mesh(new THREE.BoxGeometry(30, rh, 96), mats.concrete);
        finWing.position.set(xRight - 8, rh / 2, hd - 20);
        finWing.castShadow = true; finWing.receiveShadow = true;
        archGroup.add(finMain, finWing);
        addCleanPocheCap(archGroup, 92, 28, xRight - 38, rh, hd - 58, mats);
        addCleanPocheCap(archGroup, 30, 96, xRight - 8, rh, hd - 20, mats);

        const pbW = hw - xRight;
        const paraFront = new THREE.Mesh(new THREE.BoxGeometry(pbW + 14, 58, 24), mats.concrete);
        paraFront.position.set(xRight + pbW / 2, 29, hd);
        paraFront.receiveShadow = true;
        const paraTurn = new THREE.Mesh(new THREE.BoxGeometry(24, 58, 150), mats.concrete);
        paraTurn.position.set(hw, 29, hd - 75);
        const pbGlass = new THREE.Mesh(new THREE.BoxGeometry(pbW - 22, 68, 3.5), mats.glass);
        pbGlass.position.set(xRight + pbW / 2 - 4, 58 + 34, hd);
        const pbCap = new THREE.Mesh(new THREE.BoxGeometry(pbW - 18, 5, 8), mats.charcoalAlum);
        pbCap.position.set(xRight + pbW / 2 - 4, 127, hd);
        archGroup.add(paraFront, paraTurn, pbGlass, pbCap);
        for (let bi = 0; bi <= 3; bi++) {
          const px = xRight + 16 + ((pbW - 36) / 3) * bi;
          const gp = new THREE.Mesh(new THREE.BoxGeometry(5.5, 70, 8), mats.charcoalAlum);
          gp.position.set(px, 58 + 35, hd);
          archGroup.add(gp);
        }
        const pbCushion = new THREE.MeshStandardMaterial({ color: 0xe7e1d6, roughness: 0.85 });
        const pbChair1 = new THREE.Mesh(getRoundedBoxGeo(56, 46, 54, 5), pbCushion);
        pbChair1.position.set(xRight + 108, 23, hd - 64); pbChair1.castShadow = true;
        const pbChair2 = pbChair1.clone();
        pbChair2.position.set(xRight + 315, 23, hd - 62);
        const pbTbl = new THREE.Mesh(new THREE.CylinderGeometry(21, 21, 34, 20), mats.walnut);
        pbTbl.position.set(xRight + 212, 17, hd - 64); pbTbl.castShadow = true;
        const potDark = new THREE.MeshStandardMaterial({ color: 0x4b4640, roughness: 0.7 });
        const pbPlantL = createBotanicalPlantGroup(18, 92, potDark, 0x2d5a27, mats.walnut);
        pbPlantL.position.set(xRight + 42, 0, hd - 55);
        const pbPlantR = createBotanicalPlantGroup(20, 98, potDark, 0x3b6e3c, mats.walnut);
        pbPlantR.position.set(xRight + 395, 0, hd - 52);
        archGroup.add(pbChair1, pbChair2, pbTbl, pbPlantL, pbPlantR);

        // C. FRONT-RIGHT 8-BAY CHARCOAL CURTAIN WALL (castShadow=false so studio floor stays silky smooth!)
        const cwLen = zBalc - (-hd);
        const cwMidZ = (-hd + zBalc) / 2;
        const cwGlass = new THREE.Mesh(new THREE.BoxGeometry(4, rh - 14, cwLen), mats.glass);
        cwGlass.position.set(hw, (rh - 14) / 2, cwMidZ);
        const cwTop = new THREE.Mesh(new THREE.BoxGeometry(20, 14, cwLen + 10), mats.charcoalAlum);
        cwTop.position.set(hw, rh - 7, cwMidZ);
        const cwTransom = new THREE.Mesh(new THREE.BoxGeometry(13, 7, cwLen), mats.charcoalAlum);
        cwTransom.position.set(hw, rh - 74, cwMidZ);
        const cwSill = new THREE.Mesh(new THREE.BoxGeometry(16, 12, cwLen), mats.charcoalAlum);
        cwSill.position.set(hw, 6, cwMidZ);
        archGroup.add(cwGlass, cwTop, cwTransom, cwSill);
        addCleanPocheCap(archGroup, 20, cwLen + 10, hw, rh, cwMidZ, mats);
        for (let bi = 0; bi <= 8; bi++) {
          const mz = -hd + (cwLen / 8) * bi;
          const mul = new THREE.Mesh(new THREE.BoxGeometry(15, rh, 8.5), mats.charcoalAlum);
          mul.position.set(hw, rh / 2, mz);
          mul.castShadow = false;
          archGroup.add(mul);
        }

        // D. BACK WALLS + MASTER WAINSCOT + VEINED MARBLE SHOWER + ELEVATED SKY TERRACE
        const wBackLeftLen = xRight - (-hw);
        const wBackLeft = new THREE.Mesh(new THREE.BoxGeometry(wBackLeftLen, rh, wThick), mats.wall);
        wBackLeft.position.set((-hw + xRight) / 2, rh / 2, -hd);
        wBackLeft.receiveShadow = true;
        archGroup.add(wBackLeft);
        addCleanPocheCap(archGroup, wBackLeftLen, wThick, (-hw + xRight) / 2, rh, -hd, mats);

        const wMasLen = hw - xRight;
        const wMas = new THREE.Mesh(new THREE.BoxGeometry(wMasLen, rh, wThick), mats.skyBlueWall);
        wMas.position.set((xRight + hw) / 2, rh / 2, -hd);
        wMas.receiveShadow = true;
        archGroup.add(wMas);
        addCleanPocheCap(archGroup, wMasLen, wThick, (xRight + hw) / 2, rh, -hd, mats);

        for (const wxCenter of [412, 535, 668]) {
          const pw = wxCenter === 535 ? 132 : 82;
          const topB = new THREE.Mesh(new THREE.BoxGeometry(pw, 3.5, 3.5), mats.skyBlueMolding);
          topB.position.set(wxCenter, 255, -hd + 11.5);
          const botB = topB.clone(); botB.position.set(wxCenter, 55, -hd + 11.5);
          const lB = new THREE.Mesh(new THREE.BoxGeometry(3.5, 200, 3.5), mats.skyBlueMolding);
          lB.position.set(wxCenter - pw / 2, 155, -hd + 11.5);
          const rB = lB.clone(); rB.position.set(wxCenter + pw / 2, 155, -hd + 11.5);
          archGroup.add(topB, botB, lB, rB);
        }
        const seaFrame = new THREE.Mesh(new THREE.BoxGeometry(116, 74, 4), mats.walnut);
        seaFrame.position.set(535, 188, -hd + 13);
        const seaMat = new THREE.Mesh(new THREE.BoxGeometry(108, 66, 4.6), mats.whiteTrim);
        seaMat.position.set(535, 188, -hd + 13);
        const seaArt = new THREE.Mesh(new THREE.BoxGeometry(92, 50, 5.2), mats.seascapeArt);
        seaArt.position.set(535, 188, -hd + 13);
        archGroup.add(seaFrame, seaMat, seaArt);

        const showerMarble = new THREE.Mesh(new THREE.BoxGeometry(16, rh - 6, 220), mats.marble);
        showerMarble.position.set(748, (rh - 6) / 2, -hd + 114);
        showerMarble.receiveShadow = true;
        const showerGlass = new THREE.Mesh(new THREE.BoxGeometry(126, rh - 24, 3.5), mats.glass);
        showerGlass.position.set(814, (rh - 24) / 2, -hd + 222);
        const sArm = new THREE.Mesh(new THREE.BoxGeometry(28, 3, 3), mats.chrome);
        sArm.position.set(766, 228, -hd + 105);
        const sHead = new THREE.Mesh(new THREE.CylinderGeometry(13, 13, 2.5, 20), mats.chrome);
        sHead.position.set(776, 224, -hd + 105);
        archGroup.add(showerMarble, showerGlass, sArm, sHead);
        addCleanPocheCap(archGroup, 16, 220, 748, rh - 6, -hd + 114, mats);

        const terY = 180, tz0 = -hd - 460, tz1 = -hd, tx0 = -310, tx1 = 340;
        const gBack = new THREE.Mesh(new THREE.BoxGeometry(tx1 - tx0, 106, 3.5), mats.glass);
        gBack.position.set((tx0 + tx1) / 2, terY + 53, tz0);
        const gBackCap = new THREE.Mesh(new THREE.BoxGeometry(tx1 - tx0 + 4, 4.5, 6.5), mats.charcoalAlum);
        gBackCap.position.set((tx0 + tx1) / 2, terY + 107, tz0);
        const gLeft = new THREE.Mesh(new THREE.BoxGeometry(3.5, 106, tz1 - tz0), mats.glass);
        gLeft.position.set(tx0, terY + 53, (tz0 + tz1) / 2);
        const gLeftCap = new THREE.Mesh(new THREE.BoxGeometry(6.5, 4.5, tz1 - tz0), mats.charcoalAlum);
        gLeftCap.position.set(tx0, terY + 107, (tz0 + tz1) / 2);
        const gRight = new THREE.Mesh(new THREE.BoxGeometry(3.5, 106, tz1 - tz0), mats.glass);
        gRight.position.set(tx1, terY + 53, (tz0 + tz1) / 2);
        const gRightCap = new THREE.Mesh(new THREE.BoxGeometry(6.5, 4.5, tz1 - tz0), mats.charcoalAlum);
        gRightCap.position.set(tx1, terY + 107, (tz0 + tz1) / 2);
        archGroup.add(gBack, gBackCap, gLeft, gLeftCap, gRight, gRightCap);

        const terPotCream = new THREE.MeshStandardMaterial({ color: 0xdfd5c5, roughness: 0.7 });
        for (const [epx, epz, eph] of [[-275, -830, 108], [-45, -990, 112], [295, -625, 118]]) {
          const ep = createBotanicalPlantGroup(17, eph, terPotCream, 0x3b7032, mats.walnut);
          ep.position.set(epx, terY, epz);
          archGroup.add(ep);
        }

        // E. SEAMLESS TWIN ROMAN ARCHWAY SPINE WALL (xCoreL..xRight) + RECESSED DARK CHEF KITCHEN!
        archGroup.add(createTwinRomanArchSpineWall(xCoreL, xRight, zSpine, rh, 18, mats));

        const kLeft = new THREE.Mesh(new THREE.BoxGeometry(18, rh, zSpine - zKitBack), mats.wall);
        kLeft.position.set(xCoreL, rh / 2, (zKitBack + zSpine) / 2);
        kLeft.castShadow = true; kLeft.receiveShadow = true;
        const kBack = new THREE.Mesh(new THREE.BoxGeometry(xRight - xCoreL, rh, 18), mats.wall);
        kBack.position.set((xCoreL + xRight) / 2, rh / 2, zKitBack);
        kBack.castShadow = true; kBack.receiveShadow = true;
        // Clean Architectural Kitchen Soffit/Ceiling so NO dark box sticks up into the upper gallery!
        const kCeil = new THREE.Mesh(new THREE.BoxGeometry(135 - xCoreL, 8, zSpine - zKitBack), mats.wall);
        kCeil.position.set((xCoreL + 135) / 2, rh - 24, (zKitBack + zSpine) / 2);
        const galDiv = new THREE.Mesh(new THREE.BoxGeometry(18, rh, zKitBack - (-hd)), mats.wall);
        galDiv.position.set(-285, rh / 2, (-hd + zKitBack) / 2);
        galDiv.receiveShadow = true;
        archGroup.add(kLeft, kBack, kCeil, galDiv);
        addCleanPocheCap(archGroup, 18, zSpine - zKitBack, xCoreL, rh, (zKitBack + zSpine) / 2, mats);
        addCleanPocheCap(archGroup, xRight - xCoreL, 18, (xCoreL + xRight) / 2, rh, zKitBack, mats);
        addCleanPocheCap(archGroup, 18, zKitBack - (-hd), -285, rh, (-hd + zKitBack) / 2, mats);

        // Recessed Matte-Black Double Oven Tower & Veined White Calacatta Marble Backsplash inside Twin Arches!
        const kTower = new THREE.Mesh(new THREE.BoxGeometry(142, 245, 58), mats.charcoalCab);
        kTower.position.set(xCoreL + 86, 122.5, zKitBack + 42);
        const ovenGlassMat = new THREE.MeshStandardMaterial({ color: 0x0b0d10, roughness: 0.08, metalness: 0.5 });
        for (const oy of [86, 146]) {
          const ov = new THREE.Mesh(new THREE.BoxGeometry(66, 48, 3), ovenGlassMat);
          ov.position.set(xCoreL + 95, oy, zKitBack + 72);
          const hnd = new THREE.Mesh(new THREE.BoxGeometry(54, 2.5, 4), mats.chrome);
          hnd.position.set(xCoreL + 95, oy + 18, zKitBack + 74);
          archGroup.add(ov, hnd);
        }
        const kCounter = new THREE.Mesh(new THREE.BoxGeometry(245, 90, 58), mats.charcoalCab);
        kCounter.position.set(12, 45, zKitBack + 42);
        const kSplash = new THREE.Mesh(new THREE.BoxGeometry(245, 118, 6), mats.marble);
        kSplash.position.set(12, 148, zKitBack + 14);
        archGroup.add(kTower, kCounter, kSplash);

        // Powder-Blue Vestibule Anteroom (x = 135..xRight, z = zKitBack..zSpine) + Master Suite Left Wall
        const vestL = new THREE.Mesh(new THREE.BoxGeometry(18, rh, zSpine - zKitBack), mats.skyBlueWall);
        vestL.position.set(135, rh / 2, (zKitBack + zSpine) / 2);
        const vestLiner = new THREE.Mesh(new THREE.BoxGeometry(xRight - 135, rh - 4, 4), mats.skyBlueWall);
        vestLiner.position.set((135 + xRight) / 2, (rh - 4) / 2, zKitBack + 11);
        archGroup.add(vestL, vestLiner);
        addCleanPocheCap(archGroup, 18, zSpine - zKitBack, 135, rh, (zKitBack + zSpine) / 2, mats);

        const mDoor0 = -495, mDoor1 = -395;
        const mSeg1 = new THREE.Mesh(new THREE.BoxGeometry(18, rh, mDoor0 - (-hd)), mats.skyBlueWall);
        mSeg1.position.set(xRight, rh / 2, (-hd + mDoor0) / 2);
        const mSeg2 = new THREE.Mesh(new THREE.BoxGeometry(18, rh, zSpine - mDoor1), mats.skyBlueWall);
        mSeg2.position.set(xRight, rh / 2, (mDoor1 + zSpine) / 2);
        const mLin = new THREE.Mesh(new THREE.BoxGeometry(18, rh - doorH, mDoor1 - mDoor0), mats.skyBlueWall);
        mLin.position.set(xRight, doorH + (rh - doorH) / 2, (mDoor0 + mDoor1) / 2);
        const mj1 = new THREE.Mesh(new THREE.BoxGeometry(24, doorH, 7.5), mats.whiteTrim);
        mj1.position.set(xRight, doorH / 2, mDoor0);
        const mj2 = mj1.clone(); mj2.position.set(xRight, doorH / 2, mDoor1);
        const mjT = new THREE.Mesh(new THREE.BoxGeometry(24, 7.5, mDoor1 - mDoor0 + 15), mats.whiteTrim);
        mjT.position.set(xRight, doorH + 2, (mDoor0 + mDoor1) / 2);
        const vjFrame = new THREE.Mesh(new THREE.BoxGeometry(23, 195, 76), mats.whiteTrim);
        vjFrame.position.set(xRight, 98, -145);
        const vjIn = new THREE.Mesh(new THREE.BoxGeometry(25, 185, 62), mats.skyBlueWall);
        vjIn.position.set(xRight, 93, -145);
        archGroup.add(mSeg1, mSeg2, mLin, mj1, mj2, mjT, vjFrame, vjIn);
        addCleanPocheCap(archGroup, 18, zSpine - (-hd), xRight, rh, (-hd + zSpine) / 2, mats);

        // Sage-Green Study Twin-Door Left Wall & Back Built-In Wall
        archGroup.add(createSageTwinDoorWall(xRight, zSpine, zBalc, rh, 18, doorH, mats));
        const stBack = new THREE.Mesh(new THREE.BoxGeometry(hw - xRight, rh, 18), mats.sageWall);
        stBack.position.set((xRight + hw) / 2, rh / 2, zSpine);
        stBack.castShadow = true; stBack.receiveShadow = true;
        const masFootLiner = new THREE.Mesh(new THREE.BoxGeometry(hw - xRight - 14, rh - 4, 3), mats.skyBlueWall);
        masFootLiner.position.set((xRight + hw) / 2, (rh - 4) / 2, zSpine - 10);
        archGroup.add(stBack, masFootLiner);
        addCleanPocheCap(archGroup, hw - xRight, 18, (xRight + hw) / 2, rh, zSpine, mats);

        const botFrame = new THREE.Mesh(new THREE.BoxGeometry(152, 92, 4), mats.walnut);
        botFrame.position.set(608, 166, zSpine + 12);
        const botMat = new THREE.Mesh(new THREE.BoxGeometry(142, 82, 4.6), mats.whiteTrim);
        botMat.position.set(608, 166, zSpine + 12);
        const botArt = new THREE.Mesh(new THREE.BoxGeometry(122, 62, 5.2), mats.botanicalArt);
        botArt.position.set(608, 166, zSpine + 12);
        const builtInLow = new THREE.Mesh(getRoundedBoxGeo(265, 58, 30, 2), mats.walnut);
        builtInLow.position.set(608, 29, zSpine + 22);
        builtInLow.castShadow = true; builtInLow.receiveShadow = true;
        archGroup.add(botFrame, botMat, botArt, builtInLow);

        const stFrontGlass = new THREE.Mesh(new THREE.BoxGeometry(hw - xRight, rh - 14, 4), mats.glass);
        stFrontGlass.position.set((xRight + hw) / 2, (rh - 14) / 2, zBalc);
        const stFrontTop = new THREE.Mesh(new THREE.BoxGeometry(hw - xRight, 14, 14), mats.charcoalAlum);
        stFrontTop.position.set((xRight + hw) / 2, rh - 7, zBalc);
        archGroup.add(stFrontGlass, stFrontTop);
        for (let sx = xRight + 115; sx < hw; sx += 140) {
          const sp = new THREE.Mesh(new THREE.BoxGeometry(6.5, rh, 12), mats.charcoalAlum);
          sp.position.set(sx, rh / 2, zBalc);
          archGroup.add(sp);
        }

        // Flush Light-Oak L-Loft Gallery + Slender Post + Spindle Railings + 13-Step Honey-Oak Staircase!
        const loftY = 186, railH = 78;
        const stairBackWall = new THREE.Mesh(new THREE.BoxGeometry(-xCoreL + 645, loftY + 10, 14), mats.wall);
        stairBackWall.position.set((-645 + xCoreL) / 2, (loftY + 10) / 2, -158);
        stairBackWall.receiveShadow = true;
        const loftBackSlab = new THREE.Mesh(new THREE.BoxGeometry(575, 8, 165), mats.lightOak);
        loftBackSlab.position.set(-580, loftY, -488);
        loftBackSlab.receiveShadow = true;
        const loftSideSlab = new THREE.Mesh(new THREE.BoxGeometry(225, 8, 338), mats.lightOak);
        loftSideSlab.position.set(-758, loftY, -237);
        loftSideSlab.receiveShadow = true;
        const loftPost = new THREE.Mesh(new THREE.BoxGeometry(10, loftY, 10), mats.honeyWood);
        loftPost.position.set(-650, loftY / 2, -74);
        const loftPlant = createBotanicalPlantGroup(13, 66, terPotCream, 0x3b6e3c, mats.walnut);
        loftPlant.position.set(-465, loftY + 4, -535);
        archGroup.add(stairBackWall, loftBackSlab, loftSideSlab, loftPost, loftPlant);

        const addSpindleRail = (ax0, az0, ax1, az1) => {
          const rLen = Math.hypot(ax1 - ax0, az1 - az0);
          const ang = Math.atan2(ax1 - ax0, az1 - az0);
          const topR = new THREE.Mesh(new THREE.BoxGeometry(5, 5, rLen + 4), mats.honeyWood);
          topR.position.set((ax0 + ax1) / 2, loftY + railH, (az0 + az1) / 2);
          topR.rotation.y = ang;
          const botR = new THREE.Mesh(new THREE.BoxGeometry(4.5, 4, rLen + 4), mats.honeyWood);
          botR.position.set((ax0 + ax1) / 2, loftY + 6, (az0 + az1) / 2);
          botR.rotation.y = ang;
          archGroup.add(topR, botR);
          const steps = Math.max(2, Math.floor(rLen / 15));
          for (let i = 0; i <= steps; i++) {
            const t = i / steps;
            const bal = new THREE.Mesh(new THREE.CylinderGeometry(1.3, 1.3, railH, 8), mats.honeyWood);
            bal.position.set(ax0 + (ax1 - ax0) * t, loftY + railH / 2, az0 + (az1 - az0) * t);
            bal.castShadow = true;
            archGroup.add(bal);
          }
        };
        addSpindleRail(-648, -408, -295, -408);
        addSpindleRail(-648, -408, -648, -155);
        addSpindleRail(-862, -70, -648, -70);

        const numSteps = 13, stepSpanX = 350;
        for (let st = 0; st < numSteps; st++) {
          const sx = -640 + st * (stepSpanX / numSteps);
          const sy = loftY - (st + 1) * (loftY / (numSteps + 1));
          const tread = new THREE.Mesh(getRoundedBoxGeo(28, 5.5, 84, 1.5), mats.honeyWood);
          tread.position.set(sx, sy, -112);
          tread.castShadow = true; tread.receiveShadow = true;
          const bal = new THREE.Mesh(new THREE.CylinderGeometry(1.3, 1.3, 76, 8), mats.honeyWood);
          bal.position.set(sx, sy + 38, -72);
          bal.castShadow = true;
          archGroup.add(tread, bal);
        }
        const sLen = Math.hypot(stepSpanX, loftY);
        const sAng = -Math.atan2(loftY, stepSpanX);
        const handRail = new THREE.Mesh(new THREE.BoxGeometry(sLen + 14, 5.5, 5.5), mats.honeyWood);
        handRail.position.set(-640 + stepSpanX / 2 - 4, loftY * 0.5 + 72, -72);
        handRail.rotation.z = sAng;
        const stringerF = new THREE.Mesh(new THREE.BoxGeometry(sLen + 12, 12, 5.5), mats.honeyWood);
        stringerF.position.set(-640 + stepSpanX / 2, loftY * 0.5 - 4, -73);
        stringerF.rotation.z = sAng;
        archGroup.add(handRail, stringerF);
      }

      if (state.showAura && state.selectedId) {
        const sf = state.furniture.find(x => x.id === state.selectedId);
        if (sf) {
          const ring = new THREE.Mesh(new THREE.RingGeometry(Math.max(sf.w, sf.d) * 0.52, Math.max(sf.w, sf.d) * 0.58, 36), mats.tealPath);
          ring.rotation.x = -Math.PI / 2;
          ring.position.set(sf.vx, (sf.vy || 0) + 1.4, sf.vz);
          overlayGroup.add(ring);
        }
      }

      for (const f of state.furniture) {
        if (f.type === "robot_dock") continue;
        const mesh = buildRealisticFurnitureMesh(f, mats);
        mesh.userData = { kind: "furn", id: f.id };
        mesh.traverse(ch => { if (ch.isMesh) ch.userData = { kind: "furn", id: f.id }; });
        furnGroup.add(mesh);
        glEngine.furnMap.set(f.id, mesh);
      }

      const voxGeo = getRoundedBoxGeo(VOXEL_SIZE * 0.96, VOXEL_SIZE * 0.96, VOXEL_SIZE * 0.96, 2.8);
      const vMatCache = new Map();
      state.voxels.forEach((col, key) => {
        if (state.mode !== "voxel" && state.voxels.size <= 4) return;
        const [ix, iy, iz] = key.split(",").map(Number);
        if (
          state.voxels.has(`${ix + 1},${iy},${iz}`) && state.voxels.has(`${ix - 1},${iy},${iz}`) &&
          state.voxels.has(`${ix},${iy + 1},${iz}`) && state.voxels.has(`${ix},${iy - 1},${iz}`) &&
          state.voxels.has(`${ix},${iy},${iz + 1}`) && state.voxels.has(`${ix},${iy},${iz - 1}`)
        ) return;
        if (!vMatCache.has(col)) {
          vMatCache.set(col, new THREE.MeshStandardMaterial({ color: col, roughness: 0.32, metalness: 0.04 }));
        }
        const vm = new THREE.Mesh(voxGeo, vMatCache.get(col));
        vm.position.set((ix + 0.5) * VOXEL_SIZE, (iy + 0.5) * VOXEL_SIZE, (iz + 0.5) * VOXEL_SIZE);
        vm.castShadow = true; vm.receiveShadow = true;
        vm.userData = { kind: "voxel", ix, iy, iz };
        voxelGroup.add(vm);
      });

      state.sceneDirty = false;
    }

    function buildRealisticFurnitureMesh(f, mats) {
      const g = new THREE.Group();
      const scen = state.activeScenario || "penthouse";
      const isDollhouse = (!state.isMultiRoom && (scen === "studio" || scen === "atelier"));
      const isDiagram = (!state.isMultiRoom && (scen === "queen" || scen === "study"));

      const ao = new THREE.Mesh(new THREE.PlaneGeometry(f.w * 1.22, f.d * 1.22), mats.aoShadow);
      ao.rotation.x = -Math.PI / 2;
      ao.position.y = 0.5;
      g.add(ao);

      if (f.type === "plant") {
        const potMat = new THREE.MeshStandardMaterial({ color: isDollhouse ? 0xc28a74 : 0xc89a70, roughness: 0.68 });
        const plantGrp = createBotanicalPlantGroup(isDollhouse ? 18 : 21, f.h, potMat, 0x2e5c29, mats.walnut);
        g.add(plantGrp);
        g.position.set(f.vx, f.vy || 0, f.vz);
        g.rotation.y = -(f.vrot || 0) * Math.PI / 180;
        return g;
      }

      const creamBoucle = new THREE.MeshStandardMaterial({
        color: 0xf7f3ea, bumpMap: mats.boucleMap, bumpScale: 0.22, roughness: 0.84, metalness: 0.01
      });
      const oakMat = isDollhouse ? mats.birchPly : (isDiagram ? mats.lightOak : mats.honeyWood);
      const darkWood = mats.walnut;
      const legH = Math.max(4, f.under || 10);

      const addRBox = (w, h, d, x, y, z, mat, rad = 4, cast = true) => {
        const m = new THREE.Mesh(getRoundedBoxGeo(w, h, d, rad), mat);
        m.position.set(x, y, z);
        m.castShadow = cast; m.receiveShadow = true;
        g.add(m);
        return m;
      };
      const addCyl = (rt, rb, h, x, y, z, mat) => {
        const m = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, 20), mat);
        m.position.set(x, y, z);
        m.castShadow = true; m.receiveShadow = true;
        g.add(m);
        return m;
      };

      if (f.type === "sofa_sect") {
        addRBox(f.w + 90, 2.0, f.d + 150, -15, 1.0, -72, new THREE.MeshStandardMaterial({ color: 0xd4c5ae, roughness: 0.96 }), 2, false);
        addRBox(f.w, 16, 84, 0, 10, f.d / 2 - 42, creamBoucle, 4);
        const segW = (f.w - 88) / 3;
        for (let i = 0; i < 3; i++) {
          addRBox(segW - 3, 18, 78, -f.w / 2 + segW * (i + 0.5), 25, f.d / 2 - 44, creamBoucle, 6);
        }
        addRBox(f.w, 34, 22, 0, 42, f.d / 2 - 11, creamBoucle, 7);
        addRBox(20, 26, 84, -f.w / 2 + 10, 36, f.d / 2 - 42, creamBoucle, 6);

        addRBox(86, 16, 232, f.w / 2 - 43, 10, f.d / 2 - 116, creamBoucle, 4);
        for (let j = 0; j < 3; j++) {
          addRBox(78, 18, 72, f.w / 2 - 45, 25, f.d / 2 - 40 - j * 75, creamBoucle, 6);
        }
        addRBox(22, 34, 232, f.w / 2 - 11, 42, f.d / 2 - 116, creamBoucle, 7);

        const tau = new THREE.MeshStandardMaterial({ color: 0xcabaa4, roughness: 0.82 });
        addRBox(38, 25, 15, -75, 44, f.d / 2 - 28, tau, 5).rotation.x = 0.22;
        addRBox(38, 25, 15, 25, 44, f.d / 2 - 28, tau, 5).rotation.x = 0.22;
        addRBox(15, 25, 38, f.w / 2 - 28, 44, -35, tau, 5).rotation.z = -0.22;

        addCyl(21, 21, 4.5, f.w / 2 - 15, 42, f.d / 2 - 258, oakMat);
        addCyl(6.5, 9.5, 40, f.w / 2 - 15, 20, f.d / 2 - 258, oakMat);
        addCyl(5, 7, 15, f.w / 2 - 15, 51, f.d / 2 - 258, tau);
      } else if (f.type === "table") {
        addRBox(f.w + 18, 6.5, f.d + 10, 0, f.h - 3.2, 0, oakMat, 2);
        addRBox(14, f.h - 6, f.d * 0.68, -f.w * 0.28, (f.h - 6) / 2, 0, oakMat, 1.5);
        addRBox(14, f.h - 6, f.d * 0.68, f.w * 0.28, (f.h - 6) / 2, 0, oakMat, 1.5);
        const pageMat = new THREE.MeshStandardMaterial({ color: 0xfaf7f2, roughness: 0.8 });
        addRBox(28, 3.2, 22, -26, f.h + 1.6, -4, pageMat, 0.8);
        addRBox(26, 3.2, 20, 24, f.h + 1.6, 6, pageMat, 0.8);
      } else if (f.type === "bed_ss" && isDollhouse) {
        // Illustration #1 Cozy Wooden Dollhouse Bed (Birch Frame + Sage-Mint Blanket + Peach Fold + 3 Pastel Pillows!)
        addRBox(f.w + 6, 18, f.d + 6, 0, 11, 0, mats.birchPly, 2.5);
        addRBox(f.w + 6, 86, 9, 0, 45, -f.d / 2 + 4.5, mats.birchPly, 2.5);
        addRBox(f.w - 4, 18, f.d - 8, 0, 27, 2, new THREE.MeshStandardMaterial({ color: 0xf5efe4, roughness: 0.85 }), 5);
        addRBox(f.w + 2, 17, 26, 0, 29.5, -f.d * 0.14, new THREE.MeshStandardMaterial({ color: 0xe6be9e, roughness: 0.84 }), 4); // Peach cuff!
        addRBox(f.w + 2, 19, f.d * 0.56, 0, 29, f.d * 0.21, new THREE.MeshStandardMaterial({ color: 0xb5c9bb, roughness: 0.84 }), 6); // Sage-mint duvet!
        const pLav = new THREE.MeshStandardMaterial({ color: 0xc4c4d4, roughness: 0.8 });
        const pMnt = new THREE.MeshStandardMaterial({ color: 0xc2d5c4, roughness: 0.8 });
        const pYel = new THREE.MeshStandardMaterial({ color: 0xe4c86e, roughness: 0.8 });
        addRBox(34, 16, 22, -28, 41, -f.d / 2 + 22, pLav, 4).rotation.x = 0.35;
        addRBox(32, 15, 20, 4, 40, -f.d / 2 + 24, pMnt, 4).rotation.x = 0.35;
        addRBox(34, 17, 22, 28, 42, -f.d / 2 + 20, pYel, 4).rotation.x = 0.35;
      } else if (f.type === "bed_q" && isDiagram) {
        // Illustration #2 Light-Oak Queen Platform Bed (White Linen + Dove-Grey Foot Throw + 2 White Pillows!)
        addRBox(f.w + 6, 22, f.d + 6, 0, 12, 0, mats.lightOak, 2);
        addRBox(f.w + 6, 84, 8, 0, 44, -f.d / 2 + 4, mats.lightOak, 2);
        addRBox(f.w - 6, 18, f.d - 12, 0, 29, 2, new THREE.MeshStandardMaterial({ color: 0xf7f7f5, roughness: 0.86 }), 5);
        addRBox(f.w - 2, 19, 44, 0, 30, f.d * 0.31, new THREE.MeshStandardMaterial({ color: 0xd0d4d8, roughness: 0.85 }), 4);
        const wPil = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.8 });
        addRBox(f.w * 0.38, 14, 24, -f.w * 0.22, 42, -f.d / 2 + 24, wPil, 4).rotation.x = 0.22;
        addRBox(f.w * 0.38, 14, 24, f.w * 0.22, 42, -f.d / 2 + 24, wPil, 4).rotation.x = 0.22;
      } else if (f.type.startsWith("bed")) {
        addRBox(f.w + 78, 1.8, f.d + 62, 0, 0.9, 18, new THREE.MeshStandardMaterial({ color: 0xbec6cf, roughness: 0.95 }), 2, false);
        const uphGrey = new THREE.MeshStandardMaterial({ color: 0x7d8794, roughness: 0.78 });
        addRBox(f.w, 25, f.d, 0, 14, 0, uphGrey, 4);
        addRBox(f.w + 10, 106, 15, 0, 54, -f.d / 2 + 7.5, uphGrey, 4);
        addRBox(f.w - 10, 22, f.d - 16, 0, 32, 4, new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.85 }), 6);
        const blueThrow = new THREE.MeshStandardMaterial({ color: 0x84a5c7, roughness: 0.80 });
        addRBox(f.w - 4, 21, f.d * 0.56, 0, 35, f.d * 0.18, blueThrow, 7);
        const wPil = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.8 });
        addRBox(f.w * 0.36, 16, 24, -f.w * 0.22, 49, -f.d / 2 + 26, wPil, 5).rotation.x = 0.22;
        addRBox(f.w * 0.36, 16, 24, f.w * 0.22, 49, -f.d / 2 + 26, wPil, 5).rotation.x = 0.22;
        addRBox(f.w * 0.26, 14, 20, -f.w * 0.20, 48, -f.d / 2 + 44, blueThrow, 4).rotation.x = 0.25;
        addRBox(f.w * 0.26, 14, 20, f.w * 0.20, 48, -f.d / 2 + 44, blueThrow, 4).rotation.x = 0.25;
        addRBox(f.w * 0.80, 36, 42, 0, 18, f.d / 2 + 26, uphGrey, 5);
      } else if (f.type === "wardrobe") {
        // Open Two-Door Hinged Light-Oak Wardrobe (Matches Illustration #2 — Interior Shelves, Hanging Rod & Open Doors!)
        const wd = f.d, ww = f.w, wh = f.h;
        addRBox(ww, wh - 8, 4, 0, 8 + (wh - 8) / 2, -wd / 2 + 2, mats.lightOak, 1); // Back
        addRBox(4.5, wh - 8, wd, -ww / 2 + 2.2, 8 + (wh - 8) / 2, 0, mats.lightOak, 1); // Left side
        addRBox(4.5, wh - 8, wd, ww / 2 - 2.2, 8 + (wh - 8) / 2, 0, mats.lightOak, 1); // Right side
        addRBox(ww, 5, wd, 0, wh - 2.5, 0, mats.lightOak, 1); // Top
        addRBox(ww, 5, wd, 0, 10, 0, mats.lightOak, 1); // Bottom
        addRBox(4, wh - 16, wd - 4, 2, 8 + (wh - 16) / 2, -1, mats.lightOak, 0.8); // Center divider
        for (const sy of [58, 108, 162]) {
          addRBox(ww / 2 - 4, 3.5, wd - 6, -ww / 4, sy, -1, mats.lightOak, 0.8);
        }
        // Hanging rod on right half
        const rod = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.2, ww / 2 - 6, 10), mats.chrome);
        rod.rotation.z = Math.PI / 2; rod.position.set(ww / 4, wh - 34, 0);
        g.add(rod);
        // Swung-Open Left Hinged Door (82° open into room!) & Right Door!
        const doorPivotL = new THREE.Group();
        doorPivotL.position.set(-ww / 2 + 2, 8 + (wh - 12) / 2, wd / 2);
        const doorMeshL = new THREE.Mesh(getRoundedBoxGeo(ww / 2 - 1, wh - 12, 4, 1), mats.lightOak);
        doorMeshL.position.set((ww / 2 - 1) / 2, 0, 0);
        doorMeshL.castShadow = true; doorMeshL.receiveShadow = true;
        doorPivotL.add(doorMeshL);
        doorPivotL.rotation.y = -1.35; // Swung open into +Z!
        g.add(doorPivotL);

        const doorMeshR = new THREE.Mesh(getRoundedBoxGeo(ww / 2 - 1, wh - 12, 4, 1), mats.lightOak);
        doorMeshR.position.set(ww / 4, 8 + (wh - 12) / 2, wd / 2);
        doorMeshR.castShadow = true;
        g.add(doorMeshR);
      } else if (f.type === "arc_lamp") {
        addRBox(54, 48, 46, 0, 24, 0, darkWood, 2.5);
        addCyl(6, 7.5, 16, 0, 56, 0, new THREE.MeshStandardMaterial({ color: 0xd6ccc2, roughness: 0.5 }));
        const shade = new THREE.Mesh(
          new THREE.CylinderGeometry(14, 16, 22, 20),
          new THREE.MeshStandardMaterial({ color: 0xfffbeb, emissive: 0xffcf75, emissiveIntensity: 0.9, roughness: 0.4 })
        );
        shade.position.set(0, 74, 0);
        g.add(shade);
      } else if (f.type === "desk") {
        if (isDollhouse) {
          // Illustration #1 Birch Study Desk + Open Silver Laptop + Colorful Books + Yellow Pencil Cup + Mini Succulent!
          addRBox(f.w, 6, f.d, 0, f.h - 3, 0, mats.birchPly, 1.5);
          addRBox(38, f.h - 6, f.d - 4, -f.w / 2 + 20, (f.h - 6) / 2, 0, mats.birchPly, 1.5);
          addRBox(7, f.h - 6, f.d - 4, f.w / 2 - 4, (f.h - 6) / 2, 0, mats.birchPly, 1.5);
          // Open Silver Laptop
          const silv = new THREE.MeshStandardMaterial({ color: 0xd1d5db, roughness: 0.25, metalness: 0.65 });
          addRBox(34, 2, 24, 6, f.h + 1, 2, silv, 0.8);
          const scr = addRBox(34, 22, 2, 6, f.h + 11, -10, silv, 0.8);
          scr.rotation.x = -0.22;
          // Colorful Book Stack on Left + Yellow Pencil Cup + Mini Cactus on Right!
          const bkCols = [0xef4444, 0x3b82f6, 0x10b981, 0xf59e0b];
          bkCols.forEach((bc, bi) => {
            addRBox(7, 22, 18, -f.w / 2 + 16 + bi * 7.5, f.h + 11, -f.d / 2 + 14, new THREE.MeshStandardMaterial({ color: bc, roughness: 0.5 }), 0.8);
          });
          addCyl(4.5, 4, 11, -18, f.h + 5.5, -8, new THREE.MeshStandardMaterial({ color: 0xfacc15, roughness: 0.5 }));
          addCyl(5.5, 4.5, 9, f.w / 2 - 16, f.h + 4.5, -4, new THREE.MeshStandardMaterial({ color: 0xc97b52, roughness: 0.7 }));
          addCyl(4.5, 3, 9, f.w / 2 - 16, f.h + 11, -4, new THREE.MeshStandardMaterial({ color: 0x2f6b32, roughness: 0.6 }));
        } else {
          addRBox(f.w + 16, 6.5, f.d + 8, 0, f.h - 3.2, 0, oakMat, 2);
          addRBox(44, f.h - 6, f.d + 2, -f.w / 2 + 18, (f.h - 6) / 2, 0, oakMat, 2);
          addRBox(44, f.h - 6, f.d + 2, f.w / 2 - 18, (f.h - 6) / 2, 0, oakMat, 2);
          addRBox(f.w - 40, f.h * 0.55, 4, 0, f.h * 0.58, f.d * 0.22, oakMat, 1);
          addRBox(26, 5, 20, -f.w * 0.30, f.h + 2.5, -6, new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.6 }), 0.8);
          addRBox(32, 2.5, 22, 4, f.h + 1.2, 2, new THREE.MeshStandardMaterial({ color: 0xfaf8f5, roughness: 0.8 }), 0.8);
          addCyl(9, 11, 13, f.w * 0.34, f.h + 21, -8, new THREE.MeshStandardMaterial({ color: 0xfffbeb, emissive: 0xffd27d, emissiveIntensity: 0.75 }));
          addCyl(1.6, 1.6, 20, f.w * 0.34, f.h + 10, -8, mats.brass);
        }
      } else if (f.type === "chair") {
        if (isDollhouse) {
          // Cute Curved-Back Birch Dollhouse Chair with Sage-Mint Cushion!
          addRBox(44, 6, 42, 0, 42, 0, mats.dollhouseMint, 3);
          addRBox(44, 32, 6, 0, 62, -18, mats.birchPly, 3);
          for (const [lx, lz] of [[-17, -16], [17, -16], [-17, 16], [17, 16]]) {
            addCyl(2.4, 2.0, 40, lx, 20, lz, mats.birchPly);
          }
        } else {
          const sageChair = new THREE.MeshStandardMaterial({ color: 0x6f8266, roughness: 0.74 });
          addRBox(56, 9, 52, 0, 44, 0, sageChair, 4);
          addRBox(54, 38, 11, 0, 64, -21, sageChair, 6);
          addRBox(9, 24, 40, -24, 54, -4, sageChair, 4);
          addRBox(9, 24, 40, 24, 54, -4, sageChair, 4);
          addCyl(2.5, 2.5, 38, 0, 21, 0, darkWood);
        }
      } else if (f.type === "bookshelf") {
        addRBox(96, f.h, 5, 0, f.h / 2, -f.d / 2 + 2.5, darkWood, 1.5);
        addRBox(5.5, f.h, f.d, -46, f.h / 2, 0, darkWood, 1);
        addRBox(5.5, f.h, f.d, 46, f.h / 2, 0, darkWood, 1);
        addRBox(96, 58, f.d + 2, 0, 29, 0, darkWood, 1.5);
        const bCols = [0xb86b52, 0x4f6d5a, 0xc9965b, 0x46638f, 0xd8c3b4, 0x5c5564];
        for (let sy = 60; sy <= f.h; sy += 38) {
          addRBox(92, 4.2, f.d, 0, sy, 0, darkWood, 1);
          if (sy < f.h - 22) {
            for (let bx = -36; bx <= 36; bx += 13) {
              addRBox(9.5, 24 + (Math.abs(bx) % 5), 20, bx, sy + 14, 2, new THREE.MeshStandardMaterial({ color: bCols[Math.abs(bx + sy) % bCols.length], roughness: 0.55 }), 1);
            }
          }
        }
      } else if (f.type === "marble_island") {
        // At rot=90: local Z maps to World X (parallel to Twin-Arch Wall!), local X maps to World Z (2 barstools on +X = Living Room front!)
        const mw = 92, md = 172;
        addRBox(mw - 12, f.h - 6, md - 14, 0, (f.h - 6) / 2, 0, mats.charcoalCab, 2);
        addRBox(mw, 7.5, md, 0, f.h - 3.8, 0, mats.marble, 2);
        addRBox(mw, f.h, 7.5, 0, f.h / 2, -md / 2 + 3.8, mats.marble, 2);
        addRBox(mw, f.h, 7.5, 0, f.h / 2, md / 2 - 3.8, mats.marble, 2);
        for (const sz of [-40, 40]) {
          addCyl(16, 15, 7.5, mw / 2 + 16, 64, sz, darkWood);
          addCyl(2.2, 1.5, 62, mw / 2 + 16, 31, sz, darkWood);
        }
      } else if (f.type === "dining_grand") {
        addRBox(158, 6.5, 90, 0, f.h - 3.2, 0, oakMat, 2.5);
        addCyl(13, 17, f.h - 6, -38, (f.h - 6) / 2, 0, oakMat);
        addCyl(13, 17, f.h - 6, 38, (f.h - 6) / 2, 0, oakMat);
        const chMat = new THREE.MeshStandardMaterial({ color: 0xe6ddd0, roughness: 0.8 });
        for (const cx of [-40, 40]) {
          for (const sgn of [-1, 1]) {
            const cz = sgn * 60;
            addRBox(38, 6, 38, cx, 44, cz, chMat, 2.5);
            addRBox(36, 30, 5.5, cx, 60, cz + sgn * 16, darkWood, 2.5);
            addCyl(1.7, 1.3, 42, cx - 14, 21, cz - 14, darkWood);
            addCyl(1.7, 1.3, 42, cx + 14, 21, cz + 14, darkWood);
          }
        }
      } else if (f.type === "terrace_set") {
        const rattan = new THREE.MeshStandardMaterial({ color: 0x6b5643, roughness: 0.82 });
        addRBox(168, 22, 74, 85, 13, -82, rattan, 3);
        addRBox(158, 12, 66, 85, 28, -80, creamBoucle, 4);
        addRBox(168, 38, 12, 85, 42, -114, rattan, 3);
        addRBox(74, 22, 12, 46, 40, -108, creamBoucle, 4);
        addRBox(74, 22, 12, 124, 40, -108, creamBoucle, 4);

        addRBox(102, 5.5, 56, 32, 34, 4, oakMat, 1.5);
        addRBox(8, 32, 50, -12, 16, 4, oakMat, 1);
        addRBox(8, 32, 50, 76, 16, 4, oakMat, 1);

        addRBox(132, 22, 64, -52, 13, 86, rattan, 3);
        addRBox(122, 11, 56, -52, 27, 84, creamBoucle, 4);
        addRBox(132, 34, 12, -52, 38, 114, rattan, 3);

        addRBox(70, 22, 70, 142, 13, 72, rattan, 3);
        addRBox(62, 11, 62, 142, 27, 72, creamBoucle, 4);
        addRBox(12, 34, 70, 174, 38, 72, rattan, 3);
      } else if (f.type === "sofa") {
        addRBox(f.w, 24, f.d, 0, 16, 0, creamBoucle, 6);
        addRBox(f.w, 32, 20, 0, 40, -f.d / 2 + 10, creamBoucle, 6);
        addRBox(18, 24, f.d, -f.w / 2 + 9, 32, 0, creamBoucle, 5);
        addRBox(18, 24, f.d, f.w / 2 - 9, 32, 0, creamBoucle, 5);
      } else if (f.type === "tv") {
        addRBox(f.w, 42, f.d, 0, 22, 0, oakMat, 2);
        addRBox(f.w * 0.84, 72, 4, 0, 84, 0, new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.15, metalness: 0.4 }), 1);
      } else if (f.type === "speakers") {
        for (const sx of [-f.w * 0.36, f.w * 0.36]) {
          addRBox(26, f.h, 28, sx, f.h / 2, 0, darkWood, 2);
          addCyl(7, 7, 2, sx, f.h * 0.68, 14.5, mats.brass);
        }
      } else {
        addRBox(f.w, Math.max(14, f.h - legH), f.d, 0, legH + (f.h - legH) / 2, 0, creamBoucle, 4);
      }

      g.position.set(f.vx, f.vy || 0, f.vz);
      g.rotation.y = -(f.vrot || 0) * Math.PI / 180;
      return g;
    }

    function renderPhotorealFrame() {
      if (state.sceneDirty) rebuildSceneGeometry();
      drawMiniMap();

      if (!glEngine) { renderFallback2D(); return; }
      const { renderer, scene, perspCam, orthoCam, skyDome, skyMat, hemiLight, coolSkyFill, sunLight, roomLights, furnMap, robotMesh, mats } = glEngine;

      const sol = diagCache.solar;
      const scen = state.activeScenario || "penthouse";
      const isDollhouse = (!state.isMultiRoom && (scen === "studio" || scen === "atelier"));
      const isDiagram = (!state.isMultiRoom && (scen === "queen" || scen === "study"));
      const showSkyPanorama = (!state.studioBackdrop) || (state.camera.view === "walk");
      skyDome.visible = showSkyPanorama;
      if (mats.tablePlane) mats.tablePlane.visible = !showSkyPanorama;

      if (isDollhouse) {
        // Illustration #1 Lighting: Warm Winter Sun from Top-Right (+X, -Z) through the 6-Pane Wooden Window onto Architect's Oak Desk!
        sunLight.position.set(1450, 920, -1550);
        sunLight.shadow.camera.left = -520; sunLight.shadow.camera.right = 520;
        sunLight.shadow.camera.top = 520; sunLight.shadow.camera.bottom = -520;
        sunLight.shadow.camera.updateProjectionMatrix();
        scene.background.setHex(0xdfd5c5);
        if (mats.tablePlane) {
          mats.tablePlane.material.map = mats.draftingDeskTex;
          mats.tablePlane.material.color.setHex(0xffffff);
          mats.tablePlane.material.needsUpdate = true;
        }
        sunLight.intensity = 2.35;
        sunLight.color.setHex(0xffd28e);
        hemiLight.intensity = 0.48;
        coolSkyFill.intensity = 0.25;
      } else if (isDiagram) {
        // Illustration #2 Lighting: Clean Soft Architectural Daylight on Sage-Mist Backdrop (#dae5e3)!
        sunLight.position.set(-1650, 1480, 420);
        sunLight.shadow.camera.left = -560; sunLight.shadow.camera.right = 560;
        sunLight.shadow.camera.top = 560; sunLight.shadow.camera.bottom = -560;
        sunLight.shadow.camera.updateProjectionMatrix();
        scene.background.setHex(0xdbe6e4);
        if (mats.tablePlane) {
          mats.tablePlane.material.map = null;
          mats.tablePlane.material.color.setHex(0xdbe6e4);
          mats.tablePlane.material.needsUpdate = true;
        }
        sunLight.intensity = 1.65;
        sunLight.color.setHex(0xfff1d6);
        hemiLight.intensity = 0.62;
        coolSkyFill.intensity = 0.35;
      } else {
        // Illustration #3 Lighting: Penthouse Golden Afternoon Sun + Serene Cool Sky Fill!
        const altR = Math.max(-0.2, sol.altDeg * Math.PI / 180);
        const azOff = (state.sun.hour - 15.5) * 0.24;
        const sunDist = 3450;
        sunLight.position.set(
          -Math.cos(altR) * Math.cos(azOff) * sunDist,
          Math.max(260, Math.sin(altR) * sunDist * 0.96),
          Math.cos(altR) * (0.41 - Math.sin(azOff) * 0.55) * sunDist
        );
        sunLight.shadow.camera.left = -1280; sunLight.shadow.camera.right = 1280;
        sunLight.shadow.camera.top = 1280; sunLight.shadow.camera.bottom = -1280;
        sunLight.shadow.camera.updateProjectionMatrix();

        if (mats.tablePlane && mats.tablePlane.material.map) {
          mats.tablePlane.material.map = null;
          mats.tablePlane.material.needsUpdate = true;
        }
        if (sol.altDeg <= 0) {
          scene.background.setHex(0x161f30);
          if (mats.tablePlane) mats.tablePlane.material.color.setHex(0x1c2536);
          sunLight.intensity = 0.08;
          sunLight.color.setHex(0x60a5fa);
          hemiLight.intensity = 0.24;
          coolSkyFill.intensity = 0.15;
          skyMat.color.setHex(0x283858);
          roomLights.forEach(pl => { pl.intensity = 1.45; });
        } else {
          scene.background.setHex(showSkyPanorama ? 0xdbeafe : 0xd7dee6);
          if (mats.tablePlane) mats.tablePlane.material.color.setHex(0xd7dee6);
          sunLight.intensity = 2.38;
          sunLight.color.setHex(0xffd08e);
          hemiLight.intensity = 0.40;
          coolSkyFill.intensity = 0.50;
          skyMat.color.setHex(0xffffff);
          roomLights.forEach(pl => { pl.intensity = 0.28; });
        }
      }

      state.furniture.forEach(f => {
        const mesh = furnMap.get(f.id);
        if (!mesh) return;
        mesh.position.set(f.vx, f.vy || 0, f.vz);
        mesh.rotation.y = -(f.vrot || 0) * Math.PI / 180;
      });

      robotMesh.visible = state.robotAnim.active && state.robotAnim.path.length > 1;
      if (robotMesh.visible) {
        const idx0 = Math.floor(state.robotAnim.t) % state.robotAnim.path.length;
        const idx1 = (idx0 + 1) % state.robotAnim.path.length;
        const frac = state.robotAnim.t - Math.floor(state.robotAnim.t);
        const p0 = state.robotAnim.path[idx0], p1 = state.robotAnim.path[idx1];
        robotMesh.position.set(p0.x + (p1.x - p0.x) * frac, 0, p0.z + (p1.z - p0.z) * frac);
      }

      const aspect = viewW / Math.max(1, viewH);
      let activeCam = perspCam;

      if (state.camera.view === "walk") {
        perspCam.fov = 60;
        perspCam.aspect = aspect;
        perspCam.updateProjectionMatrix();
        const eyeY = 165;
        perspCam.position.set(state.camera.walkX, eyeY, state.camera.walkZ);
        perspCam.lookAt(
          state.camera.walkX + Math.sin(state.camera.walkYaw) * Math.cos(state.camera.walkPitch) * 200,
          eyeY + Math.sin(state.camera.walkPitch) * 200,
          state.camera.walkZ + Math.cos(state.camera.walkYaw) * Math.cos(state.camera.walkPitch) * 200
        );
      } else if (state.camera.view === "top") {
        const halfSpan = (Math.max(state.room.w, state.room.d) * 0.65) / state.camera.zoom;
        orthoCam.left = -halfSpan * aspect; orthoCam.right = halfSpan * aspect;
        orthoCam.top = halfSpan; orthoCam.bottom = -halfSpan;
        orthoCam.position.set(state.camera.targetX, 2800, state.camera.targetZ + 0.01);
        orthoCam.lookAt(state.camera.targetX, 0, state.camera.targetZ);
        orthoCam.updateProjectionMatrix();
        activeCam = orthoCam;
      } else {
        const dist = state.camera.dist / state.camera.zoom;
        const cp = Math.cos(state.camera.pitch), sp = Math.sin(state.camera.pitch);
        const cy = Math.cos(state.camera.yaw), sy = Math.sin(state.camera.yaw);
        const camX = state.camera.targetX + dist * cp * sy;
        const camY = state.camera.targetY + dist * sp;
        const camZ = state.camera.targetZ + dist * cp * cy;

        if (state.camera.view === "iso") {
          const halfSpan = dist * 0.24;
          orthoCam.left = -halfSpan * aspect; orthoCam.right = halfSpan * aspect;
          orthoCam.top = halfSpan; orthoCam.bottom = -halfSpan;
          orthoCam.position.set(camX, camY, camZ);
          orthoCam.lookAt(state.camera.targetX, state.camera.targetY, state.camera.targetZ);
          orthoCam.updateProjectionMatrix();
          activeCam = orthoCam;
        } else {
          perspCam.fov = 24;
          perspCam.aspect = aspect;
          perspCam.position.set(camX, camY, camZ);
          perspCam.lookAt(state.camera.targetX, state.camera.targetY, state.camera.targetZ);
          perspCam.updateProjectionMatrix();
          activeCam = perspCam;
        }
      }

      renderer.render(scene, activeCam);
    }

'''

s = s[:e_start] + THREE_ILLUSTRATIONS_ENGINE + s[e_end:]

open(path, "w", encoding="utf-8").write(s)

# Inline skyline_fast.jpg into final output AND generate 2 temporary preview snapshots for Illustration #1 and #2 so we visually inspect ALL 3 via google:load_file!
b64 = base64.b64encode(open("/working_dir/c_fa46ff3704f2de3d/artifacts/file_generation/ttl=63d/intermediate/skyline_fast.jpg", "rb").read()).decode("ascii")
out_s = re.sub(
    r'(<img id="skylineVistaImg"[^>]*src=")[^"]*(")',
    r'\g<1>data:image/jpeg;base64,' + b64 + r'\g<2>',
    s,
    count=1
)
open(out_path, "w", encoding="utf-8").write(out_s)

# Temporary visual verification snapshots for Scene B ("atelier") and Scene C ("queen")
prev1 = out_s.replace('loadScenario("penthouse", false);', 'loadScenario("atelier", false);')
open("/working_dir/c_fa46ff3704f2de3d/artifacts/file_generation/ttl=63d/intermediate/preview_illus1.html", "w", encoding="utf-8").write(prev1)

prev2 = out_s.replace('loadScenario("penthouse", false);', 'loadScenario("queen", false);')
open("/working_dir/c_fa46ff3704f2de3d/artifacts/file_generation/ttl=63d/intermediate/preview_illus2.html", "w", encoding="utf-8").write(prev2)

print(f"Built ALL 3 Report Illustrations! output={len(out_s):,} B")
