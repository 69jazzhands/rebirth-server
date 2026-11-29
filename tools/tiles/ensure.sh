#!/bin/bash
# Builds the map tiles on this server: run by update-web.sh in the background every 5 minutes. It does nothing when the
# tiles are current (rebuilt monthly) or a build is already running. Progress and problems: /opt/rebirth/osm/log
#   1. /tiles/v1  the Denver metro (63 km), from Geofabrik's Colorado extract       (minutes)
#   2. /tiles/v2  all of Colorado (700 km map), from the same file                  (an hour or two)
#   3. /tiles/v2  the lower 48 United States (6,800 km map), replacing Colorado once it's done (a day or more), only on a
#      server with room for it: 120 GB free disk and 12 GB of memory. To stop at Colorado: echo colorado > /opt/rebirth/osm/region
# The game asks for /tiles/v2 first, then /tiles/v1, so players always get the biggest finished map.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
WORK=/opt/rebirth/osm; T=/opt/rebirth/tiles
mkdir -p "$WORK" "$T"
exec 9>"$WORK/.lock"; flock -n 9 || exit 0
log() { echo "$(date '+%F %T') $*" >> "$WORK/log"; }
fresh() { [ -f "$1" ] && [ -z "$(find "$1" -mtime +32 2>/dev/null)" ]; }
freekb() { df -Pk "$WORK" | awk 'NR==2{print $4}'; }
python3 -c 'import osmium' 2>/dev/null || apt-get install -y -q python3-pyosmium >/dev/null 2>&1 || pip3 install --break-system-packages -q osmium >/dev/null 2>&1 || pip3 install -q osmium >/dev/null 2>&1 || { log "tiles: could not install pyosmium"; exit 0; }
cd "$WORK"
get() {   # get NAME URL: download (or refresh) a Geofabrik extract
  curl -fsSL -z "$1" -o "$1.part" "$2" && { [ -s "$1.part" ] && mv "$1.part" "$1" || rm -f "$1.part"; }
}
build() {   # build REGION PBF DIR MARK
  log "tiles: building $1 into $3"
  rm -rf "$3.new" "$3.new.parts"
  if ! nice -n 19 python3 "$HERE/build_tiles.py" "$2" "$3.new" "$1" >> "$WORK/log" 2>&1; then log "tiles: $1 build failed"; rm -rf "$3.new" "$3.new.parts"; return 1; fi
  touch "$3.new/$4"; chmod -R a+rX "$3.new"
  rm -rf "$3.old"; if [ -d "$3" ]; then mv "$3" "$3.old"; fi; mv "$3.new" "$3"; rm -rf "$3.old"
  log "tiles: $1 done"
}
REGION=$(cat "$WORK/region" 2>/dev/null || echo us)
# Colorado (for the metro and the state)
# v2 gets Colorado when it has nothing yet, or when Colorado is all this server builds and it is a month old
needco() { [ ! -f "$T/v2/.built-colorado" ] && [ ! -f "$T/v2/.built-us" ] && return 0; [ "$REGION" != "us" ] && [ -f "$T/v2/.built-colorado" ] && ! fresh "$T/v2/.built-colorado"; }
if ! fresh "$T/v1/.built-metro" || needco; then
  [ "$(freekb)" -gt 4000000 ] || { log "tiles: need 4 GB free disk"; exit 0; }
  get colorado-latest.osm.pbf https://download.geofabrik.de/north-america/us/colorado-latest.osm.pbf || { log "tiles: Colorado download failed"; exit 0; }
  fresh "$T/v1/.built-metro" || build metro colorado-latest.osm.pbf "$T/v1" .built-metro || exit 0
  if needco; then build colorado colorado-latest.osm.pbf "$T/v2" .built-colorado || exit 0; fi
fi
# then the United States, where the server has room for it
if [ "$REGION" = "us" ] && ! fresh "$T/v2/.built-us"; then
  memkb=$(awk '/MemTotal/{print $2}' /proc/meminfo)
  if [ "$(freekb)" -lt 120000000 ] || [ "${memkb:-0}" -lt 12000000 ]; then
    [ -f "$WORK/.us-skipped" ] || log "tiles: the US needs 120 GB free disk and 12 GB memory (have $(( $(freekb) / 1048576 )) GB, $(( memkb / 1048576 )) GB); staying with Colorado"
    touch "$WORK/.us-skipped"; exit 0
  fi
  get us-latest.osm.pbf https://download.geofabrik.de/north-america/us-latest.osm.pbf || { log "tiles: US download failed"; exit 0; }
  build us us-latest.osm.pbf "$T/v2" .built-us || exit 0
fi
