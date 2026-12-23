// Deterministic canvas renderer: window.frame(t) draws the video at time t (seconds) and
// returns it as a JPEG data URL. No randomness that depends on the clock.
"use strict";

const W = 1920, H = 1080;
const C = {
  bg: "#0E1729", panel: "#17233D", panel2: "#1E2C4C", line: "#33456B", text: "#EAF0FA",
  mute: "#93A4C3", blue: "#60A5FA", blueD: "#2563EB", orange: "#FB923C", orangeD: "#C2410C",
  teal: "#2DD4BF", red: "#F87171", green: "#4ADE80", grey: "#64748B",
};
const HEAD = "'Space Grotesk', Inter, sans-serif", BODY = "Inter, sans-serif";

let cv, g, DATA, TRADE, LANG = 0, TIMELINE = [], TOTAL = 0, field = null;

// ---------------------------------------------------------------- small helpers
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ease = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const ramp = (t, t0, d = 0.8) => ease((t - t0) / d);
const lerp = (a, b, k) => a + (b - a) * k;
const T = (pair) => pair[LANG];
const L = () => window.LABELS;
function num(x, d = 1) {
  const s = x.toFixed(d).replace("-", "−");
  return LANG === 1 ? s.replace(".", ",") : s;
}
function alpha(a, fn) { if (a <= 0.001) return; g.save(); g.globalAlpha *= clamp(a); fn(); g.restore(); }
function font(size, weight = 500, fam = BODY) { g.font = `${weight} ${size}px ${fam}`; }
function text(str, x, y, size = 30, color = C.text, align = "left", weight = 500, fam = BODY) {
  font(size, weight, fam); g.fillStyle = color; g.textAlign = align; g.textBaseline = "alphabetic";
  g.fillText(str, x, y);
}
function wrap(str, maxW, size, weight = 500, fam = BODY) {
  font(size, weight, fam);
  const out = []; let cur = "";
  for (const w of str.split(" ")) {
    const next = cur ? cur + " " + w : w;
    if (g.measureText(next).width > maxW && cur) { out.push(cur); cur = w; } else cur = next;
  }
  if (cur) out.push(cur);
  return out;
}
function para(str, x, y, maxW, size, color, align = "center", weight = 500, lh = 1.3, fam = BODY) {
  const lines = wrap(str, maxW, size, weight, fam);
  lines.forEach((s, i) => text(s, x, y + i * size * lh, size, color, align, weight, fam));
  return lines.length;
}
function fit(str, x, y, maxW, size, color, align = "center", weight = 600, fam = BODY) {
  font(size, weight, fam);
  const w = g.measureText(str).width;
  text(str, x, y, w > maxW ? Math.floor(size * maxW / w) : size, color, align, weight, fam);
}
function box(x, y, w, h, fill, r = 16, stroke = null, sw = 2) {
  g.beginPath(); g.roundRect(x, y, w, h, r);
  if (fill) { g.fillStyle = fill; g.fill(); }
  if (stroke) { g.strokeStyle = stroke; g.lineWidth = sw; g.stroke(); }
}
function line(x1, y1, x2, y2, color, width = 3, dash = null) {
  g.save(); g.strokeStyle = color; g.lineWidth = width; g.lineCap = "round";
  if (dash) g.setLineDash(dash);
  g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke(); g.restore();
}
function poly(xs, ys, color, width = 4, dash = null) {
  g.save(); g.strokeStyle = color; g.lineWidth = width; g.lineJoin = "round"; g.lineCap = "round";
  if (dash) g.setLineDash(dash);
  g.beginPath();
  for (let i = 0; i < xs.length; i++) i ? g.lineTo(xs[i], ys[i]) : g.moveTo(xs[i], ys[i]);
  g.stroke(); g.restore();
}
function arrow(x1, y1, x2, y2, color, width = 4, head = 14, k = 1) {
  if (k <= 0) return;
  const x = lerp(x1, x2, k), y = lerp(y1, y2, k), a = Math.atan2(y2 - y1, x2 - x1);
  line(x1, y1, x, y, color, width);
  g.fillStyle = color; g.beginPath(); g.moveTo(x, y);
  g.lineTo(x - head * Math.cos(a - 0.45), y - head * Math.sin(a - 0.45));
  g.lineTo(x - head * Math.cos(a + 0.45), y - head * Math.sin(a + 0.45));
  g.closePath(); g.fill();
}
function dot(x, y, r, color) { g.fillStyle = color; g.beginPath(); g.arc(x, y, r, 0, 2 * Math.PI); g.fill(); }

