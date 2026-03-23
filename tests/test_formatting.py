from __future__ import annotations

from pathlib import Path

from boulder_tool.utils.formatting import build_output_base_name


def test_build_output_base_name() -> None:
    input_path = Path("Test_Manually_Picked_Boulders.shp")
    result = build_output_base_name(input_path)

    assert result == "test_manually_picked_boulders_analysis"


def test_build_output_base_name_handles_symbols() -> None:
    input_path = Path("My Weird File (Final)!.shp")
    result = build_output_base_name(input_path)

    assert result == "my_weird_file_final_analysis"