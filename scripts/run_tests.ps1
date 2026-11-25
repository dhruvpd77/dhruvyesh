# Run the full handover test suite.
# Default Postgres. Offline: $env:DB_ENGINE='sqlite'; .\scripts\run_tests.ps1
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
if (-not $env:DJANGO_SETTINGS_MODULE) { $env:DJANGO_SETTINGS_MODULE = "config.test_settings" }
if (-not $env:DB_ENGINE) { $env:DB_ENGINE = "postgres" }
python manage.py test --settings=config.test_settings -v 2 @args
