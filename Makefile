.PHONY: all run dashboard api test smoke clean help

help:
	@echo "⚡ FinPulse Commands:"
	@echo "  make            - Activate .venv and run both Backend API + Dashboard"
	@echo "  make dashboard  - Activate .venv and run Streamlit Dashboard only"
	@echo "  make api        - Activate .venv and run FastAPI backend only"
	@echo "  make test       - Run full test suite"
	@echo "  make smoke      - Run live subsystem smoke tests"

all: run

run:
	./start.sh

dashboard:
	./start.sh --dashboard

api:
	./start.sh --api

test:
	./start.sh --test

smoke:
	./start.sh --smoke

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
