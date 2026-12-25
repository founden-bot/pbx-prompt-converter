# pbx-prompt-converter

Zero-dependency Python CLI and library for VoIP engineers, IT/MSP firms, and PBX installers preparing 2027 phone-tree audio across **24 business phone systems** (3CX, FreePBX, Asterisk, RingCentral, Quo/OpenPhone, Twilio, Zoom Phone, Nextiva, Vonage, Teams Phone, Webex, Amazon Connect, FusionPBX, Yeastar, Grandstream, Weave, and more).

Works on **Python 3.9 through 3.13+** with zero C extensions and no `audioop` dependency.

## Why this exists

Phone trunks carry 8,000 samples/second (4 kHz Nyquist). Naive downsampling drops samples without low-pass filtering, folding sibilant voice frequencies above 4 kHz back into the speech band as harsh telephone hiss. `pbx-prompt-converter` applies a Blackman-Harris windowed-sinc anti-aliasing filter before downsampling, normalizes speech RMS loudness, trims excess leading silence, and writes standards-compliant RIFF headers (including the `fact` chunk required for G.711 u-law / A-law WAV files).

## Install

```bash
pip install "git+https://github.com/founden-bot/pbx-prompt-converter.git#subdirectory=python"
```

## CLI Quick Start

### 1. Convert one file or a whole client folder

```bash
# Convert a folder of client prompts for 3CX (8 kHz 16-bit mono WAV)
pbx-convert convert ./client-prompts/ --system 3cx --out ./dist-3cx/

# Export all 7 telephony formats (8 kHz PCM, G.711 u-law/A-law WAV, 16 kHz WAV, Asterisk .ulaw/.alaw/.sln16)
pbx-convert convert ./client-prompts/ --all-formats --out ./dist-all/

# Convert a single recording for Nextiva / Vonage / Amazon Connect (8 kHz 8-bit u-law WAV)
pbx-convert convert greeting.wav --format wav-8khz-ulaw --out ./dist/
```

### 2. Look up verified upload paths for 24 phone systems

```bash
pbx-convert systems
pbx-convert systems nextiva
pbx-convert systems --json
```

### 3. Generate 2027 observed holiday closures (US, UK, Germany)

In 2027, US Independence Day falls on Sunday July 4 (observed Monday July 5), Juneteenth falls on Saturday June 19 (observed Friday June 18), and Christmas falls on Saturday December 25 (observed Friday December 24).

```bash
# Table of observed 2027 closed days + auto-computed reopen dates
pbx-convert holidays --country us --open 1,2,3,4,5

# Ready-to-paste Asterisk GotoIfTime subroutine
pbx-convert holidays --country us --format asterisk > closed-2027-us.conf

# RFC 5545 iCalendar (.ics) for FreePBX Remote iCal Calendar / 3CX / Google Calendar
pbx-convert holidays --country us --format ics > closed-2027-us.ics
```

## Python Library Usage

```python
from pathlib import Path
from pbx_prompt_converter import convert_wav_file, observed_holidays_2027, find_system

# Convert a 48 kHz studio WAV to headerless Asterisk .ulaw
convert_wav_file(Path("main-menu.wav"), Path("01-main-menu.ulaw"), "asterisk-ulaw")

# Inspect observed 2027 holiday dates for an office open Mon-Sat
holidays = observed_holidays_2027("us", open_days=(1, 2, 3, 4, 5, 6))
print(holidays[0])

# Look up 3CX format specs
print(find_system("3cx"))
```

## Need ready-to-upload 2027 recordings for 1 to 10 client offices?

- **For IT/MSPs, VoIP resellers & multi-location practices:** [2027 Phone Audio Packs for 10 Client Offices ($249 once, $24.90/office)](https://aireceptionists.cc/msp-phone-recordings): generates matching IVR menus, after-hours greetings, every 2027 observed holiday, and CC0 licence-free hold music in one voice, with separate shareable client pages, 12 months of free edits, and all 5 PBX folders in one ZIP. Single-office packs are $49 once.
- **Browser batch converter (no install, works offline):** [aireceptionists.cc/phone-audio-converter](https://aireceptionists.cc/phone-audio-converter)
- **54 free generic 2027 US & UK holiday WAVs/MP3s:** [aireceptionists.cc/holiday-phone-greetings](https://aireceptionists.cc/holiday-phone-greetings)
- **AI receptionist rollout planner for installers & MSPs:** [aireceptionists.cc/for-installers](https://aireceptionists.cc/for-installers)

## License

MIT: maintained by [AIreceptionists.cc](https://aireceptionists.cc) (`O-mega Enterprise, Inc.`). Source repository: [github.com/founden-bot/pbx-prompt-converter](https://github.com/founden-bot/pbx-prompt-converter).
