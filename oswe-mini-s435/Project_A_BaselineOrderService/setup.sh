#!/usr/bin/env bash
set -e
python -m venv venv
. venv/bin/activate
pip install -U pip
pip install -r requirements.txt
# initialize inventory snapshot
python - <<'PY'
from Project_A_BaselineOrderService import data
print('Project A initial inventory:', data.INVENTORY)
PY
