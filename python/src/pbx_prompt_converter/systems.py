"""Verified upload formats and admin paths for 24 business phone systems (checked 2026-12-25)."""

from __future__ import annotations

from typing import Dict, List, Optional

PBX_SYSTEMS: List[Dict[str, Optional[str]]] = [
    {"id": "ringcentral", "name": "RingCentral", "recommended_format": "wav-8khz-16bit", "accepts": "MP3 or WAV", "limit": None, "menu_path": "Admin Portal > Phone System > Company > Prompts Library > Import Prompts", "holiday_path": "Company call handling > Custom rule with holiday date"},
    {"id": "grasshopper", "name": "Grasshopper", "recommended_format": "wav-8khz-16bit", "accepts": "MP3, MP4, M4A (up to 5 MB, 2 min)", "limit": "5 MB / 2 min", "menu_path": "Admin portal > Settings > Greetings > Change Greeting", "holiday_path": "Settings > Greetings > Away Greeting"},
    {"id": "quo", "name": "Quo (OpenPhone)", "recommended_format": "wav-8khz-16bit", "accepts": "MP3 or WAV", "limit": None, "menu_path": "Call flow builder > Voicemail/Menu step > Change greeting > Upload", "holiday_path": "Temporary call flow for the holiday date"},
    {"id": "3cx", "name": "3CX", "recommended_format": "wav-8khz-16bit", "accepts": "WAV 8 kHz 16-bit mono", "limit": None, "menu_path": "Admin Console > Digital Receptionist > Prompt upload", "holiday_path": "Office Hours > Holidays tab (.wav upload)"},
    {"id": "freepbx", "name": "FreePBX / Sangoma", "recommended_format": "wav-8khz-16bit", "accepts": "WAV, ulaw, alaw, sln16, mp3 (multi-file or archive)", "limit": None, "menu_path": "Admin > System Recordings > Upload > assign in IVR / Announcements", "holiday_path": "Announcement + Time Condition / Remote iCal Calendar"},
    {"id": "asterisk", "name": "Asterisk", "recommended_format": "asterisk-ulaw", "accepts": "Headerless .ulaw, .alaw, .sln16, or 8 kHz WAV", "limit": None, "menu_path": "Copy to /var/lib/asterisk/sounds and call Playback(filename-without-ext)", "holiday_path": "GotoIfTime or GoSub date check in extensions.conf"},
    {"id": "twilio-studio", "name": "Twilio (Studio and TwiML)", "recommended_format": "wav-8khz-16bit", "accepts": "MP3 or WAV via Twilio Assets", "limit": None, "menu_path": "Twilio Assets > Studio Say/Play or TwiML <Play>", "holiday_path": None},
    {"id": "zoom-phone", "name": "Zoom Phone", "recommended_format": "wav-8khz-16bit", "accepts": "MP3 or WAV under 10 MB", "limit": "< 10 MB", "menu_path": "Web portal > Auto Receptionist > Greeting Prompt > Audio Library", "holiday_path": "Auto Receptionist > Holiday Hours > Manage"},
    {"id": "goto-connect", "name": "GoTo Connect", "recommended_format": "wav-8khz-ulaw", "accepts": "MP3, WAV, or ULAW up to 150 MB", "limit": "150 MB", "menu_path": "GoTo Admin > Phone system > Audio library > Add audio", "holiday_path": "Dial plan > Schedule node > When on Holiday > Play Sound Clip"},
    {"id": "teams-phone", "name": "Microsoft Teams Phone", "recommended_format": "wav-8khz-16bit", "accepts": "MP3 or WAV up to 5 MB", "limit": "5 MB", "menu_path": "Teams admin center > Auto attendants > Play an audio file", "holiday_path": "Auto attendant > Holidays call flow"},
    {"id": "nextiva", "name": "Nextiva", "recommended_format": "wav-8khz-ulaw", "accepts": "WAV 8 kHz 8-bit u-law mono under 2 MB", "limit": "< 2 MB", "menu_path": "Company & Locations > Voice Settings > Audio Files > Add greeting", "holiday_path": "Auto attendant > Holiday Schedule"},
    {"id": "8x8", "name": "8x8", "recommended_format": "wav-8khz-16bit", "accepts": ".au, .wav, .mp3 up to 5 MB", "limit": "5 MB", "menu_path": "Admin Console > Auto Attendants > Call Handling Menus > Weekdays", "holiday_path": "Call Handling Menus > Holidays"},
    {"id": "vonage", "name": "Vonage Business", "recommended_format": "wav-8khz-ulaw", "accepts": "WAV 8 kHz 8-bit u-law mono (6-8 MB) or MP3", "limit": "6-8 MB", "menu_path": "Virtual Receptionist > Schedule menu > Call Flow > Audio file", "holiday_path": None},
    {"id": "webex-calling", "name": "Webex Calling", "recommended_format": "wav-8khz-16bit", "accepts": "WAV 8 or 16 kHz mono up to 2 MB", "limit": "2 MB", "menu_path": "Control Hub > Auto Attendant > Business hours greeting > Custom", "holiday_path": "Auto Attendant > Holiday schedule"},
    {"id": "dialpad", "name": "Dialpad (Contact Center)", "recommended_format": "wav-8khz-16bit", "accepts": "MP3 or WAV", "limit": None, "menu_path": "Contact Center call routing > Welcome greeting > Upload", "holiday_path": "Holiday hours routing rules"},
    {"id": "google-voice", "name": "Google Voice for Workspace", "recommended_format": "wav-8khz-16bit", "accepts": "MP3 or WAV", "limit": None, "menu_path": "Admin console > Google Voice > Auto attendant > Upload your own audio", "holiday_path": "Auto attendant > Business Hours > Holiday closures"},
    {"id": "aircall", "name": "Aircall", "recommended_format": "wav-8khz-16bit", "accepts": "MP3 under 10 MB", "limit": "< 10 MB", "menu_path": "Dashboard > Numbers > Call distribution > Custom file", "holiday_path": None},
    {"id": "phone-com", "name": "Phone.com", "recommended_format": "wav-8khz-16bit", "accepts": "MP3 or WAV", "limit": None, "menu_path": "My.Phone.com > Menus > Upload audio file", "holiday_path": None},
    {"id": "yeastar-p-series", "name": "Yeastar P-Series", "recommended_format": "wav-8khz-16bit", "accepts": ".wav, .mp3, or .gsm up to 8 MB", "limit": "8 MB", "menu_path": "PBX Settings > Voice Prompt > Custom Prompt > Upload", "holiday_path": None},
    {"id": "grandstream-ucm", "name": "Grandstream UCM", "recommended_format": "wav-8khz-16bit", "accepts": ".mp3, .wav, .ulaw, .alaw, .gsm under 5 MB", "limit": "< 5 MB", "menu_path": "UCM web portal > Announcements / Custom Prompts > IVR", "holiday_path": None},
    {"id": "fusionpbx", "name": "FusionPBX", "recommended_format": "wav-8khz-16bit", "accepts": "WAV 8 kHz or 16 kHz 16-bit mono", "limit": None, "menu_path": "Apps > Recordings > Upload > assign in IVR menu", "holiday_path": None},
    {"id": "amazon-connect", "name": "Amazon Connect", "recommended_format": "wav-8khz-ulaw", "accepts": "WAV 8 kHz 8-bit u-law mono", "limit": None, "menu_path": "Routing > Prompts > Add prompt > Upload > Play prompt block", "holiday_path": "Hours of operation > Date override"},
    {"id": "weave", "name": "Weave", "recommended_format": "wav-8khz-16bit", "accepts": "MP3 or WAV", "limit": None, "menu_path": "Phone greetings > Upload > assign to phone tree or voicemail", "holiday_path": "Phones > Customization & Settings > Phone Overrides"},
    {"id": "verizon-one-talk", "name": "Verizon One Talk", "recommended_format": "wav-8khz-ulaw", "accepts": "WAV 8 kHz u-law mono up to 2 MB / 7 min", "limit": "2 MB / 7 min", "menu_path": "One Talk portal > Automated Receptionist > Business hours schedule", "holiday_path": "Automated Receptionist > Holidays schedule"},
]


def find_system(query: str) -> List[Dict[str, Optional[str]]]:
    q = query.strip().lower()
    if not q:
        return list(PBX_SYSTEMS)
    exact = [s for s in PBX_SYSTEMS if s["id"] == q or (s["name"] or "").lower() == q]
    if exact:
        return exact
    return [s for s in PBX_SYSTEMS if q in (s["id"] or "") or q in (s["name"] or "").lower()]
