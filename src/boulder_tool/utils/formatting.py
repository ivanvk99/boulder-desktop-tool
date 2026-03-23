from __future__ import annotations

import re
from pathlib import Path


def build_output_base_name(input_path: Path) -> str:
    """
    Build a safe output base name from the input file name.

    Example:
        Test_Manually_Picked_Boulders.shp
    becomes:
        test_manually_picked_boulders_analysis
    """
    stem = input_path.stem.lower()
    stem = re.sub(r"[^a-z0-9_]+", "_", stem)
    stem = re.sub(r"_+", "_", stem).strip("_")

    if not stem:
        stem = "boulder_dataset"

    return f"{stem}_analysis"