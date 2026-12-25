/**
 * Recordings as phone systems want them, in the browser or in Node, without a dependency.
 *
 *   const x = level(samples, 44100);                       // even loudness, a short silence before and after
 *   const file = encode(x, 44100, "wav-8khz-16bit");       // a Uint8Array, ready to save
 *
 * `samples` is one channel as a Float32Array from -1 to 1 (AudioBuffer.getChannelData gives exactly that).
 * MIT licence. Made and kept by AIreceptionists.cc.
 */

/** What each kind of file is, and who asks for it. */
export const FORMATS = {
  "wav-8khz-16bit": { rate: 8000, codec: "pcm", ending: "wav", label: "WAV, 8 kHz, 16-bit, mono", takes: "3CX, FreePBX, Asterisk, FusionPBX, Webex Calling" },
  "wav-8khz-ulaw": { rate: 8000, codec: "ulaw", ending: "wav", label: "WAV, 8 kHz, \u00b5-law (G.711u)", takes: "Nextiva, Vonage Business, Verizon One Talk, Comcast Business, Amazon Connect" },
  "wav-8khz-alaw": { rate: 8000, codec: "alaw", ending: "wav", label: "WAV, 8 kHz, A-law (G.711a)", takes: "European lines and older PBXs" },
  "wav-16khz-16bit": { rate: 16000, codec: "pcm", ending: "wav", label: "WAV, 16 kHz, 16-bit, mono", takes: "HD voice: STARFACE, Swyx, Auerswald, Asterisk with G.722" },
  "asterisk-ulaw": { rate: 8000, codec: "ulaw", ending: "ulaw", raw: true, label: ".ulaw without a header", takes: "Asterisk's sounds folder" },
  "asterisk-alaw": { rate: 8000, codec: "alaw", ending: "alaw", raw: true, label: ".alaw without a header", takes: "Asterisk's sounds folder, on A-law trunks" },
  "asterisk-sln16": { rate: 16000, codec: "pcm", ending: "sln16", raw: true, label: ".sln16 without a header", takes: "Asterisk's sounds folder, for HD calls" },
};

/** One 16-bit sample as 8 bits of \u00b5-law (ITU-T G.711). */
export function toUlaw(sample) {
  const sign = sample < 0 ? 0x80 : 0;
  const x = Math.min(32635, Math.abs(sample)) + 132;
  const exponent = Math.floor(Math.log2(x)) - 7;
  return ~(sign | (exponent << 4) | ((x >> (exponent + 3)) & 15)) & 255;
}

/** One 16-bit sample as 8 bits of A-law (ITU-T G.711). */
export function toAlaw(sample) {
  const sign = sample >= 0 ? 0x80 : 0;
  const x = Math.min(32767, sample >= 0 ? sample : -sample - 1);
  const exponent = x < 256 ? 0 : Math.floor(Math.log2(x)) - 7;
  const mantissa = exponent === 0 ? x >> 4 : (x >> (exponent + 3)) & 15;
  return (sign | (exponent << 4) | mantissa) ^ 0x55;
}

const gcd = (a, b) => (b ? gcd(b, a % b) : a);
const ZEROS = 24;
const blackman = (x) => 0.42 + 0.5 * Math.cos(Math.PI * x) + 0.08 * Math.cos(2 * Math.PI * x);

/**
 * A new sample rate, with everything the new rate cannot carry taken out first (a windowed sinc). Without that step every "s" above 4 kHz
 * folds back into the voice as a hiss: Chrome's own conversion leaves a 5 kHz tone at -0.4 dB, this one at -103 dB.
 */
export function resample(x, from, to) {
  if (from === to) return x;
  const g = gcd(from, to);
  const up = to / g;
  const down = from / g;
  const cut = Math.min(1, to / from) * 0.92;
  const half = Math.ceil(ZEROS / cut);
  const weights = Array.from({ length: up }, (_, phase) => {
    const at = phase / up;
    const w = new Float32Array(half * 2);
    let sum = 0;
    for (let k = 0; k < w.length; k++) {
      const t = k - half + 1 - at;
      const p = Math.PI * t * cut;
      w[k] = Math.abs(t) >= half ? 0 : (p ? Math.sin(p) / p : 1) * blackman(t / half);
      sum += w[k];
    }
    for (let k = 0; k < w.length; k++) w[k] /= sum;
    return w;
  });
  const out = new Float32Array(Math.ceil((x.length * up) / down));
  for (let i = 0; i < out.length; i++) {
    const step = i * down;
    const base = Math.floor(step / up) - half + 1;
    const w = weights[step % up];
    let sum = 0;
    for (let k = Math.max(0, -base), end = Math.min(w.length, x.length - base); k < end; k++) sum += x[base + k] * w[k];
    out[i] = sum;
  }
  return out;
}

