

import os
import io
from rembg import remove
from PIL import Image, ImageFilter, ImageOps
import vtracer
from pillow_heif import register_heif_opener

register_heif_opener()

def process_for_laser(input_path, output_svg):
    try:
        # Check if it's a valid image
        img = Image.open(input_path)
        img.close()
    except Exception as e:
        raise Exception(f"Not a valid image file: {e}")
    
    # 1. AI Background Removal
    with open(input_path, 'rb') as f:
        img_data = f.read()
    subject_only = remove(img_data)
    
    # Load into Pillow
    img = Image.open(io.BytesIO(subject_only)).convert("RGBA")
    
    # 2. Structural Simplification (The "Shrink-Wrap" Logic)
    # Convert to Alpha mask
    alpha = img.split()[-1]
    
    # Dilate (Thicken) thin areas like hair/laces
    # We blur then threshold to "fatten" the connections
    thickened = alpha.filter(ImageFilter.MaxFilter(15)) # 15 is the "thickness"
    smoothed = thickened.filter(ImageFilter.GaussianBlur(radius=5))
    
    # Final high-contrast silhouette
    final_mask = smoothed.point(lambda x: 255 if x > 128 else 0)
    
    # Save temp PNG for vectorizing
    temp_png = "temp_silhouette.png"
    final_mask.save(temp_png)

    # 3. Vectorization (SVG Generation)
    vtracer.convert_image_to_svg_py(temp_png, output_svg,
                                    mode='spline',
                                    filter_speckle=100) # Removes tiny stray dots

    # Clean up temp file
    if os.path.exists(temp_png):
        os.remove(temp_png)

# Process all images in the folder and subfolders
input_folder = r"C:\Users\gomer\Documents\LightBurn\2026 try2"
output_folder = r"C:\Users\gomer\Documents\LightBurn\2026 try2\output"

if not os.path.exists(output_folder):
    os.makedirs(output_folder)

for root, dirs, files in os.walk(input_folder):
    for file in files:
        if file.lower().endswith(('.png', '.jpg', '.jpeg', '.heic', '.bmp', '.tiff', '.tif', '.webp')):
            input_path = os.path.join(root, file)
            # Create output path, keeping subfolder structure
            rel_path = os.path.relpath(root, input_folder)
            out_dir = os.path.join(output_folder, rel_path)
            if not os.path.exists(out_dir):
                os.makedirs(out_dir)
            output_svg = os.path.join(out_dir, os.path.splitext(file)[0] + '.svg')
            print(f"Processing {input_path} to {output_svg}")
            try:
                process_for_laser(input_path, output_svg)
                print(f"Done: {output_svg}")
            except Exception as e:
                print(f"Error processing {input_path}: {e}")