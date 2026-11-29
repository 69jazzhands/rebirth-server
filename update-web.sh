#!/bin/bash
# Keeps the server up to date from this repo without touching its data or its keys:
# the hosted game (https://your-domain/) and the game server's own code.
#   sudo bash update-web.sh          update now
#   sudo bash update-web.sh --auto   update now, then check GitHub for a new version every 5 minutes
set -e
cd "$(dirname "$0")"
# pull first, then run the freshly pulled copy of this script
if [ "$1" != "--pulled" ]; then
  git -c safe.directory="$(pwd)" fetch -q origin && git -c safe.directory="$(pwd)" reset -q --hard origin/main
  exec bash "$0" --pulled "$@"
fi
shift
mkdir -p /opt/rebirth/www
rm -rf /opt/rebirth/www/*
cp -r www/. /opt/rebirth/www/
# the big map: tiles built here from OpenStreetMap (in the background; the first builds take a while), served at /tiles/
# with permission for the apps to read them; bundles are stored gzipped and sent as they are
if [ -f /etc/caddy/Caddyfile ] && ! grep -q '@tilegz' /etc/caddy/Caddyfile; then
  cp /etc/caddy/Caddyfile /etc/caddy/Caddyfile.before-tiles
  python3 - <<'PY'
import re
p = '/etc/caddy/Caddyfile'; s = open(p).read()
s = re.sub(r'  handle_path /tiles/\* \{.*?\n    file_server\n  \}\n', '', s, flags=re.S)   # an older version of the route
blk = ('  handle_path /tiles/* {\n    root * /opt/rebirth/tiles\n    header Access-Control-Allow-Origin *\n    header Cache-Control "public, max-age=86400"\n'
       '    @tilegz path *.gz\n    header @tilegz Content-Encoding gzip\n    header @tilegz Content-Type application/json\n    file_server\n  }\n')
k = '  root * /opt/rebirth/www'
if k in s: open(p, 'w').write(s.replace(k, blk + k, 1))
PY
  mkdir -p /opt/rebirth/tiles
  if caddy validate --config /etc/caddy/Caddyfile >/dev/null 2>&1; then systemctl reload caddy && echo "Map tiles route set."; else cp /etc/caddy/Caddyfile.before-tiles /etc/caddy/Caddyfile; echo "Map tiles route could not be set."; fi
fi
if [ -f tools/tiles/ensure.sh ]; then nohup bash tools/tiles/ensure.sh >/dev/null 2>&1 & fi
echo "Rebirth web game updated: $(git -c safe.directory="$(pwd)" log -1 --format='%h %s')"
# the game server's code: copy it and restart the server only when it changed (players reconnect by themselves)
if [ -d /opt/rebirth/data/modules ] && ! cmp -s data/modules/index.js /opt/rebirth/data/modules/index.js; then
  cp data/modules/index.js /opt/rebirth/data/modules/index.js
  systemctl restart rebirth && echo "Game server code updated and restarted."
fi
# automatic updates: check GitHub every 5 minutes (an older 15-minute schedule switches itself over)
if [ "$1" = "--auto" ] || grep -q '^\*/15 ' /etc/cron.d/rebirth-web 2>/dev/null; then
  echo "*/5 * * * * root cd $(pwd) && bash update-web.sh >/dev/null 2>&1" > /etc/cron.d/rebirth-web
  chmod 644 /etc/cron.d/rebirth-web
  echo "Automatic updates on: the server checks GitHub every 5 minutes."
fi
