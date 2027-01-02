// Toon engine for the cab short: cel-lit three.js scene, screen-space ink lines, bloom and a night grade. Deterministic: a frame depends only on t.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
export { THREE };
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
export const mix = (a, b, k) => a + (b - a) * k;
export const back = x => { x = clamp(x); const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };   // ease out with overshoot
export const outc = x => 1 - Math.pow(1 - clamp(x), 3);
const hsh = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
export const rnd = hsh;
export const noise = (x, s = 0) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return (hsh(i + s * 57.3) * (1 - u) + hsh(i + 1 + s * 57.3) * u) * 2 - 1; };
export const pulse = (t, a, b, e = .12) => ss(a, a + e, t) * (1 - ss(b - e, b, t));

// ------------------------------------------------------------------ materials
function ramp() {          // dark side, soft step, lit side that still climbs a little
  const n = 128, d = new Uint8Array(n * 4);
  for (let i = 0; i < n; i++) { const x = i / (n - 1) * 2 - 1; let v = .80 * ss(-.02, .20, x) + .20 * ss(.25, .95, x); d.set([v * 255, v * 255, v * 255, 255], i * 4); }
  const t = new THREE.DataTexture(d, n, 1); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
}
const RAMP = ramp();
export const G = { rim: { value: new THREE.Color(.10, .14, .30) }, rimK: { value: 1 } };
/** cel material. o: rim, emissive, e, glsl (edits diffuseColor.rgb, has vP = local position, vN = local normal), uni (uniforms), double, map */
export function toon(c, o = {}) {
  const m = new THREE.MeshToonMaterial({ color: new THREE.Color(c), gradientMap: RAMP, side: o.double ? THREE.DoubleSide : THREE.FrontSide, map: o.map || null });
  if (o.emissive) { m.emissive = new THREE.Color(o.emissive); m.emissiveIntensity = o.e ?? 1; }
  const uni = o.uni || {}, rim = o.rim ?? 1, body = o.glsl || '', head = o.head || '';
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, uni, { gRim: G.rim, gRimK: G.rimK });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP; varying vec3 vNl;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = position; vNl = normal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vP; varying vec3 vNl; uniform vec3 gRim; uniform float gRimK;\n' + Object.entries(uni).map(([k, u]) => `uniform ${gtype(u.value)} ${k};`).join('\n') + '\n' + head)
      .replace('#include <color_fragment>', '#include <color_fragment>\nfloat selfLit = 0.0;\n{' + body + '}')
      .replace('#include <opaque_fragment>', `float fr_ = pow(1.0 - clamp(dot(normal, normalize(vViewPosition)), 0.0, 1.0), 3.0); outgoingLight += gRim * gRimK * ${rim.toFixed(3)} * smoothstep(.25, .6, fr_) * (diffuseColor.rgb * .6 + .25);
        outgoingLight = mix(outgoingLight, diffuseColor.rgb, selfLit);\n#include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => body + head + rim + Object.keys(uni).join();
  return m;
}
const gtype = v => typeof v === 'number' ? 'float' : v.isVector2 ? 'vec2' : v.isVector3 || v.isColor ? 'vec3' : v.isVector4 ? 'vec4' : v.isTexture ? 'sampler2D' : 'float';
export const glow = (c, k = 1, o = {}) => { const m = new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), fog: false, ...o }); return m; };

// ------------------------------------------------------------------ meshes
let ID = 1;
const idMat = id => new THREE.ShaderMaterial({ uniforms: { uId: { value: id }, uC: { value: 1 } }, side: THREE.DoubleSide, vertexShader: 'varying vec3 n; varying float z; void main(){ vec4 p = modelViewMatrix * vec4(position, 1.); z = -p.z; n = normalMatrix * normal; gl_Position = projectionMatrix * p; }',
  fragmentShader: 'uniform float uId; uniform float uC; varying vec3 n; varying float z; void main(){ vec3 m = normalize(n); gl_FragColor = vec4(uId, m.xy * uC, z); }' });
/** o.ink: false = no line at all, o.crease: false = only the silhouette; o.id shares an id with other parts (no line between them) */
export function mesh(geo, mat, par, o = {}) {
  const m = new THREE.Mesh(geo, mat); if (o.p) m.position.set(...o.p); if (o.r) m.rotation.set(...o.r); if (o.s) Array.isArray(o.s) ? m.scale.set(...o.s) : m.scale.setScalar(o.s);
  m.castShadow = o.cast ?? true; m.receiveShadow = o.recv ?? true; m.userData.ink = o.ink ?? true;
  if (m.userData.ink) { m.userData.idm = idMat(o.id ?? ID++); m.userData.idm.uniforms.uC.value = o.crease === false ? 0 : 1; }
  if (par) par.add(m); return m;
}
export const newId = () => ID++;
export const grp = (par, p, r) => { const g = new THREE.Group(); if (p) g.position.set(...p); if (r) g.rotation.set(...r); if (par) par.add(g); return g; };
export const rbox = (w, h, d, r = .02, s = 3) => new RoundedBoxGeometry(w, h, d, s, Math.min(r, w / 2.01, h / 2.01, d / 2.01));
export const sph = (r, a = 40, b = 28) => new THREE.SphereGeometry(r, a, b);
export const cyl = (r0, r1, h, n = 32) => new THREE.CylinderGeometry(r1, r0, h, n);

/** tube along points with radii; radii entries are r or [rx, ry]. Call .set(points, radii) every frame. up fixes the twist. */
export class Sweep {
  constructor(n, m = 20, cap = 4) { this.n = n; this.m = m; this.cap = cap; const N = n + 2 * cap; this.N = N; const g = this.geo = new THREE.BufferGeometry(); this.P = new Float32Array(N * (m + 1) * 3); this.Nn = new Float32Array(N * (m + 1) * 3); const uv = new Float32Array(N * (m + 1) * 2), ix = [];
    for (let i = 0; i < N; i++) for (let j = 0; j <= m; j++) { uv[(i * (m + 1) + j) * 2] = j / m; uv[(i * (m + 1) + j) * 2 + 1] = i / (N - 1); if (i < N - 1 && j < m) { const a = i * (m + 1) + j, b = a + m + 1; ix.push(a, a + 1, b, a + 1, b + 1, b); } }
    g.setAttribute('position', new THREE.BufferAttribute(this.P, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('normal', new THREE.BufferAttribute(this.Nn, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(ix); }
  set(pts, rad, up = V(0, 0, 1)) {
    const { n, m, cap, N } = this, cv = pts.length > 2 ? new THREE.CatmullRomCurve3(pts, false, 'centripetal') : new THREE.LineCurve3(pts[0], pts[1]); const C = [], T = [], R = [];
    const ra = u => { const x = u * (rad.length - 1), i = Math.min(rad.length - 2, Math.floor(x)), f = x - i, s = f * f * (3 - 2 * f), a = [].concat(rad[i]), b = [].concat(rad[i + 1]); return [mix(a[0], b[0], s), mix(a[1] ?? a[0], b[1] ?? b[0], s)]; };
    for (let i = 0; i < n; i++) { const u = i / (n - 1); C.push(cv.getPoint(u)); T.push(cv.getTangent(u)); R.push(ra(u)); }
    const rows = []; const r0 = Math.min(...R[0]), r1 = Math.min(...R[n - 1]);
    for (let k = 0; k < cap; k++) { const a = k / cap * Math.PI / 2; rows.push([C[0].clone().addScaledVector(T[0], -r0 * .8 * Math.cos(a)), T[0], R[0].map(x => x * Math.max(.001, Math.sin(a)))]); }
    for (let i = 0; i < n; i++) rows.push([C[i], T[i], R[i]]);
    for (let k = 1; k <= cap; k++) { const a = k / cap * Math.PI / 2; rows.push([C[n - 1].clone().addScaledVector(T[n - 1], r1 * .8 * Math.sin(a)), T[n - 1], R[n - 1].map(x => x * Math.max(.001, Math.cos(a)))]); }
    let prev = up.clone(); const P = this.P; let q = 0; const X = V(), Y = V();
    for (const [c, t, r] of rows) { X.copy(prev).addScaledVector(t, -prev.dot(t)); if (X.lengthSq() < 1e-6) X.set(1, 0, 0).addScaledVector(t, -t.x); X.normalize(); prev.copy(X); Y.crossVectors(t, X); for (let j = 0; j <= m; j++) { const a = j / m * Math.PI * 2, ca = Math.cos(a) * r[1], sa = Math.sin(a) * r[0]; P[q++] = c.x + X.x * ca + Y.x * sa; P[q++] = c.y + X.y * ca + Y.y * sa; P[q++] = c.z + X.z * ca + Y.z * sa; } }
    this.norm(); return this; }
  norm() { const { P, Nn, m, N } = this, w = m + 1, at = (i, j) => (i * w + ((j + m) % m)) * 3;
    for (let i = 0; i < N; i++) for (let j = 0; j <= m; j++) { const a = at(Math.max(0, i - 1), j), b = at(Math.min(N - 1, i + 1), j), c = at(i, j - 1), d = at(i, j + 1); const ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[d] - P[c], vy = P[d + 1] - P[c + 1], vz = P[d + 2] - P[c + 2]; let x = vy * uz - vz * uy, y = vz * ux - vx * uz, z = vx * uy - vy * ux; const l = Math.hypot(x, y, z) || 1, q = (i * w + j) * 3; Nn[q] = x / l; Nn[q + 1] = y / l; Nn[q + 2] = z / l; }
    this.geo.attributes.position.needsUpdate = true; this.geo.attributes.normal.needsUpdate = true; this.geo.computeBoundingSphere(); }
}
export function tube(pts, rad, mat, par, o = {}) { const s = new Sweep(o.n || 24, o.m || 18); s.set(pts.map(p => p.isVector3 ? p : V(...p)), rad, o.up); const me = mesh(s.geo, mat, par, o); me.frustumCulled = false; me.sweep = s; return me; }
/** flat plate from a 2D outline [x, y], with holes, extruded by d */
export function plate(pts, d, mat, par, o = {}) { const sh = new THREE.Shape(pts.map(p => new THREE.Vector2(...p))); for (const h of o.holes || []) sh.holes.push(new THREE.Path(h.map(p => new THREE.Vector2(...p)))); const b = o.bevel ?? .01; return mesh(new THREE.ExtrudeGeometry(sh, { depth: d, bevelEnabled: b > 0, bevelSize: b, bevelThickness: b, bevelSegments: 3, curveSegments: 12 }), mat, par, o); }
/** rounds the corners of an outline */
export function rounded(pts, r, n = 6) { const out = [], N = pts.length; for (let i = 0; i < N; i++) { const p = pts[i], a = pts[(i + N - 1) % N], b = pts[(i + 1) % N], R = p[2] ?? r; const la = Math.hypot(a[0] - p[0], a[1] - p[1]), lb = Math.hypot(b[0] - p[0], b[1] - p[1]), k = Math.min(R, la / 2.05, lb / 2.05); const A = [p[0] + (a[0] - p[0]) / la * k, p[1] + (a[1] - p[1]) / la * k], B = [p[0] + (b[0] - p[0]) / lb * k, p[1] + (b[1] - p[1]) / lb * k]; for (let j = 0; j <= n; j++) { const u = j / n, v = 1 - u; out.push([v * v * A[0] + 2 * u * v * p[0] + u * u * B[0], v * v * A[1] + 2 * u * v * p[1] + u * u * B[1]]); } } return out; }

let haloT; function haloTex() { if (haloT) return haloT; const n = 128, d = new Uint8Array(n * n * 4); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const r = Math.hypot(x - 63.5, y - 63.5) / 63.5, a = clamp(1 - r), v = a * a * (.35 + .65 * a * a) * 255, q = (y * n + x) * 4; d[q] = d[q + 1] = d[q + 2] = v; d[q + 3] = 255; } haloT = new THREE.DataTexture(d, n, n); haloT.minFilter = haloT.magFilter = THREE.LinearFilter; haloT.needsUpdate = true; return haloT; }
export function halo(c, size, par, p = [0, 0, 0], k = 1) { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloTex(), fog: false, color: new THREE.Color(c).multiplyScalar(k), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); m.scale.set(size, size, 1); m.position.set(...p); m.userData.ink = false; m.userData.base = new THREE.Color(c).multiplyScalar(k); if (par) par.add(m); return m; }
/** texture drawn with a 2D canvas: draw(ctx, w, h, t) */
export function canvasTex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.redraw = (...a) => { x.save(); x.clearRect(0, 0, w, h); draw(x, w, h, ...a); x.restore(); t.needsUpdate = true; }; return t; }

// ------------------------------------------------------------------ renderer with ink pass
const QV = 'varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy, 0., 1.); }';
export class Engine {
  constructor(canvas, W, H, share) {
    this.W = W; this.H = H; const r = this.r = share || new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); if (!share) { r.setPixelRatio(1); r.setSize(W, H, false); } this.out = share ? new THREE.WebGLRenderTarget(W, H) : null; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.toneMapping = THREE.NoToneMapping; r.autoClear = true;
    const hf = THREE.HalfFloatType; this.col = new THREE.WebGLRenderTarget(W, H, { type: hf, samples: 4 }); const I = this.I = 2; this.idt = new THREE.WebGLRenderTarget(W * I, H * I, { type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); const bw = W >> 2, bh = H >> 2; this.b0 = new THREE.WebGLRenderTarget(bw, bh, { type: hf }); this.b1 = new THREE.WebGLRenderTarget(bw, bh, { type: hf });
    this.qs = new THREE.Scene(); this.qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.qs.add(this.q);
    const sm = (f, u) => new THREE.ShaderMaterial({ vertexShader: QV, fragmentShader: f, uniforms: u, depthTest: false, depthWrite: false });
    this.mB = sm('uniform sampler2D a; uniform vec2 px; varying vec2 u; void main(){ vec3 s = vec3(0.); for (int i = 0; i < 4; i++) { vec2 o = vec2(float(i & 1) * 2. - 1., float(i >> 1) * 2. - 1.); s += texture2D(a, u + o * px).rgb; } s *= .25; float l = max(s.r, max(s.g, s.b)); gl_FragColor = vec4(s * smoothstep(.80, 1.5, l), 1.); }', { a: { value: this.col.texture }, px: { value: new THREE.Vector2(1 / W, 1 / H) } });
    this.mG = sm('uniform sampler2D a; uniform vec2 d; varying vec2 u; void main(){ vec3 s = vec3(0.); float w = 0.; for (int i = -12; i <= 12; i++) { float x = float(i); float k = exp(-x * x / 60.); s += texture2D(a, u + d * x).rgb * k; w += k; } gl_FragColor = vec4(s / w, 1.); }', { a: { value: null }, d: { value: new THREE.Vector2() } });
    this.mF = sm(`uniform sampler2D a, b, idt; uniform vec2 px; uniform float ink, lw, vig, bl, grain, t, sat, fade; uniform vec3 inkC, lift, gain, flash; varying vec2 u;
      float edge(vec2 p, vec2 o) { vec4 A = texture2D(idt, p + o), B = texture2D(idt, p - o); if (A.x < .5 && B.x < .5) return 0.; float z = min(A.w, B.w); if (A.x < .5) z = B.w; if (B.x < .5) z = A.w; float e = step(.5, abs(A.x - B.x)); vec2 d = A.yz - B.yz; e = max(e, smoothstep(.45, .8, length(d))); e = max(e, step(.10, abs(A.w - B.w) / (z + .2)) * step(.5, A.x) * step(.5, B.x)); return e * (1. - smoothstep(14., 60., z)); }
      float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233)) + t) * 43758.5453); }
      void main(){ vec3 c = texture2D(a, u).rgb; float e = 0.; vec2 q = px * .25, r = px * lw; 
        for (int i = 0; i < 4; i++) { vec2 p = u + vec2(float(i & 1) * 2. - 1., float(i >> 1) * 2. - 1.) * q; e += max(max(edge(p, vec2(r.x, 0.)), edge(p, vec2(0., r.y))), max(edge(p, r * .7), edge(p, vec2(r.x, -r.y) * .7))); }
        e *= .25; c = mix(c, inkC, e * ink); c += texture2D(b, u).rgb * bl; c = c * gain + lift * (1. - c);
        float l = dot(c, vec3(.299, .587, .114)); c = mix(vec3(l), c, sat); vec2 v = (u - .5) * vec2(1., 1.25); c *= 1. - vig * smoothstep(.30, .85, length(v)); c = mix(c, flash, 0.) + flash; c *= fade;
        c = c / (1. + max(vec3(0.), c - .75) * .55); c = mix(c * 12.92, 1.055 * pow(max(c, 1e-5), vec3(1. / 2.4)) - .055, step(.0031308, c)); c += (h(gl_FragCoord.xy) - .5) * grain; gl_FragColor = vec4(c, 1.); }`,
      { a: { value: this.col.texture }, b: { value: this.b0.texture }, idt: { value: this.idt.texture }, px: { value: new THREE.Vector2(1 / W, 1 / H) }, ink: { value: .92 }, lw: { value: 1.15 * W / 1080 }, vig: { value: .42 }, bl: { value: .75 }, grain: { value: .02 }, t: { value: 0 }, sat: { value: 1.12 }, fade: { value: 1 }, inkC: { value: new THREE.Color(.012, .010, .022) }, lift: { value: new THREE.Color(.006, .007, .016) }, gain: { value: new THREE.Color(1, 1, 1) }, flash: { value: new THREE.Color(0, 0, 0) } });
    this.pre = [];      // callbacks that draw render targets first (mirror)
  }
  quad(m, rt) { this.q.material = m; this.r.setRenderTarget(rt); this.r.render(this.qs, this.qc); }
  render(scene, cam, t = 0) {
    const r = this.r; for (const f of this.pre) f(r, scene); r.setRenderTarget(this.col); r.render(scene, cam);
    const sw = [], hid = [], bg = scene.background, fg = scene.fog; scene.background = null; scene.fog = null; scene.traverseVisible(o => { if (o.isMesh && o.userData.idm) { sw.push([o, o.material]); } else if (o.isMesh || o.isSprite || o.isPoints) hid.push(o); });
    for (const [o] of sw) o.material = o.userData.idm; for (const o of hid) o.visible = false; const sh = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false; r.setRenderTarget(this.idt); r.setClearColor(0, 0); r.clear(); r.render(scene, cam); r.shadowMap.autoUpdate = sh; for (const [o, m] of sw) o.material = m; for (const o of hid) o.visible = true; scene.background = bg; scene.fog = fg;
    this.quad(this.mB, this.b0); for (const k of [1, 2.2]) { this.mG.uniforms.a.value = this.b0.texture; this.mG.uniforms.d.value.set(k / this.b0.width, 0); this.quad(this.mG, this.b1); this.mG.uniforms.a.value = this.b1.texture; this.mG.uniforms.d.value.set(0, k / this.b0.height); this.quad(this.mG, this.b0); }
    this.mF.uniforms.t.value = (t * 7.13) % 10; this.quad(this.mF, this.out);
  }
}
