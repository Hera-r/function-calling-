UV = uv run

check: lint format-check typecheck test

lint:
	$(UV) ruff check .

format-check:
	$(UV) ruff format --check .

typecheck:
	$(UV) mypy --strict src

test:
	$(UV) pytest -q || [ $$? -eq 5 ]

fix:
	$(UV) ruff check . --fix
	$(UV) ruff format .
	$(UV) pytest || [ $$? -eq 5 ]

.PHONY: check lint format-check typecheck test fix