// ---------------------------------------------------------------- objects
function stars(t) {
  for (let i = 0; i < 110; i++) {
    const x = (i * 739.3) % W, y = (i * 431.7) % 760;
    const a = 0.12 + 0.1 * Math.sin(t * 0.8 + i);
    alpha(a, () => dot(x, y, 1 + (i % 3) * 0.5, "#FFFFFF"));
  }
}
function satellite(x, y, s = 1, rot = 0) {
  g.save(); g.translate(x, y); g.rotate(rot); g.scale(s, s);
  for (const side of [-1, 1]) {
    line(side * 30, 0, side * 46, 0, C.mute, 5);
    box(side < 0 ? -128 : 46, -20, 82, 40, C.blueD, 4, C.blue, 2);
    for (let k = 1; k < 4; k++) {
      const gx = (side < 0 ? -128 : 46) + k * 20.5;
      line(gx, -20, gx, 20, C.blue, 1.5);
    }
  }
  box(-30, -26, 60, 52, "#CBD5E1", 8);
  box(-24, 26, 48, 10, C.orange, 3);
  g.restore();
}
function phone(x, y, lit = 0) {
  box(x - 17, y - 62, 34, 62, "#CBD5E1", 8);
  box(x - 12, y - 56, 24, 46, lit > 0.5 ? C.blue : "#334155", 3);
  if (lit > 0) alpha(lit, () => {
    for (let k = 1; k <= 3; k++) {
      g.strokeStyle = C.blue; g.lineWidth = 3; g.beginPath();
      g.arc(x, y - 66, 10 * k + 6, -Math.PI * 0.75, -Math.PI * 0.25); g.stroke();
    }
  });
}
function dish(x, y) {
  line(x, y, x, y - 46, C.text, 8);
  g.strokeStyle = C.text; g.lineWidth = 9; g.beginPath(); g.arc(x, y - 82, 40, Math.PI * 0.12, Math.PI * 0.88); g.stroke();
  line(x, y - 54, x - 24, y - 92, C.text, 4);
}
function targetMark(x, y, s = 1) {  // a neutral target marker: the study defines no particular object
  g.save(); g.translate(x, y); g.scale(s, s);
  g.strokeStyle = C.orange; g.lineWidth = 5;
  for (const r of [18, 34]) { g.beginPath(); g.arc(0, 0, r, 0, 2 * Math.PI); g.stroke(); }
  dot(0, 0, 8, C.orange);
  g.restore();
}
function cone(x0, y0, x1, y1, half, color, a) {
  alpha(a, () => {
    const gr = g.createLinearGradient(x0, y0, x1, y1);
    gr.addColorStop(0, color + "CC"); gr.addColorStop(1, color + "22");
    g.fillStyle = gr; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1 - half, y1); g.lineTo(x1 + half, y1);
    g.closePath(); g.fill();
  });
}
function packets(x0, y0, x1, y1, color, t, n = 4, speed = 0.55) {
  for (let i = 0; i < n; i++) {
    const k = (t * speed + i / n) % 1;
    box(lerp(x0, x1, k) - 8, lerp(y0, y1, k) - 8, 16, 16, color, 4);
  }
}
function ground(y, color = "#24365C") {
  g.fillStyle = color; g.beginPath(); g.ellipse(960, y + 2600, 2900, 2600, 0, 0, 2 * Math.PI); g.fill();
}

// ---------------------------------------------------------------- frame furniture
function header(sc, a) {
  alpha(a, () => {
    text(T(sc.eyebrow).toLocaleUpperCase(LANG ? "tr" : "en"), 110, 92, 26, C.blue, "left", 700);
    fit(T(sc.title), 110, 158, 1300, 58, C.text, "left", 700, HEAD);
    if (sc.pill) {
      const s = T(L().pill[sc.pill]); font(24, 700);
      const w = g.measureText(s).width + 44;
      const col = sc.pill === "plan" || sc.pill === "illus" ? C.orange : C.blue;
      box(W - 110 - w, 66, w, 46, null, 23, col, 2.5);
      text(s, W - 110 - w / 2, 98, 24, col, "center", 700);
    }
  });
}
function caption(str, a) {
  alpha(a, () => {
    const lines = wrap(str, 1540, 40);
    const h = lines.length * 52 + 34, y = 1040 - h;
    font(40, 500);
    const w = Math.max(...lines.map((s) => g.measureText(s).width)) + 80;
    box(960 - w / 2, y, w, h, "rgba(7,12,24,0.88)", 18);
    lines.forEach((s, i) => text(s, 960, y + 52 + i * 52, 40, C.text, "center", 500));
  });
}

// ---------------------------------------------------------------- scenes
const SCENES = {};

SCENES.title = (S, sc) => {
  const t = S.t;
  ground(930);
  const sx = 1500 - 40 * ramp(t, 0, S.dur), sy = 270;
  cone(sx - 30, sy + 40, 1180, 930, 90, C.blueD, ramp(t, 0.8));
  cone(sx - 10, sy + 40, 1450, 925, 80, C.blueD, ramp(t, 1.1));
  cone(sx + 20, sy + 30, 1760, 640, 60, C.orangeD, ramp(t, 1.6));
  satellite(sx, sy, 1.5, -0.08);
  packets(sx - 20, sy + 60, 1180, 920, C.blue, t);
  phone(1180, 940, ramp(t, 1.4)); phone(1450, 936, ramp(t, 1.7));
  alpha(ramp(t, 1.8), () => targetMark(1760, 640, 1.1));
  alpha(ramp(t, 0.2), () => text(T(sc.eyebrow).toLocaleUpperCase(LANG ? "tr" : "en"), 130, 330, 30, C.blue, "left", 700));
  alpha(ramp(t, 0.5), () => {
    const lines = wrap(T(sc.title), 1010, 78, 700, HEAD);
    lines.forEach((s, i) => text(s, 130, 430 + i * 92, 78, C.text, "left", 700, HEAD));
    para(T(["One satellite signal for communication and sensing, under the limits of real amplifiers",
            "Gerçek yükselteçlerin sınırlarını gözeterek, haberleşme ve algılama için tek uydu sinyali"]),
         130, 430 + lines.length * 92 + 20, 860, 34, C.mute, "left", 500, 1.4);
  });
};

