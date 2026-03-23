from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import geopandas as gpd


@dataclass
class DatasetSummary:
    """
    Simple information about a loaded spatial dataset.
    """
    path: Path
    feature_count: int
    crs: str
    geometry_types: list[str]
    columns: list[str]


def load_polygon_dataset(input_path: Path) -> gpd.GeoDataFrame:
    """
    Load a polygon dataset from a shapefile or other supported vector file.

    Parameters
    ----------
    input_path : Path
        Path to the input dataset.

    Returns
    -------
    gpd.GeoDataFrame
        Loaded GeoDataFrame.

    Raises
    ------
    FileNotFoundError
        If the input file does not exist.
    ValueError
        If the dataset is empty or does not contain polygon geometry.
    RuntimeError
        If reading fails for another reason.
    """
    if not input_path.exists():
        raise FileNotFoundError(f"Input file does not exist: {input_path}")

    try:
        gdf = gpd.read_file(input_path)
    except Exception as exc:
        raise RuntimeError(f"Failed to read dataset: {input_path}\n{exc}") from exc

    if gdf.empty:
        raise ValueError("Input dataset is empty.")

    geometry_types = sorted({str(geom_type) for geom_type in gdf.geom_type.dropna().unique()})

    allowed_types = {"Polygon", "MultiPolygon"}
    if not set(geometry_types).issubset(allowed_types):
        raise ValueError(
            "Input dataset must contain only polygon geometry. "
            f"Found geometry types: {geometry_types}"
        )

    return gdf


def validate_projected_crs(gdf: gpd.GeoDataFrame) -> None:
    """
    Ensure the dataset has a projected CRS.

    Why this matters:
    area, perimeter, and distance calculations should be done in projected
    coordinates, not in geographic latitude/longitude degrees.
    """
    if gdf.crs is None:
        raise ValueError(
            "Input dataset has no CRS defined. "
            "A projected CRS is required for area and distance calculations."
        )

    if not gdf.crs.is_projected:
        raise ValueError(
            f"Input dataset CRS is not projected: {gdf.crs}. "
            "Please use a projected CRS so area, perimeter, and distance are meaningful."
        )


def summarize_dataset(gdf: gpd.GeoDataFrame, input_path: Path) -> DatasetSummary:
    """
    Create a small summary of the dataset for logging/debugging/UI preview.
    """
    crs_value = str(gdf.crs) if gdf.crs is not None else "None"

    geometry_types = sorted({str(geom_type) for geom_type in gdf.geom_type.dropna().unique()})
    columns = list(gdf.columns)

    return DatasetSummary(
        path=input_path,
        feature_count=len(gdf),
        crs=crs_value,
        geometry_types=geometry_types,
        columns=columns,
    )