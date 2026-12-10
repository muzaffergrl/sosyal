#!/bin/bash
cd /c/Users/muzaf/Documents/GitHub/sosyal/reels_motion/03-arkadas-v2
export DAVETIYE_MEDIA_ROOT='C:\Users\muzaf\Documents\GitHub\sosyal\reels_motion\03-arkadas-v2'
G=/c/Users/muzaf/Documents/GitHub/davetiye-maker/tools/codex_gorsel.py
WP='C:\Users\muzaf\Documents\GitHub\sosyal\reels_motion\03-arkadas-v2\gpt'
py -X utf8 $G "$WP\GPT_PROMPTS.md" --only 03.1
[ -f kare/m1_arkadan.png ] || { echo "ANA KARE YOK"; cat kare/TESLIM_codex.json; exit 1; }
py -X utf8 $G "$WP\parca1\GPT_PROMPTS.md" "$WP\parca2\GPT_PROMPTS.md" "$WP\parca3\GPT_PROMPTS.md" --paralel 3
echo "KARELER: $(ls kare)"
