# NETVISION — setup local (Windows / PowerShell)
$ErrorActionPreference = "Stop"

Write-Host "NETVISION — configurando ambiente local..." -ForegroundColor Cyan

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Arquivo .env criado a partir de .env.example"
}

if (-not (Test-Path "venv")) {
    python -m venv venv
    Write-Host "Ambiente virtual criado em venv/"
}

& "venv\Scripts\Activate.ps1"
pip install -r requirements.txt

python manage.py migrate --noinput
python manage.py collectstatic --noinput

Write-Host ""
Write-Host "Setup concluido." -ForegroundColor Green
Write-Host "Proximos passos:"
Write-Host "  1. python manage.py createsuperuser"
Write-Host "  2. python manage.py runserver"
Write-Host "  3. (opcional) python manage.py collect_metrics"
