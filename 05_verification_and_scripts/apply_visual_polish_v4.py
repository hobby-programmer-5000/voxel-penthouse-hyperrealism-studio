import re, subprocess

# ---------------------------------------------------------------------------
# 1. Upgrade local_three_webgl2.js: true linear hemisphere light, independent
#    normalMap repeat, and 16-tap rotated Poisson PCF soft shadows!
# ---------------------------------------------------------------------------
with open("local_three_webgl2.js", "r", encoding="utf-8") as f:
    ljs = f.read()

# Fix uHemiSky / uHemiGround linear conversion (was raising intensity^2.2!)
old_hemi_gl = """      const hInt = hemi ? hemi.intensity : 0.4;
      gl.uniform3f(loc("uHemiSky"), (hemi?.color.r||0.95)*hInt, (hemi?.color.g||0.97)*hInt, (hemi?.color.b||1.0)*hInt);
      gl.uniform3f(loc("uHemiGround"), (hemi?.groundColor.r||0.7)*hInt, (hemi?.groundColor.g||0.6)*hInt, (hemi?.groundColor.b||0.5)*hInt);"""

new_hemi_gl = """      const hInt = hemi ? hemi.intensity : 0.6;
      const linC = v => Math.pow(Math.max(0, v), 2.2);
      gl.uniform3f(loc("uHemiSky"), linC(hemi?.color.r??0.95)*hInt, linC(hemi?.color.g??0.97)*hInt, linC(hemi?.color.b??1.0)*hInt);
      gl.uniform3f(loc("uHemiGround"), linC(hemi?.groundColor.r??0.78)*hInt, linC(hemi?.groundColor.g??0.68)*hInt, linC(hemi?.groundColor.b??0.56)*hInt);"""
assert old_hemi_gl in ljs, "Missing old_hemi_gl in local_three_webgl2.js"
ljs = ljs.replace(old_hemi_gl, new_hemi_gl, 1)

old_hemi_frag = """          vec3 hemi = mix(srgbToLin(uHemiGround), srgbToLin(uHemiSky), N.y * 0.5 + 0.5);
          Lo += (1.0 - metal) * albedo * hemi;

          // Environment Reflection + Grazing Fabric/Clearcoat Sheen
          vec3 R = reflect(-V, N);
          vec3 envCol = mix(srgbToLin(uHemiGround) * 0.9, srgbToLin(uHemiSky) * 1.45, clamp(R.y * 0.5 + 0.5, 0.0, 1.0));"""

new_hemi_frag = """          vec3 hemi = mix(uHemiGround, uHemiSky, N.y * 0.5 + 0.5);
          Lo += (1.0 - metal) * albedo * hemi * 0.92;

          // Environment Reflection + Grazing Fabric/Clearcoat Sheen
          vec3 R = reflect(-V, N);
          vec3 envCol = mix(uHemiGround * 0.85, uHemiSky * 1.35, clamp(R.y * 0.5 + 0.5, 0.0, 1.0));"""
assert old_hemi_frag in ljs, "Missing old_hemi_frag in local_three_webgl2.js"
ljs = ljs.replace(old_hemi_frag, new_hemi_frag, 1)

# Fix normalMap UV repeat + rotated Poisson PCF soft shadow
old_norm_uv = """        uniform vec2 uRepeat;
        uniform vec3 uBaseColor;"""
new_norm_uv = """        uniform vec2 uRepeat;
        uniform vec2 uNormRepeat;
        uniform vec3 uBaseColor;"""
assert old_norm_uv in ljs
ljs = ljs.replace(old_norm_uv, new_norm_uv, 1)

old_mapN = """          // Cotangent perturbation from normalMap
          vec3 mapN = texture(uNormalMap, uvR).xyz * 2.0 - 1.0;"""
new_mapN = """          // Cotangent perturbation from normalMap (using independent normalMap repeat!)
          vec2 uvN = vUv * uNormRepeat;
          vec3 mapN = texture(uNormalMap, uvN).xyz * 2.0 - 1.0;"""
assert old_mapN in ljs
ljs = ljs.replace(old_mapN, new_mapN, 1)

old_pcf = """          // 9-tap PCF Shadow Map Lookup
          vec3 sc = vShadowCoord.xyz / max(1e-4, vShadowCoord.w);
          sc = sc * 0.5 + 0.5;
          float shadow = 1.0;
          if (sc.x > 0.01 && sc.x < 0.99 && sc.y > 0.01 && sc.y < 0.99 && sc.z < 0.999) {
            float sumS = 0.0;
            float bias = max(0.0008, 0.0022 * (1.0 - max(0.0, dot(N, uSunDir))));
            for (int sx = -1; sx <= 1; sx++) {
              for (int sy = -1; sy <= 1; sy++) {
                float dS = texture(uShadowMap, sc.xy + vec2(float(sx), float(sy)) / 1024.0).r;
                sumS += (sc.z - bias > dS) ? 0.18 : 1.0;
              }
            }
            shadow = sumS / 9.0;
          }"""

new_pcf = """          // 12-tap Rotated Poisson-Disk Soft PCF Shadow Map Lookup (Zero Banding!)
          vec3 sc = vShadowCoord.xyz / max(1e-4, vShadowCoord.w);
          sc = sc * 0.5 + 0.5;
          float shadow = 1.0;
          if (sc.x > 0.015 && sc.x < 0.985 && sc.y > 0.015 && sc.y < 0.985 && sc.z < 0.998) {
            float sumS = 0.0;
            float bias = max(0.0016, 0.0038 * (1.0 - max(0.0, dot(N, uSunDir))));
            float ang = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) * 6.283185;
            float ca = cos(ang), sa = sin(ang);
            mat2 rot = mat2(ca, -sa, sa, ca);
            const vec2 disk[12] = vec2[12](
              vec2(-0.326, -0.406), vec2(-0.840, -0.074), vec2(-0.696,  0.457),
              vec2(-0.203,  0.621), vec2( 0.962, -0.195), vec2( 0.473, -0.480),
              vec2( 0.519,  0.767), vec2( 0.185, -0.893), vec2( 0.507,  0.064),
              vec2( 0.896,  0.412), vec2(-0.322, -0.933), vec2(-0.792, -0.598)
            );
            float spread = 2.1 / 1024.0;
            for (int si = 0; si < 12; si++) {
              float dS = texture(uShadowMap, sc.xy + (rot * disk[si]) * spread).r;
              sumS += (sc.z - bias > dS) ? 0.24 : 1.0;
            }
            shadow = sumS / 12.0;
          }"""
assert old_pcf in ljs
ljs = ljs.replace(old_pcf, new_pcf, 1)

old_rep_bind = """          const rep = m.map?.repeat || new Vector2(1, 1);
          gl.uniform2f(loc("uRepeat"), rep.x, rep.y);"""
new_rep_bind = """          const rep = m.map?.repeat || new Vector2(1, 1);
          gl.uniform2f(loc("uRepeat"), rep.x, rep.y);
          const nrep = m.normalMap?.repeat || rep;
          gl.uniform2f(loc("uNormRepeat"), nrep.x, nrep.y);"""
assert old_rep_bind in ljs
ljs = ljs.replace(old_rep_bind, new_rep_bind, 1)

with open("local_three_webgl2.js", "w", encoding="utf-8") as f:
    f.write(ljs)
print("[OK] Updated local_three_webgl2.js")

# ---------------------------------------------------------------------------
# 2. Update verify_hyperrealism_e2e.js mock 2D canvas context (add clip & ImageData)
# ---------------------------------------------------------------------------
with open("verify_hyperrealism_e2e.js", "r", encoding="utf-8") as f:
    ve = f.read()

