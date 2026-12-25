export const SYSTEMS_CHECKED = "2026-12-25";
export const PBX_SYSTEMS = [
  {
    "id": "ringcentral",
    "name": "RingCentral",
    "save": "MP3",
    "formatId": "wav-8khz-16bit",
    "limit": null,
    "where": "Admin Portal, Phone System, Company, Prompts Library, then Import Prompts. Open your IVR menu and pick it under Prompt.",
    "closed": "Company call handling: a custom rule with the holiday's date that plays its own greeting."
  },
  {
    "id": "grasshopper",
    "name": "Grasshopper",
    "save": "MP3",
    "formatId": "wav-8khz-16bit",
    "limit": "5 MB and 2 minutes",
    "where": "Admin portal, Settings, Greetings. Press Change Greeting beside the main greeting and upload it.",
    "closed": "Settings, Greetings, Change Greeting for the Away Greeting. Under Options, choose Play when we are closed or on vacation."
  },
  {
    "id": "quo",
    "name": "Quo (OpenPhone)",
    "save": "MP3",
    "formatId": "wav-8khz-16bit",
    "limit": null,
    "where": "Call flow builder. Select the voicemail or menu step, press Change greeting, New greeting, and upload the file.",
    "closed": "A temporary call flow for the holiday, with the holiday's recording on its voicemail step."
  },
  {
    "id": "3cx",
    "name": "3CX",
    "save": "WAV",
    "formatId": "wav-8khz-16bit",
    "limit": null,
    "where": "Admin Console, your Digital Receptionist. Upload it as the prompt of the menu.",
    "closed": "Office Hours, Holidays tab. Add the day and upload its recording as a .wav."
  },
  {
    "id": "freepbx",
    "name": "FreePBX / Sangoma",
    "save": "WAV",
    "formatId": "wav-8khz-16bit",
    "limit": null,
    "where": "Admin, System Recordings: drop the files in, several at once. Then pick each in the IVR and Announcements modules.",
    "closed": "Make an Announcement with the day's recording, and send that day's calls to it with a time condition."
  },
  {
    "id": "asterisk",
    "name": "Asterisk",
    "save": "Asterisk .ulaw",
    "formatId": "asterisk-ulaw",
    "limit": null,
    "where": "Copy the folder into the sounds directory (/var/lib/asterisk/sounds on most systems) and play a file by its name without the ending: Playback(01-main-menu).",
    "closed": "GotoIfTime on the day's date in the dialplan, then Playback of that day's file."
  },
  {
    "id": "twilio-studio",
    "name": "Twilio (Studio and TwiML)",
    "save": "MP3",
    "formatId": "wav-8khz-16bit",
    "limit": null,
    "where": "Upload it to Twilio Assets. In Studio, add Say/Play, choose Play a Message and paste its address; in TwiML, put the address inside <Play>.",
    "closed": null
  },
  {
    "id": "zoom-phone",
    "name": "Zoom Phone",
    "save": "MP3",
    "formatId": "wav-8khz-16bit",
    "limit": "Less than 10 MB",
    "where": "Web portal, auto receptionist settings, Greeting Prompt, Audio Library, then upload it.",
    "closed": "Auto receptionist, Holiday Hours, Manage. Add the days and choose what plays."
  },
  {
    "id": "goto-connect",
    "name": "GoTo Connect",
    "save": "MP3",
    "formatId": "wav-8khz-16bit",
    "limit": "150 MB",
    "where": "GoTo Admin, Phone system, Audio library, Add audio.",
    "closed": "In the dial plan, the Schedule node's When on Holiday path: a Play Sound Clip with the day's recording."
  },
  {
    "id": "teams-phone",
    "name": "Microsoft Teams Phone",
    "save": "MP3",
    "formatId": "wav-8khz-16bit",
    "limit": "5 MB",
    "where": "Teams admin center, Auto attendants. Under greeting, choose Play an audio file and upload it.",
    "closed": "Auto attendant, Holidays call flow. Add the holiday and choose its greeting."
  },
  {
    "id": "nextiva",
    "name": "Nextiva",
    "save": "WAV (µ-law)",
    "formatId": "wav-8khz-ulaw",
    "limit": "Under 2 MB",
    "where": "Company & Locations, the location's Voice Settings, Audio Files, Add greeting. Then assign it in the auto attendant's Business Hours Menu.",
    "closed": "The auto attendant's Holiday Schedule, then the greeting in its menu."
  },
  {
    "id": "8x8",
    "name": "8x8",
    "save": "MP3",
    "formatId": "wav-8khz-16bit",
    "limit": "5 MB",
    "where": "Admin Console, Auto Attendants, Edit, Call Handling Menus, Weekdays. Press Change beside the audio file, then Create Audio Files.",
    "closed": "The same place under Holidays, with a holiday schedule."
  },
  {
    "id": "vonage",
    "name": "Vonage Business",
    "save": "WAV (µ-law)",
    "formatId": "wav-8khz-ulaw",
    "limit": "6 to 8 MB",
    "where": "Virtual Receptionist, the schedule's menu, Edit, Call Flow. Set Greeting Mode to Audio file and press the upload icon.",
    "closed": null
  },
  {
    "id": "webex-calling",
    "name": "Webex Calling",
    "save": "WAV",
    "formatId": "wav-8khz-16bit",
    "limit": "2 MB",
    "where": "Control Hub, the auto attendant, Edit business hours greeting. Choose Custom and upload it.",
    "closed": "The auto attendant's holiday schedule, then its after-hours and holiday greeting."
  },
  {
    "id": "dialpad",
    "name": "Dialpad (Contact Center)",
    "save": "MP3",
    "formatId": "wav-8khz-16bit",
    "limit": null,
    "where": "Contact Center call routing, Welcome greeting: upload your existing audio file for open or closed hours.",
    "closed": "The same place, under the holiday hours routing rules."
  },
  {
    "id": "google-voice",
    "name": "Google Voice for Workspace",
    "save": "MP3",
    "formatId": "wav-8khz-16bit",
    "limit": null,
    "where": "Admin console, Google Voice, the auto attendant. Under the welcome message, choose Upload your own audio.",
    "closed": "The auto attendant's Business Hours, Holiday closures. Callers hear the after-hours message on those days."
  },
  {
    "id": "aircall",
    "name": "Aircall",
    "save": "MP3",
    "formatId": "wav-8khz-16bit",
    "limit": "Under 10 MB",
    "where": "Numbers in the Aircall Dashboard, your number, its call distribution. Choose Custom file on the message.",
    "closed": null
  },
  {
    "id": "phone-com",
    "name": "Phone.com",
    "save": "MP3",
    "formatId": "wav-8khz-16bit",
    "limit": null,
    "where": "Menus in My.Phone.com. On the menu's greeting, choose Upload audio file.",
    "closed": null
  },
  {
    "id": "yeastar-p-series",
    "name": "Yeastar P-Series",
    "save": "MP3",
    "formatId": "wav-8khz-16bit",
    "limit": "8 MB",
    "where": "PBX Settings, Voice Prompt, Custom Prompt, Upload. Then pick it in the IVR.",
    "closed": null
  },
  {
    "id": "grandstream-ucm",
    "name": "Grandstream UCM",
    "save": "MP3",
    "formatId": "wav-8khz-16bit",
    "limit": "Less than 5 MB",
    "where": "The announcements and custom prompts of the UCM web portal, then the IVR that plays them.",
    "closed": null
  },
  {
    "id": "fusionpbx",
    "name": "FusionPBX",
    "save": "WAV",
    "formatId": "wav-8khz-16bit",
    "limit": null,
    "where": "Apps, Recordings, then Upload. Then pick it as the greeting of the IVR menu.",
    "closed": null
  },
  {
    "id": "amazon-connect",
    "name": "Amazon Connect",
    "save": "WAV (µ-law)",
    "formatId": "wav-8khz-ulaw",
    "limit": null,
    "where": "Routing, Prompts, Add prompt, Upload. Then play it with a Play prompt block in the flow.",
    "closed": "Hours of operation: an override for the date, checked at the start of the flow."
  },
  {
    "id": "weave",
    "name": "Weave",
    "save": "MP3",
    "formatId": "wav-8khz-16bit",
    "limit": null,
    "where": "Phone greetings: upload it, then assign it to the phone tree or the voicemail box.",
    "closed": "Phones, Customization & Settings, Phone Overrides: For Holidays or Closures."
  },
  {
    "id": "verizon-one-talk",
    "name": "Verizon One Talk",
    "save": "WAV (µ-law)",
    "formatId": "wav-8khz-ulaw",
    "limit": "2 MB and 7 minutes",
    "where": "The One Talk portal, Automated Receptionist: the greeting of the business hours schedule.",
    "closed": "The same place, on the holidays schedule."
  }
];
