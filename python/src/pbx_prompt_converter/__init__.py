"""Zero-dependency telephony audio converter, 24-system PBX format directory, and 2027 holiday scheduler."""

from .audio import (
    FORMATS,
    convert_wav_bytes,
    convert_wav_file,
    encode_alaw_sample,
    encode_pbx,
    encode_ulaw_sample,
    level_samples,
    resample_antialiased,
)
from .holidays import HOLIDAYS_2027, observed_holidays_2027, render_asterisk_dialplan, render_ics
from .systems import PBX_SYSTEMS, find_system

__version__ = "2027.1.0"
__all__ = [
    "__version__",
    "FORMATS",
    "PBX_SYSTEMS",
    "HOLIDAYS_2027",
    "convert_wav_bytes",
    "convert_wav_file",
    "encode_alaw_sample",
    "encode_pbx",
    "encode_ulaw_sample",
    "level_samples",
    "resample_antialiased",
    "find_system",
    "observed_holidays_2027",
    "render_asterisk_dialplan",
    "render_ics",
]
