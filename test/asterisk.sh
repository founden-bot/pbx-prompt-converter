#!/bin/bash
# Loads both dialplans into a running Asterisk and rings them on a holiday, on a working day, and on a day that is switched off.
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
sudo systemctl stop asterisk 2>/dev/null || true
sounds=/usr/share/asterisk/sounds/en
[ -d /var/lib/asterisk/sounds/en ] && sounds=/var/lib/asterisk/sounds/en
sudo mkdir -p "$sounds/holidays-2027"
# Half a second of silence under every name the dialplans play.
for f in $(grep -ho 'file)=closed[a-z0-9-]*' "$here"/holidays-2027/asterisk-*.conf | cut -d= -f2 | sort -u); do
  head -c 4000 /dev/zero | tr '\0' '\377' | sudo tee "$sounds/holidays-2027/$f.ulaw" >/dev/null
done
sudo cp "$here"/holidays-2027/asterisk-*.conf /etc/asterisk/
sudo tee /etc/asterisk/extensions.conf >/dev/null <<'CONF'
#include asterisk-us.conf
#include asterisk-uk.conf
[test]
exten => us-holiday,1,Set(CLOSED_TEST_DAY=2027-07-05)
 same => n,GoSub(closed-2027-us,s,1(100@default))
 same => n,Verbose(1,us-holiday came back)
exten => us-workday,1,Set(CLOSED_TEST_DAY=2027-07-06)
 same => n,GoSub(closed-2027-us,s,1(100@default))
 same => n,Verbose(1,us-workday came back)
exten => us-off,1,Set(CLOSED_TEST_DAY=2027-10-11)
 same => n,GoSub(closed-2027-us,s,1(100@default))
 same => n,Verbose(1,us-off came back)
exten => us-today,1,GoSub(closed-2027-us,s,1(100@default))
 same => n,Verbose(1,us-today came back)
exten => uk-holiday,1,Set(CLOSED_TEST_DAY=2027-12-28)
 same => n,GoSub(closed-2027-uk,s,1(100@default))
 same => n,Verbose(1,uk-holiday came back)
CONF
printf '[general]\nformat=wav\n[default]\n100 => 1234,Office\n' | sudo tee /etc/asterisk/voicemail.conf >/dev/null
printf '\nnoload => app_voicemail_imap.so\nnoload => app_voicemail_odbc.so\nload => app_voicemail.so\n' | sudo tee -a /etc/asterisk/modules.conf >/dev/null
log=$(mktemp)
sudo asterisk -cvvvvv -n >"$log" 2>&1 </dev/null &
for _ in $(seq 60); do sudo asterisk -rx "core waitfullybooted" >/dev/null 2>&1 && break; sleep 1; done
sudo asterisk -rx "module load app_voicemail.so" || true
sudo asterisk -rx "module show like voicemail" || true
sudo asterisk -rx "dialplan show closed-2027-us" | grep -q "GotoIf" || { cat "$log"; echo "the US dialplan did not load"; exit 1; }
for call in us-holiday us-workday us-off us-today uk-holiday; do sudo asterisk -rx "channel originate Local/$call@test/n application Wait 6"; done
sleep 9
sudo asterisk -rx "core stop now" || true
sed -i 's/\x1b\[[0-9;]*m//g' "$log" # its colours stand between a word and its bracket
said() { grep -aEq -- "$1" "$log" || { grep -aE "closed-2027|came back|VoiceMail|WARNING|ERROR" "$log" | tail -60; echo "missing: $1"; exit 1; }; }
never() { ! grep -aEq -- "$1" "$log" || { echo "should not be there: $1"; exit 1; }; }
said "Playing 'holidays-2027/closed-2027-07-05-independence-day"
said "Playing 'holidays-2027/closed-2027-12-28-boxing-day"
said "us-workday came back"
said "us-off came back"
never "us-holiday came back"
never "uk-holiday came back"
said "VoiceMail.*100@default,s"
[ "$(date +%Y)" != 2026 ] || said "us-today came back"
echo "asterisk: both dialplans play the right day and let a working day through"
