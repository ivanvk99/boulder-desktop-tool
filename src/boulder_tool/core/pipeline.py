from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import geopandas as gpd

from boulder_tool.core.analysis import calculate_spatial_metrics
from boulder_tool.core.data_io import (
    load_polygon_dataset,
    summarize_dataset,
    validate_projected_crs,
)
from boulder_tool.core.exporter import export_dataset
from boulder_tool.core.qc import run_quality_checks
from boulder_tool.core.report import build_summary_report_text, write_summary_report
from boulder_tool.utils.formatting import build_output_base_name


@dataclass
class PipelineResult:
    """
    Result object returned by the full analysis pipeline.
    """
    gdf: gpd.GeoDataFrame
    output_dataset_path: Path
    report_path: Path
    summary_text: str


def run_full_pipeline(
    input_path: Path,
    output_dir: Path,
    neighbor_distance: float = 1.0,
    output_format: str = "gpkg",
    id_prefix: str = "BLD",
    base_name: str | None = None,
) -> PipelineResult:
    """
    Run the full processing pipeline:
    - load dataset
    - validate CRS
    - calculate spatial metrics
    - run QC checks
    - export enriched dataset
    - generate text report

    Returns
    -------
    PipelineResult
        Object containing the processed GeoDataFrame and output paths.
    """
    gdf = load_polygon_dataset(input_path)
    validate_projected_crs(gdf)
    dataset_summary = summarize_dataset(gdf, input_path)

    resolved_base_name = base_name or build_output_base_name(input_path)

    enriched_gdf = calculate_spatial_metrics(
        gdf,
        neighbor_distance=neighbor_distance,
        id_prefix=id_prefix,
    )

    qc_gdf = run_quality_checks(enriched_gdf)

    output_dataset_path = export_dataset(
        qc_gdf,
        output_dir=output_dir,
        base_name=resolved_base_name,
        output_format=output_format,
    )

    report_text = build_summary_report_text(
        qc_gdf,
        input_path=input_path,
        output_dataset_path=output_dataset_path,
        neighbor_distance=neighbor_distance,
        output_format=output_format,
    )

    report_path = write_summary_report(
        report_text,
        output_dir=output_dir,
        report_name=f"{resolved_base_name}_report.txt",
    )

    invalid_count = int((~qc_gdf["is_valid"]).sum())
    empty_count = int(qc_gdf["is_empty_geom"].sum())
    overlap_count = int(qc_gdf["has_ovlp"].sum())
    area_out_count = int(qc_gdf["area_out"].sum())
    nn_out_count = int(qc_gdf["nn_out"].sum())

    preview_lines: list[str] = []
    preview_lines.append("BOULDER POLYGON TOOL - ANALYSIS COMPLETE")
    preview_lines.append("=" * 60)
    preview_lines.append("")
    preview_lines.append("INPUT")
    preview_lines.append("-" * 60)
    preview_lines.append(f"Input dataset: {input_path}")
    preview_lines.append(f"Feature count: {dataset_summary.feature_count}")
    preview_lines.append(f"CRS: {dataset_summary.crs}")
    preview_lines.append(f"Geometry types: {dataset_summary.geometry_types}")
    preview_lines.append("Measurement units assume projected CRS units (meters).")
    preview_lines.append("")
    preview_lines.append("PARAMETERS")
    preview_lines.append("-" * 60)
    preview_lines.append(f"Neighbor distance threshold: {neighbor_distance} m")
    preview_lines.append(f"Output format: {output_format}")
    preview_lines.append(f"Output base name: {resolved_base_name}")
    preview_lines.append("")
    preview_lines.append("QC SUMMARY")
    preview_lines.append("-" * 60)
    preview_lines.append(f"Invalid geometries: {invalid_count}")
    preview_lines.append(f"Empty geometries: {empty_count}")
    preview_lines.append(f"Overlapping polygons: {overlap_count}")
    preview_lines.append(f"Area outliers: {area_out_count}")
    preview_lines.append(f"Nearest-neighbor outliers: {nn_out_count}")
    preview_lines.append("")
    preview_lines.append("OUTPUT")
    preview_lines.append("-" * 60)
    preview_lines.append(f"Dataset: {output_dataset_path}")
    preview_lines.append(f"Report: {report_path}")
    preview_lines.append("")
    preview_lines.append("FIRST 10 FEATURES")
    preview_lines.append("-" * 60)

    preview_columns = [
        "bld_id",
        "area_m2",
        "perim_m",
        "nn_dist_m",
        "nbr_cnt",
        "qc_status",
    ]
    preview_lines.append(qc_gdf[preview_columns].head(10).to_string(index=False))

    summary_text = "\n".join(preview_lines)

    return PipelineResult(
        gdf=qc_gdf,
        output_dataset_path=output_dataset_path,
        report_path=report_path,
        summary_text=summary_text,
    )