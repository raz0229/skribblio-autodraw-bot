from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from image_prep import (
    black_pixel_for,
    closest_color,
    first_image_link,
    require_palette_box,
    scale_image,
)


def test_exact_palette_hit():
    palette = [[0, 0, 0], [255, 0, 0]]
    found = closest_color(np.array([255, 0, 0], dtype=np.uint8), palette)
    assert [int(v) for v in found] == [255, 0, 0]


def test_nearer_of_two_colors():
    palette = [[0, 0, 0], [255, 0, 0]]
    found = closest_color(np.array([40, 0, 0], dtype=np.uint8), palette)
    assert [int(v) for v in found] == [0, 0, 0]


def test_empty_palette_raises():
    with pytest.raises(ValueError, match="palette is empty"):
        closest_color([0, 0, 0], [])
    with pytest.raises(ValueError, match="palette is empty"):
        closest_color([0, 0, 0], np.zeros((0, 3)))


def test_one_pixel_image_scales_to_requested_size(tmp_path):
    path = tmp_path / "one.png"
    Image.new("RGB", (1, 1), (4, 5, 6)).save(path)
    scaled = scale_image(path, (12, 7))
    assert scaled.size == (12, 7)


def test_empty_search_raises_and_does_not_read_a_link():
    with pytest.raises(LookupError, match="no images"):
        first_image_link({})
    with pytest.raises(LookupError, match="no images"):
        first_image_link({"items": []})


def test_search_link_is_the_first_item_when_present():
    link = first_image_link({"items": [{"link": "picture.png"}]})
    assert link == "picture.png"


def test_missing_palette_box_raises():
    with pytest.raises(RuntimeError, match="not found on screen"):
        require_palette_box(None)


def test_found_palette_box_is_unchanged():
    box = object()
    assert require_palette_box(box) is box


def test_two_channel_black_row_matches_unique_colors():
    image = Image.new("LA", (2, 1))
    image.putpixel((0, 0), (0, 0))
    image.putpixel((1, 0), (20, 255))
    image_array = np.array(image)
    assert image_array.shape[2] == 2
    unique_colors = np.unique(
        image_array.reshape(-1, image_array.shape[2]), axis=0
    )
    with pytest.raises(ValueError):
        (unique_colors == [0, 0, 0]).all(axis=1)
    black = black_pixel_for(unique_colors.shape[1])
    assert len(black) == unique_colors.shape[1]
    found = np.where((unique_colors == black).all(axis=1))[0]
    assert found.tolist() == [0]


def test_rgb_and_rgba_black_rows_stay_the_same():
    assert black_pixel_for(3) == [0, 0, 0]
    assert black_pixel_for(4) == [0, 0, 0, 255]
    rgb = np.array(Image.new("RGB", (1, 1), (0, 0, 0)))
    rgba = np.array(Image.new("RGBA", (1, 1), (0, 0, 0, 255)))
    for image_array, black in ((rgb, [0, 0, 0]), (rgba, [0, 0, 0, 255])):
        unique_colors = np.unique(
            image_array.reshape(-1, image_array.shape[2]), axis=0
        )
        found = np.where((unique_colors == black).all(axis=1))[0]
        assert found.size == 1


def test_prep_module_does_not_import_screen_or_network():
    source = Path(__file__).with_name("image_prep.py").read_text()
    for word in ("pyautogui", "requests", "apiclient", "pynput"):
        assert word not in source


def test_main_keeps_color_choice_and_click_line():
    source = Path(__file__).with_name("main.py").read_text()
    assert "def closest_color" not in source
    assert "closest_color(pixel, custom_colors)" in source
    assert "black_pixel_for(sorted_colors.shape[1])" in source
    assert "first_image_link(res)" in source
    assert "require_palette_box(" in source
    click = (
        "pyautogui.click(x=color_palette.left+bias+(palette[\"cellW\"]*cell['j']), "
        "y=color_palette.top+bias+(palette[\"cellH\"]*cell['i']))"
    )
    assert click in source
    assert "pyautogui.click(x=start_x+x, y=start_y+y)" in source
    assert 'q=f"{search_term} white background"' in source
    assert "pyautogui.PAUSE = 0.00001" in source