if "clip()" not in ve:
    old_ctx = "closePath() {},"
    new_ctx = """closePath() {},
    clip() {},
    createImageData(w, h) { return { width: w, height: h, data: new Uint8ClampedArray(w * h * 4) }; },
    putImageData() {},"""
    assert old_ctx in ve
    ve = ve.replace(old_ctx, new_ctx, 1)
    with open("verify_hyperrealism_e2e.js", "w", encoding="utf-8") as f:
        f.write(ve)
    print("[OK] Updated verify_hyperrealism_e2e.js mock 2D context")

# ---------------------------------------------------------------------------
# 3. Upgrade upgrade_hyperrealism_v3.py with all V4 Visual Hyper-Realism Polish!
# ---------------------------------------------------------------------------
with open("upgrade_hyperrealism_v3.py", "r", encoding="utf-8") as f:
    upg = f.read()

# 3A. Move .toast to bottom above dock so it never overlaps top bar buttons!
old_css_end = """    .optics-pill.converging .gi-dot {
      background: #fbbf24;
    }\"\"\""""
new_css_end = """    .optics-pill.converging .gi-dot {
      background: #fbbf24;
    }
    .toast {
      top: auto !important;
      bottom: 68px !important;
      background: rgba(15, 23, 42, 0.88) !important;
      backdrop-filter: blur(10px);
      border: 1px solid rgba(255, 255, 255, 0.16);
    }\"\"\""""
assert old_css_end in upg
upg = upg.replace(old_css_end, new_css_end, 1)

# 3B. Replace Oak, Boucle, Plaster, and Wall AO Textures with Smooth FBM Noise & Luminous Blonde/Honey Oak!
old_tex_block = """      // 1. Rich Honey-Oak Herringbone Chevron Parquet + Micro Wood Grain + Bevel Grooves!
      const oakObj = mkTexWithCanvas(512, (g, s) => {
        g.fillStyle = "#c59052";
        g.fillRect(0, 0, s, s);
        const cols = 8, rows = 18;
        const cw = s / cols, rh = s / rows;
        for (let r = -2; r < rows + 2; r++) {
          for (let c = -1; c < cols + 1; c++) {
            const dir = c % 2 === 0 ? 1 : -1;
            const v = ((c * 37 + r * 53) % 38) - 19;
            const warmShift = (c % 2 === 0) ? 9 : -8;
            g.save();
            g.beginPath();
            const x0 = c * cw, y0 = r * rh;
            g.moveTo(x0, y0);
            g.lineTo(x0 + cw, y0 + dir * rh * 0.88);
            g.lineTo(x0 + cw, y0 + rh + dir * rh * 0.88);
            g.lineTo(x0, y0 + rh);
            g.closePath();
            const R = Math.min(242, Math.max(145, 200 + v + warmShift));
            const G = Math.min(202, Math.max(100, 148 + Math.round((v + warmShift) * 0.78)));
            const B = Math.min(156, Math.max(58, 90 + Math.round((v + warmShift) * 0.56)));
            g.fillStyle = `rgb(${R}, ${G}, ${B})`;
            g.fill();
            g.clip();
            // Fine wood cathedral grain fibers inside each chevron plank!
            g.strokeStyle = "rgba(112, 68, 28, 0.16)";
            g.lineWidth = 1.0;
            for (let k = 0; k < 5; k++) {
              g.beginPath();
              g.moveTo(x0 + (k + 1) * (cw / 6), y0 - rh);
              g.lineTo(x0 + (k + 1) * (cw / 6), y0 + rh * 2);
              g.stroke();
            }
            g.restore();
            g.beginPath();
            g.moveTo(x0, y0);
            g.lineTo(x0 + cw, y0 + dir * rh * 0.88);
            g.lineTo(x0 + cw, y0 + rh + dir * rh * 0.88);
            g.lineTo(x0, y0 + rh);
            g.closePath();
            g.strokeStyle = "rgba(68, 40, 16, 0.52)";
            g.lineWidth = 1.6;
            g.stroke();
          }
        }
      }, 4.5, 4.5);
      const oakPBR = synthesizeNormalAndRoughnessMaps(oakObj.canvas, 2.8, 0.24, 0.78, 4.5, 4.5);"""

new_tex_block = """      // Smooth 2D Hash Noise Helper (Zero LCG Lattice / Brick Artifacts!)
      const hash2 = (ix, iy) => {
        const n = Math.sin(ix * 127.1 + iy * 311.7) * 43758.5453123;
        return n - Math.floor(n);
      };
      const smoothNoise2 = (x, y, period) => {
        const xi = Math.floor(x), yi = Math.floor(y);
        const xf = x - xi, yf = y - yi;
        const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
        const x0 = ((xi % period) + period) % period, x1 = (x0 + 1) % period;
        const y0 = ((yi % period) + period) % period, y1 = (y0 + 1) % period;
        const a = hash2(x0, y0), b = hash2(x1, y0), c = hash2(x0, y1), d = hash2(x1, y1);
        return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v;
      };

      // 1. Luminous European Blonde/Honey-Oak Herringbone Chevron Parquet (Matches Reference Penthouse!)
      const oakObj = mkTexWithCanvas(512, (g, s) => {
        g.fillStyle = "#dcb888";
        g.fillRect(0, 0, s, s);
        const cols = 8, rows = 18;
        const cw = s / cols, rh = s / rows;
        for (let r = -2; r < rows + 2; r++) {
          for (let c = -1; c < cols + 1; c++) {
            const dir = c % 2 === 0 ? 1 : -1;
            const v = Math.round((hash2(c * 13 + 7, r * 29 + 3) - 0.5) * 32);
            const warmShift = (c % 2 === 0) ? 8 : -7;
            g.save();
            g.beginPath();
            const x0 = c * cw, y0 = r * rh;
            g.moveTo(x0, y0);
            g.lineTo(x0 + cw, y0 + dir * rh * 0.88);
            g.lineTo(x0 + cw, y0 + rh + dir * rh * 0.88);
            g.lineTo(x0, y0 + rh);
            g.closePath();
            const R = Math.min(248, Math.max(175, 224 + v + warmShift));
            const G = Math.min(220, Math.max(138, 186 + Math.round((v + warmShift) * 0.82)));
            const B = Math.min(182, Math.max(96, 136 + Math.round((v + warmShift) * 0.65)));
            g.fillStyle = `rgb(${R}, ${G}, ${B})`;
            g.fill();
            g.clip();
            g.strokeStyle = "rgba(138, 92, 46, 0.13)";
            g.lineWidth = 1.0;
            for (let k = 0; k < 5; k++) {
              g.beginPath();
              g.moveTo(x0 + (k + 1) * (cw / 6), y0 - rh);
              g.lineTo(x0 + (k + 1) * (cw / 6), y0 + rh * 2);
              g.stroke();
            }
            g.restore();
            g.beginPath();
            g.moveTo(x0, y0);
            g.lineTo(x0 + cw, y0 + dir * rh * 0.88);
            g.lineTo(x0 + cw, y0 + rh + dir * rh * 0.88);
            g.lineTo(x0, y0 + rh);
            g.closePath();
            g.strokeStyle = "rgba(115, 78, 42, 0.34)";
            g.lineWidth = 1.2;
            g.stroke();
          }
        }
      }, 4.5, 4.5);
      const oakPBR = synthesizeNormalAndRoughnessMaps(oakObj.canvas, 1.85, 0.22, 0.68, 4.5, 4.5);"""
assert old_tex_block in upg, "Missing old_tex_block"
upg = upg.replace(old_tex_block, new_tex_block, 1)

