"""Command-line interface for pbx-prompt-converter (pbx-convert)."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import List, Optional

from .audio import FORMAT_EXTENSIONS, FORMATS, convert_wav_file
from .holidays import observed_holidays_2027, render_asterisk_dialplan, render_ics
from .systems import PBX_SYSTEMS, find_system


def _slug(stem: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-")
    return s or "prompt"


def _cmd_convert(args: argparse.Namespace) -> int:
    src = Path(args.input)
    if not src.exists():
        print(f"Error: input path not found: {src}", file=sys.stderr)
        return 1
    out_dir = Path(args.out)

    fmts: List[str]
    if args.all_formats:
        fmts = list(FORMATS)
    elif args.system:
        matched = find_system(args.system)
        if not matched:
            print(f"Error: unknown phone system '{args.system}'. Run 'pbx-convert systems' to list all 24.", file=sys.stderr)
            return 1
        fmts = [str(matched[0]["recommended_format"])]
    else:
        fmts = [args.format]

    wavs = sorted(src.rglob("*.wav")) if src.is_dir() else [src]
    if not wavs:
        print(f"Error: no .wav files found in {src}", file=sys.stderr)
        return 1

    count = 0
    for wav in wavs:
        rel_parent = wav.parent.relative_to(src) if src.is_dir() else Path(".")
        base_name = _slug(wav.stem)
        for fmt in fmts:
            ext = FORMAT_EXTENSIONS[fmt]
            sub = Path(fmt) / rel_parent if len(fmts) > 1 else rel_parent
            dst = out_dir / sub / f"{base_name}.{ext}"
            convert_wav_file(wav, dst, fmt, level=not args.no_level)
            count += 1
            print(f"wrote {dst}")
    print(f"Done: converted {len(wavs)} source file(s) into {count} PBX prompt file(s).")
    return 0


def _cmd_systems(args: argparse.Namespace) -> int:
    rows = find_system(args.query or "")
    if args.json:
        print(json.dumps(rows, indent=2))
        return 0
    if not rows:
        print(f"No phone system matched '{args.query}'.", file=sys.stderr)
        return 1
    for s in rows:
        print(f"{s['name']} ({s['id']}) -> {s['recommended_format']} | accepts: {s['accepts']}")
        print(f"  Menu:    {s['menu_path']}")
        if s["holiday_path"]:
            print(f"  Holiday: {s['holiday_path']}")
    return 0


def _cmd_holidays(args: argparse.Namespace) -> int:
    open_days = [int(x.strip()) for x in args.open.split(",") if x.strip()]
    if args.output_format == "asterisk":
        print(render_asterisk_dialplan(args.country, open_days), end="")
    elif args.output_format == "ics":
        print(render_ics(args.country, open_days), end="")
    elif args.output_format == "json":
        print(json.dumps(observed_holidays_2027(args.country, open_days), indent=2))
    else:
        for r in observed_holidays_2027(args.country, open_days):
            print(f"{r['closed_on']}  {r['label']:<28}  reopens {r['reopens_on']}")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="pbx-convert",
        description="Zero-dependency PBX audio converter, 24-system format directory, and 2027 holiday scheduler (by AIreceptionists.cc).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_conv = sub.add_parser("convert", help="Convert one WAV file or a whole client folder into PBX formats.")
    p_conv.add_argument("input", help="Source .wav file or directory of .wav files.")
    p_conv.add_argument("-o", "--out", default="./pbx-out", help="Output directory (default: ./pbx-out).")
    p_conv.add_argument("-f", "--format", choices=FORMATS, default="wav-8khz-16bit", help="Target PBX audio format.")
    p_conv.add_argument("-s", "--system", help="Pick target format by phone system name (e.g. 3cx, asterisk, nextiva, ringcentral).")
    p_conv.add_argument("--all-formats", action="store_true", help="Export all 7 PBX formats into separate subfolders.")
    p_conv.add_argument("--no-level", action="store_true", help="Disable automatic RMS loudness levelling and silence trimming.")
    p_conv.set_defaults(func=_cmd_convert)

    p_sys = sub.add_parser("systems", help="Look up verified upload formats and admin paths for 24 phone systems.")
    p_sys.add_argument("query", nargs="?", default="", help="Optional phone system filter (e.g. 3cx, freepbx, nextiva).")
    p_sys.add_argument("--json", action="store_true", help="Output JSON.")
    p_sys.set_defaults(func=_cmd_systems)

    p_hol = sub.add_parser("holidays", help="Compute 2027 observed holiday closures, Asterisk GotoIfTime dialplans, or .ics calendars.")
    p_hol.add_argument("--country", choices=["us", "uk", "de"], default="us", help="Holiday calendar (default: us).")
    p_hol.add_argument("--open", default="1,2,3,4,5", help="Open weekdays as 0=Sun..6=Sat (default: 1,2,3,4,5).")
    p_hol.add_argument("--format", dest="output_format", choices=["table", "asterisk", "ics", "json"], default="table")
    p_hol.set_defaults(func=_cmd_holidays)

    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
