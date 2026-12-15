# Transient diffusion through a pore network computed with OpenPNM, rendered with
# PoreScene as a series of states and composed into one figure with svgsubfig.
#
# Besides PoreScene, this example needs two packages that PoreScene does not depend on:
#
#     uv pip install openpnm svgsubfig
#
# Converting the figure to PDF and PNG additionally needs Inkscape on the PATH; without
# it, the SVG figure is written all the same.

import json
import shutil
from pathlib import Path

import numpy as np
import openpnm as op
import svgsubfig.utility as util_svg
from svgsubfig import SVGSubFigure

from porescene import image, worker
from porescene.color.palette import Colormap, Palette
from porescene.config import QuantityConfiguration
from porescene.layout import SmoothGradientAnnotation, SVGCanvas
from porescene.model import PoreNetwork, PoreNetworkQuantity, PoreNetworkState
from porescene.scene import Scene
from porescene.utility import (
    CompassDirection,
    InterpolationType,
    Orientation,
    colorbar_ticks,
    px2cm,
    tick_labels,
)

# =============================================================================
# Import Parameters

# repository root, so the example runs from any working directory
pth_root = Path(__file__).resolve().parents[1]

# output directory, named after this example
pth_out = pth_root / "tmp" / "example" / Path(__file__).stem
pth_out.mkdir(parents=True, exist_ok=True)

# [m] distance between two neighboring pores of the cubic lattice
spacing = 1e-5

# number of pores along each axis
shape = (10, 10, 10)

# [s] points in time the network is shown at
times = (0.0, 0.1, 0.25, 0.5, 1.0)

# [px] edge length of the rendered images, kept small to keep the example quick; use the
# default of 4096 and a higher sample count for a figure to be published
size_image = 1000
samples = 128

# [cm] margin kept around the colorbar, so the strokes on its outline are not clipped
margin = 0.1


# =============================================================================
# Pore network

# OpenPNM builds the lattice of pores and the throats between them
net = op.network.Cubic(shape=shape, spacing=spacing)

# a random pore size makes the network irregular, throats are half as wide as the
# narrower one of the two pores they connect
rng = np.random.default_rng(seed=1)
conns = net["throat.conns"]
d_pore = rng.uniform(0.4, 0.8, net.Np) * spacing
net["pore.diameter"] = d_pore
net["throat.diameter"] = 0.5 * np.minimum(d_pore[conns[:, 0]], d_pore[conns[:, 1]])

# geometric properties the transport model builds on
net.add_model(propname="pore.volume", model=op.models.geometry.pore_volume.sphere)
net.add_model(
    propname="throat.length",
    model=op.models.geometry.throat_length.spheres_and_cylinders,
)
net.add_model(
    propname="throat.diffusive_size_factors",
    model=op.models.geometry.diffusive_size_factors.spheres_and_cylinders,
)


# =============================================================================
# Transient diffusion

# a dissolved species, here with the diffusivity of a small molecule in water
phase = op.phase.Phase(network=net)
phase["pore.diffusivity"] = 1e-9  # [m²/s]
phase.add_model(
    propname="throat.diffusive_conductance",
    model=op.models.physics.diffusive_conductance.generic_diffusive,
)

# the network starts out empty and is fed from the left face, where the concentration
# is held at one
alg = op.algorithms.TransientFickianDiffusion(network=net, phase=phase)
alg.set_value_BC(pores=net.pores("left"), values=1.0)
alg.run(x0=0.0, tspan=(0, max(times)), saveat=0.01)

# the solution of every saved time step, one column each, and callable at any time
solution = alg.soln["pore.concentration"]


# =============================================================================
# Hand the results over to PoreScene

# geometry and connectivity of the OpenPNM network; the domain size is given, since
# OpenPNM does not store one
pn = PoreNetwork.from_openpnm(net, extent=np.array(shape) * spacing)

