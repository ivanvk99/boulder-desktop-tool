# Boulder Polygon Tool

This is a small desktop Python tool for analysing manually digitized boulder polygons.

The goal of the project was to build something practical and easy to use: load a polygon shapefile, calculate useful spatial metrics, check for common data quality issues, and export the results in a format that can be opened again in GIS software.

I kept the GUI simple on purpose so the focus stays on the spatial processing workflow.

---

## What the tool does

The application can:

- load a polygon shapefile
- generate unique IDs like `BLD_001`, `BLD_002`, ...
- calculate:
  - area
  - perimeter
  - centroid coordinates
  - compactness
  - nearest-neighbour distance using **edge-to-edge polygon distance**
  - number of neighbours within a configurable distance threshold
- detect:
  - invalid geometries
  - empty geometries
  - overlapping polygons
  - area outliers
  - nearest-neighbour distance outliers
- export the enriched dataset to:
  - GeoPackage (`.gpkg`)
  - Shapefile (`.shp`)
- generate a text summary report
- run everything through a simple PySide6 desktop GUI

---

## Installation

I tested the project with **Python 3.11**.

### 1. Create and activate a virtual environment

On macOS / Linux:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

---

## How to run the tool

From the project root, run:

```bash
python app.py
```

This opens the desktop GUI.

---

## How to use the GUI

1. Select the input shapefile
2. Select the output folder
3. Set the neighbour distance threshold
4. Choose the output format (`gpkg` or `shp`)
5. Click **Run Analysis**
6. Review the results in the text panel
7. Open the exported dataset and the generated report from the output folder

---

## Input data

For local use, the input shapefile should be placed in:

```text
data/input/
```

Example:

```text
data/input/Test_Manually_Picked_Boulders.shp
data/input/Test_Manually_Picked_Boulders.shx
data/input/Test_Manually_Picked_Boulders.dbf
data/input/Test_Manually_Picked_Boulders.prj
```

Important note: a shapefile is not just one file. The `.shp`, `.shx`, `.dbf`, and usually `.prj` files need to stay together.

---

## Output

The tool produces two main outputs:

1. an enriched spatial dataset (`.gpkg` or `.shp`)
2. a text summary report (`.txt`)

Typical output names look like this:

```text
test_manually_picked_boulders_analysis.gpkg
test_manually_picked_boulders_analysis_report.txt
```

---

## Output fields

### Spatial metric fields

- `bld_id`
- `area_m2`
- `perim_m`
- `cent_x`
- `cent_y`
- `compact`
- `nn_dist_m`
- `nbr_cnt`

### Quality control fields

- `is_empty_geom`
- `is_valid`
- `inv_reason`
- `has_ovlp`
- `area_out`
- `nn_out`
- `qc_status`

If the output format is shapefile, some field names may be shortened because shapefile has stricter field name limits than GeoPackage.

---

## Why GeoPackage is the default

GeoPackage is the default output format because it is a better fit for this kind of workflow than shapefile.

Main reasons:

- it stores everything in one file
- it supports longer field names
- it has fewer legacy limitations
- it is generally cleaner for enriched GIS outputs

Shapefile export is still supported because it is common and sometimes expected, but GeoPackage is the format I would recommend using first.

---

## Project structure

```text
boulder_tool/
├─ app.py
├─ README.md
├─ requirements.txt
├─ data/
│  └─ input/
├─ outputs/
├─ src/
│  └─ boulder_tool/
│     ├─ __init__.py
│     ├─ ui/
│     │  └─ main_window.py
│     ├─ core/
│     │  ├─ models.py
│     │  ├─ data_io.py
│     │  ├─ analysis.py
│     │  ├─ qc.py
│     │  ├─ exporter.py
│     │  ├─ report.py
│     │  └─ pipeline.py
│     └─ utils/
│        └─ formatting.py
└─ tests/
```

---

## Architectural decisions and why I made them

I split the project into small modules so the GUI code stays separate from the spatial processing code.

- `data_io.py` handles loading and validation
- `analysis.py` handles metric calculations
- `qc.py` handles data quality checks
- `exporter.py` handles writing outputs
- `report.py` builds the text report
- `pipeline.py` connects the workflow together
- `main_window.py` handles the desktop interface

I made that choice because it keeps the code easier to understand, easier to debug, and easier to extend. It also means the GUI does not contain the actual GIS logic.

Another decision I made was to keep the GUI simple. I did not add a map canvas because the assignment could already be completed well without it, and I wanted to focus on the core spatial analysis and export workflow first.

---

## Design decisions and trade-offs

A few choices were deliberate:

- I used a simple desktop GUI instead of a more complex GIS-style interface
- I used direct polygon geometry distance instead of centroid distance, because the task specifically needed edge-to-edge nearest-neighbour distance
- I used a readable pairwise comparison approach for neighbour and overlap checks because the provided dataset is small
- I used a plain text report instead of PDF, because it is simpler and more reliable for an MVP
- I kept processing synchronous in the GUI, because for this dataset size it runs quickly and keeps the implementation simpler

If the dataset were much larger, I would optimise some parts differently.

---

## Spatial analysis decisions

### CRS handling

The tool checks that the dataset has a **projected CRS** before running area, perimeter, and distance calculations.

This matters because if the layer is in geographic coordinates (latitude/longitude), then those measurements would not be meaningful in meters.

### Nearest-neighbour distance

Nearest-neighbour distance is calculated as **the minimum edge-to-edge distance between polygon geometries**, not centroid-to-centroid distance.

That means:

- touching polygons have distance `0`
- overlapping polygons also have distance `0`
- separated polygons return the true minimum geometry distance

### Overlap detection

Overlap is treated as a **positive-area intersection**.

So:

- polygons that only touch at the border are **not** flagged as overlap
- polygons that actually share area **are** flagged as overlap

### Outlier detection

Outliers are flagged using a simple **IQR-based rule** for:

- area
- nearest-neighbour distance

I used this because it is easy to explain, easy to implement, and good enough for an MVP version of the tool.

---

## Assumptions

A few assumptions were made while building the tool:

- the input dataset is polygon-based
- the input dataset has a valid projected CRS
- CRS units are meters
- the dataset is small enough that a readable pairwise geometry approach is acceptable
- the main goal is to deliver a strong, practical MVP rather than a production-scale GIS platform

---

## Tested on the provided dataset

The tool was tested on the provided manually digitized boulder polygon dataset.

During testing, I observed:

- polygon geometry dataset
- 55 features
- existing `id` field was empty
- CRS detected as `EPSG:25884`

---

## Example outputs

An example run can produce files like:

```text
test_manually_picked_boulders_analysis.gpkg
test_manually_picked_boulders_analysis_report.txt
```

The dataset contains the original polygons plus the added metric and QC fields, and the report contains a readable summary of the run.

---

## Optional tests

I added a small `pytest` test suite for some of the core logic:

- ID generation
- basic metric calculation
- neighbour distance behaviour
- overlap detection
- output name formatting

The tests focus on the non-GUI logic, since that is the most important part to validate first.

Run them with:

```bash
pytest
```

---

## What I would improve with more time

With more time, I would probably extend the project in these directions:

- move processing into a background worker so the GUI stays responsive on larger datasets
- add a progress bar
- add a map preview or feature highlighting
- add optional geometry-fixing tools
- make outlier detection more configurable
- add more unit tests for edge cases
- package the tool as a standalone executable

---

## Final note

The goal of this project was not to build a full GIS platform, but to build a clean and usable tool that solves the assignment requirements in a sensible way.