/** The silence around a recording cut to a quarter of a second before and just under half a second after, its loudness that of the others, never past full scale. */
export function level(x, rate, { loudness = 0.13, quiet = 0.012, lead = 0.25, tail = 0.45 } = {}) {
  let first = 0;
  let last = x.length - 1;
  while (first < last && Math.abs(x[first]) < quiet) first++;
  while (last > first && Math.abs(x[last]) < quiet) last--;
  let sum = 0;
  let n = 0;
  let top = 0;
  for (let i = first; i <= last; i++) {
    const v = Math.abs(x[i]);
    if (v > top) top = v;
    if (v >= quiet) {
      sum += v * v;
      n++;
    }
  }
  const gain = n ? Math.min(4, loudness / Math.sqrt(sum / n), 0.95 / top) : 1;
  const before = Math.round(lead * rate);
  const out = new Float32Array(before + (last - first + 1) + Math.round(tail * rate));
  for (let i = first; i <= last; i++) out[before + i - first] = x[i] * gain;
  return out;
}

/** One recording as one of FORMATS. */
export function encode(samples, rate, format) {
  const f = FORMATS[format];
  if (!f) throw new Error(`No such format: ${format}`);
  const x = resample(samples, rate, f.rate);
  const bytes = f.codec === "pcm" ? 2 : 1;
  const start = f.raw ? 0 : f.codec === "pcm" ? 44 : 58;
  const out = new DataView(new ArrayBuffer(start + x.length * bytes));
  const word = (at, s) => [...s].forEach((c, i) => out.setUint8(at + i, c.charCodeAt(0)));
  if (!f.raw) {
    word(0, "RIFF");
    out.setUint32(4, out.byteLength - 8, true);
    word(8, "WAVEfmt ");
    out.setUint32(16, f.codec === "pcm" ? 16 : 18, true);
    out.setUint16(20, { pcm: 1, alaw: 6, ulaw: 7 }[f.codec], true);
    out.setUint16(22, 1, true);
    out.setUint32(24, f.rate, true);
    out.setUint32(28, f.rate * bytes, true);
    out.setUint16(32, bytes, true);
    out.setUint16(34, bytes * 8, true);
    if (f.codec !== "pcm") {
      word(38, "fact");
      out.setUint32(42, 4, true);
      out.setUint32(46, x.length, true);
    }
    word(start - 8, "data");
    out.setUint32(start - 4, x.length * bytes, true);
  }
  for (let i = 0; i < x.length; i++) {
    const s = Math.round(Math.max(-1, Math.min(1, x[i])) * 0x7fff);
    if (f.codec === "pcm") out.setInt16(start + i * 2, s, true);
    else out.setUint8(start + i, f.codec === "ulaw" ? toUlaw(s) : toAlaw(s));
  }
  return new Uint8Array(out.buffer);
}

const TABLE = Uint32Array.from({ length: 256 }, (_, n) => {
  let c = n;
  for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
  return c >>> 0;
});
const crcOf = (b) => {
  let c = 0xffffffff;
  for (let i = 0; i < b.length; i++) c = TABLE[(c ^ b[i]) & 255] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
};

/** One ZIP of [{ path, bytes }], stored and not squeezed. Names are ASCII. */
export function zip(files) {
  const parts = [];
  const index = [];
  let at = 0;
  const u16 = (v) => [v & 255, (v >> 8) & 255];
  const u32 = (v) => [v & 255, (v >>> 8) & 255, (v >>> 16) & 255, (v >>> 24) & 255];
  for (const f of files) {
    const name = new TextEncoder().encode(f.path);
    const facts = [...u16(20), ...u16(0), ...u16(0), ...u16(0), ...u16(0x21), ...u32(crcOf(f.bytes)), ...u32(f.bytes.length), ...u32(f.bytes.length), ...u16(name.length), ...u16(0)];
    parts.push(Uint8Array.from([...u32(0x04034b50), ...facts, ...name]), f.bytes);
    index.push(Uint8Array.from([...u32(0x02014b50), ...u16(20), ...facts, ...u16(0), ...u16(0), ...u16(0), ...u32(0), ...u32(at), ...name]));
    at += 30 + name.length + f.bytes.length;
  }
  const size = index.reduce((a, b) => a + b.length, 0);
  const end = Uint8Array.from([...u32(0x06054b50), ...u16(0), ...u16(0), ...u16(files.length), ...u16(files.length), ...u32(size), ...u32(at), ...u16(0)]);
  const out = new Uint8Array(at + size + end.length);
  let o = 0;
  for (const p of [...parts, ...index, end]) {
    out.set(p, o);
    o += p.length;
  }
  return out;
}

/** Lower case letters, figures and dashes: Asterisk plays a file by its bare name, and some systems turn anything else away. */
export const fileName = (s) =>
  s
    .replace(/\.[a-z0-9]{2,5}$/i, "")
    .normalize("NFKD")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "") || "recording";
