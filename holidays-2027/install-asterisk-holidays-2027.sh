#!/usr/bin/env bash
# Install 2027 observed-holiday G.711 u-law (.ulaw) prompts and Asterisk dialplan
# for Asterisk, FreePBX, and Incredible PBX.
#
# Source: https://github.com/founden-bot/pbx-prompt-converter (MIT)
# Never modifies extensions.conf or extensions_custom.conf automatically.

set -euo pipefail

VOICE="us-woman"
SOUNDS_DIR="/var/lib/asterisk/sounds/en/holidays-2027"
CONF_DIR="/etc/asterisk"
DRY_RUN=0
RELEASE_BASE="https://github.com/founden-bot/pbx-prompt-converter/releases/download/v2027.1"
RAW_BASE="https://raw.githubusercontent.com/founden-bot/pbx-prompt-converter/main/holidays-2027"

usage() {
  cat <<USAGE
Usage: $(basename "$0") [options]

Options:
  --voice <name>       us-woman (default), us-man, or uk-woman
  --sounds-dir <path>  Target Asterisk sounds directory
                       (default: /var/lib/asterisk/sounds/en/holidays-2027)
  --conf-dir <path>    Target Asterisk config directory
                       (default: /etc/asterisk)
  --dry-run            Download and verify files in a temp directory without
                       writing to sounds-dir or conf-dir
  -h, --help           Show this help text
USAGE
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --voice)
      VOICE="${2:-}"
      shift 2
      ;;
    --sounds-dir)
      SOUNDS_DIR="${2:-}"
      shift 2
      ;;
    --conf-dir)
      CONF_DIR="${2:-}"
      shift 2
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

case "$VOICE" in
  us-woman)
    ZIP_NAME="holiday-recordings-2027-us-woman.zip"
    CONF_NAME="asterisk-us.conf"
    CONTEXT_NAME="closed-2027-us"
    SAMPLE_TEST_DAY="2027-07-05"
    ;;
  us-man)
    ZIP_NAME="holiday-recordings-2027-us-man.zip"
    CONF_NAME="asterisk-us.conf"
    CONTEXT_NAME="closed-2027-us"
    SAMPLE_TEST_DAY="2027-07-05"
    ;;
  uk-woman)
    ZIP_NAME="holiday-recordings-2027-uk-british-woman.zip"
    CONF_NAME="asterisk-uk.conf"
    CONTEXT_NAME="closed-2027-uk"
    SAMPLE_TEST_DAY="2027-05-03"
    ;;
  *)
    echo "Unsupported --voice '$VOICE'. Choose us-woman, us-man, or uk-woman." >&2
    exit 1
    ;;
esac

for bin in curl unzip; do
  if ! command -v "$bin" >/dev/null 2>&1; then
    echo "Required command not found: $bin" >&2
    exit 1
  fi
done

STAGE_DIR="$(mktemp -d)"
cleanup() { rm -rf "$STAGE_DIR"; }
trap cleanup EXIT

echo "Downloading $ZIP_NAME and $CONF_NAME..."
curl -fsSL "$RELEASE_BASE/$ZIP_NAME" -o "$STAGE_DIR/$ZIP_NAME"
curl -fsSL "$RAW_BASE/$CONF_NAME" -o "$STAGE_DIR/$CONF_NAME"

mkdir -p "$STAGE_DIR/ulaw"
unzip -q -j "$STAGE_DIR/$ZIP_NAME" "asterisk-ulaw/*.ulaw" -d "$STAGE_DIR/ulaw"

ULAW_COUNT=$(find "$STAGE_DIR/ulaw" -maxdepth 1 -name '*.ulaw' -size +0c | wc -l | tr -d ' ')
if [ "$ULAW_COUNT" -lt 15 ]; then
  echo "Expected at least 15 non-empty .ulaw prompts, found $ULAW_COUNT." >&2
  exit 1
fi

echo "Verified $ULAW_COUNT non-empty .ulaw files and $CONF_NAME."

if [ "$DRY_RUN" -eq 1 ]; then
  echo ""
  echo "[dry-run] Would install $ULAW_COUNT .ulaw files into: $SOUNDS_DIR"
  ls -1 "$STAGE_DIR/ulaw" | sed 's/^/  /'
  echo "[dry-run] Would install dialplan include into: $CONF_DIR/$CONF_NAME"
  echo "[dry-run] No system files were modified."
  exit 0
fi

mkdir -p "$SOUNDS_DIR" "$CONF_DIR"
cp "$STAGE_DIR/ulaw/"*.ulaw "$SOUNDS_DIR/"
chmod 644 "$SOUNDS_DIR/"*.ulaw

cp "$STAGE_DIR/$CONF_NAME" "$CONF_DIR/$CONF_NAME"
chmod 644 "$CONF_DIR/$CONF_NAME"

if [ "$(id -u)" -eq 0 ] && id -u asterisk >/dev/null 2>&1; then
  chown -R asterisk:asterisk "$SOUNDS_DIR"
  chown asterisk:asterisk "$CONF_DIR/$CONF_NAME"
fi

TARGET_EXT="extensions.conf"
if [ -f "$CONF_DIR/extensions_custom.conf" ]; then
  TARGET_EXT="extensions_custom.conf"
fi

cat <<NEXT

Installed:
  - $ULAW_COUNT G.711 u-law prompts in $SOUNDS_DIR
  - Dialplan subroutine in $CONF_DIR/$CONF_NAME

Next steps (no existing Asterisk config was modified):
  1. Add this line to $CONF_DIR/$TARGET_EXT:
       #include $CONF_NAME
  2. Call the subroutine at the top of your inbound context (replace 100@default with your mailbox):
       same => n,GoSub($CONTEXT_NAME,s,1(100@default))
  3. Reload the dialplan:
       asterisk -rx "dialplan reload"
  4. Optional dry-run test today (without changing the server clock):
       same => n,Set(CLOSED_TEST_DAY=$SAMPLE_TEST_DAY)
     before the GoSub line.
NEXT
