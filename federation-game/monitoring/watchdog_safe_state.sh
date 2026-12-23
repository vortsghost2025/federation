#!/bin/bash
# Tier 3: Safe State Verifier wrapper
export REDIS_URL="redis://localhost:6379/0"
# Backend port 8000 is not host-bound (genesis-viewer owns host :8000);
# probe through the public HTTPS endpoint. Allow env override.
export BACKEND_URL="${BACKEND_URL:-https://federation-game.deliberatefederation.cloud}"
cd /docker/federation-game/monitoring
/usr/bin/python3 safe_state.py --check >> /var/log/federation/safe_state.log 2>&1
