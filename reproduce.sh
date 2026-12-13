#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ "$#" -eq 0 ]; then set -- quick; fi
if [ "$1" = demo ]; then exec python3 run.py demo; fi
case "$1" in
  cad) kind=cad; req=cad/requirements.txt; py=3.10;;
  ts) kind=ts; req=hand/requirements.txt; py=3.8;;
  *) kind=env; req=requirements.txt; py=3.10;;
esac
if [ -x ".venv-$kind/bin/python" ]; then exec ".venv-$kind/bin/python" run.py "$@"; fi
if command -v uv >/dev/null 2>&1; then
  uv venv --python "$py" ".venv-$kind"
  uv pip install --python ".venv-$kind/bin/python" -r "$req"
else
  "python$py" -m venv ".venv-$kind"
  ".venv-$kind/bin/python" -m pip install -r "$req"
fi
exec ".venv-$kind/bin/python" run.py "$@"
