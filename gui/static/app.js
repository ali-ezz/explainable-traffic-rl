// Dashboard frontend: plain JavaScript, no libraries, no build step.
const $ = s => document.querySelector(s);
const PALETTE = {fixed:"#8b94a8", actuated:"#f2994a", idqn:"#56ccf2", sdqn:"#2f80ed", cdqn:"#bb6bd9", ppo:"#27ae60",
  idqnmix:"#9be3f7", sdqnmix:"#7fb2f5", cdqnmix:"#dcb0ee", ppomix:"#7fe0ae"};
const colorOf = k => PALETTE[k] || PALETTE[k.replace(/(sp|q|qsp|long|\d+)(mix)?$/, "$2")] || "#e0c36a";

// ---------------------------------------------------------------- tabs
document.querySelectorAll(".tab").forEach(b => b.onclick = () => {
  document.querySelectorAll(".tab").forEach(x => x.classList.toggle("active", x === b));
  document.querySelectorAll(".tabpane").forEach(p => p.hidden = p.id !== "tab-" + b.dataset.tab);
  if (b.dataset.tab === "compare") drawCompare();
  if (b.dataset.tab === "live") draw();
});

// ---------------------------------------------------------------- state
let config = null, net = null, results = null, ws = null;
let session = null;              // info from the "started" message
let frame = null;                // last frame
let series = {t: [], queue: [], wait: [], veh: []};
let running = false, paused = false, speed = 10, decisions = [];

async function getJSON(u) { return (await fetch(u)).json(); }

// Optional deep link (used to take reproducible screenshots), e.g.
//   /?auto=1&grid=3&controller=cdqnmix&demand=rush&speed=100&pauseAt=900&explain=B1
const QS = new URLSearchParams(location.search);

async function init() {
  config = await getJSON("/api/config");
  fillControllers();
  results = await getJSON("/api/results");
  await loadNetwork();
  connect();
  initCompare();
  draw();
  if (QS.get("cgrid")) { $("#c-grid").value = QS.get("cgrid"); fillCtrlChecks(); }
  if (QS.get("tab")) document.querySelector(`.tab[data-tab="${QS.get("tab")}"]`).click();
  if (QS.get("auto")) {
    if (QS.get("grid")) { $("#grid").value = QS.get("grid"); fillControllers(); await loadNetwork(); }
    ["controller", "demand", "seed"].forEach(k => QS.get(k) && ($("#" + k).value = QS.get(k)));
    if (QS.get("speed")) speed = +QS.get("speed");
    const t0 = Date.now(); const wait = setInterval(() => { if (ws.readyState === 1) { clearInterval(wait); start(); } }, 100);
  }
}

function fillControllers() {
  const g = $("#grid").value, sel = $("#controller"), prev = sel.value;
  sel.innerHTML = config.grids[g].map(c => `<option value="${c.id}">${c.name}</option>`).join("");
  sel.value = config.grids[g].some(c => c.id === prev) ? prev : (config.grids[g].find(c => c.id === "sdqnmix") ? "sdqnmix" : "actuated");
}
$("#grid").onchange = async () => { fillControllers(); await loadNetwork(); if (running) stop(); draw(); };

async function loadNetwork() {
  net = await getJSON("/api/network?grid=" + $("#grid").value);
  const xs = [], ys = [];
  net.nodes.forEach(n => { xs.push(n.x); ys.push(n.y); });
  net.bounds = {x0: Math.min(...xs) - 20, x1: Math.max(...xs) + 20, y0: Math.min(...ys) - 20, y1: Math.max(...ys) + 20};
  frame = null; session = null; clearSeries(); decisions = []; $("#feed").innerHTML = "";
}

// ---------------------------------------------------------------- websocket
function connect() {
  ws = new WebSocket((location.protocol === "https:" ? "wss://" : "ws://") + location.host + "/ws");
  ws.onopen = () => { $("#conn").textContent = "● connected"; $("#conn").className = "conn on"; };
  ws.onclose = () => { $("#conn").textContent = "● offline"; $("#conn").className = "conn off"; setTimeout(connect, 1500); };
  ws.onmessage = ev => onMessage(JSON.parse(ev.data));
}
const send = o => ws && ws.readyState === 1 && ws.send(JSON.stringify(o));

