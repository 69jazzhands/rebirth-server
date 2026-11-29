# The Denver metro map tiles

The game always builds downtown Denver itself (`content/world/denver-osm.js`). Everything round it, out to 31.5 km in every
direction (63 km across), comes from this server as 300 m tiles, loaded around the players as they move.
Map data © OpenStreetMap contributors, ODbL.

- `build_tiles.py SOURCE.osm.pbf OUT_DIR` makes the tiles (needs pyosmium). Downtown is left out (the game has it), and a
  ring road (the Perimeter) runs round the map's edge so the world can wrap.
- `ensure.sh` runs it on the server: downloads Colorado from Geofabrik, builds into `/opt/rebirth/tiles/v1`, and rebuilds
  monthly or when `VERSION` in build_tiles.py changes. `update-web.sh` starts it in the background and adds the
  `/tiles/` route to Caddy. The first build takes a while; until it's done the game is downtown only. Progress: `/opt/rebirth/osm/log`.
