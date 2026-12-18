#!/bin/sh
# Daily collection + rebuild. Schedule with cron, e.g. every day at 09:00:
#   0 9 * * * /path/to/airfare-index/scripts/collect_daily.sh >> /path/to/airfare-index/data/cron.log 2>&1
cd "$(dirname "$0")/.." || exit 1
.venv/bin/python run.py all