function onMessage(m) {
  if (m.type === "started") {
    session = m; running = true; paused = false; setButtons();
    $("#status").textContent = `Running: ${m.name}, ${m.demand} demand, ${m.grid}×${m.grid} grid.`;
  } else if (m.type === "frame") {
    frame = m;
    if (QS.get("pauseAt") && m.t >= +QS.get("pauseAt") && !paused) {
      paused = true; send({cmd: "pause"}); setButtons(); if (QS.get("explain")) explain({ts: QS.get("explain")});
    }
    updateCards(m.m); pushSeries(m); (m.dec || []).forEach(addDecision);
    $("#clock").textContent = "t = " + Math.round(m.t) + " s  (" + (m.t / 60).toFixed(1) + " min)";
    draw();
  } else if (m.type === "done") {
    $("#status").textContent = "Episode finished (1 simulated hour). Press Start to run again."; updateCards(m.metrics);
  } else if (m.type === "stopped") {
    running = false; setButtons();
  } else if (m.type === "error") {
    $("#status").textContent = "Error: " + m.message; running = false; setButtons();
  }
}

function setButtons() {
  $("#btn-start").disabled = false;
  $("#btn-pause").disabled = !running; $("#btn-stop").disabled = !running;
  $("#btn-pause").textContent = paused ? "▶ Resume" : "⏸ Pause";
  $("#btn-start").textContent = running ? "↻ Restart" : "▶ Start";
}
function clearSeries() { series = {t: [], queue: [], wait: [], veh: []}; }
function start() {
  clearSeries(); decisions = []; $("#feed").innerHTML = ""; $("#why-body").innerHTML = "Click an intersection on the map or a decision below.";
  $("#why-title").textContent = "";
  send({cmd: "start", grid: +$("#grid").value, controller: $("#controller").value, demand: $("#demand").value,
        seed: +$("#seed").value || 0, speed});
  $("#status").textContent = "Starting SUMO …";
}
function stop() { send({cmd: "stop"}); running = false; setButtons(); }
$("#btn-start").onclick = start;
$("#btn-stop").onclick = stop;
$("#btn-pause").onclick = () => { paused = !paused; send({cmd: paused ? "pause" : "resume"}); setButtons(); };
document.querySelectorAll("#speedbtns button").forEach(b => b.onclick = () => {
  speed = +b.dataset.s; document.querySelectorAll("#speedbtns button").forEach(x => x.classList.toggle("on", x === b));
  send({cmd: "speed", speed});
});