SCENES.satellite = (S) => {
  const t = S.t;
  const cx = 960, cy = 2460, R = 1650, Ro = 2090;
  g.fillStyle = "#1B2B4E"; g.beginPath(); g.arc(cx, cy, R, 0, 2 * Math.PI); g.fill();
  g.strokeStyle = "rgba(96,165,250,0.35)"; g.lineWidth = 14; g.beginPath(); g.arc(cx, cy, R + 7, 0, 2 * Math.PI); g.stroke();
  g.save(); g.setLineDash([16, 14]); g.strokeStyle = C.line; g.lineWidth = 3;
  g.beginPath(); g.arc(cx, cy, Ro, 0, 2 * Math.PI); g.stroke(); g.restore();
  const ang = -0.30 + 0.34 * ramp(t, 0, S.dur * 1.15);
  const sx = cx + Ro * Math.sin(ang), sy = cy - Ro * Math.cos(ang);
  const gy = (x) => cy - Math.sqrt(R * R - (x - cx) ** 2);
  const users = [640, 900, 1150];
  const beam = ramp(t, S.at(1), 1.0);
  users.forEach((x, i) => {
    cone(sx, sy + 30, x, gy(x) - 30, 55, C.blueD, beam * 0.9);
    alpha(beam, () => packets(sx, sy + 40, x, gy(x) - 60, C.blue, t + i * 0.13, 3));
    phone(x, gy(x) + 2, beam);
  });
  const q = ramp(t, S.at(2), 1.0);
  cone(sx, sy + 30, 1520, 640, 50, C.orangeD, q);
  alpha(q, () => { targetMark(1520, 640, 1.2); text("?", 1610, 610, 90, C.orange, "center", 700, HEAD); });
  alpha(ramp(t, 0.6) * (1 - beam), () => {   // fixed, left of the phones; behind the satellite
    const x = 420, y1 = cy - Math.sqrt(Ro * Ro - (x - cx) ** 2), y2 = gy(x) - 6;
    arrow(x, (y1 + y2) / 2, x, y1, C.mute, 3); arrow(x, (y1 + y2) / 2, x, y2, C.mute, 3);
    text(T(L().height), x + 24, (y1 + y2) / 2 + 10, 30, C.text);
  });
  satellite(sx, sy, 1.15, ang);
  alpha(ramp(t, 0.3), () => {
    text(T(L().orbit) + " (LEO)", 1800, 330, 34, C.blue, "right", 600);   // right of the satellite path
    text(T(L().notScale), 1800, 880, 26, C.mute, "right");
  });
};

function makeField() {
  const fw = 460, fh = 220, n = 8, lam = 22, d = lam / 2;
  const off = document.createElement("canvas"); off.width = fw; off.height = fh;
  const og = off.getContext("2d");
  const img = og.createImageData(fw, fh);
  const dist = [], xs = [];
  for (let e = 0; e < n; e++) {
    const x = fw / 2 + (e - (n - 1) / 2) * d;
    xs.push(x - fw / 2);
    const a = new Float32Array(fw * fh);
    for (let j = 0; j < fh; j++) for (let i = 0; i < fw; i++) a[j * fw + i] = Math.hypot(i - x, fh + 2 - j);
    dist.push(a);
  }
  return { fw, fh, n, lam, off, og, img, dist, xs };
}
function drawField(t, weights, phases, x, y, w, h) {
  const F = field, k = 2 * Math.PI / F.lam, om = 2 * Math.PI * 1.3;
  const px = F.img.data;
  const acc = new Float32Array(F.fw * F.fh);
  let wsum = 0;
  for (let e = 0; e < F.n; e++) {
    const we = weights[e]; if (we <= 0) continue;
    wsum += we;
    const a = F.dist[e], ph = phases[e] - om * t;
    for (let p = 0; p < acc.length; p++) { const r = a[p]; acc[p] += we * Math.cos(k * r + ph) / Math.sqrt(1 + r / 40); }
  }
  const norm = Math.max(1, wsum) * 0.55;
  for (let p = 0; p < acc.length; p++) {
    const v = clamp(acc[p] / norm, -1, 1), m = Math.pow(Math.abs(v), 0.85);
    const [r2, g2, b2] = v > 0 ? [96, 205, 250] : [37, 79, 190];
    px[4 * p] = 14 + (r2 - 14) * m; px[4 * p + 1] = 23 + (g2 - 23) * m; px[4 * p + 2] = 41 + (b2 - 41) * m; px[4 * p + 3] = 255;
  }
  F.og.putImageData(F.img, 0, 0);
  g.imageSmoothingEnabled = true; g.imageSmoothingQuality = "high";
  g.drawImage(F.off, x, y, w, h);
}

SCENES.array = (S) => {
  const t = S.t;
  const fx = 560, fy = 210, fw = 1250, fh = 598;
  const gridK = 1 - ramp(t, S.at(1) - 0.3);
  // the grid of antennas, large first, then a small inset on the left
  const size = lerp(34, 56, gridK), gap = size * 0.28;
  const gx0 = lerp(110, 960 - (8 * size + 7 * gap) / 2, gridK), gy0 = lerp(240, 225, gridK);
  for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++) {
    const a = ramp(t, 0.2 + (r + c) * 0.07, 0.4);
    const row = r === 7 && gridK < 0.5;
    alpha(a, () => box(gx0 + c * (size + gap), gy0 + r * (size + gap), size, size, row ? C.orange : C.blueD, size * 0.18, C.blue, 2));
  }
  alpha(ramp(t, 1.0), () => text(T(L().antennas), gx0 + (8 * size + 7 * gap) / 2, gy0 + 8 * size + 7 * gap + 50, 30, C.text, "center", 600));
  if (t < S.at(1) - 0.3) return;
  const appear = ramp(t, S.at(1) - 0.3);
  const steer = t > S.at(3) ? 0.6 * Math.sin((t - S.at(3)) * 1.25) : 0;
  const lam = field.lam, k = 2 * Math.PI / lam;
  const phases = field.xs.map((x) => k * x * Math.sin(steer));
  const weights = field.xs.map((_, e) => (e === 3 ? 1 : ramp(t, S.at(1) + 1.2 + Math.abs(e - 3.5) * 0.35, 0.8)));
  alpha(appear, () => {
    drawField(t, weights, phases, fx, fy, fw, fh);
    box(fx, fy, fw, fh, null, 4, C.line, 2);
    field.xs.forEach((x, e) => alpha(0.25 + 0.75 * weights[e], () => dot(fx + (x + field.fw / 2) * fw / field.fw, fy + fh - 6, 9, C.orange)));
    text(T(L().oneRow), fx + 18, fy + 40, 26, C.text);
  });
  alpha(ramp(t, S.at(2)), () => {
    const x0 = fx + fw / 2, y0 = fy + fh - 10, len = 500;
    arrow(x0, y0, x0 + len * Math.sin(steer), y0 - len * Math.cos(steer), C.orange, 6, 24);
    text(T(L().beam), x0 + (len + 30) * Math.sin(steer) + 20, y0 - (len + 30) * Math.cos(steer), 30, C.orange, "left", 700);
  });
  // phase of each antenna as a small clock
  alpha(ramp(t, S.at(1)), () => {
    text(T(L().phase), 271, 680, 26, C.mute, "center");
    for (let e = 0; e < 8; e++) {
      const cx = 138 + (e % 4) * 88, cy = 732 + Math.floor(e / 4) * 84;
      g.strokeStyle = C.line; g.lineWidth = 3; g.beginPath(); g.arc(cx, cy, 32, 0, 2 * Math.PI); g.stroke();
      const ph = phases[e] - Math.PI / 2;
      arrow(cx, cy, cx + 30 * Math.cos(ph), cy + 30 * Math.sin(ph), C.orange, 4, 10);
    }
  });
};

