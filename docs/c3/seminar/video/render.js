// Renders the explainer video.
//   node render.js --lang en|tr [--out video.mp4] [--stills 12,40,80] [--fps 30]
//                  [--narr narration] [--only scene]
// --narr adds the voice: <dir>/clips.json and <dir>/<lang>_<scene>.mp3 for every rendered scene.
// Needs data.json (python data.py data.json), tradeoff.json, ffmpeg and Playwright.
const fs = require("fs");
const path = require("path");
const { spawn } = require("child_process");
const { chromium } = require("playwright");

const arg = (name, dflt) => { const i = process.argv.indexOf("--" + name); return i < 0 ? dflt : process.argv[i + 1]; };
const here = __dirname;
const lang = arg("lang", "en");
const fps = Number(arg("fps", 30));
const out = path.resolve(arg("out", path.join(here, `out/thesis_video_${lang}.mp4`)));
const stills = arg("stills", null);
const narrDir = arg("narr", null) && path.resolve(arg("narr", null));
const only = arg("only", null);

const stamp = (s) => {
  const ms = Math.round(s * 1000);
  const p = (v, n = 2) => String(v).padStart(n, "0");
  return `${p(Math.floor(ms / 3600000))}:${p(Math.floor(ms / 60000) % 60)}:${p(Math.floor(ms / 1000) % 60)},${p(ms % 1000, 3)}`;
};

(async () => {
  fs.mkdirSync(path.dirname(out), { recursive: true });
  const html = path.join(here, "page.html");
  fs.writeFileSync(html, `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{font-family:'Space Grotesk';font-weight:500;src:url(fonts/sg1.ttf)}
@font-face{font-family:'Space Grotesk';font-weight:700;src:url(fonts/sg2.ttf)}
body{margin:0}</style></head><body><canvas id="c" width="1920" height="1080"></canvas>
<script src="captions.js"></script><script src="scenes.js"></script></body></html>`);
  const browser = await chromium.launch({ args: ["--allow-file-access-from-files"] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e)));
  await page.goto("file://" + html);
  const data = JSON.parse(fs.readFileSync(path.join(here, "data.json")));
  const trade = JSON.parse(fs.readFileSync(path.join(here, "tradeoff.json")));
  const narr = {};
  if (narrDir) {
    const clips = JSON.parse(fs.readFileSync(path.join(narrDir, "clips.json")));
    for (const [k, v] of Object.entries(clips)) if (k.startsWith(lang + "_")) narr[k.slice(lang.length + 1)] = v;
  }
  const info = await page.evaluate(([d, t, l, n]) => window.init(d, t, l, n), [data, trade, lang === "tr" ? 1 : 0, narr]);
  const shown = only ? info.scenes.filter((s) => s.id === only) : info.scenes;
  if (!shown.length) throw new Error("no scene called " + only);
  if (narrDir) {
    const silent = shown.filter((s) => !s.voiced).map((s) => s.id);
    if (silent.length) throw new Error(`no narration for: ${silent.join(", ")}`);
  }
  const from = only ? shown[0].start : 0;
  const length = only ? shown[0].dur : info.total;
  const frameAt = async (t, q) => {
    const url = await page.evaluate(([x, y]) => window.frame(x, y), [t, q]);
    return Buffer.from(url.slice(url.indexOf(",") + 1), "base64");
  };

  if (stills) {
    const dir = path.join(here, "stills");
    fs.mkdirSync(dir, { recursive: true });
    for (const s of stills.split(",")) {
      // "scene:fraction" or seconds
      let t = Number(s);
      let name = `${lang}_${s}`;
      if (s.includes(":")) {
        const [id, frac] = s.split(":");
        const sc = info.scenes.find((x) => x.id === id);
        t = sc.start + sc.dur * Number(frac);
        name = `${lang}_${id}_${Math.round(Number(frac) * 100)}`;
      }
      fs.writeFileSync(path.join(dir, name + ".jpg"), await frameAt(t, 0.85));
    }
    console.log(JSON.stringify({ total: info.total, scenes: info.scenes.map((s) => [s.id, +s.start.toFixed(1), +s.dur.toFixed(1)]), errors }));
    await browser.close();
    return;
  }

  let n = 1;
  const srt = shown.flatMap((s) => s.caps).map((c) => `${n++}\n${stamp(c.from - from)} --> ${stamp(c.to - from)}\n${c.text}\n`).join("\n");
  fs.writeFileSync(out.replace(/\.mp4$/, ".srt"), srt);

  const voice = [];  // one input per clip, delayed to its place, then mixed and levelled
  if (narrDir) {
    const chains = shown.map((s, i) => {
      voice.push("-i", path.join(narrDir, `${lang}_${s.id}.mp3`));
      const ms = Math.round((s.start - from + info.lead) * 1000);
      return `[${i + 1}:a]aresample=48000,adelay=${ms}:all=1[a${i}]`;
    });
    const mix = shown.map((_, i) => `[a${i}]`).join("") + `amix=inputs=${shown.length}:normalize=0,loudnorm=I=-16:TP=-1.5,aresample=48000,apad[aout]`;
    voice.push("-filter_complex", [...chains, mix].join(";"), "-map", "0:v", "-map", "[aout]", "-c:a", "aac", "-b:a", "160k", "-t", String(length));
  }
  const ff = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(fps), "-c:v", "mjpeg", "-i", "-", ...voice,
    "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
    "-metadata", `title=${lang === "tr" ? "Tez anlatım videosu" : "Thesis explainer video"}`, out], { stdio: ["pipe", "inherit", "inherit"] });
  const done = new Promise((res, rej) => ff.on("close", (c) => (c ? rej(new Error("ffmpeg " + c)) : res())));
  const frames = Math.round(length * fps);
  const t0 = Date.now();
  for (let i = 0; i < frames; i++) {
    const buf = await frameAt(from + i / fps, 0.93);
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once("drain", r));
    if (i % 600 === 0) console.log(`${lang}: frame ${i}/${frames} ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  }
  ff.stdin.end();
  await done;
  await browser.close();
  console.log(JSON.stringify({ out, seconds: length, frames, errors }));
})().catch((e) => { console.error(e); process.exit(1); });
