from __future__ import annotations

from typing import Iterable

import geopandas as gpd
import pandas as pd
from shapely.validation import explain_validity


def _iqr_outlier_flags(values: pd.Series) -> pd.Series:
    """
    Return boolean flags for IQR-based outlier detection.

    A value is flagged as an outlier if it is below:
        Q1 - 1.5 * IQR
    or above:
        Q3 + 1.5 * IQR

    NaN values are treated as not outliers here.
    """
    clean_values = values.dropna()

    if clean_values.empty:
        return pd.Series([False] * len(values), index=values.index, dtype=bool)

    q1 = clean_values.quantile(0.25)
    q3 = clean_values.quantile(0.75)
    iqr = q3 - q1

    if iqr == 0:
        return pd.Series([False] * len(values), index=values.index, dtype=bool)

    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    return values.apply(
        lambda x: False if pd.isna(x) else (x < lower_bound or x > upper_bound)
    )


def flag_invalid_geometries(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """
    Add geometry validity fields:
    - is_empty_geom
    - is_valid
    - inv_reason
    """
    result = gdf.copy()

    is_empty_geom: list[bool] = []
    is_valid_flags: list[bool] = []
    invalid_reasons: list[str] = []

    for geom in result.geometry:
        if geom is None or geom.is_empty:
            is_empty_geom.append(True)
            is_valid_flags.append(False)
            invalid_reasons.append("Empty or missing geometry")
            continue

        valid = geom.is_valid
        is_empty_geom.append(False)
        is_valid_flags.append(valid)

        if valid:
            invalid_reasons.append("")
        else:
            invalid_reasons.append(explain_validity(geom))

    result["is_empty_geom"] = is_empty_geom
    result["is_valid"] = is_valid_flags
    result["inv_reason"] = invalid_reasons

    return result


def flag_overlaps(gdf: gpd.GeoDataFrame, area_tolerance: float = 1e-9) -> gpd.GeoDataFrame:
    """
    Flag polygons that overlap at positive area.

    Important:
    - touching boundaries is NOT counted as overlap
    - true area intersection IS counted as overlap

    Parameters
    ----------
    gdf : gpd.GeoDataFrame
        Input GeoDataFrame.
    area_tolerance : float
        Small tolerance to avoid floating-point noise.

    Returns
    -------
    gpd.GeoDataFrame
        GeoDataFrame with 'has_ovlp' column added.
    """
    result = gdf.copy()
    geometries = list(result.geometry)

    overlap_flags = [False] * len(result)

    for i, geom_i in enumerate(geometries):
        if geom_i is None or geom_i.is_empty:
            continue

        for j in range(i + 1, len(geometries)):
            geom_j = geometries[j]

            if geom_j is None or geom_j.is_empty:
                continue

            try:
                intersection = geom_i.intersection(geom_j)
            except Exception:
                # If geometry operation fails, we skip this pair.
                # Invalid geometry problems are already handled elsewhere.
                continue

            if not intersection.is_empty and intersection.area > area_tolerance:
                overlap_flags[i] = True
                overlap_flags[j] = True

    result["has_ovlp"] = overlap_flags
    return result


def flag_outliers(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """
    Add simple outlier flags based on IQR for:
    - area_m2
    - nn_dist_m
    """
    result = gdf.copy()

    if "area_m2" not in result.columns:
        raise ValueError("Column 'area_m2' is required before running outlier checks.")

    if "nn_dist_m" not in result.columns:
        raise ValueError("Column 'nn_dist_m' is required before running outlier checks.")

    result["area_out"] = _iqr_outlier_flags(result["area_m2"])
    result["nn_out"] = _iqr_outlier_flags(result["nn_dist_m"])

    return result


def build_qc_status(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """
    Build a combined human-readable QC status field.
    """
    result = gdf.copy()

    required_columns = [
        "is_empty_geom",
        "is_valid",
        "has_ovlp",
        "area_out",
        "nn_out",
    ]
    missing = [col for col in required_columns if col not in result.columns]
    if missing:
        raise ValueError(f"Missing QC columns before building status: {missing}")

    qc_status_values: list[str] = []

    for _, row in result.iterrows():
        issues: list[str] = []

        if row["is_empty_geom"]:
            issues.append("empty_geom")
        if not row["is_valid"]:
            issues.append("invalid_geom")
        if row["has_ovlp"]:
            issues.append("overlap")
        if row["area_out"]:
            issues.append("area_outlier")
        if row["nn_out"]:
            issues.append("nn_outlier")

        qc_status_values.append("OK" if not issues else "; ".join(issues))

    result["qc_status"] = qc_status_values
    return result


def run_quality_checks(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """
    Run the full QC pipeline.
    """
    result = gdf.copy()
    result = flag_invalid_geometries(result)
    result = flag_overlaps(result)
    result = flag_outliers(result)
    result = build_qc_status(result)
    return result