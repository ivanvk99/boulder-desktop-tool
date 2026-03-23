from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class AppInfo:
    """
    Basic application metadata.
    """
    name: str = "Boulder Polygon Tool"
    version: str = "0.1.0"


@dataclass
class AnalysisSettings:
    """
    Basic settings for analysis.

    We are starting simple and will extend this in later steps.
    """
    input_path: Optional[Path] = None
    neighbor_distance: float = 1.0
    output_path: Optional[Path] = None
    output_format: str = "gpkg"