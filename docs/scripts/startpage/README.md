# Startpage carousel render scripts

Each script renders one slide of the startpage carousel: data is downloaded from an open data repository (Zenodo, figshare, ...), it is processed (binarization, segmentation) where necessary, and finally rendered with PoreScene. Only `_utility.py` is shared between the render scripts, it holds the paths, download helpers and the render settings.

The scripts are not part of the Sphinx build. All material colors are chosen for visualization purpose only. Unpublished in-house data is not listed here.

## Render

Run a script from the repository root:

```bash
uv run python docs/scripts/startpage/soil.py
```

The original data is downloaded on the first run to its own folder in
`tmp/carousel_data/`, where also meshes and intermediate images are saved. The final
slide image is moved to `docs/source/_static/image/carousel/startpage/`.

Two switches at the top of the scripts help while working on a slide:

- `PREVIEW = True` renders at 1024 px and 100 samples instead of 4096 px and 1024 samples.
- `DO_PLOTS = True` shows slices of the segmentation.

## Data sources

| Dataset | License | Source | File |
| --- | --- | --- | --- |
| Sandstone | ODC-By-1.0 | Neumann et al., [Digital Porous Media Portal](https://doi.org/10.17612/f4h1-w124) | Barea |
| Wood | CC-BY-4.0 | Koddenberg, [Zenodo](https://doi.org/10.5281/zenodo.16525101) | `Pinus sylvestris-binary data.zip`, `Populus-binary data.zip` |
| Foam | CC-BY-4.0 | Kuhlmann et al., [Zenodo](https://doi.org/10.5281/zenodo.6521710) | `STLs/10ppi_OCF/meshUP.stl` |
| Titanium felt | CC-BY-4.0 | Altaf et al., [Zenodo](https://doi.org/10.5281/zenodo.17780831) | `img@binarized_res@205x500x500_vxl@3.9x3.9x3.9_uint8.raw` |
| Battery | CC-BY-4.0 | Tang et al., [Zenodo](https://zenodo.org/records/12633623) | `case3_target.tif` |
| Soil | CC-BY-4.0 | Hapca et al., [Figshare](https://doi.org/10.6084/m9.figshare.1494710.v1) | `1494710.zip` |
| Pebble bed | CC-BY-4.0 | Richter, [Zenodo](https://zenodo.org/records/13987973) | `generic-start-pebs.csv` |
| Rings | CC-BY-4.0 | Kutscherauer et al., [Zenodo](https://zenodo.org/records/8196558) | `FixedBed.stl` |
