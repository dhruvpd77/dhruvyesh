# Ingersoll Rand ROTARY

Machine Production Tracking and Quality Management System.

One digital record per machine: Planning → Assembly / Electrical → Waiting → Testing → End of line → QC.

**For IR in-house server setup, follow [HANDOVER.md](HANDOVER.md)** — short and clear.

## Quick start (Docker)

```bash
cp .env.example .env
# edit SECRET_KEY, ALLOWED_HOSTS, CSRF_TRUSTED_ORIGINS
docker compose up --build -d
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
```

Open `http://SERVER-IP:8000/` and sign in. Create floor users under **Users**.

Or run: `./scripts/start_ir_server.sh` (Linux) / `.\scripts\start_ir_server.ps1` (Windows).

## Tests

```bash
DB_ENGINE=sqlite python manage.py test --settings=config.test_settings -v 1
```

## Laptop development (optional)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
# .env with DB_ENGINE=sqlite and DEBUG=true
py manage.py migrate
py manage.py createsuperuser
py manage.py runserver
```

## Notes

- Login page never lists usernames or passwords  
- Do not use `seed_demo --dev-passwords` on the IR server  
- Postgres + media volumes keep data on the in-house machine  
- More detail: [HANDOVER.md](HANDOVER.md)