# one state per point in time
for no, t in enumerate(times):
    c_pores = np.array(solution(t))

    # OpenPNM solves for the pores only, a throat takes the mean of the two pores it
    # connects
    c_throats = c_pores[pn.tnp].mean(axis=1)

    # a concentration front moves smoothly, so values between two states are blended
    concentration = PoreNetworkQuantity("concentration", InterpolationType.LINEAR)
    concentration.set_data(c_pores, c_throats)

    pn.add_state(PoreNetworkState([concentration], no=no, time_point=t))


# =============================================================================
# Scene configuration

# initialize scene
sc = Scene(pn.extent)
sc.config_image.width = size_image
sc.config_image.height = size_image
sc.config_render.samples = samples

# the images end up a few centimeters wide, too small for the labels of axes
sc.config_scene.enable_axes = False

# settings for concentration visualizations
sc.config_scene.add_quantity(
    QuantityConfiguration(
        "concentration",  # key that should match with the quantity of the states
        Palette.load(Colormap.MATTER).all(),  # colormap
        heading="Concentration [–]",  # colorbar label
        orientation=Orientation.HORIZONTAL,  # colorbar orientation
        align=CompassDirection.SOUTH,  # colorbar position around the rendering
        precision=2,  # precision of colorbar ticks
        # the concentration is relative to the one at the left face
        limit_lower=0,
        limit_upper=1,
    )
)

# add cylinders and spheres to the scene
worker.build_structure(sc, pn)


# =============================================================================
# Render each state

# the images are put side by side, so none of them is trimmed to its own content: they
# stay on a common canvas and line up
pth_states = [
    worker.make_state_quantity(
        pth_out, pn, sc, "concentration", no_state=state.no, trim=False
    )
    for state in pn
]

# remove the empty border all of them share, which leaves them equal in size
image.frames_trim(pth_states)


# =============================================================================
# Colorbar

conf = sc.config_scene["concentration"]

# ticks spread evenly between the limits the states were colored on
ticks = tick_labels(colorbar_ticks(conf.limit_lower, conf.limit_upper, num_ticks=5))

cb = SmoothGradientAnnotation(conf.colors, ticks)
cb.heading = conf.heading
cb.orientation = conf.orientation

canvas = SVGCanvas(padding=(margin,) * 4)
canvas.add(cb, conf.align)

# the canvas is shrunk onto the colorbar, so the file holds nothing else and the figure
# below has no empty space around it; the box is read only after the colorbar is added,
# since the edge it sits at decides which sides its ticks and heading take
box = cb.bbox()
canvas.size = (px2cm(box.width) + 2 * margin, px2cm(box.height) + 2 * margin)
pth_cb = canvas.save(pth_out / "cb-concentration.svg")


# =============================================================================
# Figure

# svgsubfig is configured by a JSON file; image paths are relative to its directory
config_figure = {
    "width": 170,  # [mm]
    "gap-between": 4,  # [mm] between the images of the row
    "gap-label": 2,  # [mm] between the images and their labels
    "gap-margin": 3,  # [mm] between the images and the colorbar
    "font-size": 8,  # [pt]
    "font-family": "Arial, Helvetica, sans-serif",
    # the five states form one row, labeled (a), (b), ... with their time
    "images": [[pth.name for pth in pth_states]],
    "description": [[f"t = {t:g} s" for t in times]],
    # an image in the margin belongs to all subimages: the common colorbar, unlabeled
    # and at a width of its own, since the renders carry no physical size to scale it by
    "margin": {"bottom": {"image": pth_cb.name, "width": 45}},  # [mm]
}
pth_config = pth_out / "figure.json"
pth_config.write_text(json.dumps(config_figure, indent=4), encoding="utf-8")

pth_figure = pth_config.with_suffix(".svg")
SVGSubFigure.from_json(pth_config).save(pth_figure)

# PDF and PNG versions of the figure, if Inkscape is there to convert it
if shutil.which("inkscape"):
    util_svg.convert_svg(pth_figure)
