#!/usr/bin/env bash
# First steps with the TehProf Dialogs Gateway API.
#   DIALOGS_KEY=gw_... bash quickstart.sh channels
#   DIALOGS_KEY=gw_... bash quickstart.sh webhook https://your-service.example/dialogs 32
#   DIALOGS_KEY=gw_... bash quickstart.sh allowed 32 77010009988
#   DIALOGS_KEY=gw_... bash quickstart.sh send 32 77010009988 order-42-reply "Your order is ready"
#   DIALOGS_KEY=gw_... bash quickstart.sh outcome order-42-reply
set -euo pipefail
: "${DIALOGS_KEY:?Create a key in TehProf Dialogs: Settings -> API}"
API=${DIALOGS_API:-https://dialogs.tehprof.kz/api/v1/gw}
call() { curl -sS --fail-with-body -H "Authorization: Bearer $DIALOGS_KEY" "$@"; echo; }
json() { python3 -c 'import json,sys; print(json.dumps(dict(zip(sys.argv[1::2], sys.argv[2::2]))))' "$@"; }

case "${1:-}" in
  channels) call "$API/channels/" ;;
  # PUT replaces the whole subscription. Keep hmac_secret from the reply: it signs every delivery.
  webhook) call -X PUT "$API/webhook/" --json "{\"url\": \"$2\", \"channel_ids\": [$3]}" ;;
  # free_text: plain text may go out now. templates: only the listed approved templates may.
  allowed) call -G "$API/allowed/" --data-urlencode "channel_id=$2" --data-urlencode "chat_id=$3" ;;
  # client_msg_id is yours: repeating the call with the same id does not send twice.
  send) call "$API/messages/" --json "$(json channel_id "$2" chat_id "$3" client_msg_id "$4" text "$5")" ;;
  outcome) call "$API/commands/$2/" ;;
  *) sed -n '2,7p' "$0"; exit 64 ;;
esac
