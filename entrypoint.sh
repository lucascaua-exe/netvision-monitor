#!/bin/bash
set -e

echo "Aguardando PostgreSQL..."
while ! python -c "
import socket, os
s = socket.socket()
s.settimeout(1)
try:
    s.connect((os.environ.get('POSTGRES_HOST', 'db'), int(os.environ.get('POSTGRES_PORT', 5432))))
    s.close()
except Exception:
    exit(1)
" 2>/dev/null; do
    sleep 1
done

echo "Executando migrações..."
python manage.py migrate --noinput

echo "Coletando arquivos estáticos..."
python manage.py collectstatic --noinput

if [ "$CREATE_SUPERUSER" = "true" ]; then
    python manage.py shell -c "
from accounts.models import User
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@netmonitor.local', 'admin123', role='admin')
    print('Superusuário criado: admin / admin123')
"
fi

exec "$@"
