# PoreScene

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.21494378.svg)](https://doi.org/10.5281/zenodo.21494378)
[![PyPI](https://img.shields.io/pypi/v/porescene)](https://pypi.org/project/porescene/)
[![Python](https://img.shields.io/pypi/pyversions/porescene)](https://pypi.org/project/porescene/)
[![License](https://img.shields.io/pypi/l/porescene)](https://github.com/fefafe/porescene/blob/main/LICENSE)
[![Docs](https://readthedocs.org/projects/porescene/badge/?version=latest)](https://porescene.readthedocs.io/en/latest/?badge=latest)
[![Tests](https://img.shields.io/github/actions/workflow/status/fefafe/porescene/test.yml?label=tests)](https://github.com/fefafe/porescene/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/actions/workflow/status/fefafe/porescene/release.yml?label=release)](https://github.com/fefafe/porescene/actions/workflows/release.yml)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/fefafe/porescene/main/docs/source/_static/porescene-logo-dark.svg">
    <img alt="PoreScene" src="https://raw.githubusercontent.com/fefafe/porescene/main/docs/source/_static/porescene-logo.svg" width="420">
  </picture>
</p>

PoreScene is a [Blender](https://docs.blender.org/api/current/)-based scientific
visualization toolkit for porous media. It renders tomographic images, generated and
reconstructed pore networks, as well as volume tessellations as photorealistic 3D scenes
– with pores, throats, Voronoi cells, and watershed clusters colored by quantities such
as radius or coordination number using perceptually uniform colormaps, matching
colorbars, and calibrated, on-scale axes.

The advantage: instead of clicking through a 3D editor, you describe the entire scene in a
few lines of Python and render it reproducibly on Blender's GPU-accelerated *Cycles*
engine – so the same script always yields the same publication-quality figure, ready for
papers, presentations, and animations.

## Installation

```console
pip install porescene
```

PoreScene requires Python 3.13 (Blender's bundled version) and works on Linux,
Windows, and macOS. More detailed instructions, including hardware requirements and
GPU backends, are in the [documentation](https://porescene.readthedocs.io).

## Quickstart

Render a pore network colored by radius, with a matching colorbar and on-scale axes:

```python
import json
from pathlib import Path

from porescene import image, worker
from porescene.color.palette import Colormap, Palette
from porescene.config import QuantityConfiguration
from porescene.model import PoreNetwork
from porescene.scene import Scene
from porescene.utility import CompassDirection, Orientation

pth_data = Path("data")  # the datasets shipped in this repository
pth_out = Path("tmp/quickstart")
pth_out.mkdir(parents=True, exist_ok=True)

# load the pore network from a MATLAB v7.3 file, using the variable map
with open(pth_data / "map_vars.json") as f:
    map_vars = json.load(f)
pn = PoreNetwork.from_mat(pth_data / "pnm.mat", map_vars["data_network"])

# describe the scene: geometry, axes, and a "radius" quantity with its colormap
sc = Scene(pn.extent)
worker.build_structure(sc, pn)
sc.create_axes()
sc.config_scene.add_quantity(
    QuantityConfiguration(
        "radius",
        Palette.load(Colormap.EMBER).reversed(),
        heading="Diameter [µm]",
        orientation=Orientation.VERTICAL,
        align=CompassDirection.WEST,
        factor=2e6,  # radius in m -> diameter in µm
    )
)

# render the network and the colorbar on one shared scale, and compose both
pth_vis = worker.make_radius(pth_out, pn, sc)
pth_cb = worker.make_colorbar(pth_out, pn, sc, "radius")
pth_img = image.compose_colorbar(pth_vis, pth_cb)
print(f"Figure written to {pth_img}")
```

Complete, runnable scripts for every feature are in [`examples/`](examples/).

## Development

To run the tests, clone the repository and install the development environment:

```console
uv sync --locked
uv run pytest
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for how to report issues, ask for support,
and open a pull request. The test suite also runs on every push and pull request on
Linux, Windows, and macOS (see the *tests* badge above).

## Citation

If you use PoreScene to generate figures for a publication, please cite it. Citation
metadata is provided in [`CITATION.cff`](CITATION.cff), and the software is archived on
Zenodo under a version-independent concept
[DOI](https://doi.org/10.5281/zenodo.21494378) that always resolves to the latest release.
You can use the BibTeX entry below:

```bibtex
@software{porescene,
  author = {Faber, Felix and Vorhauer-Huget, Nicole},
  title  = {{PoreScene}},
  year   = {2026},
  doi    = {10.5281/zenodo.21494378},
  url    = {https://github.com/fefafe/porescene},
}
```

## Funding

This work was funded by the Deutsche Forschungsgemeinschaft (DFG, German Research Foundation) – Project-ID 422037413 – TRR 287.
