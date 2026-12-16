async function init() {
  const glCanvas = document.getElementById("glCanvas");
  const gl = glCanvas.getContext("webgl", { antialias: true, alpha: true, preserveDrawingBuffer: true });
  if (!gl) return;

  const vsSrc = `
    attribute vec3 aPos; attribute vec3 aNrm;
    uniform mat4 uProj; uniform mat4 uView; uniform mat4 uModel;
    varying vec3 vNrm; varying vec3 vWorld;
    void main() {
      vec4 wp = uModel * vec4(aPos, 1.0);
      vWorld = wp.xyz; vNrm = mat3(uModel) * aNrm;
      gl_Position = uProj * uView * wp;
    }
  `;
  const fsSrc = `
    precision mediump float;
    varying vec3 vNrm; varying vec3 vWorld;
    uniform vec4 uColor; uniform vec3 uCamPos;
    void main() {
      vec3 N = normalize(vNrm); if (!gl_FrontFacing) N = -N;
      vec3 V = normalize(uCamPos - vWorld);
      vec3 L1 = normalize(vec3(0.55, -0.65, 0.85));
      vec3 L2 = normalize(vec3(-0.70, 0.55, 0.35));
      float d1 = max(dot(N, L1), 0.0), d2 = max(dot(N, L2), 0.0) * 0.35;
      float spec = pow(max(dot(N, normalize(L1 + V)), 0.0), 28.0) * 0.25;
      gl_FragColor = vec4(uColor.rgb * (0.34 + 0.62 * d1 + d2) + vec3(spec), uColor.a);
    }
  `;
  function compile(type, src) {
    const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
    return s;
  }
  const prog = gl.createProgram();
  gl.attachShader(prog, compile(gl.VERTEX_SHADER, vsSrc));
  gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, fsSrc));
  gl.linkProgram(prog); gl.useProgram(prog);

  const aPos = gl.getAttribLocation(prog, "aPos"), aNrm = gl.getAttribLocation(prog, "aNrm");
  const uProj = gl.getUniformLocation(prog, "uProj"), uView = gl.getUniformLocation(prog, "uView");
  const uModel = gl.getUniformLocation(prog, "uModel"), uColor = gl.getUniformLocation(prog, "uColor"), uCamPos = gl.getUniformLocation(prog, "uCamPos");

  const meshes = await decodeMeshes();
  for (const m of meshes) {
    m.posBuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, m.posBuf); gl.bufferData(gl.ARRAY_BUFFER, m.pos, gl.STATIC_DRAW);
    m.nrmBuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, m.nrmBuf); gl.bufferData(gl.ARRAY_BUFFER, m.nrm, gl.STATIC_DRAW);
  }

  const frontSpringBuf = { pos: gl.createBuffer(), nrm: gl.createBuffer(), count: 0 };
  const rearSpringBuf  = { pos: gl.createBuffer(), nrm: gl.createBuffer(), count: 0 };
  const flexWireBufs = [
    { pos: gl.createBuffer(), nrm: gl.createBuffer(), count: 0, rgb: [0.95, 0.22, 0.22] },
    { pos: gl.createBuffer(), nrm: gl.createBuffer(), count: 0, rgb: [0.98, 0.80, 0.15] },
    { pos: gl.createBuffer(), nrm: gl.createBuffer(), count: 0, rgb: [0.20, 0.22, 0.26] },
    { pos: gl.createBuffer(), nrm: gl.createBuffer(), count: 0, rgb: [0.45, 0.45, 0.50] },
  ];

  const gridVerts = [];
  for (let i = -120; i <= 120; i += 20) gridVerts.push(-100, i, -80,  100, i, -80);
  for (let j = -100; j <= 100; j += 20) gridVerts.push(j, -120, -80,  j, 120, -80);
  const gridNrms = new Float32Array(gridVerts.length);
  for (let i = 2; i < gridNrms.length; i += 3) gridNrms[i] = 1;
  const gridPosBuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, gridPosBuf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(gridVerts), gl.STATIC_DRAW);
  const gridNrmBuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, gridNrmBuf); gl.bufferData(gl.ARRAY_BUFFER, gridNrms, gl.STATIC_DRAW);

  function drawBuffer(posBuf, nrmBuf, count, modelMat, rgb, alpha) {
    gl.uniformMatrix4fv(uModel, false, modelMat);
    gl.uniform4f(uColor, rgb[0], rgb[1], rgb[2], alpha);
    gl.bindBuffer(gl.ARRAY_BUFFER, posBuf); gl.enableVertexAttribArray(aPos); gl.vertexAttribPointer(aPos, 3, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, nrmBuf); gl.enableVertexAttribArray(aNrm); gl.vertexAttribPointer(aNrm, 3, gl.FLOAT, false, 0, 0);
    gl.drawArrays(gl.TRIANGLES, 0, count);
  }

  let dragging = false, panning = false, lastX = 0, lastY = 0;
  glCanvas.addEventListener("contextmenu", e => e.preventDefault());
  glCanvas.addEventListener("pointerdown", e => {
    dragging = true; panning = e.shiftKey || e.button === 2;
    lastX = e.clientX; lastY = e.clientY; state.camGoal = null;
    glCanvas.setPointerCapture(e.pointerId);
  });
  glCanvas.addEventListener("pointermove", e => {
    if (!dragging) return;
    const dx = e.clientX - lastX, dy = e.clientY - lastY; lastX = e.clientX; lastY = e.clientY;
    if (panning) {
      const cy = Math.cos(state.camYaw), sy = Math.sin(state.camYaw), scale = state.camDist * 0.0014;
      state.camTarget[0] -= (-sy * dx) * scale; state.camTarget[1] -= (cy * dx) * scale; state.camTarget[2] += dy * scale;
    } else {
      state.camYaw -= dx * 0.008;
      state.camPitch = Math.max(-1.25, Math.min(1.42, state.camPitch + dy * 0.008));
    }
  });
  glCanvas.addEventListener("pointerup", () => { dragging = false; });
  glCanvas.addEventListener("wheel", e => {
    e.preventDefault();
    state.camDist = Math.max(80, Math.min(580, state.camDist * (1 + e.deltaY * 0.001)));
  }, { passive: false });

  const angleSlider = document.getElementById("angleSlider");
  const btnSlider = document.getElementById("btnSlider");
  const angleVal = document.getElementById("angleVal");
  const btnVal = document.getElementById("btnVal");
  const gearBadge = document.getElementById("gearBadge");
  const btnPlay = document.getElementById("btnPlay");
  const btnTopToggle = document.getElementById("btnTopToggle");
  const speedSel = document.getElementById("speedSel");
  const btnFlickDn = document.getElementById("btnFlickDn");
  const btnFlickUp = document.getElementById("btnFlickUp");
  const cassetteModeSel = document.getElementById("cassetteModeSel");
  const plungerPreSlider = document.getElementById("plungerPreSlider");
  const plungerPreVal = document.getElementById("plungerPreVal");
  const retSpringSel = document.getElementById("retSpringSel");
  const retPreloadSlider = document.getElementById("retPreloadSlider");
  const retPreloadVal = document.getElementById("retPreloadVal");
  const btnCaseMode = document.getElementById("btnCaseMode");
  const btnXray = document.getElementById("btnXray");

  function checkPocketClack(ang) {
    let cur = null;
    if (ang >= 12.75 && state.cassetteMode !== "center") cur = 1;
    else if (ang <= -12.75 && state.cassetteMode !== "center") cur = -1;
    else if (Math.abs(ang) <= 0.45 && state.cassetteMode !== "2pocket") cur = 0;
    if (cur !== null && cur !== state.lastPocketIdx) playSteelClack(cur === 0 ? 0.68 : 1.0);
    state.lastPocketIdx = cur;
  }

  function setAngleAndBtn(reqAngle, reqBtn) {
    const ang = Math.max(-MAX_THROW_DEG, Math.min(MAX_THROW_DEG, reqAngle));
    const bm = state.btnLatched ? 2.0 : Math.max(0, Math.min(2.0, reqBtn));
    state.angle = ang; state.btnMm = bm;
    angleSlider.value = ang.toFixed(2);
    btnSlider.value = bm.toFixed(1);
    checkPocketClack(ang);
  }

  function triggerFlick(startDeg) {
    state.playing = false; state.flickActive = true; state.flickOmega = 0;
    state.angle = startDeg; angleSlider.value = startDeg.toFixed(2);
    btnPlay.textContent = "Play Cycle";
  }

  btnFlickDn.addEventListener("click", () => triggerFlick(13.2));
  btnFlickUp.addEventListener("click", () => triggerFlick(-13.2));

  btnTopToggle.addEventListener("click", () => {
    state.btnLatched = !state.btnLatched;
    btnTopToggle.classList.toggle("active", state.btnLatched);
    btnTopToggle.textContent = state.btnLatched ? "\ud83d\udd34 Top Button HELD" : "\ud83d\udd34 Hold Top Button";
    state.btnMm = state.btnLatched ? 2.0 : 0.0;
    btnSlider.value = state.btnMm.toFixed(1);
  });

  angleSlider.addEventListener("input", () => {
    state.playing = false; state.flickActive = false; btnPlay.textContent = "Play Cycle";
    setAngleAndBtn(parseFloat(angleSlider.value), parseFloat(btnSlider.value));
  });
  btnSlider.addEventListener("input", () => {
    state.playing = false; state.flickActive = false; state.btnLatched = false;
    btnTopToggle.classList.remove("active"); btnTopToggle.textContent = "\ud83d\udd34 Hold Top Button";
    btnPlay.textContent = "Play Cycle";
    setAngleAndBtn(parseFloat(angleSlider.value), parseFloat(btnSlider.value));
  });
  btnPlay.addEventListener("click", () => {
    state.flickActive = false; state.playing = !state.playing;
    btnPlay.textContent = state.playing ? "Pause Cycle" : "Play Cycle";
  });
  speedSel.addEventListener("change", () => { state.speed = parseFloat(speedSel.value); });

  cassetteModeSel.addEventListener("change", () => { state.cassetteMode = cassetteModeSel.value; drawForceChart(); });
  plungerPreSlider.addEventListener("input", () => {
    state.plungerFlatComp = parseFloat(plungerPreSlider.value);
    plungerPreVal.textContent = `${state.plungerFlatComp.toFixed(2)} mm preload`;
    drawForceChart();
  });
  retSpringSel.addEventListener("change", () => { state.retRate = parseFloat(retSpringSel.value); drawForceChart(); });
  retPreloadSlider.addEventListener("input", () => {
    state.retPreload = parseFloat(retPreloadSlider.value);
    retPreloadVal.textContent = `${state.retPreload.toFixed(1)} mm @ 0\u00b0`;
    drawForceChart();
  });

  document.querySelectorAll("[data-pose]").forEach(b => {
    b.addEventListener("click", () => {
      state.playing = false; state.flickActive = false; state.btnLatched = false;
      btnTopToggle.classList.remove("active"); btnTopToggle.textContent = "\ud83d\udd34 Hold Top Button";
      btnPlay.textContent = "Play Cycle";
      const [a, bm] = b.dataset.pose.split(",").map(Number);
      setAngleAndBtn(a, bm);
    });
  });

  const camPresets = {
    iso:        { yaw: -0.72, pitch: 0.24, dist: 410, target: [4, 24, 92] },
    pivot:      { yaw: -0.35, pitch: 0.24, dist: 190, target: [16, 56, 36] },
    front:      { yaw: -2.05, pitch: 0.26, dist: 195, target: [-4, 108, 22] },
    rear_hinge: { yaw:  0.72, pitch: 0.24, dist: 195, target: [4, -68, 22] },
    button:     { yaw: -0.58, pitch: 0.34, dist: 175, target: [0, 0, 242] },
    detent:     { yaw: -0.42, pitch: 0.20, dist: 155, target: [0, 2, 16] },
  };
  document.querySelectorAll("[data-cam]").forEach(b => {
    b.addEventListener("click", () => {
      document.querySelectorAll("[data-cam]").forEach(x => x.classList.remove("active"));
      b.classList.add("active");
      const key = b.dataset.cam;
      state.camGoal = camPresets[key];
      if (key === "pivot" || key === "detent" || key === "front") {
        if (state.caseMode === "solid" && !state.caseOpen) {
          state.caseMode = "ghost";
          btnCaseMode.textContent = "Case: Translucent";
        }
      }
    });
  });

  btnCaseMode.addEventListener("click", () => {
    if (state.caseMode === "solid") {
      state.caseMode = "ghost"; btnCaseMode.textContent = "Case: Translucent"; btnCaseMode.classList.add("active");
    } else if (state.caseMode === "ghost") {
      state.caseMode = "off"; btnCaseMode.textContent = "Case: Hidden"; btnCaseMode.classList.remove("active");
    } else {
      state.caseMode = "solid"; btnCaseMode.textContent = "Case: Solid"; btnCaseMode.classList.add("active");
    }
  });

  const btnCaseOpen = document.getElementById("btnCaseOpen");
  if (btnCaseOpen) {
    btnCaseOpen.addEventListener("click", () => {
      state.caseOpen = !state.caseOpen;
      btnCaseOpen.classList.toggle("active", state.caseOpen);
      btnCaseOpen.textContent = state.caseOpen ? "Close Clamshell" : "Open Clamshell";
      if (state.caseOpen && state.caseMode === "off") {
        state.caseMode = "solid"; btnCaseMode.textContent = "Case: Solid"; btnCaseMode.classList.add("active");
      }
    });
  }

  btnXray.addEventListener("click", () => {
    state.xray = !state.xray;
    btnXray.classList.toggle("active", state.xray);
    if (state.xray && state.caseMode === "solid") {
      state.caseMode = "ghost"; btnCaseMode.textContent = "Case: Translucent";
    }
  });

  const btnCassette = document.getElementById("btnCassette");
  btnCassette.addEventListener("click", () => {
    state.cassetteOut = !state.cassetteOut; btnCassette.classList.toggle("active", state.cassetteOut);
    if (state.cassetteOut) state.camGoal = { yaw: -0.45, pitch: 0.22, dist: 175, target: [0, 4, 18] };
  });
  const btnExplode = document.getElementById("btnExplode");
  const explodeSlider = document.getElementById("explodeSlider");
  const explodeVal = document.getElementById("explodeVal");
  function setExplodeTarget(val) {
    state.explodeTarget = Math.max(0, Math.min(1.5, val));
    state.exploded = state.explodeTarget > 0.01;
    btnExplode.classList.toggle("active", state.exploded);
    const pct = Math.round(state.explodeTarget * 100);
    explodeSlider.value = String(pct);
    explodeVal.textContent = `${pct}%`;
  }
  btnExplode.addEventListener("click", () => setExplodeTarget(state.exploded ? 0 : 1.0));
  explodeSlider.addEventListener("input", () => setExplodeTarget(parseFloat(explodeSlider.value) / 100));

  const btnSound = document.getElementById("btnSound");
  btnSound.addEventListener("click", () => { state.soundOn = !state.soundOn; btnSound.classList.toggle("active", state.soundOn); });

  const partsListEl = document.getElementById("partsList");
  const partFilterEl = document.getElementById("partFilter");
  const partsCountEl = document.getElementById("partsCountLabel");
  const allParts = [
    ...META.map(m => ({ id: m.id, label: m.label, color: m.color, printed: !!m.printed, group: m.group })),
    { id: "dyn_springs", label: "Chrome-Silicon Return Die Springs (2x)", color: "#3b82f6", printed: false, group: "springs" },
    { id: "dyn_wires", label: "20AWG Flex Loop Wires (4x)", color: "#eab308", printed: false, group: "wires" },
  ];

  function renderPartsList() {
    const q = (partFilterEl.value || "").trim().toLowerCase();
    partsListEl.innerHTML = "";
    let visibleCount = 0;
    for (const p of allParts) {
      const hidden = state.hiddenParts.has(p.id);
      if (!hidden) visibleCount++;
      if (q && !p.label.toLowerCase().includes(q) && !p.id.toLowerCase().includes(q)) continue;
      const row = document.createElement("div");
      row.className = "part-row" + (hidden ? " is-hidden" : "");
      const lbl = document.createElement("label");
      const cb = document.createElement("input");
      cb.type = "checkbox";
      cb.checked = !hidden;
      cb.addEventListener("change", () => {
        if (cb.checked) state.hiddenParts.delete(p.id); else state.hiddenParts.add(p.id);
        renderPartsList();
      });
      const sw = document.createElement("span");
      sw.className = "part-swatch";
      sw.style.background = p.color;
      const nm = document.createElement("span");
      nm.className = "part-name";
      nm.title = p.label;
      nm.textContent = p.label;
      lbl.append(cb, sw, nm);
      const onlyBtn = document.createElement("button");
      onlyBtn.className = "btn-only";
      onlyBtn.textContent = "Only";
      onlyBtn.title = `Isolate ${p.label}`;
      onlyBtn.addEventListener("click", () => {
        state.hiddenParts.clear();
        for (const other of allParts) if (other.id !== p.id) state.hiddenParts.add(other.id);
        renderPartsList();
      });
      row.append(lbl, onlyBtn);
      partsListEl.appendChild(row);
    }
    partsCountEl.textContent = `${visibleCount}/${allParts.length} visible`;
  }

  partFilterEl.addEventListener("input", renderPartsList);
  document.querySelectorAll("[data-part-preset]").forEach(btn => {
    btn.addEventListener("click", () => {
      const preset = btn.dataset.partPreset;
      state.hiddenParts.clear();
      if (preset === "none") {
        for (const p of allParts) state.hiddenParts.add(p.id);
      } else if (preset === "printed") {
        for (const p of allParts) if (!p.printed) state.hiddenParts.add(p.id);
      } else if (preset === "hardware") {
        for (const p of allParts) if (p.printed || p.group === "rig") state.hiddenParts.add(p.id);
      } else if (preset === "nocase") {
        for (const p of allParts) {
          if (["case_rear", "case_front", "rig"].includes(p.group)) state.hiddenParts.add(p.id);
        }
      }
      renderPartsList();
    });
  });
  renderPartsList();

