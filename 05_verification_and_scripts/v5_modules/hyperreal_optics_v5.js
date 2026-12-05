// =============================================================================
// HYPERREALISM V5 MODULE B:
// WebGL 2.0 (GLSL 300 es) Dual-Mode Hybrid Real-Time GTAO/SSR + Hardware MeshBVH
// Monte Carlo Ray-Traced GI, Solar Area-Disk Soft Shadows & GGX Reflections
// Zero WebGL Feedback Loops (Strictly Disjoint RenderTargets!)
// =============================================================================
(function (global) {
  "use strict";

  // Build merged world-space BVH + per-vertex Albedo/Roughness/Emissive DataTexture
  // so GLSL3 shaders can trace TRUE multi-bounce color bleeding, emissive lights,
  // off-screen reflections, and physical solar area-light soft shadows!
  function buildWorldBVHFromGroups(THREE, groups, excludeTransparentGlass = true) {
    const posChunks = [];
    const colChunks = []; // vec4(albedo.r, albedo.g, albedo.b, roughness + emissiveFlag)
    let totalVerts = 0;

    const tmpMat4 = new THREE.Matrix4();
    const instMat4 = new THREE.Matrix4();
    const tmpVec = new THREE.Vector3();
    const tmpCol = new THREE.Color();

    for (const grp of groups) {
      if (!grp || !grp.visible) continue;
      grp.updateWorldMatrix(true, true);
      grp.traverse(obj => {
        if (!obj.isMesh || !obj.visible || !obj.geometry) return;
        const mat = Array.isArray(obj.material) ? obj.material[0] : obj.material;
        if (!mat) return;
        if (excludeTransparentGlass && mat.transparent && (mat.opacity < 0.55 || mat.transmission > 0.5)) return;

        const srcGeo = obj.geometry;
        const posAttr = srcGeo.attributes.position;
        if (!posAttr || posAttr.count < 3) return;
        const idxAttr = srcGeo.index;
        const triVertCount = idxAttr ? idxAttr.count : posAttr.count;
        if (triVertCount > 18000) return; // safety cap per single mesh

        // Extract physical linear albedo + emissive intensity
        let r = 0.72, g = 0.70, b = 0.66;
        if (mat.color && mat.color.isColor) {
          tmpCol.copy(mat.color);
          r = tmpCol.r; g = tmpCol.g; b = tmpCol.b;
        }
        let em = 0.0;
        if (mat.isMeshBasicMaterial && !mat.map) {
          em = 2.2;
        } else if (mat.emissive && (mat.emissive.r + mat.emissive.g + mat.emissive.b) > 0.05) {
          em = (mat.emissiveIntensity !== undefined ? mat.emissiveIntensity : 1.0) * 1.6;
          r = mat.emissive.r; g = mat.emissive.g; b = mat.emissive.b;
        }

        const instCount = obj.isInstancedMesh ? obj.count : 1;
        if (totalVerts + triVertCount * instCount > 240000) return;

        for (let ic = 0; ic < instCount; ic++) {
          if (obj.isInstancedMesh) {
            obj.getMatrixAt(ic, instMat4);
            tmpMat4.multiplyMatrices(obj.matrixWorld, instMat4);
            if (obj.instanceColor) {
              obj.getColorAt(ic, tmpCol);
              r = tmpCol.r; g = tmpCol.g; b = tmpCol.b;
            }
          } else {
            tmpMat4.copy(obj.matrixWorld);
          }

          const pArr = new Float32Array(triVertCount * 3);
          const cArr = new Float32Array(triVertCount * 4);
          for (let v = 0; v < triVertCount; v++) {
            const vi = idxAttr ? idxAttr.getX(v) : v;
            tmpVec.fromBufferAttribute(posAttr, vi).applyMatrix4(tmpMat4);
            pArr[v * 3]     = tmpVec.x;
            pArr[v * 3 + 1] = tmpVec.y;
            pArr[v * 3 + 2] = tmpVec.z;
            cArr[v * 4]     = r;
            cArr[v * 4 + 1] = g;
            cArr[v * 4 + 2] = b;
            cArr[v * 4 + 3] = em;
          }
          posChunks.push(pArr);
          colChunks.push(cArr);
          totalVerts += triVertCount;
        }
      });
    }

    if (totalVerts < 3) return null;

    const mergedPos = new Float32Array(totalVerts * 3);
    const mergedCol = new Float32Array(totalVerts * 4);
    const mergedIdx = new Uint32Array(totalVerts);
    let pOff = 0, cOff = 0;
    for (let i = 0; i < posChunks.length; i++) {
      mergedPos.set(posChunks[i], pOff);
      mergedCol.set(colChunks[i], cOff);
      pOff += posChunks[i].length;
      cOff += colChunks[i].length;
    }
    for (let i = 0; i < totalVerts; i++) mergedIdx[i] = i;

    const bvhGeo = new THREE.BufferGeometry();
    bvhGeo.setAttribute("position", new THREE.BufferAttribute(mergedPos, 3));
    bvhGeo.setIndex(new THREE.BufferAttribute(mergedIdx, 1));

    const bvh = new THREE.MeshBVH(bvhGeo, { strategy: THREE.SAH, maxLeafTris: 6 });
    const bvhStruct = new THREE.MeshBVHUniformStruct();
    bvhStruct.updateFrom(bvh);

    const colorTex = new THREE.FloatVertexAttributeTexture();
    colorTex.updateFrom(new THREE.BufferAttribute(mergedCol, 4));

    return {
      bvhGeo,
      bvh,
      bvhStruct,
      colorTex,
      triCount: Math.floor(totalVerts / 3),
      dispose() {
        bvhGeo.dispose();
        if (bvhStruct.dispose) bvhStruct.dispose();
        if (colorTex.dispose) colorTex.dispose();
      }
    };
  }

  // Create WebGL 2.0 HDR + Hardware BVH Ray-Traced GI/Shadow/SSR Composer
  function createHyperRealOpticalComposerV5(THREE, renderer, w, h) {
    const gl = renderer.getContext();
    const isWebGL2 = !!renderer.capabilities.isWebGL2;
    if (!isWebGL2) return null;

    const hasFloat = !!(renderer.extensions.get("EXT_color_buffer_float") || renderer.extensions.get("EXT_color_buffer_half_float"));
    const hdrType = hasFloat ? THREE.HalfFloatType : THREE.UnsignedByteType;

    const makeRT = (rw, rh, withDepth, useHDR) => {
      const cw = Math.max(64, Math.floor(rw));
      const ch = Math.max(64, Math.floor(rh));
      const rt = new THREE.WebGLRenderTarget(cw, ch, {
        minFilter: THREE.LinearFilter,
        magFilter: THREE.LinearFilter,
        format: THREE.RGBAFormat,
        type: useHDR ? hdrType : THREE.UnsignedByteType,
        depthBuffer: !!withDepth,
        stencilBuffer: false
      });
      if (withDepth) {
        const dt = new THREE.DepthTexture(cw, ch);
        dt.format = THREE.DepthFormat;
        dt.type = THREE.UnsignedIntType;
        dt.minFilter = THREE.NearestFilter;
        dt.magFilter = THREE.NearestFilter;
        rt.depthTexture = dt;
      }
      return rt;
    };

    const rtScene   = makeRT(w, h, true, true);        // Full-res Linear HDR + DepthTexture
    const giScale   = 0.65;                            // 65% res for stochastic BVH GI + Shadow Rays (fast & crisp after bilateral denoise!)
    const rtRayRaw  = makeRT(w * giScale, h * giScale, false, true); // RGB = Indirect Bounce + Specular SSR/Ray, A = AO * RaySoftShadow
    const rtRayBlur = makeRT(w * giScale, h * giScale, false, true); // Edge-stopping depth+normal denoised GI/AO
    const rtBloom   = makeRT(w * 0.5, h * 0.5, false, true);         // Dual-radius HDR Window & Chandelier Halation Bloom
    const rtFrame   = makeRT(w, h, false, true);       // Tone-mapped frame prior to temporal super-sampling
    const rtAccumA  = makeRT(w, h, false, true);       // Ping-Pong Buffer A (HalfFloat precision prevents 8-bit banding!)
    const rtAccumB  = makeRT(w, h, false, true);       // Ping-Pong Buffer B

    // Dummy 1-triangle BVH fallback before scene BVH is first built
    const dummyGeo = new THREE.BufferGeometry();
    dummyGeo.setAttribute("position", new THREE.BufferAttribute(new Float32Array([0,-9999,0, 1,-9999,0, 0,-9999,1]), 3));
    dummyGeo.setIndex(new THREE.BufferAttribute(new Uint32Array([0,1,2]), 1));
    const dummyBVH = new THREE.MeshBVH(dummyGeo);
    const dummyBVHStruct = new THREE.MeshBVHUniformStruct();
    dummyBVHStruct.updateFrom(dummyBVH);
    const dummyColTex = new THREE.FloatVertexAttributeTexture();
    dummyColTex.updateFrom(new THREE.BufferAttribute(new Float32Array([0.5,0.5,0.5,0, 0.5,0.5,0.5,0, 0.5,0.5,0.5,0]), 4));

    const VERT_GLSL3 = `
      out vec2 vUv;
      void main() {
        vUv = uv;
        gl_Position = vec4(position.xy, 0.0, 1.0);
      }
    `;

    // =========================================================================
    // PASS 2: HARDWARE BVH MONTE CARLO GI + SOLAR DISK SOFT SHADOWS + SSR/GTAO
    // =========================================================================
    const matRayGI = new THREE.ShaderMaterial({
      glslVersion: THREE.GLSL3,
      uniforms: {
        tScene:       { value: rtScene.texture },
        tDepth:       { value: rtScene.depthTexture },
        bvh:          { value: dummyBVHStruct },
        tTriColor:    { value: dummyColTex },
        uHasBVH:      { value: 0.0 },
        uUseBVHRays:  { value: 1.0 },
        uResolution:  { value: new THREE.Vector2(rtRayRaw.width, rtRayRaw.height) },
        uInvProj:     { value: new THREE.Matrix4() },
        uCamToWorld:  { value: new THREE.Matrix4() },
        uViewProj:    { value: new THREE.Matrix4() },
        uCamPos:      { value: new THREE.Vector3() },
        uSunDir:      { value: new THREE.Vector3(-0.6, 0.65, 0.4).normalize() },
        uSunColor:    { value: new THREE.Vector3(1.4, 1.22, 0.96) },
        uSkyColor:    { value: new THREE.Vector3(0.55, 0.70, 0.92) },
        uGroundColor: { value: new THREE.Vector3(0.42, 0.30, 0.18) },
        uRadiusWorld: { value: 68.0 },
        uSampleIdx:   { value: 0.0 },
        uIsNight:     { value: 0.0 }
      },
      vertexShader: VERT_GLSL3,
      fragmentShader: `
        precision highp float;
        precision highp int;
        precision highp isampler2D;
        precision highp usampler2D;

        ${THREE.shaderStructs}
        ${THREE.shaderIntersectFunction}

        uniform sampler2D tScene;
        uniform sampler2D tDepth;
        uniform BVH bvh;
        uniform sampler2D tTriColor;
        uniform float uHasBVH;
        uniform float uUseBVHRays;
        uniform vec2 uResolution;
        uniform mat4 uInvProj;
        uniform mat4 uCamToWorld;
        uniform mat4 uViewProj;
        uniform vec3 uCamPos;
        uniform vec3 uSunDir;
        uniform vec3 uSunColor;
        uniform vec3 uSkyColor;
        uniform vec3 uGroundColor;
        uniform float uRadiusWorld;
        uniform float uSampleIdx;
        uniform float uIsNight;

        in vec2 vUv;
        out vec4 fragColor;

        vec3 getViewPos(vec2 uv, float depth) {
          vec4 clip = vec4(uv * 2.0 - 1.0, depth * 2.0 - 1.0, 1.0);
          vec4 vp = uInvProj * clip;
          return vp.xyz / max(1e-6, vp.w);
        }

        // Interleaved Gradient Noise + R2 Low-Discrepancy Sequence
        float ignHash(vec2 p, float frame) {
          return fract(52.9829189 * fract(dot(p + frame * vec2(11.3, 17.7), vec2(0.06711056, 0.00583715))));
        }

        vec2 r2Seq(vec2 px, float s) {
          float n = ignHash(px, s) * 64.0 + s;
          return fract(vec2(0.7548776662 * n, 0.5698402910 * n));
        }

        vec3 cosineSampleHemisphere(vec2 u, vec3 N) {
          float r = sqrt(u.x);
          float phi = 6.28318530718 * u.y;
          vec3 up = abs(N.y) < 0.995 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0);
          vec3 T = normalize(cross(up, N));
          vec3 B = cross(N, T);
          return normalize(T * (r * cos(phi)) + B * (r * sin(phi)) + N * sqrt(max(0.0, 1.0 - u.x)));
        }

        vec4 fetchTriColor(uint vertexIdx) {
          int w = textureSize(tTriColor, 0).x;
          ivec2 uv = ivec2(int(vertexIdx) % w, int(vertexIdx) / w);
          return texelFetch(tTriColor, uv, 0);
        }

        void main() {
          float dCenter = texture(tDepth, vUv).r;
          if (dCenter >= 0.99985) {
            fragColor = vec4(0.0, 0.0, 0.0, 1.0);
            return;
          }

          vec2 texel = 1.0 / uResolution;
          vec3 Pv = getViewPos(vUv, dCenter);
          vec3 Pl = getViewPos(vUv - vec2(texel.x, 0.0), texture(tDepth, vUv - vec2(texel.x, 0.0)).r);
          vec3 Pr = getViewPos(vUv + vec2(texel.x, 0.0), texture(tDepth, vUv + vec2(texel.x, 0.0)).r);
          vec3 Pd = getViewPos(vUv - vec2(0.0, texel.y), texture(tDepth, vUv - vec2(0.0, texel.y)).r);
          vec3 Pu = getViewPos(vUv + vec2(0.0, texel.y), texture(tDepth, vUv + vec2(0.0, texel.y)).r);

          vec3 dPdx = (abs(Pr.z - Pv.z) < abs(Pv.z - Pl.z)) ? (Pr - Pv) : (Pv - Pl);
          vec3 dPdy = (abs(Pu.z - Pv.z) < abs(Pv.z - Pd.z)) ? (Pu - Pv) : (Pv - Pd);
          vec3 Nv = normalize(cross(dPdx, dPdy));

          vec3 Pw = (uCamToWorld * vec4(Pv, 1.0)).xyz;
          vec3 Nw = normalize(mat3(uCamToWorld) * Nv);

          // 1. Fast Dual-Scale Screen-Space Horizon GTAO + Screen-Space Color Bleed
          float ign = ignHash(gl_FragCoord.xy, uSampleIdx);
          float screenRad = clamp(uRadiusWorld / max(110.0, -Pv.z), 0.008, 0.068);
          float occ = 0.0;
          vec3 ssBleed = vec3(0.0);

          for (int i = 0; i < 12; i++) {
            float isMicro = i < 4 ? 1.0 : 0.0;
            float rWorld = isMicro > 0.5 ? (uRadiusWorld * 0.25) : uRadiusWorld;
            float sRad = isMicro > 0.5 ? (screenRad * 0.28) : screenRad;
            float fi = (float(i) + 0.5) / 12.0;
            float ang = float(i) * 2.3999632 + ign * 6.2831853;
            vec2 sUv = vUv + vec2(cos(ang), sin(ang) * (uResolution.x / uResolution.y)) * (sqrt(fi) * sRad);
            if (sUv.x < 0.002 || sUv.x > 0.998 || sUv.y < 0.002 || sUv.y > 0.998) continue;
            float sd = textureLod(tDepth, sUv, 0.0).r;
            if (sd >= 0.99985) continue;
            vec3 Sv = getViewPos(sUv, sd);
            vec3 diff = Sv - Pv;
            float dist = length(diff);
            if (dist > 0.3 && dist < rWorld * 2.3) {
              vec3 dir = diff / dist;
              float hor = max(0.0, dot(Nv, dir) - 0.05);
              float att = clamp(1.0 - dist / (rWorld * 2.2), 0.0, 1.0);
              float wOcc = hor * att * (isMicro > 0.5 ? 1.35 : 1.0);
              occ += wOcc;
              vec3 sampleCol = min(textureLod(tScene, sUv, 0.0).rgb, vec3(2.2));
              ssBleed += sampleCol * wOcc * 0.14;
            }
          }
          float gtao = clamp(1.0 - (occ / 12.0) * 2.65, 0.12, 1.0);
          vec3 indirectRGB = ssBleed / 12.0;
          float rayShadowVis = 1.0;

          // 2. Screen-Space Glossy Floor / Marble / Glass Reflections (SSR) for upward-facing & grazing surfaces!
          vec3 Vw = normalize(uCamPos - Pw);
          vec3 Rw = reflect(-Vw, Nw);
          float fresnel = 0.04 + 0.96 * pow(1.0 - clamp(dot(Nw, Vw), 0.0, 1.0), 5.0);
          if (Nw.y > 0.72 && Pw.y < 192.0) {
            // Ray-march 10 screen-space steps for realistic satin floor & marble island reflection!
            vec3 ssrHit = vec3(0.0);
            float ssrWeight = 0.0;
            for (int stepIdx = 1; stepIdx <= 10; stepIdx++) {
              float tStep = float(stepIdx) * 26.0 + ign * 18.0;
              vec3 testW = Pw + Rw * tStep;
              vec4 clipTest = uViewProj * vec4(testW, 1.0);
              vec2 uvTest = (clipTest.xy / max(1e-5, clipTest.w)) * 0.5 + 0.5;
              if (uvTest.x < 0.01 || uvTest.x > 0.99 || uvTest.y < 0.01 || uvTest.y > 0.99) break;
              float dBuf = textureLod(tDepth, uvTest, 0.0).r;
              if (dBuf >= 0.99985) continue;
              vec3 bufW = (uCamToWorld * vec4(getViewPos(uvTest, dBuf), 1.0)).xyz;
              float pen = distance(testW, uCamPos) - distance(bufW, uCamPos);
              if (pen > -4.0 && pen < 36.0) {
                float edgeFade = smoothstep(0.01, 0.12, min(min(uvTest.x, 1.0 - uvTest.x), min(uvTest.y, 1.0 - uvTest.y)));
                float distFade = 1.0 - float(stepIdx) / 11.0;
                ssrHit = min(textureLod(tScene, uvTest, 0.0).rgb, vec3(2.8));
                ssrWeight = edgeFade * distFade * clamp(fresnel * 1.55, 0.08, 0.36);
                break;
              }
            }
            indirectRGB += ssrHit * ssrWeight;
          }

          // 3. TRUE HARDWARE GPU BVH RAY-TRACED GLOBAL ILLUMINATION & SOLAR DISK SOFT SHADOWS!
          // IMPORTANT WINDOWS ANGLE D3D11 FXC RULE: Keep EXACTLY ONE bvhIntersectFirstHit call site
          // in the entire shader so ANGLE HLSL never duplicates the BVH traversal loop!
          // Even samples trace Cosine-Hemisphere Multi-Bounce GI; Odd samples trace Solar Disk Soft Shadow!
          if (uHasBVH > 0.5 && uUseBVHRays > 0.5) {
            vec3 rayOrigin = Pw + Nw * 0.85;
            bool isShadowRay = (uIsNight < 0.5) && (mod(uSampleIdx, 2.0) >= 0.99) && (dot(Nw, uSunDir) > -0.02);
            vec2 xi = r2Seq(gl_FragCoord.xy, uSampleIdx);
            vec3 traceDir;
            if (isShadowRay) {
              float sunRadius = 0.044;
              float rDisk = sqrt(xi.x) * sunRadius;
              float thetaDisk = xi.y * 6.28318530718;
              vec3 sUp = abs(uSunDir.y) < 0.99 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0);
              vec3 sT = normalize(cross(sUp, uSunDir));
              vec3 sB = cross(uSunDir, sT);
              traceDir = normalize(uSunDir + sT * (rDisk * cos(thetaDisk)) + sB * (rDisk * sin(thetaDisk)));
            } else {
              traceDir = cosineSampleHemisphere(xi, Nw);
            }

            uvec4 faceIndices = uvec4(0u);
            vec3 faceNormal = vec3(0.0);
            vec3 barycoord = vec3(0.0);
            float side = 1.0;
            float hitDist = 0.0;
            bool hit = bvhIntersectFirstHit(bvh, rayOrigin, traceDir, faceIndices, faceNormal, barycoord, side, hitDist);

            if (isShadowRay) {
              if (hit && hitDist < 2400.0) {
                float contactWeight = mix(0.46, 0.16, clamp(hitDist / 320.0, 0.0, 1.0));
                rayShadowVis = 1.0 - contactWeight;
              }
            } else {
              float bvhAO = 1.0;
              vec3 bvhBounce = vec3(0.0);
              if (hit && hitDist < 950.0) {
                bvhAO = smoothstep(0.0, 145.0, hitDist);
                vec4 triInfo = fetchTriColor(faceIndices.x);
                vec3 hitAlbedo = triInfo.rgb;
                float hitEmissive = triInfo.a;
                if (hitEmissive > 0.05) {
                  bvhBounce = hitAlbedo * hitEmissive * (1.35 / (1.0 + hitDist * 0.006));
                } else {
                  vec3 hitN = normalize(faceNormal * side);
                  float sunFacing = max(0.0, dot(hitN, uSunDir));
                  vec3 surfIrrad = (uIsNight > 0.5)
                    ? vec3(0.14, 0.11, 0.08)
                    : (uSkyColor * (hitN.y * 0.35 + 0.45) + uSunColor * sunFacing * 0.55);
                  bvhBounce = hitAlbedo * surfIrrad * (0.78 / (1.0 + hitDist * 0.0022));
                }
              } else {
                vec3 skyRad = mix(uGroundColor, uSkyColor, clamp(traceDir.y * 0.5 + 0.5, 0.0, 1.0));
                bvhBounce = skyRad * (uIsNight > 0.5 ? 0.10 : 0.46);
              }
              gtao = mix(gtao, min(gtao, 0.16 + 0.84 * bvhAO), 0.72);
              indirectRGB += bvhBounce;
            }
          }

          fragColor = vec4(indirectRGB, clamp(gtao * rayShadowVis, 0.08, 1.0));
        }
      `,
      depthTest: false, depthWrite: false
    });

    // =========================================================================
    // PASS 3: EDGE-STOPPING DEPTH-AWARE À-TROUS BILATERAL SPATIAL DENOISER
    // =========================================================================
    const matDenoise = new THREE.ShaderMaterial({
      glslVersion: THREE.GLSL3,
      uniforms: {
        tRayRaw: { value: rtRayRaw.texture },
        tDepth:  { value: rtScene.depthTexture },
        uTexel:  { value: new THREE.Vector2(1 / rtRayRaw.width, 1 / rtRayRaw.height) }
      },
      vertexShader: VERT_GLSL3,
      fragmentShader: `
        precision highp float;
        uniform sampler2D tRayRaw;
        uniform sampler2D tDepth;
        uniform vec2 uTexel;
        in vec2 vUv;
        out vec4 fragColor;

        void main() {
          float d0 = texture(tDepth, vUv).r;
          vec4 c0 = texture(tRayRaw, vUv);
          if (d0 >= 0.99985) { fragColor = c0; return; }

          vec4 sum = c0 * 2.2;
          float wSum = 2.2;

          const vec2 offsets[8] = vec2[8](
            vec2(-1.2, -0.5), vec2( 1.2,  0.5), vec2(-0.5,  1.2), vec2( 0.5, -1.2),
            vec2(-2.4,  1.0), vec2( 2.4, -1.0), vec2(-1.0, -2.4), vec2( 1.0,  2.4)
          );
          for (int i = 0; i < 8; i++) {
            vec2 suv = clamp(vUv + offsets[i] * uTexel, vec2(0.002), vec2(0.998));
            float sd = texture(tDepth, suv).r;
            float wZ = exp(-abs(sd - d0) * 1600.0);
            float wK = (i < 4 ? 0.85 : 0.45) * wZ;
            sum += texture(tRayRaw, suv) * wK;
            wSum += wK;
          }
          fragColor = sum / max(0.001, wSum);
        }
      `,
      depthTest: false, depthWrite: false
    });

    // =========================================================================
    // PASS 4: KARIS SOFT-KNEE HDR WINDOW HALATION & CHANDELIER BLOOM
    // =========================================================================
    const matBloom = new THREE.ShaderMaterial({
      glslVersion: THREE.GLSL3,
      uniforms: {
        tScene: { value: rtScene.texture },
        uTexel: { value: new THREE.Vector2(1 / rtBloom.width, 1 / rtBloom.height) }
      },
      vertexShader: VERT_GLSL3,
      fragmentShader: `
        precision highp float;
        uniform sampler2D tScene;
        uniform vec2 uTexel;
        in vec2 vUv;
        out vec4 fragColor;

        vec3 brightTap(vec2 uv) {
          vec3 c = texture(tScene, clamp(uv, vec2(0.002), vec2(0.998))).rgb;
          float peak = max(c.r, max(c.g, c.b));
          float knee = smoothstep(0.92, 2.2, peak);
          // Karis luma firefly suppression
          float karis = 1.0 / (1.0 + peak * 0.18);
          return c * knee * karis;
        }

        void main() {
          vec3 acc = brightTap(vUv) * 0.24;
          acc += brightTap(vUv + vec2(-2.0, -2.0) * uTexel) * 0.095;
          acc += brightTap(vUv + vec2( 2.0, -2.0) * uTexel) * 0.095;
          acc += brightTap(vUv + vec2(-2.0,  2.0) * uTexel) * 0.095;
          acc += brightTap(vUv + vec2( 2.0,  2.0) * uTexel) * 0.095;
          acc += brightTap(vUv + vec2(-4.5,  0.0) * uTexel) * 0.095;
          acc += brightTap(vUv + vec2( 4.5,  0.0) * uTexel) * 0.095;
          acc += brightTap(vUv + vec2( 0.0, -4.5) * uTexel) * 0.095;
          acc += brightTap(vUv + vec2( 0.0,  4.5) * uTexel) * 0.095;
          fragColor = vec4(acc, 1.0);
        }
      `,
      depthTest: false, depthWrite: false
    });

    // =========================================================================
    // PASS 5: JIMENEZ ALBEDO MULTI-BOUNCE GI + PHYSICAL LENS DoF + TONE MAPPING
    // =========================================================================
    const matComposite = new THREE.ShaderMaterial({
      glslVersion: THREE.GLSL3,
      uniforms: {
        tScene:      { value: rtScene.texture },
        tDepth:      { value: rtScene.depthTexture },
        tRayGI:      { value: rtRayBlur.texture },
        tBloom:      { value: rtBloom.texture },
        uResolution: { value: new THREE.Vector2(w, h) },
        uAOEnabled:  { value: 1.0 },
        uAOIntensity:{ value: 1.25 },
        uToneMapMode:{ value: 0.0 },
        uExposure:   { value: 1.05 },
        uLensMode:   { value: 0.0 },
        uFocusDepth: { value: 1400.0 },
        uAperture:   { value: 0.90 },
        uNearFar:    { value: new THREE.Vector2(15, 22000) },
        uIsOrtho:    { value: 0.0 }
      },
      vertexShader: VERT_GLSL3,
      fragmentShader: `
        precision highp float;
        uniform sampler2D tScene;
        uniform sampler2D tDepth;
        uniform sampler2D tRayGI;
        uniform sampler2D tBloom;
        uniform vec2 uResolution;
        uniform float uAOEnabled;
        uniform float uAOIntensity;
        uniform float uToneMapMode;
        uniform float uExposure;
        uniform float uLensMode;
        uniform float uFocusDepth;
        uniform float uAperture;
        uniform vec2 uNearFar;
        uniform float uIsOrtho;

        in vec2 vUv;
        out vec4 fragColor;

        float linearizeDepth(float d) {
          if (uIsOrtho > 0.5) return mix(uNearFar.x, uNearFar.y, d);
          float zNdc = d * 2.0 - 1.0;
          return (2.0 * uNearFar.x * uNearFar.y) / (uNearFar.y + uNearFar.x - zNdc * (uNearFar.y - uNearFar.x));
        }

        // Exact Jimenez et al. (SIGGRAPH 2016) Multi-Bounce Ambient Occlusion Cubic Polynomial!
        vec3 gtaoMultiBounce(float visibility, vec3 albedo) {
          vec3 a =  2.0404 * albedo - 0.3324;
          vec3 b = -4.7951 * albedo + 0.6417;
          vec3 c =  2.7552 * albedo + 0.6903;
          return max(vec3(visibility), ((visibility * a + b) * visibility + c) * visibility);
        }

        vec3 khronosPBRNeutral(vec3 color) {
          const float startCompression = 0.76;
          const float desaturation = 0.15;
          float x = min(color.r, min(color.g, color.b));
          float offset = x < 0.08 ? x - 6.25 * x * x : 0.04;
          color -= offset;
          float peak = max(color.r, max(color.g, color.b));
          if (peak < startCompression) return max(color, vec3(0.0));
          const float d = 1.0 - startCompression;
          float newPeak = 1.0 - d * d / (peak + d - startCompression);
          color *= newPeak / peak;
          float g = 1.0 - 1.0 / (desaturation * (peak - newPeak) + 1.0);
          return max(mix(color, vec3(newPeak), g), vec3(0.0));
        }

        vec3 agxToneMap(vec3 val) {
          const mat3 agxIn = mat3(
            0.842479062253094,  0.0423282422610123, 0.0423756549057051,
            0.0784335999999992, 0.878468636469772,  0.0784336,
            0.0792237451477643, 0.0791661274605434, 0.879142973793104
          );
          const mat3 agxOut = mat3(
             1.19687900512017,  -0.0528968517574562, -0.0529716355144438,
            -0.0980208811401368, 1.15190312990417,   -0.0980434501171241,
            -0.0990297440797205,-0.0989611768448433,  1.15107367264116
          );
          val = agxIn * max(val, vec3(1e-6));
          val = clamp(log2(val) / 16.5 + 0.65, 0.0, 1.0);
          vec3 x2 = val * val, x4 = x2 * x2;
          val = 15.5 * x4 * x2 - 40.14 * x4 * val + 31.96 * x4 - 6.868 * x2 * val + 0.4298 * x2 + 0.1191 * val - 0.00232;
          val = agxOut * val;
          return clamp(pow(max(val, vec3(0.0)), vec3(2.2)), 0.0, 1.0);
        }

        vec3 acesToneMap(vec3 x) {
          const float a = 2.51, b = 0.03, c = 2.43, d = 0.59, e = 0.14;
          return clamp((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0);
        }

        vec3 linearToSRGB(vec3 c) {
          vec3 lo = c * 12.92;
          vec3 hi = 1.055 * pow(max(c, vec3(0.0)), vec3(1.0 / 2.4)) - 0.055;
          return mix(lo, hi, step(vec3(0.0031308), c));
        }

        vec3 evaluateLitSample(vec2 uv) {
          vec3 col = texture(tScene, uv).rgb;
          float d = texture(tDepth, uv).r;
          if (uAOEnabled > 0.5 && d < 0.99985) {
            vec4 gi = texture(tRayGI, uv);
            float rawAO = clamp(pow(gi.a, uAOIntensity), 0.14, 1.0);
            vec3 estAlbedo = clamp(col / (1.0 + col), vec3(0.08), vec3(0.82));
            vec3 multiAO = gtaoMultiBounce(rawAO, estAlbedo);
            col = col * multiAO + gi.rgb * estAlbedo * 0.85 + gi.rgb * 0.22;
          }
          if (uAOEnabled > 0.5) {
            col += texture(tBloom, uv).rgb * 0.24;
          }
          return col;
        }

        void main() {
          vec2 texel = 1.0 / uResolution;
          vec3 linearCol = evaluateLitSample(vUv);

          // Physical Optical Depth-of-Field (Tilt-Shift Miniature or Cinema Bokeh)
          if (uLensMode > 0.5 && uAperture > 0.02) {
            float coc = 0.0;
            if (uLensMode < 1.5) {
              float bandDist = abs((vUv.y - 0.50) + (vUv.x - 0.5) * 0.06);
              coc = smoothstep(0.22, 0.50, bandDist) * uAperture * 5.2;
            } else {
              float dVal = texture(tDepth, vUv).r;
              float viewDist = linearizeDepth(dVal);
              coc = clamp(abs(viewDist - uFocusDepth) / max(280.0, uFocusDepth * 0.52), 0.0, 1.0) * uAperture * 5.8;
            }
            if (coc > 0.22) {
              vec3 acc = linearCol * 1.4;
              float wSum = 1.4;
              for (int i = 0; i < 16; i++) {
                float r = sqrt((float(i) + 0.5) / 16.0) * coc;
                float theta = float(i) * 2.3999632;
                vec2 sUv = clamp(vUv + vec2(cos(theta), sin(theta)) * texel * r, vec2(0.002), vec2(0.998));
                vec3 sCol = evaluateLitSample(sUv);
                float lum = dot(sCol, vec3(0.2126, 0.7152, 0.0722));
                float bokehBoost = 1.0 + clamp(lum - 0.85, 0.0, 2.4) * 0.65;
                acc += sCol * bokehBoost;
                wSum += bokehBoost;
              }
              linearCol = acc / wSum;
            }
          }

          linearCol *= uExposure;
          vec3 mapped;
          if (uToneMapMode > 0.5 && uToneMapMode < 1.5) mapped = agxToneMap(linearCol);
          else if (uToneMapMode > 1.5) mapped = acesToneMap(linearCol);
          else mapped = khronosPBRNeutral(linearCol);

          // Subtle natural optical lens vignette (f/2.8 falloff)
          float vig = 1.0 - smoothstep(0.55, 1.28, length((vUv - 0.5) * vec2(1.12, 1.0))) * 0.085;
          fragColor = vec4(linearToSRGB(mapped * vig), 1.0);
        }
      `,
      depthTest: false, depthWrite: false
    });

    // =========================================================================
    // PASS 6: STRICTLY DISJOINT PING-PONG PROGRESSIVE ACCUMULATOR + BLIT
    // =========================================================================
    const matAccumBlend = new THREE.ShaderMaterial({
      glslVersion: THREE.GLSL3,
      uniforms: {
        tPrev:  { value: rtAccumA.texture },
        tCurr:  { value: rtFrame.texture },
        uBlend: { value: 0.5 }
      },
      vertexShader: VERT_GLSL3,
      fragmentShader: `
        precision highp float;
        uniform sampler2D tPrev;
        uniform sampler2D tCurr;
        uniform float uBlend;
        in vec2 vUv;
        out vec4 fragColor;
        void main() {
          fragColor = vec4(mix(texture(tPrev, vUv).rgb, texture(tCurr, vUv).rgb, uBlend), 1.0);
        }
      `,
      depthTest: false, depthWrite: false
    });

    const matBlit = new THREE.ShaderMaterial({
      glslVersion: THREE.GLSL3,
      uniforms: { tTex: { value: rtAccumA.texture } },
      vertexShader: VERT_GLSL3,
      fragmentShader: `
        precision highp float;
        uniform sampler2D tTex;
        in vec2 vUv;
        out vec4 fragColor;
        void main() { fragColor = vec4(texture(tTex, vUv).rgb, 1.0); }
      `,
      depthTest: false, depthWrite: false
    });

    const fsGeo = new THREE.PlaneGeometry(2, 2);
    fsGeo.userData = { shared: true };
    const fsQuad = new THREE.Mesh(fsGeo, matRayGI);
    const fsScene = new THREE.Scene();
    fsScene.add(fsQuad);
    const fsCamera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

    return {
      rtScene, rtRayRaw, rtRayBlur, rtBloom, rtFrame, rtAccumA, rtAccumB,
      matRayGI, matDenoise, matBloom, matComposite, matAccumBlend, matBlit,
      fsScene, fsCamera, fsQuad, giScale,
      dummyBVHStruct, dummyColTex,
      activeBVHData: null,
      accumSample: 0, ping: 0,
      updateBVH(bvhData) {
        if (this.activeBVHData) this.activeBVHData.dispose();
        this.activeBVHData = bvhData;
        if (bvhData) {
          this.matRayGI.uniforms.bvh.value = bvhData.bvhStruct;
          this.matRayGI.uniforms.tTriColor.value = bvhData.colorTex;
          this.matRayGI.uniforms.uHasBVH.value = 1.0;
        } else {
          this.matRayGI.uniforms.bvh.value = this.dummyBVHStruct;
          this.matRayGI.uniforms.tTriColor.value = this.dummyColTex;
          this.matRayGI.uniforms.uHasBVH.value = 0.0;
        }
        this.accumSample = 0;
      },
      resize(nw, nh) {
        nw = Math.max(64, Math.floor(nw));
        nh = Math.max(64, Math.floor(nh));
        const gw = Math.max(64, Math.round(nw * this.giScale));
        const gh = Math.max(64, Math.round(nh * this.giScale));
        const bw = Math.max(64, Math.round(nw * 0.5));
        const bh = Math.max(64, Math.round(nh * 0.5));
        this.rtScene.setSize(nw, nh);
        if (this.rtScene.depthTexture) {
          this.rtScene.depthTexture.image.width = nw;
          this.rtScene.depthTexture.image.height = nh;
          this.rtScene.depthTexture.needsUpdate = true;
        }
        this.rtRayRaw.setSize(gw, gh);
        this.rtRayBlur.setSize(gw, gh);
        this.rtBloom.setSize(bw, bh);
        this.rtFrame.setSize(nw, nh);
        this.rtAccumA.setSize(nw, nh);
        this.rtAccumB.setSize(nw, nh);
        this.matRayGI.uniforms.uResolution.value.set(gw, gh);
        this.matDenoise.uniforms.uTexel.value.set(1 / gw, 1 / gh);
        this.matBloom.uniforms.uTexel.value.set(1 / bw, 1 / bh);
        this.matComposite.uniforms.uResolution.value.set(nw, nh);
        this.accumSample = 0;
      }
    };
  }

  global.HyperRealOpticsV5 = {
    buildWorldBVHFromGroups,
    createHyperRealOpticalComposerV5
  };
})(window);
