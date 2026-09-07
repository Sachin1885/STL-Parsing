# STL Parsing

A focused Python utility for analyzing binary STL models and estimating basic 3D-printing metrics.

## Overview

The script reads binary STL triangle data and computes mesh volume, an axis-aligned bounding box, layer count, cross-section perimeter, and a simplified print-time estimate.

## Features

- Binary STL parsing using Python's standard library
- Signed-tetrahedra volume computation
- Axis-aligned bounding-box calculation
- Layer-count calculation for a configurable layer height
- Cross-section perimeter sampling across layers
- Simplified print-time estimation from perimeter length and print speed

## Tech Stack

- Python
- Standard library modules: `struct`, `math`

## Input

The script expects a binary STL file named `DrucksShoe.stl` in the project root. The repository includes that model file for the current assessment example.

## Usage

Run the analysis from the repository root:

```bash
python assessment.py
```

The script prints volume, bounding-box ranges, model height, layer count, total perimeter length, and estimated print time.

## Methodology

- Volume is computed from the signed volume of tetrahedra formed by each triangle and the origin.
- The bounding box is derived from the minimum and maximum vertex coordinates.
- Perimeter sampling intersects triangles with horizontal planes at `0.2 mm` intervals by default.
- Print time is estimated from total perimeter and a default speed of `60 mm/s`.

## Limitations

- The parser targets binary STL input; ASCII STL is not documented or handled by this script.
- Print-time estimation is simplified and does not model acceleration, travel moves, retractions, or slicer-specific settings.
- No external deployment or live demo is provided.

## Project Files

- `assessment.py` - parser and metric calculations
- `DrucksShoe.stl` - sample binary STL input
- `Assessment_Writeup.md` - technical assessment notes

## Author

[Sachin Kumar](https://github.com/Sachin1885)
