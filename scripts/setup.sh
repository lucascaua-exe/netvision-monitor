#!/usr/bin/env bash
set -euo pipefail

echo "NETVISION — configurando ambiente local..."

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Arquivo .env criado a partir de .env.example"
fi

if [ ! -d venv ]; then
  python3 -m venv venv
  echo "Ambiente virtual criado em venv/"
fi

# shellcheck disable=SC1091
source venv/bin/activate
pip install -r requirements.txt

python manage.py migrate --noinput
python manage.py collectstatic --noinput

echo ""
echo "Setup concluido."
echo "Proximos passos:"
echo "  1. python manage.py createsuperuser"
echo "  2. python manage.py runserver"
echo "  3. (opcional) celery -A config worker -l info & celery -A config beat -l info"
