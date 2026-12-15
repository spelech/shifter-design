
const PIVOT_Z = 60.0;
const WASHER_TOP_Z = 4.00;
const R_DET = PIVOT_Z - WASHER_TOP_Z;
const BALL_R = 4.7625;
const HOLE_A = 2.794;
const WASHER_R_OUT = 6.35;
const POCKET_DEG = 2 * Math.atan(WASHER_R_OUT / R_DET) * 180 / Math.PI;
const MAX_THROW_DEG = 13.40;
const PL_F_INIT_LBF = 7.0;
const PL_K_LBF_MM = (50.0 - 7.0) / 2.44;
const MU_STEEL = 0.10;

const SPR_Y = 33.8;
const SPR_SEAT_Z = 15.40;
const SPR_TOP0_Z = 48.40;
const KNOB_ARM_MM = 158.0;
const WIRE_CORRIDOR_X = 16.0;

const EXPLODE_VEC = {
  simlab: [0, 0, -45],
  tnuts: [0, 0, -24],
  pillars: [0, 0, 12],
  base_core_rear: [0, -28, 0],
  base_core_ctr: [0, 0, -8],
  base_core_front: [0, 28, 0],
  base_elec: [0, 56, 0],
  sw_cart_f: [0, 22, 16],
  sw_cart_r: [0, -22, 16],
  detent_insert: [0, 0, 24],
  detent_washers: [0, 0, 38],
  spring_pins: [0, 0, 22],
  stop_bolts: [26, 0, 16],
  fixed_bolts: [-26, 0, 24],
  hinge_bolts: [42, 0, 12],
  dovetail_bolts: [36, 42, 16],
  detent_bolts: [0, 0, 32],
  switch_bolts: [32, 0, 28],
  euro_bolts: [0, 56, 26],
  sw_base: [0, 0, 28],
  sw_roller_f: [0, 10, 36],
  sw_roller_r: [0, -10, 36],
  raceway_wires: [18, 22, 18],
  wagos: [0, 56, 18],
  pico_pigtails: [16, 68, 18],
  pico_screws: [-22, 68, 22],
  usb_cable: [0, 86, 8],
  pico: [0, 68, 14],
  lever_core: [0, 0, 42],
  yoke_plates: [0, 0, 52],
  plunger_body: [0, 0, 62],
  plunger_ball: [0, 0, 70],
  couplings: [0, 0, 76],
  stick: [0, 0, 96],
  wire_harness: [22, 0, 96],
  bearings: [28, 0, 42],
  yoke_bolts: [-28, 0, 52],
  case_sleeve: [0, 0, 96],
  case_rear: [0, -52, 74],
  case_front: [0, 52, 74],
  knob: [0, 0, 160],
  btn_body: [0, 0, 192],
  btn_bezel: [0, 0, 192],
  btn_cap: [0, 0, 204],
};

// caseMode: "solid" | "ghost" | "off"
const state = {
  angle: 0,
  btnMm: 0,
  btnLatched: false,
  playing: true,
  flickActive: false,
  flickOmega: 0,
  viscDamp: 0.12,
  playTime: 0,
  speed: 1.0,
  cassetteMode: "3pocket",
  plungerFlatComp: 1.65,
  retRate: 35.03,
  retPreload: 1.5,
  caseMode: "solid",
  caseOpen: false,
  caseOpenDeg: 0,
  xray: false,
  cassetteOut: false,
  cassetteSlide: 0,
  exploded: false,
  explodeTarget: 0,
  explodeFactor: 0,
  hiddenParts: new Set(),
  soundOn: true,
  lastPocketIdx: 0,
  camYaw: -0.72,
  camPitch: 0.24,
  camDist: 410,
  camTarget: [4, 24, 92],
  camGoal: null,
};

