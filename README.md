<p align="middle">
    <img src="docs/sprite.png" width="593px">
</p>
<hr />

## Requirements
- Python **3.13** or higher.
- Docker + Docker Compose

This project uses **uv** for dependency management.

## Quick start (Docker Compose)

### Build and start the API
```bash
docker compose up --build -d
```

API:
- http://localhost:8000
- Swagger UI: http://localhost:8000/docs

On startup, the container runs `startup.sh` which:

1. Auto-generates the FastAPI server code from OAS.
2. Updates the database with the latest alembic migration.
3. Start the uvicorn service.

## Running migrations manually (if needed)
```bash
docker compose exec api uv run alembic upgrade head
```

## Running tests
```bash
docker compose run --rm api uv run pytest
```

## Running locally (without Docker)
If you want to run locally:

1. Set `DATABASE_URL` environment variable on machine (This could point to a Postgres docker service).

2. Install uv (see uv docs), then:
   ```bash
   uv sync --dev
   ```

3. Run startup shell:
   ```bash
   ./startup.sh
   ```

## Development

1. Install uv (see uv docs), then:
   ```bash
   uv sync --dev
   ```

2. Install pre-commit hooks.
   ```bash
   uv run pre-commit install
   ```

## Generating Server Code

```bash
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
```

## Generating OAS documentation (HTML)

```bash
docker run --rm \
   -v "$(uname | grep -q 'Linux' && pwd || pwd -W):/spec" \
   redocly/cli:1.25.0 \
   build-docs \
   oas/api.yaml \
   --output docs/api.html
```
