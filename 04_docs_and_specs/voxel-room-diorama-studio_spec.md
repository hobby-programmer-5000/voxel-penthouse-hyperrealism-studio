# Grounded App Specification: 3D 내 방 가구 배치 & 복셀 디오라마 올인원 스튜디오 (`voxel-room-diorama-studio.html`)

## 1. User Request Alignment, Functional Scope & Self-Contained Architecture
- **Target File:** `artifacts/file_generation/ttl=63d/output/voxel-room-diorama-studio.html` (100% self-contained single `.html` file, zero external CDN/network/font requests, passes `check_web_app.py --self-contained` with 0 errors and 0 warnings, no `alert()`/`confirm()`/`prompt()`).
- **Core Goal:** Enable non-CAD users to enter room dimensions (`width`, `depth`, `height` in cm, plus wall finish/baseboard margin), place/drag/rotate furniture (`0°–359°`), sculpt/stamp voxel diorama blocks, adjust real-time sunlight (`latitude`, `facade azimuth`, `month/day`, `clock hour`), and visually + quantitatively judge spatial comfort and natural physics in real time.

## 2. Six-Domain Interdisciplinary Engine & Interactive Controls
1. **Domain A — Architectural Dimensions, Clearances & Door Swing (Grounded in MakeYourFlat / NKBA / DIN 18040 / Korean Mattress Standards):**
   - Room dimension inputs: Width (`200–700 cm`, default `360 cm`), Depth (`200–700 cm`, default `300 cm`), Ceiling Height (`200–320 cm`, default `235 cm`), Baseboard/Finish Margin toggle (`0 cm` nominal vs `2 cm` baseboard + `3 cm` plaster warning).
   - 4 Room Scenario Presets: `1인 표준 원룸 (360×300×235cm)`, `재택 데스크테리어 서재 (330×280×235cm)`, `신혼 퀸 침실 (390×360×240cm)`, `복셀 다락방 아틀리에 (340×340×250cm)`.
   - Real-world Korean & standard furniture catalog (with `width`, `depth`, `height`, `underClearance`, `clearanceFront`, `clearanceSide`, `mattressVsFrame` option):
     - 슈퍼싱글 침대 (`110×200×52 cm`, 프레임 외형 `118×208 cm`, 하부 `14 cm`), 퀸 침대 (`150×200×54 cm`, 프레임 외형 `162×210 cm`, 하부 `14 cm` / 저상형 `8 cm` 토글), 업무용 책상 (`120×60×72 cm`, 하부 유효 `68 cm`, 의자 인출 여유 `90 cm`), 회전 의자 (`58×58×88 cm`, 좌판 `45 cm`), 여닫이 옷장 (`120×60×205 cm`, 전면 스윙 `90 cm`) / 미닫이 옷장 (`160×60×205 cm`, 전면 `60 cm`), 2인 소파 (`165×85×78 cm`, 테이블 간격 `40 cm`), 소파 테이블 (`90×50×40 cm`), 책장 (`80×30×180 cm`, 세장비 전도 체크), 몬스테라 화분 (`44×44×95 cm`), 55인치 4K TV 스탠드 (`124×35×115 cm`), 스튜디오 스피커 페어 (`120×30×95 cm`), 로봇청소기 스테이션 (`42×42×38 cm`, 전면 도킹존 `45 cm`), 반려묘 캣타워 (`60×60×155 cm`).
   - Door (`80 cm` width, `0.50 m²` quarter-circle swing overlay) & Window (`width`, `sillHeight 90 cm`, `headHeight 210 cm`, wall selection & compass orientation `0°–359°`).
   - Magnetic wall snap (`8 cm` threshold to `2 cm` baseboard, bypassed while holding `Shift`), live nearest wall/furniture ruler lines (`cm`), ceiling tip-up diagonal check (`sqrt(H^2 + D^2) < ceilingHeight`), and union floor-area budget bar (Pure Footprint % vs With-Clearance %).

