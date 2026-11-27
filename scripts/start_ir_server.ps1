# Start IR ROTARY on an in-house server (Docker).
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)

if (-not (Test-Path ".env")) {
  Copy-Item ".env.example" ".env"
  Write-Host "Created .env from .env.example — edit SECRET_KEY and ALLOWED_HOSTS, then run again."
  exit 1
}

$envText = Get-Content ".env" -Raw
if ($envText -match "replace-with-a-long-random-string") {
  Write-Host "Edit .env: set a real SECRET_KEY before starting."
  exit 1
}

docker compose up --build -d
Write-Host "Waiting for app..."
Start-Sleep -Seconds 8
docker compose exec -T web python manage.py migrate --noinput
Write-Host ""
Write-Host "App is up. Create the first admin (if you have not already):"
Write-Host "  docker compose exec web python manage.py createsuperuser"
Write-Host ""
Write-Host "Open http://SERVER-IP:8000/"
