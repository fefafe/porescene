"""Render the example figures for the docs and optimize them for the web.

Run from anywhere:

    python docs/script/examples.py                  # render every example
    python docs/script/examples.py solid colorbar   # render only these
    python docs/script/examples.py --list           # show the available examples

Each example writes its renders to ``tmp/example/<name>/``. This script collects the
figures the docs page uses, moves them into ``docs/source/_static/image/`` and
downscales them to twice the width they are displayed at, so the pages carry small
files without looking soft on high-density screens.
"""

import argparse
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

from PIL import Image

# =============================================================================
# Paths

# repository root, so the script runs from any working directory
pth_root = Path(__file__).resolve().parents[2]

# the tutorial examples and the directory each renders into, named after it
pth_examples = pth_root / "examples"
pth_tmp = pth_root / "tmp" / "example"

# docs image directories -- single figures and the state carousel
pth_figure = pth_root / "docs/source/_static/image/example"
pth_carousel = pth_root / "docs/source/_static/image/carousel/example"

# =============================================================================
# Import Parameters

# the docs display a figure at most 800 px and the carousel 900 px wide
# (porescene.css and carousel.css); rendering at twice that width keeps the images
# crisp on high-density displays while staying small enough for the web
width_figure = 2 * 800
width_carousel = 2 * 900


# =============================================================================
# Example specifications


def _drop(sep: str) -> Callable[[str], str]:
    """File name with ``sep`` and everything after it removed."""
    return lambda name: name.split(sep)[0] + ".png"


# prefix of the colorbar renders (worker.SEPARATOR_PROPERTY joins "cb" and the quantity
# name); a colorbar is an intermediate that compose_colorbar joins onto the render, so
# it stays behind instead of being collected as a figure of its own
COLORBAR_PREFIX = "cb-"

# how each example's renders are collected for the docs: which files to take, how to
# name them there, and whether they go to the single figures or the state carousel.
# A render that a colorbar is composed onto carries a "+id-<hash>" stamp from
# compose_colorbar, which is dropped so the docs reference the plain render name; the
# colorbar intermediate carries the same stamp and is skipped by its prefix
EXAMPLES = [
    {"name": "annotation", "pattern": "*.png"},
    {"name": "colorbar", "pattern": "*.png"},
    {
        "name": "network_coordination_number",
        "pattern": "*+id-*.png",
        "rename": _drop("+id-"),
        "exclude": COLORBAR_PREFIX,
    },
    {
        "name": "network_morphology",
        "pattern": "*+id-*.png",
        "rename": _drop("+id-"),
        "exclude": COLORBAR_PREFIX,
    },
    {
        "name": "network_openpnm",
        "pattern": "figure.png",
        "rename": lambda _: "figure-openpnm.png",
    },
    {"name": "network_random", "pattern": "*.png"},
    {
        "name": "network_state",
        "pattern": "*+id-*.png",
        "rename": _drop("+id-"),
        "exclude": COLORBAR_PREFIX,
        "carousel": True,
    },
    {"name": "network_topology", "pattern": "*.png"},
    {"name": "segmentation", "pattern": "*.png"},
    {"name": "solid", "pattern": "*.png"},
    {
        "name": "voronoi_cells",
        "pattern": "*+id-*.png",
        "rename": _drop("+id-"),
        "exclude": COLORBAR_PREFIX,
    },
]


# =============================================================================
# Render, relocate and optimize


def save_web(source: Path, target: Path, width: int) -> None:
    """Write ``source`` to ``target`` as an optimized PNG, at most ``width`` px wide."""
    with Image.open(source) as img:
        if img.width > width:
            height = round(img.height * width / img.width)
            img = img.resize((width, height), Image.Resampling.LANCZOS)
        img.save(target, optimize=True)


def render(spec: dict) -> list[Path]:
    """Render one example and move its figures, optimized, into the docs static path."""
    name = spec["name"]
    carousel = spec.get("carousel", False)
    pth_out = pth_tmp / name
    pth_target = pth_carousel if carousel else pth_figure
    width = width_carousel if carousel else width_figure
    rename = spec.get("rename", lambda n: n)
    exclude = spec.get("exclude", "")

    pth_target.mkdir(parents=True, exist_ok=True)

    # start from an empty output directory, so everything in it afterwards is from
    # this run
    shutil.rmtree(pth_out, ignore_errors=True)

    # Run the example in a SEPARATE process. Blender's bpy.data is a global
    # singleton, so running several examples in one process makes their datablock
    # names collide ("Spheres", "Spheres.001", ...); apply_colors then looks up
    # "Spheres" and colors the *previous* example's mesh, leaving this example's
    # spheres uncolored (white) or raising a length-mismatch RuntimeError. A fresh
    # process per example gives each a clean Blender state, as the old per-example
    # wrapper scripts did.
    subprocess.run(
        [sys.executable, str(pth_examples / f"{name}.py")],
        check=True,
        cwd=pth_root,
    )

    written = []
    for source in sorted(pth_out.glob(spec["pattern"])):
        if exclude and source.name.startswith(exclude):
            continue
        target = pth_target / rename(source.name)
        save_web(source, target, width)
        written.append(target)
    return written


# =============================================================================
# Command line


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "names",
        nargs="*",
        metavar="example",
        help="examples to render (default: all)",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="list the available examples and exit",
    )
    args = parser.parse_args()

    available = {spec["name"]: spec for spec in EXAMPLES}

    if args.list:
        print("\n".join(available))
        return

    selected = args.names or list(available)
    unknown = [name for name in selected if name not in available]
    if unknown:
        parser.error(
            f"unknown example(s): {', '.join(unknown)}\n"
            f"choose from: {', '.join(available)}"
        )

    failures = []
    for name in selected:
        try:
            written = render(available[name])
        except subprocess.CalledProcessError as e:
            # one bad example should not block the rest of the batch
            print(
                f"error: {name}: example exited with status {e.returncode}; skipping",
                file=sys.stderr,
            )
            failures.append(name)
            continue
        if not written:
            # a silent zero usually means the pattern no longer matches the files the
            # example writes, e.g. after a change to how renders are named
            print(
                f"warning: {name}: no figure matched pattern "
                f"{available[name]['pattern']!r} in {pth_tmp / name}",
                file=sys.stderr,
            )
        size = sum(p.stat().st_size for p in written) / 1e6
        print(f"{name}: {len(written)} figure(s), {size:.2f} MB")
        for p in written:
            print(f"  {p.relative_to(pth_root)} ({p.stat().st_size / 1e6:.2f} MB)")

    if failures:
        print(f"failed example(s): {', '.join(failures)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