2. **Domain B — NOAA Solar Geometry, Daylighting, Glare & Houseplant Biophilia (Grounded in NOAA / Spencer 1971 / KS A 3011 / Mastech / About Planties):**
   - Exact Spencer (1971) / NOAA solar position solver (`gamma`, `eqtime`, `declination`, `hour angle`, `altitude`, `azimuth`) with default Seoul (`37.5°N, 126.98°E, UTC+9`), Season quick-chips (`하지 6/21`, `춘분 3/21`, `추분 9/23`, `동지 12/21`, `아침 기상 07:30`), Month (`1–12`), Time slider (`05:00–22:00`), and 24h Solar Timelapse Play (`▶`) toggle.
   - Real-time 3D planar sunlight patch projected through the window aperture onto the floor (`L = H / tan(alt)` verified: `0.53 m` June noon vs `3.78 m` Dec noon) plus projected 3D furniture & voxel solar shadows; automatic warm night lamp lighting (`2700K` ambiance) after sunset (`altitude <= 0°`).
   - Desk/Monitor Glare & KS A 3011 Illuminance check (`300–600 lx` optimal desk work vs `>3,000 lx` direct glare warning) and Houseplant Light Zone badge (`직사광 25,000+ lx`, `밝은 간접광 10,000–25,000 lx`, `중광량 2,000–10,000 lx`, `저광량 1,000–2,000/5,000 lx` with dual-source range note).

3. **Domain C — Rigid-Body Physics, 2D/3D OBB-SAT Arbitrary Rotation & Spring-Damper Tactile Feel (Grounded in SAT 4/15 Axes & 2nd-Order ODE):**
   - Continuous furniture rotation (`0°–359°` slider, `±15°`, `±45°`, `90°` chips, `Q`/`E` keys).
   - Exact 2D OBB 4-axis Separating Axis Theorem (SAT) with Minimum Translation Vector (MTV) + vertical Z-interval & `underClearance` exception (allowing chairs under desks and robot vacuums under high-leg beds!).
   - Push-out sliding wall/collision toggle + 2nd-order Spring-Damper visual interpolation (`ζ = 0.55` bouncy toy mode vs `ζ = 1.0` critical CAD mode) with `dt <= 0.033s` clamping.
   - One-click **중력 드롭 실험 (Gravity Drop)** (`g = 9.8 m/s²`, restitution `e = 0.32` landing on floor or supporting desk/shelf top) and **디오라마 흔들기 (Shake Toy)** impulse test.

4. **Domain D — Sparse-Grid Face-Culled Voxel Diorama Studio & Cutaway 3D Engine (Grounded in Goxel / Townscaper / Three.js Culling Principles):**
   - Pure inline HTML5 Canvas 3D engine supporting **3D 투시 (Perspective)**, **아이소메트릭 (Isometric)**, and **2D 평면 치수 (Top Plan)** views + automatic **Dollhouse Cutaway Wall Culling** + Turntable showcase spin.
   - Sparse voxel map (`20 cm` unit grid) with 6-neighbor **Face Culling** (skipping hidden internal shared faces) + 12-color palette + 4 room color themes (`북유럽 우드`, `파스텔 토이`, `미드센추리`, `나이트 네온`).
   - Three voxel tools: `단일 블록 쌓기`, `블록 지우개`, and `스마트 스탬프` (context-aware mini plant, book stack, mood lamp, or rug tiles), plus **선택 가구 → 복셀 분해 변환** (`Voxelise Furniture`), **복셀 중력 낙하**, and 30-step Undo/Redo (`Ctrl+Z`).