old_boucle_plaster = """      // 6. 3D Looped Cream Boucle Yarn Texture + Tactile Weave Normal Map!
      const boucleObj = mkTexWithCanvas(256, (g, s) => {
        g.fillStyle = "#efe8dc";
        g.fillRect(0, 0, s, s);
        for (let i = 0; i < 3200; i++) {
          const x = (i * 43) % s, y = (i * 89) % s;
          g.fillStyle = i % 2 === 0 ? "rgba(255,255,255,0.72)" : "rgba(155,140,120,0.48)";
          g.beginPath(); g.arc(x, y, 2.2, 0, Math.PI * 2); g.fill();
        }
      }, 6, 6);
      const bouclePBR = synthesizeNormalAndRoughnessMaps(boucleObj.canvas, 3.4, 0.72, 0.96, 6, 6);

      // 7. Subtle Limewash Plaster Micro-Trowel Normal Map
      const plasterCanvas = document.createElement("canvas");
      plasterCanvas.width = 256; plasterCanvas.height = 256;
      const pg = plasterCanvas.getContext("2d");
      pg.fillStyle = "#dcdcdc"; pg.fillRect(0, 0, 256, 256);
      for (let i = 0; i < 1800; i++) {
        pg.fillStyle = i % 2 === 0 ? "rgba(255,255,255,0.18)" : "rgba(120,120,120,0.16)";
        pg.fillRect((i * 67) % 256, (i * 101) % 256, 8, 5);
      }
      const plasterPBR = synthesizeNormalAndRoughnessMaps(plasterCanvas, 1.2, 0.72, 0.92, 3, 3);"""

new_boucle_plaster = """      // 6. Isotropic Woven Cream Boucle Yarn Texture (True Pseudo-Random Hash, Zero Grid Dots!)
      const boucleObj = mkTexWithCanvas(256, (g, s) => {
        g.fillStyle = "#f5f0e6";
        g.fillRect(0, 0, s, s);
        const id = g.createImageData ? g.createImageData(s, s) : null;
        if (id && id.data) {
          const d = id.data;
          for (let y = 0; y < s; y++) {
            for (let x = 0; x < s; x++) {
              const n1 = smoothNoise2(x * 0.35, y * 0.35, 64);
              const n2 = hash2(x, y);
              const warp = Math.sin(x * 0.9) * Math.cos(y * 0.9) * 0.08;
              const lum = 236 + Math.round((n1 * 0.65 + n2 * 0.35 + warp - 0.5) * 28);
              const o = (y * s + x) * 4;
              d[o] = Math.min(255, lum + 4);
              d[o + 1] = Math.min(255, lum + 1);
              d[o + 2] = Math.max(195, lum - 7);
              d[o + 3] = 255;
            }
          }
          g.putImageData(id, 0, 0);
        }
      }, 6, 6);
      const bouclePBR = synthesizeNormalAndRoughnessMaps(boucleObj.canvas, 1.45, 0.76, 0.96, 6, 6);

      // 7. Smooth Multi-Octave FBM Limewash Plaster Normal Map (Zero Rectangular Tiles!)
      const plasterCanvas = document.createElement("canvas");
      plasterCanvas.width = 256; plasterCanvas.height = 256;
      const pg = plasterCanvas.getContext("2d");
      pg.fillStyle = "#e0e0e0"; pg.fillRect(0, 0, 256, 256);
      const pid = pg.createImageData ? pg.createImageData(256, 256) : null;
      if (pid && pid.data) {
        const pd = pid.data;
        for (let y = 0; y < 256; y++) {
          for (let x = 0; x < 256; x++) {
            const fbm = smoothNoise2(x * 0.0625, y * 0.0625, 16) * 0.55
                      + smoothNoise2(x * 0.125,  y * 0.125,  32) * 0.30
                      + smoothNoise2(x * 0.25,   y * 0.25,   64) * 0.15;
            const v = Math.round(205 + (fbm - 0.5) * 34);
            const o = (y * 256 + x) * 4;
            pd[o] = v; pd[o + 1] = v; pd[o + 2] = v; pd[o + 3] = 255;
          }
        }
        pg.putImageData(pid, 0, 0);
      }
      const plasterPBR = synthesizeNormalAndRoughnessMaps(plasterCanvas, 0.55, 0.76, 0.92, 4, 4);"""
assert old_boucle_plaster in upg, "Missing old_boucle_plaster"
upg = upg.replace(old_boucle_plaster, new_boucle_plaster, 1)

# Brighten interior wall gradient textures to match Reference Penthouse!
old_wall_ao = """        ivoryWallTex: makeWallAOTex("#e7d9c0", "#f4e8d2", "#d5bfa0"),
        sageWallTex: makeWallAOTex("#6c7e64", "#7c8f73", "#5c6e55"),
        blueWallTex: makeWallAOTex("#7796b6", "#88a7c7", "#6685a5")"""
new_wall_ao = """        ivoryWallTex: makeWallAOTex("#f0e7d8", "#faf3e8", "#e4d6c0"),
        sageWallTex: makeWallAOTex("#95a68a", "#a7b89c", "#85967a"),
        blueWallTex: makeWallAOTex("#a2bed8", "#b4d0ea", "#90acc6")"""
assert old_wall_ao in upg
upg = upg.replace(old_wall_ao, new_wall_ao, 1)

# 3C. Full-Sphere Panorama Sky + Horizon Ground & Luminous Studio Cyclorama + Smooth Concrete + Soft Feathered Sunbeam!
old_sky_studio = """      const skyGeo = new THREE.CylinderGeometry(5800, 5800, 3600, 64, 1, true);
      skyGeo.scale(-1, 1, 1); skyGeo.userData.shared = true;
      const skyMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
      skyMat.userData = { shared: true };
      const vistaImg = document.getElementById("skylineVistaImg");
      if (vistaImg && vistaImg.src) {
        new THREE.TextureLoader().load(vistaImg.src, tex => {
          tex.encoding = THREE.sRGBEncoding;
          tex.wrapS = THREE.RepeatWrapping; tex.repeat.set(2, 1);
          tex.userData = { shared: true };
          skyMat.map = tex; skyMat.needsUpdate = true;
          state.accumDirty = true;
          renderPhotorealFrame();
        });
      }
      const skyDome = new THREE.Mesh(skyGeo, skyMat);
      skyDome.position.y = 450;
      scene.add(skyDome);

      // Studio Cyclorama Softbox Backdrop Texture (Bright center stage fading softly at horizon!)
      const cycCanvas = document.createElement("canvas");
      cycCanvas.width = 512; cycCanvas.height = 512;
      const cycG = cycCanvas.getContext("2d");
      const cycRad = cycG.createRadialGradient(256, 256, 30, 256, 256, 256);
      cycRad.addColorStop(0.0, "#eef3f8");
      cycRad.addColorStop(0.55, "#dde5ee");
      cycRad.addColorStop(1.0, "#c8d3df");
      cycG.fillStyle = cycRad; cycG.fillRect(0, 0, 512, 512);
      const cycTex = new THREE.CanvasTexture(cycCanvas);
      cycTex.encoding = THREE.sRGBEncoding; cycTex.userData = { shared: true };

      const tablePlaneGeo = new THREE.PlaneGeometry(18000, 18000); tablePlaneGeo.userData.shared = true;
      const tablePlaneMat = new THREE.MeshStandardMaterial({ map: cycTex, color: 0xffffff, roughness: 0.90, metalness: 0.0 });
      tablePlaneMat.userData = { shared: true };
      const tablePlane = new THREE.Mesh(tablePlaneGeo, tablePlaneMat);
      tablePlane.rotation.x = -Math.PI / 2;
      tablePlane.position.y = -8;
      tablePlane.receiveShadow = false;
      scene.add(tablePlane);"""

