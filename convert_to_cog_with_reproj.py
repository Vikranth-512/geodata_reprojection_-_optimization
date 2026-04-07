import os
import sys
import time
import rasterio
from rasterio.enums import Resampling
from rasterio.shutil import copy as rio_copy
from rasterio.warp import calculate_default_transform, reproject
from rio_cogeo.cogeo import cog_translate
from rio_cogeo.profiles import cog_profiles

def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)

def reproject_to_3857(src_path, dst_path):
    log("Starting reprojection to EPSG:3857")
    with rasterio.open(src_path) as src:
        dst_crs = "EPSG:3857"
        transform, width, height = calculate_default_transform(
            src.crs, dst_crs, src.width, src.height, *src.bounds
        )

        profile = src.profile.copy()
        profile.update({
            "crs": dst_crs,
            "transform": transform,
            "width": width,
            "height": height,
            "BIGTIFF": "YES",
            "tiled": True,
            "blockxsize": 256,
            "blockysize": 256,
            "compress": "DEFLATE"
        })

        with rasterio.open(dst_path, "w", **profile) as dst:
            for i in range(1, src.count + 1):
                log(f"Reprojecting band {i}/{src.count}")
                reproject(
                    source=rasterio.band(src, i),
                    destination=rasterio.band(dst, i),
                    src_transform=src.transform,
                    src_crs=src.crs,
                    dst_transform=transform,
                    dst_crs=dst_crs,
                    resampling=Resampling.bilinear
                )

    log("Reprojection complete")

def convert_rgba_to_rgb(src_path, dst_path):
    log("Checking for RGBA → RGB conversion")
    with rasterio.open(src_path) as src:
        if src.count < 4:
            log("No alpha channel detected, copying raster")
            rio_copy(src, dst_path, driver="GTiff")
            return

        log("Alpha channel detected, converting to RGB")
        profile = src.profile.copy()
        profile.update(count=3)

        with rasterio.open(dst_path, "w", **profile) as dst:
            for i in range(1, 4):
                log(f"Writing RGB band {i}")
                dst.write(src.read(i), i)
    log("RGBA → RGB conversion complete")

def preserve_dem(src_path, dst_path):
    log("Preserving DEM values for analytics")
    with rasterio.open(src_path) as src:
        profile = src.profile.copy()
        # Keep original dtype and count
        profile.update(
            BIGTIFF="YES",
            tiled=True,
            blockxsize=256,
            blockysize=256,
            compress="DEFLATE"
        )

        with rasterio.open(dst_path, "w", **profile) as dst:
            for i in range(1, src.count + 1):
                log(f"Writing DEM band {i} (preserved values)")
                dst.write(src.read(i), i)

    log("DEM preservation complete")

def create_cog(src_path, dst_path):
    log("Starting COG conversion")
    profile = cog_profiles.get("deflate")
    profile.update({
        "blocksize": 256,
        "overview_resampling": "nearest"
    })

    with rasterio.open(src_path) as src:
        cog_translate(
            src,
            dst_path,
            profile,
            in_memory=False,
            quiet=False
        )
    log("COG conversion complete")

def process_orthomosaic(input_path, output_path):
    log("Processing orthomosaic")
    temp_reprojected = input_path.replace(".tif", "_reprojected.tif")
    temp_rgb = input_path.replace(".tif", "_rgb.tif")

    reproject_to_3857(input_path, temp_reprojected)
    convert_rgba_to_rgb(temp_reprojected, temp_rgb)
    create_cog(temp_rgb, output_path)

    log("Cleaning temporary files")
    os.remove(temp_reprojected)
    os.remove(temp_rgb)
    log("Orthomosaic processing finished")

def process_dem(input_path, output_path):
    log("Processing DEM")
    temp_reprojected = input_path.replace(".tif", "_reprojected.tif")
    temp_preserved = input_path.replace(".tif", "_preserved.tif")

    reproject_to_3857(input_path, temp_reprojected)
    preserve_dem(temp_reprojected, temp_preserved)
    create_cog(temp_preserved, output_path)

    log("Cleaning temporary files")
    os.remove(temp_reprojected)
    os.remove(temp_preserved)
    log("DEM processing finished")

if __name__ == "__main__":
    start_time = time.time()

    input_path = sys.argv[1]
    output_path = sys.argv[2]
    layer_type = sys.argv[3]

    log(f"Input file: {input_path}")
    log(f"Output file: {output_path}")
    log(f"Layer type: {layer_type}")

    if not os.path.exists(input_path):
        raise FileNotFoundError("Input file not found")

    if layer_type == "orthomosaic":
        process_orthomosaic(input_path, output_path)
    elif layer_type == "dem":
        process_dem(input_path, output_path)
    else:
        raise ValueError("Invalid layer type")

    elapsed = time.time() - start_time
    log(f"Total processing time: {round(elapsed, 2)} seconds")