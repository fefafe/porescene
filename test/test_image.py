import numpy as np
import PIL.Image

from porescene.image import img_pad, img_trim


def _make_img(pth, width=100, height=80):
    """Writes an RGBA image whose content is a 20x10 box at (10, 10)."""
    arr = np.zeros((height, width, 4), dtype=np.uint8)
    arr[10:20, 10:30] = (255, 0, 0, 255)
    PIL.Image.fromarray(arr, "RGBA").save(pth, "PNG")
    return pth


def test_img_trim_crops_to_the_content(tmp_path):
    pth = _make_img(tmp_path / "img.png")
    out = img_trim(pth)
    assert out == pth
    assert PIL.Image.open(pth).size == (20, 10)


def test_img_pad_in_pixels_returns_the_padded_file(tmp_path):
    pth = _make_img(tmp_path / "img.png")
    out = img_pad(pth, 10)
    # the padded image gets its own file, the original is left alone
    assert out != pth
    assert out.name == "img_padded.png"
    assert out.exists()
    assert PIL.Image.open(pth).size == (100, 80)
    # 10 px on every side of the trimmed 20x10 content
    assert PIL.Image.open(out).size == (40, 30)


def test_img_pad_fraction_is_relative_to_the_image(tmp_path):
    pth = _make_img(tmp_path / "img.png", width=100, height=80)
    out = img_pad(pth, 0.5, trim=False)
    # 0.5 * height = 40 top and bottom, 0.5 * width = 50 left and right
    assert PIL.Image.open(out).size == (200, 160)


def test_img_pad_mixed_fraction_and_pixels(tmp_path):
    pth = _make_img(tmp_path / "img.png")
    out = img_pad(pth, (0.1, 5, 0, 2))
    # trimmed content is 20x10: top 0.1*10=1, right 5 px, bottom 0, left 2 px
    assert PIL.Image.open(out).size == (20 + 5 + 2, 10 + 1 + 0)


def test_img_pad_zero_keeps_the_size(tmp_path):
    pth = _make_img(tmp_path / "img.png")
    out = img_pad(pth, 0)
    assert PIL.Image.open(out).size == (20, 10)


def test_img_pad_content_stays_at_the_offset(tmp_path):
    pth = _make_img(tmp_path / "img.png")
    out = img_pad(pth, 10)
    arr = np.asarray(PIL.Image.open(out))
    # the red content box starts at (10, 10) in the padded image
    assert tuple(arr[10, 10]) == (255, 0, 0, 255)
    assert tuple(arr[9, 9]) == (0, 0, 0, 0)