new_sky_studio = """      // Procedural Equirectangular Day / Golden-Hour / Night Han-River Skyline Backdrop (Zero Yellow Void!)
      const buildVistaBackdropTex = (mode) => {
        const c = document.createElement("canvas");
        c.width = 1024; c.height = 512;
        const g = c.getContext("2d");
        const skyGr = g.createLinearGradient(0, 0, 0, 512);
        if (mode === "golden") {
          skyGr.addColorStop(0.00, "#3b4d7a");
          skyGr.addColorStop(0.28, "#8c6b8e");
          skyGr.addColorStop(0.46, "#e8926b");
          skyGr.addColorStop(0.54, "#ffd28a");
          skyGr.addColorStop(0.58, "#c87d55");
          skyGr.addColorStop(0.75, "#4c546e");
          skyGr.addColorStop(1.00, "#2b3347");
        } else if (mode === "night") {
          skyGr.addColorStop(0.00, "#090e1a");
          skyGr.addColorStop(0.48, "#16243d");
          skyGr.addColorStop(0.55, "#1f3252");
          skyGr.addColorStop(0.72, "#101a2c");
          skyGr.addColorStop(1.00, "#080d18");
        } else {
          skyGr.addColorStop(0.00, "#7eb0df");
          skyGr.addColorStop(0.42, "#bcd9f2");
          skyGr.addColorStop(0.54, "#e8eff6");
          skyGr.addColorStop(0.62, "#9ab6ce");
          skyGr.addColorStop(0.82, "#7f9bb4");
          skyGr.addColorStop(1.00, "#688299");
        }
        g.fillStyle = skyGr; g.fillRect(0, 0, 1024, 512);
        // Subtle distant Seoul Han-River skyline silhouette + river shimmer around horizon y=276
        const bCol = mode === "night" ? "#0d1526" : (mode === "golden" ? "#3d354b" : "#8fa4b8");
        g.fillStyle = bCol;
        for (let bx = 0; bx < 1024; bx += 18) {
          const bh = 12 + ((bx * 37) % 44) + (bx % 72 === 0 ? 28 : 0);
          g.fillRect(bx, 276 - bh, 15, bh);
          if (mode !== "day") {
            g.fillStyle = mode === "night" ? "rgba(255,214,138,0.65)" : "rgba(255,224,160,0.35)";
            for (let wy = 276 - bh + 4; wy < 272; wy += 6) {
              if ((bx + wy) % 3 === 0) g.fillRect(bx + 3, wy, 8, 2);
            }
            g.fillStyle = bCol;
          }
        }
        const t = new THREE.CanvasTexture(c);
        t.encoding = THREE.sRGBEncoding;
        t.userData = { shared: true };
        return t;
      };
      const vistaTexSet = {
        day: buildVistaBackdropTex("day"),
        golden: buildVistaBackdropTex("golden"),
        night: buildVistaBackdropTex("night")
      };

      const skyGeo = new THREE.CylinderGeometry(6400, 6400, 5200, 64, 1, false);
      skyGeo.scale(-1, 1, 1); skyGeo.userData.shared = true;
      const skyMat = new THREE.MeshBasicMaterial({ map: vistaTexSet.day, color: 0xffffff });
      skyMat.userData = { shared: true, vistaTexSet };
      const skyDome = new THREE.Mesh(skyGeo, skyMat);
      skyDome.position.y = 320;
      scene.add(skyDome);

      // Luminous Gallery-White Studio Cyclorama Softbox Backdrop (Matches Reference Illustration #1!)
      const cycCanvas = document.createElement("canvas");
      cycCanvas.width = 512; cycCanvas.height = 512;
      const cycG = cycCanvas.getContext("2d");
      const cycRad = cycG.createRadialGradient(256, 256, 28, 256, 256, 256);
      cycRad.addColorStop(0.0, "#f8fafc");
      cycRad.addColorStop(0.58, "#edf1f6");
      cycRad.addColorStop(1.0, "#dfe6ee");
      cycG.fillStyle = cycRad; cycG.fillRect(0, 0, 512, 512);
      const cycTex = new THREE.CanvasTexture(cycCanvas);
      cycTex.encoding = THREE.sRGBEncoding; cycTex.userData = { shared: true };

      const tablePlaneGeo = new THREE.PlaneGeometry(18000, 18000); tablePlaneGeo.userData.shared = true;
      const tablePlaneMat = new THREE.MeshStandardMaterial({
        map: cycTex, color: 0xffffff, emissive: 0xdce3ec, emissiveIntensity: 0.36, roughness: 0.88, metalness: 0.0
      });
      tablePlaneMat.userData = { shared: true };
      const tablePlane = new THREE.Mesh(tablePlaneGeo, tablePlaneMat);
      tablePlane.rotation.x = -Math.PI / 2;
      tablePlane.position.y = -8;
      tablePlane.receiveShadow = true;
      scene.add(tablePlane);"""
assert old_sky_studio in upg, "Missing old_sky_studio"
upg = upg.replace(old_sky_studio, new_sky_studio, 1)

# Smooth non-LCG concrete & feathered volumetric sunbeam + balanced architectural daylight rig!
old_conc_lights = """      const concCanvas = document.createElement("canvas");
      concCanvas.width = 256; concCanvas.height = 256;
      const cg = concCanvas.getContext("2d");
      cg.fillStyle = "#8a929b"; cg.fillRect(0, 0, 256, 256);
      for (let i = 0; i < 4200; i++) {
        const x = (i * 53) % 256, y = (i * 97) % 256;
        cg.fillStyle = i % 2 === 0 ? "rgba(255,255,255,0.16)" : "rgba(38,44,52,0.24)";
        cg.fillRect(x, y, 4, 3);
      }
      const concreteTex = new THREE.CanvasTexture(concCanvas);
      concreteTex.encoding = THREE.sRGBEncoding; concreteTex.userData = { shared: true };
      const concPBR = synthesizeNormalAndRoughnessMaps(concCanvas, 2.2, 0.68, 0.95, 1, 1);

      const softShadCanvas = document.createElement("canvas");
      softShadCanvas.width = 512; softShadCanvas.height = 512;
      const sg = softShadCanvas.getContext("2d");
      const sgrad = sg.createRadialGradient(225, 256, 36, 285, 256, 248);
      sgrad.addColorStop(0.0, "rgba(15, 23, 36, 0.58)");
      sgrad.addColorStop(0.45, "rgba(22, 32, 48, 0.32)");
      sgrad.addColorStop(0.76, "rgba(32, 42, 58, 0.12)");
      sgrad.addColorStop(1.0, "rgba(32, 42, 58, 0.0)");
      sg.fillStyle = sgrad; sg.fillRect(0, 0, 512, 512);
      const softShadTex = new THREE.CanvasTexture(softShadCanvas); softShadTex.userData = { shared: true };
      const studioSoftShadowMat = new THREE.MeshBasicMaterial({ map: softShadTex, transparent: true, depthWrite: false });
      studioSoftShadowMat.userData = { shared: true };

      // High-Contrast Architectural Chiaroscuro Lighting Rig!
      const hemiLight = new THREE.HemisphereLight(0xf8fafc, 0xc29363, 0.30);
      hemiLight.position.set(0, 2200, 0);
      scene.add(hemiLight);

      const coolSkyFill = new THREE.DirectionalLight(0xa8ccf0, 0.34);
      coolSkyFill.position.set(1850, 1500, -1100);
      scene.add(coolSkyFill);

      const warmBounceFill = new THREE.DirectionalLight(0xffdfad, 0.24);
      warmBounceFill.position.set(-1200, 620, 1600);
      scene.add(warmBounceFill);

      const sunLight = new THREE.DirectionalLight(0xffcf88, 2.85);
      sunLight.castShadow = true;
      const shadRes = isSoftwareGL ? 1024 : 2048;
      sunLight.shadow.mapSize.width = shadRes;
      sunLight.shadow.mapSize.height = shadRes;
      sunLight.shadow.camera.near = 200;
      sunLight.shadow.camera.far = 7200;
      sunLight.shadow.camera.left = -1280;
      sunLight.shadow.camera.right = 1280;
      sunLight.shadow.camera.top = 1280;
      sunLight.shadow.camera.bottom = -1280;
      sunLight.shadow.bias = -0.00018;
      sunLight.shadow.radius = 2.6;
      scene.add(sunLight);

      const roomLights = [];
      for (let i = 0; i < 3; i++) {
        const pl = new THREE.PointLight(0xffc978, 0.42, 1550, 1.5);
        scene.add(pl);
        roomLights.push(pl);
      }

      const beamCanvas = document.createElement("canvas");
      beamCanvas.width = 256; beamCanvas.height = 256;
      const bgc = beamCanvas.getContext("2d");
      const bgr = bgc.createLinearGradient(0, 0, 0, 256);
      bgr.addColorStop(0.0, "rgba(255, 206, 88, 0.05)");
      bgr.addColorStop(0.24, "rgba(255, 212, 98, 0.34)");
      bgr.addColorStop(0.75, "rgba(255, 214, 104, 0.26)");
      bgr.addColorStop(1.0, "rgba(255, 204, 82, 0.08)");
      bgc.fillStyle = bgr; bgc.fillRect(0, 0, 256, 256);"""

