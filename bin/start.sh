#!/usr/bin/env bash
set -eux

# collect static files

python manage.py collectstatic --no-input

# start the web server

nginx

# start the application server

python -m gunicorn -c $GUNICORN_CONF benefits.wsgi
