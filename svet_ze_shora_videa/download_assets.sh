#!/usr/bin/env bash
# Stáhne podklady, které nejsou v gitu: reálné klipy z galerie svetzeshora.cz a český hlas Piper.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p assets/clips assets/voice
for f in gt4rs superjizda v01 v02 v03 v04 v05 v06 v07 v08 v09 v10 v11 v12 v13 v14 v15 v16 v17 v18 v19 v20 v21 v21_v v22; do
  [ -s "assets/clips/$f.mp4" ] || curl -sfL -o "assets/clips/$f.mp4" "https://svetzeshora.cz/videa/$f.mp4"
done
B=https://huggingface.co/rhasspy/piper-voices/resolve/main/cs/cs_CZ/jirka/medium
for f in cs_CZ-jirka-medium.onnx cs_CZ-jirka-medium.onnx.json MODEL_CARD; do
  [ -s "assets/voice/$f" ] || curl -sfL -o "assets/voice/$f" "$B/$f"
done
echo "Podklady připraveny."
