#!/usr/bin/env bash
set -euo pipefail

# Helper: bring up services but skip training by default
export SKIP_TRAINER=${SKIP_TRAINER:-1}
echo "Starting docker compose with SKIP_TRAINER=${SKIP_TRAINER}"
docker compose up --build
