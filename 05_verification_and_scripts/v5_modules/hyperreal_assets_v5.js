// =============================================================================
// HYPERREALISM V5.1 OPTIMIZED MODULE A:
// Direct Uint8Array DataTexture PBR Synthesizer (Zero Offscreen Canvas Overhead
// for 21 Procedural PBR Maps) + Hierarchical Material-Bucketed Static &
// Micro-Instance Geometry Batcher (`batchGroupByMaterial`) + Pooled Primitives
// Target Runtime: Official Three.js r187 (0.187.0) + three-mesh-bvh (0.10.0)
// =============================================================================
(function (global) {
  "use strict";

  const HASH_LUT = new Float32Array(256 * 256);
  for (let y = 0; y < 256; y++) {
    for (let x = 0; x < 256; x++) {
      const h = Math.sin(x * 127.1 + y * 311.7) * 43758.5453123;
      HASH_LUT[(y << 8) | x] = h - Math.floor(h);
    }
  }

  function hash2P(ix, iy, period) {
    const pMask = period - 1;
    if ((period & pMask) === 0 && period <= 256) {
      return HASH_LUT[((iy & pMask) << 8) | (ix & pMask)];
    }
    const px = ((ix % period) + period) % period;
    const py = ((iy % period) + period) % period;
    return HASH_LUT[((py & 255) << 8) | (px & 255)];
  }

  function noise2P(x, y, period) {
    const xi = Math.floor(x), yi = Math.floor(y);
    const xf = x - xi, yf = y - yi;
    const u = xf * xf * (3 - 2 * xf);
    const v = yf * yf * (3 - 2 * yf);
    const pMask = period - 1;
    if ((period & pMask) === 0 && period <= 256) {
      const x0 = xi & pMask, x1 = (xi + 1) & pMask;
      const y0 = (yi & pMask) << 8, y1 = ((yi + 1) & pMask) << 8;
      const a = HASH_LUT[y0 | x0], b = HASH_LUT[y0 | x1];
      const c = HASH_LUT[y1 | x0], d = HASH_LUT[y1 | x1];
      return (a + (b - a) * u) * (1 - v) + (c + (d - c) * u) * v;
    }
    const a = hash2P(xi, yi, period);
    const b = hash2P(xi + 1, yi, period);
    const c = hash2P(xi, yi + 1, period);
    const d = hash2P(xi + 1, yi + 1, period);
    return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v;
  }

  function fbm2P(x, y, basePeriod, octaves = 4) {
    let sum = 0, amp = 0.5, freq = 1, norm = 0;
    for (let o = 0; o < octaves; o++) {
      sum += amp * noise2P(x * freq, y * freq, basePeriod * freq);
      norm += amp;
      amp *= 0.5;
      freq *= 2;
    }
    return sum / norm;
  }

  function mkDirectDataTex(THREE, rgbaBytes, size, repX, repY, isSRGB) {
    const t = new THREE.DataTexture(rgbaBytes, size, size, THREE.RGBAFormat, THREE.UnsignedByteType);
    t.wrapS = THREE.RepeatWrapping;
    t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(repX, repY);
    t.colorSpace = isSRGB ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    t.generateMipmaps = true;
    t.minFilter = THREE.LinearMipmapLinearFilter;
    t.magFilter = THREE.LinearFilter;
    t.anisotropy = 8;
    t.needsUpdate = true;
    t.userData = { shared: true };
    return t;
  }

  // Direct Uint8Array Scharr Tangent-Space NormalMap + Toksvig (2005) Energy-Preserving
  // Normal-Variance Roughness Mipmap Pyramid (Zero DOM Canvas, Zero Specular Shimmering!)
  function buildPBRMapsFromFields(THREE, size, heightField, roughField, aoField, normalStrength, repX, repY, metalVal = 0.0) {
    const nd0 = new Uint8Array(size * size * 4);
    const od0 = new Uint8Array(size * size * 4);
    const mask = size - 1;
    const isPow2 = (size & mask) === 0;
    const nScale = normalStrength * 0.25;
    const metalByte = Math.max(0, Math.min(255, (metalVal * 255 + 0.5) | 0));

    // Keep float 3D normals + AO + roughness for exact multi-level Toksvig variance mipchain
    let curNx = new Float32Array(size * size);
    let curNy = new Float32Array(size * size);
    let curNz = new Float32Array(size * size);
    let curAO = new Float32Array(size * size);
    let curRg = new Float32Array(size * size);

    for (let y = 0; y < size; y++) {
      const ym1 = isPow2 ? ((y - 1) & mask) * size : ((y - 1 + size) % size) * size;
      const y0  = y * size;
      const yp1 = isPow2 ? ((y + 1) & mask) * size : ((y + 1) % size) * size;
      for (let x = 0; x < size; x++) {
        const xm1 = isPow2 ? ((x - 1) & mask) : ((x - 1 + size) % size);
        const xp1 = isPow2 ? ((x + 1) & mask) : ((x + 1) % size);
        const tl = heightField[ym1 + xm1], t = heightField[ym1 + x], tr = heightField[ym1 + xp1];
        const l  = heightField[y0  + xm1],                           r  = heightField[y0  + xp1];
        const bl = heightField[yp1 + xm1], b = heightField[yp1 + x], br = heightField[yp1 + xp1];
        const dx = (3 * tr + 10 * r + 3 * br) - (3 * tl + 10 * l + 3 * bl);
        const dy = (3 * bl + 10 * b + 3 * br) - (3 * tl + 10 * t + 3 * tr);
        const rawX = -dx * nScale;
        const rawY = dy * nScale;
        const inv = 1.0 / Math.sqrt(rawX * rawX + rawY * rawY + 1.0);
        const ux = rawX * inv, uy = rawY * inv, uz = inv;

        const idx = y0 + x;
        curNx[idx] = ux; curNy[idx] = uy; curNz[idx] = uz;
        const ao = aoField ? aoField[idx] : 1.0;
        const rg = roughField ? roughField[idx] : 0.5;
        curAO[idx] = ao; curRg[idx] = rg;

        const o = idx << 2;
        nd0[o]     = Math.max(0, Math.min(255, ((ux * 0.5 + 0.5) * 255 + 0.5) | 0));
        nd0[o + 1] = Math.max(0, Math.min(255, ((uy * 0.5 + 0.5) * 255 + 0.5) | 0));
        nd0[o + 2] = Math.max(0, Math.min(255, ((uz * 0.5 + 0.5) * 255 + 0.5) | 0));
        nd0[o + 3] = 255;

        od0[o]     = Math.max(0, Math.min(255, (ao * 255 + 0.5) | 0));
        od0[o + 1] = Math.max(0, Math.min(255, (rg * 255 + 0.5) | 0));
        od0[o + 2] = metalByte;
        od0[o + 3] = 255;
      }
    }

    const normalMap = mkDirectDataTex(THREE, nd0, size, repX, repY, false);
    const ormMap = mkDirectDataTex(THREE, od0, size, repX, repY, false);

    if (isPow2 && size >= 4) {
      const nMips = [{ data: nd0, width: size, height: size }];
      const oMips = [{ data: od0, width: size, height: size }];
      let pw = size;
      while (pw > 1) {
        const nw = pw >> 1;
        const nLen = nw * nw;
        const nextNx = new Float32Array(nLen);
        const nextNy = new Float32Array(nLen);
        const nextNz = new Float32Array(nLen);
        const nextAO = new Float32Array(nLen);
        const nextRg = new Float32Array(nLen);
        const ndMip = new Uint8Array(nLen * 4);
        const odMip = new Uint8Array(nLen * 4);

        for (let y = 0; y < nw; y++) {
          const r0 = (y * 2) * pw, r1 = (y * 2 + 1) * pw;
          for (let x = 0; x < nw; x++) {
            const c0 = x * 2, c1 = c0 + 1;
            const i00 = r0 + c0, i10 = r0 + c1, i01 = r1 + c0, i11 = r1 + c1;
            // Average UNNORMALIZED 3D vectors so normal dispersion accumulates across mip levels (Toksvig 2005)
            const ax = (curNx[i00] + curNx[i10] + curNx[i01] + curNx[i11]) * 0.25;
            const ay = (curNy[i00] + curNy[i10] + curNy[i01] + curNy[i11]) * 0.25;
            const az = (curNz[i00] + curNz[i10] + curNz[i01] + curNz[i11]) * 0.25;
            const len = Math.max(0.05, Math.min(1.0, Math.sqrt(ax * ax + ay * ay + az * az)));
            const invL = 1.0 / len;

            const aoAvg = (curAO[i00] + curAO[i10] + curAO[i01] + curAO[i11]) * 0.25;
            const rgSqAvg = (
              curRg[i00] * curRg[i00] + curRg[i10] * curRg[i10] +
              curRg[i01] * curRg[i01] + curRg[i11] * curRg[i11]
            ) * 0.25;
            // Toksvig variance sigma^2 = (1 - ||N_avg||) / ||N_avg|| widens GGX roughness to conserve energy!
            const toksvigVar = (1.0 - len) / len;
            const rgComp = Math.min(1.0, Math.sqrt(rgSqAvg + Math.min(0.36, 0.68 * toksvigVar)));

            const dst = y * nw + x;
            nextNx[dst] = ax; nextNy[dst] = ay; nextNz[dst] = az;
            nextAO[dst] = aoAvg; nextRg[dst] = rgComp;

            const o = dst << 2;
            ndMip[o]     = Math.max(0, Math.min(255, ((ax * invL * 0.5 + 0.5) * 255 + 0.5) | 0));
            ndMip[o + 1] = Math.max(0, Math.min(255, ((ay * invL * 0.5 + 0.5) * 255 + 0.5) | 0));
            ndMip[o + 2] = Math.max(0, Math.min(255, ((az * invL * 0.5 + 0.5) * 255 + 0.5) | 0));
            ndMip[o + 3] = 255;

            odMip[o]     = Math.max(4, Math.min(255, (aoAvg * 255 + 0.5) | 0));
            odMip[o + 1] = Math.max(12, Math.min(255, (rgComp * 255 + 0.5) | 0));
            odMip[o + 2] = metalByte;
            odMip[o + 3] = 255;
          }
        }
        nMips.push({ data: ndMip, width: nw, height: nw });
        oMips.push({ data: odMip, width: nw, height: nw });
        curNx = nextNx; curNy = nextNy; curNz = nextNz;
        curAO = nextAO; curRg = nextRg;
        pw = nw;
      }
      normalMap.mipmaps = nMips;
      normalMap.generateMipmaps = false;
      normalMap.needsUpdate = true;
      ormMap.mipmaps = oMips;
      ormMap.generateMipmaps = false;
      ormMap.needsUpdate = true;
    }

    return { normalMap, ormMap };
  }

  function createHyperRealPBRTextures(THREE) {
    const mkColorCanTex = (can, repX, repY) => {
      const t = new THREE.CanvasTexture(can);
      t.wrapS = THREE.RepeatWrapping;
      t.wrapT = THREE.RepeatWrapping;
      t.repeat.set(repX, repY);
      t.colorSpace = THREE.SRGBColorSpace;
      t.anisotropy = 8;
      t.userData = { shared: true };
      return t;
    };

    // 1. 512x512 European French Blonde Oak Herringbone Parquet (Direct Uint8Array DataTexture!)
    const S_OAK = 512;
    const oakPx = new Uint8Array(S_OAK * S_OAK * 4);
    const oakH = new Float32Array(S_OAK * S_OAK);
    const oakR = new Float32Array(S_OAK * S_OAK);
    const oakAO = new Float32Array(S_OAK * S_OAK);
    const pw = 16, ratio = 4, mod2N = 2 * ratio, invSOak16 = 16.0 / S_OAK;

    for (let y = 0; y < S_OAK; y++) {
      for (let x = 0; x < S_OAK; x++) {
        const u = (x + y) * 0.5;
        const v = (x - y + S_OAK * 4) * 0.5;
        const iu = Math.floor(u / pw);
        const iv = Math.floor(v / pw);
        const d = ((iu - iv) % mod2N + mod2N) % mod2N;
        let plankIdX, plankIdY, along, across, distEdgeU, distEdgeV;
        const fu = (u / pw) - iu;
        const fv = (v / pw) - iv;

        if (d < ratio) {
          plankIdX = (iu - d) & 31;
          plankIdY = iv & 31;
          along = (d + fu) * 0.25;
          across = fv;
          distEdgeU = Math.min(d + fu, ratio - (d + fu)) * pw;
          distEdgeV = Math.min(fv, 1.0 - fv) * pw;
        } else {
          const s = d - ratio;
          plankIdX = (iu & 31) + 64;
          plankIdY = (iv + s) & 31;
          along = ((ratio - 1 - s) + fv) * 0.25;
          across = fu;
          distEdgeU = Math.min(fu, 1.0 - fu) * pw;
          distEdgeV = Math.min((ratio - 1 - s) + fv, ratio - ((ratio - 1 - s) + fv)) * pw;
        }

        const edgeDist = distEdgeU < distEdgeV ? distEdgeU : distEdgeV;
        const grooveBevel = edgeDist < 1.65 ? (edgeDist / 1.65) : 1.0;

        const pSeed1 = HASH_LUT[(((plankIdY * 13 + 5) & 127) << 8) | ((plankIdX * 7 + 3) & 127)];
        const pSeed2 = HASH_LUT[(((plankIdY * 23 + 17) & 127) << 8) | ((plankIdX * 19 + 11) & 127)];

        const gx = along * 6.5 + pSeed1 * 12.0;
        const gy = (across - 0.5) * (1.8 + pSeed2 * 1.4) + (pSeed2 - 0.5) * 0.9;
        const warp = fbm2P(x * invSOak16, y * invSOak16, 16, 3) * 0.35;
        const rA = gy * 3.4 + warp, rB = Math.sin(gx * 0.55) * 0.95;
        const ringCoord = Math.sqrt(rA * rA + rB * rB) * 8.5;
        const ringWave = 0.5 + 0.5 * Math.sin(ringCoord * 6.2831853);
        const fineFibers = noise2P((along + pSeed1) * 128, (across + pSeed2) * 32, 128);
        const pores = fineFibers > 0.72 ? (fineFibers - 0.72) * 3.5 : 0.0;

        const plankVal = (pSeed1 - 0.5) * 26.0 + (pSeed2 - 0.5) * 10.0;
        const grainDark = (1.0 - ringWave) * 18.0 + pores * 22.0;
        const seamShade = 0.38 + 0.62 * Math.sqrt(grooveBevel);
        const R = (204 + plankVal - grainDark) * seamShade;
        const G = (166 + plankVal * 0.84 - grainDark * 0.88) * seamShade;
        const B = (121 + plankVal * 0.65 - grainDark * 0.76) * seamShade;

        const idx = y * S_OAK + x, o = idx << 2;
        oakPx[o]     = Math.max(32, Math.min(232, (R + 0.5) | 0));
        oakPx[o + 1] = Math.max(26, Math.min(205, (G + 0.5) | 0));
        oakPx[o + 2] = Math.max(18, Math.min(168, (B + 0.5) | 0));
        oakPx[o + 3] = 255;

        oakH[idx] = grooveBevel * (0.82 + ringWave * 0.12 - pores * 0.16);
        oakR[idx] = grooveBevel < 0.45 ? 0.82 : Math.max(0.18, Math.min(0.58, 0.24 + (1.0 - ringWave) * 0.12 + pores * 0.28 + (pSeed2 - 0.5) * 0.06));
        oakAO[idx] = 0.45 + 0.55 * grooveBevel * (1.0 - pores * 0.18);
      }
    }
    const oakMaps = buildPBRMapsFromFields(THREE, S_OAK, oakH, oakR, oakAO, 2.2, 3.8, 3.8);
    const oakAlbedo = mkDirectDataTex(THREE, oakPx, S_OAK, 3.8, 3.8, true);

    // 2. 512x512 Honed Calacatta Gold & Breccia Marble (Direct Uint8Array DataTexture!)
    const S_MAR = 512;
    const marPx = new Uint8Array(S_MAR * S_MAR * 4);
    const marH = new Float32Array(S_MAR * S_MAR);
    const marR = new Float32Array(S_MAR * S_MAR);
    const marAO = new Float32Array(S_MAR * S_MAR);
    const invSMar = 1.0 / S_MAR;

    for (let y = 0; y < S_MAR; y++) {
      const v = y * invSMar;
      for (let x = 0; x < S_MAR; x++) {
        const u = x * invSMar;
        const w1 = fbm2P(u * 6, v * 6, 6, 3);
        const w2 = fbm2P(u * 12 + w1 * 1.8, v * 12 - w1 * 1.4, 12, 3);
        const t1 = Math.max(0.0, 1.0 - Math.abs(Math.sin((u * 2.0 + v * 1.0 + w2 * 1.35) * Math.PI)) * 4.8);
        const vein1 = t1 * t1 * Math.sqrt(t1);
        const t2 = Math.max(0.0, 1.0 - Math.abs(Math.sin((u * 4.0 - v * 2.0 + w1 * 1.65) * Math.PI)) * 7.2);
        const vein2 = t2 * t2;
        const cloud = fbm2P(u * 8 + 3.1, v * 8 + 1.7, 8, 2);

        const idx = y * S_MAR + x, o = idx << 2;
        marPx[o]     = Math.max(70, Math.min(238, (232 - cloud * 12 - vein1 * 48 - vein2 * 22 + 0.5) | 0));
        marPx[o + 1] = Math.max(68, Math.min(235, (229 - cloud * 12 - vein1 * 56 - vein2 * 36 + 0.5) | 0));
        marPx[o + 2] = Math.max(65, Math.min(230, (223 - cloud * 10 - vein1 * 62 - vein2 * 58 + 0.5) | 0));
        marPx[o + 3] = 255;

        marH[idx] = 0.92 - vein1 * 0.12 - vein2 * 0.08 + cloud * 0.04;
        marR[idx] = 0.11 + vein1 * 0.14 + vein2 * 0.12 + cloud * 0.05;
        marAO[idx] = 1.0 - vein1 * 0.08;
      }
    }
    const marMaps = buildPBRMapsFromFields(THREE, S_MAR, marH, marR, marAO, 0.85, 2.2, 2.2);
    const marAlbedo = mkDirectDataTex(THREE, marPx, S_MAR, 2.2, 2.2, true);

    // 3. 256x256 American Black Walnut & Honey Timber + 512x512 Grooved Teak
    const buildTimberSet = (baseRGB, grainAmp, repX, repY, rLo, rHi) => {
      const S = 256, invS = 1.0 / S;
      const px = new Uint8Array(S * S * 4);
      const hf = new Float32Array(S * S), rf = new Float32Array(S * S), af = new Float32Array(S * S);
      for (let y = 0; y < S; y++) {
        const v = y * invS, sinV = Math.sin(v * 6.2831853) * 0.45;
        for (let x = 0; x < S; x++) {
          const u = x * invS;
          const warp = fbm2P(u * 8, v * 4, 8, 3) * 0.25;
          const rings = 0.5 + 0.5 * Math.sin(((u - 0.5) * 9.0 + warp * 5.0 + sinV) * 6.2831853);
          const fiber = noise2P(u * 128, v * 24, 128);
          const pore = fiber > 0.74 ? (fiber - 0.74) * 3.2 : 0.0;
          const delta = (rings - 0.5) * grainAmp - pore * grainAmp * 0.85;
          const idx = y * S + x, o = idx << 2;
          px[o]     = Math.max(22, Math.min(228, (baseRGB[0] + delta + 0.5) | 0));
          px[o + 1] = Math.max(16, Math.min(205, (baseRGB[1] + delta * 0.78 + 0.5) | 0));
          px[o + 2] = Math.max(12, Math.min(172, (baseRGB[2] + delta * 0.56 + 0.5) | 0));
          px[o + 3] = 255;
          hf[idx] = 0.75 + rings * 0.16 - pore * 0.22;
          rf[idx] = rLo + (1.0 - rings) * (rHi - rLo) * 0.55 + pore * 0.25;
          af[idx] = 1.0 - pore * 0.22;
        }
      }
      const maps = buildPBRMapsFromFields(THREE, S, hf, rf, af, 1.55, repX, repY);
      return { map: mkDirectDataTex(THREE, px, S, repX, repY, true), normalMap: maps.normalMap, ormMap: maps.ormMap };
    };

    const honeyTimber = buildTimberSet([176, 126, 76], 28, 2.0, 2.0, 0.24, 0.54);
    const darkWalnut  = buildTimberSet([82, 53, 34], 22, 2.0, 2.0, 0.22, 0.48);
    const teakDeck = (() => {
      const S = 512, invS = 1.0 / S;
      const px = new Uint8Array(S * S * 4);
      const hf = new Float32Array(S * S), rf = new Float32Array(S * S), af = new Float32Array(S * S);
      const planks = 12, ph = S / planks;
      for (let y = 0; y < S; y++) {
        const pid = Math.floor(y / ph), fy = (y % ph) / ph;
        const gap = Math.min(fy, 1.0 - fy) * ph;
        const isGap = gap < 2.2;
        const bev = Math.min(1.0, Math.max(0.0, (gap - 1.5) / 2.2));
        const bevShade = 0.72 + 0.28 * bev;
        const pShift = (hash2P(pid * 11, 7, 32) - 0.5) * 24;
        const v = y * invS;
        for (let x = 0; x < S; x++) {
          const idx = y * S + x, o = idx << 2;
          if (isGap) {
            px[o] = 34; px[o + 1] = 26; px[o + 2] = 20; px[o + 3] = 255;
            hf[idx] = 0.05; rf[idx] = 0.95; af[idx] = 0.22;
          } else {
            const fib = fbm2P(x * invS * 32, v * 8, 32, 2);
            px[o]     = Math.max(40, Math.min(215, ((156 + pShift + (fib - 0.5) * 26) * bevShade + 0.5) | 0));
            px[o + 1] = Math.max(30, Math.min(185, ((118 + pShift * 0.8 + (fib - 0.5) * 20) * bevShade + 0.5) | 0));
            px[o + 2] = Math.max(22, Math.min(148, ((84 + pShift * 0.6 + (fib - 0.5) * 14) * bevShade + 0.5) | 0));
            px[o + 3] = 255;
            hf[idx] = bev * (0.78 + fib * 0.2);
            rf[idx] = 0.48 + (1.0 - fib) * 0.28;
            af[idx] = 0.42 + 0.58 * bev;
          }
        }
      }
      const maps = buildPBRMapsFromFields(THREE, S, hf, rf, af, 2.8, 3.2, 3.2);
      return { map: mkDirectDataTex(THREE, px, S, 3.2, 3.2, true), normalMap: maps.normalMap, ormMap: maps.ormMap };
    })();

    // 4. 256x256 Designer Woven Bouclé & Belgian Linen Fabric
    const S_FAB = 256, invSFab = 1.0 / S_FAB;
    const fabPx = new Uint8Array(S_FAB * S_FAB * 4);
    const fabH = new Float32Array(S_FAB * S_FAB), fabR = new Float32Array(S_FAB * S_FAB), fabAO = new Float32Array(S_FAB * S_FAB);
    for (let y = 0; y < S_FAB; y++) {
      const v = y * invSFab;
      for (let x = 0; x < S_FAB; x++) {
        const u = x * invSFab;
        const warpYarn = 0.5 + 0.5 * Math.sin(u * 603.18579 + noise2P(u * 32, v * 32, 32) * 2.2);
        const weftYarn = 0.5 + 0.5 * Math.sin(v * 603.18579 + noise2P(u * 32 + 5, v * 32 + 9, 32) * 2.2);
        const nRaw = fbm2P(u * 48, v * 48, 48, 2);
        const nub = nRaw * Math.sqrt(nRaw);
        const weave = warpYarn * 0.32 + weftYarn * 0.32 + nub * 0.36;
        const lum = 224 + (weave - 0.5) * 28;
        const idx = y * S_FAB + x, o = idx << 2;
        fabPx[o]     = Math.max(165, Math.min(238, (lum + 4.5) | 0));
        fabPx[o + 1] = Math.max(160, Math.min(234, (lum + 0.5) | 0));
        fabPx[o + 2] = Math.max(148, Math.min(224, (lum - 8.5) | 0));
        fabPx[o + 3] = 255;
        fabH[idx] = weave;
        fabR[idx] = 0.78 + (1.0 - weave) * 0.18;
        fabAO[idx] = 0.68 + 0.32 * weave;
      }
    }
    const fabMaps = buildPBRMapsFromFields(THREE, S_FAB, fabH, fabR, fabAO, 2.1, 7.0, 7.0);
    const fabAlbedo = mkDirectDataTex(THREE, fabPx, S_FAB, 7.0, 7.0, true);

    // 5. 256x256 Venetian Limewash Architectural Plaster
    const S_PLS = 256, invSPls = 1.0 / S_PLS;
    const plsPx = new Uint8Array(S_PLS * S_PLS * 4);
    const plsH = new Float32Array(S_PLS * S_PLS), plsR = new Float32Array(S_PLS * S_PLS), plsAO = new Float32Array(S_PLS * S_PLS);
    for (let y = 0; y < S_PLS; y++) {
      const v = y * invSPls;
      for (let x = 0; x < S_PLS; x++) {
        const u = x * invSPls;
        const cloud = fbm2P(u * 4, v * 4, 4, 3);
        const micro = fbm2P(u * 16, v * 16, 16, 2);
        const hVal = cloud * 0.86 + micro * 0.14;
        const lum = 228 + (hVal - 0.5) * 9;
        const idx = y * S_PLS + x, o = idx << 2;
        plsPx[o]     = (lum + 2.5) | 0;
        plsPx[o + 1] = (lum + 0.5) | 0;
        plsPx[o + 2] = (lum - 3.0) | 0;
        plsPx[o + 3] = 255;
        plsH[idx] = hVal;
        plsR[idx] = 0.82 + (1.0 - cloud) * 0.12;
        plsAO[idx] = 0.94 + 0.06 * hVal;
      }
    }
    const plsMaps = buildPBRMapsFromFields(THREE, S_PLS, plsH, plsR, plsAO, 0.26, 2.2, 2.2);
    const plsAlbedo = mkDirectDataTex(THREE, plsPx, S_PLS, 2.2, 2.2, true);

    // 6. Gallery Impasto Canvas Paintings + OLED Cinema Landscape
    const mkGalleryCanvas = (kind) => {
      const c = document.createElement("canvas"); c.width = 512; c.height = 340;
      const g = c.getContext("2d");
      if (kind === "botanical") {
        const bg = g.createLinearGradient(0, 0, 512, 340);
        bg.addColorStop(0, "#ede8dd"); bg.addColorStop(1, "#dad2c2");
        g.fillStyle = bg; g.fillRect(0, 0, 512, 340);
        g.fillStyle = "rgba(116, 134, 108, 0.78)";
        g.beginPath(); g.arc(185, 175, 92, 0, Math.PI * 2); g.fill();
        g.fillStyle = "rgba(62, 82, 64, 0.85)";
        g.beginPath(); g.ellipse(295, 195, 76, 105, -0.22, 0, Math.PI * 2); g.fill();
        g.strokeStyle = "#2c352d"; g.lineWidth = 3.5;
        g.beginPath(); g.moveTo(130, 280); g.bezierCurveTo(180, 180, 260, 120, 365, 85); g.stroke();
      } else if (kind === "seascape") {
        const sg = g.createLinearGradient(0, 0, 0, 340);
        sg.addColorStop(0.0, "#dce8f2"); sg.addColorStop(0.52, "#f3e3d0");
        sg.addColorStop(0.56, "#6c8ea8"); sg.addColorStop(0.78, "#476782"); sg.addColorStop(1.0, "#c8bfa8");
        g.fillStyle = sg; g.fillRect(0, 0, 512, 340);
        g.fillStyle = "rgba(255, 245, 225, 0.55)";
        for (let i = 0; i < 18; i++) g.fillRect(160 + Math.sin(i * 1.7) * 65, 194 + i * 6, 140 - i * 5, 2);
      } else {
        const og = g.createLinearGradient(0, 0, 512, 340);
        og.addColorStop(0.0, "#0f172a"); og.addColorStop(0.45, "#1e3a5f");
        og.addColorStop(0.72, "#c27849"); og.addColorStop(1.0, "#111827");
        g.fillStyle = og; g.fillRect(0, 0, 512, 340);
      }
      return mkColorCanTex(c, 1, 1);
    };

    return {
      oakMap: oakAlbedo, oakNormalMap: oakMaps.normalMap, oakOrmMap: oakMaps.ormMap,
      marbleMap: marAlbedo, marbleNormalMap: marMaps.normalMap, marbleOrmMap: marMaps.ormMap,
      honeyMap: honeyTimber.map, honeyNormalMap: honeyTimber.normalMap, honeyOrmMap: honeyTimber.ormMap,
      walnutMap: darkWalnut.map, walnutNormalMap: darkWalnut.normalMap, walnutOrmMap: darkWalnut.ormMap,
      teakMap: teakDeck.map, teakNormalMap: teakDeck.normalMap, teakOrmMap: teakDeck.ormMap,
      boucleMap: fabAlbedo, boucleNormalMap: fabMaps.normalMap, boucleOrmMap: fabMaps.ormMap,
      plasterMap: plsAlbedo, plasterNormalMap: plsMaps.normalMap, plasterOrmMap: plsMaps.ormMap,
      botanicalArtTex: mkGalleryCanvas("botanical"),
      seascapeArtTex: mkGalleryCanvas("seascape"),
      oledScreenTex: mkGalleryCanvas("oled")
    };
  }

  function buildEquirectPanoramaAndPMREM(THREE, renderer, mode, sunAltDeg, sunAzDeg, sharedPmrem = null) {
    const W = 1024, H = 512;
    const c = document.createElement("canvas");
    c.width = W; c.height = H;
    const g = c.getContext("2d");
    g.scale(0.5, 0.5); // Reuse exact 2048x1024 drawing coordinates at 4x faster pixel fill!
    const DW = 2048, DH = 1024;

    const skyGr = g.createLinearGradient(0, 0, 0, DH);
    if (mode === "golden") {
      skyGr.addColorStop(0.00, "#243b67"); skyGr.addColorStop(0.26, "#5a5d84");
      skyGr.addColorStop(0.43, "#c87a65"); skyGr.addColorStop(0.495, "#ffcf91");
      skyGr.addColorStop(0.515, "#e09062"); skyGr.addColorStop(0.58, "#5d687e");
      skyGr.addColorStop(0.76, "#3b4659"); skyGr.addColorStop(1.00, "#222938");
    } else if (mode === "night") {
      skyGr.addColorStop(0.00, "#050914"); skyGr.addColorStop(0.42, "#0d1930");
      skyGr.addColorStop(0.50, "#192b48"); skyGr.addColorStop(0.56, "#0e1a2f");
      skyGr.addColorStop(0.75, "#09101f"); skyGr.addColorStop(1.00, "#050811");
    } else {
      skyGr.addColorStop(0.00, "#4a84c4"); skyGr.addColorStop(0.28, "#82b3e3");
      skyGr.addColorStop(0.46, "#cbe0f5"); skyGr.addColorStop(0.50, "#eef4fa");
      skyGr.addColorStop(0.53, "#aebfd0"); skyGr.addColorStop(0.68, "#9c9488");
      skyGr.addColorStop(1.00, "#7a6855");
    }
    g.fillStyle = skyGr;
    g.fillRect(0, 0, DW, DH);

    if (mode !== "night") {
      const sunU = (((sunAzDeg || 215) % 360 + 360) % 360) / 360;
      const sunV = 0.5 - Math.max(0.02, Math.min(0.46, (sunAltDeg || 25) / 180));
      const sx = sunU * DW, sy = sunV * DH;
      const sunRad = g.createRadialGradient(sx, sy, 6, sx, sy, mode === "golden" ? 340 : 240);
      sunRad.addColorStop(0.0, mode === "golden" ? "rgba(255, 244, 214, 0.98)" : "rgba(255, 253, 245, 0.98)");
      sunRad.addColorStop(0.18, mode === "golden" ? "rgba(255, 194, 120, 0.62)" : "rgba(255, 246, 224, 0.48)");
      sunRad.addColorStop(1.0, "rgba(255, 220, 180, 0.0)");
      g.fillStyle = sunRad;
      g.fillRect(0, 0, DW, DH);
    }

    const horizonY = Math.round(DH * 0.515);
    g.fillStyle = mode === "night" ? "rgba(14, 23, 42, 0.88)" : (mode === "golden" ? "rgba(138, 104, 112, 0.42)" : "rgba(152, 176, 198, 0.46)");
    g.beginPath();
    g.moveTo(0, horizonY);
    for (let x = 0; x <= DW; x += 24) {
      const mh = 34 + Math.sin(x * 0.0032) * 26 + Math.cos(x * 0.0085) * 16 + Math.sin(x * 0.021) * 6;
      g.lineTo(x, horizonY - mh);
    }
    g.lineTo(DW, horizonY);
    g.closePath();
    g.fill();

    for (let bx = 0; bx < DW; bx += 11) {
      const seed = hash2P(bx, 19, 2048);
      if (seed < 0.28) continue;
      const bw = 5 + Math.round(seed * 7);
      const bh = 8 + Math.round(Math.pow(hash2P(bx + 5, 41, 2048), 2.1) * 62);
      g.fillStyle = mode === "night" ? "rgba(13, 22, 40, 0.92)" : (mode === "golden" ? "rgba(122, 92, 98, 0.48)" : "rgba(142, 164, 186, 0.52)");
      g.fillRect(bx, horizonY - bh, bw, bh);
      if (bh > 38) g.fillRect(bx + 1.5, horizonY - bh - 5, Math.max(2, bw - 3), 5);
      if (mode !== "day") {
        g.fillStyle = mode === "night" ? "rgba(255, 218, 152, 0.72)" : "rgba(255, 232, 190, 0.34)";
        for (let wy = horizonY - bh + 3; wy < horizonY - 3; wy += 3.5) {
          for (let wx = bx + 1.2; wx < bx + bw - 1.5; wx += 2.6) {
            if (hash2P(Math.round(wx * 3), Math.round(wy * 3), 512) > 0.48) g.fillRect(wx, wy, 1.4, 1.3);
          }
        }
      }
    }

    const mistGr = g.createLinearGradient(0, horizonY - 26, 0, horizonY + 12);
    mistGr.addColorStop(0, "rgba(255,255,255,0)");
    mistGr.addColorStop(0.65, mode === "night" ? "rgba(18, 30, 54, 0.42)" : (mode === "golden" ? "rgba(248, 196, 152, 0.42)" : "rgba(226, 238, 248, 0.48)"));
    mistGr.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = mistGr;
    g.fillRect(0, horizonY - 26, DW, 38);

    const waterGr = g.createLinearGradient(0, horizonY, 0, horizonY + 170);
    if (mode === "golden") {
      waterGr.addColorStop(0, "rgba(242, 178, 128, 0.78)");
      waterGr.addColorStop(0.45, "rgba(168, 132, 138, 0.65)");
      waterGr.addColorStop(1, "rgba(78, 86, 104, 0.55)");
    } else if (mode === "night") {
      waterGr.addColorStop(0, "rgba(26, 46, 78, 0.90)");
      waterGr.addColorStop(1, "rgba(10, 18, 34, 0.92)");
    } else {
      waterGr.addColorStop(0, "rgba(164, 198, 228, 0.82)");
      waterGr.addColorStop(1, "rgba(124, 152, 178, 0.48)");
    }
    g.fillStyle = waterGr;
    g.fillRect(0, horizonY, DW, 170);

    const eqTex = new THREE.CanvasTexture(c);
    eqTex.mapping = THREE.EquirectangularReflectionMapping;
    eqTex.colorSpace = THREE.SRGBColorSpace;
    eqTex.userData = { shared: true };

    let pmremRT = null;
    if (THREE.PMREMGenerator) {
      const pmrem = sharedPmrem || new THREE.PMREMGenerator(renderer);
      if (!sharedPmrem) pmrem.compileEquirectangularShader();
      pmremRT = pmrem.fromEquirectangular(eqTex);
      pmremRT.texture.userData = { shared: true };
      if (!sharedPmrem) pmrem.dispose();
    }
    return { eqTex, pmremRT };
  }

  // ---------------------------------------------------------------------------
  // Hierarchical Material-Bucketed Static & Micro-Instance Geometry Batcher
  // Collapses 10..47 sub-meshes per furniture/ceiling/arch group into 1 indexed
  // BufferGeometry per unique (material, castShadow, receiveShadow) tuple AND
  // eliminates duplicate `#define USE_INSTANCING` D3D11 FXC shader compilations!
  // ---------------------------------------------------------------------------
  function batchGroupByMaterial(THREE, rootGroup, freezeStatic = false) {
    if (!rootGroup || !rootGroup.children || rootGroup.children.length === 0) return rootGroup;

    // Save root transform, compute local-to-root world matrices at identity, then restore!
    const savedPos = rootGroup.position.clone();
    const savedRot = rootGroup.rotation.clone();
    const savedQuat = rootGroup.quaternion.clone();
    const savedScale = rootGroup.scale.clone();

    rootGroup.position.set(0, 0, 0);
    rootGroup.quaternion.set(0, 0, 0, 1);
    rootGroup.scale.set(1, 1, 1);
    rootGroup.updateMatrixWorld(true);

    const buckets = new Map();
    const keepNodes = [];
    const disposableGeos = new Set();
    const instMat = new THREE.Matrix4();
    const normalMat = new THREE.Matrix3();
    const tmpV = new THREE.Vector3();
    const tmpN = new THREE.Vector3();

    rootGroup.traverse(obj => {
      if (obj === rootGroup || !obj.isMesh || !obj.geometry || !obj.visible) return;
      if (Array.isArray(obj.material) || !obj.material) {
        keepNodes.push({ obj, worldMat: obj.matrixWorld.clone() });
        return;
      }
      // Keep transparent meshes separate to preserve back-to-front painter sorting
      if (obj.material.transparent) {
        if (obj.isInstancedMesh && !obj.instanceColor && obj.count <= 16) {
          // Unroll tiny transparent InstancedMesh (e.g. 3 terrace glass panels) into regular Meshes
          // so `mats.glass` never triggers a duplicate `USE_INSTANCING` Physical shader compile!
          for (let ic = 0; ic < obj.count; ic++) {
            obj.getMatrixAt(ic, instMat);
            const wm = new THREE.Matrix4().multiplyMatrices(obj.matrixWorld, instMat);
            const m = new THREE.Mesh(obj.geometry, obj.material);
            m.castShadow = obj.castShadow;
            m.receiveShadow = obj.receiveShadow;
            keepNodes.push({ obj: m, worldMat: wm, isClonedUnroll: true });
          }
          if (!obj.geometry.userData?.shared) disposableGeos.add(obj.geometry);
          return;
        }
        keepNodes.push({ obj, worldMat: obj.matrixWorld.clone() });
        return;
      }
      // Keep InstancedMesh with per-instance colors (bookshelf books, Monstera leaves, colored voxels)
      if (obj.isInstancedMesh && obj.instanceColor) {
        keepNodes.push({ obj, worldMat: obj.matrixWorld.clone() });
        return;
      }

      const srcGeo = obj.geometry;
      const posAttr = srcGeo.attributes.position;
      if (!posAttr || posAttr.count < 3) return;
      if (!srcGeo.attributes.normal) srcGeo.computeVertexNormals();
      const normAttr = srcGeo.attributes.normal;
      const uvAttr = srcGeo.attributes.uv;
      const idxAttr = srcGeo.index;

      const key = `${obj.material.uuid}|${obj.castShadow ? 1 : 0}|${obj.receiveShadow ? 1 : 0}`;
      let b = buckets.get(key);
      if (!b) {
        b = { mat: obj.material, cast: !!obj.castShadow, recv: !!obj.receiveShadow, parts: [], totalVerts: 0, totalIdx: 0 };
        buckets.set(key, b);
      }

      const instCount = obj.isInstancedMesh ? obj.count : 1;
      const vCount = posAttr.count;
      const iCount = idxAttr ? idxAttr.count : vCount;

      for (let ic = 0; ic < instCount; ic++) {
        const localMat = new THREE.Matrix4();
        if (obj.isInstancedMesh) {
          obj.getMatrixAt(ic, instMat);
          localMat.multiplyMatrices(obj.matrixWorld, instMat);
        } else {
          localMat.copy(obj.matrixWorld);
        }
        b.parts.push({ srcGeo, posAttr, normAttr, uvAttr, idxAttr, localMat, vCount, iCount });
        b.totalVerts += vCount;
        b.totalIdx += iCount;
      }

      if (!srcGeo.userData?.shared) disposableGeos.add(srcGeo);
    });

    // Clear old hierarchy without disposing shared materials/textures
    while (rootGroup.children.length) rootGroup.remove(rootGroup.children[0]);

    // Re-attach preserved nodes (transparent glass, instanceColor leaves/books, multi-material arch)
    for (const item of keepNodes) {
      const m = item.obj;
      if (m.parent) m.parent.remove(m);
      item.worldMat.decompose(m.position, m.quaternion, m.scale);
      if (rootGroup.userData && rootGroup.userData.kind) {
        m.userData = { ...(m.userData || {}), kind: rootGroup.userData.kind, id: rootGroup.userData.id };
      }
      if (freezeStatic) {
        m.updateMatrix();
        m.matrixAutoUpdate = false;
      }
      rootGroup.add(m);
    }

    // Build merged single-draw-call mesh per material bucket
    for (const b of buckets.values()) {
      if (b.totalVerts < 3 || b.totalIdx < 3) continue;
      const mergedPos = new Float32Array(b.totalVerts * 3);
      const mergedNorm = new Float32Array(b.totalVerts * 3);
      const mergedUv = new Float32Array(b.totalVerts * 2);
      const mergedIdx = b.totalVerts <= 65535 ? new Uint16Array(b.totalIdx) : new Uint32Array(b.totalIdx);

      let vOff = 0, iOff = 0;
      for (const p of b.parts) {
        normalMat.getNormalMatrix(p.localMat);
        const e = p.localMat.elements;
        const m00 = e[0], m01 = e[4], m02 = e[8],  m03 = e[12];
        const m10 = e[1], m11 = e[5], m12 = e[9],  m13 = e[13];
        const m20 = e[2], m21 = e[6], m22 = e[10], m23 = e[14];

        for (let v = 0; v < p.vCount; v++) {
          const px = p.posAttr.getX(v), py = p.posAttr.getY(v), pz = p.posAttr.getZ(v);
          const o3 = (vOff + v) * 3;
          mergedPos[o3]     = m00 * px + m01 * py + m02 * pz + m03;
          mergedPos[o3 + 1] = m10 * px + m11 * py + m12 * pz + m13;
          mergedPos[o3 + 2] = m20 * px + m21 * py + m22 * pz + m23;

          if (p.normAttr) {
            tmpN.fromBufferAttribute(p.normAttr, v).applyMatrix3(normalMat).normalize();
            mergedNorm[o3] = tmpN.x; mergedNorm[o3 + 1] = tmpN.y; mergedNorm[o3 + 2] = tmpN.z;
          } else {
            mergedNorm[o3 + 1] = 1.0;
          }

          const o2 = (vOff + v) * 2;
          if (p.uvAttr) {
            mergedUv[o2] = p.uvAttr.getX(v);
            mergedUv[o2 + 1] = p.uvAttr.getY(v);
          }
        }

        if (p.idxAttr) {
          for (let k = 0; k < p.iCount; k++) mergedIdx[iOff + k] = p.idxAttr.getX(k) + vOff;
        } else {
          for (let k = 0; k < p.iCount; k++) mergedIdx[iOff + k] = k + vOff;
        }
        vOff += p.vCount;
        iOff += p.iCount;
      }

      const geo = new THREE.BufferGeometry();
      const posBuf = new THREE.BufferAttribute(mergedPos, 3);
      const normBuf = new THREE.BufferAttribute(mergedNorm, 3);
      const uvBuf = new THREE.BufferAttribute(mergedUv, 2);
      geo.setAttribute("position", posBuf);
      geo.setAttribute("normal", normBuf);
      geo.setAttribute("uv", uvBuf);
      geo.setAttribute("uv1", uvBuf);
      geo.setIndex(new THREE.BufferAttribute(mergedIdx, 1));
      geo.computeBoundingBox();
      geo.computeBoundingSphere();

      const mesh = new THREE.Mesh(geo, b.mat);
      mesh.castShadow = b.cast;
      mesh.receiveShadow = b.recv;
      if (rootGroup.userData && rootGroup.userData.kind) {
        mesh.userData = { kind: rootGroup.userData.kind, id: rootGroup.userData.id };
      }
      if (freezeStatic) {
        mesh.updateMatrix();
        mesh.matrixAutoUpdate = false;
      }
      rootGroup.add(mesh);
    }

    // Dispose consumed temporary geometries
    const keptGeoSet = new Set();
    rootGroup.traverse(o => { if (o.geometry) keptGeoSet.add(o.geometry); });
    for (const g of disposableGeos) {
      if (!keptGeoSet.has(g)) g.dispose();
    }

    // Restore root transform
    rootGroup.position.copy(savedPos);
    rootGroup.rotation.copy(savedRot);
    rootGroup.quaternion.copy(savedQuat);
    rootGroup.scale.copy(savedScale);
    if (freezeStatic) {
      rootGroup.updateMatrix();
      rootGroup.updateMatrixWorld(true);
    }
    return rootGroup;
  }

  // ---------------------------------------------------------------------------
  // Geometry Sculpting Pools
  // ---------------------------------------------------------------------------
  const _rBoxPool = new Map();
  function rBox(THREE, w, h, d, radius = 3.0, segs = 4) {
    const r = Math.min(radius, w * 0.42, h * 0.42, d * 0.42);
    const key = `${w.toFixed(1)}_${h.toFixed(1)}_${d.toFixed(1)}_${r.toFixed(1)}_${segs}`;
    if (_rBoxPool.has(key)) return _rBoxPool.get(key);
    const geo = new THREE.RoundedBoxGeometry(w, h, d, segs, r);
    if (geo.attributes.uv && !geo.attributes.uv1) geo.setAttribute("uv1", geo.attributes.uv);
    geo.userData = { shared: true };
    _rBoxPool.set(key, geo);
    return geo;
  }

  const _pillowPool = new Map();
  function getSculptedPillowGeo(THREE, w, h, d) {
    const key = `pil_${w.toFixed(0)}_${h.toFixed(0)}_${d.toFixed(0)}`;
    if (_pillowPool.has(key)) return _pillowPool.get(key);
    const geo = new THREE.BoxGeometry(w, h, d, 14, 8, 14);
    const pos = geo.attributes.position;
    const hw = w * 0.5, hh = h * 0.5, hd = d * 0.5;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i) / hw, y = pos.getY(i) / hh, z = pos.getZ(i) / hd;
      const domeXZ = Math.cos(x * Math.PI * 0.46) * Math.cos(z * Math.PI * 0.46);
      const pinch = 0.72 + 0.28 * Math.sqrt(Math.max(0.02, domeXZ));
      const crease = 1.0 - 0.06 * Math.exp(-x * x * 18.0) * Math.max(0, y);
      const ny = y * (0.52 + 0.64 * domeXZ) * crease;
      const nx = x * pinch * (0.94 + 0.06 * Math.cos(y * Math.PI * 0.5));
      const nz = z * pinch * (0.94 + 0.06 * Math.cos(y * Math.PI * 0.5));
      pos.setXYZ(i, nx * hw, ny * hh, nz * hd);
    }
    geo.computeVertexNormals();
    if (geo.attributes.uv && !geo.attributes.uv1) geo.setAttribute("uv1", geo.attributes.uv);
    geo.userData = { shared: true };
    _pillowPool.set(key, geo);
    return geo;
  }

  const _cushionPool = new Map();
  function getPlushCushionGeo(THREE, w, h, d) {
    const key = `cush_${w.toFixed(0)}_${h.toFixed(0)}_${d.toFixed(0)}`;
    if (_cushionPool.has(key)) return _cushionPool.get(key);
    const geo = new THREE.RoundedBoxGeometry(w, h, d, 5, Math.min(5.5, h * 0.34));
    const pos = geo.attributes.position;
    const hw = w * 0.5, hd = d * 0.5;
    for (let i = 0; i < pos.count; i++) {
      let x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
      const nx = x / hw, nz = z / hd;
      const crown = Math.max(0, (1.0 - nx * nx * 0.85) * (1.0 - nz * nz * 0.85));
      if (y > 0) {
        y += crown * Math.min(3.2, h * 0.14) - Math.exp(-(nx * nx + nz * nz) * 4.5) * Math.min(1.1, h * 0.05);
      }
      pos.setXYZ(i, x, y, z);
    }
    geo.computeVertexNormals();
    if (geo.attributes.uv && !geo.attributes.uv1) geo.setAttribute("uv1", geo.attributes.uv);
    geo.userData = { shared: true };
    _cushionPool.set(key, geo);
    return geo;
  }

  let _monsteraLeafGeo = null;
  let _oliveLeafGeo = null;
  function ensureBotanicalSculptGeos(THREE) {
    if (_monsteraLeafGeo) return { monsteraLeaf: _monsteraLeafGeo, oliveLeaf: _oliveLeafGeo };

    const sh = new THREE.Shape();
    sh.moveTo(0, 0);
    sh.bezierCurveTo(-9, 3, -17, 12, -16, 23);
    sh.lineTo(-9, 22); sh.lineTo(-15, 26);
    sh.bezierCurveTo(-16, 33, -12, 39, -6, 43);
    sh.lineTo(-3, 39); sh.lineTo(-5, 45);
    sh.bezierCurveTo(-2, 49, -0.5, 52, 0, 55);
    sh.bezierCurveTo(0.5, 52, 2, 49, 5, 45);
    sh.lineTo(3, 39); sh.lineTo(6, 43);
    sh.bezierCurveTo(12, 39, 16, 33, 15, 26);
    sh.lineTo(9, 22); sh.lineTo(16, 23);
    sh.bezierCurveTo(17, 12, 9, 3, 0, 0);

    const geo = new THREE.ExtrudeGeometry(sh, { depth: 0.45, bevelEnabled: true, bevelSize: 0.22, bevelThickness: 0.22, bevelSegments: 2, curveSegments: 12 });
    const pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      let x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
      const t = y / 55.0;
      const archZ = Math.sin(t * Math.PI * 0.85) * 8.5 - t * t * 11.0;
      const vFold = Math.abs(x) * 0.14;
      pos.setXYZ(i, x * 0.72, y * 0.76, z + archZ + vFold);
    }
    geo.computeVertexNormals();
    geo.userData = { shared: true };
    _monsteraLeafGeo = geo;

    const oSh = new THREE.Shape();
    oSh.moveTo(0, 0);
    oSh.quadraticCurveTo(-3.2, 7, 0, 16);
    oSh.quadraticCurveTo(3.2, 7, 0, 0);
    const oGeo = new THREE.ExtrudeGeometry(oSh, { depth: 0.25, bevelEnabled: false, curveSegments: 8 });
    oGeo.computeVertexNormals();
    oGeo.userData = { shared: true };
    _oliveLeafGeo = oGeo;
    return { monsteraLeaf: _monsteraLeafGeo, oliveLeaf: _oliveLeafGeo };
  }

  function createDesignerPlantGroup(THREE, potR, totalH, potMat, mats) {
    const { monsteraLeaf } = ensureBotanicalSculptGeos(THREE);
    const g = new THREE.Group();
    const potH = Math.min(44, Math.max(28, totalH * 0.30));

    const pts = [
      new THREE.Vector2(0, 0),
      new THREE.Vector2(potR * 0.72, 0),
      new THREE.Vector2(potR * 0.84, potH * 0.18),
      new THREE.Vector2(potR * 1.00, potH * 0.82),
      new THREE.Vector2(potR * 0.98, potH),
      new THREE.Vector2(potR * 0.88, potH),
      new THREE.Vector2(potR * 0.86, potH * 0.84)
    ];
    const potGeo = new THREE.LatheGeometry(pts, 28);
    const potMesh = new THREE.Mesh(potGeo, potMat);
    potMesh.castShadow = true; potMesh.receiveShadow = true;

    const saucer = new THREE.Mesh(new THREE.CylinderGeometry(potR * 0.84, potR * 0.78, 3.2, 24), mats.brass);
    saucer.position.y = 1.6;
    const soil = new THREE.Mesh(new THREE.CylinderGeometry(potR * 0.86, potR * 0.86, 3, 20), mats.soil);
    soil.position.y = potH - 4;
    g.add(potMesh, saucer, soil);

    const leafCount = 14;
    const stemMat = mats.plantStem;
    const leafMats = [mats.foliageDark || mats.plantStem, mats.foliageMid || mats.plantStem];

    for (let i = 0; i < leafCount; i++) {
      const goldenAng = i * 2.3999632;
      const tier = i / (leafCount - 1);
      const spreadR = potR * (0.35 + (1.0 - tier) * 0.95);
      const topY = potH + 16 + tier * (totalH - potH - 22);
      const tipX = Math.cos(goldenAng) * spreadR;
      const tipZ = Math.sin(goldenAng) * spreadR;

      const curve = new THREE.QuadraticBezierCurve3(
        new THREE.Vector3(Math.cos(goldenAng) * 2.5, potH - 3, Math.sin(goldenAng) * 2.5),
        new THREE.Vector3(tipX * 0.45, potH + (topY - potH) * 0.68, tipZ * 0.45),
        new THREE.Vector3(tipX, topY, tipZ)
      );
      const stemGeo = new THREE.TubeGeometry(curve, 8, 1.05 - tier * 0.25, 6, false);
      const stemMesh = new THREE.Mesh(stemGeo, stemMat);
      stemMesh.castShadow = true;
      g.add(stemMesh);

      const sc = (totalH / 135) * (0.72 + (1.0 - tier * 0.28) * 0.42);
      const lfMesh = new THREE.Mesh(monsteraLeaf, leafMats[i % leafMats.length]);
      lfMesh.position.set(tipX, topY, tipZ);
      lfMesh.rotation.order = "YXZ";
      lfMesh.rotation.set(0.55 + (1.0 - tier) * 0.62, Math.atan2(tipX, tipZ), (i % 2 === 0 ? 0.12 : -0.12));
      lfMesh.scale.set(sc, sc, sc);
      lfMesh.castShadow = true;
      lfMesh.receiveShadow = true;
      g.add(lfMesh);
    }
    return g;
  }

  // Template cache for pre-batched furniture assemblies (`0.02ms` clone on scenario switches & duplicate chairs/plants!)
  const _furnTemplateCache = new Map();

  function buildHyperRealFurnitureMesh(THREE, f, mats, isDollhouse) {
    const cacheKey = `${f.type}|${Math.round(f.w)}|${Math.round(f.h)}|${Math.round(f.d)}|${Math.round(f.under || 0)}|${f.variantIdx || 0}|${isDollhouse ? 1 : 0}`;
    if (_furnTemplateCache.has(cacheKey)) {
      const tpl = _furnTemplateCache.get(cacheKey);
      const cloneGrp = new THREE.Group();
      cloneGrp.userData = { kind: "furn", id: f.id };
      for (const part of tpl) {
        const m = new THREE.Mesh(part.geo, part.mat);
        m.position.copy(part.pos);
        m.quaternion.copy(part.quat);
        m.scale.copy(part.scale);
        m.castShadow = part.cast;
        m.receiveShadow = part.recv;
        m.userData = { kind: "furn", id: f.id };
        cloneGrp.add(m);
      }
      cloneGrp.position.set(f.vx, f.vy || 0, f.vz);
      cloneGrp.rotation.y = -(f.vrot || 0) * Math.PI / 180;
      return cloneGrp;
    }
    const g = new THREE.Group();
    g.userData = { kind: "furn", id: f.id };
    const addM = (geo, mat, x, y, z, rx = 0, ry = 0, rz = 0, shadow = true) => {
      const m = new THREE.Mesh(geo, mat);
      m.position.set(x, y, z);
      if (rx || ry || rz) m.rotation.set(rx, ry, rz);
      m.castShadow = shadow;
      m.receiveShadow = true;
      g.add(m);
      return m;
    };

    if (f.type === "plant") {
      const pMat = isDollhouse ? mats.terracottaPot : (f.h > 130 ? mats.travertine : mats.ceramicBase);
      g.add(createDesignerPlantGroup(THREE, Math.max(15, f.w * 0.34), f.h, pMat, mats));
    }
    else if (f.type === "sofa_sect") {
      const sw = f.w, sd = f.d;
      const legH = Math.max(4, f.under || 10);
      addM(rBox(THREE, sw + 130, 2.2, sd + 150, 1.0, 2), mats.rugWarm, -15, 1.4, -30, 0, 0, 0, false);
      for (const [lx, lz] of [[-sw * 0.44, sd * 0.36], [0, sd * 0.36], [sw * 0.44, sd * 0.36], [-sw * 0.44, -sd * 0.42], [-sw * 0.16, -sd * 0.42], [sw * 0.44, 0]]) {
        addM(new THREE.CylinderGeometry(2.6, 1.9, legH, 14), mats.brass, lx, legH * 0.5, lz);
      }
      const mainDepth = 96;
      const zBack = sd * 0.5;
      addM(rBox(THREE, sw, 14, mainDepth, 4.5, 4), mats.creamBoucle, 0, legH + 7, zBack - mainDepth * 0.5);
      addM(rBox(THREE, 102, 14, sd - mainDepth + 8, 4.5, 4), mats.creamBoucle, -sw * 0.5 + 51, legH + 7, -sd * 0.5 + (sd - mainDepth) * 0.5);

      const seatY = legH + 20.5;
      const cW = (sw - 102 - 22) / 2;
      addM(getPlushCushionGeo(THREE, 96, 16, sd - 24), mats.creamBoucle, -sw * 0.5 + 52, seatY, -4);
      addM(getPlushCushionGeo(THREE, cW, 16, mainDepth - 22), mats.creamBoucle, -sw * 0.5 + 102 + cW * 0.5, seatY, zBack - mainDepth * 0.5 - 5);
      addM(getPlushCushionGeo(THREE, cW, 16, mainDepth - 22), mats.creamBoucle, -sw * 0.5 + 102 + cW * 1.5 + 1, seatY, zBack - mainDepth * 0.5 - 5);

      addM(rBox(THREE, sw, 52, 22, 7.5, 5), mats.creamBoucle, 0, legH + 26, zBack - 11);
      addM(rBox(THREE, 22, 42, sd * 0.76, 7.5, 5), mats.creamBoucle, -sw * 0.5 + 11, legH + 21, zBack - sd * 0.38);
      addM(rBox(THREE, 22, 42, mainDepth, 7.5, 5), mats.creamBoucle, sw * 0.5 - 11, legH + 21, zBack - mainDepth * 0.5);

      for (const bx of [-sw * 0.32, -sw * 0.04, sw * 0.26]) {
        addM(getSculptedPillowGeo(THREE, 74, 36, 18), mats.warmLinen, bx, seatY + 19, zBack - 27, 0.18, 0, 0);
      }
      addM(getSculptedPillowGeo(THREE, 42, 38, 15), mats.cognacLeather, -sw * 0.38, seatY + 18, zBack - 34, 0.25, 0.32, -0.08);
      addM(getSculptedPillowGeo(THREE, 40, 36, 15), mats.sageChair, sw * 0.34, seatY + 17, zBack - 34, 0.24, -0.28, 0.06);
      addM(getSculptedPillowGeo(THREE, 46, 26, 14), mats.taupeCushion, -sw * 0.02, seatY + 13, zBack - 36, 0.32, 0.04, 0);

      const throwCurve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(-sw * 0.5 + 52, seatY + 8.5, -sd * 0.22),
        new THREE.Vector3(-sw * 0.5 + 18, seatY + 8.2, -sd * 0.30),
        new THREE.Vector3(-sw * 0.5 + 3, seatY + 2.0, -sd * 0.32),
        new THREE.Vector3(-sw * 0.5 - 1, legH + 4.0, -sd * 0.31)
      ]);
      const throwGeo = new THREE.TubeGeometry(throwCurve, 20, 12, 8, false);
      throwGeo.scale(1.0, 0.14, 2.2);
      addM(throwGeo, mats.taupeCushion, 0, 0, 0);
    }
    else if (f.type === "sofa") {
      const sw = f.w, sd = f.d, legH = 14;
      for (const [lx, lz] of [[-sw * 0.43, -sd * 0.38], [sw * 0.43, -sd * 0.38], [-sw * 0.43, sd * 0.38], [sw * 0.43, sd * 0.38]]) {
        addM(new THREE.CylinderGeometry(2.4, 1.6, legH, 14), mats.brass, lx, legH * 0.5, lz);
      }
      addM(rBox(THREE, sw, 14, sd, 5, 4), mats.emeraldVelvet, 0, legH + 7, 0);
      addM(rBox(THREE, sw, 48, 20, 7, 5), mats.emeraldVelvet, 0, legH + 24, -sd * 0.5 + 10);
      addM(rBox(THREE, 20, 38, sd, 7, 5), mats.emeraldVelvet, -sw * 0.5 + 10, legH + 19, 0);
      addM(rBox(THREE, 20, 38, sd, 7, 5), mats.emeraldVelvet, sw * 0.5 - 10, legH + 19, 0);
      const cw = (sw - 42) / 3;
      for (let i = 0; i < 3; i++) {
        const cx = -cw + i * cw;
        addM(getPlushCushionGeo(THREE, cw - 1, 15, sd - 22), mats.emeraldVelvet, cx, legH + 20, 6);
        addM(getSculptedPillowGeo(THREE, cw - 4, 32, 16), mats.emeraldVelvet, cx, legH + 38, -sd * 0.5 + 24, -0.16, 0, 0);
      }
      addM(getSculptedPillowGeo(THREE, 38, 34, 14), mats.warmLinen, -sw * 0.32, legH + 36, -sd * 0.5 + 32, -0.22, 0.25, 0);
    }
    else if (f.type === "table") {
      const tw = f.w, td = f.d, th = f.h;
      const sh = new THREE.Shape();
      const r = td * 0.46, straight = Math.max(8, tw * 0.5 - r);
      sh.absarc(straight, 0, r, -Math.PI * 0.5, Math.PI * 0.5, false);
      sh.absarc(-straight, 0, r, Math.PI * 0.5, Math.PI * 1.5, false);
      sh.closePath();
      const topGeo = new THREE.ExtrudeGeometry(sh, { depth: 3.4, bevelEnabled: true, bevelSize: 1.1, bevelThickness: 1.1, bevelSegments: 4, curveSegments: 28 });
      topGeo.rotateX(Math.PI * 0.5);
      addM(topGeo, mats.marble, 0, th, 0);

      for (const px of [-tw * 0.26, tw * 0.26]) {
        addM(new THREE.CylinderGeometry(13.5, 13.5, th - 4.2, 24), mats.walnut, px, (th - 4.2) * 0.5, 0);
        const reedInst = new THREE.InstancedMesh(new THREE.CylinderGeometry(1.15, 1.15, th - 4.5, 8), mats.walnut, 18);
        reedInst.castShadow = true;
        const dm = new THREE.Object3D();
        for (let ri = 0; ri < 18; ri++) {
          const a = (ri / 18) * Math.PI * 2;
          dm.position.set(px + Math.cos(a) * 13.7, (th - 4.5) * 0.5, Math.sin(a) * 13.7);
          dm.updateMatrix();
          reedInst.setMatrixAt(ri, dm.matrix);
        }
        reedInst.instanceMatrix.needsUpdate = true;
        g.add(reedInst);
        addM(new THREE.CylinderGeometry(14.2, 14.2, 1.8, 24), mats.brass, px, 0.9, 0);
      }

      addM(rBox(THREE, 30, 3.2, 23, 0.6, 2), mats.charcoalCab, -22, th + 1.6, 3, 0, 0.08, 0);
      addM(rBox(THREE, 26, 2.8, 20, 0.6, 2), mats.warmLinen, -21, th + 4.6, 3, 0, -0.05, 0);
      const vasePts = [new THREE.Vector2(0,0), new THREE.Vector2(5.5,0), new THREE.Vector2(8.2,7), new THREE.Vector2(6.5,15), new THREE.Vector2(3.2,20), new THREE.Vector2(4.0,22)];
      addM(new THREE.LatheGeometry(vasePts, 22), mats.ceramicBase, 20, th, -4);
      addM(new THREE.CylinderGeometry(4.2, 4.0, 7.5, 18), mats.smokedGlass, 8, th + 3.8, 10);
    }
    else if (f.type.startsWith("bed")) {
      const bw = f.w, bd = f.d;
      const isKing = f.type === "bed_king";
      const legH = Math.max(6, f.under || 12);
      if (!isDollhouse) {
        addM(rBox(THREE, bw + 90, 2.0, bd + 75, 1.0, 2), mats.rugCool, 0, 1.3, 18, 0, 0, 0, false);
      }
      const frameMat = isDollhouse ? mats.birchPly : (isKing ? mats.uphGrey : mats.honeyWood);
      addM(rBox(THREE, bw, 16, bd, 3.5, 4), frameMat, 0, legH + 8, 0);
      for (const [lx, lz] of [[-bw * 0.44, -bd * 0.44], [bw * 0.44, -bd * 0.44], [-bw * 0.44, bd * 0.44], [bw * 0.44, bd * 0.44]]) {
        addM(new THREE.CylinderGeometry(2.5, 1.7, legH, 12), isKing ? mats.walnut : mats.honeyWood, lx, legH * 0.5, lz);
      }

      const hbW = isKing ? bw + 36 : bw + 8;
      const hbH = isKing ? 112 : 96;
      const channels = isKing ? 8 : 6;
      const chW = hbW / channels;
      for (let ci = 0; ci < channels; ci++) {
        const cx = -hbW * 0.5 + (ci + 0.5) * chW;
        addM(rBox(THREE, chW - 0.8, hbH, 13, 4.2, 4), isDollhouse ? mats.birchPly : mats.uphGrey, cx, hbH * 0.5 + 4, -bd * 0.5 + 6.5);
      }
      if (isKing) {
        addM(new THREE.BoxGeometry(hbW - 12, 2.2, 2.5), mats.warmLedStrip, 0, hbH + 4.5, -bd * 0.5 + 2, 0, 0, 0, false);
      }

      const matTopY = legH + 16 + 20;
      addM(getPlushCushionGeo(THREE, bw - 8, 20, bd - 18), mats.whiteLinen, 0, legH + 26, 4);
      const duvetMat = isDollhouse ? mats.peachDuvet : (isKing ? mats.warmLinen : mats.whiteLinen);
      addM(getPlushCushionGeo(THREE, bw + 4, 15, bd * 0.66), duvetMat, 0, matTopY - 2, bd * 0.14);
      addM(rBox(THREE, bw + 5, 6.5, 22, 3.0, 4), mats.whiteLinen, 0, matTopY + 5.5, -bd * 0.16);
      addM(rBox(THREE, bw + 6, 8.5, 42, 3.8, 4), isDollhouse ? mats.mintDuvet : mats.blueThrow, 0, matTopY + 4.5, bd * 0.34);

      const pCols = isKing ? [-bw * 0.24, bw * 0.24] : (bw > 140 ? [-bw * 0.23, bw * 0.23] : [0]);
      for (const px of pCols) {
        addM(getSculptedPillowGeo(THREE, bw > 140 ? bw * 0.40 : bw * 0.66, 20, 30), mats.whiteLinen, px, matTopY + 9, -bd * 0.5 + 27, 0.38, 0, 0);
        addM(getSculptedPillowGeo(THREE, bw > 140 ? bw * 0.32 : bw * 0.50, 17, 24), isDollhouse ? mats.pilMint : mats.taupeCushion, px, matTopY + 8, -bd * 0.5 + 44, 0.28, 0, 0);
      }
      if (isKing) {
        addM(getPlushCushionGeo(THREE, bw * 0.78, 14, 42), mats.creamBoucle, 0, 36, bd * 0.5 + 28);
        for (const bx of [-bw * 0.30, bw * 0.30]) {
          addM(rBox(THREE, 6, 30, 36, 2, 3), mats.walnut, bx, 15, bd * 0.5 + 28);
        }
      }
    }
    else if (f.type === "marble_island") {
      const iw = f.w, id = f.d, ih = f.h;
      addM(rBox(THREE, iw - 14, ih - 5, id - 16, 2.0, 3), mats.charcoalCab, 0, (ih - 5) * 0.5 + 2, -4);
      addM(new THREE.BoxGeometry(iw - 22, 2.2, 3), mats.warmLedStrip, 0, 2.5, id * 0.5 - 12, 0, 0, 0, false);
      addM(rBox(THREE, iw, 6.2, id, 1.4, 4), mats.marble, 0, ih - 3.1, 0);
      addM(rBox(THREE, 6.2, ih, id, 1.4, 4), mats.marble, -iw * 0.5 + 3.1, ih * 0.5, 0);
      addM(rBox(THREE, 6.2, ih, id, 1.4, 4), mats.marble, iw * 0.5 - 3.1, ih * 0.5, 0);

      const fluteN = 28;
      const fInst = new THREE.InstancedMesh(new THREE.CylinderGeometry(1.8, 1.8, ih - 10, 8), mats.walnut, fluteN);
      const dm = new THREE.Object3D();
      for (let i = 0; i < fluteN; i++) {
        dm.position.set(-iw * 0.44 + (i / (fluteN - 1)) * (iw * 0.88), (ih - 6) * 0.5, id * 0.5 - 11);
        dm.updateMatrix(); fInst.setMatrixAt(i, dm.matrix);
      }
      fInst.instanceMatrix.needsUpdate = true; g.add(fInst);

      addM(rBox(THREE, 52, 1.5, 36, 2, 2), mats.charcoalAlum, -iw * 0.18, ih + 0.2, -6);
      const fCurve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(-iw * 0.18, ih, -22),
        new THREE.Vector3(-iw * 0.18, ih + 28, -22),
        new THREE.Vector3(-iw * 0.18, ih + 34, -10),
        new THREE.Vector3(-iw * 0.18, ih + 24, -4)
      ]);
      addM(new THREE.TubeGeometry(fCurve, 16, 1.3, 10, false), mats.brass, 0, 0, 0);

      for (const sx of [-iw * 0.28, 0, iw * 0.28]) {
        const sz = id * 0.5 + 18;
        addM(getPlushCushionGeo(THREE, 36, 8, 34), mats.creamBoucle, sx, 64, sz);
        addM(rBox(THREE, 34, 16, 6, 3, 3), mats.walnut, sx, 75, sz + 14);
        for (const [lx, lz] of [[-13, -12], [13, -12], [-13, 12], [13, 12]]) {
          addM(new THREE.CylinderGeometry(1.5, 1.1, 62, 10), mats.walnut, sx + lx, 31, sz + lz);
        }
      }
    }
    else if (f.type === "dining_grand") {
      const dw = f.w, dd = f.d, dh = f.h;
      addM(rBox(THREE, dw, 5.2, dd, 2.4, 4), mats.walnut, 0, dh - 2.6, 0);
      for (const sgn of [-1, 1]) {
        addM(rBox(THREE, 12, dh - 5, 52, 3, 3), mats.walnut, sgn * dw * 0.28, (dh - 5) * 0.5, 0, 0, 0, sgn * 0.08);
      }
      const bowlPts = [new THREE.Vector2(0,0), new THREE.Vector2(9,0), new THREE.Vector2(18,5), new THREE.Vector2(19,9), new THREE.Vector2(17,9), new THREE.Vector2(8,2)];
      addM(new THREE.LatheGeometry(bowlPts, 24), mats.travertine, 0, dh, 0);

      addM(rBox(THREE, 136, 2.8, 3.2, 1.2, 3), mats.brass, 0, 212, 0, 0, 0, 0, false);
      for (const gx of [-48, -16, 16, 48]) {
        addM(new THREE.SphereGeometry(7.2, 18, 18), mats.opalGlobe, gx, 205, 0, 0, 0, 0, false);
      }
      for (const rx of [-42, 42]) {
        addM(new THREE.CylinderGeometry(0.45, 0.45, 88, 6), mats.brass, rx, 256, 0, 0, 0, 0, false);
      }

      for (const cx of [-dw * 0.30, 0, dw * 0.30]) {
        for (const sgn of [-1, 1]) {
          const cz = sgn * (dd * 0.5 + 16);
          addM(getPlushCushionGeo(THREE, 44, 6.5, 42), mats.creamBoucle, cx, 45, cz);
          const bCurve = new THREE.QuadraticBezierCurve3(
            new THREE.Vector3(cx - 20, 68, cz - sgn * 4),
            new THREE.Vector3(cx, 70, cz + sgn * 19),
            new THREE.Vector3(cx + 20, 68, cz - sgn * 4)
          );
          addM(new THREE.TubeGeometry(bCurve, 14, 3.2, 8, false), mats.walnut, 0, 0, 0);
          for (const [lx, lz] of [[-17, -16], [17, -16], [-17, 16], [17, 16]]) {
            addM(new THREE.CylinderGeometry(1.8, 1.1, 44, 10), mats.walnut, cx + lx, 22, cz + lz);
          }
        }
      }
    }
    else if (f.type === "desk") {
      const w = f.w, d = f.d, h = f.h;
      const woodM = isDollhouse ? mats.birchPly : mats.walnut;
      addM(rBox(THREE, w, 4.8, d, 2.0, 4), woodM, 0, h - 2.4, 0);
      addM(rBox(THREE, 42, h - 18, d - 8, 2.5, 4), woodM, -w * 0.5 + 24, 14 + (h - 20) * 0.5, 0);
      for (const dy of [28, 44, 60]) {
        addM(rBox(THREE, 12, 1.4, 1.8, 0.5, 2), mats.brass, -w * 0.5 + 24, dy, d * 0.5 - 3.5);
      }
      for (const [lx, lz] of [[-w * 0.5 + 8, -d * 0.40], [-w * 0.5 + 8, d * 0.40], [w * 0.5 - 10, -d * 0.40], [w * 0.5 - 10, d * 0.40]]) {
        addM(new THREE.CylinderGeometry(2.2, 1.4, h - 4, 12), woodM, lx, (h - 4) * 0.5, lz);
      }
      addM(rBox(THREE, 68, 0.8, 38, 0.4, 2), mats.cognacLeather, 10, h + 0.4, 6);
      addM(rBox(THREE, 58, 34, 1.8, 1.0, 3), mats.silverMetal, 10, h + 24, -d * 0.24);
      addM(new THREE.BoxGeometry(55, 31, 0.4), mats.oledScreen, 10, h + 24, -d * 0.24 + 1.0);
      addM(rBox(THREE, 14, 1.2, 14, 0.5, 2), mats.silverMetal, 10, h + 0.6, -d * 0.24);
      addM(rBox(THREE, 4, 10, 1.5, 0.5, 2), mats.silverMetal, 10, h + 5.5, -d * 0.24 - 2);
      addM(rBox(THREE, 30, 1.0, 11, 0.4, 2), mats.silverMetal, 10, h + 1.0, 8);
      addM(new THREE.CylinderGeometry(7, 8, 1.8, 20), mats.brass, w * 0.34, h + 0.9, -d * 0.22);
      addM(new THREE.CylinderGeometry(1.1, 1.1, 28, 12), mats.brass, w * 0.34, h + 14, -d * 0.22);
      addM(new THREE.SphereGeometry(11, 24, 14, 0, Math.PI * 2, 0, Math.PI * 0.55), mats.brass, w * 0.34, h + 24, -d * 0.22);
      addM(new THREE.SphereGeometry(4.5, 14, 14), mats.opalGlobe, w * 0.34, h + 25, -d * 0.22, 0, 0, 0, false);
    }
    else if (f.type === "chair") {
      const seatMat = isDollhouse ? mats.dollhouseMint : mats.cognacLeather;
      const shellMat = isDollhouse ? mats.birchPly : mats.walnut;
      addM(new THREE.CylinderGeometry(2.2, 2.2, 28, 14), mats.charcoalAlum, 0, 26, 0);
      for (let k = 0; k < 4; k++) {
        const ang = (k + 0.5) * Math.PI * 0.5;
        addM(rBox(THREE, 4.2, 3.2, 30, 1.2, 2), mats.charcoalAlum, Math.sin(ang) * 14, 9, Math.cos(ang) * 14, 0.32, ang, 0);
      }
      addM(rBox(THREE, 56, 7, 50, 3.5, 4), shellMat, 0, 41, 0, -0.08, 0, 0);
      addM(getPlushCushionGeo(THREE, 52, 8.5, 46), seatMat, 0, 45.5, 1, -0.08, 0, 0);
      addM(rBox(THREE, 54, 42, 6, 4.0, 4), shellMat, 0, 64, -21, -0.18, 0, 0);
      addM(getPlushCushionGeo(THREE, 50, 38, 8.5), seatMat, 0, 64, -17.5, -0.18, 0, 0);
      for (const sgn of [-1, 1]) {
        addM(rBox(THREE, 7.5, 5.5, 36, 2.5, 3), seatMat, sgn * 26, 56, -4, -0.06, 0, 0);
        addM(rBox(THREE, 3.5, 15, 4, 1.2, 2), mats.charcoalAlum, sgn * 26, 48, -6);
      }
    }
    else if (f.type === "bookshelf") {
      const bw = f.w, bd = f.d, bh = f.h;
      addM(rBox(THREE, bw, 52, bd + 2, 2.0, 3), mats.walnut, 0, 26, 0);
      addM(rBox(THREE, 4.2, bh, bd, 1.2, 3), mats.walnut, -bw * 0.5 + 2.1, bh * 0.5, 0);
      addM(rBox(THREE, 4.2, bh, bd, 1.2, 3), mats.walnut, bw * 0.5 - 2.1, bh * 0.5, 0);
      addM(rBox(THREE, bw - 8, bh - 52, 3, 1.0, 2), mats.honeyWood, 0, 52 + (bh - 52) * 0.5, -bd * 0.5 + 2);
      addM(rBox(THREE, 3.2, bh - 56, bd - 3, 1.0, 2), mats.walnut, 0, 52 + (bh - 56) * 0.5, 0);

      const bookMats = [mats.bookTerra || mats.honeyWood, mats.bookSage || mats.sageWall, mats.bookNavy || mats.charcoalCab];
      const bookGeo = rBox(THREE, 3.8, 23, 19, 0.5, 2);
      for (let sy = 52; sy <= bh; sy += 42) {
        addM(rBox(THREE, bw - 4, 3.4, bd, 1.0, 3), mats.walnut, 0, sy, 0);
        if (sy < bh - 20) {
          addM(new THREE.BoxGeometry(bw - 14, 1.2, 2.2), mats.warmLedStrip, 0, sy + 40, -bd * 0.15, 0, 0, 0, false);
          for (let bx = -bw * 0.44; bx <= bw * 0.42; bx += 4.6) {
            if (Math.abs(bx) < 6 || (Math.abs(Math.round(bx + sy)) % 17 < 4)) continue;
            const hSc = 0.85 + (Math.abs(Math.round(bx * 3 + sy)) % 5) * 0.08;
            const bm = new THREE.Mesh(bookGeo, bookMats[Math.abs(Math.round(bx + sy)) % bookMats.length]);
            bm.position.set(bx, sy + 13.5, 1);
            bm.scale.set(1, hSc, 1);
            bm.castShadow = true; bm.receiveShadow = true;
            g.add(bm);
          }
          addM(new THREE.SphereGeometry(6.5, 18, 18), mats.ceramicBase, (sy % 84 === 52 ? 22 : -22), sy + 8.2, 2);
        }
      }
    }
    else if (f.type === "wardrobe") {
      const ww = f.w, wd = f.d, wh = f.h;
      const carcassMat = isDollhouse ? mats.lightOak : mats.walnut;
      addM(rBox(THREE, ww, 6, wd, 1.2, 3), carcassMat, 0, 3, 0);
      addM(rBox(THREE, ww, 5, wd, 1.2, 3), carcassMat, 0, wh - 2.5, 0);
      addM(rBox(THREE, 4, wh, wd, 1.2, 3), carcassMat, -ww * 0.5 + 2, wh * 0.5, 0);
      addM(rBox(THREE, 4, wh, wd, 1.2, 3), carcassMat, ww * 0.5 - 2, wh * 0.5, 0);
      addM(rBox(THREE, ww - 4, wh - 8, 3, 1.0, 2), mats.honeyWood, 0, wh * 0.5, -wd * 0.5 + 2);
      addM(rBox(THREE, 3.5, wh - 10, wd - 4, 1.0, 2), carcassMat, 0, wh * 0.5, 0);
      addM(new THREE.BoxGeometry(1.8, wh - 20, 1.8), mats.warmLedStrip, -ww * 0.46, wh * 0.5, wd * 0.32, 0, 0, 0, false);
      addM(new THREE.BoxGeometry(1.8, wh - 20, 1.8), mats.warmLedStrip, ww * 0.46, wh * 0.5, wd * 0.32, 0, 0, 0, false);
      const rod = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.1, ww * 0.46, 12), mats.brass);
      rod.rotation.z = Math.PI * 0.5; rod.position.set(ww * 0.24, wh - 28, 0); g.add(rod);
      for (let gx = ww * 0.08; gx <= ww * 0.38; gx += 9.5) {
        addM(rBox(THREE, 6.5, 76, 38, 2.5, 3), gx % 19 < 9 ? mats.warmLinen : mats.uphGrey, gx, wh - 72, 0);
      }
      for (const sy of [52, 102, 152]) addM(rBox(THREE, ww * 0.46, 3.2, wd - 6, 0.8, 2), carcassMat, -ww * 0.24, sy, 0);

      const buildGlassDoor = (dw, dh) => {
        const dg = new THREE.Group();
        const fL = new THREE.Mesh(rBox(THREE, 4, dh, 3.5, 0.8, 2), mats.bronzeAlum); fL.position.x = -dw * 0.5 + 2;
        const fR = new THREE.Mesh(rBox(THREE, 4, dh, 3.5, 0.8, 2), mats.bronzeAlum); fR.position.x = dw * 0.5 - 2;
        const fT = new THREE.Mesh(rBox(THREE, dw, 4, 3.5, 0.8, 2), mats.bronzeAlum); fT.position.y = dh * 0.5 - 2;
        const fB = new THREE.Mesh(rBox(THREE, dw, 4, 3.5, 0.8, 2), mats.bronzeAlum); fB.position.y = -dh * 0.5 + 2;
        const gl = new THREE.Mesh(new THREE.BoxGeometry(dw - 8, dh - 8, 1.4), mats.smokedGlass);
        const hnd = new THREE.Mesh(rBox(THREE, 1.6, 48, 2.5, 0.5, 2), mats.brass); hnd.position.set(dw * 0.5 - 5, 0, 2.4);
        dg.add(fL, fR, fT, fB, gl, hnd);
        return dg;
      };
      const dw = ww * 0.5 - 2, dh = wh - 10;
      const pivL = new THREE.Group();
      pivL.position.set(-ww * 0.5 + 2, wh * 0.5, wd * 0.5);
      const dL = buildGlassDoor(dw, dh); dL.position.x = dw * 0.5;
      pivL.add(dL);
      pivL.rotation.y = (f.variantIdx === 1) ? 0 : -1.18;
      g.add(pivL);

      const dR = buildGlassDoor(dw, dh);
      dR.position.set(ww * 0.25, wh * 0.5, wd * 0.5 + (f.variantIdx === 1 ? 2.5 : 0));
      g.add(dR);
    }
    else if (f.type === "tv") {
      const tw = f.w, td = f.d;
      addM(rBox(THREE, tw, 36, td, 2.5, 4), mats.walnut, 0, 24, 0);
      for (const lx of [-tw * 0.42, 0, tw * 0.42]) addM(new THREE.CylinderGeometry(2.0, 1.4, 10, 10), mats.brass, lx, 5, 0);
      const sCount = 34;
      const sInst = new THREE.InstancedMesh(new THREE.BoxGeometry(2.4, 30, 1.8), mats.honeyWood, sCount);
      const dm = new THREE.Object3D();
      for (let i = 0; i < sCount; i++) {
        dm.position.set(-tw * 0.47 + (i / (sCount - 1)) * (tw * 0.94), 24, td * 0.5 + 0.8);
        dm.updateMatrix(); sInst.setMatrixAt(i, dm.matrix);
      }
      sInst.instanceMatrix.needsUpdate = true; g.add(sInst);
      addM(rBox(THREE, tw * 0.86, 106, 2.4, 0.8, 3), mats.charcoalAlum, 0, 104, -6);
      addM(new THREE.PlaneGeometry(tw * 0.845, 102), mats.oledWallpaper, 0, 104, -4.6);
      addM(new THREE.BoxGeometry(tw * 0.76, 2.0, 2.0), mats.warmLedStrip, 0, 104, -8, 0, 0, 0, false);
    }
    else if (f.type === "speakers") {
      for (const sx of [-f.w * 0.36, f.w * 0.36]) {
        addM(rBox(THREE, 30, 3.5, 34, 1.2, 3), mats.charcoalAlum, sx, 1.8, 0);
        addM(rBox(THREE, 26, f.h - 14, 30, 4.5, 5), mats.walnut, sx, (f.h - 14) * 0.5 + 3.5, 0);
        const pod = addM(new THREE.CylinderGeometry(3.8, 5.2, 16, 18), mats.charcoalAlum, sx, f.h - 5, 2, Math.PI * 0.5, 0, 0);
        pod.castShadow = true;
        for (const [cy, cr] of [[f.h * 0.72, 6.5], [f.h * 0.48, 8.2], [f.h * 0.26, 8.2]]) {
          addM(new THREE.TorusGeometry(cr, 1.1, 10, 24), mats.brass, sx, cy, 15.2);
          addM(new THREE.CircleGeometry(cr - 0.6, 20), mats.charcoalCab, sx, cy, 15.1);
          addM(new THREE.SphereGeometry(2.1, 12, 12), mats.brass, sx, cy, 15.5);
        }
      }
    }
    else if (f.type === "arc_lamp") {
      addM(rBox(THREE, 24, 46, 20, 2.2, 4), mats.marble, 0, 23, -12);
      const arcCurve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(0, 46, -12),
        new THREE.Vector3(0, 145, -8),
        new THREE.Vector3(0, 198, 8),
        new THREE.Vector3(0, 182, 26)
      ]);
      addM(new THREE.TubeGeometry(arcCurve, 28, 1.35, 10, false), mats.brass, 0, 0, 0);
      addM(new THREE.SphereGeometry(14, 24, 16, 0, Math.PI * 2, 0, Math.PI * 0.55), mats.brass, 0, 178, 26);
      addM(new THREE.SphereGeometry(6.5, 16, 16), mats.opalGlobe, 0, 176, 26, 0, 0, 0, false);
    }
    else if (f.type === "terrace_set") {
      addM(rBox(THREE, 172, 14, 78, 2.5, 4), mats.honeyWood, 55, 16, -68);
      addM(rBox(THREE, 172, 36, 10, 2.5, 4), mats.honeyWood, 55, 36, -102);
      addM(getPlushCushionGeo(THREE, 164, 12, 70), mats.creamBoucle, 55, 28, -66);
      addM(getSculptedPillowGeo(THREE, 74, 26, 14), mats.creamBoucle, 16, 44, -92, 0.22, 0, 0);
      addM(getSculptedPillowGeo(THREE, 74, 26, 14), mats.creamBoucle, 94, 44, -92, 0.22, 0, 0);

      addM(rBox(THREE, 76, 14, 138, 2.5, 4), mats.honeyWood, -62, 16, 16);
      addM(getPlushCushionGeo(THREE, 70, 11, 130), mats.creamBoucle, -62, 27, 16);
      addM(getSculptedPillowGeo(THREE, 58, 22, 16), mats.taupeCushion, -62, 38, -36, 0.35, 0, 0);

      addM(new THREE.CylinderGeometry(36, 32, 32, 28), mats.travertine, 48, 16, 24);
      addM(new THREE.CylinderGeometry(22, 22, 2, 24), mats.charcoalCab, 48, 32.5, 24);
      addM(new THREE.SphereGeometry(9, 16, 12, 0, Math.PI * 2, 0, Math.PI * 0.5), mats.fireEmber, 48, 33, 24, 0, 0, 0, false);
    }
    else {
      addM(getPlushCushionGeo(THREE, f.w, Math.max(18, f.h - 12), f.d), mats.creamBoucle, 0, 12 + (f.h - 12) * 0.5, 0);
    }

    // Collapse 10..47 sub-meshes per furniture unit into 1..5 material-batched meshes & store reusable template!
    batchGroupByMaterial(THREE, g, false);
    const tplParts = [];
    for (const ch of g.children) {
      if (ch.isMesh && ch.geometry) {
        ch.geometry.userData = { ...(ch.geometry.userData || {}), shared: true };
        tplParts.push({
          geo: ch.geometry,
          mat: ch.material,
          pos: ch.position.clone(),
          quat: ch.quaternion.clone(),
          scale: ch.scale.clone(),
          cast: ch.castShadow,
          recv: ch.receiveShadow
        });
      }
    }
    _furnTemplateCache.set(cacheKey, tplParts);

    g.position.set(f.vx, f.vy || 0, f.vz);
    g.rotation.y = -(f.vrot || 0) * Math.PI / 180;
    return g;
  }

  function buildCofferedCeilingForZone(THREE, z, rh, mats) {
    const g = new THREE.Group();
    const zw = z.x1 - z.x0, zd = z.z1 - z.z0;
    const zcx = (z.x0 + z.x1) * 0.5, zcz = (z.z0 + z.z1) * 0.5;

    const topSlab = new THREE.Mesh(new THREE.BoxGeometry(zw + 8, 9, zd + 8), mats.ceilingPlaster);
    topSlab.position.set(zcx, rh + 10, zcz);
    topSlab.castShadow = true; topSlab.receiveShadow = true;
    g.add(topSlab);

    const rimW = Math.min(48, Math.min(zw, zd) * 0.14);
    const dropH = 12;
    const rimBoxes = [
      [zcx, rh - dropH * 0.5 + 6, z.z0 + rimW * 0.5, zw, dropH, rimW],
      [zcx, rh - dropH * 0.5 + 6, z.z1 - rimW * 0.5, zw, dropH, rimW],
      [z.x0 + rimW * 0.5, rh - dropH * 0.5 + 6, zcz, rimW, dropH, zd - rimW * 2],
      [z.x1 - rimW * 0.5, rh - dropH * 0.5 + 6, zcz, rimW, dropH, zd - rimW * 2]
    ];
    const dm = new THREE.Object3D();
    const rimInst = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), mats.ceilingPlaster, 4);
    rimInst.castShadow = true; rimInst.receiveShadow = true;
    rimBoxes.forEach(([px, py, pz, sx, sy, sz], idx) => {
      dm.position.set(px, py, pz); dm.rotation.set(0, 0, 0); dm.scale.set(sx, sy, sz); dm.updateMatrix();
      rimInst.setMatrixAt(idx, dm.matrix);
    });
    rimInst.instanceMatrix.needsUpdate = true;
    g.add(rimInst);

    const coveW = zw - rimW * 2, coveD = zd - rimW * 2;
    if (coveW > 60 && coveD > 60) {
      const coveBoxes = [
        [zcx, rh + 2.5, z.z0 + rimW + 1.2, coveW, 2.2, 2.8],
        [zcx, rh + 2.5, z.z1 - rimW - 1.2, coveW, 2.2, 2.8],
        [z.x0 + rimW + 1.2, rh + 2.5, zcz, 2.8, 2.2, coveD],
        [z.x1 - rimW - 1.2, rh + 2.5, zcz, 2.8, 2.2, coveD]
      ];
      const coveInst = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), mats.warmLedStrip, 4);
      coveBoxes.forEach(([px, py, pz, sx, sy, sz], idx) => {
        dm.position.set(px, py, pz); dm.rotation.set(0, 0, 0); dm.scale.set(sx, sy, sz); dm.updateMatrix();
        coveInst.setMatrixAt(idx, dm.matrix);
      });
      coveInst.instanceMatrix.needsUpdate = true;
      g.add(coveInst);
    }

    const dlOffsets = [[-zw * 0.25, -zd * 0.25], [zw * 0.25, -zd * 0.25], [-zw * 0.25, zd * 0.25], [zw * 0.25, zd * 0.25]];
    const ringInst = new THREE.InstancedMesh(new THREE.CylinderGeometry(4.8, 4.8, 1.5, 16), mats.charcoalAlum, 4);
    const bulbGeo = new THREE.CircleGeometry(3.4, 16);
    bulbGeo.rotateX(Math.PI * 0.5);
    const bulbInst = new THREE.InstancedMesh(bulbGeo, mats.opalGlobe, 4);
    dlOffsets.forEach(([dx, dz], idx) => {
      dm.position.set(zcx + dx, rh + 5.2, zcz + dz); dm.rotation.set(0, 0, 0); dm.scale.set(1, 1, 1); dm.updateMatrix();
      ringInst.setMatrixAt(idx, dm.matrix);
      dm.position.set(zcx + dx, rh + 4.2, zcz + dz); dm.updateMatrix();
      bulbInst.setMatrixAt(idx, dm.matrix);
    });
    ringInst.instanceMatrix.needsUpdate = true;
    bulbInst.instanceMatrix.needsUpdate = true;
    g.add(ringInst, bulbInst);

    if (z.id === "living" || z.id === "master" || z.id === "studyroom" || z.id === "kitchen") {
      const chX = z.id === "living" ? -520 : (z.id === "kitchen" ? -40 : (z.id === "master" ? 560 : 605));
      const chZ = z.id === "living" ? 135 : (z.id === "kitchen" ? 215 : (z.id === "master" ? -330 : 185));
      const dropY = rh - 54;
      const haloR = z.id === "living" ? 54 : 38;
      const canopy = new THREE.Mesh(new THREE.CylinderGeometry(7, 7, 2.2, 20), mats.brass);
      canopy.position.set(chX, rh + 4.2, chZ);
      const halo = new THREE.Mesh(new THREE.TorusGeometry(haloR, 1.35, 12, 40), mats.brass);
      halo.rotation.x = Math.PI * 0.5;
      halo.position.set(chX, dropY, chZ);
      halo.castShadow = true;
      g.add(canopy, halo);

      const nGlobes = z.id === "living" ? 8 : 6;
      const rodInst = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.45, 0.45, 58, 8), mats.brass, 3);
      for (let ri = 0; ri < 3; ri++) {
        const a = (ri / 3) * Math.PI * 2;
        dm.position.set(chX + Math.cos(a) * haloR * 0.5, dropY + 29, chZ + Math.sin(a) * haloR * 0.5);
        dm.rotation.set(Math.sin(a) * 0.35, 0, -Math.cos(a) * 0.35);
        dm.scale.set(1, 1, 1); dm.updateMatrix();
        rodInst.setMatrixAt(ri, dm.matrix);
      }
      rodInst.instanceMatrix.needsUpdate = true;

      const globeInst = new THREE.InstancedMesh(new THREE.SphereGeometry(5.6, 16, 14), mats.opalGlobe, nGlobes);
      for (let gi = 0; gi < nGlobes; gi++) {
        const a = (gi / nGlobes) * Math.PI * 2;
        const yOff = (gi % 2 === 0) ? 4.2 : -4.2;
        dm.position.set(chX + Math.cos(a) * haloR, dropY + yOff, chZ + Math.sin(a) * haloR);
        dm.rotation.set(0, 0, 0); dm.scale.set(1, 1, 1); dm.updateMatrix();
        globeInst.setMatrixAt(gi, dm.matrix);
      }
      globeInst.instanceMatrix.needsUpdate = true;
      g.add(rodInst, globeInst);
    }
    return g;
  }

  global.HyperRealAssetsV5 = {
    createHyperRealPBRTextures,
    buildEquirectPanoramaAndPMREM,
    batchGroupByMaterial,
    rBox,
    getSculptedPillowGeo,
    getPlushCushionGeo,
    createDesignerPlantGroup,
    buildHyperRealFurnitureMesh,
    buildCofferedCeilingForZone
  };
})(window);
