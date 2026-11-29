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
# the Denver metro map: tiles built here from OpenStreetMap (in the background; the first build takes a while),
# served at /tiles/ with permission for the apps to read them
if [ -f /etc/caddy/Caddyfile ] && ! grep -q 'handle_path /tiles/' /etc/caddy/Caddyfile; then
  cp /etc/caddy/Caddyfile /etc/caddy/Caddyfile.before-tiles
  python3 - <<'PY'
p = '/etc/caddy/Caddyfile'; s = open(p).read()
k = '  root * /opt/rebirth/www'
blk = '  handle_path /tiles/* {\n    root * /opt/rebirth/tiles\n    header Access-Control-Allow-Origin *\n    header Cache-Control "public, max-age=86400"\n    file_server\n  }\n'
if k in s and 'handle_path /tiles/' not in s: open(p, 'w').write(s.replace(k, blk + k, 1))
PY
  mkdir -p /opt/rebirth/tiles
  if caddy validate --config /etc/caddy/Caddyfile >/dev/null 2>&1; then systemctl reload caddy && echo "Map tiles route added."; else cp /etc/caddy/Caddyfile.before-tiles /etc/caddy/Caddyfile; echo "Map tiles route could not be added."; fi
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
