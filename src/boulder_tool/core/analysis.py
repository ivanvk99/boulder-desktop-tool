from __future__ import annotations

import math

import geopandas as gpd


def generate_boulder_ids(gdf: gpd.GeoDataFrame, prefix: str = "BLD") -> gpd.GeoDataFrame:
    """
    Add a sequential boulder ID column like BLD_001, BLD_002, ...

    Parameters
    ----------
    gdf : gpd.GeoDataFrame
        Input GeoDataFrame.
    prefix : str
        ID prefix.

    Returns
    -------
    gpd.GeoDataFrame
        GeoDataFrame with a new 'bld_id' column.
    """
    result = gdf.copy()
    result["bld_id"] = [f"{prefix}_{i:03d}" for i in range(1, len(result) + 1)]
    return result


def calculate_basic_metrics(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """
    Calculate basic polygon metrics:
    - area
    - perimeter
    - centroid X
    - centroid Y
    - compactness

    Compactness formula used:
        4 * pi * area / perimeter^2

    This is often called a Polsby-Popper style compactness score.
    Values are higher for more compact shapes.

    Returns
    -------
    gpd.GeoDataFrame
        GeoDataFrame with added metric columns.
    """
    result = gdf.copy()

    result["area_m2"] = result.geometry.area
    result["perim_m"] = result.geometry.length

    centroids = result.geometry.centroid
    result["cent_x"] = centroids.x
    result["cent_y"] = centroids.y

    def compute_compactness(area: float, perimeter: float) -> float:
        if perimeter <= 0:
            return 0.0
        return (4.0 * math.pi * area) / (perimeter ** 2)

    result["compact"] = [
        compute_compactness(area, perimeter)
        for area, perimeter in zip(result["area_m2"], result["perim_m"])
    ]

    return result


def calculate_neighbor_metrics(
    gdf: gpd.GeoDataFrame,
    neighbor_distance: float,
) -> gpd.GeoDataFrame:
    """
    Calculate neighbor-related metrics:
    - nearest-neighbor edge-to-edge distance
    - number of neighbors within a given distance threshold

    Important:
    This uses actual polygon geometry distance, not centroid distance.

    Parameters
    ----------
    gdf : gpd.GeoDataFrame
        Input GeoDataFrame.
    neighbor_distance : float
        Distance threshold in CRS units (meters for EPSG:25884).

    Returns
    -------
    gpd.GeoDataFrame
        GeoDataFrame with added 'nn_dist_m' and 'nbr_cnt' columns.
    """
    result = gdf.copy()

    if neighbor_distance < 0:
        raise ValueError("neighbor_distance must be 0 or greater.")

    geometries = list(result.geometry)

    nn_distances: list[float] = []
    neighbor_counts: list[int] = []

    for i, geom_i in enumerate(geometries):
        if geom_i is None or geom_i.is_empty:
            nn_distances.append(float("nan"))
            neighbor_counts.append(0)
            continue

        min_distance = float("inf")
        count_within_threshold = 0

        for j, geom_j in enumerate(geometries):
            if i == j:
                continue

            if geom_j is None or geom_j.is_empty:
                continue

            distance = geom_i.distance(geom_j)

            if distance < min_distance:
                min_distance = distance

            if distance <= neighbor_distance:
                count_within_threshold += 1

        if min_distance == float("inf"):
            min_distance = float("nan")

        nn_distances.append(min_distance)
        neighbor_counts.append(count_within_threshold)

    result["nn_dist_m"] = nn_distances
    result["nbr_cnt"] = neighbor_counts

    return result


def calculate_spatial_metrics(
    gdf: gpd.GeoDataFrame,
    neighbor_distance: float = 1.0,
    id_prefix: str = "BLD",
) -> gpd.GeoDataFrame:
    """
    Run the full spatial metrics pipeline.

    Parameters
    ----------
    gdf : gpd.GeoDataFrame
        Input GeoDataFrame.
    neighbor_distance : float
        Neighbor threshold in CRS units.
    id_prefix : str
        Prefix for generated IDs.

    Returns
    -------
    gpd.GeoDataFrame
        GeoDataFrame with all metric columns added.
    """
    result = gdf.copy()
    result = generate_boulder_ids(result, prefix=id_prefix)
    result = calculate_basic_metrics(result)
    result = calculate_neighbor_metrics(result, neighbor_distance=neighbor_distance)
    return result