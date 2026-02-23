#!/usr/bin/env bash

# Enable exception handling.
set -e

# Generate server code.
uv run fastapi-codegen \
  --input oas/api.yaml \
  --output src/app/api \
  --python-version 3.13 \
  --generate-routers \
  --model-file dtos \
  --output-model-type pydantic_v2.BaseModel \
  --template-dir .api-codegen/templates \
  --custom-visitor .api-codegen/visitors/imports.py \
  --custom-visitor .api-codegen/visitors/operations.py

# Upgrade the database to the latest revision.
uv run alembic upgrade head

# Start the service.
uv run uvicorn app.api.main:app --host 0.0.0.0 --port 8000
