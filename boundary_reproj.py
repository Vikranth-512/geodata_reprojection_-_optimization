import geopandas as gpd

# Input and output paths
input_path = r"C:\VIT Hackathon\Boundary.geojson"
output_path = r"C:\VIT Hackathon\Boundary_3857.geojson"

# Load the GeoJSON
gdf = gpd.read_file(input_path)

# Confirm original CRS
print("Original CRS:", gdf.crs)

# Reproject to EPSG:3857
gdf_3857 = gdf.to_crs(epsg=3857)

# Confirm new CRS
print("Reprojected CRS:", gdf_3857.crs)

# Save the reprojected GeoJSON
gdf_3857.to_file(output_path, driver="GeoJSON")

print(f"Reprojected GeoJSON saved to: {output_path}")