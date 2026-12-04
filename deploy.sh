#!/usr/bin/env bash
# Build and deploy the docs site to the Proxmox LXC (CT 239) behind the
# Cloudflare Tunnel for https://docs.scruple.money.
set -euo pipefail

cd "$(dirname "$0")"

PVE_HOST="root@192.168.0.100"
CTID="239"
STAGE="/tmp/scruple-docs-site.tar.gz"

python3 build.py

tar czf "$STAGE" ./*.html robots.txt sitemap.xml site.webmanifest favicon.ico assets
scp -q "$STAGE" "$PVE_HOST:$STAGE"

ssh "$PVE_HOST" "pct push $CTID $STAGE /tmp/site.tar.gz && \
  pct exec $CTID -- sh -c 'rm -rf /opt/scruple-docs/* && \
  tar xzf /tmp/site.tar.gz -C /opt/scruple-docs && \
  rm /tmp/site.tar.gz && \
  nginx -t && systemctl reload nginx'"

rm -f "$STAGE"
echo "Deployed https://docs.scruple.money"
