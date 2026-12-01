#!/bin/bash
# 2XKO on Steam Deck: one-run setup. In Desktop Mode, open Konsole and paste:
#   bash <(curl -fsSL https://raw.githubusercontent.com/LilPeen/2xko-steamdeck/main/setup-2xko.sh)
set -e
D="$HOME/.local/share/2xko-steamdeck"; C="$HOME/.local/share/Steam/compatibilitytools.d"
TOOL=GE-Proton9-27-LoR2
URL=https://github.com/Maksim-Nikolaev/legends-of-runeterra-linux/releases/download/$TOOL/$TOOL.tar.gz
SHA256=40a729f9022043d1496a202e09347e293d37e176df4800ca36429792affc67c6
mkdir -p "$D" "$C"
for f in setup_2xko.py steamvdf.py; do
  curl -fsSL -o "$D/$f" "https://raw.githubusercontent.com/LilPeen/2xko-steamdeck/main/$f"
done
if [ ! -x "$C/$TOOL/proton" ]; then
  echo "Downloading $TOOL (about 490 MB, Riot Client fixes on top of GE-Proton)..."
  curl -fL -o "$D/$TOOL.tar.gz" "$URL"
  echo "$SHA256  $D/$TOOL.tar.gz" | sha256sum -c --status || { echo "Checksum mismatch, stopping."; rm -f "$D/$TOOL.tar.gz"; exit 1; }
  tar -xzf "$D/$TOOL.tar.gz" -C "$C" && rm -f "$D/$TOOL.tar.gz"
  echo "Installed $TOOL"
fi
exec python3 "$D/setup_2xko.py"
