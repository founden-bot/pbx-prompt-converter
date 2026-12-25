import io
import math
import struct
import tempfile
import unittest
import wave
from pathlib import Path

from pbx_prompt_converter import (
    FORMATS,
    PBX_SYSTEMS,
    convert_wav_bytes,
    convert_wav_file,
    encode_alaw_sample,
    encode_ulaw_sample,
    find_system,
    observed_holidays_2027,
    render_asterisk_dialplan,
    render_ics,
    resample_antialiased,
)
from pbx_prompt_converter.cli import main as cli_main


def make_sine_wav(freq_hz: float, rate: int = 48000, duration: float = 0.25) -> bytes:
    n = int(rate * duration)
    pcm = [int(round(0.8 * 32767 * math.sin(2.0 * math.pi * freq_hz * i / rate))) for i in range(n)]
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        wf.writeframes(struct.pack(f"<{n}h", *pcm))
    return buf.getvalue()


class TestPbxPromptConverter(unittest.TestCase):
    def test_antialiased_filter_rejects_5khz_keeps_1khz(self):
        rate = 48000
        n = 24000
        s1k = [math.sin(2.0 * math.pi * 1000.0 * i / rate) for i in range(n)]
        s5k = [math.sin(2.0 * math.pi * 5000.0 * i / rate) for i in range(n)]
        y1k = resample_antialiased(s1k, rate, 8000)[200:-200]
        y5k = resample_antialiased(s5k, rate, 8000)[200:-200]
        rms1 = math.sqrt(sum(v * v for v in y1k) / len(y1k))
        rms5 = math.sqrt(sum(v * v for v in y5k) / len(y5k))
        self.assertGreater(rms1, 0.65)
        self.assertLess(rms5, 0.002)

    def test_all_formats_headers_and_sizes(self):
        src = make_sine_wav(1000.0, rate=48000, duration=0.2)
        for fmt in FORMATS:
            out = convert_wav_bytes(src, fmt, level=False)
            self.assertGreater(len(out), 1000, fmt)
            if fmt.startswith("wav-"):
                self.assertEqual(out[:4], b"RIFF", fmt)
                self.assertEqual(out[8:12], b"WAVE", fmt)
            if fmt == "wav-8khz-ulaw":
                self.assertIn(b"fact", out[:64])
                self.assertEqual(struct.unpack_from("<H", out, 20)[0], 7)
            if fmt == "wav-8khz-alaw":
                self.assertIn(b"fact", out[:64])
                self.assertEqual(struct.unpack_from("<H", out, 20)[0], 6)

    def test_g711_endpoints(self):
        self.assertEqual(encode_ulaw_sample(0), 0xFF)
        self.assertNotEqual(encode_ulaw_sample(10000), encode_ulaw_sample(-10000))
        self.assertNotEqual(encode_alaw_sample(10000), encode_alaw_sample(-10000))

    def test_systems_and_holidays_2027(self):
        self.assertEqual(len(PBX_SYSTEMS), 24)
        self.assertEqual(find_system("3cx")[0]["recommended_format"], "wav-8khz-16bit")
        self.assertEqual(find_system("nextiva")[0]["recommended_format"], "wav-8khz-ulaw")
        us = {h["id"]: h for h in observed_holidays_2027("us", (1, 2, 3, 4, 5))}
        self.assertEqual(us["independence-day"]["closed_on"], "2027-07-05")
        self.assertEqual(us["independence-day"]["reopens_on"], "2027-07-06")
        self.assertEqual(us["christmas"]["closed_on"], "2027-12-24")
        self.assertEqual(us["juneteenth"]["closed_on"], "2027-06-18")
        self.assertIn("GotoIfTime(*,*,5,jul?play-independence-day)", render_asterisk_dialplan("us"))
        self.assertIn("DTSTART;VALUE=DATE:20270705", render_ics("us"))

    def test_cli_batch_directory(self):
        with tempfile.TemporaryDirectory() as td:
            in_dir = Path(td) / "in"
            out_dir = Path(td) / "out"
            in_dir.mkdir()
            (in_dir / "Main Menu.wav").write_bytes(make_sine_wav(1000.0, 16000, 0.1))
            rc = cli_main(["convert", str(in_dir), "--all-formats", "--out", str(out_dir)])
            self.assertEqual(rc, 0)
            self.assertTrue((out_dir / "wav-8khz-16bit" / "main-menu.wav").exists())
            self.assertTrue((out_dir / "asterisk-ulaw" / "main-menu.ulaw").exists())


if __name__ == "__main__":
    unittest.main()