new_conc_lights = """      const concCanvas = document.createElement("canvas");
      concCanvas.width = 256; concCanvas.height = 256;
      const cg = concCanvas.getContext("2d");
      cg.fillStyle = "#b2b8bf"; cg.fillRect(0, 0, 256, 256);
      const cid = cg.createImageData ? cg.createImageData(256, 256) : null;
      if (cid && cid.data) {
        const cd = cid.data;
        for (let i = 0; i < 256 * 256; i++) {
          const r = Math.sin(i * 12.9898) * 43758.5453;
          const v = 172 + Math.round(((r - Math.floor(r)) - 0.5) * 28);
          cd[i * 4] = v; cd[i * 4 + 1] = v + 2; cd[i * 4 + 2] = v + 5; cd[i * 4 + 3] = 255;
        }
        cg.putImageData(cid, 0, 0);
      }
      const concreteTex = new THREE.CanvasTexture(concCanvas);
      concreteTex.encoding = THREE.sRGBEncoding; concreteTex.userData = { shared: true };
      const concPBR = synthesizeNormalAndRoughnessMaps(concCanvas, 0.95, 0.68, 0.94, 2, 2);

      const softShadCanvas = document.createElement("canvas");
      softShadCanvas.width = 512; softShadCanvas.height = 512;
      const sg = softShadCanvas.getContext("2d");
      const sgrad = sg.createRadialGradient(240, 256, 40, 275, 256, 248);
      sgrad.addColorStop(0.0, "rgba(24, 34, 48, 0.34)");
      sgrad.addColorStop(0.48, "rgba(30, 42, 58, 0.16)");
      sgrad.addColorStop(0.78, "rgba(38, 50, 68, 0.05)");
      sgrad.addColorStop(1.0, "rgba(38, 50, 68, 0.0)");
      sg.fillStyle = sgrad; sg.fillRect(0, 0, 512, 512);
      const softShadTex = new THREE.CanvasTexture(softShadCanvas); softShadTex.userData = { shared: true };
      const studioSoftShadowMat = new THREE.MeshBasicMaterial({ map: softShadTex, transparent: true, depthWrite: false });
      studioSoftShadowMat.userData = { shared: true };

      // Natural Architectural Daylight + Sky Bounce Rig!
      const hemiLight = new THREE.HemisphereLight(0xf6f9ff, 0xdfc6a8, 0.72);
      hemiLight.position.set(0, 2200, 0);
      scene.add(hemiLight);

      const coolSkyFill = new THREE.DirectionalLight(0xdbeafe, 0.46);
      coolSkyFill.position.set(1850, 1650, -1100);
      scene.add(coolSkyFill);

      const warmBounceFill = new THREE.DirectionalLight(0xffe8c8, 0.36);
      warmBounceFill.position.set(-1200, 780, 1600);
      scene.add(warmBounceFill);

      const sunLight = new THREE.DirectionalLight(0xfff0d6, 2.35);
      sunLight.castShadow = true;
      const shadRes = isSoftwareGL ? 1024 : 2048;
      sunLight.shadow.mapSize.width = shadRes;
      sunLight.shadow.mapSize.height = shadRes;
      sunLight.shadow.camera.near = 200;
      sunLight.shadow.camera.far = 7200;
      sunLight.shadow.camera.left = -1280;
      sunLight.shadow.camera.right = 1280;
      sunLight.shadow.camera.top = 1280;
      sunLight.shadow.camera.bottom = -1280;
      sunLight.shadow.bias = -0.00025;
      sunLight.shadow.radius = 2.8;
      scene.add(sunLight);

      const roomLights = [];
      for (let i = 0; i < 3; i++) {
        const pl = new THREE.PointLight(0xffd28e, 0.48, 1650, 1.5);
        scene.add(pl);
        roomLights.push(pl);
      }

      const beamCanvas = document.createElement("canvas");
      beamCanvas.width = 256; beamCanvas.height = 256;
      const bgc = beamCanvas.getContext("2d");
      const bid = bgc.createImageData ? bgc.createImageData(256, 256) : null;
      if (bid && bid.data) {
        const bd = bid.data;
        for (let y = 0; y < 256; y++) {
          const vy = y / 255;
          const ay = Math.sin(Math.PI * Math.pow(vy, 0.85)) * (1.0 - vy * 0.35);
          for (let x = 0; x < 256; x++) {
            const vx = x / 255;
            const ax = Math.pow(Math.sin(Math.PI * vx), 0.55);
            const alpha = Math.max(0, Math.min(1, ay * ax * 0.34));
            const o = (y * 256 + x) * 4;
            bd[o] = 255; bd[o + 1] = 222; bd[o + 2] = 126; bd[o + 3] = Math.round(alpha * 255);
          }
        }
        bgc.putImageData(bid, 0, 0);
      } else {
        bgc.fillStyle = "rgba(255, 220, 120, 0.22)";
        bgc.fillRect(0, 0, 256, 256);
      }"""
assert old_conc_lights in upg, "Missing old_conc_lights"
upg = upg.replace(old_conc_lights, new_conc_lights, 1)

