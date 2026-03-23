from __future__ import annotations

import sys
from pathlib import Path


def configure_python_path() -> None:
    """
    Add the local 'src' folder to sys.path so Python can import our package
    without installation.
    """
    project_root = Path(__file__).resolve().parent
    src_path = project_root / "src"

    if str(src_path) not in sys.path:
        sys.path.insert(0, str(src_path))


def verify_dependencies() -> None:
    """
    Import the main dependencies to confirm they are installed correctly.
    """
    import geopandas  # noqa: F401
    import numpy  # noqa: F401
    import pandas  # noqa: F401
    import pyogrio  # noqa: F401
    import pyproj  # noqa: F401
    import shapely  # noqa: F401
    from PySide6 import QtWidgets  # noqa: F401

    print("All required dependencies imported successfully.")


def main() -> None:
    """
    Application entry point.
    """
    configure_python_path()
    verify_dependencies()

    from boulder_tool.ui.main_window import launch_app

    launch_app()


if __name__ == "__main__":
    main()