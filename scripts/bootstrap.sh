#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
test -x .venv/bin/python || python3 -m venv --without-pip .venv
.venv/bin/python -m riyadul_qiraat doctor
.venv/bin/python -m unittest discover -s tests
.venv/bin/python -m riyadul_qiraat validate
