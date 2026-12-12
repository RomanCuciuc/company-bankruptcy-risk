"""Create a local environment and install project dependencies."""
from pathlib import Path
import os
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parents[1]


def main():
    environment = ROOT / ".venv"
    python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if environment.is_symlink() or not environment.resolve().is_relative_to(ROOT.resolve()):
        raise RuntimeError("The .venv directory must be inside this project.")
    if environment.exists() and not python.is_file():
        raise RuntimeError("The existing .venv is incomplete or belongs to another operating system. Move it aside and run setup again.")
    if not python.exists():
        print("Creating the project's Python environment...", flush=True)
        venv.EnvBuilder(with_pip=True).create(environment)
    print("Installing requirements.txt into .venv. Internet access is required...", flush=True)
    subprocess.run([str(python), "-m", "pip", "install", "-r", str(ROOT / "requirements.txt")], check=True)
    subprocess.run([str(python), "-c", "import numpy, pandas, scipy, sklearn, matplotlib, reportlab, xgboost"], check=True)
    if os.name != "nt":
        for name in ("run_report.sh", "run_report.command", "run_training_and_report.sh", "run_training_and_report.command", "install_dependencies.sh"):
            path = ROOT / name
            if path.is_file() and not path.is_symlink():
                path.chmod(path.stat().st_mode | 0o111)
    print("Setup complete. Run run_report.bat on Windows or run_report.command on macOS.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"Setup failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
