from __future__ import annotations

from pathlib import Path

import geopandas as gpd


def _normalize_output_format(output_format: str) -> str:
    """
    Normalize and validate the output format.
    """
    fmt = output_format.strip().lower()

    if fmt not in {"gpkg", "shp"}:
        raise ValueError("output_format must be either 'gpkg' or 'shp'.")

    return fmt


def _build_output_path(output_dir: Path, base_name: str, output_format: str) -> Path:
    """
    Build the final dataset output path.
    """
    if output_format == "gpkg":
        return output_dir / f"{base_name}.gpkg"

    return output_dir / f"{base_name}.shp"


def _make_shapefile_safe_copy(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """
    Return a copy of the GeoDataFrame with shapefile-safe column names.

    Shapefile field names are limited, so we shorten or rename any columns
    that may cause problems.
    """
    result = gdf.copy()

    rename_map = {
        "is_empty_geom": "is_empty",
    }

    # If any future column names exceed 10 characters and are not mapped,
    # we shorten them safely.
    used_names = set()
    final_rename_map: dict[str, str] = {}

    for original_col in result.columns:
        if original_col == "geometry":
            continue

        if original_col in rename_map:
            new_col = rename_map[original_col]
        else:
            new_col = original_col[:10]

        # Ensure uniqueness after shortening
        candidate = new_col
        counter = 1
        while candidate in used_names:
            suffix = str(counter)
            candidate = f"{new_col[:10 - len(suffix)]}{suffix}"
            counter += 1

        used_names.add(candidate)

        if candidate != original_col:
            final_rename_map[original_col] = candidate

    if final_rename_map:
        result = result.rename(columns=final_rename_map)

    return result


def export_dataset(
    gdf: gpd.GeoDataFrame,
    output_dir: Path,
    base_name: str = "boulder_analysis",
    output_format: str = "gpkg",
) -> Path:
    """
    Export the processed GeoDataFrame to GeoPackage or Shapefile.

    Parameters
    ----------
    gdf : gpd.GeoDataFrame
        The processed dataset to export.
    output_dir : Path
        Directory where output files should be written.
    base_name : str
        Base name of the output file.
    output_format : str
        Either 'gpkg' or 'shp'.

    Returns
    -------
    Path
        Path to the main output file.
    """
    fmt = _normalize_output_format(output_format)
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = _build_output_path(output_dir, base_name, fmt)

    export_gdf = gdf.copy()

    if fmt == "shp":
        export_gdf = _make_shapefile_safe_copy(export_gdf)
        export_gdf.to_file(output_path, driver="ESRI Shapefile")
    else:
        export_gdf.to_file(output_path, driver="GPKG")

    return output_path