let audioCtx = null;
function playSteelClack(intensity = 1.0) {
  if (!state.soundOn) return;
  try {
    if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    if (audioCtx.state === "suspended") return;
    const t0 = audioCtx.currentTime;
    const gain = audioCtx.createGain();
    gain.gain.setValueAtTime(0.30 * intensity, t0);
    gain.gain.exponentialRampToValueAtTime(0.001, t0 + 0.045);
    gain.connect(audioCtx.destination);
    [2750, 5240, 1380].forEach((freq, idx) => {
      const osc = audioCtx.createOscillator();
      osc.type = idx === 2 ? "triangle" : "sine";
      osc.frequency.setValueAtTime(freq, t0);
      osc.frequency.exponentialRampToValueAtTime(freq * 0.72, t0 + 0.036);
      const g2 = audioCtx.createGain();
      g2.gain.value = idx === 0 ? 0.55 : idx === 1 ? 0.30 : 0.42;
      osc.connect(g2); g2.connect(gain);
      osc.start(t0); osc.stop(t0 + 0.048);
    });
  } catch (_) {}
}
window.addEventListener("pointerdown", () => {
  if (!audioCtx) {
    try { audioCtx = new (window.AudioContext || window.webkitAudioContext)(); } catch (_) {}
  } else if (audioCtx.state === "suspended") {
    audioCtx.resume();
  }
}, { once: false });

function m4Identity() { return new Float32Array([1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]); }
function m4Mul(a, b) {
  const o = new Float32Array(16);
  for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++)
    o[c*4+r] = a[0*4+r]*b[c*4+0] + a[1*4+r]*b[c*4+1] + a[2*4+r]*b[c*4+2] + a[3*4+r]*b[c*4+3];
  return o;
}
function m4Translate(x, y, z) { const m = m4Identity(); m[12] = x; m[13] = y; m[14] = z; return m; }
function m4RotX(deg) {
  const r = deg * Math.PI / 180, c = Math.cos(r), s = Math.sin(r);
  return new Float32Array([1,0,0,0, 0,c,s,0, 0,-s,c,0, 0,0,0,1]);
}
function m4RotY(deg) {
  const r = deg * Math.PI / 180, c = Math.cos(r), s = Math.sin(r);
  return new Float32Array([c,0,-s,0, 0,1,0,0, s,0,c,0, 0,0,0,1]);
}
function m4Perspective(fovy, aspect, near, far) {
  const f = 1 / Math.tan(fovy / 2), nf = 1 / (near - far);
  return new Float32Array([f/aspect,0,0,0, 0,f,0,0, 0,0,(far+near)*nf,-1, 0,0,(2*far*near)*nf,0]);
}
function m4LookAt(eye, target, up) {
  let zx = eye[0]-target[0], zy = eye[1]-target[1], zz = eye[2]-target[2];
  let len = Math.hypot(zx, zy, zz) || 1; zx /= len; zy /= len; zz /= len;
  let xx = up[1]*zz - up[2]*zy, xy = up[2]*zx - up[0]*zz, xz = up[0]*zy - up[1]*zx;
  len = Math.hypot(xx, xy, xz) || 1; xx /= len; xy /= len; xz /= len;
  const yx = zy*xz - zz*xy, yy = zz*xx - zx*xz, yz = zx*xy - zy*xx;
  return new Float32Array([
    xx, yx, zx, 0, xy, yy, zy, 0, xz, yz, zz, 0,
    -(xx*eye[0]+xy*eye[1]+xz*eye[2]), -(yx*eye[0]+yy*eye[1]+yz*eye[2]), -(zx*eye[0]+zy*eye[1]+zz*eye[2]), 1
  ]);
}
function hexToRgb(hex) {
  const v = parseInt(hex.slice(1), 16);
  return [(v >> 16 & 255)/255, (v >> 8 & 255)/255, (v & 255)/255];
}

