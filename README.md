# Boundary GeoJSON Reprojection

## Overview

This project handles the reprojection of geographic boundary data from one coordinate reference system (CRS) to another. Specifically, it converts a boundary GeoJSON from **EPSG:32643 (WGS 84 / UTM zone 43N)** to **EPSG:3857 (Web Mercator)**. The focus is on preserving all geometry types—including 3D geometries (LineStringZ)—and associated attribute fields such as `ELEVATION`.

---

## Theory

Geospatial data is represented using coordinate reference systems (CRS) that define how locations on the Earth's surface are projected onto a flat map. Different applications and mapping services often require data in specific CRSs:

- **EPSG:32643 (UTM zone 43N)**  
  - Uses meters as units.  
  - Suitable for local, high-precision mapping.  
  - Maintains accurate measurements over small to medium regions.

- **EPSG:3857 (Web Mercator)**  
  - Widely used by web mapping platforms like Google Maps and MapLibre.  
  - Preserves shapes reasonably well for visualization, though distances and areas can be distorted.  
  - Uses meters in a projected coordinate system suitable for tiled maps.

Reprojection involves transforming coordinates from one CRS to another while maintaining the spatial relationships of geometries. When a geometry includes Z-values (e.g., elevation), these are preserved to maintain 3D context.

---

## Workflow

1. **Load GeoJSON**  
   The boundary file is read from disk, retaining both its geometry (LineStringZ) and attributes (ELEVATION).

2. **Inspect Original CRS**  
   Confirm that the input data is in EPSG:32643, ensuring the transformation uses the correct source reference system.

3. **Reproject Coordinates**  
   All geometries are transformed to EPSG:3857 using a robust CRS transformation algorithm.  
   - Horizontal coordinates are projected according to the Web Mercator formula.  
   - Z-values are maintained throughout the process.

4. **Save Reprojected Data**  
   The resulting GeoJSON retains the same attribute fields and geometry types but now references the new CRS, making it suitable for web mapping and analytics.

---

## Applications

- Integrating local survey boundaries into web-based GIS platforms.  
- Preparing geospatial data for tile-based rendering engines (e.g., MapLibre, Leaflet, or Google Maps).  
- Preserving 3D geometry information for elevation-aware analysis.  
- Standardizing data from different sources for combined visualization or spatial analysis workflows.