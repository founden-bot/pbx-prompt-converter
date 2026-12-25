"""2027 observed holiday closure calculator, Asterisk GotoIfTime dialplan generator, and iCalendar exporter."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Dict, List, Sequence

# Observed public holidays for 2027 (US OPM, UK gov.uk England & Wales, Germany DGB).
HOLIDAYS_2027: Dict[str, List[Dict[str, object]]] = {
    "us": [
        {"id": "new-years-day", "label": "New Year's Day", "date": "2027-01-01", "observed_mf": "2027-01-01"},
        {"id": "mlk-day", "label": "Martin Luther King Jr. Day", "date": "2027-01-18", "observed_mf": "2027-01-18"},
        {"id": "presidents-day", "label": "Presidents' Day", "date": "2027-02-15", "observed_mf": "2027-02-15"},
        {"id": "memorial-day", "label": "Memorial Day", "date": "2027-05-31", "observed_mf": "2027-05-31"},
        {"id": "juneteenth", "label": "Juneteenth", "date": "2027-06-19", "observed_mf": "2027-06-18"},
        {"id": "independence-day", "label": "Independence Day", "date": "2027-07-04", "observed_mf": "2027-07-05"},
        {"id": "labor-day", "label": "Labor Day", "date": "2027-09-06", "observed_mf": "2027-09-06"},
        {"id": "columbus-day", "label": "Columbus Day", "date": "2027-10-11", "observed_mf": "2027-10-11"},
        {"id": "veterans-day", "label": "Veterans Day", "date": "2027-11-11", "observed_mf": "2027-11-11"},
        {"id": "thanksgiving", "label": "Thanksgiving", "date": "2027-11-25", "observed_mf": "2027-11-25"},
        {"id": "christmas", "label": "Christmas Day", "date": "2027-12-25", "observed_mf": "2027-12-24"},
    ],
    "uk": [
        {"id": "new-years-day", "label": "New Year's Day", "date": "2027-01-01", "observed_mf": "2027-01-01"},
        {"id": "good-friday", "label": "Good Friday", "date": "2027-03-26", "observed_mf": "2027-03-26"},
        {"id": "easter-monday", "label": "Easter Monday", "date": "2027-03-29", "observed_mf": "2027-03-29"},
        {"id": "early-may", "label": "Early May bank holiday", "date": "2027-05-03", "observed_mf": "2027-05-03"},
        {"id": "spring", "label": "Spring bank holiday", "date": "2027-05-31", "observed_mf": "2027-05-31"},
        {"id": "summer", "label": "Summer bank holiday", "date": "2027-08-30", "observed_mf": "2027-08-30"},
        {"id": "christmas", "label": "Christmas Day (substitute)", "date": "2027-12-27", "observed_mf": "2027-12-27"},
        {"id": "boxing-day", "label": "Boxing Day (substitute)", "date": "2027-12-28", "observed_mf": "2027-12-28"},
    ],
    "de": [
        {"id": "neujahr", "label": "Neujahr", "date": "2027-01-01", "observed_mf": "2027-01-01"},
        {"id": "karfreitag", "label": "Karfreitag", "date": "2027-03-26", "observed_mf": "2027-03-26"},
        {"id": "ostermontag", "label": "Ostermontag", "date": "2027-03-29", "observed_mf": "2027-03-29"},
        {"id": "christi-himmelfahrt", "label": "Christi Himmelfahrt", "date": "2027-05-06", "observed_mf": "2027-05-06"},
        {"id": "pfingstmontag", "label": "Pfingstmontag", "date": "2027-05-17", "observed_mf": "2027-05-17"},
        {"id": "tag-der-deutschen-einheit", "label": "Tag der Deutschen Einheit", "date": "2027-10-03", "observed_mf": "2027-10-03"},
        {"id": "erster-weihnachtstag", "label": "1. Weihnachtstag", "date": "2027-12-25", "observed_mf": "2027-12-25"},
        {"id": "zweiter-weihnachtstag", "label": "2. Weihnachtstag", "date": "2027-12-26", "observed_mf": "2027-12-26"},
    ],
}


def _js_weekday(d: date) -> int:
    # 0 = Sunday, 1 = Monday, ..., 6 = Saturday
    return (d.weekday() + 1) % 7


def observed_holidays_2027(country: str = "us", open_days: Sequence[int] = (1, 2, 3, 4, 5)) -> List[Dict[str, str]]:
    """Return observed 2027 closed days and computed next open day for an office's open weekdays (0=Sun..6=Sat)."""
    c = country.lower()
    if c not in HOLIDAYS_2027:
        raise ValueError(f"Unsupported country '{country}'. Choose from: us, uk, de")
    open_set = set(open_days)
    kept: List[Dict[str, str]] = []
    for row in HOLIDAYS_2027[c]:
        actual = date.fromisoformat(str(row["date"]))
        obs = date.fromisoformat(str(row["observed_mf"]))
        use = actual if _js_weekday(actual) in open_set else (obs if _js_weekday(obs) in open_set else None)
        if use is None:
            continue
        kept.append({"id": str(row["id"]), "label": str(row["label"]), "closed_on": use.isoformat(), "actual_date": actual.isoformat()})

    closed_dates = {item["closed_on"] for item in kept}
    for item in kept:
        nxt = date.fromisoformat(item["closed_on"]) + timedelta(days=1)
        for _ in range(14):
            if _js_weekday(nxt) in open_set and nxt.isoformat() not in closed_dates:
                item["reopens_on"] = nxt.isoformat()
                break
            nxt += timedelta(days=1)
        else:
            item["reopens_on"] = ""
    return kept


