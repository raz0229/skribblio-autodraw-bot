from PIL import Image
import numpy as np


def closest_color(pixel, custom_colors):
    colors = np.array(custom_colors)
    if colors.size == 0:
        raise ValueError("palette is empty")
    distances = np.sqrt(np.sum((colors - pixel) ** 2, axis=1))
    return colors[np.argmin(distances)]


def scale_image(input_image_path, size):
    with Image.open(input_image_path) as image:
        scaled_image = image.resize(size, Image.LANCZOS)
        print(f"Image scaled to {size}")
        return scaled_image


def first_image_link(search_response):
    items = search_response.get("items")
    if not items:
        raise LookupError("search returned no images")
    return items[0]["link"]


def black_pixel_for(channel_count):
    # Four channels is opaque black. Any other width is zeros of that same width.
    if channel_count == 4:
        return [0, 0, 0, 255]
    return [0] * channel_count


def require_palette_box(color_palette):
    # locateOnScreen returns None when the palette picture is missing.
    if color_palette is None:
        raise RuntimeError("color palette not found on screen")
    return color_palette
