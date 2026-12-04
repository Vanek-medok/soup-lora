#!/usr/bin/env bash
# Starts the service on 127.0.0.1:8000. /v1/stats answers 200 only after both GPUs loaded the model and warmed up.
set -euo pipefail
cd "$(dirname "$0")"
pip install -q 'soup-cli[train]==0.78.0' fastapi uvicorn   # TODO: pin exact versions after the first green run
pip uninstall -y -q torchao || true                         # torchao 0.10 from the Kaggle image breaks PEFT
python -c "from huggingface_hub import snapshot_download as s; s('Qwen/Qwen3-0.6B')"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1               # no network after readiness
exec python -m uvicorn service.app:app --host 127.0.0.1 --port 8000 --log-level warning