def render_asterisk_dialplan(country: str = "us", open_days: Sequence[int] = (1, 2, 3, 4, 5), context: str = "closed-2027") -> str:
    """Generate an Asterisk GotoIfTime subroutine checking all observed 2027 holiday closures."""
    months = ["", "jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
    rows = observed_holidays_2027(country, open_days)
    lines = [
        f"; Generated by pbx-prompt-converter (https://aireceptionists.cc/msp-phone-recordings)",
        f"[{context}-{country.lower()}]",
        "exten => s,1,NoOp(Check 2027 holiday closures)",
    ]
    for r in rows:
        d = date.fromisoformat(r["closed_on"])
        prompt = f"closed-{r['closed_on']}-{r['id']}"
        lines.append(f" same => n,GotoIfTime(*,*,{d.day},{months[d.month]}?play-{r['id']})")
    lines.append(" same => n,Return()")
    for r in rows:
        prompt = f"closed-{r['closed_on']}-{r['id']}"
        lines.append(f" same => n(play-{r['id']}),Answer()")
        lines.append(f" same => n,Playback({prompt})")
        lines.append(" same => n,VoiceMail(${ARG1},u)")
        lines.append(" same => n,Hangup()")
    return "\n".join(lines) + "\n"


def render_ics(country: str = "us", open_days: Sequence[int] = (1, 2, 3, 4, 5)) -> str:
    """Generate an RFC 5545 iCalendar (.ics) file for FreePBX / 3CX / Google Calendar holiday imports."""
    rows = observed_holidays_2027(country, open_days)
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//AIreceptionists.cc//pbx-prompt-converter 2027//EN",
        f"X-WR-CALNAME:Business Phone Holidays 2027 ({country.upper()})",
    ]
    for r in rows:
        d = date.fromisoformat(r["closed_on"])
        nxt = d + timedelta(days=1)
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:{country.lower()}-{r['id']}-2027@aireceptionists.cc",
            f"DTSTART;VALUE=DATE:{d.strftime('%Y%m%d')}",
            f"DTEND;VALUE=DATE:{nxt.strftime('%Y%m%d')}",
            f"SUMMARY:{r['label']} (Closed)",
            f"DESCRIPTION:Reopens {r['reopens_on']}. Full 2027 phone audio packs: https://aireceptionists.cc/msp-phone-recordings",
            "END:VEVENT",
        ])
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"
