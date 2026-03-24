from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent
SRC_PATH = PROJECT_ROOT / "src"
if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))

from agro_dashboard.bootstrap import load_project_env
from agro_dashboard.ui import run_dashboard


load_project_env()


if __name__ == "__main__":
    run_dashboard()
