#!/bin/bash
# Builds the Denver metro map tiles on this server when they're missing, out of date or over a month old.
# update-web.sh starts it in the background every 5 minutes; it does nothing when the tiles are current or a build is
# already running. The first build downloads Colorado from OpenStreetMap (via Geofabrik) and takes a while.
# The game finds the tiles at https://<your domain>/tiles/v1/ (see the /tiles/ route update-web.sh adds to Caddy).
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT=/opt/rebirth/tiles/v1
WORK=/opt/rebirth/osm
VER=$(grep -m1 '^VERSION' "$HERE/build_tiles.py" | tr -dc 0-9)
mkdir -p "$WORK" /opt/rebirth/tiles
if [ -f "$OUT/.built-$VER" ] && [ -z "$(find "$OUT/.built-$VER" -mtime +32 2>/dev/null)" ]; then exit 0; fi
exec 9>"$WORK/.lock"; flock -n 9 || exit 0
log() { echo "$(date '+%F %T') $*" >> "$WORK/log"; }
log "tiles: build $VER starting"
python3 -c 'import osmium' 2>/dev/null || apt-get install -y -q python3-pyosmium >/dev/null 2>&1 || pip3 install --break-system-packages -q osmium >/dev/null 2>&1 || pip3 install -q osmium >/dev/null 2>&1 || { log "tiles: could not install pyosmium"; exit 0; }
avail=$(df -Pk "$WORK" | awk 'NR==2{print $4}')
if [ "${avail:-0}" -lt 3000000 ]; then log "tiles: need 3 GB free disk, have $((avail/1024)) MB"; exit 0; fi
cd "$WORK"
curl -fsSL -z colorado-latest.osm.pbf -o colorado-latest.osm.pbf https://download.geofabrik.de/north-america/us/colorado-latest.osm.pbf || { log "tiles: download failed"; exit 0; }
rm -rf v1.new v1.new.parts
if ! nice -n 19 python3 "$HERE/build_tiles.py" colorado-latest.osm.pbf v1.new >> "$WORK/log" 2>&1; then log "tiles: build failed"; rm -rf v1.new v1.new.parts; exit 0; fi
touch "v1.new/.built-$VER"
rm -rf "$OUT.old"; if [ -d "$OUT" ]; then mv "$OUT" "$OUT.old"; fi; mv v1.new "$OUT"; rm -rf "$OUT.old" v1.new.parts
chmod -R a+rX /opt/rebirth/tiles
log "tiles: build $VER done"
