  const forceCanvas = document.getElementById("forceCanvas");
  function drawForceChart() {
    const dpr = window.devicePixelRatio || 1, w = forceCanvas.clientWidth || 680, h = 180;
    if (forceCanvas.width !== Math.round(w*dpr) || forceCanvas.height !== Math.round(h*dpr)) {
      forceCanvas.width = Math.round(w*dpr); forceCanvas.height = Math.round(h*dpr);
    }
    const ctx = forceCanvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, w, h);

    const padL = 46, padR = 14, padT = 16, padB = 26, pw = w - padL - padR, ph = h - padT - padB;
    const minA = -MAX_THROW_DEG, maxA = MAX_THROW_DEG, pts = [];
    let maxAbsN = 10, breakPushLbf = 0, preClackLbf = 99, clackWallLbf = 0;
    for (let a = minA; a <= maxA + 0.001; a += 0.10) {
      const k = getKinematics(a);
      pts.push({ a, fNet: k.knobForceN, fRet: k.retKnobN, fDet: k.detKnobN });
      maxAbsN = Math.max(maxAbsN, Math.abs(k.knobForceN), Math.abs(k.retKnobN), Math.abs(k.detKnobN));
      const lbf = k.knobForceN * 0.224809;
      if (a >= 0.1 && a <= 3.0) breakPushLbf = Math.max(breakPushLbf, lbf);
      if (a >= 10.5 && a <= 12.85) preClackLbf = Math.min(preClackLbf, lbf);
      if (a >= 12.95 && a <= 13.38) clackWallLbf = Math.max(clackWallLbf, lbf);
    }
    const yMax = Math.ceil((maxAbsN * 1.12) / 10) * 10;
    const xOf = a => padL + ((a - minA) / (maxA - minA)) * pw;
    const yOf = f => padT + ph * 0.5 - (f / yMax) * (ph * 0.46);

    ctx.strokeStyle = "rgba(148,163,184,0.18)"; ctx.lineWidth = 1;
    [-yMax*0.5, 0, yMax*0.5].forEach(v => {
      const yy = yOf(v);
      ctx.beginPath(); ctx.moveTo(padL, yy); ctx.lineTo(w - padR, yy); ctx.stroke();
      ctx.fillStyle = "#94a3b8"; ctx.font = "10px ui-monospace, monospace"; ctx.textAlign = "right";
      ctx.fillText((v * 0.224809).toFixed(1) + "lb", padL - 5, yy + 3);
    });

    [[-POCKET_DEG, "CLACK -12.9\u00b0", "#22c55e"], [POCKET_DEG, "CLACK +12.9\u00b0", "#22c55e"]].forEach(([a, lbl, col]) => {
      const xx = xOf(a);
      ctx.strokeStyle = col; ctx.globalAlpha = 0.50; ctx.setLineDash([3, 3]);
      ctx.beginPath(); ctx.moveTo(xx, padT); ctx.lineTo(xx, h - padB); ctx.stroke();
      ctx.setLineDash([]); ctx.globalAlpha = 0.95; ctx.fillStyle = col;
      ctx.font = "bold 9px sans-serif"; ctx.textAlign = a < 0 ? "left" : "right";
      ctx.fillText(lbl, xx + (a < 0 ? 4 : -4), padT + 9);
    });
    ctx.globalAlpha = 1;

    ctx.strokeStyle = "#60a5fa"; ctx.lineWidth = 1.4; ctx.setLineDash([4, 3]);
    ctx.beginPath(); pts.forEach((p, idx) => { const x = xOf(p.a), y = yOf(p.fRet); if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y); }); ctx.stroke();

    ctx.strokeStyle = "#4ade80"; ctx.lineWidth = 1.4;
    ctx.beginPath(); pts.forEach((p, idx) => { const x = xOf(p.a), y = yOf(p.fDet); if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y); }); ctx.stroke();
    ctx.setLineDash([]);

    ctx.strokeStyle = "#f97316"; ctx.lineWidth = 2.6;
    ctx.beginPath(); pts.forEach((p, idx) => { const x = xOf(p.a), y = yOf(p.fNet); if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y); }); ctx.stroke();

    ctx.fillStyle = "#94a3b8"; ctx.font = "10px ui-monospace, monospace"; ctx.textAlign = "center";
    [-12, -6, 0, 6, 12].forEach(a => { ctx.fillText(a + "\u00b0", xOf(a), h - 8); });

    const kNow = getKinematics(state.angle), cx = xOf(state.angle), cy = yOf(kNow.knobForceN);
    ctx.strokeStyle = "rgba(226,232,240,0.35)";
    ctx.beginPath(); ctx.moveTo(cx, padT); ctx.lineTo(cx, h - padB); ctx.stroke();
    ctx.fillStyle = "#f97316"; ctx.beginPath(); ctx.arc(cx, cy, 4.5, 0, Math.PI*2); ctx.fill();
    ctx.strokeStyle = "#f8fafc"; ctx.lineWidth = 1.5; ctx.stroke();

    document.getElementById("peakForceLabel").textContent =
      `0\u00b0 Break: ${breakPushLbf.toFixed(1)} lbf \u00b7 Shift Snap: ${preClackLbf.toFixed(1)} \u2192 ${clackWallLbf.toFixed(1)} lbf CLACK!`;
  }

  function evalCycle(tSec) {
    const T = 9.2, t = ((tSec % T) + T) % T;
    const ease = u => u <= 0 ? 0 : u >= 1 ? 1 : u*u*(3 - 2*u);
    if (t < 0.6) return [0, 0];
    if (t < 1.5) return [13.1 * ease((t-0.6)/0.9), 0];
    if (t < 2.0) return [13.1, 0];
    if (t < 2.7) return [13.1 * (1 - ease((t-2.0)/0.7)), 0];
    if (t < 3.1) return [0, 0];
    if (t < 4.0) return [-13.1 * ease((t-3.1)/0.9), 0];
    if (t < 4.5) return [-13.1, 0];
    if (t < 5.2) return [-13.1 * (1 - ease((t-4.5)/0.7)), 0];
    if (t < 5.7) return [0, 2.0 * ease((t-5.2)/0.5)];
    if (t < 6.6) return [-13.1 * ease((t-5.7)/0.9), 2.0];
    if (t < 7.3) return [-13.1, 2.0];
    if (t < 8.4) { const u = ease((t-7.3)/1.1); return [-13.1 * (1 - u), 2.0 * (1 - u)]; }
    return [0, 0];
  }

  function stepFlickODE(dtReal) {
    const I_LEVER = 0.00148, subSteps = 24, h = (dtReal * state.speed) / subSteps;
    for (let s = 0; s < subSteps; s++) {
      const thRad = state.angle * Math.PI / 180, om = state.flickOmega;
      const k = getKinematics(state.angle);
      let tauSpr = -(k.retKnobN * (KNOB_ARM_MM * 1e-3));
      if (Math.abs(state.angle) < 2.8 && state.cassetteMode !== "2pocket") tauSpr -= 0.45 * thRad;
      const tauFric = -0.025 * Math.tanh(om / 0.05) - state.viscDamp * om;
      state.flickOmega = om + ((tauSpr + tauFric) / I_LEVER) * h;
      let nextDeg = (thRad + state.flickOmega * h) * 180 / Math.PI;
      if (nextDeg > MAX_THROW_DEG) { nextDeg = MAX_THROW_DEG; state.flickOmega *= -0.3; }
      if (nextDeg < -MAX_THROW_DEG) { nextDeg = -MAX_THROW_DEG; state.flickOmega *= -0.3; }
      state.angle = nextDeg;
    }
    if (Math.abs(state.angle) < 0.06 && Math.abs(state.flickOmega) < 0.08) {
      state.angle = 0; state.flickOmega = 0; state.flickActive = false; checkPocketClack(0);
    }
    angleSlider.value = state.angle.toFixed(2);
  }

  let lastTs = performance.now();
  const renderCfg = {
    visibleIds: null,
    showSprings: true,
    showFlexWires: true,
    showGrid: true,
    bgRgba: [0, 0, 0, 0],
    directControl: false,
  };
  function drawScene(ts, scheduleNext) {
    const dt = renderCfg.directControl ? 0 : Math.min(0.05, (ts - lastTs) / 1000); lastTs = ts;
    if (!renderCfg.directControl) {
      if (state.flickActive) stepFlickODE(dt);
      else if (state.playing) {
        state.playTime += dt * state.speed;
        const [a, bm] = evalCycle(state.playTime);
        setAngleAndBtn(a, bm);
      }
      if (state.camGoal) {
        state.camYaw += (state.camGoal.yaw - state.camYaw) * 0.14;
        state.camPitch += (state.camGoal.pitch - state.camPitch) * 0.14;
        state.camDist += (state.camGoal.dist - state.camDist) * 0.14;
        for (let i = 0; i < 3; i++) state.camTarget[i] += (state.camGoal.target[i] - state.camTarget[i]) * 0.14;
      }
      state.explodeFactor += (state.explodeTarget - state.explodeFactor) * 0.14;
      state.cassetteSlide += ((state.cassetteOut ? 22.0 : 0.0) - state.cassetteSlide) * 0.14;
    }
    const dpr = window.devicePixelRatio || 1, cw = glCanvas.clientWidth || 728, ch = glCanvas.clientHeight || 420;
    if (glCanvas.width !== Math.round(cw*dpr) || glCanvas.height !== Math.round(ch*dpr)) {
      glCanvas.width = Math.round(cw*dpr); glCanvas.height = Math.round(ch*dpr);
    }
    gl.viewport(0, 0, glCanvas.width, glCanvas.height);
    gl.clearColor(renderCfg.bgRgba[0], renderCfg.bgRgba[1], renderCfg.bgRgba[2], renderCfg.bgRgba[3]);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.enable(gl.DEPTH_TEST);

    const eye = [
      state.camTarget[0] + state.camDist * Math.cos(state.camPitch) * Math.cos(state.camYaw),
      state.camTarget[1] - state.camDist * Math.cos(state.camPitch) * Math.sin(state.camYaw),
      state.camTarget[2] + state.camDist * Math.sin(state.camPitch),
    ];
    gl.uniformMatrix4fv(uProj, false, m4Perspective(38 * Math.PI / 180, cw / ch, 5, 1900));
    gl.uniformMatrix4fv(uView, false, m4LookAt(eye, state.camTarget, [0, 0, 1]));
    gl.uniform3f(uCamPos, eye[0], eye[1], eye[2]);

    if (renderCfg.showGrid) {
      gl.uniformMatrix4fv(uModel, false, m4Identity());
      gl.uniform4f(uColor, 0.58, 0.64, 0.72, 0.18);
      gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      gl.bindBuffer(gl.ARRAY_BUFFER, gridPosBuf); gl.enableVertexAttribArray(aPos); gl.vertexAttribPointer(aPos, 3, gl.FLOAT, false, 0, 0);
      gl.bindBuffer(gl.ARRAY_BUFFER, gridNrmBuf); gl.enableVertexAttribArray(aNrm); gl.vertexAttribPointer(aNrm, 3, gl.FLOAT, false, 0, 0);
      gl.drawArrays(gl.LINES, 0, gridVerts.length / 3);
    }

    const kin = getKinematics(state.angle);
    const ef = state.explodeFactor;
    const leverRot = m4Mul(m4Translate(0, 0, PIVOT_Z), m4Mul(m4RotX(-state.angle), m4Translate(0, 0, -PIVOT_Z)));

    const ar = state.angle * Math.PI / 180, ca = Math.cos(ar), sa = Math.sin(ar);
    function rotHubExit(dxL, yL, dzL) {
      return [
        13.5 + dxL,
        yL * ca + dzL * sa,
        PIVOT_Z - yL * sa + dzL * ca + 22 * ef,
      ];
    }
    const tbWireZ = TB_WIRE_Z;
    const wireSpecs = [
      { e: [-0.90, -0.95], xl: 20.60, tx: TB_P0_X,        tz: tbWireZ,        dz: 0.0, r: 0.78 },
      { e: [ 0.90, -0.95], xl: 16.40, tx: TB_P1_X + 0.85, tz: tbWireZ - 0.55, dz: 0.0, r: 0.78 },
      { e: [-0.90,  0.95], xl: 19.20, tx: TB_P1_X - 0.85, tz: tbWireZ + 0.55, dz: 7.5, r: 0.78 },
      { e: [ 0.90,  0.95], xl: 14.80, tx: TB_P2_X,        tz: tbWireZ,        dz: 7.5, r: 0.78 },
    ];
    wireSpecs.forEach((ws, idx) => {
      // 4 distinct non-crossing lanes entering transverse Euro strip Poles 0-2 from -Y (TB_WIRE_Y_NEG)
      const p0 = rotHubExit(ws.e[0], 31.2, 7.0 + ws.e[1]);
      const p1 = rotHubExit(ws.xl - 13.5, 52.0, 9.5 + 0.4 * ws.dz + ws.e[1]);
      const p2 = [ws.tx, TB_WIRE_Y_NEG - 18.0, ws.tz + 4.5 + 0.5 * ws.dz];
      const p3 = [ws.tx, TB_WIRE_Y_NEG - 4.5, ws.tz];
      const wm = buildBezierWireMesh(p0, p1, p2, p3, [ws.tx, TB_WIRE_Y_NEG - 0.35, ws.tz], ws.r, 24, 6);
      gl.bindBuffer(gl.ARRAY_BUFFER, flexWireBufs[idx].pos); gl.bufferData(gl.ARRAY_BUFFER, wm.pos, gl.DYNAMIC_DRAW);
      gl.bindBuffer(gl.ARRAY_BUFFER, flexWireBufs[idx].nrm); gl.bufferData(gl.ARRAY_BUFFER, wm.nrm, gl.DYNAMIC_DRAW);
      flexWireBufs[idx].count = wm.count;
    });

    const sFront = buildSpringMeshZ(kin.fLen, 19.2, 3.1, 6.5, 12);
    gl.bindBuffer(gl.ARRAY_BUFFER, frontSpringBuf.pos); gl.bufferData(gl.ARRAY_BUFFER, sFront.pos, gl.DYNAMIC_DRAW);
    gl.bindBuffer(gl.ARRAY_BUFFER, frontSpringBuf.nrm); gl.bufferData(gl.ARRAY_BUFFER, sFront.nrm, gl.DYNAMIC_DRAW);
    frontSpringBuf.count = sFront.count;

    const sRear = buildSpringMeshZ(kin.rLen, 19.2, 3.1, 6.5, 12);
    gl.bindBuffer(gl.ARRAY_BUFFER, rearSpringBuf.pos); gl.bufferData(gl.ARRAY_BUFFER, sRear.pos, gl.DYNAMIC_DRAW);
    gl.bindBuffer(gl.ARRAY_BUFFER, rearSpringBuf.nrm); gl.bufferData(gl.ARRAY_BUFFER, sRear.nrm, gl.DYNAMIC_DRAW);
    rearSpringBuf.count = sRear.count;

    const sprRgb = state.retRate > 45 ? [0.86, 0.16, 0.16] : [0.18, 0.52, 0.96];

    if (!renderCfg.directControl) {
      const targetOpen = state.caseOpen ? 85.0 : 0.0;
      state.caseOpenDeg += (targetOpen - state.caseOpenDeg) * Math.min(1, dt * 7.5);
    }
    // v8.6 slide-in bolted clamshell: linear ±Y slide-out (0..110 mm, 0 hinges, clears plugged-in USB cable!)
    const caseSlideMm = (state.caseOpenDeg / 85.0) * 110.0;
    const rearSlideMat = m4Translate(0, -caseSlideMm, 0);
    const frontSlideMat = m4Translate(0, caseSlideMm, 0);

    function getModelAndAlpha(m) {
      if (state.hiddenParts.has(m.id)) {
        return { model: m4Identity(), rgb: m.rgb, alpha: 0.0 };
      }
      const isCase = (m.group === "case_rear" || m.group === "case_front");
      if (isCase && state.caseMode === "off" && ef < 0.02) {
        return { model: m4Identity(), rgb: m.rgb, alpha: 0.0 };
      }
      const ev = EXPLODE_VEC[m.id] || [0,0,0];
      let dx = ev[0]*ef, dy = ev[1]*ef, dz = ev[2]*ef;
      if (m.group === "cassette" || m.group === "cassette_w") dz += state.cassetteSlide;
      const expMat = m4Translate(dx, dy, dz);
      let model = expMat;
      if (["lever", "plate_lever", "shaft", "wires", "knob", "btn_body"].includes(m.group)) {
        model = m4Mul(leverRot, expMat);
      } else if (m.group === "ball") {
        model = m4Mul(leverRot, m4Mul(expMat, m4Translate(0, 0, kin.zBallLocal)));
      } else if (m.group === "btn_cap") {
        model = m4Mul(leverRot, m4Mul(expMat, m4Translate(0, 0, -state.btnMm)));
      } else if (m.group === "sw_roller_f" || m.group === "sw_roller_r") {
        const sy = m.group === "sw_roller_f" ? 1.0 : -1.0;
        const active = (sy > 0 && state.angle > SW_ENGAGE_DEG) || (sy < 0 && state.angle < -SW_ENGAGE_DEG);
        const dep = active ? kin.swDepMm : 0.0;
        // Pivot around the genuine YZ-plane 7779K62 lever hinge pin (Y=±SW_ROLLER_HINGE_Y, Z=SW_ROLLER_HINGE_Z) around X
        const hy = sy * SW_ROLLER_HINGE_Y;
        const hz = SW_ROLLER_HINGE_Z;
        const hingeDeg = sy * (Math.atan2(dep, SW_ROLLER_ARM) * 180 / Math.PI);
        const hingeRot = m4Mul(m4Translate(0, hy, hz), m4Mul(m4RotX(hingeDeg), m4Translate(0, -hy, -hz)));
        model = m4Mul(expMat, hingeRot);
      } else if (m.group === "case_rear") {
        model = m4Mul(expMat, rearSlideMat);
      } else if (m.group === "case_front") {
        model = m4Mul(expMat, frontSlideMat);
      } else if (m.id === "usb_cable" && state.caseOpenDeg > 0.5) {
        // Unplug -X side Micro-USB cable smoothly outward before case_front slides +Y
        const unplugMm = Math.min(28.0, (state.caseOpenDeg / 20.0) * 28.0);
        model = m4Mul(expMat, m4Translate(-unplugMm, 0, 0));
      }
      const rgb = (m.group === "btn_cap" && state.btnMm >= 1.1) ? [0.96, 0.25, 0.25] : m.rgb;
      let alpha = state.xray ? m.alphaXray : m.alpha;
      if (isCase) {
        const ghostAlpha = m.printed ? 0.22 : 0.85;
        alpha = state.caseMode === "solid" ? 1.0 : (state.caseMode === "ghost" ? ghostAlpha : (ef > 0.02 ? 0.65 : 0.0));
      }
      return { model, rgb, alpha };
    }

    const items = meshes
      .filter(m => !renderCfg.visibleIds || renderCfg.visibleIds.has(m.id))
      .map(m => ({ m, ...getModelAndAlpha(m) }))
      .filter(it => it.alpha > 0.01);
    gl.disable(gl.BLEND); gl.depthMask(true);
    for (const it of items) if (it.alpha >= 0.99) drawBuffer(it.m.posBuf, it.m.nrmBuf, it.m.count, it.model, it.rgb, 1.0);
    if (renderCfg.showFlexWires && !state.hiddenParts.has("dyn_wires")) {
      for (const wb of flexWireBufs) drawBuffer(wb.pos, wb.nrm, wb.count, m4Identity(), wb.rgb, 1.0);
    }
    if (renderCfg.showSprings && !state.hiddenParts.has("dyn_springs")) {
      const cantMat = sy => m4Mul(
        m4Translate(0, sy * (SPR_Y + 14 * ef), SPR_CANT_PIVOT_Z),
        m4Mul(m4RotX(sy * SPR_CANT_DEG), m4Translate(0, 0, SPR_SEAT_Z - SPR_CANT_PIVOT_Z))
      );
      drawBuffer(frontSpringBuf.pos, frontSpringBuf.nrm, frontSpringBuf.count, cantMat(1.0), sprRgb, 1.0);
      drawBuffer(rearSpringBuf.pos,  rearSpringBuf.nrm,  rearSpringBuf.count,  cantMat(-1.0), sprRgb, 1.0);
    }
    gl.enable(gl.BLEND); gl.depthMask(false);
    for (const it of items) if (it.alpha < 0.99) drawBuffer(it.m.posBuf, it.m.nrmBuf, it.m.count, it.model, it.rgb, it.alpha);
    gl.depthMask(true);

    angleVal.textContent = `${state.angle >= 0 ? "+" : ""}${state.angle.toFixed(1)}\u00b0`;
    btnVal.textContent = state.btnMm >= 1.1 ? `PRESSED (-${state.btnMm.toFixed(1)} mm)` : `Released (-${state.btnMm.toFixed(1)} mm)`;

    // v8.9: +angle tilts toward +Y (+ Upshift electronics bay), -angle tilts toward -Y (- Downshift solid nose)
    const swUp = state.angle >= SW_FIRE_DEG, swDown = state.angle <= -SW_FIRE_DEG, swAlt = state.btnMm >= 1.1;
    document.getElementById("swUp").classList.toggle("on", swUp);
    document.getElementById("swDown").classList.toggle("on", swDown && !swAlt);
    document.getElementById("swRev").classList.toggle("on", swAlt);
    document.getElementById("swAltLabel").textContent = swAlt
      ? (swDown ? "USB BTN 4: REVERSE CHORD" : swUp ? "BOOTSEL CHORD (5s)" : "USB BTN 3: TOP TAP (NEUTRAL)")
      : "Top Button (Tap=BTN3 \u00b7 +Dn=BTN4)";

    gearBadge.className = "badge-state";
    if (swAlt && swDown) { gearBadge.textContent = `USB BTN 4: REVERSE (${state.angle.toFixed(1)}\u00b0 \u00b7 BTN 2/3 SUPPRESSED)`; gearBadge.classList.add("reverse"); }
    else if (swAlt && swUp) { gearBadge.textContent = `USB BTN 1 + TOP (+${state.angle.toFixed(1)}\u00b0 \u00b7 5s=BOOTSEL)`; gearBadge.classList.add("locked"); }
    else if (swDown) { gearBadge.textContent = `USB BTN 2: DOWNSHIFT (${state.angle.toFixed(1)}\u00b0 \u00b7 CLACK!)`; gearBadge.classList.add("active-gear"); }
    else if (swUp) { gearBadge.textContent = `USB BTN 1: UPSHIFT (+${state.angle.toFixed(1)}\u00b0 \u00b7 CLACK!)`; gearBadge.classList.add("active-gear"); }
    else if (swAlt) { gearBadge.textContent = `USB BTN 3: TOP TAP NEUTRAL (${state.angle >= 0 ? "+" : ""}${state.angle.toFixed(1)}\u00b0)`; gearBadge.classList.add("locked"); }
    else { gearBadge.textContent = Math.abs(state.angle) < 0.45 ? "CENTER LOCKED (0.0\u00b0)" : `CURVED BRIDGE (${state.angle >= 0 ? "+" : ""}${state.angle.toFixed(1)}\u00b0)`; }

    const throwMm = Math.abs(KNOB_ARM_MM * Math.sin(state.angle * Math.PI / 180));
    const fN = Math.abs(kin.knobForceN);
    document.getElementById("statForce").textContent = `${throwMm.toFixed(1)} mm \u00b7 ${(fN*0.224809).toFixed(1)} lbf (${fN.toFixed(0)} N)`;
    document.getElementById("statPlunger").textContent = `Drop ${kin.zDrop.toFixed(2)}mm \u00b7 ${kin.fnLbf.toFixed(0)} lbf`;
    document.getElementById("statShaft").textContent = `Steel Pins + YZ Dwell Cam`;
    document.getElementById("statSafety").textContent = `${kin.safetyFactor.toFixed(1)}x Return SF`;

    drawForceChart();
    if (scheduleNext) requestAnimationFrame(frame);
  }
  function frame(ts) { drawScene(ts, true); }
  window.__SIM_API__ = {
    ready: true,
    setState(opts) {
      renderCfg.directControl = true;
      state.playing = false; state.flickActive = false; state.camGoal = null;
      if ("angle" in opts) state.angle = opts.angle;
      if ("btnMm" in opts) state.btnMm = opts.btnMm;
      if ("xray" in opts) state.xray = opts.xray;
      if ("caseMode" in opts) state.caseMode = opts.caseMode;
      if ("caseOpenDeg" in opts) state.caseOpenDeg = opts.caseOpenDeg;
      if ("explodeFactor" in opts) state.explodeFactor = opts.explodeFactor;
      if ("cassetteSlide" in opts) state.cassetteSlide = opts.cassetteSlide;
      if ("camYaw" in opts) state.camYaw = opts.camYaw;
      if ("camPitch" in opts) state.camPitch = opts.camPitch;
      if ("camDist" in opts) state.camDist = opts.camDist;
      if ("camTarget" in opts) state.camTarget = opts.camTarget.slice();
      if ("visibleIds" in opts) renderCfg.visibleIds = opts.visibleIds ? new Set(opts.visibleIds) : null;
      if ("showSprings" in opts) renderCfg.showSprings = !!opts.showSprings;
      if ("showFlexWires" in opts) renderCfg.showFlexWires = !!opts.showFlexWires;
      if ("showGrid" in opts) renderCfg.showGrid = !!opts.showGrid;
      if ("bgRgba" in opts) renderCfg.bgRgba = opts.bgRgba.slice();
      drawScene(performance.now(), false);
    },
    capturePngDataUrl() { return glCanvas.toDataURL("image/png"); },
  };
  requestAnimationFrame(frame);
}
init();
