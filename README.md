# Ingersoll Rand ROTARY

Machine Production Tracking and Quality Management System. One machine keeps one digital record from planning data entry through planner, production release, parallel assembly and electrical, testing, end of line, and final QC.

Assembly and Electrical both have to finish before Testing can open. QC approval is the only way a machine becomes Completed. Rework sends the machine back to a chosen phase and keeps every earlier job card.

## Database

**PostgreSQL is the supported database** for Ingersoll Rand handover, Docker, and CI.  
SQLite is only an offline laptop fallback (`DB_ENGINE=sqlite`).

See **[HANDOVER.md](HANDOVER.md)** for IR delivery steps, security notes, and acceptance tests.

## Run with PostgreSQL (recommended)

```bash
docker compose up --build -d
docker compose exec web python manage.py migrate
docker compose exec web python manage.py seed_demo
```

Open http://127.0.0.1:8000/

## Run tests

```bash
# With Postgres (CI / IR review)
DB_ENGINE=postgres python manage.py test --settings=config.test_settings -v 2

# Offline without Postgres
DB_ENGINE=sqlite python manage.py test --settings=config.test_settings -v 2
```

## Run locally (SQLite fallback)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
# in .env: DB_ENGINE=sqlite
py manage.py migrate
py manage.py seed_demo
py manage.py runserver
```

Open http://127.0.0.1:8000/ and sign in.

## Local demo accounts (development only)

`seed_demo` creates local sample users for development. **The login page never shows usernames or passwords.** Demo credentials are for local use only — change every password (or create new users) before any IR review, customer demo, or production deploy.

Temporary local seed password (change immediately on any shared server): `IrDemo@2026`

| Username | Role |
| --- | --- |
| superadmin | Super Admin, full control and Django admin |
| admin | Admin, full control of the factory screens |
| planning1, planning2 | Planning Data Entry |
| planner1 | Serial and station (serial number and station allocation) |
| assembly1, assembly2 | Assembly |
| electrical1, electrical2 | Electrical |
| testing1, testing2 | Testing |
| eol1, eol2 | End of Line |
| qc1, qc2 | Quality Control |

Super Admin and Admin create real users from **Users**. Do not share demo passwords outside your laptop.

## Job card Excel files

Starter job cards are already active so the line can be used before the department workbooks arrive. When a workbook is ready, open Job Card Setup, choose the department template, and import it.

Preferred columns:

`Section | Field Label | Field Type | Required | Options | Unit | Help Text`

Field types: `short_text`, `long_text`, `integer`, `decimal`, `date`, `time`, `dropdown`, `radio`, `yes_no`, `pass_fail`, `checkbox`, `measurement`, `file`, `image`, `video`, `remarks`, `signature`.

If the workbook does not use those headers, the first row is imported as text fields and you can set the real types afterwards. Importing a template that already has answers creates a new version. Older submissions stay attached to the old version and are never overwritten.

## Planning import

Planning Data Entry can download the Excel template from Excel Import. Columns match the planning sheet: Company, Work Order, CCN, Model Description, Type, Calibration, Test Report Required at Bar, Export Packing Required, Customer Inspection, and Priority. The preview shows valid rows, duplicates, and errors before anything is saved. A sample file is written to `sample_data/Planning_Data_Sample.xlsx` by `seed_demo`.

## Production database

Copy `.env.example` to `.env` and set:

```
DEBUG=false
SECRET_KEY=a-long-random-string
DB_ENGINE=postgres
DB_NAME=ir_mqms
DB_USER=ir_mqms
DB_PASSWORD=choose-a-password
DB_HOST=127.0.0.1
ALLOWED_HOSTS=your-server-name
CSRF_TRUSTED_ORIGINS=https://your-server-name
SECURE_SSL=true
```

Then:

```bash
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py seed_demo
```

`deploy/gunicorn.service` and `deploy/nginx.conf` are the service files for a Linux VPS. Uploaded photographs and videos are downloaded through the application so they stay behind the login. Put PostgreSQL backups on a schedule with `pg_dump`.

## PythonAnywhere

Use Python 3.10 or 3.13. Leave `SECURE_SSL` off. PythonAnywhere already handles HTTPS, and turning the redirect on causes a loop.

1. Create a new web app with **Manual configuration** and Python 3.10 or 3.13.
2. Open a Bash console and clone the repository:

```bash
cd ~
git clone https://github.com/dhruvpd77/IR_Ml.git
cd IR_Ml
python -m venv ~/.virtualenvs/irmqms
source ~/.virtualenvs/irmqms/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py collectstatic --noinput
```

3. On the Web tab, set the virtualenv to `/home/USERNAME/.virtualenvs/irmqms`.
4. Open the WSGI file and replace it with `pythonanywhere_wsgi.py`. Change `USERNAME` and `SECRET_KEY`.
5. Reload the web app and open `https://USERNAME.pythonanywhere.com/`.

After deploy, sign in with an admin account you control and **immediately change every seeded password**. The public login screen does not list accounts. Uploaded videos are stored in `media/` (or S3). SQLite is `db.sqlite3` in the project folder. On PythonAnywhere free/HTTP setups keep `SECURE_SSL=false`; enable it only behind real HTTPS.

Docker is also available:

```bash
docker compose up --build
docker compose exec web python manage.py seed_demo
```

## API

Authenticated users can read machines at `/api/v1/machines/`.
