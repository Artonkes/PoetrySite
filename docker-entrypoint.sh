#!/bin/sh
set -e

# Create tables if they do not exist (safe: never drops data).
python -m app.init_db

exec uvicorn main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --proxy-headers \
    --forwarded-allow-ips="*"