SCENES.isac = (S) => {
  const t = S.t;
  ground(860);
  const sx = 620, sy = 280, ux = 330, uy = 866, tx = 1220, ty = 470, rx = 1580, ry = 866;
  cone(sx - 10, sy + 36, ux, uy - 40, 90, C.blueD, ramp(t, S.at(0)));
  alpha(ramp(t, S.at(0)), () => packets(sx - 10, sy + 45, ux, uy - 70, C.blue, t, 5));
  phone(ux, uy, ramp(t, S.at(0) + 0.6));
  alpha(ramp(t, S.at(0)), () => {
    text(T(L().users), ux, uy + 48, 30, C.blue, "center", 700);
    text(T(L().data), (sx + ux) / 2 - 90, (sy + uy) / 2, 32, C.blue, "right", 700);
  });
  cone(sx + 20, sy + 30, tx, ty + 10, 46, C.orangeD, ramp(t, S.at(1)));
  alpha(ramp(t, S.at(1)), () => {
    targetMark(tx, ty, 1.35);
    text(T(L().target), tx, ty - 62, 30, C.orange, "center", 700);
    for (let i = 0; i < 3; i++) {
      const k = ((t * 0.55) + i / 3) % 1;
      alpha(1 - k, () => {
        g.strokeStyle = C.orange; g.lineWidth = 3; g.beginPath();
        g.arc(tx, ty, 40 + 190 * k, 0.15, Math.PI * 0.55); g.stroke();
      });
    }
    g.save(); g.setLineDash([14, 14]); g.lineDashOffset = -t * 40; line(tx + 30, ty + 40, rx - 6, ry - 110, C.orange, 4); g.restore();
    text(T(L().echo), (tx + rx) / 2 + 50, (ty + ry) / 2 - 40, 30, C.orange, "left", 700);
  });
  alpha(0.25 + 0.75 * ramp(t, S.at(2)), () => dish(rx, ry));
  alpha(ramp(t, S.at(2)), () => text(T(L().receiver), rx, uy + 48, 30, C.text, "center", 700));
  satellite(sx, sy, 1.3, -0.06);
  alpha(ramp(t, S.at(3)) * (1 - ramp(t, S.at(4) - 0.5, 0.5)), () => {
    box(1420, 240, 340, 150, C.panel, 20, C.blue, 3);
    text("ISAC", 1590, 345, 92, C.text, "center", 700, HEAD);
  });
  alpha(ramp(t, S.at(4)), () => {
    const share = 0.5 + 0.33 * Math.sin((t - S.at(4)) * 1.4 - 0.4);
    const x = 1110, y = 250, w = 660;
    text(T(L().toUsers), x, y - 16, 28, C.blue, "left", 700);
    text(T(L().toTarget), x + w, y - 16, 28, C.orange, "right", 700);
    box(x, y, w, 44, C.orangeD, 12); box(x, y, w * share, 44, C.blueD, 12);
  });
};

SCENES.amplifier = (S) => {
  const t = S.t;
  const R = DATA.rapp;
  // left: transfer curve
  const px = 130, py = 340, pw = 620, ph = 470;
  const X = (v) => px + pw * v / 2.5, Y = (v) => py + ph - ph * v / 1.35;
  box(px - 30, py - 40, pw + 60, ph + 110, C.panel, 20);
  line(px, py + ph, px + pw, py + ph, C.mute, 2); line(px, py + ph, px, py, C.mute, 2);
  text(T(L().inAmp), px + pw / 2, py + ph + 46, 26, C.mute, "center");
  g.save(); g.translate(px - 6, py + 6); text(T(L().outAmp), 14, -12, 26, C.mute); g.restore();
  line(X(0), Y(1), X(2.5), Y(1), C.red, 3, [10, 12]);
  text(T(L().ceiling), X(2.5), Y(1) - 14, 28, C.red, "right", 700);
  line(X(0), Y(0), X(1.3), Y(1.3), C.grey, 3, [14, 10]);
  text(T(L().ideal), X(1.3) + 10, Y(1.3) + 6, 26, C.mute);
  const n = Math.max(2, Math.round(R.r.length * ramp(t, S.at(1) - 0.2, 2.2)));
  poly(R.r.slice(0, n).map((v) => X(Math.min(v, 2.5))), R.g.slice(0, n).map(Y), C.blue, 6);
  const A = 0.35 + 0.55 * ramp(t, S.at(1) + 0.3, 3.0) + 1.1 * ramp(t, S.at(2), 2.0);
  const gain = (v) => { const i = clamp(v / 2.6) * (R.r.length - 1), j = Math.floor(i); return lerp(R.g[j], R.g[Math.min(j + 1, R.g.length - 1)], i - j); };
  alpha(ramp(t, S.at(1) + 0.3), () => { dot(X(A), Y(gain(A)), 13, C.orange); line(X(A), Y(0), X(A), Y(gain(A)), C.orange, 2, [6, 8]); });
  alpha(ramp(t, S.at(3)), () => {   // drawn last, on its own patch, so the drop line passes behind it
    font(28, 700); const w = g.measureText(T(L().real)).width;
    box(X(2.5) - w - 10, Y(0.62) - 30, w + 16, 40, C.panel, 8);
    text(T(L().real), X(2.5), Y(0.62), 28, C.blue, "right", 700);
  });
  // right: one antenna chain (first caption), then the two waveforms
  alpha(1 - ramp(t, S.at(1) - 0.3, 0.6), () => {
    for (let i = 0; i < 4; i++) {
      const y = 330 + i * 140;
      alpha(ramp(t, 0.4 + i * 0.35), () => {
        line(900, y, 1130, y, C.mute, 4);
        g.fillStyle = C.blueD; g.beginPath(); g.moveTo(1130, y - 52); g.lineTo(1250, y); g.lineTo(1130, y + 52); g.closePath(); g.fill();
        line(1250, y, 1460, y, C.mute, 4);
        line(1460, y, 1460, y - 44, C.text, 5); line(1430, y - 70, 1460, y - 44, C.text, 5); line(1490, y - 70, 1460, y - 44, C.text, 5);
        if (i === 0) { text(T(L().amp), 1188, y - 66, 28, C.blue, "center", 700); text(T(L().antenna), 1510, y - 30, 28, C.text); }
      });
    }
    text("…", 1188, 840, 60, C.mute, "center");
  });
  alpha(ramp(t, S.at(1) - 0.1, 0.6), () => {
    const wave = (yc, fn, color, label) => {
      text(label, 840, yc - 128, 30, color, "left", 700);
      line(840, yc, 1800, yc, C.line, 2);
      const xs = [], ys = [];
      for (let i = 0; i <= 480; i++) {
        const s = i / 480;
        const env = 0.62 + 0.38 * Math.sin(2 * Math.PI * (1.6 * s - t * 0.11));
        xs.push(840 + 960 * s); ys.push(yc - 58 * fn(A * env) * Math.sin(2 * Math.PI * (14 * s - t * 0.9)));
      }
      poly(xs, ys, color, 3.5);
    };
    wave(370, (v) => v, C.mute, T(L().input));
    const yc = 700;
    for (const s of [-1, 1]) line(840, yc - 58 * s, 1800, yc - 58 * s, C.red, 2.5, [10, 12]);
    wave(yc, (v) => Math.sign(v) * gain(Math.abs(v)), C.blue, T(L().output));
    text(T(L().ceiling), 1800, yc - 72, 26, C.red, "right", 700);
  });
};