# 3D. Lower plaster normalScale + crisp bright ivory cutaway wallCaps + pastel Dollhouse walls!
old_wall_mats = """        wall: enhancePhysicalMaterial(new THREE.MeshStandardMaterial({
          map: texLib.ivoryWallTex, normalMap: texLib.plasterNormalMap, normalScale: new THREE.Vector2(0.24, 0.24),
          roughness: 0.82, metalness: 0.01, envMapIntensity: 0.36
        }), { diffuseRoughness: 0.82 }),
        pureWhiteWall: enhancePhysicalMaterial(new THREE.MeshStandardMaterial({
          color: 0xf4f6f7, normalMap: texLib.plasterNormalMap, normalScale: new THREE.Vector2(0.18, 0.18),
          roughness: 0.84, metalness: 0.01, envMapIntensity: 0.34
        }), { diffuseRoughness: 0.82 }),
        archShade: enhancePhysicalMaterial(new THREE.MeshStandardMaterial({ color: 0xd4be9e, roughness: 0.86, metalness: 0.01 }), { diffuseRoughness: 0.85 }),
        sageWall: enhancePhysicalMaterial(new THREE.MeshStandardMaterial({
          map: texLib.sageWallTex, normalMap: texLib.plasterNormalMap, normalScale: new THREE.Vector2(0.24, 0.24),
          roughness: 0.78, metalness: 0.01, envMapIntensity: 0.35
        }), { diffuseRoughness: 0.78 }),
        dollhouseMint: enhancePhysicalMaterial(new THREE.MeshStandardMaterial({
          color: 0x8fb09b, normalMap: texLib.plasterNormalMap, normalScale: new THREE.Vector2(0.18, 0.18), roughness: 0.74, metalness: 0.01
        }), { diffuseRoughness: 0.65 }),
        dollhouseBlue: enhancePhysicalMaterial(new THREE.MeshStandardMaterial({
          color: 0x8daec6, normalMap: texLib.plasterNormalMap, normalScale: new THREE.Vector2(0.18, 0.18), roughness: 0.74, metalness: 0.01
        }), { diffuseRoughness: 0.65 }),
        skyBlueWall: enhancePhysicalMaterial(new THREE.MeshStandardMaterial({
          map: texLib.blueWallTex, normalMap: texLib.plasterNormalMap, normalScale: new THREE.Vector2(0.24, 0.24),
          roughness: 0.76, metalness: 0.01, envMapIntensity: 0.36
        }), { diffuseRoughness: 0.75 }),
        skyBlueMolding: enhancePhysicalMaterial(new THREE.MeshStandardMaterial({ color: 0x9ab7d3, roughness: 0.62, metalness: 0.02 }), { clearcoat: 0.18 }),
        concrete: enhancePhysicalMaterial(new THREE.MeshStandardMaterial({
          map: concreteTex, normalMap: concPBR.normalMap, normalScale: new THREE.Vector2(0.62, 0.62),
          roughnessMap: concPBR.roughnessMap, roughness: 0.92, metalness: 0.05
        }), { diffuseRoughness: 0.92 }),
        wallCap: enhancePhysicalMaterial(new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.42, metalness: 0.02, envMapIntensity: 0.3 }), { areaReceive: 0.0 }),
        wallCapBorder: enhancePhysicalMaterial(new THREE.MeshStandardMaterial({ color: 0x64748b, roughness: 0.48, metalness: 0.16 }), { areaReceive: 0.0 }),"""

new_wall_mats = """        wall: enhancePhysicalMaterial(new THREE.MeshStandardMaterial({
          map: texLib.ivoryWallTex, normalMap: texLib.plasterNormalMap, normalScale: new THREE.Vector2(0.08, 0.08),
          roughness: 0.80, metalness: 0.01, envMapIntensity: 0.46
        }), { diffuseRoughness: 0.78 }),
        pureWhiteWall: enhancePhysicalMaterial(new THREE.MeshStandardMaterial({
          color: 0xf8f9fa, normalMap: texLib.plasterNormalMap, normalScale: new THREE.Vector2(0.06, 0.06),
          roughness: 0.82, metalness: 0.01, envMapIntensity: 0.44
        }), { diffuseRoughness: 0.78 }),
        archShade: enhancePhysicalMaterial(new THREE.MeshStandardMaterial({ color: 0xe5d6be, roughness: 0.84, metalness: 0.01 }), { diffuseRoughness: 0.80 }),
        sageWall: enhancePhysicalMaterial(new THREE.MeshStandardMaterial({
          map: texLib.sageWallTex, normalMap: texLib.plasterNormalMap, normalScale: new THREE.Vector2(0.08, 0.08),
          roughness: 0.76, metalness: 0.01, envMapIntensity: 0.44
        }), { diffuseRoughness: 0.74 }),
        dollhouseMint: enhancePhysicalMaterial(new THREE.MeshStandardMaterial({
          color: 0xb7ccb9, normalMap: texLib.plasterNormalMap, normalScale: new THREE.Vector2(0.07, 0.07), roughness: 0.72, metalness: 0.01
        }), { diffuseRoughness: 0.62 }),
        dollhouseBlue: enhancePhysicalMaterial(new THREE.MeshStandardMaterial({
          color: 0xb6cedd, normalMap: texLib.plasterNormalMap, normalScale: new THREE.Vector2(0.07, 0.07), roughness: 0.72, metalness: 0.01
        }), { diffuseRoughness: 0.62 }),
        skyBlueWall: enhancePhysicalMaterial(new THREE.MeshStandardMaterial({
          map: texLib.blueWallTex, normalMap: texLib.plasterNormalMap, normalScale: new THREE.Vector2(0.08, 0.08),
          roughness: 0.74, metalness: 0.01, envMapIntensity: 0.45
        }), { diffuseRoughness: 0.72 }),
        skyBlueMolding: enhancePhysicalMaterial(new THREE.MeshStandardMaterial({ color: 0xb2cde5, roughness: 0.58, metalness: 0.02 }), { clearcoat: 0.18 }),
        concrete: enhancePhysicalMaterial(new THREE.MeshStandardMaterial({
          map: concreteTex, normalMap: concPBR.normalMap, normalScale: new THREE.Vector2(0.28, 0.28),
          roughnessMap: concPBR.roughnessMap, roughness: 0.88, metalness: 0.04
        }), { diffuseRoughness: 0.88 }),
        wallCap: enhancePhysicalMaterial(new THREE.MeshStandardMaterial({
          color: 0xfbfaf7, emissive: 0xf6f4ee, emissiveIntensity: 0.20, roughness: 0.38, metalness: 0.01, envMapIntensity: 0.4
        }), { areaReceive: 0.0 }),
        wallCapBorder: enhancePhysicalMaterial(new THREE.MeshStandardMaterial({ color: 0xcbd5e1, roughness: 0.46, metalness: 0.12 }), { areaReceive: 0.0 }),"""
assert old_wall_mats in upg, "Missing old_wall_mats"
upg = upg.replace(old_wall_mats, new_wall_mats, 1)

# 3E. Clean Photorealistic Floors: show teal aura ring ONLY when actively dragging, in 2D top view, in Diagram scenario, or when drawer is open!
old_aura_cond = """      const sf = state.furniture.find(x => x.id === state.selectedId);
      if (state.showAura && sf) {"""
new_aura_cond = """      const sf = state.furniture.find(x => x.id === state.selectedId);
      const drawerOpen = !document.getElementById("workspaceGrid")?.classList.contains("drawer-closed");
      const showCleanFloorAura = state.showAura && sf && (pointerState.kind === "drag_furn" || state.camera.view === "top" || isDiagram || drawerOpen);
      if (showCleanFloorAura) {"""
assert old_aura_cond in upg
upg = upg.replace(old_aura_cond, new_aura_cond, 1)

# 3F. Refine matComposite exposure (1.08), gentle AO floor (0.18 so corners have crisp depth without muddying midtones!), and crisp Dollhouse Tilt-Shift band!
old_comp_ao = """          vec3 sampleSceneLinearWithAO(vec2 uv) {
            vec3 col = texture2D(tScene, uv).rgb;
            if (uAOEnabled > 0.5) {
              float ao = texture2D(tAO, uv).r;
              float aoPow = clamp(pow(ao, uAOIntensity), 0.10, 1.0);
              vec3 warmBounceTint = mix(vec3(0.88, 0.82, 0.75), vec3(1.0), aoPow);
              col *= aoPow * warmBounceTint;
              // Add subtle HDR window/lamp optical halation bloom
              col += texture2D(tBloom, uv).rgb * 0.22;
            }
            return col;
          }"""

new_comp_ao = """          vec3 sampleSceneLinearWithAO(vec2 uv) {
            vec3 col = texture2D(tScene, uv).rgb;
            if (uAOEnabled > 0.5) {
              float ao = texture2D(tAO, uv).r;
              float aoPow = clamp(pow(ao, uAOIntensity), 0.22, 1.0);
              vec3 warmBounceTint = mix(vec3(0.92, 0.88, 0.83), vec3(1.0), aoPow);
              col *= aoPow * warmBounceTint;
              col += texture2D(tBloom, uv).rgb * 0.20;
            }
            return col;
          }"""
assert old_comp_ao in upg
upg = upg.replace(old_comp_ao, new_comp_ao, 1)