function getKinematics(angDeg) {
  const sgn = angDeg >= 0 ? 1 : -1;
  const uDeg = Math.abs(angDeg);
  const rad = uDeg * Math.PI / 180;

  const onOuter = uDeg > (POCKET_DEG * 0.5);
  const wCenterDeg = onOuter ? POCKET_DEG : 0.0;
  const daRad = (uDeg - wCenterDeg) * Math.PI / 180;
  const uSigned = R_DET * Math.tan(daRad);
  const uAbs = Math.abs(uSigned);
  const secLocal = R_DET * (1.0 / Math.cos(daRad) - 1.0);

  const holeEnabled = (!onOuter && state.cassetteMode !== "2pocket") ||
                      (onOuter && state.cassetteMode !== "center");

  let zDrop = 0.0, slopeRad = 0.0;
  if (holeEnabled && uAbs < HOLE_A) {
    const q = HOLE_A - uAbs;
    zDrop = BALL_R - Math.sqrt(BALL_R * BALL_R - q * q);
    if (!onOuter) {
      const qSmooth = q * Math.min(1.0, uAbs / 0.10);
      slopeRad = +Math.asin(Math.max(-0.95, Math.min(0.95, qSmooth / BALL_R)));
    } else if (uSigned < 0) {
      const qSmooth = q * Math.min(1.0, uAbs / 0.08);
      slopeRad = -Math.asin(Math.max(-0.95, Math.min(0.95, qSmooth / BALL_R)));
    } else {
      const qSmooth = q * Math.min(1.0, uAbs / 0.06);
      slopeRad = +Math.asin(Math.max(-0.95, Math.min(0.95, qSmooth / BALL_R)));
    }
  }

  const compBall = Math.max(0.0, state.plungerFlatComp - zDrop - secLocal);
  const fnLbf = PL_F_INIT_LBF + PL_K_LBF_MM * compBall;
  const fnN = fnLbf * 4.44822;
  const fric = zDrop > 0.002 ? MU_STEEL : 0.035;
  const phi = slopeRad + (uDeg > 0.04 ? Math.atan(fric) : 0.0);
  const detKnobN = sgn * fnN * Math.tan(phi) * (R_DET / KNOB_ARM_MM);

  const dzFront = -SPR_Y * Math.sin(angDeg * Math.PI / 180);
  const fLen = Math.max(24.0, (SPR_TOP0_Z + dzFront) - SPR_SEAT_Z);
  const rLen = Math.max(24.0, (SPR_TOP0_Z - dzFront) - SPR_SEAT_Z);

  const activeComp = state.retPreload + SPR_Y * Math.sin(rad);
  const oppComp = Math.max(0.0, state.retPreload - SPR_Y * Math.sin(rad));
  const netSprForceN = state.retRate * (activeComp - oppComp);
  const retKnobN = sgn * netSprForceN * (SPR_Y * Math.cos(rad) / KNOB_ARM_MM);

  const alphaShift = Math.asin(HOLE_A / BALL_R);
  const zdShift = BALL_R - Math.sqrt(BALL_R*BALL_R - HOLE_A*HOLE_A);
  const fnShiftLbf = PL_F_INIT_LBF + PL_K_LBF_MM * Math.max(0, state.plungerFlatComp - zdShift);
  const holdKnobLbf = (state.cassetteMode === "center")
    ? 0.01
    : fnShiftLbf * Math.tan(alphaShift + Math.atan(MU_STEEL)) * (R_DET / KNOB_ARM_MM);
  const pRad = POCKET_DEG * Math.PI / 180;
  const retAtShiftLbf = (state.retRate * (state.retPreload + SPR_Y * Math.sin(pRad)) / 4.44822) * (SPR_Y * Math.cos(pRad) / KNOB_ARM_MM);
  const safetyFactor = holdKnobLbf > 0.05 ? (retAtShiftLbf / holdKnobLbf) : 9.9;

  const swDepMm = uDeg <= 10.55 ? 0.0 : Math.min(2.00, ((uDeg - 10.55) / (MAX_THROW_DEG - 10.55)) * 2.00);
  const swRollerForceN = swDepMm <= 0.0 ? 0.0 : (0.55 + 0.85 * Math.min(1.0, swDepMm / 1.40) + 0.35 * swDepMm);
  const swKnobN = sgn * swRollerForceN * (58.60 / KNOB_ARM_MM);

  return {
    zDrop, fnLbf, fLen, rLen, activeComp, retKnobN, detKnobN, swDepMm,
    knobForceN: retKnobN + detKnobN + swKnobN,
    safetyFactor,
    zBallLocal: WASHER_TOP_Z + BALL_R - zDrop - secLocal,
  };
}

