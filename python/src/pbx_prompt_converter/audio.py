"""Pure-Python anti-aliased telephony resampler and ITU-T G.711 u-law/A-law encoder (no audioop required)."""

from __future__ import annotations

import io
import math
import struct
import wave
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple

FORMATS = (
    "wav-8khz-16bit",
    "wav-8khz-ulaw",
    "wav-8khz-alaw",
    "wav-16khz-16bit",
    "asterisk-ulaw",
    "asterisk-alaw",
    "asterisk-sln16",
)

FORMAT_EXTENSIONS = {
    "wav-8khz-16bit": "wav",
    "wav-8khz-ulaw": "wav",
    "wav-8khz-alaw": "wav",
    "wav-16khz-16bit": "wav",
    "asterisk-ulaw": "ulaw",
    "asterisk-alaw": "alaw",
    "asterisk-sln16": "sln16",
}


def encode_ulaw_sample(sample: int) -> int:
    """Encode a 16-bit signed linear PCM sample into ITU-T G.711 u-law (8-bit)."""
    bias = 0x84
    clip = 32635
    sign = 0x80 if sample < 0 else 0
    if sample < 0:
        sample = -sample
    if sample > clip:
        sample = clip
    sample += bias
    exponent = 7
    exp_mask = 0x4000
    while exponent > 0 and (sample & exp_mask) == 0:
        exponent -= 1
        exp_mask >>= 1
    mantissa = (sample >> (exponent + 3)) & 0x0F
    return (~(sign | (exponent << 4) | mantissa)) & 0xFF


def encode_alaw_sample(sample: int) -> int:
    """Encode a 16-bit signed linear PCM sample into ITU-T G.711 A-law (8-bit)."""
    clip = 32635
    sign = 0x00 if sample < 0 else 0x80
    if sample < 0:
        sample = -sample
    if sample > clip:
        sample = clip
    if sample >= 256:
        exponent = 7
        exp_mask = 0x4000
        while exponent > 1 and (sample & exp_mask) == 0:
            exponent -= 1
            exp_mask >>= 1
        mantissa = (sample >> (exponent + 3)) & 0x0F
        alaw = sign | (exponent << 4) | mantissa
    else:
        alaw = sign | (sample >> 4)
    return (alaw ^ 0x55) & 0xFF


def _blackman_harris(n: int, length: int) -> float:
    x = 2.0 * math.pi * n / (length - 1)
    return 0.35875 - 0.48829 * math.cos(x) + 0.14128 * math.cos(2.0 * x) - 0.01168 * math.cos(3.0 * x)


def resample_antialiased(samples: Sequence[float], src_rate: int, dst_rate: int, half_width: int = 24) -> List[float]:
    """Resample mono float samples [-1.0, 1.0] with a Blackman-Harris windowed-sinc anti-aliasing low-pass filter."""
    if not samples or src_rate == dst_rate:
        return list(samples)
    ratio = dst_rate / src_rate
    out_len = max(1, int(round(len(samples) * ratio)))
    # Band-limit slightly below Nyquist (0.43 * dst_rate) to eliminate >4 kHz foldback hiss on 8 kHz trunks.
    cutoff = min(0.43 * ratio, 0.48) if dst_rate < src_rate else 0.48
    scale = 2.0 * cutoff
    radius = int(math.ceil(half_width / max(ratio, 0.05))) if dst_rate < src_rate else half_width
    radius = min(radius, 96)
    win_len = 2 * radius + 1
    n_in = len(samples)
    step = src_rate / dst_rate
    out: List[float] = [0.0] * out_len

    # Fast path for exact integer decimation ratios (e.g. 48k -> 8k, 16k -> 8k, 48k -> 16k).
    if src_rate % dst_rate == 0:
        dec = src_rate // dst_rate
        kernel: List[float] = []
        k_sum = 0.0
        for idx in range(win_len):
            offset = idx - radius
            if offset == 0:
                sinc = scale
            else:
                sinc = math.sin(2.0 * math.pi * cutoff * offset) / (math.pi * offset)
            val = sinc * _blackman_harris(idx, win_len)
            kernel.append(val)
            k_sum += val
        inv_sum = 1.0 / k_sum if k_sum else 1.0
        kernel = [k * inv_sum for k in kernel]
        for i in range(out_len):
            center = i * dec
            acc = 0.0
            start = max(0, center - radius)
            end = min(n_in - 1, center + radius)
            k_offset = radius - center
            for j in range(start, end + 1):
                acc += samples[j] * kernel[j + k_offset]
            out[i] = max(-1.0, min(1.0, acc))
        return out

    # General rational resampling (e.g. 44.1 kHz -> 8 kHz or 16 kHz).
    for i in range(out_len):
        center = i * step
        c_int = int(math.floor(center))
        start = max(0, c_int - radius)
        end = min(n_in - 1, c_int + radius)
        acc = 0.0
        w_sum = 0.0
        for j in range(start, end + 1):
            d = j - center
            if abs(d) < 1e-9:
                sinc = scale
            else:
                sinc = math.sin(2.0 * math.pi * cutoff * d) / (math.pi * d)
            pos = d + radius
            if 0.0 <= pos <= (win_len - 1):
                x = 2.0 * math.pi * pos / (win_len - 1)
                win = 0.35875 - 0.48829 * math.cos(x) + 0.14128 * math.cos(2.0 * x) - 0.01168 * math.cos(3.0 * x)
            else:
                win = 0.0
            w = sinc * win
            acc += samples[j] * w
            w_sum += w
        val = acc / w_sum if abs(w_sum) > 1e-12 else 0.0
        out[i] = max(-1.0, min(1.0, val))
    return out