old_tilt = """              if (uLensMode < 1.5) {
                float bandDist = abs((vUv.y - 0.50) + (vUv.x - 0.5) * 0.10);
                coc = smoothstep(0.16, 0.49, bandDist) * uAperture * 6.2;"""
new_tilt = """              if (uLensMode < 1.5) {
                float bandDist = abs((vUv.y - 0.50) + (vUv.x - 0.5) * 0.08);
                coc = smoothstep(0.25, 0.52, bandDist) * uAperture * 4.8;"""
assert old_tilt in upg
upg = upg.replace(old_tilt, new_tilt, 1)

# 3G. Update renderPhotorealFrame lighting & sky panorama switching (Penthouse, Dollhouse, Diagram, Golden Hour, Night)!
old_render_lighting = """      if (isDollhouse) {
        baseSunPos = { x: 1450, y: 920, z: -1550 };
        penumbraRadius = 56;
        sunLight.shadow.camera.left = -520; sunLight.shadow.camera.right = 520;
        sunLight.shadow.camera.top = 520; sunLight.shadow.camera.bottom = -520;
        sunLight.shadow.camera.updateProjectionMatrix();
        scene.background.setHex(isNight ? 0x1b2434 : 0xdfd5c5);
        if (mats.tablePlane) {
          mats.tablePlane.material.map = mats.draftingDeskTex;
          mats.tablePlane.material.color.setHex(isNight ? 0x64748b : 0xffffff);
          mats.tablePlane.material.needsUpdate = true;
        }
        sunLight.intensity = (isNight ? 0.35 : 2.75) * blindFactor;
        sunLight.color.setHex(isNight ? 0x93c5fd : 0xffd088);
        hemiLight.intensity = isNight ? 0.24 : 0.34;
        coolSkyFill.intensity = 0.22;
        warmBounceFill.intensity = 0.24;
        roomLights.forEach(pl => { pl.intensity = isNight ? 1.25 : 0.25; });
        sharedOpticalUniforms.uWinCenter.value.set(85, 161, -rd / 2 - 5);
        sharedOpticalUniforms.uWinRight.value.set(1, 0, 0);
        sharedOpticalUniforms.uWinUp.value.set(0, 1, 0);
        sharedOpticalUniforms.uWinHalf.value.set(67, 85);
        sharedOpticalUniforms.uWinColor.value.set(0.75 * blindFactor, 0.62 * blindFactor, 0.46 * blindFactor);
      } else if (isDiagram) {
        baseSunPos = { x: -1650, y: 1480, z: 420 };
        penumbraRadius = 58;
        sunLight.shadow.camera.left = -560; sunLight.shadow.camera.right = 560;
        sunLight.shadow.camera.top = 560; sunLight.shadow.camera.bottom = -560;
        sunLight.shadow.camera.updateProjectionMatrix();
        scene.background.setHex(isNight ? 0x182232 : 0xdbe6e4);
        if (mats.tablePlane) {
          mats.tablePlane.material.map = null;
          mats.tablePlane.material.color.setHex(isNight ? 0x1e293b : 0xdbe6e4);
          mats.tablePlane.material.needsUpdate = true;
        }
        sunLight.intensity = (isNight ? 0.32 : 1.95) * blindFactor;
        sunLight.color.setHex(0xfff1d6);
        hemiLight.intensity = 0.46;
        coolSkyFill.intensity = 0.30;
        warmBounceFill.intensity = 0.22;
        roomLights.forEach(pl => { pl.intensity = 0.18; });
        sharedOpticalUniforms.uWinCenter.value.set(-rw / 2 - 9, 142, 40);
        sharedOpticalUniforms.uWinRight.value.set(0, 0, 1);
        sharedOpticalUniforms.uWinUp.value.set(0, 1, 0);
        sharedOpticalUniforms.uWinHalf.value.set(105, 100);
        sharedOpticalUniforms.uWinColor.value.set(0.58 * blindFactor, 0.54 * blindFactor, 0.48 * blindFactor);
      } else {
        const altR = Math.max(-0.2, sol.altDeg * Math.PI / 180);
        const azOff = (state.sun.hour - 15.5) * 0.24;
        const sunDist = 3450;
        baseSunPos = {
          x: -Math.cos(altR) * Math.cos(azOff) * sunDist,
          y: Math.max(260, Math.sin(altR) * sunDist * 0.96),
          z: Math.cos(altR) * (0.41 - Math.sin(azOff) * 0.55) * sunDist
        };
        penumbraRadius = 120;
        sunLight.shadow.camera.left = -1280; sunLight.shadow.camera.right = 1280;
        sunLight.shadow.camera.top = 1280; sunLight.shadow.camera.bottom = -1280;
        sunLight.shadow.camera.updateProjectionMatrix();

        sharedOpticalUniforms.uWinCenter.value.set(-rw / 2, rh * 0.5, 0);
        sharedOpticalUniforms.uWinRight.value.set(0, 0, 1);
        sharedOpticalUniforms.uWinUp.value.set(0, 1, 0);
        sharedOpticalUniforms.uWinHalf.value.set(rd * 0.46, rh * 0.44);

        if (isNight) {
          scene.background.setHex(0x131b2b);
          if (mats.tablePlane) {
            mats.tablePlane.material.map = null;
            mats.tablePlane.material.color.setHex(0x182234);
            mats.tablePlane.material.needsUpdate = true;
          }
          sunLight.intensity = 0.12;
          sunLight.color.setHex(0x60a5fa);
          hemiLight.intensity = 0.18;
          coolSkyFill.intensity = 0.14;
          warmBounceFill.intensity = 0.12;
          skyMat.color.setHex(0x283858);
          roomLights.forEach((pl, idx) => {
            pl.intensity = state.theme === "neon" ? 1.85 : 1.65;
            pl.color.setHex(state.theme === "neon" && idx === 1 ? 0x38bdf8 : 0xffc875);
          });
          sharedOpticalUniforms.uWinColor.value.set(0.08, 0.14, 0.28);
        } else {
          const isGolden = sol.altDeg > 0 && sol.altDeg < 19;
          const bgHex = showSkyPanorama ? (isGolden ? 0xfde68a : 0xdbeafe) : 0xd5dde6;
          scene.background.setHex(bgHex);
          if (mats.tablePlane) {
            mats.tablePlane.material.map = mats.cycTex;
            mats.tablePlane.material.color.setHex(0xffffff);
            mats.tablePlane.material.needsUpdate = true;
          }
          sunLight.intensity = (isGolden ? 3.10 : 2.82) * blindFactor;
          sunLight.color.setHex(isGolden ? 0xffae5c : 0xffcf88);
          hemiLight.intensity = 0.28;
          coolSkyFill.intensity = 0.34;
          warmBounceFill.intensity = 0.26 * blindFactor;
          skyMat.color.setHex(isGolden ? 0xffe4c4 : 0xffffff);
          roomLights.forEach((pl, idx) => {
            pl.intensity = idx === 2 ? 0.55 : 0.35;
            pl.color.setHex(0xffc978);
          });
          sharedOpticalUniforms.uWinColor.value.set(
            (isGolden ? 0.85 : 0.66) * blindFactor,
            (isGolden ? 0.55 : 0.58) * blindFactor,
            (isGolden ? 0.32 : 0.48) * blindFactor
          );
        }
      }"""

