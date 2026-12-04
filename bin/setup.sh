#!/usr/bin/env bash
set -ex

# Ensure that the latest changes from the .env are loaded
if [ -f .env ]; then
  set -a            # Automatically export all variables
  source .env
  set +a            # Disable automatic exporting
fi

# Ensure databases, users, migrations, and superuser are set up
should_reset=${REMOTE_CONTAINERS:-false}
if [[ $should_reset == "true" ]]; then
    # running in a devcontainer, reset the DB
    python manage.py ensure_db --reset
else
    python manage.py ensure_db
fi

# Generate language *.mo files for use by Django
python manage.py compilemessages

valid_fixtures=$(echo "$DJANGO_DB_FIXTURES" | grep -e fixtures\.json$ || test $? = 1)

if [[ -n "$valid_fixtures" ]]; then
    # load data fixtures
    python manage.py loaddata "$DJANGO_DB_FIXTURES"
else
    echo "No JSON fixtures to load"
fi