SCENES.leakage = (S) => {
  const t = S.t;
  const Sp = DATA.spectrum, rows = Sp.rows;
  const lo = rows[0].drive, hi = rows[rows.length - 1].drive;
  let drive = lerp(lo, hi, ramp(t, 0.6, S.at(1) - 1.0));
  drive = lerp(drive, -1.5, ramp(t, S.at(1), 1.6));
  if (t > S.at(2)) drive = -1.5 + 2.6 * Math.sin((t - S.at(2)) * 1.3) * ramp(t, S.at(2), 0.5) * (1 - ramp(t, S.dur - 2.0, 1.2));
  const idx = clamp((drive - lo) / (hi - lo)) * (rows.length - 1), j = Math.floor(idx), jj = Math.min(j + 1, rows.length - 1);
  const p = rows[j].p.map((v, i) => lerp(v, rows[jj].p[i], idx - j));
  const aclr = lerp(rows[j].aclr, rows[jj].aclr, idx - j);
  const px = 130, py = 250, pw = 1180, ph = 570;
  const X = (f) => px + pw * (f + 1.6) / 3.2, Y = (v) => py + ph * (6 - clamp(v, -55, 6)) / 61;
  box(px - 20, py - 20, pw + 40, ph + 70, C.panel, 20);
  alpha(0.16, () => { box(X(-0.5), py, X(0.5) - X(-0.5), ph, C.blue, 0); box(X(-1.5), py, X(-0.5) - X(-1.5), ph, C.orange, 0); box(X(0.5), py, X(1.5) - X(0.5), ph, C.orange, 0); });
  text(T(L().own), X(0), py + 36, 30, C.blue, "center", 700);
  text(T(L().neigh), X(-1.0), py + 36, 30, C.orange, "center", 700);
  text(T(L().neigh), X(1.0), py + 36, 30, C.orange, "center", 700);
  text(T(L().freq) + " →", px + pw, py + ph + 36, 26, C.mute, "right");
  text(T(["power (logarithmic scale)", "güç (logaritmik ölçek)"]), px, py + ph + 36, 26, C.mute, "left");
  poly(Sp.f.map(X), p.map(Y), aclr >= 23.95 ? C.blue : C.red, 4.5);
  const ok = aclr >= 23.95, col = ok ? C.green : C.red;
  box(1370, 230, 420, 640, C.panel, 20);
  para(T(L().ratio), 1580, 310, 370, 28, C.mute);
  text(num(aclr, 1) + " dB", 1580, 440, 78, col, "center", 700, HEAD);
  text("≈ " + Math.round(Math.pow(10, aclr / 10)) + " ×", 1580, 496, 36, C.text, "center", 600);
  alpha(ramp(t, S.at(1)), () => {
    text(T(L().limit), 1580, 580, 32, C.text, "center", 700);
    box(1420, 610, 320, 56, null, 28, col, 3);
    text(T(ok ? L().within : L().over), 1580, 648, 28, col, "center", 700);
  });
  para(T(L().drive), 1580, 730, 370, 26, C.mute);
  box(1410, 780, 340, 22, C.panel2, 11); box(1410, 780, Math.max(22, 340 * (drive - lo) / (hi - lo)), 22, C.orange, 11);
};

