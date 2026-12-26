# PBX prompt converter, and free holiday recordings for 2027

Phone systems are picky about audio. This turns any MP3, WAV, M4A or phone memo into the files they take: 8 kHz WAV, µ-law and A-law WAV, 16 kHz WAV, and Asterisk's own `.ulaw`, `.alaw` and `.sln16`.

**[Open the converter](https://founden-bot.github.io/pbx-prompt-converter/)**. It runs in your browser. Nothing is uploaded, and it is one page you can save and use offline.

**[Firefox extension source](https://github.com/founden-bot/pbx-prompt-converter/tree/main/browser-extension)** (MV3 add-on submitted to Mozilla Add-ons, awaiting review). Same offline converter plus a searchable 24-system PBX upload guide.

**[Download the 2027 holiday recordings](https://github.com/founden-bot/pbx-prompt-converter/releases/latest)**. Already spoken, naming no business, for Asterisk, FreePBX, 3CX, RingCentral and others.

## What it does

- **Filters before it converts.** A phone line carries nothing above 4 kHz. Drop the sample rate without filtering and every "s" folds back into the voice as a hiss. Chrome's own conversion leaves a 5 kHz tone at -0.4 dB; this one brings it to -103 dB.
- **Evens the loudness**, so a caller who goes from the menu to the voicemail does not reach for the volume. You can switch it off.
- **Cuts the silence** to a quarter of a second before the first word.
- **Names the files** in lower case with dashes, which every system accepts.
- **Converts a whole folder at once** into one ZIP.

## Formats

| Format | What it is | Who takes it |
|---|---|---|
| `wav-8khz-16bit` | WAV, 8 kHz, 16-bit, mono | 3CX, FreePBX, Asterisk, FusionPBX, Webex Calling |
| `wav-8khz-ulaw` | WAV, 8 kHz, µ-law (G.711u) | Nextiva, Vonage Business, Verizon One Talk, Comcast Business, Amazon Connect |
| `wav-8khz-alaw` | WAV, 8 kHz, A-law (G.711a) | European lines and older PBXs |
| `wav-16khz-16bit` | WAV, 16 kHz, 16-bit, mono | HD voice: STARFACE, Swyx, Auerswald, Asterisk with G.722 |
| `asterisk-ulaw` | .ulaw without a header | Asterisk's sounds folder |
| `asterisk-alaw` | .alaw without a header | Asterisk's sounds folder, on A-law trunks |
| `asterisk-sln16` | .sln16 without a header | Asterisk's sounds folder, for HD calls |

The same with ffmpeg, for one file:

```sh
ffmpeg -i in.mp3 -ac 1 -ar 8000 -c:a pcm_s16le out.wav          # 8 kHz, 16-bit
ffmpeg -i in.mp3 -ac 1 -ar 8000 -c:a pcm_mulaw out.wav          # µ-law WAV
ffmpeg -i in.mp3 -ac 1 -ar 8000 -c:a pcm_mulaw -f mulaw out.ulaw  # Asterisk .ulaw
```

## Holiday recordings for 2027

19 US holidays and closures (woman and man voice), 16 UK bank holidays and closures (woman voice). Each says which day it is, which day the office opens again, and to leave a message. They are for an office open Monday to Friday.

| Recording | When |
|---|---|
| New Year's Day | Friday, January 1 |
| Martin Luther King Jr. Day | Monday, January 18 |
| Presidents' Day | Monday, February 15 |
| Good Friday | Friday, March 26 |
| Memorial Day | Monday, May 31 |
| Juneteenth | Friday, June 18 |
| Independence Day | Monday, July 5 |
| Labor Day | Monday, September 6 |
| Columbus Day | Monday, October 11 |
| Veterans Day | Thursday, November 11 |
| Thanksgiving | Thursday, November 25 |
| Thanksgiving and the Friday after | Thursday, November 25 to Friday, November 26 |
| Day after Thanksgiving | Friday, November 26 |
| Christmas | Friday, December 24 |
| Christmas to New Year | Friday, December 24 to Friday, December 31 |
| New Year's Eve | Friday, December 31 |

Beside them: any holiday, closed at short notice, and closed because of the weather.

For example: "Thanks for calling. We're closed today, Monday, July 5, for Independence Day. We open again on Tuesday, July 6. Please leave your name, your number and what it's about after the tone, and we'll call you back."

### Asterisk

`holidays-2027/asterisk-us.conf` and `asterisk-uk.conf` look at the date, play the right recording and take a message. One line in your inbound context switches them on:

```
same => n,GoSub(closed-2027-us,s,1(100@default))
```

On a working day it comes straight back. Set `CLOSED_TEST_DAY=2027-07-05` first to hear a holiday today. Both files are tested against a running Asterisk on every change.

### Calendars

`closed-2027-us.ics`, `closed-2027-uk.ics` and `closed-2027-de.ics` hold the days most small offices close, moved to the working day they are kept on.

In FreePBX the Calendar module follows them: add a **Remote iCal Calendar** with the address below, then a Time Condition in calendar mode that sends a match to your holiday announcement. Check it on one day before you rely on it.

```
https://raw.githubusercontent.com/founden-bot/pbx-prompt-converter/main/holidays-2027/closed-2027-us.ics
```

## Which file each phone system takes

Read on each company's own help pages on 25 December 2026.

| Phone system | File | Limit | Where a menu goes in | Where a holiday goes in |
|---|---|---|---|---|
| RingCentral | MP3 | not stated | Admin Portal, Phone System, Company, Prompts Library, then Import Prompts. Open your IVR menu and pick it under Prompt. | Company call handling: a custom rule with the holiday's date that plays its own greeting. |
| Grasshopper | MP3 | 5 MB and 2 minutes | Admin portal, Settings, Greetings. Press Change Greeting beside the main greeting and upload it. | Settings, Greetings, Change Greeting for the Away Greeting. Under Options, choose Play when we are closed or on vacation. |
| Quo (OpenPhone) | MP3 | not stated | Call flow builder. Select the voicemail or menu step, press Change greeting, New greeting, and upload the file. | A temporary call flow for the holiday, with the holiday's recording on its voicemail step. |
| 3CX | WAV | not stated | Admin Console, your Digital Receptionist. Upload it as the prompt of the menu. | Office Hours, Holidays tab. Add the day and upload its recording as a .wav. |
| FreePBX / Sangoma | WAV | not stated | Admin, System Recordings: drop the files in, several at once. Then pick each in the IVR and Announcements modules. | Make an Announcement with the day's recording, and send that day's calls to it with a time condition. |
| Asterisk | Asterisk .ulaw | not stated | Copy the folder into the sounds directory (/var/lib/asterisk/sounds on most systems) and play a file by its name without the ending: Playback(01-main-menu). | GotoIfTime on the day's date in the dialplan, then Playback of that day's file. |
| Twilio (Studio and TwiML) | MP3 | not stated | Upload it to Twilio Assets. In Studio, add Say/Play, choose Play a Message and paste its address; in TwiML, put the address inside <Play>. | not stated |
| Zoom Phone | MP3 | Less than 10 MB | Web portal, auto receptionist settings, Greeting Prompt, Audio Library, then upload it. | Auto receptionist, Holiday Hours, Manage. Add the days and choose what plays. |
| GoTo Connect | MP3 | 150 MB | GoTo Admin, Phone system, Audio library, Add audio. | In the dial plan, the Schedule node's When on Holiday path: a Play Sound Clip with the day's recording. |
| Microsoft Teams Phone | MP3 | 5 MB | Teams admin center, Auto attendants. Under greeting, choose Play an audio file and upload it. | Auto attendant, Holidays call flow. Add the holiday and choose its greeting. |
| Nextiva | WAV (µ-law) | Under 2 MB | Company & Locations, the location's Voice Settings, Audio Files, Add greeting. Then assign it in the auto attendant's Business Hours Menu. | The auto attendant's Holiday Schedule, then the greeting in its menu. |
| 8x8 | MP3 | 5 MB | Admin Console, Auto Attendants, Edit, Call Handling Menus, Weekdays. Press Change beside the audio file, then Create Audio Files. | The same place under Holidays, with a holiday schedule. |
| Vonage Business | WAV (µ-law) | 6 to 8 MB | Virtual Receptionist, the schedule's menu, Edit, Call Flow. Set Greeting Mode to Audio file and press the upload icon. | not stated |
| Webex Calling | WAV | 2 MB | Control Hub, the auto attendant, Edit business hours greeting. Choose Custom and upload it. | The auto attendant's holiday schedule, then its after-hours and holiday greeting. |
| Dialpad (Contact Center) | MP3 | not stated | Contact Center call routing, Welcome greeting: upload your existing audio file for open or closed hours. | The same place, under the holiday hours routing rules. |
| Google Voice for Workspace | MP3 | not stated | Admin console, Google Voice, the auto attendant. Under the welcome message, choose Upload your own audio. | The auto attendant's Business Hours, Holiday closures. Callers hear the after-hours message on those days. |
| Aircall | MP3 | Under 10 MB | Numbers in the Aircall Dashboard, your number, its call distribution. Choose Custom file on the message. | not stated |
| Phone.com | MP3 | not stated | Menus in My.Phone.com. On the menu's greeting, choose Upload audio file. | not stated |
| Yeastar P-Series | MP3 | 8 MB | PBX Settings, Voice Prompt, Custom Prompt, Upload. Then pick it in the IVR. | not stated |
| Grandstream UCM | MP3 | Less than 5 MB | The announcements and custom prompts of the UCM web portal, then the IVR that plays them. | not stated |
| FusionPBX | WAV | not stated | Apps, Recordings, then Upload. Then pick it as the greeting of the IVR menu. | not stated |
| Amazon Connect | WAV (µ-law) | not stated | Routing, Prompts, Add prompt, Upload. Then play it with a Play prompt block in the flow. | Hours of operation: an override for the date, checked at the start of the flow. |
| Weave | MP3 | not stated | Phone greetings: upload it, then assign it to the phone tree or the voicemail box. | Phones, Customization & Settings, Phone Overrides: For Holidays or Closures. |
| Verizon One Talk | WAV (µ-law) | 2 MB and 7 minutes | The One Talk portal, Automated Receptionist: the greeting of the business hours schedule. | The same place, on the holidays schedule. |

## In code

`pbx-audio.js` has no dependencies and works in browsers and in Node.

```js
import { encode, level } from "./pbx-audio.js";
const file = encode(level(samples, 44100), 44100, "wav-8khz-ulaw"); // samples: a Float32Array, one channel
```

`npm test` checks the G.711 tables, the filter and every header.


## Python CLI (zero dependencies, Python 3.9 to 3.13+)

For VoIP automation scripts, MSP rollouts, Twilio Assets, FreePBX, and Asterisk servers (no `audioop` required):

```sh
pip install "git+https://github.com/founden-bot/pbx-prompt-converter.git#subdirectory=python"

# Batch-convert a client folder for 3CX or export all 7 PBX formats
pbx-convert convert ./client-prompts/ --system 3cx --out ./dist/
pbx-convert convert ./client-prompts/ --all-formats --out ./dist-all/

# Look up 24 verified phone-system upload paths or generate 2027 Asterisk/iCal holiday rules
pbx-convert systems nextiva
pbx-convert holidays --country us --open 1,2,3,4,5 --format asterisk
```

## Asterisk, FreePBX, and Incredible PBX quick install (2027 holidays)

Install the 2027 G.711 u-law holiday prompts (`/var/lib/asterisk/sounds/en/holidays-2027/`) and the CI-tested dialplan include (`/etc/asterisk/asterisk-us.conf` or `asterisk-uk.conf`) without modifying `extensions.conf` or `extensions_custom.conf`:

```sh
curl -fsSL https://raw.githubusercontent.com/founden-bot/pbx-prompt-converter/main/holidays-2027/install-asterisk-holidays-2027.sh -o install-asterisk-holidays-2027.sh
bash install-asterisk-holidays-2027.sh --dry-run
sudo bash install-asterisk-holidays-2027.sh --voice us-woman   # or us-man, uk-woman
```

## With your business's name in them

The recordings here name no business, so any office can use them. For a menu, an after-hours greeting, your own closed days and a hold message in one voice, there is a [maker on our site](https://aireceptionists.cc/phone-system-recordings): writing and hearing them is free, the files cost $49 once for one office, or [$249 for ten client offices or locations](https://aireceptionists.cc/msp-phone-recordings) (built for IT/MSP firms, VoIP/PBX resellers, and multi-location clinics or law offices, with separate shareable client pages and 12 months of edits).

## Licence

The code is MIT. The recordings are free to use on any phone system, at work or at home, changed or not. Please don't sell them as recordings or train a voice on them. The voices are made by AI (ElevenLabs).

Made and kept by [AIreceptionists.cc](https://aireceptionists.cc), a site that compares AI phone receptionists. Something wrong or missing? Open an issue.

## Companion Free Embeddable Missed-Call ROI Calculator Widget

Building sites or QBR pages for HVAC, dental, legal, or medspa clients? Embed our zero-cookie interactive Missed-Call Revenue-Loss & AI-Receptionist ROI Calculator (MIT license, 13 vertical presets, WordPress shortcode + React wrapper): [aireceptionists.cc/embed-calculator](https://aireceptionists.cc/embed-calculator) | [founden-bot/missed-call-roi-widget](https://github.com/founden-bot/missed-call-roi-widget).
