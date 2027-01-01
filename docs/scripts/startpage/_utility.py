"""Paths, downloads and render settings shared by the carousel scripts."""

from pathlib import Path

import requests

from porescene.scene import Scene

PATH_TMP_DATA_CAROUSEL = Path("tmp/carousel_data/")
PATH_DOCS_CAROUSEL_STARTPAGE = Path("docs/source/_static/image/carousel/startpage")

IMAGE_SIZE = 4096
RENDER_SAMPLES = 1024


def download_file(url: str, pth_file_save: Path) -> Path:
    """Download a file, unless it already exists locally."""

    # skip download if file already exists locally
    if pth_file_save.exists():
        return pth_file_save

    # prepare local save directory and temporary download file
    pth_file_save.parent.mkdir(parents=True, exist_ok=True)
    pth_file_tmp = pth_file_save.with_suffix(".part")

    # download file in chunks
    with requests.get(url, stream=True, timeout=60) as r:
        r.raise_for_status()
        with open(pth_file_tmp, "wb") as f:
            for chunk in r.iter_content(chunk_size=1 << 20):
                f.write(chunk)

    # rename temporary file
    pth_file_tmp.replace(pth_file_save)

    return pth_file_save


def download_zenodo(id_repo: int, name_file: str, pth_dir_save: Path) -> Path:
    """Download a file from a Zenodo record."""
    url = f"https://zenodo.org/records/{id_repo}/files/{name_file}?download=1"

    return download_file(url, pth_dir_save / f"{id_repo}_{name_file}")


def configure_scene(sc: Scene, preview: bool = False):
    """Apply the image and render settings of the slides."""
    sc.config_image.width = 1024 if preview else IMAGE_SIZE
    sc.config_image.height = 1024 if preview else IMAGE_SIZE
    sc.config_render.samples = 100 if preview else RENDER_SAMPLES
    sc.config_render.samples_min = 32
    sc.config_render.noise_threshold = 0.01
    sc.config_render.enable_denoising = True
    sc.config_render.seed = 0
    sc.config_axes.font_size_labels = 0.8
    sc.config_axes.font_size_ticks = 0.6
    sc.config_axes.line_width = 0.05
    sc.config_axes.spacing = 0.1
    sc.config_axes.tick_length = 0.3
