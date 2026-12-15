# Example data

This directory holds the datasets the scripts in [`example/`](../example/) and the
visual tests in [`test/visual/`](../test/visual/) read as input.

## Provenance and license

| File | Content | Origin |
| --- | --- | --- |
| `img_bin.raw` | Binarized 100³ voxel image (1 µm voxels) of the solid phase of a freeze-dried maltodextrin solution (datatype `uint8`) | X-ray micro-computed tomography (µ-CT), 1 µm voxel size |
| `img_seg.raw` | The same image segmented into labeled void clusters (datatype `uint32`) | watershed segmentation of `img_bin.raw` |
| `pnm.mat` | Pore network extracted from the tomography image (geometry, radii, connectivity, coordination numbers) | pore network extraction + pore network simulation, MATLAB v7.3 format |
| `pnm-states.mat` | Time-resolved state variables of the same network (saturation, temperature, ...) | pore network simulation, MATLAB v7.3 format |
| `map_vars.json` | Maps the `PoreNetwork` attributes to the variable names inside the `.mat` files | lab-specific |
| `porescene.json` | Scene configuration (axes, image size) used by the examples and docs | PoreScene |
| `solid.ply`, `segmentation-void.obj` | Pre-built meshes of the solid phase and the segmented void space | derived from `img_bin.raw` / `img_seg.raw` via `utility.volume2mesh` |

The tomography sample and its imaging were described in
*Faber et al., "Pore-scale study of coupled heat and mass transfer during primary
freeze-drying using an irregular pore network model", Drying Technology 43(1-2),
162–182 (2025), DOI: 10.1080/07373937.2024.2407062*.

The data files are provided under a Creative Commons Attribution 4.0 International
license (CC-BY 4.0). Note that the GPL-3.0 license of this repository covers the
*code* only, not the tomography data; please cite the paper above when using the
data.

The `.mat` files are MATLAB v7.3 (HDF5) files and can be read with
[`h5py`](https://www.h5py.org/) in any language.
