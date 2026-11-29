#!/usr/bin/env bash
# Starts the Leonida Unleashed AI companion (start it before or while the game runs).
# Uses the `claude` CLI and your Claude login - no API key needed.
# Runs at low priority with few threads so the game keeps the CPU.
cd "$(dirname "$0")"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 CT2_INTER_THREADS=1
exec nice -n 10 .venv/bin/python -u companion.py
