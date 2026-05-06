#!/usr/bin/env python3
"""
SkillMatch - Start Backend
Run from inside backend/ folder:
  source SM/bin/activate
  python3 scripts/start.py
"""
import subprocess
import sys
import os
from pathlib import Path

# Always run uvicorn from the backend/ directory
backend_dir = Path(__file__).parent.parent
os.chdir(backend_dir)

print("=" * 50)
print("  SkillMatch 2.0 Backend")
print("=" * 50)
print(f"  Working dir : {backend_dir}")
print(f"  Starting    : http://127.0.0.1:8000")
print(f"  Press Ctrl+C to stop")
print("=" * 50)

subprocess.run([
    sys.executable, "-m", "uvicorn",
    "main:app",
    "--reload",
    "--host", "127.0.0.1",
    "--port", "8000"
])