const FAM = [["gauss", "gauss", C.blue], ["clip", "clip", C.teal], ["ce", "ce", C.orange]];
SCENES.signals = (S) => {
  const t = S.t, cur = S.k - 1;
  FAM.forEach(([key, lab, col], i) => {
    const x = 110 + i * 580, y = 250, w = 540, h = 600;
    const on = cur < 0 ? 1 : (cur === i ? 1 : 0.46);
    alpha(ramp(t, 0.3 + i * 0.4) * on, () => {
      box(x, y, w, h, C.panel, 20, cur === i ? col : null, 3);
      fit(T(L()[lab]), x + w / 2, y + 62, w - 40, 36, col, "center", 700, HEAD);
      const env = DATA.env[key].env, off = (t * 26) % (env.length - 240);
      const bx = x + 50, by = y + 110, bw = w - 80, bh = 370;
      const Y = (v) => by + bh - bh * v / 2.9;
      for (const v of [0, 1, 2]) { line(bx, Y(v), bx + bw, Y(v), C.line, 1.5); text(String(v), bx - 14, Y(v) + 8, 22, C.mute, "right"); }
      text(T(L().amplitude), bx - 30, by + 2, 22, C.mute);
      const xs = [], ys = [], i0 = Math.floor(off), frac = off - i0;
      for (let n = 0; n <= 240; n++) { xs.push(bx + bw * (n - frac) / 240); ys.push(Y(env[i0 + n])); }
      g.save(); g.beginPath(); g.rect(bx, by, bw, bh + 4); g.clip(); poly(xs, ys, col, 3.5); g.restore();
      text(T(L().time) + " →", bx + bw, by + bh + 36, 22, C.mute, "right");
      text(T(L().papr) + "  " + num(DATA.env[key].papr, 1) + " dB", x + w / 2, y + h - 36, 30, C.text, "center", 700);
    });
  });
};

SCENES.result = (S) => {
  const t = S.t;
  const px = 200, py = 270, pw = 1150, ph = 500;
  const Y = (v) => py + ph * (0 - v) / 5;
  alpha(ramp(t, 0.2), () => {
    for (let v = 0; v >= -5; v--) { line(px, Y(v), px + pw, Y(v), v === 0 ? C.red : C.line, v === 0 ? 3 : 1.5, v === 0 ? [12, 10] : null); text(num(v, 0) + " dB", px - 20, Y(v) + 9, 26, C.mute, "right"); }
    text(T(L().satur), px + pw, Y(0) - 16, 28, C.red, "right", 700);
    text(T(["axis starts at −5 dB", "eksen −5 dB'den başlar"]), px, Y(0) - 16, 24, C.mute, "left");
  });
  const bars = [[-3.46, C.blueD, L().gauss, 0, S.at(1)], [-1.47, C.orangeD, L().ce, 1, S.at(1) + 1.6], [-1.14, "#0F766E", L().clip, 2, S.at(1) + 3.0]];
  bars.forEach(([v, col, lab, i, t0]) => {
    const x = px + 90 + i * 360, w = 230, k = ramp(t, t0, 1.2);
    alpha(i === 2 ? 0.55 : 1, () => {
      if (k > 0) {
        const top = Y(lerp(-5, v, k));
        box(x, top, w, Y(-5) - top, col, 8);
        alpha(ramp(t, t0 + 0.8, 0.4), () => text(num(v, 1) + " dB", x + w / 2, top + 58, 44, "#FFFFFF", "center", 700, HEAD));
      }
      fit(T(lab), x + w / 2, Y(-5) + 48, 340, 30, C.text, "center", 600);
    });
  });
  alpha(ramp(t, S.at(1) + 3.8) * 0.9, () => text(T(L().lowQ), px + 90 + 720 + 115, Y(-5) + 86, 24, C.mute, "center"));
  alpha(ramp(t, S.at(2)), () => {
    const x = px + 385;
    line(px + 320, Y(-3.46), x + 70, Y(-3.46), C.text, 2.5, [8, 8]);
    arrow(x + 4, Y(-2.46), x + 4, Y(-3.46), C.text, 3); arrow(x + 4, Y(-2.46), x + 4, Y(-1.47), C.text, 3);
    box(1430, 330, 360, 300, C.panel, 24);
    text(T(L().more), 1610, 470, 100, C.orange, "center", 700, HEAD);
    para(T(["more permitted power for constant envelope", "sabit zarfa izin verilen ek güç"]), 1610, 525, 320, 28, C.text);
  });
};

SCENES.tradeoff = (S) => {
  const t = S.t, D = TRADE;
  const px = 220, py = 222, pw = 1060, ph = 556;
  const X = (v) => px + pw * v / D.xmax, Y = (v) => py + ph * (0 - v) / (-D.ymin);
  alpha(ramp(t, 0.2), () => {
    for (let v = 0; v >= D.ymin; v -= 2) { line(px, Y(v), px + pw, Y(v), C.line, 1.5); text(num(v, 0), px - 16, Y(v) + 9, 26, C.mute, "right"); }
    for (let v = 0; v <= D.xmax + 1e-9; v += 0.5) text(num(v, 1), X(v), py + ph + 36, 26, C.mute, "center");
    text(T(L().rate), px + pw / 2, py + ph + 80, 28, C.text, "center");
    g.save(); g.translate(120, py + ph / 2); g.rotate(-Math.PI / 2); text(T(L().illum), 0, 0, 28, C.text, "center"); g.restore();
  });
  let ly = 290;
  D.curves.forEach((c) => {
    const t0 = S.at(c.cap) + c.delay;
    const k = ramp(t, t0, 2.2);
    if (k <= 0) return;
    const xmaxNow = c.x[0] + (c.x[c.x.length - 1] - c.x[0]) * k;
    const xs = [], ys = [];
    for (let i = 0; i < c.x.length; i++) {
      if (c.x[i] <= xmaxNow) { xs.push(X(c.x[i])); ys.push(Y(c.y[i])); }
      else { const f = (xmaxNow - c.x[i - 1]) / (c.x[i] - c.x[i - 1]); xs.push(X(xmaxNow)); ys.push(Y(lerp(c.y[i - 1], c.y[i], f))); break; }
    }
    g.save(); g.beginPath(); g.rect(px, py, pw, ph); g.clip(); poly(xs, ys, c.color, c.dash ? 4 : c.name === "D2" ? 11 : 6, c.dash); g.restore();
    alpha(ramp(t, t0, 0.5), () => {
      line(1330, ly - 9, 1400, ly - 9, c.color, c.dash ? 4 : 7, c.dash);
      const n = para(T(c.label), 1420, ly, 390, 28, C.text, "left");
      ly += 36 * n + 30;
    });
  });
};

