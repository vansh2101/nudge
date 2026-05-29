test:
    uv run pytest --cov=orchestration --cov-report=term-missing --cov-fail-under=90

lint:
    uv run ruff format .
