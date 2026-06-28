.PHONY: test lint clean

test:
	python -m pytest tests/ -v

lint:
	python -m py_compile rank.py
	python -c "import src"

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
