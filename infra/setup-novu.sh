#!/usr/bin/env bash
set -e

echo "Running the official Novu self-hosting setup script..."
curl -fsSL https://raw.githubusercontent.com/novuhq/novu/next/docker/community/setup.sh | bash

echo ""
echo "Novu dashboard:"
echo "  http://localhost:4000"
