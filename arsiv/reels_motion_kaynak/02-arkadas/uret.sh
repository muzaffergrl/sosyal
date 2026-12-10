#!/bin/bash
# 04:54'ü bekle, ana kare, sonra 3 parça paralel, sonra LTX
cd /c/Users/muzaf/Documents/GitHub/sosyal/reels_motion/02-arkadas
while [ "$(date +%H%M)" -lt 0454 ]; do sleep 20; done
export DAVETIYE_MEDIA_ROOT='C:\Users\muzaf\Documents\GitHub\sosyal\reels_motion\02-arkadas'
G=/c/Users/muzaf/Documents/GitHub/davetiye-maker/tools/codex_gorsel.py
WP='C:\Users\muzaf\Documents\GitHub\sosyal\reels_motion\02-arkadas\gpt'
for d in 1 2 3; do
  [ -f kare/k1_omuz.png ] && break
  py -X utf8 $G "$WP\GPT_PROMPTS.md" --only 02.1; echo "ANA deneme $d: $(ls kare)"
  [ -f kare/k1_omuz.png ] || sleep 120
done
[ -f kare/k1_omuz.png ] || { echo "ANA KARE YOK"; exit 1; }
py -X utf8 $G "$WP\parca1\GPT_PROMPTS.md" "$WP\parca2\GPT_PROMPTS.md" "$WP\parca3\GPT_PROMPTS.md" --paralel 3
echo "KARELER: $(ls kare)"
