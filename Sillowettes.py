

import os
import io
import argparse
from rembg import remove
from PIL import Image, ImageFilter, ImageOps
import vtracer
from pillow_heif import register_heif_opener

register_heif_opener()

def process_for_laser(input_path, output_svg, skip_background_removal=False):
    try:
        # Check if it's a valid image
        img = Image.open(input_path)
        img.close()
    except Exception as e:
        raise Exception(f"Not a valid image file: {e}")

    if skip_background_removal:
        # Assume the input already has the subject isolated with a transparent background
        img = Image.open(input_path).convert("RGBA")
    else:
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

def main():
    parser = argparse.ArgumentParser(description="Convert images to laser-ready SVG silhouettes.")
    parser.add_argument("--input", "-i", default=None,
                        help="Input folder containing images (will be searched recursively). If not provided, a folder picker will open.")
    parser.add_argument("--output", "-o", default=None,
                        help="Output folder for generated SVGs. Defaults to <input>/output if not specified.")
    parser.add_argument("--browse", dest="browse", action="store_true",
                        help="Open a folder picker to choose the input folder even if --input is provided.")
    parser.add_argument("--skip-bg", dest="skip_background_removal", action="store_true",
                        help="Skip AI background removal and assume input images already have transparent background.")
    args = parser.parse_args()

    input_folder = args.input
    output_folder = args.output

    # If the user didn't specify an input folder (or asked to browse), prompt with a folder dialog.
    if args.browse or not input_folder:
        try:
            import tkinter as tk
            from tkinter import filedialog

            root = tk.Tk()
            root.withdraw()
            root.attributes('-topmost', True)

            picked = filedialog.askdirectory(title="Select the folder containing the images to process")
            root.destroy()

            if picked:
                input_folder = picked
        except Exception:
            pass

    if not input_folder:
        raise SystemExit("No input folder specified. Use --input or run with --browse to select a folder.")

    if not output_folder:
        output_folder = os.path.join(input_folder, "output")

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
                    process_for_laser(input_path, output_svg, skip_background_removal=args.skip_background_removal)
                    print(f"Done: {output_svg}")
                except Exception as e:
                    print(f"Error processing {input_path}: {e}")


if __name__ == "__main__":
    main()