function buildBezierWireMesh(p0, p1, p2, p3, p4, radius = 1.05, steps = 20, ringSegs = 6) {
  const centers = [];
  for (let i = 0; i <= steps; i++) {
    const t = i / steps, u = 1 - t;
    const b0 = u*u*u, b1 = 3*u*u*t, b2 = 3*u*t*t, b3 = t*t*t;
    centers.push([
      b0*p0[0] + b1*p1[0] + b2*p2[0] + b3*p3[0],
      b0*p0[1] + b1*p1[1] + b2*p2[1] + b3*p3[1],
      b0*p0[2] + b1*p1[2] + b2*p2[2] + b3*p3[2],
    ]);
  }
  centers.push(p4);
  const total = centers.length - 1;
  const tangs = [];
  for (let i = 0; i <= total; i++) {
    const a = centers[Math.max(0, i - 1)], b = centers[Math.min(total, i + 1)];
    const dx = b[0]-a[0], dy = b[1]-a[1], dz = b[2]-a[2], l = Math.hypot(dx, dy, dz) || 1;
    tangs.push([dx/l, dy/l, dz/l]);
  }
  const rings = [];
  for (let i = 0; i <= total; i++) {
    const t = tangs[i], up = Math.abs(t[0]) < 0.9 ? [1, 0, 0] : [0, 0, 1];
    let bx = up[1]*t[2] - up[2]*t[1], by = up[2]*t[0] - up[0]*t[2], bz = up[0]*t[1] - up[1]*t[0];
    const bl = Math.hypot(bx, by, bz) || 1; bx /= bl; by /= bl; bz /= bl;
    const nx = t[1]*bz - t[2]*by, ny = t[2]*bx - t[0]*bz, nz = t[0]*by - t[1]*bx;
    const c = centers[i], ring = [];
    for (let j = 0; j < ringSegs; j++) {
      const ang = (j / ringSegs) * Math.PI * 2, ca = Math.cos(ang), sa = Math.sin(ang);
      const rx = bx*ca + nx*sa, ry = by*ca + ny*sa, rz = bz*ca + nz*sa;
      ring.push([c[0]+radius*rx, c[1]+radius*ry, c[2]+radius*rz, rx, ry, rz]);
    }
    rings.push(ring);
  }
  const pos = [], nrm = [];
  for (let i = 0; i < total; i++) {
    const r0 = rings[i], r1 = rings[i+1];
    for (let j = 0; j < ringSegs; j++) {
      const jn = (j + 1) % ringSegs, a = r0[j], b = r0[jn], c = r1[jn], d = r1[j];
      pos.push(a[0],a[1],a[2], b[0],b[1],b[2], c[0],c[1],c[2]);
      nrm.push(a[3],a[4],a[5], b[3],b[4],b[5], c[3],c[4],c[5]);
      pos.push(a[0],a[1],a[2], c[0],c[1],c[2], d[0],d[1],d[2]);
      nrm.push(a[3],a[4],a[5], c[3],c[4],c[5], d[3],d[4],d[5]);
    }
  }
  return { pos: new Float32Array(pos), nrm: new Float32Array(nrm), count: pos.length / 3 };
}

