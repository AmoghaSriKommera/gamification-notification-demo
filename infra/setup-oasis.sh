#!/usr/bin/env bash
set -e

DIR="$(cd "$(dirname "$0")" && pwd)/oasis"

if [ ! -d "$DIR" ]; then
  git clone --depth 1 https://github.com/isuru89/oasis.git "$DIR"
fi

echo "OASIS source is in $DIR"
echo "Prerequisites: Docker, Git, and JDK 11+."
echo "Run:"
echo "  cd \"$DIR\""
echo "  sh build.sh"
echo ""
echo "Swagger:"
echo "  http://localhost:8010/api/swagger-ui/index.html?configUrl=/api/v3/api-docs/swagger-config"
