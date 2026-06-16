#!/usr/bin/env bash
set -euo pipefail

if [ ! -f .env ]; then
  cp .env.docker.example .env
  echo "Arquivo .env criado a partir de .env.docker.example"
fi

docker compose up --build -d
echo "Aplicacao disponivel em http://localhost:8000"