def level_samples(samples: Sequence[float], target_rms: float = 0.18, trim_lead_sec: float = 0.25, sample_rate: int = 8000) -> List[float]:
    """Normalize speech RMS loudness (peak-safe) and trim excess leading silence to 250 ms."""
    if not samples:
        return []
    # Find first audible sample (> -42 dBFS)
    thresh = 0.008
    first = 0
    for i, s in enumerate(samples):
        if abs(s) >= thresh:
            first = i
            break
    keep_lead = int(trim_lead_sec * sample_rate)
    start = max(0, first - keep_lead)
    trimmed = list(samples[start:])
    if not trimmed:
        return list(samples)
    sq = sum(s * s for s in trimmed)
    rms = math.sqrt(sq / len(trimmed))
    if rms < 1e-6:
        return trimmed
    peak = max(abs(s) for s in trimmed)
    gain = min(target_rms / rms, 0.92 / max(peak, 1e-6), 8.0)
    return [max(-1.0, min(1.0, s * gain)) for s in trimmed]


def _float_to_i16(samples: Iterable[float]) -> List[int]:
    return [max(-32768, min(32767, int(round(s * 32767.0)))) for s in samples]


def _build_pcm_wav(pcm: Sequence[int], sample_rate: int) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(struct.pack(f"<{len(pcm)}h", *pcm))
    return buf.getvalue()


def _build_g711_wav(payload: bytes, sample_rate: int, format_tag: int) -> bytes:
    """Build a standards-compliant RIFF WAV with fmt (tag 7=u-law or 6=A-law) and mandatory fact chunk."""
    num_samples = len(payload)
    fmt_chunk = struct.pack(
        "<4sIHHIIHHH",
        b"fmt ",
        18,
        format_tag,
        1,
        sample_rate,
        sample_rate,
        1,
        8,
        0,
    )
    fact_chunk = struct.pack("<4sII", b"fact", 4, num_samples)
    pad = b"\x00" if (num_samples % 2 == 1) else b""
    data_chunk = struct.pack("<4sI", b"data", num_samples) + payload + pad
    body = b"WAVE" + fmt_chunk + fact_chunk + data_chunk
    return struct.pack("<4sI", b"RIFF", len(body)) + body


def read_wav_mono(data: bytes) -> Tuple[List[float], int]:
    """Read an uncompressed 8/16/24-bit PCM WAV into mono floats in [-1.0, 1.0]."""
    with wave.open(io.BytesIO(data), "rb") as wf:
        channels = wf.getnchannels()
        width = wf.getsampwidth()
        rate = wf.getframerate()
        nframes = wf.getnframes()
        raw = wf.readframes(nframes)

    if width == 2:
        total = nframes * channels
        vals = struct.unpack(f"<{total}h", raw)
        scale = 32768.0
    elif width == 1:
        vals = [b - 128 for b in raw]
        scale = 128.0
    elif width == 3:
        vals = []
        for i in range(0, len(raw), 3):
            b0, b1, b2 = raw[i], raw[i + 1], raw[i + 2]
            v = b0 | (b1 << 8) | (b2 << 16)
            if v & 0x800000:
                v -= 0x1000000
            vals.append(v)
        scale = 8388608.0
    else:
        raise ValueError(f"Unsupported WAV sample width: {width} bytes (use 8, 16, or 24-bit PCM WAV)")

    if channels == 1:
        return [v / scale for v in vals], rate
    mono: List[float] = []
    inv = 1.0 / (channels * scale)
    for i in range(0, len(vals), channels):
        mono.append(sum(vals[i : i + channels]) * inv)
    return mono, rate


def encode_pbx(samples: Sequence[float], src_rate: int, fmt: str, level: bool = True) -> bytes:
    """Convert mono float samples into any supported PBX audio format."""
    if fmt not in FORMATS:
        raise ValueError(f"Unknown format '{fmt}'. Expected one of: {', '.join(FORMATS)}")
    dst_rate = 16000 if fmt in ("wav-16khz-16bit", "asterisk-sln16") else 8000
    work = level_samples(samples, sample_rate=src_rate) if level else list(samples)
    res = resample_antialiased(work, src_rate, dst_rate)
    pcm = _float_to_i16(res)

    if fmt == "wav-8khz-16bit":
        return _build_pcm_wav(pcm, 8000)
    if fmt == "wav-16khz-16bit":
        return _build_pcm_wav(pcm, 16000)
    if fmt == "asterisk-sln16":
        return struct.pack(f"<{len(pcm)}h", *pcm)
    if fmt in ("wav-8khz-ulaw", "asterisk-ulaw"):
        payload = bytes(encode_ulaw_sample(s) for s in pcm)
        return payload if fmt == "asterisk-ulaw" else _build_g711_wav(payload, 8000, 7)
    if fmt in ("wav-8khz-alaw", "asterisk-alaw"):
        payload = bytes(encode_alaw_sample(s) for s in pcm)
        return payload if fmt == "asterisk-alaw" else _build_g711_wav(payload, 8000, 6)
    raise AssertionError(fmt)


def convert_wav_bytes(data: bytes, fmt: str, level: bool = True) -> bytes:
    samples, rate = read_wav_mono(data)
    return encode_pbx(samples, rate, fmt, level=level)


def convert_wav_file(src: Path, dst: Path, fmt: str, level: bool = True) -> Path:
    out = convert_wav_bytes(src.read_bytes(), fmt, level=level)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(out)
    return dst
