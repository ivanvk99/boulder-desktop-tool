from __future__ import annotations

from pathlib import Path

import geopandas as gpd


def _safe_float(value: float | int | None, decimals: int = 3) -> str:
    """
    Format a numeric value safely for reporting.
    """
    if value is None:
        return "N/A"

    try:
        return f"{float(value):.{decimals}f}"
    except (TypeError, ValueError):
        return "N/A"


def _metric_summary_block(gdf: gpd.GeoDataFrame, column: str, label: str) -> list[str]:
    """
    Create a few lines of summary statistics for one numeric column.
    """
    if column not in gdf.columns:
        return [f"{label}: column not found"]

    series = gdf[column].dropna()

    if series.empty:
        return [f"{label}: no values available"]

    return [
        f"{label}:",
        f"  Min:  {_safe_float(series.min())}",
        f"  Max:  {_safe_float(series.max())}",
        f"  Mean: {_safe_float(series.mean())}",
        f"  Median: {_safe_float(series.median())}",
    ]


def build_summary_report_text(
    gdf: gpd.GeoDataFrame,
    input_path: Path,
    output_dataset_path: Path,
    neighbor_distance: float,
    output_format: str,
) -> str:
    """
    Build a human-readable text report for the processed dataset.
    """
    feature_count = len(gdf)
    crs_text = str(gdf.crs) if gdf.crs is not None else "None"

    invalid_count = int((~gdf["is_valid"]).sum()) if "is_valid" in gdf.columns else 0
    empty_count = int(gdf["is_empty_geom"].sum()) if "is_empty_geom" in gdf.columns else 0
    overlap_count = int(gdf["has_ovlp"].sum()) if "has_ovlp" in gdf.columns else 0
    area_out_count = int(gdf["area_out"].sum()) if "area_out" in gdf.columns else 0
    nn_out_count = int(gdf["nn_out"].sum()) if "nn_out" in gdf.columns else 0

    lines: list[str] = []

    lines.append("BOULDER POLYGON ANALYSIS REPORT")
    lines.append("=" * 60)
    lines.append("")
    lines.append("INPUT")
    lines.append("-" * 60)
    lines.append(f"Input dataset: {input_path}")
    lines.append(f"Feature count: {feature_count}")
    lines.append(f"CRS: {crs_text}")
    lines.append("")

    lines.append("PARAMETERS")
    lines.append("-" * 60)
    lines.append(f"Neighbor distance threshold: {neighbor_distance} meters")
    lines.append(f"Output format: {output_format}")
    lines.append("")

    lines.append("METRIC SUMMARY")
    lines.append("-" * 60)
    for block in [
        _metric_summary_block(gdf, "area_m2", "Area (m²)"),
        _metric_summary_block(gdf, "perim_m", "Perimeter (m)"),
        _metric_summary_block(gdf, "compact", "Compactness"),
        _metric_summary_block(gdf, "nn_dist_m", "Nearest-neighbor distance (m)"),
        _metric_summary_block(gdf, "nbr_cnt", "Neighbor count"),
    ]:
        lines.extend(block)
        lines.append("")

    lines.append("QUALITY CONTROL SUMMARY")
    lines.append("-" * 60)
    lines.append(f"Invalid geometries: {invalid_count}")
    lines.append(f"Empty geometries: {empty_count}")
    lines.append(f"Overlapping polygons: {overlap_count}")
    lines.append(f"Area outliers: {area_out_count}")
    lines.append(f"Nearest-neighbor outliers: {nn_out_count}")
    lines.append("")

    if "qc_status" in gdf.columns:
        problem_rows = gdf[gdf["qc_status"] != "OK"]
        lines.append("FEATURES WITH QC ISSUES")
        lines.append("-" * 60)
        if problem_rows.empty:
            lines.append("No QC issues detected.")
        else:
            for _, row in problem_rows.iterrows():
                bld_id = row["bld_id"] if "bld_id" in row else "UNKNOWN_ID"
                qc_status = row["qc_status"]
                lines.append(f"{bld_id}: {qc_status}")
        lines.append("")

    lines.append("OUTPUT")
    lines.append("-" * 60)
    lines.append(f"Exported dataset: {output_dataset_path}")
    lines.append("")

    return "\n".join(lines)


def write_summary_report(
    report_text: str,
    output_dir: Path,
    report_name: str = "boulder_analysis_report.txt",
) -> Path:
    """
    Write the summary report text to disk.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    report_path = output_dir / report_name
    report_path.write_text(report_text, encoding="utf-8")
    return report_path