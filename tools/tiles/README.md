# The big map: tiles

The game always builds downtown Denver itself (`content/world/denver-osm.js`). Everything round it comes from this server
as 300 m tiles, loaded around the players as they move. Map data © OpenStreetMap contributors, ODbL.

- `build_tiles.py SOURCE.osm.pbf OUT_DIR REGION` makes them (needs pyosmium). REGION:
  - `metro`: 63 km round Denver, version 1 (`/tiles/v1`, one file per tile, flat projection like downtown);
  - `colorado`: a 700 km square (all of Colorado), version 2 (`/tiles/v2`, gzipped 4 x 4-tile bundles, Mercator scaled to Denver);
  - `us`: the lower 48 states, a 6,800 km square, version 2.
  Downtown is left out (the game has it) and a ring road, the Perimeter, runs round the map's edge so the world can wrap.
- `ensure.sh` runs it on the server (started by `update-web.sh`, which also adds the `/tiles/` route to Caddy): the metro,
  then Colorado, then the US if the server has 120 GB free disk and 12 GB memory (`echo colorado > /opt/rebirth/osm/region`
  to stop at Colorado). Rebuilt monthly. Log: `/opt/rebirth/osm/log`.
- The game asks for `/tiles/v2` first, then `/tiles/v1`: players get the biggest finished map. Each map size has its own
  online rooms (the room name ends in `-map<half-size>`, or `-metro`), so the server's anti-cheat knows the map.