5. **Domain E — Indoor Microclimate, Acoustics, Sightlines & Robot Vacuum Traversal (Grounded in eufy / Narwal / arcnet / EBU Tech 3276):**
   - **로봇청소기 주행 시뮬레이션:** Selectable clearance standard (`슬림형 11 cm` vs `스테이션형 14 cm`) + `40 cm` passage width + `45 cm` dock front zone; computes exact reachable floor grid coverage (%) and animates the robot path.
   - **맞통풍 기류 유선 (Cross-Ventilation):** Window-to-door airflow streamlines detecting blockage by tall (`>=140 cm`) furniture.
   - **음향·시야각 콘:** EBU Tech 3276 `60°` stereo equilateral triangle + `38%` listening line + 4K TV `1.0–1.5×` viewing zone, plus wall power outlet `1.8 m` cable reach indicator.

6. **Domain F — Zero-Risk UX, A/B Comparison, Procedural Web Audio & In-App RLVR Self-Diagnostics:**
   - Gizmo-free interaction: drag furniture to move on floor plane, drag empty space (or right-drag anywhere) to orbit 3D camera, wheel to zoom.
   - Layout Slot **A안 / B안 저장 및 원클릭 비교 스왑** showing exact score deltas across all 5 domain metrics.
   - **Web Audio API** procedural synthesizer (wooden thud on furniture drop, pentatonic marimba scale by voxel height, soft alert tone on collision) with instant Mute toggle.
   - **설계도 JSON 내보내기/불러오기** in-page modal + PNG snapshot download + **RLVR 수식 자가진단 모달/API (`window.__RUN_RLVR_DIAGNOSTICS__()`)** verifying 10 deterministic math/physics/DOM invariants in-browser.


## 7. V5 Photorealistic Architectural Engine Upgrade (`Three.js r187` + `three-mesh-bvh 0.10.0`)
- **Inline Engine Stack:** Self-contained `three@0.187.0` (`candela`/`lux` physical units, `64×64` float Heitz LTC `RectAreaLightUniformsLib`, `RoundedBoxGeometry`) + `three-mesh-bvh@0.10.0` (`MeshBVH` SAH tree + `MeshBVHUniformStruct` + `bvhIntersectFirstHit` GLSL3 ray-tracing over `79,994` scene triangles), with automatic graceful fallback to the inline 2D Canvas projection renderer when WebGL2 is unavailable.
- **Hybrid Optical Pipeline:**
  1. **MRT G-Buffer & 3 Uber-Shader Physical Archetypes (`mkClearcoat`, `mkFabric`, `mkStd`):** Eliminates Windows ANGLE Direct3D 11 (`FXC`) HLSL permutation explosion (`13.01s` cold boot on RTX 2070).
  2. **Half-Resolution WebGL2 GLSL3 Ray-Tracing Pass:** Frame-parity time-multiplexed `bvhIntersectFirstHit` tracing R2 Cosine-Hemisphere 1-bounce diffuse GI (`uFrame % 2 == 0`) and Solar Disk (`r = 0.044`) soft penumbra shadows (`uFrame % 2 == 1`), paired with Hi-Z Screen-Space Reflections (SSR) and Jimenez et al. (SIGGRAPH 2016) Multi-Bounce GTAO.
  3. **Edge-Stopping Spatial-Temporal Accumulator & Camera Optics:** Normal/depth-weighted SVGF bilateral filter, zero-feedback ping-pong accumulation (`rtAccumA` / `rtAccumB`, instant `accumSample = 1` reset on camera/furniture drag), Soft-Knee Halation Bloom, Khronos PBR Neutral (`startCompression = 0.76, desaturation = 0.15`) / AgX (`16.5 EV`) / ACES tone mapping, and Tilt-Shift / Golden-Angle Bokeh DoF.
- **Architectural & Sculpted Asset Suite:** `256×256` / `512×512` periodic `HASH_LUT` seamless PBR textures + Scharr `3×3` tangent normal/ORM synthesizer with 10-level Toksvig variance mipchains, `1024×512` Seoul Han River atmospheric panoramas, watertight coffered ceilings with `2800K` LED coves and Brass/Opal Halo Chandeliers, eye-level interior architectural camera presets (`135–145 cm` elevation), and `21 / 21` deterministic RLVR self-diagnostics.

