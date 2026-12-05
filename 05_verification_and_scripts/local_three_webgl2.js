// Real WebGL 2.0 GPU Implementation of THREE r128 Subset for Offline Chromium Sandbox Visual & GL Error Verification
// Compiles and executes real GLSL shaders, real DepthTexture FBOs, real InstancedMesh hardware instancing,
// real Shadow Maps, real CanvasTextures, and 100% verbatim ShaderMaterial post-processing passes!
(function (global) {
  const DEG2RAD = Math.PI / 180;

  class Vector2 {
    constructor(x = 0, y = 0) { this.x = x; this.y = y; this.isVector2 = true; }
    set(x, y) { this.x = x; this.y = y; return this; }
    copy(v) { this.x = v.x; this.y = v.y; return this; }
    clone() { return new Vector2(this.x, this.y); }
  }

  class Vector3 {
    constructor(x = 0, y = 0, z = 0) { this.x = x; this.y = y; this.z = z; this.isVector3 = true; }
    set(x, y, z) { this.x = x; this.y = y; this.z = z; return this; }
    copy(v) { this.x = v.x; this.y = v.y; this.z = v.z; return this; }
    clone() { return new Vector3(this.x, this.y, this.z); }
    add(v) { this.x += v.x; this.y += v.y; this.z += v.z; return this; }
    subVectors(a, b) { this.x = a.x - b.x; this.y = a.y - b.y; this.z = a.z - b.z; return this; }
    multiplyScalar(s) { this.x *= s; this.y *= s; this.z *= s; return this; }
    length() { return Math.hypot(this.x, this.y, this.z); }
    normalize() { const l = this.length() || 1; this.x /= l; this.y /= l; this.z /= l; return this; }
    crossVectors(a, b) {
      const ax = a.x, ay = a.y, az = a.z, bx = b.x, by = b.y, bz = b.z;
      this.x = ay * bz - az * by; this.y = az * bx - ax * bz; this.z = ax * by - ay * bx;
      return this;
    }
    dot(v) { return this.x * v.x + this.y * v.y + this.z * v.z; }
    applyMatrix4(m) {
      const x = this.x, y = this.y, z = this.z, e = m.elements;
      const w = 1 / ((e[3] * x + e[7] * y + e[11] * z + e[15]) || 1);
      this.x = (e[0] * x + e[4] * y + e[8] * z + e[12]) * w;
      this.y = (e[1] * x + e[5] * y + e[9] * z + e[13]) * w;
      this.z = (e[2] * x + e[6] * y + e[10] * z + e[14]) * w;
      return this;
    }
  }

  class Vector4 {
    constructor(x = 0, y = 0, z = 0, w = 1) { this.x = x; this.y = y; this.z = z; this.w = w; this.isVector4 = true; }
    set(x, y, z, w) { this.x = x; this.y = y; this.z = z; this.w = w; return this; }
    copy(v) { this.x = v.x; this.y = v.y; this.z = v.z; this.w = v.w; return this; }
  }

  class Color {
    constructor(c = 0xffffff) { this.r = 1; this.g = 1; this.b = 1; this.isColor = true; this.set(c); }
    set(c) {
      if (typeof c === "number") return this.setHex(c);
      if (typeof c === "string") {
        const m = /^#?([0-9a-f]{6})$/i.exec(c.trim());
        if (m) return this.setHex(parseInt(m[1], 16));
      }
      if (c && typeof c === "object" && "r" in c) { this.r = c.r; this.g = c.g; this.b = c.b; }
      return this;
    }
    setHex(hex) {
      hex = Math.floor(hex);
      this.r = ((hex >> 16) & 255) / 255;
      this.g = ((hex >> 8) & 255) / 255;
      this.b = (hex & 255) / 255;
      return this;
    }
    setScalar(s) { this.r = s; this.g = s; this.b = s; return this; }
    multiplyScalar(s) { this.r *= s; this.g *= s; this.b *= s; return this; }
    copy(c) { this.r = c.r; this.g = c.g; this.b = c.b; return this; }
    clone() { const c = new Color(); c.copy(this); return c; }
    convertSRGBToLinear() {
      const f = c => (c < 0.04045 ? c * 0.0773993808 : Math.pow(c * 0.9478672986 + 0.0521327014, 2.4));
      this.r = f(this.r); this.g = f(this.g); this.b = f(this.b);
      return this;
    }
  }

  class Matrix4 {
    constructor() { this.elements = new Float32Array([1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]); }
    identity() { this.elements.set([1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]); return this; }
    copy(m) { this.elements.set(m.elements); return this; }
    multiplyMatrices(a, b) {
      const ae = a.elements, be = b.elements, te = this.elements;
      const a11=ae[0],a12=ae[4],a13=ae[8],a14=ae[12], a21=ae[1],a22=ae[5],a23=ae[9],a24=ae[13],
            a31=ae[2],a32=ae[6],a33=ae[10],a34=ae[14], a41=ae[3],a42=ae[7],a43=ae[11],a44=ae[15];
      const b11=be[0],b12=be[4],b13=be[8],b14=be[12], b21=be[1],b22=be[5],b23=be[9],b24=be[13],
            b31=be[2],b32=be[6],b33=be[10],b34=be[14], b41=be[3],b42=be[7],b43=be[11],b44=be[15];
      te[0]=a11*b11+a12*b21+a13*b31+a14*b41; te[4]=a11*b12+a12*b22+a13*b32+a14*b42; te[8]=a11*b13+a12*b23+a13*b33+a14*b43; te[12]=a11*b14+a12*b24+a13*b34+a14*b44;
      te[1]=a21*b11+a22*b21+a23*b31+a24*b41; te[5]=a21*b12+a22*b22+a23*b32+a24*b42; te[9]=a21*b13+a22*b23+a23*b33+a24*b43; te[13]=a21*b14+a22*b24+a23*b34+a24*b44;
      te[2]=a31*b11+a32*b21+a33*b31+a34*b41; te[6]=a31*b12+a32*b22+a33*b32+a34*b42; te[10]=a31*b13+a32*b23+a33*b33+a34*b43; te[14]=a31*b14+a32*b24+a33*b34+a34*b44;
      te[3]=a41*b11+a42*b21+a43*b31+a44*b41; te[7]=a41*b12+a42*b22+a43*b32+a44*b42; te[11]=a41*b13+a42*b23+a43*b33+a44*b43; te[15]=a41*b14+a42*b24+a43*b34+a44*b44;
      return this;
    }
    composeTRS(pos, rot, scl) {
      const rx = rot.x || 0, ry = rot.y || 0, rz = rot.z || 0;
      const cx = Math.cos(rx), sx = Math.sin(rx), cy = Math.cos(ry), sy = Math.sin(ry), cz = Math.cos(rz), sz = Math.sin(rz);
      const te = this.elements;
      if (rot.order === "YXZ") {
        const cycz = cy * cz, cysz = cy * sz, sycz = sy * cz, sysz = sy * sz;
        te[0] = (cycz + sysz * sx) * scl.x; te[4] = ( sycz * sx - cysz) * scl.y; te[8] = (cx * sy) * scl.z;
        te[1] = (cx * sz) * scl.x;          te[5] = (cx * cz) * scl.y;           te[9] = (-sx) * scl.z;
        te[2] = (cysz * sx - sycz) * scl.x; te[6] = (sysz + cycz * sx) * scl.y;  te[10] = (cx * cy) * scl.z;
      } else {
        // XYZ default
        const czcy = cz * cy, szcy = sz * cy;
        te[0] = (cy * cz) * scl.x;                      te[4] = (-cy * sz) * scl.y;                     te[8] = sy * scl.z;
        te[1] = (cx * sz + cz * sx * sy) * scl.x;       te[5] = (cx * cz - sx * sy * sz) * scl.y;       te[9] = (-cy * sx) * scl.z;
        te[2] = (sx * sz - cx * cz * sy) * scl.x;       te[6] = (cz * sx + cx * sy * sz) * scl.y;       te[10] = (cx * cy) * scl.z;
      }
      te[3] = 0; te[7] = 0; te[11] = 0;
      te[12] = pos.x; te[13] = pos.y; te[14] = pos.z; te[15] = 1;
      return this;
    }
    makeLookAtView(eye, target, up) {
      const z = new Vector3().subVectors(eye, target);
      if (z.length() < 1e-6) z.z = 1; else z.normalize();
      const x = new Vector3().crossVectors(up, z);
      if (x.length() < 1e-6) { up = new Vector3(0, 0, 1); x.crossVectors(up, z); }
      x.normalize();
      const y = new Vector3().crossVectors(z, x);
      const e = this.elements;
      e[0]=x.x; e[4]=x.y; e[8]=x.z;  e[12]=-(x.dot(eye));
      e[1]=y.x; e[5]=y.y; e[9]=y.z;  e[13]=-(y.dot(eye));
      e[2]=z.x; e[6]=z.y; e[10]=z.z; e[14]=-(z.dot(eye));
      e[3]=0;   e[7]=0;   e[11]=0;   e[15]=1;
      return this;
    }
    makePerspective(left, right, top, bottom, near, far) {
      const e = this.elements;
      const x = 2 * near / (right - left), y = 2 * near / (top - bottom);
      const a = (right + left) / (right - left), b = (top + bottom) / (top - bottom);
      const c = -(far + near) / (far - near), d = -2 * far * near / (far - near);
      e.set([x,0,0,0, 0,y,0,0, a,b,c,-1, 0,0,d,0]);
      return this;
    }
    makeOrthographic(left, right, top, bottom, near, far) {
      const e = this.elements;
      const w = 1 / (right - left), h = 1 / (top - bottom), p = 1 / (far - near);
      e.set([2*w,0,0,0, 0,2*h,0,0, 0,0,-2*p,0, -(right+left)*w,-(top+bottom)*h,-(far+near)*p,1]);
      return this;
    }
    invert() {
      const te = this.elements, m = new Float32Array(te);
      const n11=m[0],n21=m[1],n31=m[2],n41=m[3],n12=m[4],n22=m[5],n32=m[6],n42=m[7],n13=m[8],n23=m[9],n33=m[10],n43=m[11],n14=m[12],n24=m[13],n34=m[14],n44=m[15];
      const t11=n23*n34*n42-n24*n33*n42+n24*n32*n43-n22*n34*n43-n23*n32*n44+n22*n33*n44;
      const t12=n14*n33*n42-n13*n34*n42-n14*n32*n43+n12*n34*n43+n13*n32*n44-n12*n33*n44;
      const t13=n13*n24*n42-n14*n23*n42+n14*n22*n43-n12*n24*n43-n13*n22*n44+n12*n23*n44;
      const t14=n14*n23*n32-n13*n24*n32-n14*n22*n33+n12*n24*n33+n13*n22*n34-n12*n23*n34;
      const det=n11*t11+n21*t12+n31*t13+n41*t14;
      if (Math.abs(det) < 1e-12) return this.identity();
      const id=1/det;
      te[0]=t11*id; te[1]=(n24*n33*n41-n23*n34*n41-n24*n31*n43+n21*n34*n43+n23*n31*n44-n21*n33*n44)*id;
      te[2]=(n22*n34*n41-n24*n32*n41+n24*n31*n42-n21*n34*n42-n22*n31*n44+n21*n32*n44)*id;
      te[3]=(n23*n32*n41-n22*n33*n41-n23*n31*n42+n21*n33*n42+n22*n31*n43-n21*n32*n43)*id;
      te[4]=t12*id; te[5]=(n13*n34*n41-n14*n33*n41+n14*n31*n43-n11*n34*n43-n13*n31*n44+n11*n33*n44)*id;
      te[6]=(n14*n32*n41-n12*n34*n41-n14*n31*n42+n11*n34*n42+n12*n31*n44-n11*n32*n44)*id;
      te[7]=(n12*n33*n41-n13*n32*n41+n13*n31*n42-n11*n33*n42-n12*n31*n43+n11*n32*n43)*id;
      te[8]=t13*id; te[9]=(n14*n23*n41-n13*n24*n41-n14*n21*n43+n11*n24*n43+n13*n21*n44-n11*n23*n44)*id;
      te[10]=(n12*n24*n41-n14*n22*n41+n14*n21*n42-n11*n24*n42-n12*n21*n44+n11*n22*n44)*id;
      te[11]=(n13*n22*n41-n12*n23*n41-n13*n21*n42+n11*n23*n42+n12*n21*n43-n11*n22*n43)*id;
      te[12]=t14*id; te[13]=(n13*n24*n31-n14*n23*n31+n14*n21*n33-n11*n24*n33-n13*n21*n34+n11*n23*n34)*id;
      te[14]=(n14*n22*n31-n12*n24*n31-n14*n21*n32+n11*n24*n32+n12*n21*n34-n11*n22*n34)*id;
      te[15]=(n12*n23*n31-n13*n22*n31+n13*n21*n32-n11*n23*n32-n12*n21*n33+n11*n22*n33)*id;
      return this;
    }
  }

  class BufferAttribute {
    constructor(array, itemSize) {
      this.array = array instanceof Float32Array || array instanceof Uint16Array || array instanceof Uint32Array
        ? array : new Float32Array(array);
      this.itemSize = itemSize;
      this.count = Math.floor(this.array.length / itemSize);
      this.needsUpdate = true;
    }
  }

  class BufferGeometry {
    constructor() {
      this.attributes = {};
      this.index = null;
      this.userData = {};
      this._gl = null;
    }
    setAttribute(name, attr) { this.attributes[name] = attr; return this; }
    setIndex(idx) {
      if (Array.isArray(idx)) {
        const maxV = idx.reduce((m, v) => (v > m ? v : m), 0);
        this.index = new BufferAttribute(maxV > 65535 ? new Uint32Array(idx) : new Uint16Array(idx), 1);
      } else if (idx instanceof BufferAttribute) {
        this.index = idx;
      } else {
        this.index = new BufferAttribute(new Uint16Array(idx), 1);
      }
      return this;
    }
    translate(dx, dy, dz) {
      const p = this.attributes.position?.array;
      if (p) for (let i = 0; i < p.length; i += 3) { p[i] += dx; p[i+1] += dy; p[i+2] += dz; }
      return this;
    }
    scale(sx, sy, sz) {
      const p = this.attributes.position?.array;
      if (p) for (let i = 0; i < p.length; i += 3) { p[i] *= sx; p[i+1] *= sy; p[i+2] *= sz; }
      const n = this.attributes.normal?.array;
      if (n && sx < 0) for (let i = 0; i < n.length; i += 3) { n[i] = -n[i]; }
      return this;
    }
    center() {
      const p = this.attributes.position?.array;
      if (!p || !p.length) return this;
      let minX=Infinity,minY=Infinity,minZ=Infinity,maxX=-Infinity,maxY=-Infinity,maxZ=-Infinity;
      for (let i = 0; i < p.length; i += 3) {
        if (p[i]<minX) minX=p[i]; if (p[i]>maxX) maxX=p[i];
        if (p[i+1]<minY) minY=p[i+1]; if (p[i+1]>maxY) maxY=p[i+1];
        if (p[i+2]<minZ) minZ=p[i+2]; if (p[i+2]>maxZ) maxZ=p[i+2];
      }
      return this.translate(-(minX+maxX)/2, -(minY+maxY)/2, -(minZ+maxZ)/2);
    }
    computeVertexNormals() {
      const pos = this.attributes.position?.array;
      if (!pos) return this;
      const norms = new Float32Array(pos.length);
      const idx = this.index?.array;
      const triCnt = idx ? idx.length : pos.length / 3;
      const a = new Vector3(), b = new Vector3(), c = new Vector3(), ab = new Vector3(), ac = new Vector3(), n = new Vector3();
      for (let i = 0; i < triCnt; i += 3) {
        const i0 = (idx ? idx[i] : i) * 3, i1 = (idx ? idx[i+1] : i+1) * 3, i2 = (idx ? idx[i+2] : i+2) * 3;
        a.set(pos[i0], pos[i0+1], pos[i0+2]);
        b.set(pos[i1], pos[i1+1], pos[i1+2]);
        c.set(pos[i2], pos[i2+1], pos[i2+2]);
        ab.subVectors(b, a); ac.subVectors(c, a);
        n.crossVectors(ab, ac);
        for (const k of [i0, i1, i2]) { norms[k] += n.x; norms[k+1] += n.y; norms[k+2] += n.z; }
      }
      for (let i = 0; i < norms.length; i += 3) {
        const l = Math.hypot(norms[i], norms[i+1], norms[i+2]) || 1;
        norms[i] /= l; norms[i+1] /= l; norms[i+2] /= l;
      }
      this.setAttribute("normal", new BufferAttribute(norms, 3));
      return this;
    }
    setFromPoints(pts) {
      const arr = new Float32Array(pts.length * 3);
      pts.forEach((p, i) => { arr[i*3] = p.x; arr[i*3+1] = p.y; arr[i*3+2] = p.z || 0; });
      this.setAttribute("position", new BufferAttribute(arr, 3));
      this.setAttribute("normal", new BufferAttribute(new Float32Array(pts.length * 3), 3));
      this.setAttribute("uv", new BufferAttribute(new Float32Array(pts.length * 2), 2));
      return this;
    }
    dispose() {}
  }

  class BoxGeometry extends BufferGeometry {
    constructor(w = 1, h = 1, d = 1) {
      super();
      const hw = w / 2, hh = h / 2, hd = d / 2;
      const faces = [
        { n:[0,0,1],  v:[[-hw,-hh,hd],[hw,-hh,hd],[hw,hh,hd],[-hw,hh,hd]] },
        { n:[0,0,-1], v:[[hw,-hh,-hd],[-hw,-hh,-hd],[-hw,hh,-hd],[hw,hh,-hd]] },
        { n:[0,1,0],  v:[[-hw,hh,hd],[hw,hh,hd],[hw,hh,-hd],[-hw,hh,-hd]] },
        { n:[0,-1,0], v:[[-hw,-hh,-hd],[hw,-hh,-hd],[hw,-hh,hd],[-hw,-hh,hd]] },
        { n:[1,0,0],  v:[[hw,-hh,hd],[hw,-hh,-hd],[hw,hh,-hd],[hw,hh,hd]] },
        { n:[-1,0,0], v:[[-hw,-hh,-hd],[-hw,-hh,hd],[-hw,hh,hd],[-hw,hh,-hd]] }
      ];
      const pos = [], norm = [], uv = [], idx = [];
      faces.forEach((f, fi) => {
        const base = fi * 4;
        const uvs = [[0,0],[1,0],[1,1],[0,1]];
        f.v.forEach((v, vi) => { pos.push(...v); norm.push(...f.n); uv.push(...uvs[vi]); });
        idx.push(base, base+1, base+2, base, base+2, base+3);
      });
      this.setAttribute("position", new BufferAttribute(new Float32Array(pos), 3));
      this.setAttribute("normal", new BufferAttribute(new Float32Array(norm), 3));
      this.setAttribute("uv", new BufferAttribute(new Float32Array(uv), 2));
      this.setIndex(idx);
    }
  }

  class PlaneGeometry extends BufferGeometry {
    constructor(w = 1, h = 1) {
      super();
      const hw = w / 2, hh = h / 2;
      this.setAttribute("position", new BufferAttribute(new Float32Array([-hw,-hh,0, hw,-hh,0, hw,hh,0, -hw,hh,0]), 3));
      this.setAttribute("normal", new BufferAttribute(new Float32Array([0,0,1, 0,0,1, 0,0,1, 0,0,1]), 3));
      this.setAttribute("uv", new BufferAttribute(new Float32Array([0,0, 1,0, 1,1, 0,1]), 2));
      this.setIndex([0,1,2, 0,2,3]);
    }
  }

  class CylinderGeometry extends BufferGeometry {
    constructor(rt = 1, rb = 1, h = 1, seg = 16, _hs = 1, openEnded = false) {
      super();
      seg = Math.max(6, seg);
      const hh = h / 2, pos = [], norm = [], uv = [], idx = [];
      for (let y = 0; y <= 1; y++) {
        const v = y, py = (y - 0.5) * h, r = y === 1 ? rt : rb;
        for (let s = 0; s <= seg; s++) {
          const u = s / seg, a = u * Math.PI * 2;
          const sn = Math.sin(a), cs = Math.cos(a);
          pos.push(r * sn, py, r * cs);
          norm.push(sn, 0, cs);
          uv.push(u, v);
        }
      }
      for (let s = 0; s < seg; s++) {
        const a = s, b = s + seg + 1, c = b + 1, d = a + 1;
        idx.push(a, b, d, b, c, d);
      }
      if (!openEnded) {
        const addCap = (top) => {
          const r = top ? rt : rb, py = top ? hh : -hh, ny = top ? 1 : -1;
          const centerIdx = pos.length / 3;
          pos.push(0, py, 0); norm.push(0, ny, 0); uv.push(0.5, 0.5);
          for (let s = 0; s <= seg; s++) {
            const a = (s / seg) * Math.PI * 2;
            pos.push(r * Math.sin(a), py, r * Math.cos(a));
            norm.push(0, ny, 0); uv.push(0.5, 0.5);
          }
          for (let s = 0; s < seg; s++) {
            if (top) idx.push(centerIdx, centerIdx + s + 1, centerIdx + s + 2);
            else idx.push(centerIdx, centerIdx + s + 2, centerIdx + s + 1);
          }
        };
        if (rt > 0) addCap(true);
        if (rb > 0) addCap(false);
      }
      this.setAttribute("position", new BufferAttribute(new Float32Array(pos), 3));
      this.setAttribute("normal", new BufferAttribute(new Float32Array(norm), 3));
      this.setAttribute("uv", new BufferAttribute(new Float32Array(uv), 2));
      this.setIndex(idx);
    }
  }

  class RingGeometry extends BufferGeometry {
    constructor(innerR = 0.5, outerR = 1, seg = 24, _phi = 1, thetaStart = 0, thetaLen = Math.PI * 2) {
      super();
      const pos = [], norm = [], uv = [], idx = [];
      for (let j = 0; j <= 1; j++) {
        const r = j === 0 ? innerR : outerR;
        for (let i = 0; i <= seg; i++) {
          const a = thetaStart + (i / seg) * thetaLen;
          pos.push(r * Math.cos(a), r * Math.sin(a), 0);
          norm.push(0, 0, 1); uv.push(i / seg, j);
        }
      }
      for (let i = 0; i < seg; i++) {
        const a = i, b = i + seg + 1, c = b + 1, d = a + 1;
        idx.push(a, b, d, b, c, d);
      }
      this.setAttribute("position", new BufferAttribute(new Float32Array(pos), 3));
      this.setAttribute("normal", new BufferAttribute(new Float32Array(norm), 3));
      this.setAttribute("uv", new BufferAttribute(new Float32Array(uv), 2));
      this.setIndex(idx);
    }
  }

  class DodecahedronGeometry extends CylinderGeometry {
    constructor(r = 1) { super(r * 0.72, r * 0.82, r * 1.5, 10, 1, false); }
  }

  // Ear-clipping 2D polygon triangulator for ShapeGeometry & ExtrudeGeometry (supports Roman Archways!)
  function triangulate2D(pts) {
    const n = pts.length;
    if (n < 3) return [];
    let area = 0;
    for (let i = 0; i < n; i++) {
      const p = pts[i], q = pts[(i + 1) % n];
      area += p.x * q.y - q.x * p.y;
    }
    const V = Array.from({ length: n }, (_, i) => (area >= 0 ? i : n - 1 - i));
    const tris = [];
    const snip = (u, v, w, m) => {
      const A = pts[V[u]], B = pts[V[v]], C = pts[V[w]];
      const cross = (B.x - A.x) * (C.y - A.y) - (B.y - A.y) * (C.x - A.x);
      if (cross < 1e-7) return false;
      for (let p = 0; p < m; p++) {
        if (p === u || p === v || p === w) continue;
        const P = pts[V[p]];
        const c1 = (B.x - A.x) * (P.y - A.y) - (B.y - A.y) * (P.x - A.x);
        const c2 = (C.x - B.x) * (P.y - B.y) - (C.y - B.y) * (P.x - B.x);
        const c3 = (A.x - C.x) * (P.y - C.y) - (A.y - C.y) * (P.x - C.x);
        if (c1 >= 0 && c2 >= 0 && c3 >= 0) return false;
      }
      return true;
    };
    let m = n, guard = n * 4;
    let v = m - 1;
    while (m > 2 && guard-- > 0) {
      const u = v >= m ? 0 : v;
      v = u + 1 >= m ? 0 : u + 1;
      const w = v + 1 >= m ? 0 : v + 1;
      if (snip(u, v, w, m)) {
        tris.push(V[u], V[v], V[w]);
        V.splice(v, 1);
        m--;
        guard = m * 4;
      }
    }
    return tris;
  }

  class Shape {
    constructor() { this.pts = []; }
    moveTo(x, y) { this.pts.push({ x, y }); }
    lineTo(x, y) {
      const last = this.pts[this.pts.length - 1];
      if (!last || Math.hypot(last.x - x, last.y - y) > 1e-4) this.pts.push({ x, y });
    }
    quadraticCurveTo(cx, cy, x, y) {
      const p0 = this.pts[this.pts.length - 1] || { x: 0, y: 0 };
      for (let i = 1; i <= 4; i++) {
        const t = i / 4, it = 1 - t;
        this.lineTo(it*it*p0.x + 2*it*t*cx + t*t*x, it*it*p0.y + 2*it*t*cy + t*t*y);
      }
    }
    bezierCurveTo(c1x, c1y, c2x, c2y, x, y) {
      const p0 = this.pts[this.pts.length - 1] || { x: 0, y: 0 };
      for (let i = 1; i <= 6; i++) {
        const t = i / 6, it = 1 - t;
        this.lineTo(it*it*it*p0.x + 3*it*it*t*c1x + 3*it*t*t*c2x + t*t*t*x,
                    it*it*it*p0.y + 3*it*it*t*c1y + 3*it*t*t*c2y + t*t*t*y);
      }
    }
    absarc(cx, cy, r, a0, a1, clockwise) {
      const steps = 16;
      let span = a1 - a0;
      if (clockwise && span > 0) span -= Math.PI * 2;
      if (!clockwise && span < 0) span += Math.PI * 2;
      for (let i = 0; i <= steps; i++) {
        const a = a0 + (span * i) / steps;
        this.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r);
      }
    }
    closePath() {
      if (this.pts.length > 2) {
        const f = this.pts[0], l = this.pts[this.pts.length - 1];
        if (Math.hypot(f.x - l.x, f.y - l.y) < 1e-3) this.pts.pop();
      }
    }
  }

  class ShapeGeometry extends BufferGeometry {
    constructor(shape) {
      super();
      const pts = shape.pts || [];
      const tris = triangulate2D(pts);
      const pos = [], norm = [], uv = [];
      pts.forEach(p => { pos.push(p.x, p.y, 0); norm.push(0, 0, 1); uv.push(p.x * 0.01, p.y * 0.01); });
      this.setAttribute("position", new BufferAttribute(new Float32Array(pos), 3));
      this.setAttribute("normal", new BufferAttribute(new Float32Array(norm), 3));
      this.setAttribute("uv", new BufferAttribute(new Float32Array(uv), 2));
      this.setIndex(tris);
    }
  }

  class ExtrudeGeometry extends BufferGeometry {
    constructor(shape, opts = {}) {
      super();
      const rawPts = (shape.pts || []).slice();
      if (rawPts.length > 2 && Math.hypot(rawPts[0].x - rawPts[rawPts.length-1].x, rawPts[0].y - rawPts[rawPts.length-1].y) < 1e-3) rawPts.pop();
      const depth = (opts.depth || 1) + (opts.bevelEnabled ? (opts.bevelThickness || 0) * 2 : 0);
      const z0 = opts.bevelEnabled ? -(opts.bevelThickness || 0) : 0;
      const z1 = z0 + depth;
      const tris = triangulate2D(rawPts);
      const pos = [], norm = [], uv = [], idx = [];
      let minX=Infinity,maxX=-Infinity,minY=Infinity,maxY=-Infinity;
      rawPts.forEach(p => { if(p.x<minX)minX=p.x; if(p.x>maxX)maxX=p.x; if(p.y<minY)minY=p.y; if(p.y>maxY)maxY=p.y; });
      const sx = Math.max(1, maxX - minX), sy = Math.max(1, maxY - minY);

      // Front face (+Z)
      const fBase = 0;
      rawPts.forEach(p => { pos.push(p.x, p.y, z1); norm.push(0, 0, 1); uv.push((p.x-minX)/sx, (p.y-minY)/sy); });
      for (let i = 0; i < tris.length; i += 3) idx.push(fBase + tris[i], fBase + tris[i+1], fBase + tris[i+2]);

      // Back face (-Z)
      const bBase = pos.length / 3;
      rawPts.forEach(p => { pos.push(p.x, p.y, z0); norm.push(0, 0, -1); uv.push((p.x-minX)/sx, (p.y-minY)/sy); });
      for (let i = 0; i < tris.length; i += 3) idx.push(bBase + tris[i], bBase + tris[i+2], bBase + tris[i+1]);

      // Side walls
      const n = rawPts.length;
      for (let i = 0; i < n; i++) {
        const p0 = rawPts[i], p1 = rawPts[(i + 1) % n];
        const dx = p1.x - p0.x, dy = p1.y - p0.y, len = Math.hypot(dx, dy) || 1;
        const nx = dy / len, ny = -dx / len;
        const sb = pos.length / 3;
        pos.push(p0.x, p0.y, z0,  p1.x, p1.y, z0,  p1.x, p1.y, z1,  p0.x, p0.y, z1);
        norm.push(nx, ny, 0,  nx, ny, 0,  nx, ny, 0,  nx, ny, 0);
        uv.push(0, 0,  1, 0,  1, 1,  0, 1);
        idx.push(sb, sb+1, sb+2, sb, sb+2, sb+3);
      }
      this.setAttribute("position", new BufferAttribute(new Float32Array(pos), 3));
      this.setAttribute("normal", new BufferAttribute(new Float32Array(norm), 3));
      this.setAttribute("uv", new BufferAttribute(new Float32Array(uv), 2));
      this.setIndex(idx);
    }
  }

  class CatmullRomCurve3 {
    constructor(pts) { this.pts = pts; }
    getPoints(num = 20) {
      const out = [];
      for (let i = 0; i <= num; i++) {
        const t = (i / num) * (this.pts.length - 1);
        const k = Math.min(this.pts.length - 2, Math.floor(t)), f = t - k;
        const a = this.pts[k], b = this.pts[k+1];
        out.push(new Vector3(a.x + (b.x - a.x)*f, a.y + (b.y - a.y)*f, a.z + (b.z - a.z)*f));
      }
      return out;
    }
  }

  class Object3D {
    constructor() {
      this.children = [];
      this.parent = null;
      this.position = new Vector3();
      this.rotation = { x: 0, y: 0, z: 0, order: "XYZ", set(x, y, z) { this.x = x; this.y = y; this.z = z; } };
      this.scale = new Vector3(1, 1, 1);
      this.matrix = new Matrix4();
      this.matrixWorld = new Matrix4();
      this.visible = true;
      this.castShadow = false;
      this.receiveShadow = false;
      this.userData = {};
      this.name = "";
    }
    add(...objs) {
      for (const o of objs) {
        if (!o) continue;
        if (o.parent) o.parent.remove(o);
        o.parent = this;
        this.children.push(o);
      }
      return this;
    }
    remove(o) {
      const i = this.children.indexOf(o);
      if (i >= 0) { this.children.splice(i, 1); o.parent = null; }
      return this;
    }
    updateMatrix() { this.matrix.composeTRS(this.position, this.rotation, this.scale); }
    updateMatrixWorld() {
      this.updateMatrix();
      if (this.parent) this.matrixWorld.multiplyMatrices(this.parent.matrixWorld, this.matrix);
      else this.matrixWorld.copy(this.matrix);
      for (const c of this.children) c.updateMatrixWorld();
    }
    traverse(fn) { fn(this); for (const c of this.children) c.traverse(fn); }
    getObjectByName(n) { let r = null; this.traverse(o => { if (!r && o.name === n) r = o; }); return r; }
    clone() { const c = new this.constructor(this.geometry, this.material); c.position.copy(this.position); return c; }
  }

  class Group extends Object3D {}
  class Scene extends Object3D { constructor() { super(); this.background = new Color(0xd7dee6); this.fog = null; } }
  class FogExp2 { constructor(hex, density = 0.0001) { this.color = new Color(hex); this.density = density; } }

  class Camera extends Object3D {
    constructor() { super(); this.projectionMatrix = new Matrix4(); this.matrixWorldInverse = new Matrix4(); this._target = new Vector3(); this._viewOff = null; }
    lookAt(x, y, z) {
      this._hasTarget = true;
      if (x.isVector3) this._target.copy(x); else this._target.set(x, y, z);
      this.matrixWorldInverse.makeLookAtView(this.position, this._target, new Vector3(0, 1, 0));
    }
    updateMatrixWorld() {
      super.updateMatrixWorld();
      if (this._hasTarget) this.matrixWorldInverse.makeLookAtView(this.position, this._target, new Vector3(0, 1, 0));
    }
    setViewOffset(fullW, fullH, x, y, w, h) { this._viewOff = { fullW, fullH, x, y, w, h }; this.updateProjectionMatrix(); }
    clearViewOffset() { this._viewOff = null; this.updateProjectionMatrix(); }
  }

  class PerspectiveCamera extends Camera {
    constructor(fov = 45, aspect = 1.5, near = 10, far = 20000) {
      super(); this.isPerspectiveCamera = true; this.fov = fov; this.aspect = aspect; this.near = near; this.far = far;
      this.updateProjectionMatrix();
    }
    updateProjectionMatrix() {
      let top = this.near * Math.tan(this.fov * 0.5 * DEG2RAD), height = 2 * top, width = this.aspect * height, left = -0.5 * width;
      if (this._viewOff) {
        const vo = this._viewOff;
        left += vo.x * width / vo.fullW;
        top -= vo.y * height / vo.fullH;
        width *= vo.w / vo.fullW;
        height *= vo.h / vo.fullH;
      }
      this.projectionMatrix.makePerspective(left, left + width, top, top - height, this.near, this.far);
    }
  }

  class OrthographicCamera extends Camera {
    constructor(left = -1, right = 1, top = 1, bottom = -1, near = 0.1, far = 10000) {
      super(); this.isOrthographicCamera = true; this.left = left; this.right = right; this.top = top; this.bottom = bottom; this.near = near; this.far = far;
      this.updateProjectionMatrix();
    }
    updateProjectionMatrix() {
      let dx = (this.right - this.left) / 2, dy = (this.top - this.bottom) / 2;
      let cx = (this.right + this.left) / 2, cy = (this.top + this.bottom) / 2;
      let l = cx - dx, r = cx + dx, t = cy + dy, b = cy - dy;
      if (this._viewOff) {
        const scaleW = (this.right - this.left) / this._viewOff.fullW;
        const scaleH = (this.top - this.bottom) / this._viewOff.fullH;
        l += scaleW * this._viewOff.x; r = l + scaleW * this._viewOff.w;
        t -= scaleH * this._viewOff.y; b = t - scaleH * this._viewOff.h;
      }
      this.projectionMatrix.makeOrthographic(l, r, t, b, this.near, this.far);
    }
  }

  class Material {
    constructor(opts = {}) {
      this.isMaterial = true;
      this.color = new Color(opts.color !== undefined ? opts.color : 0xffffff);
      this.emissive = new Color(opts.emissive !== undefined ? opts.emissive : 0x000000);
      this.emissiveIntensity = opts.emissiveIntensity !== undefined ? opts.emissiveIntensity : 1.0;
      this.roughness = opts.roughness !== undefined ? opts.roughness : 0.5;
      this.metalness = opts.metalness !== undefined ? opts.metalness : 0.0;
      this.opacity = opts.opacity !== undefined ? opts.opacity : 1.0;
      this.transparent = !!opts.transparent;
      this.depthWrite = opts.depthWrite !== undefined ? opts.depthWrite : true;
      this.depthTest = opts.depthTest !== undefined ? opts.depthTest : true;
      this.wireframe = !!opts.wireframe;
      this.map = opts.map || null;
      this.normalMap = opts.normalMap || null;
      this.normalScale = opts.normalScale || new Vector2(1, 1);
      this.roughnessMap = opts.roughnessMap || null;
      this.bumpMap = opts.bumpMap || null;
      this.bumpScale = opts.bumpScale || 0.2;
      this.side = opts.side || 0;
      this.userData = {};
    }
    dispose() {}
  }
  class MeshStandardMaterial extends Material { constructor(o) { super(o); this.isMeshStandardMaterial = true; } }
  class MeshPhysicalMaterial extends MeshStandardMaterial { constructor(o) { super(o); this.isMeshPhysicalMaterial = true; } }
  class MeshBasicMaterial extends Material { constructor(o) { super(o); this.isMeshBasicMaterial = true; } }
  class LineBasicMaterial extends Material { constructor(o) { super(o); this.isLineBasicMaterial = true; } }
  class LineDashedMaterial extends LineBasicMaterial {}
  class ShaderMaterial extends Material {
    constructor(o = {}) {
      super(o);
      this.isShaderMaterial = true;
      this.uniforms = o.uniforms || {};
      this.vertexShader = o.vertexShader || "";
      this.fragmentShader = o.fragmentShader || "";
    }
  }

  class Texture {
    constructor(image = null) {
      this.image = image;
      this.wrapS = 1000; this.wrapT = 1000;
      this.repeat = new Vector2(1, 1);
      this.minFilter = 1006; this.magFilter = 1006;
      this.needsUpdate = true;
      this.userData = {};
      this._glTex = null;
    }
    dispose() {}
  }
  class CanvasTexture extends Texture { constructor(c) { super(c); this.isCanvasTexture = true; } }
  class CubeTexture extends Texture { constructor(imgs) { super(imgs); this.isCubeTexture = true; } }
  class DepthTexture extends Texture {
    constructor(w, h) { super({ width: w, height: h }); this.isDepthTexture = true; }
  }
  class TextureLoader {
    load(url, onLoad) {
      const img = new Image();
      const tex = new Texture(img);
      img.onload = () => { tex.needsUpdate = true; if (onLoad) onLoad(tex); };
      img.src = url;
      return tex;
    }
  }

  class WebGLRenderTarget {
    constructor(w, h, opts = {}) {
      this.width = Math.max(1, Math.floor(w));
      this.height = Math.max(1, Math.floor(h));
      this.options = opts;
      this.texture = new Texture({ width: this.width, height: this.height });
      this.depthTexture = opts.depthTexture || null;
      this._fbo = null;
      this._dirty = true;
    }
    setSize(w, h) {
      w = Math.max(1, Math.floor(w)); h = Math.max(1, Math.floor(h));
      if (w !== this.width || h !== this.height) {
        this.width = w; this.height = h;
        this.texture.image = { width: w, height: h };
        this._dirty = true;
      }
    }
    dispose() { this._dirty = true; }
  }

  class PMREMGenerator {
    constructor() {}
    compileEquirectangularShader() {}
    fromScene() { return new WebGLRenderTarget(64, 64); }
    dispose() {}
  }

  class Mesh extends Object3D { constructor(geo, mat) { super(); this.isMesh = true; this.geometry = geo; this.material = mat; } }
  class Line extends Object3D { constructor(geo, mat) { super(); this.isLine = true; this.geometry = geo; this.material = mat; } computeLineDistances() { return this; } }
  class LineSegments extends Line { constructor(geo, mat) { super(geo, mat); this.isLineSegments = true; } }

  class InstancedMesh extends Mesh {
    constructor(geo, mat, count) {
      super(geo, mat);
      this.isInstancedMesh = true;
      this.count = count;
      this.instanceMatrix = new BufferAttribute(new Float32Array(count * 16), 16);
      this.instanceColor = null;
    }
    setMatrixAt(i, m) { this.instanceMatrix.array.set(m.elements, i * 16); }
    setColorAt(i, c) {
      if (!this.instanceColor) {
        const arr = new Float32Array(this.count * 3);
        arr.fill(1);
        this.instanceColor = new BufferAttribute(arr, 3);
      }
      this.instanceColor.array[i * 3] = c.r;
      this.instanceColor.array[i * 3 + 1] = c.g;
      this.instanceColor.array[i * 3 + 2] = c.b;
    }
  }

  class Light extends Object3D { constructor(c = 0xffffff, i = 1) { super(); this.isLight = true; this.color = new Color(c); this.intensity = i; } }
  class DirectionalLight extends Light {
    constructor(c, i) {
      super(c, i); this.isDirectionalLight = true;
      this.shadow = {
        mapSize: { width: 1024, height: 1024 },
        camera: new OrthographicCamera(-1280, 1280, 1280, -1280, 100, 7500),
        bias: -0.0002, radius: 2
      };
    }
  }
  class HemisphereLight extends Light { constructor(sky, gnd, i) { super(sky, i); this.isHemisphereLight = true; this.groundColor = new Color(gnd); } }
  class PointLight extends Light { constructor(c, i, dist = 1500) { super(c, i); this.isPointLight = true; this.distance = dist; } }

  class Plane { constructor(normal = new Vector3(0,1,0), constant = 0) { this.normal = normal; this.constant = constant; } }
  class Raycaster {
    constructor() {
      this.ray = {
        origin: new Vector3(),
        direction: new Vector3(0, -1, 0),
        intersectPlane(plane, target) {
          const denom = plane.normal.dot(this.direction);
          if (Math.abs(denom) < 1e-6) return null;
          const t = -(this.origin.dot(plane.normal) + plane.constant) / denom;
          if (t < 0) return null;
          target.copy(this.direction).multiplyScalar(t).add(this.origin);
          return target;
        }
      };
    }
    setFromCamera(ndc, cam) {
      if (!cam) return;
      cam.updateProjectionMatrix();
      const invProj = new Matrix4().copy(cam.projectionMatrix).invert();
      const invView = new Matrix4().copy(cam.matrixWorldInverse).invert();
      if (cam.isOrthographicCamera) {
        const pNear = new Vector3(ndc.x, ndc.y, -1).applyMatrix4(invProj).applyMatrix4(invView);
        const pFar = new Vector3(ndc.x, ndc.y, 1).applyMatrix4(invProj).applyMatrix4(invView);
        this.ray.origin.copy(pNear);
        this.ray.direction.subVectors(pFar, pNear).normalize();
      } else {
        this.ray.origin.copy(cam.position);
        const pFar = new Vector3(ndc.x, ndc.y, 0.5).applyMatrix4(invProj).applyMatrix4(invView);
        this.ray.direction.subVectors(pFar, cam.position).normalize();
      }
    }
    intersectObjects(objs, recursive = false) {
      const hits = [];
      const testObj = o => {
        if (!o.visible) return;
        if (o.isMesh && o.geometry?.attributes?.position) {
          // Fast AABB sphere/box check in world space
          const wp = new Vector3(0, 0, 0).applyMatrix4(o.matrixWorld);
          const toObj = new Vector3().subVectors(wp, this.ray.origin);
          const t = toObj.dot(this.ray.direction);
          if (t > 0) {
            const closest = new Vector3().copy(this.ray.direction).multiplyScalar(t).add(this.ray.origin);
            const dist = closest.subVectors(closest, wp).length();
            if (dist < 140) hits.push({ distance: t, object: o, instanceId: o.isInstancedMesh ? 0 : undefined, face: { normal: new Vector3(0,1,0) } });
          }
        }
        if (recursive) for (const c of o.children) testObj(c);
      };
      for (const o of objs) testObj(o);
      hits.sort((a, b) => a.distance - b.distance);
      return hits;
    }
  }

  // ===========================================================================
  // REAL WEBGL 2.0 RENDERER (Compiles real GLSL, real FBOs, real Shadow Maps,
  // real InstancedMesh & catches EVERY gl.getError() including feedback loops!)
  // ===========================================================================
  class WebGLRenderer {
    constructor(opts = {}) {
      this.domElement = opts.canvas || document.createElement("canvas");
      const gl = this.domElement.getContext("webgl2", { antialias: true, preserveDrawingBuffer: true });
      if (!gl) throw new Error("WebGL2 unavailable");
      this.gl = gl;
      this.capabilities = { isWebGL2: true };
      this.shadowMap = { enabled: true, type: 2 };
      this.toneMapping = 0;
      this.toneMappingExposure = 1.0;
      this.outputEncoding = 3001;
      this._dpr = 1;
      this._width = this.domElement.width || 960;
      this._height = this.domElement.height || 640;
      this._currentRT = null;
      this.info = { render: { calls: 0, triangles: 0 } };
      this.glErrors = [];
      global.__LAST_WEBGL_RENDERER__ = this;

      gl.getExtension("EXT_color_buffer_float");
      gl.getExtension("OES_texture_float_linear");

      // White fallback 1x1 texture
      this._whiteTex = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, this._whiteTex);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([255, 255, 255, 255]));

      this._flatNormTex = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, this._flatNormTex);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([128, 128, 255, 255]));

      this._buildBuiltinPrograms();
      this._initShadowFBO(1024);
    }

    getContext() { return this.gl; }
    extensions = { get: name => this.gl.getExtension(name) };
    setPixelRatio(p) { this._dpr = p || 1; }
    getPixelRatio() { return this._dpr; }
    setSize(w, h) {
      this._width = w; this._height = h;
      this.domElement.width = Math.round(w * this._dpr);
      this.domElement.height = Math.round(h * this._dpr);
    }

    _checkErr(tag) {
      const err = this.gl.getError();
      if (err !== this.gl.NO_ERROR) {
        this.glErrors.push(`${tag}:0x${err.toString(16)}`);
      }
    }

    _compile(vsSrc, fsSrc, label = "prog") {
      const gl = this.gl;
      const comp = (type, src) => {
        const sh = gl.createShader(type);
        gl.shaderSource(sh, src);
        gl.compileShader(sh);
        if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) {
          const log = gl.getShaderInfoLog(sh);
          this.glErrors.push(`COMPILE_FAIL[${label}]: ${log}`);
          throw new Error(`Shader compile error [${label}]: ${log}\n${src}`);
        }
        return sh;
      };
      const p = gl.createProgram();
      gl.attachShader(p, comp(gl.VERTEX_SHADER, vsSrc));
      gl.attachShader(p, comp(gl.FRAGMENT_SHADER, fsSrc));
      gl.linkProgram(p);
      if (!gl.getProgramParameter(p, gl.LINK_STATUS)) {
        const log = gl.getProgramInfoLog(p);
        this.glErrors.push(`LINK_FAIL[${label}]: ${log}`);
        throw new Error(`Program link error [${label}]: ${log}`);
      }
      return p;
    }

    _initShadowFBO(sz) {
      const gl = this.gl;
      this._shadSize = sz;
      this._shadFBO = gl.createFramebuffer();
      this._shadDepthTex = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, this._shadDepthTex);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT24, sz, sz, 0, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, null);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.bindFramebuffer(gl.FRAMEBUFFER, this._shadFBO);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, this._shadDepthTex, 0);
      gl.drawBuffers([gl.NONE]);
      gl.readBuffer(gl.NONE);
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    }

    _buildBuiltinPrograms() {
      this._shadowProg = this._compile(
        `#version 300 es
        precision highp float;
        layout(location=0) in vec3 position;
        layout(location=3) in vec4 iMat0;
        layout(location=4) in vec4 iMat1;
        layout(location=5) in vec4 iMat2;
        layout(location=6) in vec4 iMat3;
        uniform mat4 uModel;
        uniform mat4 uLightVP;
        uniform float uInstanced;
        void main() {
          mat4 M = uInstanced > 0.5 ? uModel * mat4(iMat0, iMat1, iMat2, iMat3) : uModel;
          gl_Position = uLightVP * (M * vec4(position, 1.0));
        }`,
        `#version 300 es
        precision highp float;
        void main() {}`,
        "shadow_depth"
      );

      this._pbrProg = this._compile(
        `#version 300 es
        precision highp float;
        layout(location=0) in vec3 position;
        layout(location=1) in vec3 normal;
        layout(location=2) in vec2 uv;
        layout(location=3) in vec4 iMat0;
        layout(location=4) in vec4 iMat1;
        layout(location=5) in vec4 iMat2;
        layout(location=6) in vec4 iMat3;
        layout(location=7) in vec3 iColor;
        uniform mat4 uModel;
        uniform mat4 uView;
        uniform mat4 uProj;
        uniform mat4 uLightVP;
        uniform float uInstanced;
        out vec3 vWorldPos;
        out vec3 vWorldNorm;
        out vec2 vUv;
        out vec3 vInstCol;
        out vec4 vShadowCoord;
        void main() {
          mat4 M = uInstanced > 0.5 ? uModel * mat4(iMat0, iMat1, iMat2, iMat3) : uModel;
          vec4 wp = M * vec4(position, 1.0);
          vWorldPos = wp.xyz;
          vWorldNorm = normalize(mat3(M) * normal);
          vUv = uv;
          vInstCol = uInstanced > 0.5 ? iColor : vec3(1.0);
          vShadowCoord = uLightVP * wp;
          gl_Position = uProj * uView * wp;
        }`,
        `#version 300 es
        precision highp float;
        in vec3 vWorldPos;
        in vec3 vWorldNorm;
        in vec2 vUv;
        in vec3 vInstCol;
        in vec4 vShadowCoord;
        uniform sampler2D uMap;
        uniform sampler2D uNormalMap;
        uniform sampler2D uRoughMap;
        uniform sampler2D uShadowMap;
        uniform vec2 uRepeat;
        uniform vec2 uNormRepeat;
        uniform vec3 uBaseColor;
        uniform vec3 uEmissive;
        uniform vec4 uMatProps; // x=roughness, y=metalness, z=opacity, w=unlit
        uniform vec2 uNormScale;
        uniform vec3 uCamPos;
        uniform vec3 uSunDir;
        uniform vec3 uSunColor;
        uniform vec3 uHemiSky;
        uniform vec3 uHemiGround;
        uniform vec3 uFillDir;
        uniform vec3 uFillColor;
        uniform vec3 uPtPos0;
        uniform vec3 uPtCol0;
        uniform vec3 uPtPos1;
        uniform vec3 uPtCol1;
        uniform vec4 uFog; // rgb + density
        uniform float uOutputSRGB;
        out vec4 fragColor;

        vec3 srgbToLin(vec3 c) { return pow(max(c, vec3(0.0)), vec3(2.2)); }

        void main() {
          vec2 uvR = vUv * uRepeat;
          vec4 texC = texture(uMap, uvR);
          vec3 albedo = srgbToLin(texC.rgb) * srgbToLin(uBaseColor) * srgbToLin(vInstCol);
          if (uMatProps.w > 0.5) {
            vec3 outUnlit = albedo + uEmissive;
            if (uOutputSRGB > 0.5) outUnlit = pow(max(outUnlit, vec3(0.0)), vec3(1.0/2.2));
            fragColor = vec4(outUnlit, uMatProps.z * texC.a);
            return;
          }

          vec3 N = normalize(vWorldNorm);
          // Cotangent perturbation from normalMap (using independent normalMap repeat!)
          vec2 uvN = vUv * uNormRepeat;
          vec3 mapN = texture(uNormalMap, uvN).xyz * 2.0 - 1.0;
          mapN.xy *= uNormScale;
          vec3 dPdx = dFdx(vWorldPos), dPdy = dFdy(vWorldPos);
          vec2 dUvx = dFdx(uvR), dUvy = dFdy(uvR);
          vec3 T = normalize(dPdx * dUvy.y - dPdy * dUvx.y + vec3(1e-5, 0.0, 0.0));
          vec3 B = normalize(cross(N, T));
          N = normalize(T * mapN.x + B * mapN.y + N * max(0.2, mapN.z));

          float roughTex = texture(uRoughMap, uvR).g;
          float rough = clamp(uMatProps.x * roughTex, 0.05, 1.0);
          float metal = clamp(uMatProps.y, 0.0, 1.0);
          vec3 V = normalize(uCamPos - vWorldPos);

          // 12-tap Rotated Poisson-Disk Soft PCF Shadow Map Lookup (Zero Banding!)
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
          }

          vec3 F0 = mix(vec3(0.04), albedo, metal);
          vec3 L = normalize(uSunDir);
          vec3 H = normalize(V + L);
          float NdotL = max(0.0, dot(N, L));
          float NdotV = max(0.001, dot(N, V));
          float NdotH = max(0.0, dot(N, H));

          // GGX Specular + Fresnel
          float a2 = pow(rough, 4.0);
          float denom = NdotH * NdotH * (a2 - 1.0) + 1.0;
          float D = a2 / max(1e-4, 3.14159 * denom * denom);
          vec3 F = F0 + (1.0 - F0) * pow(1.0 - max(0.0, dot(H, V)), 5.0);
          vec3 spec = (D * F * 0.25) / max(0.05, NdotV);

          vec3 Lo = ((1.0 - metal) * albedo / 3.14159 + spec) * uSunColor * NdotL * shadow;

          // Sky Fill + Hemisphere Bounce
          float fillNL = max(0.0, dot(N, normalize(uFillDir)));
          Lo += ((1.0 - metal) * albedo * 0.35) * uFillColor * fillNL;
          vec3 hemi = mix(uHemiGround, uHemiSky, N.y * 0.5 + 0.5);
          Lo += (1.0 - metal) * albedo * hemi * 0.92;

          // Environment Reflection + Grazing Fabric/Clearcoat Sheen
          vec3 R = reflect(-V, N);
          vec3 envCol = mix(uHemiGround * 0.85, uHemiSky * 1.35, clamp(R.y * 0.5 + 0.5, 0.0, 1.0));
          vec3 Fenv = F0 + (max(vec3(1.0 - rough), F0) - F0) * pow(1.0 - NdotV, 5.0);
          Lo += envCol * Fenv * (1.0 - rough * 0.55);

          // Interior Warm Point Lights
          for (int pi = 0; pi < 2; pi++) {
            vec3 pPos = pi == 0 ? uPtPos0 : uPtPos1;
            vec3 pCol = pi == 0 ? uPtCol0 : uPtCol1;
            vec3 dP = pPos - vWorldPos;
            float dist = length(dP);
            float att = clamp(1.0 - dist / 1450.0, 0.0, 1.0);
            Lo += albedo * pCol * max(0.0, dot(N, dP / max(1.0, dist))) * (att * att * 0.65);
          }

          Lo += srgbToLin(uEmissive);

          // FogExp2
          float camDist = length(uCamPos - vWorldPos);
          float fogF = 1.0 - exp(-pow(camDist * uFog.w, 2.0));
          Lo = mix(Lo, srgbToLin(uFog.rgb), clamp(fogF, 0.0, 0.85));

          if (uOutputSRGB > 0.5) Lo = pow(max(Lo, vec3(0.0)), vec3(1.0 / 2.2));
          fragColor = vec4(Lo, uMatProps.z);
        }`,
        "pbr_main"
      );
    }

    _ensureGeoBuffers(geo) {
      if (geo._gl) return geo._gl;
      const gl = this.gl;
      const vao = gl.createVertexArray();
      gl.bindVertexArray(vao);
      const mkBuf = (loc, attr, size) => {
        if (!attr) return null;
        const b = gl.createBuffer();
        gl.bindBuffer(gl.ARRAY_BUFFER, b);
        gl.bufferData(gl.ARRAY_BUFFER, attr.array, gl.STATIC_DRAW);
        gl.enableVertexAttribArray(loc);
        gl.vertexAttribPointer(loc, size, gl.FLOAT, false, 0, 0);
        return b;
      };
      mkBuf(0, geo.attributes.position, 3);
      if (geo.attributes.normal) mkBuf(1, geo.attributes.normal, 3);
      else { gl.disableVertexAttribArray(1); gl.vertexAttrib3f(1, 0, 1, 0); }
      if (geo.attributes.uv) mkBuf(2, geo.attributes.uv, 2);
      else { gl.disableVertexAttribArray(2); gl.vertexAttrib2f(2, 0, 0); }

      let ibo = null, count = geo.attributes.position ? geo.attributes.position.count : 0, indexType = gl.UNSIGNED_SHORT;
      if (geo.index) {
        ibo = gl.createBuffer();
        gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ibo);
        gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, geo.index.array, gl.STATIC_DRAW);
        count = geo.index.count;
        indexType = geo.index.array instanceof Uint32Array ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT;
      }
      gl.bindVertexArray(null);
      geo._gl = { vao, ibo, count, indexType };
      return geo._gl;
    }

    _ensureTex(tex, fallback) {
      if (!tex) return fallback;
      const gl = this.gl;
      if (tex._glTex && !tex.needsUpdate) return tex._glTex;
      if (!tex.image || (!tex.image.width && !(tex.image instanceof HTMLCanvasElement) && !(tex.image instanceof HTMLImageElement))) return fallback;
      if (tex.image instanceof HTMLImageElement && !tex.image.complete) return fallback;
      if (!tex._glTex) tex._glTex = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, tex._glTex);
      if (tex.image instanceof HTMLCanvasElement || tex.image instanceof HTMLImageElement) {
        gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, tex.image);
        gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
        gl.generateMipmap(gl.TEXTURE_2D);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.REPEAT);
      }
      tex.needsUpdate = false;
      return tex._glTex;
    }

    _ensureRT(rt) {
      const gl = this.gl;
      if (rt._fbo && !rt._dirty) return;
      if (rt._fbo) gl.deleteFramebuffer(rt._fbo);
      rt._fbo = gl.createFramebuffer();
      gl.bindFramebuffer(gl.FRAMEBUFFER, rt._fbo);

      if (!rt.texture._glTex) rt.texture._glTex = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, rt.texture._glTex);
      const isHalf = rt.options.type === 2;
      if (isHalf) {
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, rt.width, rt.height, 0, gl.RGBA, gl.HALF_FLOAT, null);
      } else {
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, rt.width, rt.height, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
      }
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, rt.texture._glTex, 0);
      rt.texture.needsUpdate = false;

      if (rt.depthTexture) {
        if (!rt.depthTexture._glTex) rt.depthTexture._glTex = gl.createTexture();
        gl.bindTexture(gl.TEXTURE_2D, rt.depthTexture._glTex);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT24, rt.width, rt.height, 0, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, null);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
        gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, rt.depthTexture._glTex, 0);
        rt.depthTexture.needsUpdate = false;
      } else if (rt.options.depthBuffer) {
        const rb = gl.createRenderbuffer();
        gl.bindRenderbuffer(gl.RENDERBUFFER, rb);
        gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT16, rt.width, rt.height);
        gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, rb);
      }
      rt._dirty = false;
    }

    setRenderTarget(rt) {
      const gl = this.gl;
      this._currentRT = rt;
      if (rt) {
        this._ensureRT(rt);
        gl.bindFramebuffer(gl.FRAMEBUFFER, rt._fbo);
        gl.viewport(0, 0, rt.width, rt.height);
      } else {
        gl.bindFramebuffer(gl.FRAMEBUFFER, null);
        gl.viewport(0, 0, this.domElement.width, this.domElement.height);
      }
    }

    clear() {
      const gl = this.gl;
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    }

    readRenderTargetPixels(rt, x, y, w, h, buf) {
      const gl = this.gl;
      this._ensureRT(rt);
      gl.bindFramebuffer(gl.FRAMEBUFFER, rt._fbo);
      gl.readPixels(x, y, w, h, gl.RGBA, gl.UNSIGNED_BYTE, buf);
      gl.bindFramebuffer(gl.FRAMEBUFFER, this._currentRT ? this._currentRT._fbo : null);
    }

    _ensureCustomShaderProg(mat) {
      if (mat._glProg) return mat._glProg;
      // Translate Three.js GLSL 1.00 ShaderMaterial into WebGL2 #version 300 es cleanly (just like Three.js WebGLProgram!)
      const vs = `#version 300 es
      precision highp float;
      precision highp int;
      layout(location=0) in vec3 position;
      layout(location=2) in vec2 uv;
      #define varying out
      #define attribute in
      ` + mat.vertexShader;

      const fs = `#version 300 es
      precision highp float;
      precision highp int;
      out vec4 pc_fragColor;
      #define varying in
      #define gl_FragColor pc_fragColor
      #define texture2D texture
      ` + mat.fragmentShader;

      mat._glProg = this._compile(vs, fs, "ShaderMaterial");
      return mat._glProg;
    }

    _bindInstancedAttribs(obj, gInfo) {
      const gl = this.gl;
      gl.bindVertexArray(gInfo.vao);
      if (obj.isInstancedMesh) {
        if (!obj._instMatBuf) obj._instMatBuf = gl.createBuffer();
        gl.bindBuffer(gl.ARRAY_BUFFER, obj._instMatBuf);
        gl.bufferData(gl.ARRAY_BUFFER, obj.instanceMatrix.array, gl.DYNAMIC_DRAW);
        for (let c = 0; c < 4; c++) {
          const loc = 3 + c;
          gl.enableVertexAttribArray(loc);
          gl.vertexAttribPointer(loc, 4, gl.FLOAT, false, 64, c * 16);
          gl.vertexAttribDivisor(loc, 1);
        }
        if (obj.instanceColor) {
          if (!obj._instColBuf) obj._instColBuf = gl.createBuffer();
          gl.bindBuffer(gl.ARRAY_BUFFER, obj._instColBuf);
          gl.bufferData(gl.ARRAY_BUFFER, obj.instanceColor.array, gl.DYNAMIC_DRAW);
          gl.enableVertexAttribArray(7);
          gl.vertexAttribPointer(7, 3, gl.FLOAT, false, 0, 0);
          gl.vertexAttribDivisor(7, 1);
        } else {
          gl.disableVertexAttribArray(7);
          gl.vertexAttrib3f(7, 1, 1, 1);
        }
      } else {
        for (let c = 0; c < 4; c++) { gl.disableVertexAttribArray(3 + c); gl.vertexAttribDivisor(3 + c, 0); }
        gl.disableVertexAttribArray(7); gl.vertexAttribDivisor(7, 0);
        gl.vertexAttrib3f(7, 1, 1, 1);
      }
    }

    render(scene, camera) {
      const gl = this.gl;
      scene.updateMatrixWorld();
      camera.updateProjectionMatrix();

      // Fast path: Fullscreen Post-Processing ShaderMaterial Scene!
      if (scene.children.length === 1 && scene.children[0].isMesh && scene.children[0].material?.isShaderMaterial) {
        const quad = scene.children[0], mat = quad.material;
        const prog = this._ensureCustomShaderProg(mat);
        gl.useProgram(prog);
        gl.disable(gl.DEPTH_TEST);
        gl.depthMask(false);
        gl.disable(gl.BLEND);

        let texUnit = 0;
        for (const [uName, uObj] of Object.entries(mat.uniforms)) {
          const loc = gl.getUniformLocation(prog, uName);
          if (loc === null) continue;
          const v = uObj.value;
          if (v && v._glTex !== undefined) {
            gl.activeTexture(gl.TEXTURE0 + texUnit);
            gl.bindTexture(gl.TEXTURE_2D, v._glTex || this._whiteTex);
            gl.uniform1i(loc, texUnit++);
          } else if (typeof v === "number") {
            const info = gl.getActiveUniform(prog, [...Array(gl.getProgramParameter(prog, gl.ACTIVE_UNIFORMS)).keys()].find(i => gl.getActiveUniform(prog, i).name === uName) ?? 0);
            if (info && info.type === gl.INT) gl.uniform1i(loc, v);
            else gl.uniform1f(loc, v);
          } else if (v && v.isVector2) gl.uniform2f(loc, v.x, v.y);
          else if (v && v.isVector3) gl.uniform3f(loc, v.x, v.y, v.z);
          else if (v && v.isVector4) gl.uniform4f(loc, v.x, v.y, v.z, v.w);
        }

        const gInfo = this._ensureGeoBuffers(quad.geometry);
        gl.bindVertexArray(gInfo.vao);
        gl.drawElements(gl.TRIANGLES, gInfo.count, gInfo.indexType, 0);
        this._checkErr("PostShaderDraw");
        for (let u = 0; u < texUnit; u++) { gl.activeTexture(gl.TEXTURE0 + u); gl.bindTexture(gl.TEXTURE_2D, null); }
        gl.bindVertexArray(null);
        gl.depthMask(true);
        return;
      }

      // Collect lights & renderables
      let sun = null, fill = null, hemi = null, pts = [];
      const opaque = [], transp = [];
      scene.traverse(o => {
        if (!o.visible) return;
        if (o.isDirectionalLight) { if (o.castShadow || !sun) sun = o; else fill = o; }
        else if (o.isHemisphereLight) hemi = o;
        else if (o.isPointLight) pts.push(o);
        else if ((o.isMesh || o.isLine) && o.geometry) {
          const m = Array.isArray(o.material) ? o.material[0] : o.material;
          if (m?.transparent) transp.push({ o, m }); else opaque.push({ o, m });
        }
      });

      // 1. Render Real 1024x1024 Shadow Map Pass
      const lightVP = new Matrix4();
      if (sun) {
        sun.shadow.camera.position.copy(sun.position);
        sun.shadow.camera.lookAt(0, 0, 0);
        sun.shadow.camera.updateProjectionMatrix();
        lightVP.multiplyMatrices(sun.shadow.camera.projectionMatrix, sun.shadow.camera.matrixWorldInverse);

        gl.bindFramebuffer(gl.FRAMEBUFFER, this._shadFBO);
        gl.viewport(0, 0, this._shadSize, this._shadSize);
        gl.enable(gl.DEPTH_TEST);
        gl.depthMask(true);
        gl.clear(gl.DEPTH_BUFFER_BIT);
        gl.useProgram(this._shadowProg);
        const uM = gl.getUniformLocation(this._shadowProg, "uModel");
        const uLVP = gl.getUniformLocation(this._shadowProg, "uLightVP");
        const uInst = gl.getUniformLocation(this._shadowProg, "uInstanced");
        gl.uniformMatrix4fv(uLVP, false, lightVP.elements);
        for (const { o } of opaque) {
          if (!o.castShadow || o.isLine) continue;
          const gInfo = this._ensureGeoBuffers(o.geometry);
          if (!gInfo.ibo) continue;
          this._bindInstancedAttribs(o, gInfo);
          gl.uniformMatrix4fv(uM, false, o.matrixWorld.elements);
          gl.uniform1f(uInst, o.isInstancedMesh ? 1.0 : 0.0);
          if (o.isInstancedMesh) gl.drawElementsInstanced(gl.TRIANGLES, gInfo.count, gInfo.indexType, 0, o.count);
          else gl.drawElements(gl.TRIANGLES, gInfo.count, gInfo.indexType, 0);
        }
      }

      // 2. Bind Target Framebuffer & Clear Background
      this.setRenderTarget(this._currentRT);
      const bg = scene.background || new Color(0xd7dee6);
      gl.clearColor(bg.r, bg.g, bg.b, 1.0);
      gl.enable(gl.DEPTH_TEST);
      gl.depthMask(true);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);

      gl.useProgram(this._pbrProg);
      const prog = this._pbrProg;
      const loc = n => gl.getUniformLocation(prog, n);
      gl.uniformMatrix4fv(loc("uView"), false, camera.matrixWorldInverse.elements);
      gl.uniformMatrix4fv(loc("uProj"), false, camera.projectionMatrix.elements);
      gl.uniformMatrix4fv(loc("uLightVP"), false, lightVP.elements);
      gl.uniform3f(loc("uCamPos"), camera.position.x, camera.position.y, camera.position.z);

      const sunDir = sun ? new Vector3().copy(sun.position).normalize() : new Vector3(-0.5, 0.8, 0.4).normalize();
      gl.uniform3f(loc("uSunDir"), sunDir.x, sunDir.y, sunDir.z);
      const sInt = sun ? sun.intensity * 1.15 : 1.5;
      gl.uniform3f(loc("uSunColor"), (sun?.color.r||1)*sInt, (sun?.color.g||0.9)*sInt, (sun?.color.b||0.75)*sInt);

      const fDir = fill ? new Vector3().copy(fill.position).normalize() : new Vector3(0.6, 0.6, -0.5).normalize();
      const fInt = fill ? fill.intensity : 0.35;
      gl.uniform3f(loc("uFillDir"), fDir.x, fDir.y, fDir.z);
      gl.uniform3f(loc("uFillColor"), (fill?.color.r||0.7)*fInt, (fill?.color.g||0.85)*fInt, (fill?.color.b||1.0)*fInt);

      const hInt = hemi ? hemi.intensity : 0.6;
      const linC = v => Math.pow(Math.max(0, v), 2.2);
      gl.uniform3f(loc("uHemiSky"), linC(hemi?.color.r??0.95)*hInt, linC(hemi?.color.g??0.97)*hInt, linC(hemi?.color.b??1.0)*hInt);
      gl.uniform3f(loc("uHemiGround"), linC(hemi?.groundColor.r??0.78)*hInt, linC(hemi?.groundColor.g??0.68)*hInt, linC(hemi?.groundColor.b??0.56)*hInt);

      const p0 = pts[0], p1 = pts[1];
      gl.uniform3f(loc("uPtPos0"), p0 ? p0.position.x : 0, p0 ? p0.position.y : 250, p0 ? p0.position.z : 0);
      gl.uniform3f(loc("uPtCol0"), p0 ? p0.color.r*p0.intensity : 0, p0 ? p0.color.g*p0.intensity : 0, p0 ? p0.color.b*p0.intensity : 0);
      gl.uniform3f(loc("uPtPos1"), p1 ? p1.position.x : 0, p1 ? p1.position.y : 250, p1 ? p1.position.z : 0);
      gl.uniform3f(loc("uPtCol1"), p1 ? p1.color.r*p1.intensity : 0, p1 ? p1.color.g*p1.intensity : 0, p1 ? p1.color.b*p1.intensity : 0);

      const fog = scene.fog;
      gl.uniform4f(loc("uFog"), fog ? fog.color.r : bg.r, fog ? fog.color.g : bg.g, fog ? fog.color.b : bg.b, fog ? fog.density : 0.0);
      gl.uniform1f(loc("uOutputSRGB"), this.outputEncoding === 3001 ? 1.0 : 0.0);

      gl.activeTexture(gl.TEXTURE3);
      gl.bindTexture(gl.TEXTURE_2D, this._shadDepthTex);
      gl.uniform1i(loc("uShadowMap"), 3);

      let calls = 0, tris = 0;
      const drawList = (list, blend) => {
        if (blend) { gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); }
        else gl.disable(gl.BLEND);

        for (const { o, m } of list) {
          if (!m) continue;
          // Invoke onBeforeCompile once to verify user shader mutation doesn't throw!
          if (typeof m.onBeforeCompile === "function" && !m._obcTested) {
            m._obcTested = true;
            m.onBeforeCompile({
              uniforms: {},
              vertexShader: "#include <common>\nvoid main(){\n#include <project_vertex>\n}",
              fragmentShader: "#include <common>\nvoid main(){\n#include <lights_fragment_end>\n}"
            });
          }
          gl.depthMask(m.depthWrite !== false);
          const gInfo = this._ensureGeoBuffers(o.geometry);
          this._bindInstancedAttribs(o, gInfo);

          gl.uniformMatrix4fv(loc("uModel"), false, o.matrixWorld.elements);
          gl.uniform1f(loc("uInstanced"), o.isInstancedMesh ? 1.0 : 0.0);
          gl.uniform3f(loc("uBaseColor"), m.color.r, m.color.g, m.color.b);
          gl.uniform3f(loc("uEmissive"), m.emissive.r * m.emissiveIntensity, m.emissive.g * m.emissiveIntensity, m.emissive.b * m.emissiveIntensity);
          gl.uniform4f(loc("uMatProps"), m.roughness ?? 0.5, m.metalness ?? 0.0, m.opacity ?? 1.0, (m.isMeshBasicMaterial || m.isLineBasicMaterial) ? 1.0 : 0.0);

          const rep = m.map?.repeat || new Vector2(1, 1);
          gl.uniform2f(loc("uRepeat"), rep.x, rep.y);
          const nrep = m.normalMap?.repeat || rep;
          gl.uniform2f(loc("uNormRepeat"), nrep.x, nrep.y);
          const ns = m.normalScale || new Vector2(1, 1);
          gl.uniform2f(loc("uNormScale"), m.normalMap ? ns.x : 0.0, m.normalMap ? ns.y : 0.0);

          gl.activeTexture(gl.TEXTURE0);
          gl.bindTexture(gl.TEXTURE_2D, this._ensureTex(m.map, this._whiteTex));
          gl.uniform1i(loc("uMap"), 0);

          gl.activeTexture(gl.TEXTURE1);
          gl.bindTexture(gl.TEXTURE_2D, this._ensureTex(m.normalMap, this._flatNormTex));
          gl.uniform1i(loc("uNormalMap"), 1);

          gl.activeTexture(gl.TEXTURE2);
          gl.bindTexture(gl.TEXTURE_2D, this._ensureTex(m.roughnessMap, this._whiteTex));
          gl.uniform1i(loc("uRoughMap"), 2);

          if (o.isLine) {
            const mode = o.isLineSegments ? gl.LINES : gl.LINE_STRIP;
            gl.drawArrays(mode, 0, gInfo.count);
          } else if (gInfo.ibo) {
            if (o.isInstancedMesh) {
              gl.drawElementsInstanced(gl.TRIANGLES, gInfo.count, gInfo.indexType, 0, o.count);
              tris += (gInfo.count / 3) * o.count;
            } else {
              gl.drawElements(gl.TRIANGLES, gInfo.count, gInfo.indexType, 0);
              tris += gInfo.count / 3;
            }
          }
          calls++;
        }
      };

      drawList(opaque, false);
      drawList(transp, true);
      gl.disable(gl.BLEND);
      gl.depthMask(true);
      gl.bindVertexArray(null);
      this._checkErr("SceneRender");
      this.info.render.calls = calls;
      this.info.render.triangles = Math.round(tris);
    }
  }

  global.THREE = {
    Vector2, Vector3, Vector4, Color, Matrix4,
    BufferAttribute, BufferGeometry, BoxGeometry, PlaneGeometry, CylinderGeometry, RingGeometry,
    DodecahedronGeometry, Shape, ShapeGeometry, ExtrudeGeometry, CatmullRomCurve3,
    Object3D, Group, Scene, FogExp2,
    PerspectiveCamera, OrthographicCamera,
    Material, MeshStandardMaterial, MeshPhysicalMaterial, MeshBasicMaterial,
    LineBasicMaterial, LineDashedMaterial, ShaderMaterial,
    Texture, CanvasTexture, CubeTexture, DepthTexture, TextureLoader,
    WebGLRenderTarget, PMREMGenerator, WebGLRenderer,
    Mesh, Line, LineSegments, InstancedMesh,
    DirectionalLight, HemisphereLight, PointLight,
    Plane, Raycaster,
    RepeatWrapping: 1000, ClampToEdgeWrapping: 1001,
    LinearFilter: 1006, NearestFilter: 1003,
    RGBAFormat: 1023, DepthFormat: 1026,
    UnsignedByteType: 1009, HalfFloatType: 2, UnsignedIntType: 1014, UnsignedShortType: 1012,
    sRGBEncoding: 3001, LinearEncoding: 3000, DoubleSide: 2,
    PCFSoftShadowMap: 2, NoToneMapping: 0, ACESFilmicToneMapping: 4
  };
})(window);
