/* Browser versions of a few numerical models of the repository, for the interactive page.
 *
 * Each function states the Python code it follows. The page is built by
 * scripts/build_anlatim.py; scripts/check_anlatim_models.py compares these functions with the
 * Python package and fails if they drift apart.
 */
'use strict';
const Models = (() => {
  const dB = (x) => 10 * Math.log10(x);
  const undB = (x) => Math.pow(10, x / 10);

  /* ---------- random numbers (mulberry32 + Box-Muller) ---------- */
  function rng(seed) {
    let a = seed >>> 0;
    const u = () => {
      a = (a + 0x6d2b79f5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
    let spare = null;
    const n = () => {
      if (spare !== null) {
        const s = spare;
        spare = null;
        return s;
      }
      let u1 = 0;
      while (u1 === 0) u1 = u();
      const u2 = u();
      const r = Math.sqrt(-2 * Math.log(u1));
      spare = r * Math.sin(2 * Math.PI * u2);
      return r * Math.cos(2 * Math.PI * u2);
    };
    return { u, n };
  }

  /* ---------- FFT, radix 2, in place ---------- */
  const plans = new Map();
  function plan(n) {
    let p = plans.get(n);
    if (p) return p;
    const bits = Math.round(Math.log2(n));
    if (1 << bits !== n) throw new Error('FFT length must be a power of two');
    const rev = new Uint32Array(n);
    for (let i = 0; i < n; i++) {
      let r = 0;
      for (let b = 0; b < bits; b++) r |= ((i >> b) & 1) << (bits - 1 - b);
      rev[i] = r;
    }
    const cos = new Float64Array(n / 2);
    const sin = new Float64Array(n / 2);
    for (let i = 0; i < n / 2; i++) {
      cos[i] = Math.cos((2 * Math.PI * i) / n);
      sin[i] = Math.sin((2 * Math.PI * i) / n);
    }
    p = { rev, cos, sin };
    plans.set(n, p);
    return p;
  }

  function fft(re, im, inverse = false) {
    const n = re.length;
    const { rev, cos, sin } = plan(n);
    for (let i = 0; i < n; i++) {
      const j = rev[i];
      if (j > i) {
        let t = re[i];
        re[i] = re[j];
        re[j] = t;
        t = im[i];
        im[i] = im[j];
        im[j] = t;
      }
    }
    const sign = inverse ? 1 : -1;
    for (let len = 2; len <= n; len <<= 1) {
      const half = len >> 1;
      const step = n / len;
      for (let i = 0; i < n; i += len) {
        for (let k = 0; k < half; k++) {
          const wr = cos[k * step];
          const wi = sign * sin[k * step];
          const a = i + k;
          const b = a + half;
          const tr = re[b] * wr - im[b] * wi;
          const ti = re[b] * wi + im[b] * wr;
          re[b] = re[a] - tr;
          im[b] = im[a] - ti;
          re[a] += tr;
          im[a] += ti;
        }
      }
    }
    if (inverse) {
      for (let i = 0; i < n; i++) {
        re[i] /= n;
        im[i] /= n;
      }
    }
  }

  /* numpy.fft.fftfreq(n, d=1/sps): frequency of line k in symbol rates */
  const freq = (k, n, sps) => ((k < n / 2 ? k : k - n) * sps) / n;

  /* ---------- pulse shaping (satisac.waveform) ---------- */
  function rrcTaps(sps, span, beta) {
    const len = 2 * span * sps + 1;
    const taps = new Float64Array(len);
    for (let i = 0; i < len; i++) {
      const t = (i - span * sps) / sps;
      let v;
      if (Math.abs(t) < 1e-12) {
        v = 1 - beta + (4 * beta) / Math.PI;
      } else if (Math.abs(Math.abs(t) - 1 / (4 * beta)) < 1e-9) {
        v =
          (beta / Math.SQRT2) *
          ((1 + 2 / Math.PI) * Math.sin(Math.PI / (4 * beta)) +
            (1 - 2 / Math.PI) * Math.cos(Math.PI / (4 * beta)));
      } else {
        const num =
          Math.sin(Math.PI * t * (1 - beta)) + 4 * beta * t * Math.cos(Math.PI * t * (1 + beta));
        v = num / (Math.PI * t * (1 - (4 * beta * t) ** 2));
      }
      taps[i] = v;
    }
    let e = 0;
    for (const v of taps) e += v * v;
    for (let i = 0; i < len; i++) taps[i] /= Math.sqrt(e);
    return taps;
  }

  const kernels = new Map();
  function kernel(n, sps, span, beta) {
    const key = `${n}|${sps}|${span}|${beta}`;
    let k = kernels.get(key);
    if (k) return k;
    const taps = rrcTaps(sps, span, beta);
    const half = (taps.length - 1) / 2;
    const re = new Float64Array(n);
    const im = new Float64Array(n);
    for (let i = 0; i <= half; i++) re[i] = taps[half + i];
    for (let i = 0; i < half; i++) re[n - half + i] = taps[i];
    fft(re, im);
    k = { re, im };
    kernels.set(key, k);
    return k;
  }

  /* symbols of unit mean power; 'ce' is unit modulus with uniform phase */
  function symbols(kind, n, seed) {
    const g = rng(seed);
    const re = new Float64Array(n);
    const im = new Float64Array(n);
    const levels = [-3, -1, 1, 3];
    for (let i = 0; i < n; i++) {
      if (kind === 'gaussian') {
        re[i] = g.n() * Math.SQRT1_2;
        im[i] = g.n() * Math.SQRT1_2;
      } else if (kind === 'ce') {
        const ph = 2 * Math.PI * g.u();
        re[i] = Math.cos(ph);
        im[i] = Math.sin(ph);
      } else if (kind === 'qpsk') {
        re[i] = (g.u() < 0.5 ? -1 : 1) * Math.SQRT1_2;
        im[i] = (g.u() < 0.5 ? -1 : 1) * Math.SQRT1_2;
      } else {
        re[i] = levels[Math.floor(g.u() * 4)] / Math.sqrt(10);
        im[i] = levels[Math.floor(g.u() * 4)] / Math.sqrt(10);
      }
    }
    return { re, im };
  }

  /* upsample and filter circularly; keeps the mean power of the symbols */
  function shape(sym, sps, span, beta) {
    const n = sym.re.length * sps;
    const re = new Float64Array(n);
    const im = new Float64Array(n);
    for (let i = 0; i < sym.re.length; i++) {
      re[i * sps] = sym.re[i];
      im[i * sps] = sym.im[i];
    }
    fft(re, im);
    const k = kernel(n, sps, span, beta);
    const s = Math.sqrt(sps);
    for (let i = 0; i < n; i++) {
      const a = re[i];
      const b = im[i];
      re[i] = (a * k.re[i] - b * k.im[i]) * s;
      im[i] = (a * k.im[i] + b * k.re[i]) * s;
    }
    fft(re, im, true);
    return { re, im };
  }

  const meanPower = (x) => {
    let p = 0;
    for (let i = 0; i < x.re.length; i++) p += x.re[i] * x.re[i] + x.im[i] * x.im[i];
    return p / x.re.length;
  };

  /* iterative clipping and filtering (satisac.waveform.clip_and_filter) */
  function clipAndFilter(x, sps, beta, clipDb, iterations = 8) {
    const n = x.re.length;
    const re = Float64Array.from(x.re);
    const im = Float64Array.from(x.im);
    const level = Math.sqrt(meanPower(x)) * Math.pow(10, clipDb / 20);
    const edge = (1 + beta) / 2;
    for (let it = 0; it < iterations; it++) {
      for (let i = 0; i < n; i++) {
        const m = Math.hypot(re[i], im[i]);
        if (m > level) {
          re[i] *= level / m;
          im[i] *= level / m;
        }
      }
      fft(re, im);
      for (let k = 0; k < n; k++) {
        if (Math.abs(freq(k, n, sps)) > edge) {
          re[k] = 0;
          im[k] = 0;
        }
      }
      fft(re, im, true);
    }
    return { re, im };
  }

  /* test stream of one element, unit mean power at its input */
  function makeStream(kind, opts = {}) {
    const { n = 16384, seed = 1, sps = 8, span = 12, beta = 0.25, clipDb = 0 } = opts;
    const sym = symbols(kind === 'clipped' ? 'gaussian' : kind, n, seed);
    let x = shape(sym, sps, span, beta);
    if (kind === 'clipped') {
      x = clipAndFilter(x, sps, beta, clipDb);
      const s = Math.sqrt(meanPower(x));
      for (let i = 0; i < x.re.length; i++) {
        x.re[i] /= s;
        x.im[i] /= s;
      }
    }
    return { kind, sym, x, sps, span, beta };
  }

  /* ---------- amplifiers (satisac.pa), normalised: gain 1, saturation 1 ---------- */
  function gain(r2, s) {
    if (!Number.isFinite(s)) return r2 <= 1 ? 1 : 1 / Math.sqrt(r2);
    if (r2 <= 1) return Math.pow(1 + Math.pow(r2, s), -1 / (2 * s));
    return Math.pow(1 + Math.pow(r2, -s), -1 / (2 * s)) / Math.sqrt(r2);
  }

  function amplify(x, drive, s) {
    const n = x.re.length;
    const re = new Float64Array(n);
    const im = new Float64Array(n);
    const a = Math.sqrt(drive);
    for (let i = 0; i < n; i++) {
      const xr = a * x.re[i];
      const xi = a * x.im[i];
      const g = gain(xr * xr + xi * xi, s);
      re[i] = g * xr;
      im[i] = g * xi;
    }
    return { re, im };
  }

  /* memoryless output power of a Gaussian and of a constant-envelope input of power p */
  function gaussOutputPower(p, s) {
    const T = 40;
    const N = 4000;
    const h = T / N;
    let sum = 0;
    for (let i = 0; i <= N; i++) {
      const t = i * h;
      const w = i === 0 || i === N ? 1 : i % 2 ? 4 : 2;
      const g = gain(p * t, s);
      sum += w * Math.exp(-t) * g * g * p * t;
    }
    return (sum * h) / 3;
  }
  const ceOutputPower = (p, s) => p * gain(p, s) ** 2;

  /* ---------- emission rules (satisac.waveform) ---------- */
  function spectrum(y) {
    const re = Float64Array.from(y.re);
    const im = Float64Array.from(y.im);
    fft(re, im);
    const p = new Float64Array(re.length);
    for (let i = 0; i < re.length; i++) p[i] = re[i] * re[i] + im[i] * im[i];
    return { re, im, p };
  }

  function aclrDb(p, sps, beta, occupancy) {
    const n = p.length;
    const width = 1 + beta;
    const spacing = width / occupancy;
    let inside = 0;
    let upper = 0;
    let lower = 0;
    for (let k = 0; k < n; k++) {
      const f = freq(k, n, sps);
      if (Math.abs(f) <= width / 2) inside += p[k];
      if (f > spacing - width / 2 && f <= spacing + width / 2) upper += p[k];
      if (f < -spacing + width / 2 && f >= -spacing - width / 2) lower += p[k];
    }
    return dB(inside / Math.max(upper, lower, 1e-300));
  }

  function maskMarginDb(p, sps, beta, delta, occupancy, resolution = 0.02) {
    const n = p.length;
    const bw = (1 + beta) / occupancy;
    const f = new Float64Array(n);
    const total = new Float64Array(n + 1);
    for (let i = 0; i < n; i++) {
      const k = (i + n / 2) % n;
      f[i] = freq(k, n, sps);
      total[i + 1] = total[i] + p[k];
    }
    const reference = total[n] / (bw / (sps / n));
    const windows = Math.round(2 / resolution);
    const above = (v) => {
      let lo = 0;
      let hi = n;
      while (lo < hi) {
        const m = (lo + hi) >> 1;
        if (f[m] <= v) lo = m + 1;
        else hi = m;
      }
      return lo;
    };
    const atLeast = (v) => {
      let lo = 0;
      let hi = n;
      while (lo < hi) {
        const m = (lo + hi) >> 1;
        if (f[m] < v) lo = m + 1;
        else hi = m;
      }
      return lo;
    };
    let margin = Infinity;
    let offset = 0;
    for (const sign of [1, -1]) {
      for (let i = 0; i < windows; i++) {
        const e0 = bw * (0.5 + resolution * i);
        const e1 = bw * (0.5 + resolution * (i + 1));
        const lo = sign > 0 ? above(e0) : atLeast(-e1);
        const hi = sign > 0 ? above(e1) : atLeast(-e0);
        const mean = (total[hi] - total[lo]) / (hi - lo);
        const centre = resolution * (i + 0.5);
        const limit = -(delta + 40 * Math.log10(2 * centre + 1));
        const m = limit - dB(Math.max(mean, 1e-300) / reference);
        if (m < margin) {
          margin = m;
          offset = sign * centre;
        }
      }
    }
    return { margin, offset };
  }

  /* matched filter and symbol-rate sampling, from the FFT of the waveform */
  function matched(F, sps, span, beta) {
    const n = F.re.length;
    const k = kernel(n, sps, span, beta);
    const re = new Float64Array(n);
    const im = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      re[i] = F.re[i] * k.re[i] - F.im[i] * k.im[i];
      im[i] = F.re[i] * k.im[i] + F.im[i] * k.re[i];
    }
    fft(re, im, true);
    const L = n / sps;
    const r = { re: new Float64Array(L), im: new Float64Array(L) };
    const s = Math.sqrt(sps);
    for (let i = 0; i < L; i++) {
      r.re[i] = re[i * sps] / s;
      r.im[i] = im[i * sps] / s;
    }
    return r;
  }

  /* satisac.waveform.stream_evm; also returns the fitted gain */
  function evm(r, sym) {
    const L = sym.re.length;
    let gr = 0;
    let gi = 0;
    let e = 0;
    for (let i = 0; i < L; i++) {
      gr += r.re[i] * sym.re[i] + r.im[i] * sym.im[i];
      gi += r.im[i] * sym.re[i] - r.re[i] * sym.im[i];
      e += sym.re[i] ** 2 + sym.im[i] ** 2;
    }
    gr /= e;
    gi /= e;
    let err = 0;
    for (let i = 0; i < L; i++) {
      const dr = r.re[i] - (gr * sym.re[i] - gi * sym.im[i]);
      const di = r.im[i] - (gr * sym.im[i] + gi * sym.re[i]);
      err += dr * dr + di * di;
    }
    return { value: Math.sqrt(err / L / (((gr * gr + gi * gi) * e) / L)), gr, gi };
  }

  /* one stream at one drive: the measurements of satisac.waveform */
  function measure(st, driveDb, s, limit, full = true) {
    const y = amplify(st.x, undB(driveDb), s);
    const F = spectrum(y);
    const out = { aclr: aclrDb(F.p, st.sps, st.beta, limit.occupancy) };
    if (limit.mask !== null && limit.mask !== undefined) {
      out.mask = maskMarginDb(F.p, st.sps, st.beta, limit.mask, limit.occupancy);
    }
    if (full || (limit.evm !== null && limit.evm !== undefined)) {
      const r = matched(F, st.sps, st.span, st.beta);
      out.evm = evm(r, st.sym);
      out.matched = r;
    }
    if (full) {
      let power = 0;
      let env = 0;
      for (let i = 0; i < y.re.length; i++) {
        const m2 = y.re[i] * y.re[i] + y.im[i] * y.im[i];
        power += m2;
        env += Math.sqrt(m2);
      }
      let peak = 0;
      for (let i = 0; i < st.x.re.length; i++) {
        const m2 = st.x.re[i] ** 2 + st.x.im[i] ** 2;
        if (m2 > peak) peak = m2;
      }
      out.outDb = dB(power / y.re.length);
      out.dcLoad = env / y.re.length;
      out.paprDb = dB(peak / meanPower(st.x));
      out.y = y;
      out.spectrum = F;
    }
    return out;
  }

  function ruleMargins(m, limit) {
    const out = {};
    if (limit.aclr !== null && limit.aclr !== undefined) out.aclr = m.aclr - limit.aclr;
    if (limit.mask !== null && limit.mask !== undefined) out.mask = m.mask.margin;
    if (limit.evm !== null && limit.evm !== undefined) {
      out.evm = 20 * Math.log10(limit.evm / Math.max(m.evm.value, 1e-300));
    }
    return out;
  }

  /* largest mean drive (dB rel. saturation input, at most hiDb) that meets every rule
   * (satisac.waveform.compliant_drive) */
  function compliantDrive(st, s, limit, hiDb = 10, iterations = 22) {
    const worst = (d) => Math.min(...Object.values(ruleMargins(measure(st, d, s, limit, false), limit)));
    if (worst(hiDb) >= 0) return { driveDb: hiDb, binding: 'drive cap' };
    let lo = -30;
    let hi = hiDb;
    if (worst(lo) < 0) return { driveDb: NaN, binding: 'none' };
    for (let i = 0; i < iterations; i++) {
      const mid = (lo + hi) / 2;
      if (worst(mid) >= 0) lo = mid;
      else hi = mid;
    }
    const margins = ruleMargins(measure(st, lo, s, limit, false), limit);
    const binding = Object.keys(margins).reduce((a, b) => (margins[a] <= margins[b] ? a : b));
    return { driveDb: lo, binding };
  }

  /* ---------- uniform planar array (satisac.array) ---------- */
  function positions(nx, ny, d = 0.5) {
    const out = [];
    for (let ix = 0; ix < nx; ix++) {
      for (let iy = 0; iy < ny; iy++) out.push([(ix - (nx - 1) / 2) * d, (iy - (ny - 1) / 2) * d]);
    }
    return out;
  }

  function steering(pos, u) {
    const n = pos.length;
    const re = new Float64Array(n);
    const im = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      const ph = 2 * Math.PI * (pos[i][0] * u[0] + pos[i][1] * u[1]);
      re[i] = Math.cos(ph);
      im[i] = Math.sin(ph);
    }
    return { re, im };
  }

  /* solve a small complex system A x = b by Gaussian elimination; A and b are [re, im] pairs */
  function solveComplex(A, B) {
    const n = A.length;
    const m = B[0].length;
    const M = A.map((row, i) => [...row.map((v) => [v[0], v[1]]), ...B[i].map((v) => [v[0], v[1]])]);
    const mul = (a, b) => [a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]];
    const div = (a, b) => {
      const d = b[0] * b[0] + b[1] * b[1];
      return [(a[0] * b[0] + a[1] * b[1]) / d, (a[1] * b[0] - a[0] * b[1]) / d];
    };
    for (let c = 0; c < n; c++) {
      let p = c;
      for (let r = c + 1; r < n; r++) {
        if (Math.hypot(...M[r][c]) > Math.hypot(...M[p][c])) p = r;
      }
      [M[c], M[p]] = [M[p], M[c]];
      for (let r = 0; r < n; r++) {
        if (r === c) continue;
        const f = div(M[r][c], M[c][c]);
        for (let k = c; k < n + m; k++) {
          const t = mul(f, M[c][k]);
          M[r][k] = [M[r][k][0] - t[0], M[r][k][1] - t[1]];
        }
      }
    }
    return M.map((row, i) => row.slice(n).map((v) => div(v, M[i][i])));
  }

  /* Linear precoder for users at dirs (and, optionally, one sensing stream). 'mrt' points a beam at
   * each user; 'zf' also nulls the other users. Each user column has the same power; the sensing
   * column takes the share senseShare. The mean element input power is drive (linear). */
  function precoder(pos, users, target, scheme, senseShare, drive) {
    const n = pos.length;
    const k = users.length;
    const A = users.map((u) => steering(pos, u));
    let cols;
    if (scheme === 'zf') {
      // W = H^H (H H^H)^-1 with H rows a(u_k)^H, so H^H has the columns a(u_k)
      const gram = A.map((ai) =>
        A.map((aj) => {
          let re = 0;
          let im = 0;
          for (let i = 0; i < n; i++) {
            // (H H^H)_ij = a_i^H a_j
            re += ai.re[i] * aj.re[i] + ai.im[i] * aj.im[i];
            im += ai.re[i] * aj.im[i] - ai.im[i] * aj.re[i];
          }
          return [re, im];
        })
      );
      const eye = users.map((_, i) => users.map((__, j) => [i === j ? 1 : 0, 0]));
      const inv = solveComplex(gram, eye);
      cols = users.map((_, j) => {
        const re = new Float64Array(n);
        const im = new Float64Array(n);
        for (let i = 0; i < n; i++) {
          for (let l = 0; l < k; l++) {
            const [vr, vi] = inv[l][j];
            re[i] += A[l].re[i] * vr - A[l].im[i] * vi;
            im[i] += A[l].re[i] * vi + A[l].im[i] * vr;
          }
        }
        return { re, im };
      });
    } else {
      cols = A;
    }
    const scale = (c, p) => {
      let e = 0;
      for (let i = 0; i < n; i++) e += c.re[i] ** 2 + c.im[i] ** 2;
      const s = Math.sqrt(p / e);
      return { re: c.re.map((v) => v * s), im: c.im.map((v) => v * s) };
    };
    const total = drive * n;
    const share = target ? senseShare : 0;
    const W = cols.map((c) => scale(c, (total * (1 - share)) / k));
    if (share > 0) W.push(scale(steering(pos, target), total * share));
    return W;
  }

  /* R = W W^H as two n x n arrays */
  function covariance(W) {
    const n = W[0].re.length;
    const re = new Float64Array(n * n);
    const im = new Float64Array(n * n);
    for (const w of W) {
      for (let i = 0; i < n; i++) {
        for (let j = 0; j < n; j++) {
          re[i * n + j] += w.re[i] * w.re[j] + w.im[i] * w.im[j];
          im[i * n + j] += w.im[i] * w.re[j] - w.re[i] * w.im[j];
        }
      }
    }
    return { n, re, im };
  }

  /* Amplifier outputs of Gaussian inputs with covariance Rx (satisac.pa.output_covariance).
   * quad: Gauss-Laguerre nodes and weights for the weight t exp(-t). */
  function outputCovariance(Rx, s, quad, qmax = 12) {
    const n = Rx.n;
    const L = [];
    for (let q = 0; q <= qmax; q++) L.push(new Float64Array(quad.t.length));
    quad.t.forEach((t, i) => {
      L[0][i] = 1;
      if (qmax >= 1) L[1][i] = 2 - t;
      for (let q = 1; q < qmax; q++) {
        L[q + 1][i] = ((2 * q + 2 - t) * L[q][i] - (q + 1) * L[q - 1][i]) / (q + 1);
      }
    });
    const p = new Float64Array(n);
    for (let i = 0; i < n; i++) p[i] = Math.max(Rx.re[i * n + i], 1e-30);
    const alpha = Array.from({ length: qmax + 1 }, () => new Float64Array(n));
    const outPower = new Float64Array(n);
    for (let e = 0; e < n; e++) {
      for (let i = 0; i < quad.t.length; i++) {
        const t = quad.t[i];
        const g = gain(p[e] * t, s);
        for (let q = 0; q <= qmax; q++) alpha[q][e] += quad.w[i] * L[q][i] * g;
        outPower[e] += quad.w[i] * g * g;
      }
      for (let q = 0; q <= qmax; q++) alpha[q][e] *= Math.sqrt(p[e]) / Math.sqrt(q + 1);
      outPower[e] *= p[e];
    }
    const lin = { n, re: new Float64Array(n * n), im: new Float64Array(n * n) };
    const dist = { n, re: new Float64Array(n * n), im: new Float64Array(n * n) };
    const b = new Float64Array(n);
    for (let i = 0; i < n; i++) b[i] = alpha[0][i] / Math.sqrt(p[i]);
    for (let i = 0; i < n; i++) {
      for (let j = 0; j < n; j++) {
        const ij = i * n + j;
        const rr = Rx.re[ij] / Math.sqrt(p[i] * p[j]);
        const ri = Rx.im[ij] / Math.sqrt(p[i] * p[j]);
        const a2 = rr * rr + ri * ri;
        let power = a2;
        let sum = 0;
        for (let q = 1; q <= qmax; q++) {
          sum += alpha[q][i] * alpha[q][j] * power;
          power *= a2;
        }
        dist.re[ij] = sum * rr;
        dist.im[ij] = sum * ri;
        lin.re[ij] = b[i] * b[j] * Rx.re[ij];
        lin.im[ij] = b[i] * b[j] * Rx.im[ij];
      }
    }
    for (let i = 0; i < n; i++) {
      let captured = 0;
      for (let q = 0; q <= qmax; q++) captured += alpha[q][i] ** 2;
      dist.re[i * n + i] += Math.max(outPower[i] - captured, 0);
    }
    return { lin, dist, p, outPower };
  }

  /* a(u)^H M a(u) on a grid of direction cosines, using a(u) = a_x(ux) kron a_y(uy) */
  function pattern(M, nx, ny, grid, d = 0.5) {
    const m = grid.length;
    const out = new Float64Array(m * m);
    const phase = (k, count, u) => {
      const ph = 2 * Math.PI * (k - (count - 1) / 2) * d * u;
      return [Math.cos(ph), Math.sin(ph)];
    };
    const ayAll = grid.map((uy) => Array.from({ length: ny }, (_, k) => phase(k, ny, uy)));
    const Tre = new Float64Array(ny * ny);
    const Tim = new Float64Array(ny * ny);
    for (let gx = 0; gx < m; gx++) {
      const ax = Array.from({ length: nx }, (_, k) => phase(k, nx, grid[gx]));
      Tre.fill(0);
      Tim.fill(0);
      for (let mx = 0; mx < nx; mx++) {
        for (let kx = 0; kx < nx; kx++) {
          // conj(ax[mx]) * ax[kx]
          const cr = ax[mx][0] * ax[kx][0] + ax[mx][1] * ax[kx][1];
          const ci = ax[mx][0] * ax[kx][1] - ax[mx][1] * ax[kx][0];
          for (let my = 0; my < ny; my++) {
            for (let ky = 0; ky < ny; ky++) {
              const idx = (mx * ny + my) * M.n + (kx * ny + ky);
              Tre[my * ny + ky] += cr * M.re[idx] - ci * M.im[idx];
              Tim[my * ny + ky] += cr * M.im[idx] + ci * M.re[idx];
            }
          }
        }
      }
      for (let gy = 0; gy < m; gy++) {
        const ay = ayAll[gy];
        let v = 0;
        for (let my = 0; my < ny; my++) {
          for (let ky = 0; ky < ny; ky++) {
            const cr = ay[my][0] * ay[ky][0] + ay[my][1] * ay[ky][1];
            const ci = ay[my][0] * ay[ky][1] - ay[my][1] * ay[ky][0];
            v += cr * Tre[my * ny + ky] - ci * Tim[my * ny + ky];
          }
        }
        out[gx * m + gy] = v;
      }
    }
    return out;
  }

  /* ---------- H4 trial (docs/danisman/h4_mekanizma_denemesi.py) ---------- */
  const RE_H4 = 6378137.0;

  function h4Geometry(g, K, H, maskDeg) {
    const el = (maskDeg * Math.PI) / 180;
    const psiMax = Math.acos((RE_H4 * Math.cos(el)) / (RE_H4 + H)) - el;
    const c0 = Math.cos(psiMax);
    const sats = [];
    const horiz = [];
    for (let i = 0; i < K; i++) {
      const c = c0 + (1 - c0) * g.u();
      const s = Math.sqrt(1 - c * c);
      const az = 2 * Math.PI * g.u();
      const radial = [s * Math.cos(az), s * Math.sin(az), c];
      sats.push(radial.map((v) => v * (RE_H4 + H)));
      const v = [g.n(), g.n(), g.n()];
      const dot = v[0] * radial[0] + v[1] * radial[1] + v[2] * radial[2];
      const h = v.map((x, k) => x - dot * radial[k]);
      const len = Math.hypot(...h);
      horiz.push(h.map((x) => x / len));
    }
    return { user: [0, 0, RE_H4], sats, horiz };
  }

  function solve4(A, b) {
    const M = A.map((row, i) => [...row, b[i]]);
    for (let c = 0; c < 4; c++) {
      let p = c;
      for (let r = c + 1; r < 4; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r;
      [M[c], M[p]] = [M[p], M[c]];
      for (let r = 0; r < 4; r++) {
        if (r === c) continue;
        const f = M[r][c] / M[c][c];
        for (let k = c; k < 5; k++) M[r][k] -= f * M[c][k];
      }
    }
    return M.map((row, i) => row[4] / row[i]);
  }

  function gaussNewton(believed, rho, x0) {
    const x = x0.slice();
    for (let it = 0; it < 25; it++) {
      const JtJ = [0, 1, 2, 3].map(() => [0, 0, 0, 0]);
      const Jtr = [0, 0, 0, 0];
      for (let i = 0; i < believed.length; i++) {
        const d = [believed[i][0] - x[0], believed[i][1] - x[1], believed[i][2] - x[2]];
        const r = Math.hypot(...d);
        const J = [-d[0] / r, -d[1] / r, -d[2] / r, 1];
        const res = rho[i] - (r + x[3]);
        for (let a = 0; a < 4; a++) {
          Jtr[a] += J[a] * res;
          for (let b = 0; b < 4; b++) JtJ[a][b] += J[a] * J[b];
        }
      }
      const step = solve4(JtJ, Jtr);
      for (let a = 0; a < 4; a++) x[a] += step[a];
      if (Math.hypot(...step) < 1e-7) return { x, ok: true };
    }
    return { x, ok: false };
  }

  /* One random geometry. mode: 0 common shift, 1 same amount on every range,
   * 2 common time offset, 3 independent horizontal error per satellite. */
  function h4Trial(g, { mode, err, K, H, maskDeg }) {
    const geo = h4Geometry(g, K, H, maskDeg);
    const { user, sats, horiz } = geo;
    const b = g.n() * 300;
    const los = sats.map((s) => [s[0] - user[0], s[1] - user[1], s[2] - user[2]]);
    const range = los.map((v) => Math.hypot(...v));
    let serving = 0;
    range.forEach((r, i) => {
      if (r < range[serving]) serving = i;
    });
    let errors = sats.map(() => [0, 0, 0]);
    let timeOffset = 0;
    if (mode === 0) {
      const v = [g.n(), g.n(), g.n()];
      const n = Math.hypot(...v);
      errors = sats.map(() => v.map((x) => (err * x) / n));
    } else if (mode === 1) {
      errors = los.map((v, i) => v.map((x) => (err * x) / range[i]));
    } else if (mode === 2) {
      timeOffset = err;
    } else {
      errors = horiz.map((h) => {
        const a = g.n() * err;
        return h.map((x) => a * x);
      });
    }
    const believed = sats.map((s, i) => s.map((v, k) => v + errors[i][k]));
    const rho = range.map((r) => r + b + timeOffset);
    const x0 = [user[0] + g.n() * 1e3, user[1] + g.n() * 1e3, user[2] + g.n() * 1e3, 0];
    const { x, ok } = gaussNewton(believed, rho, x0);
    const dist = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]);
    const dSelf = dist(believed[serving], x);
    const dKnown = dist(believed[serving], user);
    const resid = rho[serving] - (dSelf + x[3]);
    const clock = b + timeOffset - x[3];
    const posErr = dist(x, user);
    const values = [posErr, dSelf - range[serving], dKnown - range[serving], clock, resid];
    return { values, ok, geo, errors, serving, estimate: x };
  }

  function h4Run(opts, trials = 2000, seed = 20261209) {
    const g = rng(seed);
    const sum = [0, 0, 0, 0, 0];
    let failed = 0;
    for (let t = 0; t < trials; t++) {
      const r = h4Trial(g, opts);
      if (!r.ok) failed++;
      r.values.forEach((v, i) => (sum[i] += v * v));
    }
    return { rms: sum.map((s) => Math.sqrt(s / trials)), failed };
  }

  /* ---------- detection model (satisac.post.detection, satisac.link) ---------- */
  const C_LIGHT = 299792458.0;
  const K_B = 1.380649e-23;
  const R_EARTH = 6371000.0;

  function slantRange(h, theta) {
    const r = R_EARTH + h;
    return r * Math.cos(theta) - Math.sqrt(R_EARTH ** 2 - (r * Math.sin(theta)) ** 2);
  }

  function linkTerms(p) {
    const lambda = C_LIGHT / p.carrierHz;
    const s2 = p.u[0] ** 2 + p.u[1] ** 2;
    const ge = Math.PI * Math.sqrt(1 - s2);
    const rt = slantRange(p.altitudeM, Math.asin(Math.sqrt(s2)));
    const tsys = p.antennaK + 290 * (undB(p.nfDb) - 1);
    const loss = undB(p.lossesDb);
    const direct = (gDbi) =>
      (p.pSatW * ge * (lambda / (4 * Math.PI * rt)) ** 2 * undB(gDbi)) /
      (loss * K_B * tsys * p.symbolRateHz);
    const echo =
      (p.pSatW * ge * undB(p.grDbi) * lambda ** 2 * p.rcsM2) /
      ((4 * Math.PI) ** 3 * rt ** 2 * p.rangeRxM ** 2 * loss * K_B * tsys);
    return {
      aE: echo,
      aD: direct(p.gdDbi),
      aRef: p.grefDbi === null ? 0 : direct(p.grefDbi),
      slantM: rt,
    };
  }

  /* Gamma = a_e T I eta / (1 + (1+chi) a_d I (1-eta_c) xi_c + (a_e/R_s) I (1-eta) xi_own) */
  function detectionGamma({ terms, tInt, iCh, eta, leftover, leftoverOwn, chi, symbolRateHz }) {
    const floor = (1 + chi) * terms.aD * iCh * leftover;
    const own = (terms.aE / symbolRateHz) * iCh * leftoverOwn;
    return { gamma: (terms.aE * tInt * iCh * eta) / (1 + floor + own), floor, own };
  }

  /* P_d of a steady target: Q_1(sqrt(2 Gamma), sqrt(-2 ln P_fa)), as a Poisson mixture */
  function pdSteady(gamma, pfa) {
    const half = -Math.log(pfa); // x / 2
    if (gamma > 400) return 1;
    const top = Math.ceil(gamma + 12 * Math.sqrt(gamma + 1) + 40);
    let logPois = -gamma;
    let term = Math.exp(-half); // e^{-x/2} (x/2)^i / i!
    let tail = term; // P(chi2_{2+2j} > x)
    let sum = 0;
    for (let j = 0; j <= top; j++) {
      if (j > 0) {
        logPois += Math.log(gamma) - Math.log(j);
        term *= half / j;
        tail += term;
      }
      sum += Math.exp(logPois) * Math.min(tail, 1);
    }
    return Math.min(sum, 1);
  }
  const pdSwerling1 = (gamma, pfa) => Math.pow(pfa, 1 / (1 + gamma));

  function requiredGamma(pd, pfa, steady = true) {
    const f = steady ? pdSteady : pdSwerling1;
    let lo = 0;
    let hi = 1;
    while (f(hi, pfa) < pd) hi *= 2;
    for (let i = 0; i < 60; i++) {
      const mid = (lo + hi) / 2;
      if (f(mid, pfa) < pd) lo = mid;
      else hi = mid;
    }
    return hi;
  }

  /* coherence eta and overlap xi between an in-band output and an in-band reference */
  function coherence(y, ref, sps, beta, bins = 40) {
    const n = y.re.length;
    const Y = spectrum(y);
    const P = spectrum(ref);
    const edge = (1 + beta) / 2;
    const inBand = [];
    for (let k = 0; k < n; k++) if (Math.abs(freq(k, n, sps)) <= edge) inBand.push(k);
    let pp = 0;
    let qq = 0;
    let cr = 0;
    let ci = 0;
    for (const k of inBand) {
      const pr = P.re[k] / n;
      const pi = P.im[k] / n;
      const qr = Y.re[k] / n;
      const qi = Y.im[k] / n;
      pp += pr * pr + pi * pi;
      qq += qr * qr + qi * qi;
      cr += pr * qr + pi * qi;
      ci += pr * qi - pi * qr;
    }
    const kr = cr / pp;
    const ki = ci / pp;
    const binE = new Float64Array(bins);
    const binP = new Float64Array(bins);
    let pe = 0;
    const lines = Math.round(((1 + beta) * n) / sps);
    for (const k of inBand) {
      const signed = k < n / 2 ? k : k - n;
      const b = Math.min(bins - 1, Math.max(0, Math.floor(((2 * signed + lines) * bins) / (2 * lines))));
      const pr = P.re[k] / n;
      const pi = P.im[k] / n;
      const er = Y.re[k] / n - (kr * pr - ki * pi);
      const ei = Y.im[k] / n - (kr * pi + ki * pr);
      pe += er * er + ei * ei;
      binE[b] += er * er + ei * ei;
      binP[b] += pr * pr + pi * pi;
    }
    const eta = Math.max(0, 1 - pe / qq);
    const width = (1 + beta) / bins;
    let xi = 0;
    if (pe > 1e-24 * qq) {
      for (let b = 0; b < bins; b++) xi += (binP[b] / pp) * (binE[b] / pe);
      xi /= width;
    }
    return { eta, xi, inChannel: qq };
  }

  /* ---------- acceptance rules of the bench plan (DEC-31) ---------- */
  function verdictE1a(mean, se, repeated) {
    const lo = mean - 2 * se;
    const hi = mean + 2 * se;
    if (lo >= 1.5) return 'supported';
    if (hi < 1.0) return 'refuted';
    if (lo >= 1.0 && hi <= 1.5) return 'partial';
    return repeated ? 'undecided' : 'repeat';
  }

  return {
    dB,
    undB,
    rng,
    fft,
    freq,
    rrcTaps,
    symbols,
    shape,
    clipAndFilter,
    makeStream,
    gain,
    amplify,
    meanPower,
    gaussOutputPower,
    ceOutputPower,
    spectrum,
    aclrDb,
    maskMarginDb,
    matched,
    evm,
    measure,
    ruleMargins,
    compliantDrive,
    positions,
    steering,
    solveComplex,
    precoder,
    covariance,
    outputCovariance,
    pattern,
    h4Geometry,
    h4Trial,
    h4Run,
    slantRange,
    linkTerms,
    detectionGamma,
    pdSteady,
    pdSwerling1,
    requiredGamma,
    coherence,
    verdictE1a,
  };
})();
if (typeof module !== 'undefined') module.exports = Models;
