#!/bin/bash
cd "$(dirname "$0")"
source venv/bin/activate
exec gunicorn -w 2 -k uvicorn.workers.UvicornWorker app.main:app \
  --bind 0.0.0.0:8010 \
  --timeout 120 \
  --access-logfile - \
  --error-logfile -