SCENES.bench = (S) => {
  const t = S.t, ch = L().chain;
  const boxes = [[110, 300], [400, 300], [690, 300], [980, 300], [1270, 300], [1560, 300], [1560, 560]];
  const hot = t > S.at(2) ? [5, 6] : t > S.at(1) ? [1, 3] : [3];
  for (let i = 0; i < boxes.length - 1; i++) {
    const a = boxes[i], b = boxes[i + 1];
    const k = ramp(t, 0.5 + i * 0.35, 0.5);
    if (i < 5) {
      arrow(a[0] + 250, a[1] + 75, b[0], b[1] + 75, C.mute, 4, 14, k);
      if (t > S.at(1)) packets(a[0] + 250, a[1] + 75, b[0], b[1] + 75, C.orange, t, 1, 0.9);
    } else {
      arrow(a[0] + 125, a[1] + 150, b[0] + 125, b[1], C.mute, 4, 14, k);
      if (t > S.at(2)) packets(a[0] + 125, a[1] + 150, b[0] + 125, b[1], C.orange, t, 2, 0.9);
    }
  }
  boxes.forEach(([x, y], i) => {
    alpha(ramp(t, 0.3 + i * 0.35), () => {
      const on = hot.includes(i);
      box(x, y, 250, 150, i === 3 ? "#4A2414" : C.panel, 18, on ? C.orange : C.line, on ? 4 : 2);
      fit(T([ch[i][0], ch[i][1]]), x + 125, y + 66, 225, 32, i === 3 ? C.orange : C.text, "center", 700);
      fit(T([ch[i][2], ch[i][3]]), x + 125, y + 112, 225, 23, C.mute, "center", 500);
    });
  });
  alpha(ramp(t, S.at(1) + 0.5), () => {
    box(110, 490, 560, 62, null, 31, C.teal, 2.5);
    fit(T(L().cabled), 390, 531, 520, 28, C.teal, "center", 700);
  });
  alpha(ramp(t, S.at(2) + 0.6) * (1 - ramp(t, S.at(3) - 0.4, 0.4)), () => {
    const Sp = DATA.spectrum, row = Sp.rows[30];
    box(760, 520, 700, 340, C.panel, 18);
    text(T(L().leakQ), 790, 564, 26, C.mute);
    poly(Sp.f.map((f) => 800 + 620 * (f + 1.6) / 3.2), row.p.map((v) => 590 + 250 * (3 - Math.max(v, -55)) / 58), C.blue, 3.5);
    arrow(1560, 640, 1475, 640, C.mute, 3, 12);
  });
  const k3 = ramp(t, S.at(3));
  alpha(k3, () => {
    L().steps.forEach((s, i) => {
      const x = 110 + i * 470, y = 745;
      alpha(ramp(t, S.at(3) + 0.4 + i * 0.9), () => {
        box(x, y, 390, 112, i === 0 ? "#4A2414" : C.panel, 20, i === 0 ? C.orange : C.line, 3);
        text(T(s), x + 195, y + 70, 36, i === 0 ? C.orange : C.text, "center", 700, HEAD);
        if (i < 2) arrow(x + 395, y + 56, x + 465, y + 56, C.mute, 4);
      });
    });
  });
};

SCENES.echo = (S) => {
  const t = S.t, E = DATA.echo;
  const trace = (x, y, w, amp, arr, color, n = 240, width = 2.5) => {
    const xs = [], ys = [];
    for (let i = 0; i < n; i++) { xs.push(x + w * i / (n - 1)); ys.push(y - amp * arr[i]); }
    poly(xs, ys, color, width);
  };
  const rows = [[E.tx, C.blue, L().recorded, 0.3, 46], [E.echo, C.orange, L().weak, 2.0, 12], [E.record, C.mute, L().noisy, 3.6, 30]];
  rows.forEach(([arr, col, lab, t0, amp], i) => {
    const y = 270 + i * 120;
    alpha(ramp(t, t0) * (1 - 0.88 * ramp(t, S.at(2))), () => {
      text(T(lab), 110, y + 8, 30, col, "left", 700);
      line(640, y, 1800, y, C.line, 1.5);
      trace(640, y, 1160, amp, arr, col);
    });
  });
  alpha(ramp(t, S.at(1) - 0.2), () => {
    const px = 130, py = 640, pw = 1660, ph = 210;
    const steps = E.steps.slice(3);
    const prog = clamp((t - S.at(1)) / (S.at(2) - S.at(1) - 1.5)) * (steps.length - 1);
    const j = Math.floor(prog), jj = Math.min(j + 1, steps.length - 1), f = ease(prog - j);
    const c = steps[j].c.map((v, i) => lerp(v, steps[jj].c[i], f));
    box(px - 20, py - 40, pw + 40, ph + 90, C.panel, 20);
    text(T(L().match), px, py - 4, 26, C.mute);
    text(T(L().length).replace("{n}", steps[f > 0.5 ? jj : j].n), px + pw, py - 4, 26, C.text, "right", 700);
    const X = (i) => px + pw * i / (E.lags - 1), Y = (v) => py + ph - (ph - 24) * v;
    poly(c.map((_, i) => X(i)), c.map(Y), C.teal, 3);
    alpha(ramp(prog, 1.0, 1.0), () => {
      line(X(E.delay), py + 14, X(E.delay), py + ph, C.orange, 2.5, [8, 8]);
      text(T(L().trueDelay), X(E.delay) + 14, py + 42, 26, C.orange, "left", 700);
    });
    text(T(L().delayAxis) + " →", px + pw, py + ph + 36, 24, C.mute, "right");
  });
  alpha(ramp(t, S.at(2)), () => {
    box(650, 230, 620, 340, "#101B31", 24, C.orange, 3);
    [[L().predicted, C.blue, 0], [L().measured, C.orange, 1]].forEach(([lab, col, i]) => {
      const x = 740 + i * 250;
      box(x, 280, 190, 190, null, 16, col, 4);
      text("?", x + 95, 415, 110, col, "center", 700, HEAD);
      text(T(lab), x + 95, 532, 32, col, "center", 700);
    });
    text("↔", 960, 398, 60, C.text, "center", 700);
  });
};

