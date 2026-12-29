
import os
import numpy as np
from PIL import Image
from math import ceil, sqrt


def get_required_images(folder_path):
    valid_images = []

    for filename in os.listdir(folder_path):
        if filename.lower().endswith(('.tiff', '.tif', '.bmp', '.png')):
            file_path = os.path.join(folder_path, filename)
            valid_images.append(file_path)

    return valid_images


def find_best_grid_dimensions(num_images):
    grid_side = ceil(sqrt(num_images))
    return (grid_side, grid_side)


def load_and_normalize_images(image_paths, resize_factor=1.0):
    images = []
    global_min = float('inf')
    global_max = float('-inf')

    # First pass: Determine global min and max
    for file_path in image_paths:
        try:
            img = Image.open(file_path)

            if img.mode != 'I;16':
                img = img.convert('I;16' if file_path.lower().endswith(('.tiff', '.tif', '.png')) else 'L')

            img_array = np.array(img)
            global_min = min(global_min, img_array.min())
            global_max = max(global_max, img_array.max())
        except Exception as e:
            print(f"Error processing file {file_path}: {e}")

    # Second pass: Load, normalize, and resize images
    for file_path in image_paths:
        try:
            img = Image.open(file_path)
            img = img.convert('I;16' if file_path.lower().endswith(('.tiff', '.tif', '.png')) else 'L')
            img_array = np.array(img)

            img_normalized = (img_array - global_min) / (global_max - global_min)
            img_8bit = (img_normalized * 255).astype(np.uint8)

            img = Image.fromarray(img_8bit)
            if resize_factor != 1.0:
                new_size = (int(img.width * resize_factor), int(img.height * resize_factor))
                img = img.resize(new_size, Image.BICUBIC)
            images.append(np.array(img))
        except Exception as e:
            print(f"Error processing file {file_path}: {e}")

    return np.stack(images, axis=0) if images else np.array([])


def save_slices_as_grid_image(normalized_data, output_folder, resize_factor):
    if normalized_data.size == 0:
        print("No valid images to create a grid.")
        return

    num_images = normalized_data.shape[0]
    grid_size = find_best_grid_dimensions(num_images)
    slice_height, slice_width = normalized_data.shape[1:3]

    grid_image = Image.new('L', (slice_width * grid_size[1], slice_height * grid_size[0]))

    for idx, img_data in enumerate(normalized_data):
        row, col = divmod(idx, grid_size[1])
        if row >= grid_size[0]:
            break
        img = Image.fromarray(img_data)
        grid_image.paste(img, (col * slice_width, row * slice_height))

    output_image_path = os.path.join(
        output_folder,
        f"output_grid_{grid_size[0]}x{grid_size[1]}_resize_{resize_factor:.2f}.png"
    )
    grid_image.save(output_image_path)
    print(f"Grid image saved to {output_image_path}")


def main(input_folder, output_folder, resize_factor=1.0):
    image_paths = get_required_images(input_folder)
    if not image_paths:
        print("No valid images found in the folder.")
        return

    normalized_data = load_and_normalize_images(image_paths, resize_factor)
    save_slices_as_grid_image(normalized_data, output_folder, resize_factor)


if __name__ == "__main__":
    input_folder = r"C:\ETAIN\CT_scans\pot_5\mid_beetle"
    output_folder = r"C:\ETAIN\CT_scans\pot_5"
    resize_factor = 0.75

    main(input_folder, output_folder, resize_factor)
