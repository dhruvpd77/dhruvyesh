# IR ROTARY — In-house server setup

Simple guide to run this system on an **Ingersoll Rand internal server**.

## What this system is

Factory floor tracking: Planning → Assembly / Electrical → Waiting → Testing → EOL → QC.  
Users sign in with **username + password** created by an admin (no SSO required).

## Fastest way (Docker — recommended)

### 1) Install on the server
- Docker Desktop **or** Docker Engine + Docker Compose  
- Git

### 2) Get the code
```bash
git clone https://github.com/dhruvpd77/dhruvyesh.git
cd dhruvyesh
```

### 3) Create settings file
```bash
cp .env.example .env
```

Edit `.env` and set at least:

| Setting | Example |
| --- | --- |
| `SECRET_KEY` | long random string (required) |
| `DEBUG` | `false` |
| `ALLOWED_HOSTS` | `rotary.ir.local,10.0.0.25` (server name or IP) |
| `CSRF_TRUSTED_ORIGINS` | `http://10.0.0.25:8000` or `https://rotary.ir.local` |
| `DB_ENGINE` | `postgres` (already set with Docker) |

### 4) Start
```bash
docker compose up --build -d
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
```

Open: `http://SERVER-IP:8000/`

Sign in with the superuser you just created.  
Then go to **Users** and create Assembly / Testing / QC accounts with strong unique passwords.

### 5) Useful commands
```bash
docker compose ps
docker compose logs -f web
docker compose restart web
docker compose down
```

---

## Security (already built in)

- Login page shows **no** IDs or passwords  
- Failed login lockout (5 tries)  
- Sessions expire when the browser closes (and after 8 hours)  
- Passwords must be at least 10 characters  
- JSON logs + `X-Request-ID` for support  
- Docker runs as a **non-root** user and listens on `$PORT`  
- Production refuses to start with the default `SECRET_KEY` when `DEBUG=false`

**Do not** run `seed_demo --dev-passwords` on the IR server. That is only for developer laptops.

---

## Files & database

| Item | Where |
| --- | --- |
| Database | PostgreSQL Docker volume `pgdata` |
| Photos / videos | Docker volume `media` (stays on this server) |
| Config | `.env` (never commit this file) |

Back up Postgres regularly (`pg_dump`). Keep a copy of the `media` volume.

---

## Without Docker (optional)

Use PostgreSQL on the server, Python 3.12, then:

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env        # edit DB_* and SECRET_KEY
python manage.py migrate
python manage.py createsuperuser
python manage.py collectstatic --noinput
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

Nginx sample: `deploy/nginx.conf`.

---

## Tests (optional check)

```bash
DB_ENGINE=sqlite python manage.py test --settings=config.test_settings -v 1
```

---

## Support checklist for IR IT

1. Server IP / hostname added to `ALLOWED_HOSTS`  
2. One admin created with `createsuperuser`  
3. Floor users created in the app (**Users** menu)  
4. Shop PCs/tablets can open the URL  
5. Backup for Postgres + media planned  

That is enough to go live on the in-house server.