SCENES.plan = (S) => {
  const t = S.t, st = L().stages;
  const cols = [C.blueD, C.blueD, C.orangeD, C.orangeD, C.panel2];
  st.forEach(([head, items], i) => {
    const x = 110 + i * 344, y = 250;
    alpha(ramp(t, 0.4 + i * 0.8), () => {
      box(x, y, 320, 90, cols[i], 16);
      fit(T(head), x + 160, y + 57, 290, 32, "#FFFFFF", "center", 700, HEAD);
      box(x, y + 106, 320, 340, C.panel, 16);
      let yy = y + 160;
      items.forEach((it) => { const n = para(T(it), x + 24, yy, 280, 28, C.text, "left"); yy += n * 36 + 24; });
      if (i < 4) arrow(x + 322, y + 45, x + 344, y + 45, C.mute, 3, 10);
    });
  });
  [[270, 0], [958, 1]].forEach(([cx, i]) => {
    alpha(ramp(t, S.at(1) + i * 1.4), () => {
      arrow(cx, 700, cx, 752, C.orange, 4);
      box(cx - 160, 756, i ? 560 : 470, 90, "#4A2414", 16, C.orange, 3);
      fit(T(L().gates[i]), cx - 160 + (i ? 280 : 235), 812, (i ? 530 : 440), 30, C.orange, "center", 700);
    });
  });
};

SCENES.summary = (S) => {
  const t = S.t;
  const cols = [C.blue, C.orange, C.teal, C.orange];
  L().points.forEach((p, i) => {
    const t0 = [S.at(0), S.at(0) + 1.8, S.at(1), S.at(2)][i];
    alpha(ramp(t, t0), () => {
      const y = 260 + i * 140;
      box(110, y, 1060, 112, C.panel, 20);
      dot(180, y + 56, 30, cols[i]); text(String(i + 1), 180, y + 69, 36, C.bg, "center", 700, HEAD);
      fit(T(p), 240, y + 68, 900, 36, C.text, "left", 600);
    });
  });
  satellite(1520, 360, 1.4, -0.08);
  cone(1500, 400, 1330, 820, 60, C.blueD, ramp(t, 0.5));
  cone(1540, 400, 1760, 640, 40, C.orangeD, ramp(t, 0.9));
  phone(1330, 830, ramp(t, 1.0));
  alpha(ramp(t, 1.2), () => targetMark(1760, 650, 1.0));
};

// ---------------------------------------------------------------- timeline
// With narration, each caption starts when its line is spoken (narr[scene] = {starts, dur} in seconds
// of the scene's audio clip, which begins LEAD seconds into the scene).
const LEAD = 0.6;
function buildTimeline(narr = {}) {
  TIMELINE = []; TOTAL = 0;
  for (const sc of window.CAPTIONS) {
    const items = [];
    const voice = narr[sc.id];
    let at = LEAD;
    for (const pair of sc.caps) {
      const len = pair[LANG].length;
      let d = Math.max(4.0, 1.2 + len / 15.5);
      if (sc.id === "title") d = 6.5;
      if (sc.id === "echo" && items.length === 1) d += 1.5;
      if (voice) {
        const i = items.length, s = voice.starts;
        at = LEAD + s[i];
        d = i + 1 < s.length ? s[i + 1] - s[i] : voice.dur - s[i] + 0.4;
      }
      items.push({ at, d, pair });
      at += d;
    }
    const dur = at + (sc.id === "summary" ? 2.0 : 0.7);
    TIMELINE.push({ sc, items, start: TOTAL, dur, voiced: !!voice });
    TOTAL += dur;
  }
}

function draw(t) {
  let e = TIMELINE[TIMELINE.length - 1];
  for (const x of TIMELINE) if (t < x.start + x.dur) { e = x; break; }
  const local = t - e.start;
  let k = 0;
  for (let i = 0; i < e.items.length; i++) if (local >= e.items[i].at) k = i;
  const S = { t: local, dur: e.dur, k, at: (i) => e.items[Math.min(i, e.items.length - 1)].at };
  g.globalAlpha = 1; g.setLineDash([]);
  g.fillStyle = C.bg; g.fillRect(0, 0, W, H);
  stars(t);
  const fade = ramp(local, 0, 0.6) * (1 - ramp(local, e.dur - 0.5, 0.5));
  g.save(); g.globalAlpha = fade;
  SCENES[e.sc.id](S, e.sc);
  if (e.sc.id !== "title") header(e.sc, 1);
  g.restore();
  const it = e.items[k];
  const ca = ramp(local, it.at, 0.35) * (1 - ramp(local, it.at + it.d - 0.25, 0.25));
  caption(it.pair[LANG], ca);
  g.fillStyle = "#1C2A47"; g.fillRect(0, 1072, W, 8);
  g.fillStyle = C.blueD; g.fillRect(0, 1072, W * t / TOTAL, 8);
}

window.init = async (data, trade, lang, narr) => {
  DATA = data; TRADE = trade; LANG = lang;
  cv = document.getElementById("c"); g = cv.getContext("2d");
  window.CAPTIONS.find((s) => s.id === "tradeoff").caps = trade.caps;
  await Promise.all(["500 40px 'Space Grotesk'", "700 40px 'Space Grotesk'", "500 40px Inter", "600 40px Inter", "700 40px Inter"]
    .map((f) => document.fonts.load(f, "Aağşıİ")));
  field = makeField();
  buildTimeline(narr);
  return {
    total: TOTAL,
    lead: LEAD,
    scenes: TIMELINE.map((e) => ({ id: e.sc.id, start: e.start, dur: e.dur, voiced: e.voiced,
      caps: e.items.map((i) => ({ from: e.start + i.at, to: e.start + i.at + i.d, text: i.pair[lang] })) })),
  };
};
window.frame = (t, q = 0.93) => { draw(t); return cv.toDataURL("image/jpeg", q); };
