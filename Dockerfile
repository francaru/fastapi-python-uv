FROM python:3.13-slim
WORKDIR /fpu

# Install binaries.
RUN apt-get update && \
    apt-get upgrade -y && \
    apt-get install -y git gcc python3-dev libpq-dev && \
    rm -rf /var/lib/apt/lists/*

# Install UV.
RUN pip install --no-cache-dir --upgrade pip uv

# Copy in project settings.
COPY .api-codegen /fpu/.api-codegen
COPY oas /fpu/oas
COPY startup.sh /fpu/startup.sh
COPY pyproject.toml /fpu/pyproject.toml
COPY uv.lock /fpu/uv.lock

# Install project dependencies.
RUN uv sync

# Copy in sources.
COPY alembic /fpu/alembic
COPY alembic.ini /fpu/alembic.ini
COPY src/app /fpu/src/app
COPY tests /fpu/tests

# Expose port and keep the process alive.
EXPOSE 8000
ENV PYTHONPATH=/fpu/src
CMD ["tail", "-f", "/dev/null"]
