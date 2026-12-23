/* Page logic of the interactive explanation: reads the embedded data, draws the figures and wires
 * the controls. The numerical functions are in models.js. */
'use strict';
(() => {
  const D = JSON.parse(document.getElementById('data').textContent);
  const M = Models;
  const $ = (id) => document.getElementById(id);
  const radio = (name) => document.querySelector(`input[name="${name}"]:checked`).value;
  const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();

  /* ---------- formatting ---------- */
  const formats = new Map();
  function num(x, d = 2) {
    if (x === null || x === undefined || !Number.isFinite(x)) return '–';
    let f = formats.get(d);
    if (!f) {
      f = new Intl.NumberFormat('tr-TR', { minimumFractionDigits: d, maximumFractionDigits: d });
      formats.set(d, f);
    }
    let out = f.format(x);
    if (/^-0([,.]0*)?$/.test(out)) out = out.slice(1);
    return out.replace('-', '−');
  }
  const signed = (x, d = 2) => (x > 0.5 * 10 ** -d ? '+' : '') + num(x, d);
  const probability = (p) => (p > 0.999 ? '≥ %99,9' : p < 0.001 ? '< %0,1' : `%${num(100 * p, p > 0.99 || p < 0.01 ? 1 : 0)}`);
  const plain = (x) => num(x, Number.isInteger(x) ? 0 : Math.abs(x * 10 - Math.round(x * 10)) < 1e-9 ? 1 : 2);

  /* ---------- DOM ---------- */
  function build(el, attrs, kids) {
    for (const [k, v] of Object.entries(attrs)) {
      if (v === null || v === undefined || v === false) continue;
      if (k === 'text') el.textContent = v;
      else el.setAttribute(k, v === true ? '' : v);
    }
    for (const c of kids.flat()) if (c !== null && c !== undefined && c !== false) el.append(c);
    return el;
  }
  const h = (tag, attrs = {}, ...kids) => build(document.createElement(tag), attrs, kids);
  const s = (tag, attrs = {}, ...kids) =>
    build(document.createElementNS('http://www.w3.org/2000/svg', tag), attrs, kids);
  const table = (head, rows, numeric = () => false) =>
    h(
      'table',
      {},
      h('thead', {}, h('tr', {}, head.map((c, i) => h('th', { scope: 'col', class: numeric(i) ? 'num' : null }, c)))),
      h(
        'tbody',
        {},
        rows.map((r) =>
          h('tr', {}, r.map((c, i) => h(i ? 'td' : 'th', { scope: i ? null : 'row', class: numeric(i) ? 'num' : null }, c)))
        )
      )
    );
  const stat = (key, value, detail) =>
    h(
      'div',
      { class: 'stat' },
      h('span', { class: 'k' }, key),
      h('span', { class: 'v' }, value),
      detail ? h('span', { class: 'd' }, detail) : null
    );
  const verdictMark = (ok, text) => h('span', { class: ok ? 'pass' : 'fail' }, text);

  /* ---------- tooltip ---------- */
  const tip = $('tip');
  function showTip(x, y, text) {
    tip.textContent = text;
    tip.hidden = false;
    const r = tip.getBoundingClientRect();
    let left = x + 14;
    let top = y + 14;
    if (left + r.width > window.innerWidth - 8) left = x - r.width - 14;
    if (top + r.height > window.innerHeight - 8) top = y - r.height - 14;
    tip.style.left = `${Math.max(8, left)}px`;
    tip.style.top = `${Math.max(8, top)}px`;
  }
  const hideTip = () => {
    tip.hidden = true;
  };
  window.addEventListener('scroll', hideTip, { passive: true });

  /* ---------- scheduling and wiring ---------- */
  const timers = {};
  function later(key, fn, ms = 30) {
    clearTimeout(timers[key]);
    timers[key] = setTimeout(fn, ms);
  }
  const listen = (ids, fn) => ids.forEach((id) => $(id).addEventListener('input', fn));
  const listenRadios = (name, fn) =>
    document.querySelectorAll(`input[name="${name}"]`).forEach((e) => e.addEventListener('input', fn));
  const redraws = [];

  /* ---------- charts (SVG) ---------- */
  function niceTicks(lo, hi, count = 6) {
    const raw = (hi - lo) / count;
    const mag = 10 ** Math.floor(Math.log10(raw));
    const norm = raw / mag;
    const step = (norm < 1.5 ? 1 : norm < 3 ? 2 : norm < 7 ? 5 : 10) * mag;
    const ticks = [];
    for (let v = Math.ceil(lo / step - 1e-9) * step; v <= hi + 1e-9 * step; v += step) {
      ticks.push(Math.abs(v) < step * 1e-6 ? 0 : v);
    }
    return { ticks, step };
  }

  function linearAxis(values, label, { pad = 0.06, include = [], count = 6, digits } = {}) {
    const all = values.concat(include).filter(Number.isFinite);
    let lo = all.length ? Math.min(...all) : 0;
    let hi = all.length ? Math.max(...all) : 1;
    if (hi - lo < 1e-9) {
      lo -= 1;
      hi += 1;
    }
    const p = (hi - lo) * pad;
    lo = include.includes(0) && lo === 0 ? 0 : lo - p;
    hi += p;
    const t = niceTicks(lo, hi, count);
    const d = digits ?? Math.max(0, Math.ceil(-Math.log10(t.step) - 1e-9));
    return { domain: [lo, hi], ticks: t.ticks, format: (v) => num(v, d), label };
  }

  function marker(kind, x, y, color, hollow) {
    const style = hollow
      ? `fill:var(--surface);stroke:${color};stroke-width:2`
      : `fill:${color};stroke:var(--surface);stroke-width:1.5`;
    if (kind === 'square') return s('rect', { x: x - 4.2, y: y - 4.2, width: 8.4, height: 8.4, style });
    if (kind === 'triangle')
      return s('path', { d: `M${x},${y - 5.8}L${x + 5.2},${y + 3.8}L${x - 5.2},${y + 3.8}Z`, style });
    if (kind === 'diamond')
      return s('path', { d: `M${x},${y - 6}L${x + 6},${y}L${x},${y + 6}L${x - 6},${y}Z`, style });
    return s('circle', { cx: x, cy: y, r: 4.3, style });
  }

  function swatch(series) {
    const g = s('svg', { width: 28, height: 14, viewBox: '0 0 28 14', 'aria-hidden': 'true' });
    if (series.line !== false) {
      g.append(
        s('line', {
          x1: 1,
          x2: 27,
          y1: 7,
          y2: 7,
          style: `stroke:${series.color};stroke-width:2;stroke-dasharray:${series.dash || 'none'}`,
        })
      );
    }
    if (series.marker && series.marker !== 'none') g.append(marker(series.marker, 14, 7, series.color, false));
    return g;
  }

  let clipCount = 0;
  /* One plot with one x and one y axis. A series is {name, color, points: [{x, y, tip, label,
   * hollow}], dash, marker, line, endLabel}. */
  function chart(box, opt) {
    const width = Math.max(260, Math.floor(box.clientWidth) || 640);
    const height = opt.height || 300;
    const m = { l: opt.left || 52, r: opt.right || 16, t: 24, b: 42 };
    const iw = width - m.l - m.r;
    const ih = height - m.t - m.b;
    const unit = (axis) => {
      const [a, b] = axis.domain || [0, 1];
      if (axis.type === 'log') return (v) => Math.log(v / a) / Math.log(b / a);
      if (axis.type === 'band') return (v) => (axis.values.indexOf(v) + 0.5) / axis.values.length;
      return (v) => (v - a) / (b - a);
    };
    const ux = unit(opt.x);
    const uy = unit(opt.y);
    const X = (v) => iw * ux(v);
    const Y = (v) => ih * (1 - uy(v));
    const svg = s('svg', { width, height, viewBox: `0 0 ${width} ${height}`, role: 'img', 'aria-label': opt.label, tabindex: 0 });
    const clip = `clip-${++clipCount}`;
    svg.append(s('defs', {}, s('clipPath', { id: clip }, s('rect', { x: -7, y: -7, width: iw + 14, height: ih + 14 }))));
    const plot = s('g', { transform: `translate(${m.l},${m.t})` });
    svg.append(plot, s('text', { class: 'axtitle', x: 2, y: 13, text: opt.y.label }));
    for (const v of opt.y.ticks) {
      plot.append(s('line', { class: 'gr', x1: 0, x2: iw, y1: Y(v), y2: Y(v) }));
      plot.append(s('text', { class: 'tick', x: -8, y: Y(v) + 4, 'text-anchor': 'end', text: opt.y.format(v) }));
    }
    for (const v of opt.x.ticks) {
      plot.append(s('line', { class: 'ax', x1: X(v), x2: X(v), y1: ih, y2: ih + 4 }));
      plot.append(s('text', { class: 'tick', x: X(v), y: ih + 17, 'text-anchor': 'middle', text: opt.x.format(v) }));
    }
    plot.append(s('line', { class: 'ax', x1: 0, x2: iw, y1: ih, y2: ih }));
    plot.append(s('text', { class: 'axtitle', x: iw / 2, y: ih + 35, 'text-anchor': 'middle', text: opt.x.label }));

    const layer = s('g', { 'clip-path': `url(#${clip})` });
    for (const line of opt.hlines || []) {
      layer.append(s('line', { class: 'ref dash', x1: 0, x2: iw, y1: Y(line.y), y2: Y(line.y) }));
      const first = line.at === 'start';
      plot.append(s('text', { class: 'dlabel', x: first ? 6 : iw - 4, y: Y(line.y) - 6, 'text-anchor': first ? 'start' : 'end', text: line.label }));
    }
    for (const line of opt.vlines || []) {
      layer.append(
        s('line', {
          x1: X(line.x),
          x2: X(line.x),
          y1: 0,
          y2: ih,
          style: `stroke:${line.color || 'var(--ink-2)'};stroke-width:1.5;stroke-dasharray:4 4`,
        })
      );
    }
    const hits = [];
    for (const series of opt.series) {
      const pts = series.points.filter((p) => Number.isFinite(p.x) && Number.isFinite(p.y));
      if (series.line !== false && pts.length > 1) {
        layer.append(
          s('path', {
            d: pts.map((p, i) => `${i ? 'L' : 'M'}${X(p.x).toFixed(1)},${Y(p.y).toFixed(1)}`).join(''),
            style: `fill:none;stroke:${series.color};stroke-width:2;stroke-linejoin:round;stroke-dasharray:${series.dash || 'none'}`,
          })
        );
      }
      pts.forEach((p, i) => {
        const px = X(p.x);
        const py = Y(p.y);
        if (series.marker && series.marker !== 'none') layer.append(marker(series.marker, px, py, series.color, p.hollow));
        if (p.label) plot.append(s('text', { class: 'dlabel', x: px + 8, y: py - 8, text: p.label }));
        if (series.endLabel && i === pts.length - 1) {
          plot.append(s('text', { class: 'tick', x: Math.min(px + 4, iw + m.r - 2), y: py + 4, text: series.endLabel }));
        }
        hits.push({ px, py, p, series });
      });
    }
    const ring = s('circle', { r: 7.5, style: 'fill:none;stroke:var(--ink);stroke-width:1.5;display:none' });
    const cross = s('line', { y1: 0, y2: ih, class: 'ref', style: 'display:none;stroke-width:1' });
    const over = s('rect', { x: 0, y: 0, width: iw, height: ih, style: 'fill:transparent' });
    plot.append(layer, cross, ring, over);

    const off = () => {
      ring.style.display = 'none';
      cross.style.display = 'none';
      hideTip();
    };
    const at = (hit, cx, cy) => {
      ring.setAttribute('cx', hit.px);
      ring.setAttribute('cy', hit.py);
      ring.style.display = '';
      showTip(cx, cy, hit.p.tip || `${hit.series.name}\n${opt.x.format(hit.p.x)} · ${opt.y.format(hit.p.y)}`);
    };
    over.addEventListener('pointermove', (ev) => {
      const r = svg.getBoundingClientRect();
      const mx = ((ev.clientX - r.left) * width) / r.width - m.l;
      const my = ((ev.clientY - r.top) * height) / r.height - m.t;
      if (opt.crosshair) {
        const lines = [];
        for (const series of opt.series) {
          let best = null;
          for (const q of hits) {
            if (q.series === series && (!best || Math.abs(q.px - mx) < Math.abs(best.px - mx))) best = q;
          }
          if (best && Math.abs(best.px - mx) < 24) lines.push(best.p.tip);
        }
        cross.setAttribute('x1', mx);
        cross.setAttribute('x2', mx);
        cross.style.display = '';
        if (lines.length) showTip(ev.clientX, ev.clientY, lines.join('\n'));
        else hideTip();
        return;
      }
      let best = null;
      let dist = 34;
      for (const q of hits) {
        const d = Math.hypot(q.px - mx, q.py - my);
        if (d < dist) {
          dist = d;
          best = q;
        }
      }
      if (best) at(best, ev.clientX, ev.clientY);
      else off();
    });
    over.addEventListener('pointerleave', off);
    let index = -1;
    svg.addEventListener('keydown', (ev) => {
      const step = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[ev.key];
      if (!step || !hits.length) return;
      ev.preventDefault();
      index = (index + step + hits.length) % hits.length;
      const r = svg.getBoundingClientRect();
      at(hits[index], r.left + m.l + hits[index].px, r.top + m.t + hits[index].py);
    });
    svg.addEventListener('blur', off);

    const legend = opt.legend === false
      ? null
      : h('div', { class: 'legend' }, opt.series.filter((x) => x.legend !== false).map((x) => h('span', {}, swatch(x), x.name)));
    box.replaceChildren(...[legend, svg].filter(Boolean));
  }

  /* horizontal dot plot: one row for each entry {name, value, color, note} */
  function dotPlot(box, { rows, domain, label, ariaLabel }) {
    const width = Math.max(260, Math.floor(box.clientWidth) || 640);
    const narrow = width < 520;
    const left = narrow ? 10 : 190;
    const rowH = narrow ? 58 : 36;
    const right = 16;
    const words = narrow ? label.split(' (') : [label];
    const titles = words.map((w, i) => (i ? `(${w}` : w));
    const foot = 40 + 14 * (titles.length - 1);
    const height = rows.length * rowH + foot;
    const X = (v) => left + ((v - domain[0]) / (domain[1] - domain[0])) * (width - left - right);
    const svg = s('svg', { width, height, viewBox: `0 0 ${width} ${height}`, role: 'img', 'aria-label': ariaLabel });
    const { ticks, step } = niceTicks(domain[0], domain[1], narrow ? 4 : 8);
    const digits = Math.max(0, Math.ceil(-Math.log10(step) - 1e-9));
    for (const v of ticks) {
      svg.append(s('line', { class: 'gr', x1: X(v), x2: X(v), y1: 0, y2: height - foot + 6 }));
      svg.append(s('text', { class: 'tick', x: X(v), y: height - foot + 20, 'text-anchor': 'middle', text: num(v, digits) }));
    }
    titles.forEach((text, i) => {
      const y = height - foot + 36 + 14 * i;
      svg.append(s('text', { class: 'axtitle', x: (left + width - right) / 2, y, 'text-anchor': 'middle', text }));
    });
    rows.forEach((row, i) => {
      const y = i * rowH + (narrow ? 45 : rowH / 2);
      svg.append(
        s('text', { class: 'dlabel', x: narrow ? left : left - 10, y: narrow ? i * rowH + 15 : y + 4, 'text-anchor': narrow ? 'start' : 'end', text: row.name })
      );
      svg.append(s('line', { class: 'gr', x1: left, x2: width - right, y1: y, y2: y }));
      if (!Number.isFinite(row.value)) {
        svg.append(s('text', { class: 'tick', x: left + 6, y: y - 6, text: row.note || '–' }));
        return;
      }
      const x = X(Math.min(domain[1], Math.max(domain[0], row.value)));
      svg.append(marker(row.marker || 'circle', x, y, row.color, false));
      const text = `${num(row.value)} dB${row.note ? ` · ${row.note}` : ''}`;
      const flip = !narrow && x > left + (width - left - right) * 0.55;
      const at = narrow
        ? { x: left, y: i * rowH + 31, 'text-anchor': 'start' }
        : { x: flip ? x - 10 : x + 10, y: y - 6, 'text-anchor': flip ? 'end' : 'start' };
      svg.append(s('text', { class: 'tick', ...at, text }));
    });
    box.replaceChildren(svg);
  }

  /* ---------- canvas helpers ---------- */
  function setupCanvas(cv, height) {
    const width = Math.max(160, Math.floor(cv.parentElement.clientWidth));
    const dpr = window.devicePixelRatio || 1;
    cv.style.height = `${height}px`;
    cv.width = Math.round(width * dpr);
    cv.height = Math.round(height * dpr);
    const c = cv.getContext('2d');
    c.setTransform(dpr, 0, 0, dpr, 0, 0);
    c.clearRect(0, 0, width, height);
    c.font = '11px system-ui, sans-serif';
    return { c, width, height };
  }
  function frame(c, box, xs, ys, fx, fy) {
    c.lineWidth = 1;
    c.strokeStyle = css('--grid');
    c.fillStyle = css('--ink-2');
    c.textAlign = 'center';
    for (const v of xs) {
      const x = fx(v);
      c.beginPath();
      c.moveTo(x, box.y);
      c.lineTo(x, box.y + box.h);
      c.stroke();
      c.fillText(plain(v), x, box.y + box.h + 13);
    }
    c.textAlign = 'right';
    for (const v of ys) {
      const y = fy(v);
      c.beginPath();
      c.moveTo(box.x, y);
      c.lineTo(box.x + box.w, y);
      c.stroke();
      c.fillText(plain(v), box.x - 5, y + 4);
    }
    c.strokeStyle = css('--axis');
    c.beginPath();
    c.moveTo(box.x, box.y + box.h);
    c.lineTo(box.x + box.w, box.y + box.h);
    c.stroke();
  }
  function path(c, pts, color, width = 2, dash = []) {
    c.save();
    c.strokeStyle = color;
    c.lineWidth = width;
    c.setLineDash(dash);
    c.lineJoin = 'round';
    c.beginPath();
    pts.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y)));
    c.stroke();
    c.restore();
  }

  /* ================= header line: the emission mask ================= */
  function maskLine() {
    let d = '';
    for (let i = 0; i <= 500; i++) {
      const f = -2.75 + (5.5 * i) / 500; // channel widths from the centre
      const off = Math.abs(f) - 0.5;
      const level = off > 0 ? 3 + 40 * Math.log10(2 * Math.min(off, 2) + 1) : 0;
      d += `${i ? 'L' : 'M'}${i * 2},${(5 + (level / 32) * 39).toFixed(1)}`;
    }
    $('maskpath').setAttribute('d', d);
    const dots = document.querySelector('.diagram .dots');
    for (let i = 0; i < 8; i++) {
      for (let j = 0; j < 8; j++) dots.append(s('circle', { cx: 498.5 + 9 * i, cy: 68 + 8.6 * j, r: 2 }));
    }
  }

  /* ================= hero: one limit, two signals ================= */
  function permitted(curve, key, limit) {
    const { out } = curve;
    const aclr = curve.aclr[key];
    if (aclr[0] < limit) return { value: NaN, capped: false };
    for (let i = 1; i < out.length; i++) {
      if (aclr[i] < limit) {
        const t = (aclr[i - 1] - limit) / (aclr[i - 1] - aclr[i]);
        return { value: out[i - 1] + t * (out[i] - out[i - 1]), capped: false };
      }
    }
    return { value: out[out.length - 1], capped: true };
  }
  function hero() {
    const limit = Number($('hero-limit').value);
    const key = radio('hero-def');
    $('hero-limit-out').textContent = `${plain(limit)} dB`;
    const kinds = [
      { id: 'gaussian', name: 'Gauss benzeri sinyal', color: 'var(--blue)' },
      { id: 'ce', name: 'Sabit zarflı sinyal', color: 'var(--aqua)' },
    ];
    const best = kinds.map((k) => permitted(D.hero.curves[k.id], key, limit));
    const series = kinds.map((k) => {
      const curve = D.hero.curves[k.id];
      return {
        name: k.name,
        color: k.color,
        marker: 'none',
        points: curve.out.map((x, i) => ({
          x,
          y: curve.aclr[key][i],
          tip: `${k.name}: çıkış ${num(x, 1)} dB, ACLR ${num(curve.aclr[key][i], 1)} dB`,
        })),
      };
    });
    const narrow = $('hero-plot').clientWidth < 500;
    chart($('hero-plot'), {
      label: 'Çıkış gücüne karşı sızıntı oranı, Gauss ve sabit zarflı sinyal',
      height: 320,
      crosshair: true,
      x: { domain: [-9.5, 0], ticks: narrow ? [-8, -6, -4, -2, 0] : [-9, -8, -7, -6, -5, -4, -3, -2, -1, 0], format: (v) => num(v, 0), label: 'Ortalama çıkış gücü, doyuma göre [dB]' },
      y: { domain: [12, 42], ticks: [15, 20, 25, 30, 35, 40], format: (v) => num(v, 0), label: 'Sızıntı oranı ACLR [dB] (büyük = temiz)' },
      hlines: [{ y: limit, label: `sınır ${plain(limit)} dB`, at: 'start' }],
      vlines: best.map((b, i) => ({ x: b.value, color: kinds[i].color })).filter((v) => Number.isFinite(v.x)),
      series,
    });
    const value = (b) => (Number.isFinite(b.value) ? `${b.capped ? '≥ ' : ''}${num(b.value)} dB` : 'tutulamıyor');
    const both = best.every((b) => Number.isFinite(b.value) && !b.capped);
    $('hero-stats').replaceChildren(
      stat('Gauss benzeri: izinli çıkış', value(best[0]), 'doyum gücüne göre'),
      stat('Sabit zarflı: izinli çıkış', value(best[1]), 'doyum gücüne göre'),
      stat('Sabit zarfın fazlası', both ? `${signed(best[1].value - best[0].value)} dB` : '–', both ? 'aynı sınırda daha fazla güç' : 'bu sınır eğrilerin birine değmiyor')
    );
  }

  /* ================= audit: what the headline depended on ================= */
  function audit() {
    const data = [
      [1, 192, '192×'],
      [10, 19, '19×'],
      [100, 2.3, '2,3×'],
      [1000, 1, '≈1×'],
    ];
    chart($('audit-plot'), {
      label: 'Efemeris hatasının etkisi, Doppler gürültüsü büyüdükçe 192 kattan 1 kata iner',
      height: 220,
      legend: false,
      right: 44,
      x: { type: 'log', domain: [0.7, 1500], ticks: [1, 10, 100, 1000], format: (v) => num(v, 0), label: 'Varsayılan Doppler gürültüsü [Hz]' },
      y: { type: 'log', domain: [0.6, 500], ticks: [1, 10, 100], format: (v) => num(v, 0), label: 'Hata oranı (kat)' },
      series: [
        {
          name: 'oran',
          color: 'var(--blue)',
          marker: 'circle',
          points: data.map(([x, y, label]) => ({ x, y, label, tip: `${num(x, 0)} Hz: ${label}` })),
        },
      ],
    });
  }

  /* ================= C1: unknowns added stage by stage ================= */
  const STAGES = [
    { added: [], note: 'Yalnız terminal bilinmeyenleri; yörünge kusursuz bilinir. Karşılaştırmanın referansı.' },
    { added: ['δa'], note: 'Her uydunun sabit bir yörünge-boyu kayması olur. H1 buradan sınanmaya başlar.' },
    { added: ['δ̇a'], note: 'Yörünge-boyu hata zamanla büyür (yayımlanan efemerisin yaşlanması).' },
    { added: ['δr', 'δc'], note: 'Radyal ve çapraz hata eklenir. Asgari tez burada biter (N0–N3; H1 ve H4).' },
    { added: ['b_k'], note: 'Uydu başına zaman artığı. H3: gecikmede radyal hatadan ayrışır mı? (isteğe bağlı)' },
    { added: ['d_k'], note: 'Uydu başına frekans artığı. H2: kısa pencerede yörünge-boyu hatadan ayrılabilir mi? (isteğe bağlı)' },
  ];
  function fimPicture(nk, K) {
    const size = 232;
    const total = 5 + nk * K;
    const u = size / total;
    const svg = s('svg', { width: size, height: size, viewBox: `0 0 ${size} ${size}`, class: 'fim', role: 'img', 'aria-label': `Bilgi matrisi: ${total} bilinmeyen` });
    const rect = (x, y, w, hh, cls) => svg.append(s('rect', { x: x * u, y: y * u, width: w * u, height: hh * u, class: cls }));
    rect(0, 0, total, total, 'z');
    rect(0, 0, 5, 5, 't');
    for (let k = 0; k < K && nk > 0; k++) {
      const at = 5 + k * nk;
      rect(at, at, nk, nk, 'n');
      rect(at, 0, nk, 5, 'x');
      rect(0, at, 5, nk, 'x');
    }
    return svg;
  }
  function stages() {
    const stage = Number(radio('stage'));
    const K = Number($('stage-k').value);
    $('stage-k-out').textContent = K;
    const all = ['δa', 'δ̇a', 'δr', 'δc', 'b_k', 'd_k'];
    const before = STAGES.slice(0, stage).flatMap((x) => x.added);
    const now = STAGES[stage].added;
    const perSat = before.length + now.length;
    const chips = h('div', { class: 'stage-chips' }, ['konum p (3)', 'saat sapması b₀', 'saat sürüklenmesi d'].map((t) => h('span', {}, t)));
    const sats = h(
      'div',
      { class: 'stage-chips' },
      all.map((p) => h('span', { class: now.includes(p) ? 'new' : before.includes(p) ? '' : 'off' }, p))
    );
    $('stage-body').replaceChildren(
      h(
        'div',
        { class: 'cols' },
        h(
          'div',
          {},
          h('h4', {}, 'Terminal (ilgilenilen)'),
          chips,
          h('h4', {}, 'Her uydu için (rahatsızlık parametreleri)'),
          sats,
          h('p', {}, STAGES[stage].note),
          h(
            'div',
            { class: 'stats' },
            stat('Bilinmeyen sayısı', num(5 + perSat * K, 0), `5 terminal + ${perSat} × ${K} uydu`)
          )
        ),
        h(
          'div',
          {},
          h('h4', {}, 'Bilgi matrisinin yapısı'),
          fimPicture(perSat, K),
          h('p', { class: 'note' }, 'Mavi: terminal bloğu. Turuncu: uydu blokları. Gri: ikisi arasındaki bağ. Bu modelde bir uydunun hatası yalnız kendi ölçümlerinde göründüğü için uydu blokları birbirine bağlı değil; hepsi terminal bloğu üzerinden etkileşir.')
        )
      )
    );
  }

  /* ================= C1: baseline figures ================= */
  function c1Charts() {
    const kind = radio('c1-meas');
    const matched = D.c1.c.filter((r) => r.kind === kind);
    chart($('c1-crb-plot'), {
      label: 'Konum hatası ve Cramér-Rao sınırı, gözlem penceresine göre',
      height: 260,
      x: { type: 'log', domain: [7, 440], ticks: [10, 60, 300], format: (v) => `${num(v, 0)} s`, label: 'Gözlem penceresi' },
      y: { type: 'log', domain: [0.1, 2], ticks: [0.1, 0.2, 0.5, 1, 2], format: (v) => num(v, 1), label: 'Hata [m]' },
      series: [
        { name: 'Sınır (CRB)', color: 'var(--neutral)', dash: '6 4', marker: 'none', points: matched.map((r) => ({ x: r.window, y: r.crb, tip: `Sınır, ${r.window} s: ${num(r.crb, 3)} m` })) },
        { name: 'Monte Carlo RMSE', color: 'var(--blue)', marker: 'circle', line: false, points: matched.map((r) => ({ x: r.window, y: r.rmse, tip: `RMSE, ${r.window} s: ${num(r.rmse, 3)} m\nSınır: ${num(r.crb, 3)} m` })) },
      ],
    });
    const blind = D.c1.e.filter((r) => r.kind === kind && r.window === 60 && r.sf === 1).sort((a, b) => a.eph - b.eph);
    chart($('c1-blind-plot'), {
      label: 'Efemerise kör kestiricinin hatası yörünge hatasıyla birlikte büyür',
      height: 260,
      x: { type: 'log', domain: [7, 1400], ticks: [10, 100, 1000], format: (v) => `${num(v, 0)} m`, label: 'Yörünge hatası (standart sapma)' },
      y: { type: 'log', domain: [0.1, 2000], ticks: [0.1, 1, 10, 100, 1000], format: (v) => num(v, v < 1 ? 1 : 0), label: 'Hata [m]' },
      series: [
        { name: 'Kusursuz efemeris sınırı', color: 'var(--neutral)', dash: '2 4', marker: 'none', points: blind.map((r) => ({ x: r.eph, y: r.crb0, tip: `Kusursuz efemeris: ${num(r.crb0, 3)} m` })) },
        { name: 'Uyumsuzluk öngörüsü', color: 'var(--neutral)', dash: '8 4', marker: 'none', points: blind.map((r) => ({ x: r.eph, y: r.mismatch, tip: `Öngörü: ${num(r.mismatch, 1)} m` })) },
        { name: 'Kör kestirici (RMSE)', color: 'var(--blue)', marker: 'circle', line: false, points: blind.map((r) => ({ x: r.eph, y: r.rmse, tip: `σ = ${num(r.eph, 0)} m\nRMSE ${num(r.rmse, 1)} m, öngörü ${num(r.mismatch, 1)} m\nkusursuz efemeris ${num(r.crb0, 2)} m` })) },
      ],
    });
  }

  /* ================= C1: H4 trial ================= */
  const H4_ROWS = ['Konum hatası', 'Uplink gecikme hatası (öz konumlayan terminal)', 'Aynı hata, konum bilinseydi', 'Saat kestirim hatası', 'Uydurma sonrası artık'];
  // docs/danisman/h4_mekanizma_ciktisi.txt: 18 satellites, 100 m, RMS over 2000 geometries [m]
  const H4_PYTHON = {
    20: [[100, 0, 57.67, 0, 0], [0, 100, 100, 100, 0], [0, 0, 0, 0, 0], [86.37, 64.87, 27.31, 49.25, 28.92]],
    10: [[100, 0, 57.6, 0, 0], [0, 100, 100, 100, 0], [0, 0, 0, 0, 0], [84.76, 52.41, 36.03, 35.12, 32.95]],
  };
  const H4_TEXT = [
    'Bütün uydular aynı vektör kadar kaydığında terminalin konumu da o kadar kayar ve ikisi gecikme hesabında birbirini götürür: H4 bu durumda tam tutar. Konumunu başka yoldan bilen terminal ise aynı hatayı görür.',
    'Bütün mesafelere eklenen aynı miktar saat kestirimine yazılır: konum bozulmaz ama uplink gecikmesi tam o kadar yanlıştır. H4 bu durumda tutmaz.',
    'Ortak zaman ofseti alıcının saat bilinmeyenine tümüyle karışır: ne konum ne gecikme etkilenir.',
    'Hatalar uydudan uyduya bağımsız olunca bir kısmı birbirini götürür, bir kısmı götürmez: gecikme hatası çoğu zaman konum hatasından küçük ama sıfır değil.',
  ];
  let h4Seed = 7;
  let h4Cache = null;
  function h4Options() {
    return { mode: Number($('h4-mode').value), maskDeg: Number($('h4-mask').value), K: Number($('h4-k').value), err: Number($('h4-err').value), H: 550e3 };
  }
  function h4Sky(one, opts) {
    const box = $('h4-sky');
    const size = Math.min(300, Math.max(220, box.clientWidth || 280));
    const c = size / 2;
    const R = c - 16;
    const svg = s('svg', { width: size, height: size, viewBox: `0 0 ${size} ${size}`, role: 'img', 'aria-label': `${opts.K} uydunun gökyüzündeki yeri ve yörünge hatalarının yönü` });
    svg.style.margin = '0 auto';
    const ring = (el, dash) =>
      svg.append(s('circle', { cx: c, cy: c, r: (R * (90 - el)) / 90, style: `fill:none;stroke:var(--axis);stroke-dasharray:${dash || 'none'}` }));
    ring(0);
    ring(30, '2 4');
    ring(60, '2 4');
    ring(opts.maskDeg, '6 4');
    svg.append(s('text', { class: 'tick', x: c, y: 12, 'text-anchor': 'middle', text: 'ufuk' }));
    svg.append(s('circle', { cx: c, cy: c, r: 2.5, style: 'fill:var(--ink)' }));
    const { geo, errors, serving } = one;
    const horizontal = errors.map((e) => Math.hypot(e[0], e[1]));
    const biggest = Math.max(...horizontal, 1e-9);
    geo.sats.forEach((sat, i) => {
      const d = [sat[0] - geo.user[0], sat[1] - geo.user[1], sat[2] - geo.user[2]];
      const elevation = (Math.asin(d[2] / Math.hypot(...d)) * 180) / Math.PI;
      const az = Math.atan2(d[1], d[0]);
      const r = (R * (90 - elevation)) / 90;
      const x = c + r * Math.cos(az);
      const y = c - r * Math.sin(az);
      if (horizontal[i] > 0.02 * biggest && opts.mode !== 2) {
        const dx = (22 * errors[i][0]) / biggest;
        const dy = (-22 * errors[i][1]) / biggest;
        const a = Math.atan2(dy, dx);
        svg.append(
          s('path', {
            d: `M${x},${y}l${dx},${dy}m0,0l${-6 * Math.cos(a - 0.5)},${-6 * Math.sin(a - 0.5)}m${6 * Math.cos(a - 0.5)},${6 * Math.sin(a - 0.5)}l${-6 * Math.cos(a + 0.5)},${-6 * Math.sin(a + 0.5)}`,
            style: 'fill:none;stroke:var(--orange);stroke-width:1.5',
          })
        );
      }
      svg.append(
        s('circle', { cx: x, cy: y, r: i === serving ? 6 : 4.5, style: i === serving ? 'fill:var(--blue);stroke:var(--surface);stroke-width:1.5' : 'fill:var(--surface);stroke:var(--blue);stroke-width:2' })
      );
    });
    box.replaceChildren(svg);
  }
  function h4Show() {
    const opts = h4Options();
    const one = M.h4Trial(M.rng(h4Seed), opts);
    h4Sky(one, opts);
    const { rms, failed } = h4Cache;
    const python = opts.K === 18 && opts.err === 100 && H4_PYTHON[opts.maskDeg] ? H4_PYTHON[opts.maskDeg][opts.mode] : null;
    const head = ['Büyüklük', 'Bu geometri [m]', '2000 geometri, RMS [m]'];
    if (python) head.push('Depodaki Python [m]');
    $('h4-table').replaceChildren(
      table(
        head,
        H4_ROWS.map((name, i) => {
          const row = [name, num(one.values[i], 1), num(rms[i], 1)];
          if (python) row.push(num(python[i], 1));
          return row;
        }),
        (i) => i > 0
      )
    );
    const ratio = rms[0] > 0.5 ? ` Bu ayarda uplink gecikme hatası konum hatasının %${num((100 * rms[1]) / rms[0], 0)} kadarı.` : '';
    $('h4-note').textContent = H4_TEXT[opts.mode] + ratio + (failed ? ` (${failed} koşu yakınsamadı.)` : '');
  }
  function h4(recompute = true) {
    const opts = h4Options();
    $('h4-k-out').textContent = opts.K;
    $('h4-err-out').textContent = `${num(opts.err, 0)} m`;
    if (recompute) h4Cache = M.h4Run(opts, 2000);
    h4Show();
  }

  /* ================= amplifier laboratory ================= */
  const SATURATION = (v) => (v === 'inf' ? Infinity : Number(v));
  const RULES = {
    S: { aclr: 24, mask: 3, occupancy: 19.08 / 20, name: 'S bandı' },
    Ku: { aclr: 16, mask: 3, occupancy: 98.28 / 100, name: 'Ku bandı' },
    bench: { aclr: 24, mask: null, occupancy: 1.0, name: 'Tezgâh tanımı' },
  };
  const RULE_NAME = { aclr: 'sızıntı', mask: 'maske', evm: 'EVM', 'drive cap': 'sürüş tavanı', none: 'hiçbir sürüşte tutmuyor' };
  const SIGNAL_COLOR = { gaussian: '--blue', ce: '--aqua', clipped: '--blue', qpsk: '--blue' };
  const streams = new Map();
  function stream(kind, clipDb = 0) {
    const key = `${kind}|${kind === 'clipped' ? clipDb : ''}`;
    if (!streams.has(key)) streams.set(key, M.makeStream(kind, { n: 8192, seed: 1, clipDb }));
    return streams.get(key);
  }
  const drives = new Map();
  function driveLimit(kind, clipDb, sat, rulesKey, evm) {
    const key = [kind, kind === 'clipped' ? clipDb : '', sat, rulesKey, evm].join('|');
    if (!drives.has(key)) {
      const limit = { ...RULES[rulesKey], evm: evm ? 0.175 : null };
      const st = stream(kind, clipDb);
      const found = M.compliantDrive(st, sat, limit);
      const out = Number.isFinite(found.driveDb) ? M.measure(st, found.driveDb, sat, limit).outDb : NaN;
      drives.set(key, { ...found, outDb: out });
    }
    return drives.get(key);
  }
  const labState = { m: null, st: null, sat: 2, limit: null };
  function labOptions() {
    return {
      sat: SATURATION($('lab-amp').value),
      kind: $('lab-signal').value,
      clip: Number($('lab-clip').value),
      rules: $('lab-rules').value,
      evm: $('lab-evm').checked,
      drive: Number($('lab-drive').value),
    };
  }
  function labMeasure() {
    const o = labOptions();
    $('lab-clip').disabled = false;
    $('lab-clip-out').textContent = `${signed(o.clip, 0)} dB`;
    $('lab-drive-out').textContent = `${signed(o.drive, 2)} dB`;
    const limit = { ...RULES[o.rules], evm: o.evm ? 0.175 : null };
    const st = stream(o.kind, o.clip);
    const m = M.measure(st, o.drive, o.sat, limit);
    Object.assign(labState, { m, st, sat: o.sat, limit, kind: o.kind, drive: o.drive });
    const items = [
      stat('Çıkış gücü', `${num(m.outDb)} dB`, 'doyum gücüne göre'),
      stat('Sızıntı oranı (ACLR)', `${num(m.aclr, 1)} dB`, verdictMark(m.aclr >= limit.aclr, `sınır ≥ ${limit.aclr} dB`)),
    ];
    if (limit.mask !== null) items.push(stat('Maske payı', `${signed(m.mask.margin, 1)} dB`, verdictMark(m.mask.margin >= 0, m.mask.margin >= 0 ? 'maskenin altında' : 'maskeyi aşıyor')));
    items.push(
      stat('Bant içi EVM', `%${num(100 * m.evm.value, 1)}`, o.evm ? verdictMark(m.evm.value <= 0.175, 'sınır ≤ %17,5') : 'kural olarak seçili değil'),
      stat('DC yükü (B sınıfı)', num(m.dcLoad, 2), 'doyumda sabit zarf = 1'),
      stat('Giriş PAPR', `${num(m.paprDb, 1)} dB`, 'tepe / ortalama güç')
    );
    $('lab-stats').replaceChildren(...items);
    labDraw();
  }
  function labDraw() {
    const { m, st, sat, limit, kind, drive } = labState;
    if (!m) return;
    const color = css(SIGNAL_COLOR[kind]);
    /* AM/AM and the distribution of the input amplitude */
    {
      const { c, width, height } = setupCanvas($('lab-amam'), 240);
      const box = { x: 30, y: 8, w: width - 40, h: height - 40 };
      const fx = (v) => box.x + (v / 2.5) * box.w;
      const fy = (v) => box.y + box.h - (v / 1.2) * box.h;
      frame(c, box, [0, 0.5, 1, 1.5, 2, 2.5], [0, 0.5, 1], fx, fy);
      const amp = Math.sqrt(M.undB(drive));
      const bins = new Float64Array(60);
      for (let i = 0; i < st.x.re.length; i++) {
        const r = amp * Math.hypot(st.x.re[i], st.x.im[i]);
        const b = Math.floor((r / 2.5) * 60);
        if (b >= 0 && b < 60) bins[b]++;
      }
      const top = Math.max(...bins);
      c.save();
      c.globalAlpha = 0.28;
      c.fillStyle = color;
      bins.forEach((v, b) => {
        const hh = (v / top) * box.h * 0.45;
        c.fillRect(fx((b * 2.5) / 60), box.y + box.h - hh, box.w / 60 - 0.5, hh);
      });
      c.restore();
      path(c, [[fx(0), fy(0)], [fx(1.2), fy(1.2)]], css('--ink-2'), 1, [4, 4]);
      const curve = [];
      for (let i = 0; i <= 200; i++) {
        const r = (2.5 * i) / 200;
        curve.push([fx(r), fy(M.gain(r * r, sat) * r)]);
      }
      path(c, curve, css('--ink'), 2.5);
      path(c, [[fx(amp), box.y], [fx(amp), box.y + box.h]], color, 1.5, [2, 3]);
      c.fillStyle = css('--ink-2');
      c.textAlign = amp > 1.7 ? 'right' : 'left';
      c.fillText('ortalama sürüş', fx(amp) + (amp > 1.7 ? -4 : 4), box.y + 10);
      c.textAlign = 'right';
      c.fillText('giriş genliği', box.x + box.w, height - 4);
    }
    /* spectrum, mask and adjacent channels */
    {
      const { c, width, height } = setupCanvas($('lab-psd'), 240);
      const box = { x: 30, y: 8, w: width - 40, h: height - 40 };
      const fx = (v) => box.x + ((v + 2.5) / 5) * box.w;
      const fy = (v) => box.y + ((5 - Math.max(-60, Math.min(5, v))) / 65) * box.h;
      const bw = (1 + st.beta) / limit.occupancy;
      c.save();
      c.fillStyle = css('--neutral');
      c.globalAlpha = 0.14;
      for (const centre of [-1, 1]) c.fillRect(fx(centre - limit.occupancy / 2), box.y, fx(limit.occupancy) - fx(0), box.h);
      c.restore();
      frame(c, box, [-2, -1, 0, 1, 2], [0, -20, -40, -60], fx, fy);
      const p = m.spectrum.p;
      const n = p.length;
      let total = 0;
      for (const v of p) total += v;
      const reference = total / ((bw * n) / st.sps);
      const step = 0.025;
      const count = Math.round(5 / step);
      const sum = new Float64Array(count);
      const hits = new Float64Array(count);
      for (let k = 0; k < n; k++) {
        const i = Math.floor((M.freq(k, n, st.sps) / bw + 2.5) / step);
        if (i >= 0 && i < count) {
          sum[i] += p[k];
          hits[i]++;
        }
      }
      const pts = [];
      for (let i = 0; i < count; i++) {
        if (hits[i]) pts.push([fx(-2.5 + step * (i + 0.5)), fy(M.dB(Math.max(sum[i] / hits[i], 1e-30) / reference))]);
      }
      path(c, pts, color, 1.6);
      if (limit.mask !== null) {
        for (const sign of [1, -1]) {
          const mask = [];
          for (let i = 0; i <= 100; i++) {
            const off = 0.02 * i;
            mask.push([fx(sign * (0.5 + off)), fy(-(limit.mask + 40 * Math.log10(2 * off + 1)))]);
          }
          path(c, mask, css('--critical'), 1.8);
        }
      }
      c.fillStyle = css('--ink-2');
      c.textAlign = 'center';
      c.fillText('komşu', fx(-1), box.y + box.h - 6);
      c.fillText('komşu', fx(1), box.y + box.h - 6);
      c.textAlign = 'right';
      c.fillText('frekans / kanal genişliği', box.x + box.w, height - 4);
      c.textAlign = 'left';
      c.fillText('dB', 4, box.y + 10);
    }
    /* constellation after the matched filter */
    {
      const { c, width, height } = setupCanvas($('lab-const'), 240);
      const side = Math.min(width, height - 16);
      const ox = (width - side) / 2;
      const f = (v) => ox + ((v + 2.2) / 4.4) * side;
      const g = (v) => side - ((v + 2.2) / 4.4) * side;
      c.strokeStyle = css('--grid');
      c.strokeRect(ox + 0.5, 0.5, side - 1, side - 1);
      path(c, [[f(0), 0], [f(0), side]], css('--grid'), 1);
      path(c, [[ox, g(0)], [ox + side, g(0)]], css('--grid'), 1);
      const { gr, gi } = m.evm;
      const g2 = gr * gr + gi * gi;
      c.save();
      c.fillStyle = color;
      c.globalAlpha = 0.45;
      for (let i = 0; i < 1500; i++) {
        const re = (m.matched.re[i] * gr + m.matched.im[i] * gi) / g2;
        const im = (m.matched.im[i] * gr - m.matched.re[i] * gi) / g2;
        c.fillRect(f(re) - 1, g(im) - 1, 2, 2);
      }
      c.restore();
      c.strokeStyle = css('--ink');
      c.lineWidth = 1.5;
      if (kind === 'qpsk') {
        for (const x of [-Math.SQRT1_2, Math.SQRT1_2]) {
          for (const y of [-Math.SQRT1_2, Math.SQRT1_2]) {
            c.beginPath();
            c.arc(f(x), g(y), 4, 0, 2 * Math.PI);
            c.stroke();
          }
        }
      }
      if (kind === 'ce') {
        c.beginPath();
        c.arc(f(0), g(0), (side / 4.4) * 1, 0, 2 * Math.PI);
        c.stroke();
      }
      c.fillStyle = css('--ink-2');
      c.textAlign = 'center';
      c.fillText('ortak kazanç ve faz giderildi', width / 2, height - 3);
    }
  }
  let compareJob = 0;
  function labCompare() {
    const o = labOptions();
    const job = ++compareJob;
    const list = [
      { kind: 'gaussian', name: 'Gauss benzeri', color: 'var(--blue)', marker: 'circle' },
      { kind: 'ce', name: 'Sabit zarflı', color: 'var(--aqua)', marker: 'triangle' },
      { kind: 'clipped', name: `Kırpılmış Gauss (${signed(o.clip, 0)} dB)`, color: 'var(--blue)', marker: 'diamond' },
    ];
    const box = $('lab-compare');
    if (!box.firstChild) box.textContent = 'Hesaplanıyor…';
    $('lab-compare-note').textContent = 'Hesaplanıyor…';
    const rows = [];
    const step = (i) => {
      if (job !== compareJob) return;
      if (i < list.length) {
        const item = list[i];
        const found = driveLimit(item.kind, o.clip, o.sat, o.rules, o.evm);
        rows.push({ name: item.name, color: item.color, marker: item.marker, value: found.outDb, note: found.binding === 'none' ? RULE_NAME.none : `bağlayan: ${RULE_NAME[found.binding]}` });
        setTimeout(() => step(i + 1), 0);
        return;
      }
      labState.compare = rows;
      drawCompare();
      $('lab-compare-note').textContent = compareNote(o);
    };
    setTimeout(() => step(0), 0);
  }
  function drawCompare() {
    const rows = labState.compare;
    if (!rows) return;
    const values = rows.map((r) => r.value).filter(Number.isFinite);
    const lo = Math.min(-5, Math.floor(Math.min(...values, 0)) - 0.5);
    dotPlot($('lab-compare'), { rows, domain: [lo, 0.3], label: 'İzinli ortalama çıkış gücü, doyuma göre [dB] (sağa doğru daha iyi)', ariaLabel: 'Seçilen kurallarda üç sinyalin izinli çıkış gücü' });
  }
  function compareNote(o) {
    const hint = o.sat === 2 ? '' : ' Paket karşılaştırma değerleri yalnız Rapp s = 2 için var.';
    if (o.sat === 2 && o.rules !== 'bench') {
      const ref = D.first[o.rules][o.evm ? 'evm' : 'no_evm'];
      return `Python paketiyle aynı hesap (65 536 sembol): Gauss ${num(ref.gaussian.out_db)} dB (bağlayan: ${RULE_NAME[ref.gaussian.binding]}), sabit zarf ${num(ref.ce.out_db)} dB (bağlayan: ${RULE_NAME[ref.ce.binding]}).`;
    }
    if (o.sat === 2 && !o.evm) {
      const ref = D.bench.main.find((r) => r.amp === 'Rapp s = 2' && r.limit === 24);
      return `Tezgâh planının kuru provası (16 384 sembol): Gauss ${num(ref.gauss)} dB, sabit zarf ${num(ref.ce)} dB, fark ${signed(ref.ratio)} dB.`;
    }
    return `Tarayıcı hesabı, 8 192 sembol.${hint}`;
  }

  /* ================= array and beam ================= */
  const arrayPos = M.positions(8, 8);
  const arrayGrid = Array.from({ length: 81 }, (_, i) => -1 + i / 40);
  const arrayState = {};
  function quadForm(R, a) {
    let v = 0;
    const n = R.n;
    for (let i = 0; i < n; i++) {
      for (let j = 0; j < n; j++) {
        const k = i * n + j;
        const tr = a.re[i] * R.re[k] + a.im[i] * R.im[k];
        const ti = a.re[i] * R.im[k] - a.im[i] * R.re[k];
        v += tr * a.re[j] - ti * a.im[j];
      }
    }
    return v;
  }
  function arrayCompute() {
    const scheme = radio('arr-scheme');
    const share = Number($('arr-share').value);
    const drive = Number($('arr-drive').value);
    const sat = SATURATION($('arr-amp').value);
    $('arr-share-out').textContent = `%${num(100 * share, 0)}`;
    $('arr-drive-out').textContent = `${signed(drive, 1)} dB`;
    const { users, target, gain } = D.lab;
    const W = M.precoder(arrayPos, users, target, scheme, share, M.undB(drive));
    const Rx = M.covariance(W);
    const out = M.outputCovariance(Rx, sat, D.lab.quad, 12);
    const bus = out.lin.n;
    const b = Array.from({ length: bus }, (_, i) => Math.sqrt(out.lin.re[i * bus + i] / Rx.re[i * bus + i]));
    const sinr = users.map((u, k) => {
      const a = M.steering(arrayPos, u);
      let re = 0;
      let im = 0;
      for (let i = 0; i < bus; i++) {
        re += b[i] * (a.re[i] * W[k].re[i] + a.im[i] * W[k].im[i]);
        im += b[i] * (a.re[i] * W[k].im[i] - a.im[i] * W[k].re[i]);
      }
      const wanted = re * re + im * im;
      const linear = quadForm(out.lin, a);
      const distortion = quadForm(out.dist, a);
      return (gain[k] * wanted) / (gain[k] * Math.max(linear - wanted, 0) + gain[k] * distortion + 1);
    });
    const at = M.steering(arrayPos, target);
    const useful = quadForm(out.lin, at) / 4096;
    const total = useful + quadForm(out.dist, at) / 4096;
    let tl = 0;
    let td = 0;
    for (let i = 0; i < bus; i++) {
      tl += out.lin.re[i * bus + i];
      td += out.dist.re[i * bus + i];
    }
    Object.assign(arrayState, {
      useful: M.pattern(out.lin, 8, 8, arrayGrid),
      dist: M.pattern(out.dist, 8, 8, arrayGrid),
      power: out.p,
      sinr,
    });
    const rate = Math.min(...sinr.map((x) => Math.log2(1 + x)));
    $('arr-stats').replaceChildren(
      stat('En kötü kullanıcının hızı', `${num(rate, 2)} bit/s/Hz`, `SINDR [dB]: ${sinr.map((x, i) => `${i + 1}: ${num(M.dB(x), 1)}`).join(' · ')}`),
      stat('Aydınlatma G_s', `${num(M.dB(total), 1)} dB`, `yalnız yararlı kısım ${num(M.dB(useful), 1)} dB`),
      stat('Bozulmanın toplam güçteki payı', `%${num((100 * td) / (tl + td), 1)}`, `${num(M.dB(td / (tl + td)), 1)} dB`)
    );
    arrayDraw();
  }
  function hexToRgb(hex) {
    const v = parseInt(hex.slice(1), 16);
    return [(v >> 16) & 255, (v >> 8) & 255, v & 255];
  }
  function ramp() {
    const stops = [css('--heat-lo'), css('--blue'), css('--heat-hi')].map(hexToRgb);
    return (t) => {
      const u = Math.max(0, Math.min(1, t)) * 2;
      const i = Math.min(1, Math.floor(u));
      const f = u - i;
      return stops[i].map((v, k) => Math.round(v + f * (stops[i + 1][k] - v)));
    };
  }
  function colorBar(c, color, x, y, w, lo, hi) {
    for (let i = 0; i < w; i++) {
      c.fillStyle = `rgb(${color(i / (w - 1))})`;
      c.fillRect(x + i, y, 1.5, 8);
    }
    c.fillStyle = css('--ink-2');
    c.textAlign = 'left';
    c.fillText(`${num(lo, 0)} dB`, x, y + 20);
    c.textAlign = 'right';
    c.fillText(`${signed(hi, 0)} dB`, x + w, y + 20);
  }
  function mapCanvas(cv, values, color) {
    const width0 = Math.floor(cv.parentElement.clientWidth);
    const side = Math.min(300, width0);
    const { c, width } = setupCanvas(cv, side + 30);
    const ox = (width - side) / 2;
    const n = arrayGrid.length;
    const image = document.createElement('canvas');
    image.width = n;
    image.height = n;
    const ictx = image.getContext('2d');
    const data = ictx.createImageData(n, n);
    for (let gx = 0; gx < n; gx++) {
      for (let gy = 0; gy < n; gy++) {
        const k = 4 * ((n - 1 - gy) * n + gx);
        if (arrayGrid[gx] ** 2 + arrayGrid[gy] ** 2 > 1.001) continue;
        const rgb = color((M.dB(Math.max(values[gx * n + gy], 1e-30) / 4096) + 50) / 50);
        data.data.set([...rgb, 255], k);
      }
    }
    ictx.putImageData(data, 0, 0);
    c.imageSmoothingEnabled = false;
    c.drawImage(image, ox, 0, side, side);
    const px = (u) => ox + ((u + 1 + 1 / 80) / (2 + 1 / 40)) * side;
    const py = (u) => side - ((u + 1 + 1 / 80) / (2 + 1 / 40)) * side;
    c.strokeStyle = css('--axis');
    c.beginPath();
    c.arc(px(0), py(0), px(1) - px(0), 0, 2 * Math.PI);
    c.stroke();
    D.lab.users.forEach((u, i) => {
      c.beginPath();
      c.arc(px(u[0]), py(u[1]), 7.5, 0, 2 * Math.PI);
      c.fillStyle = css('--surface');
      c.fill();
      c.strokeStyle = css('--ink');
      c.lineWidth = 1.5;
      c.stroke();
      c.fillStyle = css('--ink');
      c.textAlign = 'center';
      c.fillText(String(i + 1), px(u[0]), py(u[1]) + 4);
    });
    const [tx, ty] = [px(D.lab.target[0]), py(D.lab.target[1])];
    c.beginPath();
    c.moveTo(tx, ty - 9);
    c.lineTo(tx + 9, ty);
    c.lineTo(tx, ty + 9);
    c.lineTo(tx - 9, ty);
    c.closePath();
    c.fillStyle = css('--orange');
    c.fill();
    c.strokeStyle = css('--surface');
    c.lineWidth = 1.5;
    c.stroke();
    colorBar(c, color, ox + side * 0.15, side + 6, Math.round(side * 0.7), -50, 0);
    cv.onpointermove = (ev) => {
      const r = cv.getBoundingClientRect();
      const ux = ((ev.clientX - r.left - ox) / side) * (2 + 1 / 40) - 1 - 1 / 80;
      const uy = ((side - (ev.clientY - r.top)) / side) * (2 + 1 / 40) - 1 - 1 / 80;
      if (ux * ux + uy * uy > 1) return hideTip();
      const gx = Math.round((ux + 1) * 40);
      const gy = Math.round((uy + 1) * 40);
      showTip(ev.clientX, ev.clientY, `u = (${num(ux, 2)}; ${num(uy, 2)})\n${num(M.dB(Math.max(values[gx * n + gy], 1e-30) / 4096), 1)} dB`);
    };
    cv.onpointerleave = hideTip;
    cv.setAttribute('role', 'img');
    cv.setAttribute('aria-label', cv.id === 'arr-useful' ? 'Yararlı ışımanın yönlere dağılımı' : 'Bozulmanın yönlere dağılımı');
  }
  function arrayDraw() {
    if (!arrayState.useful) return;
    const color = ramp();
    mapCanvas($('arr-useful'), arrayState.useful, color);
    mapCanvas($('arr-dist'), arrayState.dist, color);
    const cv = $('arr-power');
    const side = Math.min(300, Math.floor(cv.parentElement.clientWidth));
    const { c, width } = setupCanvas(cv, side + 30);
    const ox = (width - side) / 2;
    const cell = side / 8;
    const level = (i) => M.dB(arrayState.power[i]);
    for (let ix = 0; ix < 8; ix++) {
      for (let iy = 0; iy < 8; iy++) {
        c.fillStyle = `rgb(${color((level(ix * 8 + iy) + 15) / 25)})`;
        c.fillRect(ox + ix * cell + 1, side - (iy + 1) * cell + 1, cell - 2, cell - 2);
      }
    }
    colorBar(c, color, ox + side * 0.15, side + 6, Math.round(side * 0.7), -15, 10);
    cv.onpointermove = (ev) => {
      const r = cv.getBoundingClientRect();
      const ix = Math.floor((ev.clientX - r.left - ox) / cell);
      const iy = Math.floor((side - (ev.clientY - r.top)) / cell);
      if (ix < 0 || ix > 7 || iy < 0 || iy > 7) return hideTip();
      showTip(ev.clientX, ev.clientY, `eleman (${ix + 1}, ${iy + 1})\ngiriş gücü ${signed(level(ix * 8 + iy), 1)} dB`);
    };
    cv.onpointerleave = hideTip;
    cv.setAttribute('role', 'img');
    cv.setAttribute('aria-label', 'Elemanların ortalama giriş gücü, doyum giriş gücüne göre');
  }

  /* ================= results explorer ================= */
  const DESIGN = {
    D2: { color: 'var(--blue)', marker: 'circle' },
    D2c: { color: 'var(--blue)', marker: 'diamond', dash: '6 4' },
    D3: { color: 'var(--orange)', marker: 'square' },
    D4: { color: 'var(--aqua)', marker: 'triangle' },
    D1: { color: 'var(--neutral)', marker: 'none', dash: '2 3', bound: true },
    D1c: { color: 'var(--neutral)', marker: 'none', dash: '8 4', bound: true },
    D1g: { color: 'var(--neutral)', marker: 'none', dash: '12 3 2 3', bound: true },
    D0: { color: 'var(--neutral)', marker: 'none', dash: '1 4', bound: true },
  };
  const GAP_LABELS = [
    ['D3 - D2', 'D3 − D2, sembol'],
    ['D1g - D2', 'D1g − D2 (sınıra kalan pay), sembol'],
    ['D4 - D3', 'D4 − D3, sembol'],
    ['D4 - D3, shaped', 'D4 − D3, biçimlendirilmiş'],
    ['D2c - D3, shaped', 'D2c − D3, biçimlendirilmiş'],
    ['D4 - D2c, shaped', 'D4 − D2c, biçimlendirilmiş'],
    ['D4 - D3 per DC power, shaped', 'D4 − D3, birim DC güç başına'],
  ];
  function explorerInit() {
    $('front-case').replaceChildren(...D.fronts.map((f) => h('option', { value: f.key }, f.label)));
  }
  function explorer() {
    const front = D.fronts.find((f) => f.key === $('front-case').value);
    const dcSelect = $('front-dc');
    for (const option of dcSelect.options) option.disabled = !front.series[option.value];
    if (!front.series[dcSelect.value]) dcSelect.value = 'none';
    const cap = dcSelect.value;
    const level = radio('front-level');
    const chosen = Object.keys(DESIGN).filter((d) => $(`show-${d}`).checked);
    let hollow = 0;
    const series = [];
    for (const name of chosen) {
      const style = DESIGN[name];
      const data = front.series[style.bound ? 'none' : cap]?.[name];
      if (!data) continue;
      const rows = level === 'wave' && !style.bound ? data.wave : data.sym;
      if (!rows.length) continue;
      const points = [...rows]
        .sort((a, b) => a[2] - b[2])
        .map(([rate, gs, gamma, aclr]) => {
          const miss = aclr !== undefined && front.aclr !== null && aclr < front.aclr - 0.3;
          if (miss) hollow++;
          return {
            x: rate,
            y: gs,
            gamma,
            hollow: miss,
            tip: `${name} · SINDR hedefi ${plain(gamma)} dB\nhız ${num(rate, 2)} bit/s/Hz, G_s ${num(gs, 2)} dB${aclr === undefined ? '' : `\nACLR ${num(aclr, 1)} dB`}`,
          };
        });
      series.push({ name, ...style, endLabel: style.bound ? name : null, points });
    }
    const xs = series.flatMap((q) => q.points.map((p) => p.x));
    const ys = series.flatMap((q) => q.points.map((p) => p.y));
    if (!series.length) {
      $('front-plot').textContent = 'Gösterilecek eğri yok: en az bir tasarım seçin.';
    } else {
      chart($('front-plot'), {
        label: 'En kötü kullanıcı hızına karşı algılama yönü aydınlatması',
        height: 360,
        right: 34,
        x: linearAxis(xs, 'En kötü kullanıcının hızı [bit/s/Hz]'),
        y: linearAxis(ys, 'Aydınlatma G_s [dB] (tek doygun hüzme = 0)'),
        series,
      });
    }
    const notes = [];
    if (level === 'wave') {
      notes.push('D0 ve D1 sınırları sembol düzeyinde hesaplıdır.');
      if (hollow) notes.push(`İçi boş ${hollow} nokta, biçimlendirmeden sonra sızıntı sınırını 0,3 dB’den fazla aşıyor.`);
    } else if ($('show-D2c').checked) {
      notes.push('D2c yalnız darbe biçimlendirilmiş düzeyde tanımlı.');
    }
    if (front.aclr === null) notes.push('Bu koşuda yayın sınırı yok (yalnız 10 dB aşırı sürüş tavanı).');
    if (cap !== 'none') notes.push(`DC gücü ${cap.replace('.', ',')} ile sınırlı (bütün elemanlar doyumda = 1).`);
    $('front-note').textContent = notes.join(' ');

    const gammas = [...new Set(series.flatMap((q) => q.points.map((p) => p.gamma)))].sort((a, b) => a - b);
    $('front-table').replaceChildren(
      table(
        ['SINDR hedefi [dB]', ...series.map((q) => `${q.name}: hız · G_s [dB]`)],
        gammas.map((g) => [
          plain(g),
          ...series.map((q) => {
            const p = q.points.find((x) => x.gamma === g);
            return p ? `${num(p.x, 2)} · ${num(p.y, 2)}` : '–';
          }),
        ]),
        () => true
      )
    );

    const gap = D.gaps.cases[front.key] || {};
    const labels = cap === 'none' ? GAP_LABELS : [[`D4 - D3 at DC ${Number(cap)}`, `D4 − D3, DC ≤ ${plain(Number(cap))}, sembol`], [`D3 - D2 at DC ${Number(cap)}`, `D3 − D2, DC ≤ ${plain(Number(cap))}, sembol`]];
    const rows = labels
      .filter(([key]) => gap[key])
      .map(([key, label]) => {
        const v = gap[key];
        return [`${label}${/D2|DC/.test(key) ? ' †' : ''}`, signed(v[0]), signed(v[1]), signed(v[2]), `${num(v[3], 2)}–${num(v[4], 2)}`];
      });
    $('gap-table').replaceChildren(
      table(['Fark', 'en düşük ortak hız', 'orta', 'en yüksek ortak hız', 'ortak hız aralığı [bit/s/Hz]'], rows, (i) => i > 0),
      h('p', { class: 'note' }, '† D2’ye, D2c’ye ya da eşit DC güce dayanan satır: yeniden koşuya kadar güvenilmez.')
    );
  }

  /* ================= limit sweep ================= */
  function sweep() {
    const gamma = Number(radio('sweep-gamma'));
    const level = radio('sweep-level');
    const order = [null, 18, 21, 24, 27, 30, 35];
    const rows = order.map((aclr) => D.limits.find((r) => r.gamma === gamma && r.aclr === aclr));
    const names = level === 'wave' ? ['D2', 'D2c', 'D3', 'D4'] : ['D2', 'D3', 'D4', 'D1c', 'D1g'];
    const series = names.map((name) => ({
      name,
      ...DESIGN[name],
      points: rows.map((r, i) => {
        const value = r[level][name];
        const label = order[i] === null ? 'sınır yok' : `ACLR ≥ ${order[i]} dB`;
        return { x: i, y: value, tip: `${name} · ${label}\nG_s ${num(value, 2)} dB` };
      }),
    }));
    const ys = series.flatMap((q) => q.points.map((p) => p.y));
    chart($('sweep-plot'), {
      label: 'Yayın sınırı sıkılaştıkça tasarımların aydınlatması',
      height: 300,
      x: { domain: [-0.4, 6.4], ticks: [0, 1, 2, 3, 4, 5, 6], format: (i) => (order[i] === null ? 'yok' : `${order[i]}`), label: 'Sızıntı sınırı ACLR [dB]' },
      y: linearAxis(ys, `Aydınlatma G_s [dB], SINDR hedefi ${plain(gamma)} dB`),
      series,
    });
  }

  /* ================= per-element power (B1) ================= */
  function b1() {
    const key = radio('b1-key');
    const sweepName = radio('b1-sweep');
    const styles = { 0: ['var(--ramp-1)', 'circle'], 5: ['var(--ramp-2)', 'square'], 10: ['var(--ramp-3)', 'triangle'] };
    const series = Object.entries(styles).map(([gamma, [color, mark]]) => ({
      name: `SINDR hedefi ${gamma} dB`,
      color,
      marker: mark,
      points: D.b1
        .filter((r) => r[0] === sweepName && r[1] === key && r[2] === Number(gamma))
        .sort((a, b) => a[3] - b[3])
        .map((r) => ({ x: r[3], y: r[4], tip: `hedef ${gamma} dB, aralık ${plain(r[3])} hüzme\nkayıp ${num(r[4], 3)} dB` })),
    }));
    chart($('b1-plot'), {
      label: 'Eleman başına güç sınırının aydınlatma kaybı, açısal aralığa göre',
      height: 280,
      x: { domain: [0, 2.1], ticks: [0, 0.5, 1, 1.5, 2], format: (v) => num(v, 1), label: 'Açısal aralık [hüzme genişliği]' },
      y: { domain: [0, 2.4], ticks: [0, 0.5, 1, 1.5, 2], format: (v) => num(v, 1), label: 'Kayıp [dB]' },
      series,
    });
  }

  /* ================= novelty ================= */
  const CLAIMS = [
    ['A', 'Ortak model; sürüş sınırı sızıntı gereksiniminden', 'warn', 'büyük ölçüde yapılmış (yüksek güven)', 'Mollén vd. 2016’nın karşılaştırmasına bir algılama niceliği (bir yöne ışınan güç) eklemek ve bunu 24 dB sınırında bir LEO düzlem dizisi için hesaplamak.', 'Mollén vd. 2016 (tam metin, ön baskı); Aghdam vd. 2020 (tam); Brihuega vd. 2018 (tam); Qureshi vd. 2026 (tam)'],
    ['B', 'İdeal yükselteçli tasarım üst sınırdır', 'info', 'küçük bir adım (orta güven)', 'Sınırın araç olarak kullanımı: farkındalığın en çok ne ekleyebileceğinin senaryo başına sayısı. Kuramsal katkı değil.', 'X. Liu vd. 2020 (tam); Björnson vd. 2012 (tam); Xiu vd. 2025 (tam); M. Liu vd. 2025 (kısmen)'],
    ['C', 'Yükselteç-farkında tasarım düşük ve orta hızda kazandırmıyor', 'warn', 'büyük ölçüde yapılmış (orta güven)', 'Dar bir sayı: uzamsal bozulma kovaryansını eklemek orta hızda en çok 0,08–0,24 dB katıyor; en yüksek hızda D3 kazanıyor.', 'Aghdam vd. 2019–2020 (tam); Feys vd. (tam); Rottenberg vd. 2022 (tam); Pang vd. 2022 (özet)'],
    ['D', 'Sabit zarfın üstünlüğü = izinli çıkış gücü oranı', 'warn', 'büyük ölçüde yapılmış (yüksek güven)', 'Bir bağlantı bütçesi sayısı: 24 dB sınırında biçimlendirilmiş sinyallerle yaklaşık 2,0 dB.', 'Mollén vd. 2016 (tam); Sani vd. 2026 (tam); 3GPP R1-2608092, R1-2610056 (ilgili bölümler)'],
    ['E', 'Kırpılıp süzülen doğrusal tasarım sabit zarfa yetişiyor', 'warn', 'büyük ölçüde yapılmış (yüksek güven)', 'Tek bir dizi için nicelenmiş bir durum: ortak aralıkta yaklaşık 0,4 dB içinde, yüksek hızda 2,5 dB’ye kadar geride. Geçici.', 'Mohammed–Larsson 2013 (tam); Saxena vd. 2020 (özet)'],
    ['F', 'Eşit DC güçte sonucun işareti tanıma bağlı', 'warn', 'büyük ölçüde yapılmış (orta güven)', 'Bu verici için iki DC tanımının sayısal örneği.', 'Jedda vd. 2017 (tam); Mollén vd. 2016 (tam); Marcastel vd. 2019 (tam)'],
    ['G', 'Eleman başına güç sınırının kaybı', 'warn', 'büyük ölçüde yapılmış (yüksek güven)', 'Katkı olarak öne sürülmüyordu; taban çizgisi olarak kalır.', 'Christopoulos vd. 2014 (kısmen); F. Liu vd. 2018 (tam)'],
    ['H', 'Planlanan ölçüm', 'warn', 'büyük ölçüde yapılmış (orta güven)', 'Bugün sonuç yok. Ölçülürse: 24 dB sınırı, kırpılmış sinyal, bant içi bozulma ve statik eğriden öngörü hatası.', '3GPP R1-060023 ve R1-040642 (tam); Gökçeli vd. 2020 (özet); Duan vd. 2026 (tam)'],
  ];
  function claims() {
    const head = ['İddia', 'Karar', 'Geriye ne kalıyor', 'En yakın çalışmalar (okuma düzeyi)'];
    const built = table(head, CLAIMS.map(([id, claim, cls, verdict, rest, near]) => [`${id} · ${claim}`, h('span', { class: `chip ${cls}` }, verdict), rest, near]));
    // on narrow screens each row becomes a card, so every cell carries its column name
    for (const row of built.tBodies[0].rows) [...row.cells].forEach((cell, i) => cell.setAttribute('data-label', head[i]));
    $('claims').replaceChildren(built);
  }

  /* ================= scenarios and first numbers ================= */
  function scenarioTable() {
    const S = D.scenario.S;
    const K = D.scenario.Ku;
    const terminal = (x) => (x.rx_gain > 1 ? `60 cm çanak, ${num(x.rx_gain, 1)} dBi` : `el terminali, ${num(x.rx_gain, 0)} dBi`);
    const rows = [
      ['Taşıyıcı', (x) => `${plain(x.carrier_ghz)} GHz`],
      ['Kanal genişliği', (x) => `${plain(x.bandwidth_mhz)} MHz`],
      ['Dolu bant', (x) => `${num(x.occupied_mhz, 2)} MHz`],
      ['Sembol hızı', (x) => `${num(x.symbol_rate_mhz, 3)} Msembol/s`],
      ['EIRP yoğunluğu', (x) => `${plain(x.eirp_density)} dBW/MHz`],
      ['Eleman doyum gücü (varsayım)', (x) => `${num(x.p_sat_w, x.p_sat_w < 1 ? 3 : 2)} W`],
      ['Kullanıcı terminali', terminal],
      ['Gürültü sayısı', (x) => `${plain(x.nf)} dB`],
      ['Anten gürültü sıcaklığı', (x) => `${plain(x.ta)} K`],
      ['Yükseklik açısı', (x) => `${plain(x.elevation)}°`],
      ['Tek hüzmede kullanıcı SNR’si', (x) => `${num(x.full_beam_snr_db, 1)} dB`],
      ['Sızıntı sınırı', (x) => `≥ ${x.carrier_ghz < 10 ? 24 : 16} dB`],
    ];
    $('scenario-table').replaceChildren(
      table(['Büyüklük', 'S bandı (ana durum)', 'Ku bandı (ikinci durum)'], rows.map(([name, f]) => [name, f(S), f(K)]))
    );
  }
  function firstChart() {
    const rule = $('first-evm').checked ? 'evm' : 'no_evm';
    const rows = [];
    for (const [band, label] of [['S', 'S bandı'], ['Ku', 'Ku bandı']]) {
      const e = D.first[band][rule];
      for (const [kind, name, color, mark] of [['gaussian', 'Gauss', 'var(--blue)', 'circle'], ['ce', 'sabit zarf', 'var(--aqua)', 'triangle']]) {
        rows.push({ name: `${label} · ${name}`, value: e[kind].out_db, color, marker: mark, note: `bağlayan: ${RULE_NAME[e[kind].binding]} · EVM %${num(e[kind].evm_pct, 1)}` });
      }
    }
    dotPlot($('first-plot'), { rows, domain: [-4.5, 0.2], label: 'İzinli ortalama çıkış gücü, doyuma göre [dB]', ariaLabel: 'S ve Ku bandında iki test sinyalinin izinli çıkış gücü' });
    const gap = (b) => D.first[b][rule].ce.out_db - D.first[b][rule].gaussian.out_db;
    $('first-plot').append(h('p', {}, `Sabit zarfın fazlası: S bandında ${signed(gap('S'))} dB, Ku bandında ${signed(gap('Ku'))} dB${rule === 'evm' ? ' (EVM kuralıyla).' : '. EVM kuralı açılınca Ku’da Gauss sinyali daha erken durur.'}`));
  }

  /* ================= detection calculator ================= */
  const RECEIVER = { S: { gr: 24.3, nf: 3, ta: 290 }, Ku: { gr: 34.3, nf: 2.5, ta: 150 } };
  const SIGNALS = [
    { id: 'gaussian', name: 'Gauss', color: 'var(--blue)', marker: 'circle' },
    { id: 'ce', name: 'Sabit zarf', color: 'var(--aqua)', marker: 'triangle' },
    { id: 'clipped', name: 'Kırpılmış −6 dB (EVM’yi aşar)', color: 'var(--blue)', marker: 'diamond', dash: '6 4' },
  ];
  const signalCache = new Map();
  /* amplifier output of one element at its permitted drive, and how much of it a reference explains */
  function signalAt(band, id) {
    const key = `${band}|${id}`;
    if (signalCache.has(key)) return signalCache.get(key);
    const st = stream(id, -6);
    const driveDb = id === 'clipped' ? driveLimit('clipped', -6, 2, band, false).driveDb : D.first[band].no_evm[id].drive_db;
    const z = M.amplify(st.x, M.undB(driveDb), 2);
    const data = id === 'clipped' ? M.shape(st.sym, st.sps, st.span, st.beta) : st.x;
    const R1s = M.coherence(z, data, st.sps, st.beta);
    const R1x = id === 'clipped' ? M.coherence(z, st.x, st.sps, st.beta) : R1s;
    /* binned in-band spectrum of the output, unit sum (for the recorded reference) */
    const bins = new Float64Array(40);
    const F = M.spectrum(z);
    const n = F.p.length;
    let sum = 0;
    for (let k = 0; k < n; k++) {
      const f = M.freq(k, n, st.sps);
      const edge = (1 + st.beta) / 2;
      if (Math.abs(f) > edge) continue;
      const b = Math.min(39, Math.max(0, Math.floor(((f + edge) / (2 * edge)) * 40)));
      bins[b] += F.p[k];
      sum += F.p[k];
    }
    const out = { driveDb, R1s, R1x, q: bins.map((v) => v / sum), beta: st.beta, inChannel: R1s.inChannel, outDb: M.dB(M.meanPower(z)) };
    signalCache.set(key, out);
    return out;
  }
  function referenceOf(sig, ref, aRef, iCh) {
    if (ref === 'R3') return { eta: 1, leftover: 0 };
    if (ref === 'R1s' || ref === 'R1x') return { eta: sig[ref].eta, leftover: (1 - sig[ref].eta) * sig[ref].xi };
    const rho = (aRef * iCh) / (1 + sig.beta);
    const white = 1 / sig.q.length;
    const width = (1 + sig.beta) / sig.q.length;
    let overlap = 0;
    for (const q of sig.q) overlap += (((rho * q + white) / (1 + rho)) * (q + rho * white)) / (1 + rho) ** 2;
    return { eta: rho / (1 + rho), leftover: overlap / width };
  }
  function detectionOptions() {
    const band = radio('det-band');
    const gref = $('det-gref').value;
    return {
      band,
      ref: $('det-ref').value,
      rcs: Number($('det-rcs').value),
      rangeKm: 10 ** Number($('det-range').value),
      share: Number($('det-share').value),
      gd: Number($('det-gd').value),
      gref: gref === 'rx' ? RECEIVER[band].gr : Number(gref),
      chi: Number($('det-chi').value),
      t: Number($('det-t').value),
      loss: $('det-loss').checked ? 5 : 0,
    };
  }
  function evaluate(o, sig, rangeM) {
    const sc = D.scenario[o.band];
    const rx = RECEIVER[o.band];
    const symbolRateHz = sc.symbol_rate_mhz * 1e6;
    const terms = M.linkTerms({
      carrierHz: sc.carrier_ghz * 1e9,
      altitudeM: sc.altitude_km * 1e3,
      pSatW: sc.p_sat_w,
      symbolRateHz,
      u: sc.target_u,
      grDbi: rx.gr,
      gdDbi: o.gd,
      grefDbi: o.gref,
      nfDb: rx.nf,
      antennaK: rx.ta,
      lossesDb: o.loss,
      rangeRxM: rangeM,
      rcsM2: M.undB(o.rcs),
    });
    const iCh = 4096 * sig.inChannel * M.undB(o.share);
    const { eta, leftover } = referenceOf(sig, o.ref, terms.aRef, iCh);
    const { gamma, floor } = M.detectionGamma({ terms, tInt: o.t, iCh, eta, leftover, leftoverOwn: leftover, chi: o.chi, symbolRateHz });
    return { gamma, floor, eta, iCh, terms, pd: M.pdSteady(gamma, 1e-6), loss: -M.dB(eta / (1 + floor)) };
  }
  function detection() {
    const o = detectionOptions();
    $('det-range-out').textContent = `${num(o.rangeKm, o.rangeKm < 1 ? 2 : 1)} km`;
    $('det-share-out').textContent = `${signed(o.share, 1)} dB`;
    const limitMs = o.band === 'S' ? 38 : 8;
    $('det-warn').textContent = o.t * 1000 > limitMs ? `Not: 400 m/s hızlı bir hedef ${limitMs} ms içinde bir menzil hücresi kayar; ${o.t >= 1 ? '1 s' : '100 ms'} birikim hareket telafisi ister (tasarım değeri).` : '';
    const signals = SIGNALS.map((sg) => ({ ...sg, data: signalAt(o.band, sg.id) }));
    const now = signals.map((sg) => evaluate(o, sg.data, o.rangeKm * 1000));
    $('det-stats').replaceChildren(
      ...signals.map((sg, i) =>
        stat(
          `${sg.name}: tespit olasılığı`,
          probability(now[i].pd),
          `Γ = ${num(M.dB(now[i].gamma), 1)} dB · kusursuz referansa göre kayıp ${num(now[i].loss, 1)} dB`
        )
      ),
      stat('Doğrudan yol tabanı / ısıl gürültü (Gauss)', now[0].floor > 0 ? `${signed(M.dB(now[0].floor), 1)} dB` : 'yok', `gereken Γ (P_d = 0,9): ${num(M.dB(M.requiredGamma(0.9, 1e-6)), 1)} dB`)
    );
    const ranges = Array.from({ length: 69 }, (_, i) => 10 ** (-0.7 + (1.7 * i) / 68));
    chart($('det-plot'), {
      label: 'Hedef ile alıcı arasındaki uzaklığa göre tespit olasılığı',
      height: 300,
      crosshair: true,
      x: { type: 'log', domain: [ranges[0], 10], ticks: [0.2, 0.5, 1, 2, 5, 10], format: (v) => num(v, v < 1 ? 1 : 0), label: 'Hedef–alıcı uzaklığı [km]' },
      y: { domain: [0, 1.02], ticks: [0, 0.25, 0.5, 0.75, 1], format: (v) => num(v, 2), label: 'Tespit olasılığı P_d' },
      vlines: [{ x: o.rangeKm }],
      series: signals.map((sg) => ({
        name: sg.name,
        color: sg.color,
        dash: sg.dash,
        marker: 'none',
        points: ranges.map((r) => {
          const v = evaluate(o, sg.data, r * 1000);
          return { x: r, y: v.pd, tip: `${sg.name}, ${num(r, r < 1 ? 2 : 1)} km: P_d ${probability(v.pd)}` };
        }),
      })),
    });
    $('det-table').replaceChildren(
      table(
        ['Sinyal', 'sürüş [dB]', 'çıkış [dB]', 'R1s: açıklanmayan pay', 'R1x: açıklanmayan pay', 'bu referansta η'],
        signals.map((sg, i) => [
          sg.name,
          num(sg.data.driveDb, 2),
          num(sg.data.outDb, 2),
          `${num(M.dB(Math.max(1 - sg.data.R1s.eta, 1e-12)), 1)} dB`,
          `${num(M.dB(Math.max(1 - sg.data.R1x.eta, 1e-12)), 1)} dB`,
          num(now[i].eta, 4),
        ]),
        (i) => i > 0
      )
    );
  }

  /* ================= bench: verdicts and expected values ================= */
  function parseList(text) {
    return text
      .replaceAll('−', '-')
      .trim()
      .split(/[\s;]+/)
      .flatMap((t) => {
        const token = t.replace(/^,+|,+$/g, '');
        if (/^[+-]?\d+,\d+$/.test(token)) return [token.replace(',', '.')];
        return token.split(',');
      })
      .filter((t) => t !== '')
      .map(Number);
  }
  const VERDICT = {
    supported: ['good', 'destekleniyor', 'Ortalamanın 2 standart hata altı bile 1,5 dB’nin üstünde.'],
    refuted: ['bad', 'çürütüldü', 'Ortalamanın 2 standart hata üstü 1,0 dB’nin altında.'],
    partial: ['warn', 'üstünlük beklenenden küçük', 'Aralığın tamamı 1,0 ile 1,5 dB arasında.'],
    repeat: ['info', 'bir kez tekrar et', 'Aralık bir eşiğin iki yanına düşüyor: bir tekrar koşusu yapılıp sonuçlar birleştirilir.'],
    undecided: ['warn', 'belirsiz', 'Birleştirilmiş veride de aralık bir eşiği kesiyor.'],
  };
  function intervalPicture(mean, se) {
    const box = $('v-out');
    const width = Math.max(260, Math.min(640, Math.floor(box.clientWidth) || 560));
    const lo = Math.min(0, mean - 2 * se - 0.2);
    const hi = Math.max(3.5, mean + 2 * se + 0.2);
    const X = (v) => 12 + ((v - lo) / (hi - lo)) * (width - 24);
    const svg = s('svg', { width, height: 72, viewBox: `0 0 ${width} 72`, role: 'img', 'aria-label': `Ortalama ${num(mean)} dB, aralık ${num(mean - 2 * se)} ile ${num(mean + 2 * se)} dB; eşikler 1,0 ve 1,5 dB` });
    svg.append(s('line', { class: 'ax', x1: 12, x2: width - 12, y1: 44, y2: 44 }));
    for (const v of niceTicks(lo, hi, 7).ticks) {
      svg.append(s('line', { class: 'ax', x1: X(v), x2: X(v), y1: 44, y2: 48 }));
      svg.append(s('text', { class: 'tick', x: X(v), y: 62, 'text-anchor': 'middle', text: num(v, 1) }));
    }
    for (const v of [1.0, 1.5]) {
      svg.append(s('line', { class: 'ref dash', x1: X(v), x2: X(v), y1: 20, y2: 44 }));
      svg.append(s('text', { class: 'tick', x: X(v), y: 14, 'text-anchor': 'middle', text: num(v, 1) }));
    }
    svg.append(s('line', { x1: X(mean - 2 * se), x2: Math.max(X(mean + 2 * se), X(mean - 2 * se) + 2), y1: 32, y2: 32, style: 'stroke:var(--blue);stroke-width:6;stroke-linecap:round' }));
    svg.append(marker('circle', X(mean), 32, 'var(--ink)', false));
    return svg;
  }
  function verdict() {
    const values = parseList($('v-values').value);
    const box = $('v-out');
    if (values.length < 2 || values.some((v) => !Number.isFinite(v))) {
      box.replaceChildren(h('p', {}, 'En az iki sayı girin.'));
      return;
    }
    const n = values.length;
    const mean = values.reduce((a, b) => a + b, 0) / n;
    const se = Math.sqrt(values.reduce((a, b) => a + (b - mean) ** 2, 0) / (n - 1) / n);
    const e1a = M.verdictE1a(mean, se, $('v-repeat').checked);
    const predicted = Number($('v-pred').value.replace(',', '.'));
    const e1b = Math.abs(mean - predicted) <= 0.3;
    const [cls, word, why] = VERDICT[e1a];
    box.replaceChildren(
      intervalPicture(mean, se),
      h('div', { class: 'stats' }, stat('Çift sayısı', String(n), n === 8 ? 'planlanan: 8' : 'plan 8 çift ister'), stat('Ortalama R', `${num(mean)} dB`, `standart hata ${num(se, 3)} dB`), stat('Ortalama ± 2·SE', `${num(mean - 2 * se)} – ${num(mean + 2 * se)}`, 'dB')),
      h('p', {}, h('b', {}, 'E1a: '), h('span', { class: `chip ${cls}` }, word), ` ${why}`),
      h('p', {}, h('b', {}, 'E1b: '), h('span', { class: `chip ${e1b ? 'good' : 'bad'}` }, e1b ? 'öngörü tutuyor' : 'öngörü tutmuyor'), ` |R − öngörü| = ${num(Math.abs(mean - predicted))} dB (sınır 0,3 dB).`),
      h('p', {}, h('b', {}, 'Birinci sorunun yanıtı: '), e1a === 'supported' && e1b ? '“evet” (E1a ve E1b birlikte tutuyor).' : '“evet” denemez.')
    );
  }

  function dryRun() {
    const limit = Number($('dry-limit').value);
    const main = D.bench.main.filter((r) => r.limit === limit);
    const amp = (name) => name.replace('soft limiter', 'sert sınırlayıcı').replace('phase', 'faz');
    const blocks = [
      h('h4', {}, 'İzinli çıkış gücü [dB]'),
      table(
        ['Yükselteç', 'Gauss', 'Sabit zarf', 'Fark', 'SDR Gauss / sabit [dB]'],
        main.map((r) => [amp(r.amp), num(r.gauss), num(r.ce), signed(r.ratio), r.sdr.replaceAll('.', ',')]),
        (i) => i > 0
      ),
    ];
    const clip = D.bench.clip.filter((r) => r.limit === limit);
    if (clip.length) {
      blocks.push(
        h('h4', {}, 'Kırpılmış sinyal: izinli güç / bant içi SDR [dB]'),
        table(
          ['Yükselteç', 'kırpma −6', '−3', '0', '+3', 'sabit zarf'],
          clip.map((r) => [amp(r.amp), ...r.values.map((v) => v.replaceAll('-', '−').replaceAll('.', ','))]),
          (i) => i > 0
        )
      );
    }
    $('dry-table').replaceChildren(...blocks);
  }

  /* ================= checklist, glossary, log, contents ================= */
  function checklist() {
    const boxes = [...document.querySelectorAll('#checklist input')];
    const KEY = 'isac-checklist';
    let saved = [];
    try {
      saved = JSON.parse(localStorage.getItem(KEY) || '[]');
    } catch {
      saved = [];
    }
    const count = () => {
      $('checklist-count').textContent = `${boxes.filter((b) => b.checked).length} / ${boxes.length} tamam.`;
    };
    boxes.forEach((b) => {
      b.checked = saved.includes(b.id);
      b.addEventListener('input', () => {
        count();
        try {
          localStorage.setItem(KEY, JSON.stringify(boxes.filter((x) => x.checked).map((x) => x.id)));
        } catch {
          /* storage may be unavailable; the ticks then last until the page is closed */
        }
      });
    });
    count();
  }
  const fold = (t) => t.toLocaleLowerCase('tr-TR');
  function glossary() {
    const items = [...$('glossary').children];
    $('gloss-q').addEventListener('input', () => {
      const q = fold($('gloss-q').value.trim());
      let shown = 0;
      for (const item of items) {
        item.hidden = !fold(item.textContent).includes(q);
        if (!item.hidden) shown++;
      }
      $('gloss-empty').hidden = shown > 0;
    });
  }
  function decisionLog() {
    const date = (iso) => new Date(`${iso}T12:00:00`).toLocaleDateString('tr-TR', { day: 'numeric', month: 'long' });
    const boxes = [...document.querySelectorAll('[data-cat]')];
    const items = D.decisions.map((d) => ({
      d,
      li: h('li', {}, h('div', {}, h('span', { class: 'id' }, d.id), h('time', { datetime: d.date }, date(d.date))), h('div', {}, h('h4', {}, d.title), h('p', {}, d.text))),
    }));
    const empty = h('li', {}, h('p', {}, 'Eşleşen kayıt yok.'));
    const show = () => {
      const q = fold($('log-q').value.trim());
      const cats = boxes.filter((b) => b.checked).map((b) => b.dataset.cat);
      const list = items.filter(({ d }) => cats.includes(d.cat) && fold(`${d.id} ${d.title} ${d.text}`).includes(q)).map((x) => x.li);
      $('log').replaceChildren(...(list.length ? list : [empty]));
    };
    $('log-q').addEventListener('input', show);
    boxes.forEach((b) => b.addEventListener('input', show));
    show();
  }
  function contents() {
    const box = document.querySelector('.toc-box');
    const narrow = window.matchMedia('(max-width: 920px)');
    box.open = !narrow.matches;
    narrow.addEventListener('change', () => {
      box.open = !narrow.matches;
    });
    const links = new Map([...document.querySelectorAll('.toc a')].map((a) => [a.getAttribute('href').slice(1), a]));
    box.addEventListener('click', (ev) => {
      if (ev.target.closest('a') && narrow.matches) box.open = false;
    });
    const sections = [...document.querySelectorAll('main > section')];
    let current = null;
    const mark = () => {
      let id = sections[0].id;
      for (const sec of sections) if (sec.getBoundingClientRect().top < 140) id = sec.id;
      if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4) id = sections[sections.length - 1].id;
      if (id === current) return;
      current = id;
      for (const [key, a] of links) {
        if (key === id) a.setAttribute('aria-current', 'true');
        else a.removeAttribute('aria-current');
      }
    };
    window.addEventListener('scroll', () => later('toc', mark, 60), { passive: true });
    mark();
  }

  /* ================= start ================= */
  function start() {
    $('data-commit').textContent = D.meta.commit;
    contents();
    maskLine();
    explorerInit();
    listen(['hero-limit'], () => later('hero', hero, 0));
    listenRadios('hero-def', hero);
    listenRadios('stage', stages);
    listen(['stage-k'], stages);
    listenRadios('c1-meas', c1Charts);
    listen(['h4-mode', 'h4-mask', 'h4-k', 'h4-err'], () => later('h4', h4, 60));
    $('h4-new').addEventListener('click', () => {
      h4Seed += 1;
      h4Show();
    });
    listen(['lab-amp', 'lab-signal', 'lab-rules', 'lab-evm', 'lab-clip'], () => later('lab', labMeasure, 40));
    listen(['lab-amp', 'lab-rules', 'lab-evm', 'lab-clip'], () => later('lab-compare', labCompare, 250));
    listen(['lab-drive'], () => later('lab', labMeasure, 15));
    $('lab-tolimit').addEventListener('click', () => {
      const o = labOptions();
      const found = driveLimit(o.kind, o.clip, o.sat, o.rules, o.evm);
      if (!Number.isFinite(found.driveDb)) return;
      const slider = $('lab-drive');
      slider.value = Math.floor(found.driveDb / 0.05) * 0.05;
      slider.dispatchEvent(new Event('input', { bubbles: true }));
    });
    listenRadios('arr-scheme', arrayCompute);
    listen(['arr-share', 'arr-drive', 'arr-amp'], () => later('array', arrayCompute, 30));
    listen(['front-case', 'front-dc', 'show-D0', 'show-D1', 'show-D1c', 'show-D1g', 'show-D2', 'show-D2c', 'show-D3', 'show-D4'], explorer);
    listenRadios('front-level', explorer);
    listenRadios('sweep-gamma', sweep);
    listenRadios('sweep-level', sweep);
    listenRadios('b1-key', b1);
    listenRadios('b1-sweep', b1);
    listen(['first-evm'], firstChart);
    listenRadios('det-band', () => later('det', detection, 20));
    listen(['det-ref', 'det-rcs', 'det-range', 'det-share', 'det-gd', 'det-gref', 'det-chi', 'det-t', 'det-loss'], () => later('det', detection, 20));
    listen(['v-values', 'v-pred', 'v-repeat'], verdict);
    listen(['dry-limit'], dryRun);

    const quick = [hero, audit, stages, c1Charts, explorer, sweep, b1, claims, scenarioTable, firstChart, verdict, dryRun, checklist, glossary, decisionLog];
    for (const f of quick) f();
    const slow = [h4, labMeasure, arrayCompute, detection, labCompare];
    slow.forEach((f, i) => setTimeout(f, 60 * (i + 1)));

    redraws.push(hero, audit, c1Charts, () => h4Cache && h4Show(), labDraw, drawCompare, arrayDraw, explorer, sweep, b1, firstChart, verdict, () => signalCache.size && detection());
    const redraw = () => redraws.forEach((f) => f());
    const main = document.querySelector('main');
    let width = main.clientWidth;
    new ResizeObserver(() => {
      if (Math.abs(main.clientWidth - width) > 4) {
        width = main.clientWidth;
        later('resize', redraw, 150);
      }
    }).observe(main);
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', redraw);
    new MutationObserver(redraw).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  }
  start();
})();
