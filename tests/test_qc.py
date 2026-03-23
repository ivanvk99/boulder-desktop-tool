from __future__ import annotations

import geopandas as gpd
from shapely.geometry import Polygon

from boulder_tool.core.analysis import calculate_basic_metrics, calculate_neighbor_metrics
from boulder_tool.core.qc import flag_overlaps, run_quality_checks


def make_square(min_x: float, min_y: float, size: float = 1.0) -> Polygon:
    return Polygon(
        [
            (min_x, min_y),
            (min_x + size, min_y),
            (min_x + size, min_y + size),
            (min_x, min_y + size),
        ]
    )


def test_flag_overlaps_true_overlap() -> None:
    """
    These two squares overlap by area.
    """
    gdf = gpd.GeoDataFrame(
        {"id": [None, None]},
        geometry=[
            make_square(0, 0, 2.0),
            make_square(1, 0, 2.0),
        ],
        crs="EPSG:3857",
    )

    result = flag_overlaps(gdf)

    assert bool(result.iloc[0]["has_ovlp"]) is True
    assert bool(result.iloc[1]["has_ovlp"]) is True


def test_flag_overlaps_touching_only_is_not_overlap() -> None:
    """
    These squares touch at the border but do not overlap by area.
    """
    gdf = gpd.GeoDataFrame(
        {"id": [None, None]},
        geometry=[
            make_square(0, 0, 1.0),
            make_square(1, 0, 1.0),
        ],
        crs="EPSG:3857",
    )

    result = flag_overlaps(gdf)

    assert bool(result.iloc[0]["has_ovlp"]) is False
    assert bool(result.iloc[1]["has_ovlp"]) is False


def test_run_quality_checks_creates_expected_columns() -> None:
    gdf = gpd.GeoDataFrame(
        {"id": [None, None]},
        geometry=[make_square(0, 0), make_square(2, 0)],
        crs="EPSG:3857",
    )

    gdf = calculate_basic_metrics(gdf)
    gdf = calculate_neighbor_metrics(gdf, neighbor_distance=1.5)
    result = run_quality_checks(gdf)

    expected_columns = {
        "is_empty_geom",
        "is_valid",
        "inv_reason",
        "has_ovlp",
        "area_out",
        "nn_out",
        "qc_status",
    }

    assert expected_columns.issubset(set(result.columns))