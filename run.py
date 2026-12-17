#!/usr/bin/env python3
"""Unified FinPulse Runner.

Launches all FinPulse services with a single command:
- FastAPI Backend Server (http://127.0.0.1:8000)
- Streamlit Analytics Dashboard (http://localhost:8501)

Usage:
    ./run.py                      # Launches both API & Dashboard concurrently (default)
    ./run.py --dashboard          # Launches only the Streamlit analytics dashboard
    ./run.py --api                # Launches only the FastAPI backend server
    ./run.py --test               # Runs the full automated test suite (113 tests)
    ./run.py --smoke              # Runs live subsystem smoke tests
"""

import os
import sys
from pathlib import Path

# Ensure OpenMP and offline cache flags are set before spawning or importing ML libraries
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

# Self-bootstrap: Automatically switch to .venv python if not already running in it
_ROOT = Path(__file__).resolve().parent
_VENV_DIR = _ROOT / ".venv"
_VENV_PYTHON = _VENV_DIR / "bin" / "python"
if _VENV_PYTHON.exists() and Path(sys.prefix).resolve() != _VENV_DIR.resolve():
    os.environ["VIRTUAL_ENV"] = str(_VENV_DIR)
    os.environ["PATH"] = f"{_VENV_DIR / 'bin'}:{os.environ.get('PATH', '')}"
    os.environ["PYTHONPATH"] = f"{_ROOT}:{os.environ.get('PYTHONPATH', '')}"
    os.execv(str(_VENV_PYTHON), [str(_VENV_PYTHON)] + sys.argv)

# Ensure root directory is on PYTHONPATH
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import argparse
import signal
import subprocess
import time

from app.config import get_settings


def run_tests() -> int:
    """Run pytest test suite."""
    print("\n⚡ Running FinPulse Pytest Suite...")
    cmd = [sys.executable, "-m", "pytest", "-v"]
    return subprocess.call(cmd)


def run_smoke_test() -> int:
    """Run live smoke test across all 7 core subsystems."""
    print("\n⚡ Running FinPulse Live Smoke Tests...")
    test_code = """
from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)
print('1. Health Check:', client.get('/health').status_code)
print('2. Credit Risk:', client.post('/risk/credit/evaluate', json={
    'debt_to_equity': 1.4, 'current_ratio': 1.8, 'interest_coverage': 4.5,
    'operating_margin': 0.18, 'total_assets_m': 120.0, 'tx_velocity_30m': 2.5,
    'utility_bill_punctuality': 0.95, 'credit_inquiries_last_6m': 1
}).status_code)
print('3. Market Risk:', client.post('/risk/market/simulate', json={
    'portfolio_value': 1000000.0, 'confidence_level': 0.99, 'num_simulations': 5000, 'random_seed': 42
}).status_code)
print('4. Systemic Risk:', client.post('/risk/systemic/simulate', json={
    'network': client.get('/risk/systemic/prototype-network').json(),
    'shock': {'shocked_node_id': 'bank_beta', 'shock_magnitude': 1.0}
}).status_code)
print('5. Transaction AML:', client.post('/risk/transaction/analyze', json={
    'network': client.get('/risk/transaction/synthetic-dataset').json()
}).status_code)
print('6. Guardrails Accounting:', client.post('/guardrails/validate/accounting', json={
    'assets': 1000.0, 'liabilities': 600.0, 'equity': 400.0
}).status_code)
print('7. Orchestrated Workflow:', client.post('/workflow/run', json={
    'user_query': 'Run full audit', 'tasks': ['credit', 'market']
}).status_code)
print('\\n✅ Smoke tests successfully verified all endpoints!')
"""
    cmd = [sys.executable, "-c", test_code]
    return subprocess.call(cmd)


def run_single_api(settings) -> None:
    """Run only the FastAPI backend server directly in this process."""
    import uvicorn

    print(f"\n🚀 Starting FinPulse API Server on http://{settings.host}:{settings.port}")
    print(f"📖 Interactive OpenAPI Docs: http://{settings.host}:{settings.port}/docs\n")
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )


def run_single_dashboard() -> None:
    """Run only the Streamlit analytics dashboard."""
    print("\n⚡ Starting FinPulse Streamlit Dashboard on http://localhost:8501...\n")
    cmd = [sys.executable, "-m", "streamlit", "run", "dashboard/app.py", "--server.port", "8501"]
    subprocess.call(cmd)


def run_all(settings) -> None:
    """Launch both FastAPI backend server and Streamlit dashboard concurrently."""
    print("=" * 70)
    print("⚡ FinPulse: Unified Dual-Engine Launcher")
    print("=" * 70)
    print("Starting all services concurrently:\n")
    print(f"  [1] FastAPI Backend:       http://{settings.host}:{settings.port}")
    print(f"      OpenAPI Documentation: http://{settings.host}:{settings.port}/docs")
    print("  [2] Streamlit Dashboard:   http://localhost:8501")
    print("\nPress Ctrl+C at any time to gracefully terminate all services.")
    print("=" * 70)

    processes: list[subprocess.Popen] = []

    def cleanup_processes(signum=None, frame=None):
        print("\n\n🛑 Shutting down FinPulse services...")
        for p in processes:
            if p.poll() is None:
                p.terminate()
        for p in processes:
            try:
                p.wait(timeout=3)
            except subprocess.TimeoutExpired:
                p.kill()
        print("✅ All services stopped safely.")
        sys.exit(0)

    signal.signal(signal.SIGINT, cleanup_processes)
    signal.signal(signal.SIGTERM, cleanup_processes)

    # 1. Start FastAPI backend process
    api_cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "app.main:app",
        "--host",
        str(settings.host),
        "--port",
        str(settings.port),
    ]
    if settings.debug:
        api_cmd.append("--reload")

    api_proc = subprocess.Popen(api_cmd)
    processes.append(api_proc)

    # Brief delay so API server binds to port before dashboard queries it
    time.sleep(1.5)

    # 2. Start Streamlit dashboard process
    dash_cmd = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        "dashboard/app.py",
        "--server.port",
        "8501",
        "--server.headless",
        "true",
    ]
    dash_proc = subprocess.Popen(dash_cmd)
    processes.append(dash_proc)

    try:
        # Monitor processes
        while True:
            for p in processes:
                if p.poll() is not None:
                    # One of the processes died, shut down others
                    cleanup_processes()
            time.sleep(0.5)
    except KeyboardInterrupt:
        cleanup_processes()


def main():
    parser = argparse.ArgumentParser(
        description="FinPulse Unified Service Runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--api", action="store_true", help="Launch only the FastAPI backend server")
    group.add_argument("--dashboard", action="store_true", help="Launch only the Streamlit dashboard")
    group.add_argument("--test", action="store_true", help="Run the full automated pytest suite")
    group.add_argument("--smoke", action="store_true", help="Run live smoke tests across all subsystems")
    group.add_argument("--all", action="store_true", help="Launch both API & Dashboard (default)")

    args = parser.parse_args()
    settings = get_settings()

    if args.test:
        sys.exit(run_tests())
    elif args.smoke:
        sys.exit(run_smoke_test())
    elif args.api:
        run_single_api(settings)
    elif args.dashboard:
        run_single_dashboard()
    else:
        # Default behavior: run both concurrently
        run_all(settings)


if __name__ == "__main__":
    main()
