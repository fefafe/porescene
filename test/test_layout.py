import PIL.Image
import pytest

from porescene.color import Color
from porescene.color.palette import Colormap, Palette
from porescene.layout import (
    DiscreteGradientAnnotation,
    SegmentedGradientAnnotation,
    SmoothGradientAnnotation,
    SVGCanvas,
)
from porescene.utility import (
    CompassDirection,
    Orientation,
    colorbar_limits,
    colorbar_ticks,
    svg2png,
    tick_labels,
)


def _ticks():
    lo, hi = colorbar_limits(2.7, 37.4)
    return tick_labels(colorbar_ticks(lo, hi, num_ticks=5))


def _annotation(cls=SmoothGradientAnnotation):
    cb = cls(Palette.load(Colormap.BATLOW).all(), _ticks())
    cb.heading = "Diameter [µm]"
    return cb


@pytest.mark.parametrize(
    "cls",
    [SmoothGradientAnnotation, SegmentedGradientAnnotation, DiscreteGradientAnnotation],
)
def test_gradient_annotations_render_to_svg(cls, tmp_path):
    cb = _annotation(cls)
    canvas = SVGCanvas(padding=(0.1,) * 4)
    canvas.add(cb, CompassDirection.SOUTH)
    pth = canvas.save(tmp_path / "cb.svg")
    svg = pth.read_text(encoding="utf-8")
    assert svg.startswith("<?xml")
    assert "<svg" in svg
    assert "Diameter" in svg


def test_canvas_svg_rasterizes_to_a_png(tmp_path):
    cb = _annotation()
    canvas = SVGCanvas(padding=(0.1,) * 4)
    canvas.add(cb, CompassDirection.EAST)
    pth_svg = canvas.save(tmp_path / "cb.svg")
    pth_png = svg2png(pth_svg)
    img = PIL.Image.open(pth_png)
    assert img.size[0] > 0 and img.size[1] > 0
    assert img.mode == "RGBA"


def test_canvas_stamps_a_stable_id(tmp_path):
    cb = _annotation()
    canvas = SVGCanvas(padding=(0.1,) * 4)
    canvas.add(cb, CompassDirection.SOUTH)
    pth1 = canvas.save(tmp_path / "cb.svg", stamp_id=True)
    # the same figure gets the same stamped name, a different one a different name
    canvas2 = SVGCanvas(padding=(0.1,) * 4)
    canvas2.add(_annotation(), CompassDirection.SOUTH)
    pth2 = canvas2.save(tmp_path / "cb.svg", stamp_id=True)
    assert pth1.name == pth2.name
    cb3 = _annotation()
    cb3.heading = "Other"
    canvas3 = SVGCanvas(padding=(0.1,) * 4)
    canvas3.add(cb3, CompassDirection.SOUTH)
    pth3 = canvas3.save(tmp_path / "cb.svg", stamp_id=True)
    assert pth3.name != pth1.name


def test_comma_separator_shows_up_in_the_labels():
    cb = _annotation()
    cb.separator_decimal = "COMMA"
    svg = SVGCanvas(padding=(0.1,) * 4)
    svg.add(cb, CompassDirection.SOUTH)
    text = svg.get_svg()
    # tick labels contain decimal commas instead of dots
    assert "," in text


def test_orientation_and_reverse_affect_the_markup():
    cb = _annotation()
    cb.orientation = Orientation.HORIZONTAL
    cb.reverse = True
    canvas = SVGCanvas(padding=(0.1,) * 4)
    canvas.add(cb, CompassDirection.SOUTH)
    svg_h = canvas.get_svg()
    cb.orientation = Orientation.VERTICAL
    cb.reverse = False
    svg_v = SVGCanvas(padding=(0.1,) * 4)
    svg_v.add(cb, CompassDirection.EAST)
    assert svg_h != svg_v.get_svg()


def test_nan_color_is_rendered_as_a_swatch():
    cb = _annotation()
    cb.color_nan = Color("#FF0000")
    canvas = SVGCanvas(padding=(0.1,) * 4)
    canvas.add(cb, CompassDirection.SOUTH)
    assert "rgb(255, 0, 0)" in canvas.get_svg()
