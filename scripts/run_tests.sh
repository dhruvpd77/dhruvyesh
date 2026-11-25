#!/usr/bin/env sh
# Run the full handover test suite.
# Default: PostgreSQL. For offline: DB_ENGINE=sqlite ./scripts/run_tests.sh
set -e
cd "$(dirname "$0")/.."
export DJANGO_SETTINGS_MODULE="${DJANGO_SETTINGS_MODULE:-config.test_settings}"
export DB_ENGINE="${DB_ENGINE:-postgres}"
python manage.py test --settings=config.test_settings -v 2 "$@"
