# Ingersoll Rand ROTARY — handover guide

Machine Production Tracking & Quality Management System.

## What IR receives

- Full Django source (this repository)
- PostgreSQL as the **supported production database**
- Automated test suite + GitHub Actions workflow
- Docker Compose for one-command bring-up
- Security hardening (no IDs/passwords on login, lockout, session controls)

## Quick start (PostgreSQL via Docker)

```bash
docker compose up --build -d
docker compose exec web python manage.py migrate
docker compose exec web python manage.py seed_demo
docker compose exec web python manage.py collectstatic --noinput
```

Open http://localhost:8000/

**Important:** Change every seeded password before any security review. The public login page never shows usernames or passwords.

## Environment (production / review)

Copy `.env.example` to `.env` and set at least:

| Variable | Value |
| --- | --- |
| `DEBUG` | `false` |
| `SECRET_KEY` | long random string |
| `DB_ENGINE` | `postgres` |
| `DB_NAME` / `DB_USER` / `DB_PASSWORD` / `DB_HOST` / `DB_PORT` | your Postgres |
| `ALLOWED_HOSTS` | your hostname |
| `CSRF_TRUSTED_ORIGINS` | `https://your-host` |

## Run the test suite

PostgreSQL (preferred — matches CI / IR review):

```bash
export DB_ENGINE=postgres
export DB_NAME=ir_mqms DB_USER=ir_mqms DB_PASSWORD=ir_mqms
export DB_HOST=127.0.0.1 DB_PORT=5432
python manage.py test --settings=config.test_settings -v 2
```

Offline laptop without Postgres:

```bash
DB_ENGINE=sqlite python manage.py test --settings=config.test_settings -v 2
```

`manage.py test` with no labels discovers all project apps via `config.test_runner.ProjectTestRunner`.

## Acceptance cases covered by tests

- Full phase flow: Planning → Planner → Production → Assembly/Electrical → Waiting → Testing → EOL → QC
- Cannot skip phases; parallel Assembly/Electrical
- Rework preserves history and replays later phases
- Duplicate serial / repeat submission blocked
- Role permissions on queues and imports
- Catalog upload + planning Excel import
- Login security: no credential dump, generic errors, lockout, POST logout
- Analytics requires auth; health endpoint public
- Machine registration uniqueness

## Security notes for reviewers

- Demo one-click logins are **off** by default
- Failed login lockout (5 attempts / 15 minutes)
- Sessions: HttpOnly cookies, expire on browser close, 8h max age
- Password minimum length 10
- API uses session auth only (no HTTP Basic)
- Set a real `SECRET_KEY` and `DEBUG=false` before go-live

## Support contact

Hand over with your internal IR IT owner for hosting, SMTP, and S3/media if required.