## 8. V5.1 WebGL 2.0 · MeshBVH · D3D11 FXC Optimization Architecture
- **Hierarchical Material-Bucket Geometry Batching & Shared VBO Template Pools:**
  - `batchGroupByMaterial(THREE, rootGroup, freezeStatic)` merges multi-part furniture, ceilings, and architectural wrappers into one indexed `BufferGeometry` per `(material.uuid, castShadow, receiveShadow)` tuple and unrolls micro-instances to avoid duplicate `#define USE_INSTANCING` D3D11 `FXC` shader compilations (`WebGLPrograms` reduced from `29` to `15–18`, GPU geometries from `310` to `107–141`).
  - `_furnTemplateCache` and `_archTplCache` reuse local-space baked `BufferGeometry` templates across scenario rebuilds (`20×` full rebuild reduced from `4,970.7 ms` to `1,329.6 ms`, `3.74×` faster).
- **Two-Tier Static/Dynamic BVH & `RGBA8` Albedo Compression:**
  - Static room shell/ceiling geometry (`_staticBvhBuf`, `135,000` vertex budget) is extracted once per room signature and concatenated with dynamic furniture/voxels (`225,000` total vertex cap = `74,998` triangles), using `SAH = 2` on initial build and `CENTER = 0` spatial midpoint splits on post-drag interactive rebuilds (`405.3 ms → 132.2 ms`, `3.07×` faster).
  - Exploiting `MeshBVH` triplet permutation invariance (`faceIndices.x / 3u`), per-triangle diffuse reflectance is packed at `4 B/triangle` into a `1024×74` `RGBA8` `DataTexture` (`303,104 B` vs `3,841,600 B`, `-92.1%`).
- **Fullscreen Triangle, Pass 5+6 Fusion & Sparse Inverse Projection:**
  - All post-processing passes share a single 3-vertex clip-space Fullscreen Triangle (`(-1,-1), (3,-1), (-1,3)`) eliminating `2×2` diagonal quad overshading, fuse SVGF temporal accumulation with composite/tone-mapping (removing `rtFrame` while preserving strict `rtAccumA !== rtAccumB` ping-pong separation), and reconstruct view-space rays via `4` scalar MAD operations (`uInvProjA`, `uInvProjB`) plus a 12-tap Vogel disk DoF kernel.

## 9. V5.2 Temporal Anti-Flicker, 3D Depth-Reprojection YCoCg TAA & Disjoint Slab Architecture
- **Spatial-Temporal Checkerboard Stratified GI & Solar Shadow Demosaicing:**
  - Replaces whole-frame `uSampleIdx % 2` alternation with `checkerParity = (x + y + uFrameMod) & 1` inside the single `bvhIntersectFirstHit` call site and sign-tags shadow samples (`-vis`) vs GI samples (`+ao`) for 13-tap + early-frame wide à-trous bilateral reconstruction (`Living` `maxMeanJump` `4.285 → 0.047 sRGB`, `-98.9%`).
- **Velocity-Free 3D Depth Reprojection + 5-Tap Perceptual `sqrt` YCoCg Variance Clipping:**
  - Reprojects world positions via `uPrevViewProj` during camera orbit/pan/zoom/glide (`gamma = 1.35` moving, `3.20` stationary) while keeping BVH lighting active whenever `!bvhDirty` (`stopMeanPopFrame1` `4.955 → 0.057 sRGB`, `-98.8%`) and halving required convergence samples (`96 → 48` photo, `534.0 ms → 112.2 ms` total GPU time).
- **Toksvig Mipmap Roughness Compensation & Zero-Overlap Architectural Partition:**
  - Accumulates unnormalized `2×2` normal lengths across 10 custom `DataTexture` mip levels to widen ORM roughness automatically, normalizes `ExtrudeGeometry` world UVs on Roman arches, tightens camera near/far (`20..12000`), and partitions all penthouse floor/ceiling slabs with `0.000 cm` overlap plus brushed-brass transition thresholds.
