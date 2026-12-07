// c-js harness, JS side. One library per process (argv[2]); runs under Node or Bun.
//   intl        native Intl.Segmenter (V8+ICU on Node, JavaScriptCore+ICU on Bun), locale "und"
//   graphemer   graphemer (grapheme only)
//   grapheme-splitter   grapheme-splitter (grapheme only)
//   formatjs    @formatjs/intl-segmenter Segmenter class (polyfill, not installed globally)
//   linebreak   linebreak (UAX #14 line only)
// Protocol: JSON lines (see driver/run.py). Offsets converted UTF-16 -> code points.
import { createRequire } from "node:module";
import { createInterface } from "node:readline";
import { readFileSync } from "node:fs";

const require = createRequire(import.meta.url);
const lib = process.argv[2];
const isBun = typeof globalThis.Bun !== "undefined";
const pkgVer = (name) =>
  JSON.parse(readFileSync(new URL(`./node_modules/${name}/package.json`, import.meta.url), "utf8")).version;

function cpMap(s) {
  // m[utf16 index] = code point index (m[len] = cp count); -1 inside a surrogate pair
  const m = new Int32Array(s.length + 1);
  let cp = 0;
  for (let i = 0; i < s.length; i++) {
    m[i] = cp;
    const c = s.charCodeAt(i);
    if (c >= 0xd800 && c < 0xdc00 && i + 1 < s.length) {
      const d = s.charCodeAt(i + 1);
      if (d >= 0xdc00 && d < 0xe000) { m[++i] = -1; }
    }
    cp++;
  }
  m[s.length] = cp;
  return m;
}
function toCp(s, u16) {
  const m = cpMap(s);
  const out = [];
  for (const b of u16) {
    if (b < 0 || b > s.length || m[b] < 0) throw new Error(`boundary ${b} inside surrogate pair or out of range`);
    const v = m[b];
    if (out.length === 0 || out[out.length - 1] !== v) out.push(v);
  }
  if (out[0] !== 0) out.unshift(0);
  if (out[out.length - 1] !== m[s.length]) out.push(m[s.length]);
  return out;
}

let info, seg;
const fromSegmenter = (S, label, unicode) => {
  const cache = {};
  const get = (k) => (cache[k] ??= new S("und", { granularity: k }));
  return {
    info: { impl: label, unicode, kinds: ["grapheme", "word", "sentence"] },
    seg: (kind, s) => {
      if (kind === "line") throw new Error("unsupported kind");
      const b = [];
      for (const x of get(kind).segment(s)) b.push(x.index);
      b.push(s.length);
      return toCp(s, b);
    },
  };
};
const fromSplitter = (splitter, label, unicode) => ({
  info: { impl: label, unicode, kinds: ["grapheme"] },
  seg: (kind, s) => {
    if (kind !== "grapheme") throw new Error("unsupported kind");
    const b = [0];
    let pos = 0;
    for (const g of splitter.splitGraphemes(s)) { pos += g.length; b.push(pos); }
    return toCp(s, b);
  },
});

if (lib === "intl") {
  let label, unicode;
  if (isBun) {
    label = `Bun ${Bun.version} Intl.Segmenter (JavaScriptCore${process.versions.webkit ? " " + process.versions.webkit : ""}; ICU ${process.versions.icu ?? "?"})`;
    unicode = process.versions.unicode ?? "";
  } else {
    label = `Node ${process.version} Intl.Segmenter (V8 ${process.versions.v8}; ICU ${process.versions.icu})`;
    unicode = process.versions.unicode ?? "";
  }
  const r = new Intl.Segmenter("und", { granularity: "word" }).resolvedOptions().locale;
  ({ info, seg } = fromSegmenter(Intl.Segmenter, `${label} locale und->${r}`, unicode));
} else if (lib === "graphemer") {
  const G = require("graphemer");
  const Graphemer = G.default?.default ?? G.default ?? G;
  ({ info, seg } = fromSplitter(new Graphemer(), `graphemer ${pkgVer("graphemer")}`, "15.0.0"));
} else if (lib === "grapheme-splitter") {
  const GS = require("grapheme-splitter");
  ({ info, seg } = fromSplitter(new GS(), `grapheme-splitter ${pkgVer("grapheme-splitter")}`, "10.0.0"));
} else if (lib === "formatjs") {
  const { Segmenter } = await import("@formatjs/intl-segmenter");
  ({ info, seg } = fromSegmenter(Segmenter, `@formatjs/intl-segmenter ${pkgVer("@formatjs/intl-segmenter")} (on ${isBun ? "Bun " + Bun.version : "Node " + process.version})`, ""));
} else if (lib === "linebreak") {
  const mod = await import("linebreak");
  const LineBreaker = mod.LineBreaker ?? mod.default;
  info = { impl: `linebreak ${pkgVer("linebreak")} (on ${isBun ? "Bun " + Bun.version : "Node " + process.version})`, unicode: mod.UNICODE_VERSION ?? "", kinds: ["line"] };
  seg = (kind, s) => {
    if (kind !== "line") throw new Error("unsupported kind");
    const lb = new LineBreaker(s);
    const b = [0];
    let br, guard = 0;
    while ((br = lb.nextBreak())) { b.push(br.position); if (++guard > 4 * s.length + 8) throw new Error("no progress"); }
    return toCp(s, b);
  };
} else {
  process.stderr.write(`unknown lib ${lib}\n`);
  process.exit(2);
}

const out = (o) => process.stdout.write(JSON.stringify(o) + "\n");
const rl = createInterface({ input: process.stdin, crlfDelay: Infinity, terminal: false });
for await (const line of rl) {
  if (!line.trim()) continue;
  let req;
  try { req = JSON.parse(line); } catch (e) { out({ error: "bad json" }); continue; }
  if (req.op === "info") { out(info); continue; }
  if (req.op !== "seg" || !Array.isArray(req.s)) { out({ error: "unknown op" }); continue; }
  const r = new Array(req.s.length);
  for (let i = 0; i < req.s.length; i++) {
    try { r[i] = seg(req.kind, req.s[i]); } catch (e) { r[i] = "err:" + String(e && e.message || e).slice(0, 200); }
  }
  out({ r });
}