function buildSpringMeshZ(len, od = 19.2, wireD = 3.1, turns = 6.5, segsPerTurn = 12) {
  const R = (od - wireD) * 0.5, rw = wireD * 0.5;
  const steps = Math.round(turns * segsPerTurn), ringSegs = 6;
  const pos = [], nrm = [], centers = [], tangs = [];
  for (let i = 0; i <= steps; i++) {
    const t = i / steps, th = t * turns * Math.PI * 2;
    const z = rw + t * Math.max(3, len - wireD);
    centers.push([R * Math.cos(th), R * Math.sin(th), z]);
    const dx = -R * Math.sin(th) * turns * Math.PI * 2, dy = R * Math.cos(th) * turns * Math.PI * 2;
    const l = Math.hypot(dx, dy, len) || 1;
    tangs.push([dx/l, dy/l, len/l]);
  }
  const rings = [];
  for (let i = 0; i <= steps; i++) {
    const t = tangs[i], up = Math.abs(t[2]) < 0.9 ? [0, 0, 1] : [1, 0, 0];
    let bx = up[1]*t[2] - up[2]*t[1], by = up[2]*t[0] - up[0]*t[2], bz = up[0]*t[1] - up[1]*t[0];
    const bl = Math.hypot(bx, by, bz) || 1; bx /= bl; by /= bl; bz /= bl;
    const nx = t[1]*bz - t[2]*by, ny = t[2]*bx - t[0]*bz, nz = t[0]*by - t[1]*bx;
    const c = centers[i], ring = [];
    for (let j = 0; j < ringSegs; j++) {
      const a = (j / ringSegs) * Math.PI * 2, ca = Math.cos(a), sa = Math.sin(a);
      const rx = bx*ca + nx*sa, ry = by*ca + ny*sa, rz = bz*ca + nz*sa;
      ring.push([c[0]+rw*rx, c[1]+rw*ry, c[2]+rw*rz, rx, ry, rz]);
    }
    rings.push(ring);
  }
  for (let i = 0; i < steps; i++) {
    const r0 = rings[i], r1 = rings[i+1];
    for (let j = 0; j < ringSegs; j++) {
      const jn = (j + 1) % ringSegs, a = r0[j], b = r0[jn], c = r1[jn], d = r1[j];
      pos.push(a[0],a[1],a[2], b[0],b[1],b[2], c[0],c[1],c[2]);
      nrm.push(a[3],a[4],a[5], b[3],b[4],b[5], c[3],c[4],c[5]);
      pos.push(a[0],a[1],a[2], c[0],c[1],c[2], d[0],d[1],d[2]);
      nrm.push(a[3],a[4],a[5], c[3],c[4],c[5], d[3],d[4],d[5]);
    }
  }
  return { pos: new Float32Array(pos), nrm: new Float32Array(nrm), count: pos.length / 3 };
}

async function decodeMeshes() {
  const binStr = atob(GEOM_B64), bytes = new Uint8Array(binStr.length);
  for (let i = 0; i < binStr.length; i++) bytes[i] = binStr.charCodeAt(i);
  const ds = new DecompressionStream("deflate"), writer = ds.writable.getWriter();
  writer.write(bytes); writer.close();
  const ab = await new Response(ds.readable).arrayBuffer(), dv = new DataView(ab);
  let off = 0; const meshes = [];
  for (const m of META) {
    const nv = dv.getUint32(off, true); off += 4;
    const nt = dv.getUint32(off, true); off += 4;
    const verts = new Float32Array(nv * 3);
    for (let i = 0; i < nv * 3; i++) { verts[i] = dv.getInt16(off, true) / 50.0; off += 2; }
    const idx = new Uint16Array(nt * 3);
    for (let i = 0; i < nt * 3; i++) { idx[i] = dv.getUint16(off, true); off += 2; }
    const pos = new Float32Array(nt * 9), nrm = new Float32Array(nt * 9);
    for (let t = 0; t < nt; t++) {
      const i0 = idx[t*3]*3, i1 = idx[t*3+1]*3, i2 = idx[t*3+2]*3;
      const ax = verts[i0], ay = verts[i0+1], az = verts[i0+2];
      const bx = verts[i1], by = verts[i1+1], bz = verts[i1+2];
      const cx = verts[i2], cy = verts[i2+1], cz = verts[i2+2];
      const ux = bx-ax, uy = by-ay, uz = bz-az, vx = cx-ax, vy = cy-ay, vz = cz-az;
      let nx = uy*vz - uz*vy, ny = uz*vx - ux*vz, nz = ux*vy - uy*vx;
      const nl = Math.hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl;
      const o = t * 9;
      pos[o]=ax; pos[o+1]=ay; pos[o+2]=az; pos[o+3]=bx; pos[o+4]=by; pos[o+5]=bz; pos[o+6]=cx; pos[o+7]=cy; pos[o+8]=cz;
      nrm[o]=nx; nrm[o+1]=ny; nrm[o+2]=nz; nrm[o+3]=nx; nrm[o+4]=ny; nrm[o+5]=nz; nrm[o+6]=nx; nrm[o+7]=ny; nrm[o+8]=nz;
    }
    meshes.push({ ...m, pos, nrm, count: nt * 3, rgb: hexToRgb(m.color) });
  }
  return meshes;
}