new_render_lighting = """      const vSet = skyMat.userData?.vistaTexSet;
      if (isDollhouse) {
        baseSunPos = { x: 1450, y: 980, z: -1520 };
        penumbraRadius = 56;
        sunLight.shadow.camera.left = -520; sunLight.shadow.camera.right = 520;
        sunLight.shadow.camera.top = 520; sunLight.shadow.camera.bottom = -520;
        sunLight.shadow.camera.updateProjectionMatrix();
        scene.background.setHex(isNight ? 0x1b2434 : 0xe8dfd1);
        if (mats.tablePlane) {
          mats.tablePlane.visible = true;
          mats.tablePlane.material.map = mats.draftingDeskTex;
          mats.tablePlane.material.color.setHex(isNight ? 0x64748b : 0xffffff);
          mats.tablePlane.material.emissive.setHex(isNight ? 0x000000 : 0xdecbb2);
          mats.tablePlane.material.emissiveIntensity = isNight ? 0.0 : 0.14;
          mats.tablePlane.material.needsUpdate = true;
        }
        sunLight.intensity = (isNight ? 0.35 : 2.35) * blindFactor;
        sunLight.color.setHex(isNight ? 0x93c5fd : 0xffdfab);
        hemiLight.intensity = isNight ? 0.26 : 0.68;
        coolSkyFill.intensity = 0.36;
        warmBounceFill.intensity = 0.34;
        roomLights.forEach(pl => { pl.intensity = isNight ? 1.25 : 0.32; });
        sharedOpticalUniforms.uWinCenter.value.set(85, 161, -rd / 2 - 5);
        sharedOpticalUniforms.uWinRight.value.set(1, 0, 0);
        sharedOpticalUniforms.uWinUp.value.set(0, 1, 0);
        sharedOpticalUniforms.uWinHalf.value.set(67, 85);
        sharedOpticalUniforms.uWinColor.value.set(0.75 * blindFactor, 0.62 * blindFactor, 0.46 * blindFactor);
      } else if (isDiagram) {
        baseSunPos = { x: -1650, y: 1520, z: 420 };
        penumbraRadius = 58;
        sunLight.shadow.camera.left = -560; sunLight.shadow.camera.right = 560;
        sunLight.shadow.camera.top = 560; sunLight.shadow.camera.bottom = -560;
        sunLight.shadow.camera.updateProjectionMatrix();
        scene.background.setHex(isNight ? 0x182232 : 0xeaf1ef);
        if (mats.tablePlane) {
          mats.tablePlane.visible = true;
          mats.tablePlane.material.map = null;
          mats.tablePlane.material.color.setHex(isNight ? 0x1e293b : 0xeaf1ef);
          mats.tablePlane.material.emissive.setHex(isNight ? 0x000000 : 0xdde7e5);
          mats.tablePlane.material.emissiveIntensity = isNight ? 0.0 : 0.38;
          mats.tablePlane.material.needsUpdate = true;
        }
        sunLight.intensity = (isNight ? 0.32 : 1.85) * blindFactor;
        sunLight.color.setHex(0xfff5e4);
        hemiLight.intensity = 0.78;
        coolSkyFill.intensity = 0.42;
        warmBounceFill.intensity = 0.30;
        roomLights.forEach(pl => { pl.intensity = 0.24; });
        sharedOpticalUniforms.uWinCenter.value.set(-rw / 2 - 9, 142, 40);
        sharedOpticalUniforms.uWinRight.value.set(0, 0, 1);
        sharedOpticalUniforms.uWinUp.value.set(0, 1, 0);
        sharedOpticalUniforms.uWinHalf.value.set(105, 100);
        sharedOpticalUniforms.uWinColor.value.set(0.58 * blindFactor, 0.54 * blindFactor, 0.48 * blindFactor);
      } else {
        const altR = Math.max(-0.2, sol.altDeg * Math.PI / 180);
        const azOff = (state.sun.hour - 15.5) * 0.24;
        const sunDist = 3450;
        baseSunPos = {
          x: -Math.cos(altR) * Math.cos(azOff) * sunDist,
          y: Math.max(360, Math.sin(altR) * sunDist * 0.98),
          z: Math.cos(altR) * (0.41 - Math.sin(azOff) * 0.55) * sunDist
        };
        penumbraRadius = 120;
        sunLight.shadow.camera.left = -1280; sunLight.shadow.camera.right = 1280;
        sunLight.shadow.camera.top = 1280; sunLight.shadow.camera.bottom = -1280;
        sunLight.shadow.camera.updateProjectionMatrix();

        sharedOpticalUniforms.uWinCenter.value.set(-rw / 2, rh * 0.5, 0);
        sharedOpticalUniforms.uWinRight.value.set(0, 0, 1);
        sharedOpticalUniforms.uWinUp.value.set(0, 1, 0);
        sharedOpticalUniforms.uWinHalf.value.set(rd * 0.46, rh * 0.44);

        if (isNight) {
          scene.background.setHex(0x0f172a);
          if (vSet && skyMat.map !== vSet.night) { skyMat.map = vSet.night; skyMat.needsUpdate = true; }
          skyMat.color.setHex(0xffffff);
          if (mats.tablePlane) {
            mats.tablePlane.visible = true;
            mats.tablePlane.material.map = null;
            mats.tablePlane.material.color.setHex(0x131d31);
            mats.tablePlane.material.emissive.setHex(0x0a101d);
            mats.tablePlane.material.emissiveIntensity = 0.25;
            mats.tablePlane.material.needsUpdate = true;
          }
          sunLight.intensity = 0.16;
          sunLight.color.setHex(0x60a5fa);
          hemiLight.intensity = 0.26;
          coolSkyFill.intensity = 0.18;
          warmBounceFill.intensity = 0.14;
          roomLights.forEach((pl, idx) => {
            pl.intensity = state.theme === "neon" ? 2.15 : 1.95;
            pl.color.setHex(state.theme === "neon" && idx === 1 ? 0x38bdf8 : 0xffc875);
          });
          sharedOpticalUniforms.uWinColor.value.set(0.08, 0.14, 0.28);
        } else {
          const isGolden = sol.altDeg > 0 && sol.altDeg < 19;
          const bgHex = showSkyPanorama ? (isGolden ? 0xd99b78 : 0xcce0f4) : 0xe6ecf2;
          scene.background.setHex(bgHex);
          if (vSet) {
            const wantTex = isGolden ? vSet.golden : vSet.day;
            if (skyMat.map !== wantTex) { skyMat.map = wantTex; skyMat.needsUpdate = true; }
          }
          skyMat.color.setHex(0xffffff);
          if (mats.tablePlane) {
            mats.tablePlane.visible = !showSkyPanorama;
            mats.tablePlane.material.map = mats.cycTex;
            mats.tablePlane.material.color.setHex(0xffffff);
            mats.tablePlane.material.emissive.setHex(isGolden ? 0xe6dacb : 0xdde4ed);
            mats.tablePlane.material.emissiveIntensity = isGolden ? 0.26 : 0.38;
            mats.tablePlane.material.needsUpdate = true;
          }
          sunLight.intensity = (isGolden ? 2.65 : 2.30) * blindFactor;
          sunLight.color.setHex(isGolden ? 0xffb36b : 0xfff0d6);
          hemiLight.intensity = isGolden ? 0.56 : 0.76;
          coolSkyFill.intensity = isGolden ? 0.34 : 0.48;
          warmBounceFill.intensity = (isGolden ? 0.42 : 0.34) * blindFactor;
          roomLights.forEach((pl, idx) => {
            pl.intensity = idx === 2 ? 0.62 : 0.44;
            pl.color.setHex(0xffcf86);
          });
          sharedOpticalUniforms.uWinColor.value.set(
            (isGolden ? 0.85 : 0.66) * blindFactor,
            (isGolden ? 0.55 : 0.58) * blindFactor,
            (isGolden ? 0.32 : 0.48) * blindFactor
          );
        }
      }"""
assert old_render_lighting in upg, "Missing old_render_lighting"
upg = upg.replace(old_render_lighting, new_render_lighting, 1)

with open("upgrade_hyperrealism_v3.py", "w", encoding="utf-8") as f:
    f.write(upg)
print("[OK] Saved V4 upgrades to upgrade_hyperrealism_v3.py")
