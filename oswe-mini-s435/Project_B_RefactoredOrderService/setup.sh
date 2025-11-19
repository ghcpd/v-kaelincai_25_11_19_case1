#!/usr/bin/env bash
set -e
python -m venv venv
. venv/bin/activate
pip install -U pip
pip install -r requirements.txt
python - <<'PY'
from Project_B_RefactoredOrderService import data
print('Project B initial inventory:', data.INVENTORY)
PY
