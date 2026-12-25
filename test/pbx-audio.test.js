import test from "node:test";
import assert from "node:assert/strict";
import { encode, fileName, FORMATS, level, resample, toAlaw, toUlaw, zip } from "../pbx-audio.js";

const tone = (hz, rate = 44100, seconds = 1) => Float32Array.from({ length: rate * seconds }, (_, i) => 0.5 * Math.sin((2 * Math.PI * hz * i) / rate));
const loud = (x) => {
  const y = x.slice(400, -400);
  return Math.sqrt((2 * y.reduce((a, v) => a + v * v, 0)) / y.length);
};

test("G.711 gives the values of the standard's own tables", () => {
  assert.equal(toUlaw(0), 0xff);
  assert.equal(toUlaw(32767), 0x80);
  assert.equal(toUlaw(-32768), 0x00);
  assert.equal(toUlaw(1000), 0xce);
  assert.equal(toAlaw(0), 0xd5);
  assert.equal(toAlaw(32767), 0xaa);
  assert.equal(toAlaw(-32768), 0x2a);
  assert.equal(toAlaw(1000), 0xfa);
});

test("a voice stays, what a phone line cannot carry goes", () => {
  assert.ok(Math.abs(loud(resample(tone(1000), 44100, 8000)) - 0.5) < 0.01);
  assert.ok(Math.abs(loud(resample(tone(3300, 48000), 48000, 8000)) - 0.5) < 0.02);
  assert.ok(loud(resample(tone(5000), 44100, 8000)) < 0.0005);
});

test("every format has the header and the length it says", () => {
  for (const [name, f] of Object.entries(FORMATS)) {
    const b = encode(tone(440), 44100, name);
    const sound = f.rate * (f.codec === "pcm" ? 2 : 1);
    if (f.raw) assert.equal(b.length, sound, name);
    else {
      const v = new DataView(b.buffer);
      assert.equal(String.fromCharCode(...b.slice(0, 4)), "RIFF");
      assert.equal(v.getUint32(4, true), b.length - 8);
      assert.equal(v.getUint16(20, true), { pcm: 1, alaw: 6, ulaw: 7 }[f.codec]);
      assert.equal(v.getUint32(24, true), f.rate);
      assert.equal(b.length, sound + (f.codec === "pcm" ? 44 : 58), name);
    }
  }
  assert.throws(() => encode(tone(440), 44100, "mp4"));
});

test("a quiet recording and a loud one come out alike, with even silence around them", () => {
  const pad = (x) => Float32Array.from([...new Float32Array(44100), ...x, ...new Float32Array(90000)]);
  const a = level(pad(tone(440).map((v) => v * 0.2)), 44100);
  const b = level(pad(tone(440)), 44100);
  assert.ok(Math.abs(loud(a) - loud(b)) < 0.01);
  assert.ok(Math.abs(a.length / 44100 - 1.7) < 0.01);
});

test("a ZIP that opens, and names every phone system takes", () => {
  const z = zip([{ path: "a/b.txt", bytes: new TextEncoder().encode("hello") }]);
  const v = new DataView(z.buffer);
  assert.equal(v.getUint32(0, true), 0x04034b50);
  assert.equal(v.getUint32(14, true), 0x3610a686);
  assert.equal(v.getUint32(z.length - 22, true), 0x06054b50);
  assert.equal(fileName("Main Menü (new).mp3"), "main-menu-new");
});
