#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if [[ ! -x ../.venv/bin/python ]]; then
  echo "Chua co moi truong Python tai ../.venv"
  echo "Hay tao venv va cai requirements.txt truoc."
  exit 1
fi

../.venv/bin/python trich_xuat_dac_trung_tinh.py
../.venv/bin/python tao_bang_quan_sat.py
../.venv/bin/python tao_du_lieu.py
MPLBACKEND=Agg ../.venv/bin/python huan_luyen_danh_gia.py
../.venv/bin/python du_doan_mau.py

echo
echo "Da hoan tat. Xem ket qua trong: $SCRIPT_DIR/results"