// ---------------------------------------------------------------- cards + charts
function updateCards(m) {
  $("#k-veh").textContent = m.vehicles; $("#k-queue").textContent = m.avg_queue.toFixed(1);
  $("#k-wait").textContent = m.avg_wait_all.toFixed(1); $("#k-arr").textContent = m.arrived;
  $("#k-worst").textContent = m.worst_lane.toFixed(0);
}
function pushSeries(f) {
  const last = series.t[series.t.length - 1];
  if (last !== undefined && f.t - last < 10) return;
  series.t.push(f.t); series.queue.push(f.m.avg_queue); series.wait.push(f.m.avg_wait_all); series.veh.push(f.m.vehicles);
  lineChart($("#ch-queue"), series.t, series.queue, "Avg queue per junction (cars)", "#4f8cff");
  lineChart($("#ch-wait"), series.t, series.wait, "Avg wait of all cars (s)", "#f2994a");
  lineChart($("#ch-veh"), series.t, series.veh, "Cars in network", "#27ae60");
}
function fit(c) {   // make the canvas resolution match its CSS size
  const r = c.getBoundingClientRect(), d = window.devicePixelRatio || 1;
  if (c.width !== Math.round(r.width * d) || c.height !== Math.round(r.height * d)) { c.width = Math.round(r.width * d); c.height = Math.round(r.height * d); }
  const ctx = c.getContext("2d"); ctx.setTransform(d, 0, 0, d, 0, 0); return [ctx, r.width, r.height];
}
function lineChart(c, xs, ys, title, color) {
  const [ctx, W, H] = fit(c); ctx.clearRect(0, 0, W, H);
  const L = 34, T = 18, B = 16, R = 6, ymax = Math.max(1, ...ys) * 1.15, xmax = Math.max(60, xs[xs.length - 1] || 60);
  ctx.fillStyle = "#93a0bd"; ctx.font = "11px sans-serif"; ctx.fillText(title, L, 11);
  ctx.strokeStyle = "#2a3550"; ctx.lineWidth = 1;
  for (let i = 0; i <= 2; i++) { const y = T + (H - T - B) * i / 2; ctx.beginPath(); ctx.moveTo(L, y); ctx.lineTo(W - R, y); ctx.stroke();
    ctx.fillStyle = "#93a0bd"; ctx.fillText((ymax * (1 - i / 2)).toFixed(ymax < 10 ? 1 : 0), 2, y + 4); }
  ctx.fillText((xmax / 60).toFixed(0) + " min", W - 42, H - 3);
  ctx.strokeStyle = color; ctx.lineWidth = 2; ctx.beginPath();
  xs.forEach((x, i) => { const px = L + (W - L - R) * x / xmax, py = T + (H - T - B) * (1 - ys[i] / ymax); i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); });
  ctx.stroke();
}

