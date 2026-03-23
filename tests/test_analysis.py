from __future__ import annotations

import math

import geopandas as gpd
from shapely.geometry import Polygon

from boulder_tool.core.analysis import (
    calculate_basic_metrics,
    calculate_neighbor_metrics,
    generate_boulder_ids,
)


def make_square(min_x: float, min_y: float, size: float = 1.0) -> Polygon:
    """
    Create a square polygon for simple geometry tests.
    """
    return Polygon(
        [
            (min_x, min_y),
            (min_x + size, min_y),
            (min_x + size, min_y + size),
            (min_x, min_y + size),
        ]
    )


def test_generate_boulder_ids() -> None:
    gdf = gpd.GeoDataFrame(
        {"id": [None, None, None]},
        geometry=[make_square(0, 0), make_square(2, 0), make_square(4, 0)],
        crs="EPSG:3857",
    )

    result = generate_boulder_ids(gdf, prefix="BLD")

    assert list(result["bld_id"]) == ["BLD_001", "BLD_002", "BLD_003"]


def test_calculate_basic_metrics_for_unit_square() -> None:
    gdf = gpd.GeoDataFrame(
        {"id": [None]},
        geometry=[make_square(0, 0, size=1.0)],
        crs="EPSG:3857",
    )

    result = calculate_basic_metrics(gdf)
    row = result.iloc[0]

    assert math.isclose(row["area_m2"], 1.0, rel_tol=1e-9)
    assert math.isclose(row["perim_m"], 4.0, rel_tol=1e-9)
    assert math.isclose(row["cent_x"], 0.5, rel_tol=1e-9)
    assert math.isclose(row["cent_y"], 0.5, rel_tol=1e-9)

    expected_compactness = (4.0 * math.pi * 1.0) / (4.0 ** 2)
    assert math.isclose(row["compact"], expected_compactness, rel_tol=1e-9)


def test_calculate_neighbor_metrics_edge_to_edge_distance() -> None:
    """
    Two 1x1 squares:
    - first from x=0 to x=1
    - second from x=2 to x=3

    Edge-to-edge distance should be 1.0
    """
    gdf = gpd.GeoDataFrame(
        {"id": [None, None]},
        geometry=[make_square(0, 0), make_square(2, 0)],
        crs="EPSG:3857",
    )

    result = calculate_neighbor_metrics(gdf, neighbor_distance=1.5)

    assert math.isclose(result.iloc[0]["nn_dist_m"], 1.0, rel_tol=1e-9)
    assert math.isclose(result.iloc[1]["nn_dist_m"], 1.0, rel_tol=1e-9)
    assert int(result.iloc[0]["nbr_cnt"]) == 1
    assert int(result.iloc[1]["nbr_cnt"]) == 1


def test_calculate_neighbor_metrics_touching_polygons_have_zero_distance() -> None:
    """
    Two touching 1x1 squares should have edge-to-edge distance 0.
    """
    gdf = gpd.GeoDataFrame(
        {"id": [None, None]},
        geometry=[make_square(0, 0), make_square(1, 0)],
        crs="EPSG:3857",
    )

    result = calculate_neighbor_metrics(gdf, neighbor_distance=0.0)

    assert math.isclose(result.iloc[0]["nn_dist_m"], 0.0, rel_tol=1e-9)
    assert math.isclose(result.iloc[1]["nn_dist_m"], 0.0, rel_tol=1e-9)
    assert int(result.iloc[0]["nbr_cnt"]) == 1
    assert int(result.iloc[1]["nbr_cnt"]) == 1