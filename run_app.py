import os
import subprocess
import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
VENV_DIR = BASE_DIR / ".venv"
VENV_PYTHON = (
    VENV_DIR / "Scripts" / "python.exe"
    if os.name == "nt"
    else VENV_DIR / "bin" / "python"
)


def packages_available():
    if not VENV_PYTHON.exists():
        return False
    result = subprocess.run(
        [
            str(VENV_PYTHON),
            "-c",
            "import pandas, numpy, sklearn, streamlit",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    return result.returncode == 0


def main():
    if sys.version_info < (3, 11):
        raise SystemExit("Python 3.11 or newer is required.")

    if not VENV_PYTHON.exists():
        print("Creating a local virtual environment...")
        subprocess.run([sys.executable, "-m", "venv", str(VENV_DIR)], check=True)

    if not packages_available() or not VENV_PYTHON.exists():
        print("Installing required packages...")
        subprocess.run(
            [
                str(VENV_PYTHON),
                "-m",
                "pip",
                "install",
                "--upgrade",
                "pip",
            ],
            check=True,
        )
        subprocess.run(
            [
                str(VENV_PYTHON),
                "-m",
                "pip",
                "install",
                "-r",
                str(BASE_DIR / "requirements.txt"),
            ],
            check=True,
        )

    subprocess.run(
        [
            str(VENV_PYTHON),
            "-m",
            "streamlit",
            "run",
            str(BASE_DIR / "medscan_app.py"),
            "--server.headless=true",
            "--server.port=8501",
            "--server.address=0.0.0.0",
        ],
        cwd=BASE_DIR,
        check=False,
    )


if __name__ == "__main__":
    main()