// ---------------------------------------------------------------- map drawing
const mapC = $("#map");
function tf(ctx, W, H) {       // world (m) -> canvas px, north up
  const b = net.bounds, s = Math.min(W / (b.x1 - b.x0), H / (b.y1 - b.y0));
  const ox = (W - s * (b.x1 - b.x0)) / 2, oy = (H - s * (b.y1 - b.y0)) / 2;
  return {s, X: x => ox + (x - b.x0) * s, Y: y => H - oy - (y - b.y0) * s};
}
function laneStates() {      // lane id -> best signal char over all its links
  const out = {};
  if (!session || !frame) return out;
  const rank = {G: 3, g: 3, y: 2, Y: 2, r: 1, R: 1, o: 0, O: 0};
  session.ts.forEach(ts => {
    const st = frame.sig[ts], ls = session.controlled[ts];
    ls.forEach((l, i) => { const c = st[i]; if (!(l in out) || rank[c] > rank[out[l]]) out[l] = c; });
  });
  return out;
}
function draw() {
  if (!net) return;
  const [ctx, W, H] = fit(mapC); ctx.clearRect(0, 0, W, H);
  const T = tf(ctx, W, H), px = p => [T.X(p[0]), T.Y(p[1])];
  // roads
  ctx.lineCap = "butt"; ctx.lineJoin = "round";
  net.roads.forEach(lanes => lanes.forEach(shape => {
    ctx.strokeStyle = "#2b3347"; ctx.lineWidth = 4.2 * T.s; ctx.beginPath();
    shape.forEach((p, i) => { const [x, y] = px(p); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }); ctx.stroke();
  }));
  net.roads.forEach(lanes => { if (lanes.length > 1) { const a = lanes[0], b = lanes[1]; // dashed centre line between lanes
    ctx.strokeStyle = "#4a5470"; ctx.lineWidth = 1; ctx.setLineDash([6, 8]); ctx.beginPath();
    a.forEach((p, i) => { const q = b[i]; const [x, y] = px([(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }); ctx.stroke(); ctx.setLineDash([]); } });
  net.nodes.forEach(n => { if (!n.shape.length) return; ctx.fillStyle = n.tls ? "#323b55" : "#2b3347"; ctx.beginPath();
    n.shape.forEach((p, i) => { const [x, y] = px(p); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }); ctx.closePath(); ctx.fill(); });
  // stop lines coloured by signal state
  const ls = laneStates();
  Object.entries(ls).forEach(([lane, c]) => {
    const sh = net.lanes[lane]; if (!sh) return; const a = sh[sh.length - 2], b = sh[sh.length - 1];
    const dx = b[0] - a[0], dy = b[1] - a[1], len = Math.hypot(dx, dy) || 1, ux = dx / len, uy = dy / len;
    const p0 = px([b[0] - ux * 4, b[1] - uy * 4]), p1 = px(b);
    ctx.strokeStyle = (c === "G" || c === "g") ? "#35d07f" : (c === "y" || c === "Y") ? "#f2c94c" : "#eb5757";
    ctx.lineWidth = 4 * T.s; ctx.beginPath(); ctx.moveTo(...p0); ctx.lineTo(...p1); ctx.stroke();
  });
  // vehicles
  if (frame) frame.veh.forEach(v => {
    const [x, y] = px(v); ctx.save(); ctx.translate(x, y); ctx.rotate(v[2] * Math.PI / 180);
    ctx.fillStyle = v[3] ? "#ff8a5c" : "#6fb1ff"; const w = 3.4 * T.s, h = 7.2 * T.s;
    ctx.fillRect(-w / 2, -h / 2, w, h); ctx.restore();
  });
  // junction labels + queue badges
  net.nodes.filter(n => n.tls).forEach(n => {
    const [x, y] = px([n.x, n.y]); ctx.fillStyle = "#ffffff88"; ctx.font = "bold 11px sans-serif"; ctx.textAlign = "center"; ctx.fillText(n.id, x, y + 4);
    if (frame && frame.q[n.id]) {
      const off = 44, pos = {north: [0, off], south: [0, -off], east: [off, 0], west: [-off, 0]};
      Object.entries(frame.q[n.id]).forEach(([side, k]) => {
        const [bx, by] = px([n.x + pos[side][0], n.y + pos[side][1]]);
        ctx.fillStyle = k >= 8 ? "#eb5757" : k >= 4 ? "#f2c94c" : "#0b1020"; ctx.strokeStyle = "#556"; ctx.beginPath(); ctx.arc(bx, by, 9, 0, 7); ctx.fill(); ctx.stroke();
        ctx.fillStyle = k >= 4 && k < 8 ? "#000" : "#fff"; ctx.font = "bold 11px sans-serif"; ctx.fillText(k, bx, by + 4);
      });
    }
  });
  ctx.textAlign = "left";
  if (!session) { ctx.fillStyle = "#93a0bd"; ctx.font = "14px sans-serif"; ctx.fillText("Press Start to run the simulation", 16, H - 16); }
}
window.addEventListener("resize", draw);
mapC.onclick = ev => {
  if (!net) return; const r = mapC.getBoundingClientRect(), [ctx, W, H] = fit(mapC), T = tf(ctx, W, H);
  const x = ev.clientX - r.left, y = ev.clientY - r.top;
  let best = null, bd = 1e9;
  net.nodes.filter(n => n.tls).forEach(n => { const d = Math.hypot(T.X(n.x) - x, T.Y(n.y) - y); if (d < bd) { bd = d; best = n; } });
  if (best && bd < 60) explain({ts: best.id});
};

// ---------------------------------------------------------------- decisions + "why?"
function addDecision(d) {
  decisions.unshift(d); decisions = decisions.slice(0, 60);
  $("#feed").innerHTML = decisions.map(x => `<li data-id="${x.id}"><span>t=${x.t}s · <b>${x.ts}</b></span>
    <span><span class="tag ${x.switch ? "sw" : "keep"}">${x.switch ? "switch → " : "keep "}${x.action ? "EW" : "NS"}</span></span></li>`).join("");
  document.querySelectorAll("#feed li").forEach(li => li.onclick = () => explain({id: +li.dataset.id}));
}
async function explain(q) {
  const body = $("#why-body"); body.innerHTML = "<span class='hint'>Computing SHAP, counterfactual and rule …</span>";
  const r = await getJSON("/api/explain?" + new URLSearchParams(q));
  if (r.error) { body.innerHTML = `<span class="hint">${r.error}</span>`; return; }
  $("#why-title").textContent = `· ${r.ts} at t=${r.t}s`;
  const gs = Object.entries(r.groups), mx = Math.max(0.01, ...gs.map(g => Math.abs(g[1])));
  const bars = gs.sort((a, b) => Math.abs(b[1]) - Math.abs(a[1])).map(([k, v]) => {
    const w = 50 * Math.abs(v) / mx, col = v > 0 ? "#f2994a" : "#4f8cff";
    return `<div class="shapbar"><span>${k}</span><div class="track"><div class="mid"></div>
      <div class="fill" style="background:${col};${v > 0 ? "left:50%" : "right:50%"};width:${w}%"></div></div><span>${v > 0 ? "+" : ""}${v.toFixed(2)}</span></div>`; }).join("");
  const c = r.cars, rule = r.rule;
  body.innerHTML = `
    <div><b>${r.switch ? "Switches to" : "Keeps"} ${r.action_name} green</b> (current: ${r.current}${r.min_green_ok ? "" : ", min-green not over"}) ·
      queued cars N ${c.north.toFixed(0)} / S ${c.south.toFixed(0)} / E ${c.east.toFixed(0)} / W ${c.west.toFixed(0)}</div>
    <h2 style="margin-top:12px">SHAP – what pushed the decision</h2>
    <div class="hint" style="margin:0 0 4px"><span style="color:#4f8cff">■</span> towards North-South &nbsp; <span style="color:#f2994a">■</span> towards East-West</div>${bars}
    <div class="sent">${r.sentence}</div>
    <h2>Counterfactual</h2><div class="sent"><b>${r.counterfactual.sentence}</b></div>
    ${rule ? `<h2>Rule (decision tree, fidelity ${(rule.fidelity * 100).toFixed(0)}%)</h2><div class="rule sent">
      ${rule.conditions.map(x => `<code>${x}</code>`).join("")}→ <b>${rule.action_name} green</b>
      <span class="${rule.agrees ? "ok" : "bad"}">${rule.agrees ? "✔ agrees with the network" : "✘ differs from the network"}</span></div>` : ""}`;
}

// ---------------------------------------------------------------- comparison tab
const METRICS = {avg_wait_all: "Avg waiting time, all vehicles (s)", avg_wait: "Avg waiting time, completed trips (s)",
  wait_unfinished: "Waiting of vehicles still in network (s)", p95_wait: "95th percentile vehicle wait (s)",
  worst_lane_wait: "Worst-lane waiting time (s)", avg_queue: "Avg queue per junction (cars)", avg_travel: "Avg travel time (s)",
  throughput: "Completed trips (higher is better)", vehicles_left: "Vehicles left in network", switches_per_hour: "Signal switches per junction per hour"};
const SCEN = {light: "Light", normal: "Normal", rush: "Rush", uneven: "Uneven", surge: "Surge*", blocked: "Blocked*"};
const DEFAULT_ON = ["fixed", "actuated", "sdqn", "cdqn", "ppo", "sdqnmix", "cdqnmix", "ppomix"];
function initCompare() {
  $("#c-metric").innerHTML = Object.entries(METRICS).map(([k, v]) => `<option value="${k}">${v}</option>`).join("");
  $("#c-scen").innerHTML = Object.entries(SCEN).map(([k, v]) => `<label><input type="checkbox" value="${k}" checked> ${v}</label>`).join("");
  $("#c-grid").onchange = fillCtrlChecks; $("#c-metric").onchange = drawCompare;
  $("#c-scen").onchange = drawCompare; fillCtrlChecks();
}
function fillCtrlChecks() {
  const rows = results[$("#c-grid").value] || [], kinds = [...new Set(rows.map(r => r.controller))];
  $("#c-ctrls").innerHTML = kinds.map(k => `<label><input type="checkbox" value="${k}" ${DEFAULT_ON.includes(k) ? "checked" : ""}>
    <i class="dot" style="background:${colorOf(k)}"></i> ${rows.find(r => r.controller === k).name}</label>`).join("");
  $("#c-ctrls").onchange = drawCompare; drawCompare();
}
function checked(sel) { return [...document.querySelectorAll(sel + " input:checked")].map(i => i.value); }
function drawCompare() {
  const g = $("#c-grid").value, rows = results[g] || [], m = $("#c-metric").value;
  const ctrls = checked("#c-ctrls"), scens = checked("#c-scen");
  $("#c-title").textContent = `${METRICS[m]} – ${g}×${g} grid`;
  const [ctx, W, H] = fit($("#c-chart")); ctx.clearRect(0, 0, W, H);
  if (!ctrls.length || !scens.length) return;
  const val = (c, s) => rows.find(r => r.controller === c && r.demand === s);
  let ymax = 0; ctrls.forEach(c => scens.forEach(s => { const r = val(c, s); if (r) ymax = Math.max(ymax, r[m] + (r[m + "_std"] || 0)); }));
  ymax = ymax * 1.08 || 1;
  const L = 50, T = 14, B = 52, plotW = W - L - 10, plotH = H - T - B, gw = plotW / scens.length, bw = Math.min(26, gw * 0.85 / ctrls.length);
  ctx.font = "11px sans-serif"; ctx.textAlign = "right";
  for (let i = 0; i <= 4; i++) { const y = T + plotH * i / 4; ctx.strokeStyle = "#2a3550"; ctx.beginPath(); ctx.moveTo(L, y); ctx.lineTo(W - 10, y); ctx.stroke();
    ctx.fillStyle = "#93a0bd"; ctx.fillText((ymax * (1 - i / 4)).toFixed(ymax < 10 ? 1 : 0), L - 6, y + 4); }
  ctx.textAlign = "center";
  scens.forEach((s, si) => {
    const x0 = L + gw * si + (gw - bw * ctrls.length) / 2;
    ctrls.forEach((c, ci) => { const r = val(c, s); if (!r) return; const h = plotH * r[m] / ymax;
      ctx.fillStyle = colorOf(c); ctx.fillRect(x0 + bw * ci, T + plotH - h, bw - 2, h);
      const sd = r[m + "_std"]; if (sd) { const e = plotH * sd / ymax, xm = x0 + bw * ci + bw / 2 - 1; ctx.strokeStyle = "#fff9"; ctx.beginPath();
        ctx.moveTo(xm, T + plotH - h - e); ctx.lineTo(xm, T + plotH - h + e); ctx.stroke(); } });
    ctx.fillStyle = "#e6ebf5"; ctx.font = "12px sans-serif"; ctx.fillText(SCEN[s], L + gw * (si + .5), H - 34);
  });
  ctx.font = "11px sans-serif"; let lx = L; ctrls.forEach(c => { const nm = rows.find(r => r.controller === c).name; ctx.fillStyle = colorOf(c); ctx.fillRect(lx, H - 18, 10, 10);
    ctx.fillStyle = "#93a0bd"; ctx.textAlign = "left"; ctx.fillText(nm, lx + 14, H - 9); lx += 22 + ctx.measureText(nm).width; });
  // table (best value per scenario highlighted)
  const better = m === "throughput" ? Math.max : Math.min;
  let h = "<table><tr><th>Controller</th>" + scens.map(s => `<th>${SCEN[s]}</th>`).join("") + "</tr>";
  const best = {}; scens.forEach(s => best[s] = better(...ctrls.map(c => (val(c, s) || {[m]: NaN})[m]).filter(x => x === x)));
  ctrls.forEach(c => { h += `<tr><td><i class="dot" style="background:${colorOf(c)}"></i> ${rows.find(r => r.controller === c).name}</td>` +
    scens.map(s => { const r = val(c, s); return r ? `<td class="${r[m] === best[s] ? "best" : ""}">${r[m].toFixed(1)}</td>` : "<td>–</td>"; }).join("") + "</tr>"; });
  $("#c-table").innerHTML = h + "</table><p class='hint'>* scenario never seen during training. Green = best of the selected controllers.</p>";
}
window.addEventListener("resize", () => { if (!$("#tab-compare").hidden) drawCompare(); });
init();
