#!/usr/bin/env bash
# HADES installer for a fresh Ubuntu/Debian VPS (e.g. OVH).
# Installs Docker if missing, builds the HADES image and runs it on port 8300.
# Prints a generated HADES_API_KEY — save it: the rest of Shadow needs it
# in the X-Shadow-Key header. Chat (/api/ask) needs MISTRAL_API_KEY added later.
set -euo pipefail

if [ "$(id -u)" -ne 0 ]; then
  echo "Run as root: curl -fsSL ... | sudo bash" >&2
  exit 1
fi

export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq ca-certificates curl git openssl >/dev/null

if ! command -v docker >/dev/null; then
  curl -fsSL https://get.docker.com | sh
fi

mkdir -p /opt/hades
cd /opt/hades
if [ ! -d Shadow-AI ]; then
  git clone --depth 1 https://github.com/Recyktronix-AI/Shadow-AI.git
else
  git -C Shadow-AI pull --ff-only || true
fi
cd Shadow-AI/pillars/hades

HADES_API_KEY=$(openssl rand -hex 24)
docker build -t hades:latest .
docker rm -f hades 2>/dev/null || true
docker run -d --name hades --restart unless-stopped \
  -p 8300:8300 \
  -e SHADOW_API_KEY="$HADES_API_KEY" \
  hades:latest

sleep 3
echo
echo "============================================================"
echo " HADES dziala:  http://51.254.213.103:8300/health"
echo "                http://51.254.213.103:8300/docs"
echo
echo " HADES_API_KEY (zapisz, potrzebny reszcie Shadow):"
echo " $HADES_API_KEY"
echo
echo " Rozmowa z agentem (/api/ask) wlaczysz pozniej:"
echo " docker rm -f hades && docker run -d --name hades --restart unless-stopped \\"
echo "   -p 8300:8300 -e SHADOW_API_KEY=$HADES_API_KEY \\"
echo "   -e MISTRAL_API_KEY=TWOJ_KLUCZ hades:latest"
echo "============================================================"
