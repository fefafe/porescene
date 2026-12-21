"""
Sphinx extension: serve images as WebP with a PNG fallback.

The repository keeps a single image format (PNG). This extension converts the
PNG files to WebP *at build time* -- only inside the output directory, never in
the source tree -- and wraps every local PNG ``<img>`` in a ``<picture>``
element so that browsers with WebP support download the much smaller ``.webp``
file while older browsers fall back to the PNG::

    <picture class="ps-picture">
      <source srcset="../_images/foo.webp" type="image/webp">
      <img src="../_images/foo.png" alt="...">
    </picture>

Two things happen:

* On ``doctree-resolved`` every local PNG :class:`docutils.nodes.image` is
  wrapped in a :class:`webp_picture` node. Its HTML visitors emit the
  ``<picture>`` / ``<source>`` tags; the wrapped image node is still visited
  normally, so the PNG ``<img>`` fallback and Sphinx's image copying are
  unaffected. The ``<source>`` URI is resolved with the same logic as
  Sphinx's own ``visit_image``, so it always points next to the ``<img>``.
  PNG ``<img>`` tags inside raw HTML blocks (``.. raw:: html``, e.g. the tile
  grid on the examples page) bypass image nodes, so they are wrapped directly
  in the raw text.
* On ``build-finished`` every PNG *referenced* by an ``<img>`` in the output
  HTML is converted to a sibling ``.webp`` file with Pillow (skipping
  up-to-date files). Unreferenced copies (e.g. the wholesale ``_static``
  duplicates) are left alone, and a missing ``.webp`` simply makes the browser
  fall back to the PNG.

The ``.ps-picture`` wrapper is laid out with ``display: contents`` (see the
"WebP images" section of ``_static/porescene.css``) so it does not alter the
existing figure/carousel styling.

Configuration (``conf.py``):

``webp_images_enable`` (default ``True``)
    Set to ``False`` to disable conversion and wrapping entirely.
``webp_images_quality`` (default ``80``)
    Lossy WebP quality, 0--100. Ignored when ``webp_images_lossless`` is true.
``webp_images_lossless`` (default ``False``)
    Use lossless WebP instead of lossy.
``webp_images_method`` (default ``4``)
    Compression effort, 0--6. Higher is smaller but much slower; ``6`` buys
    only a few percent over ``4`` at several times the build cost.
"""

from __future__ import annotations

import posixpath
import re
import urllib.parse
from pathlib import Path

from docutils import nodes
from PIL import Image
from sphinx.application import Sphinx
from sphinx.util import logging

logger = logging.getLogger(__name__)

_PNG_SUFFIX = re.compile(r"\.png$", re.IGNORECASE)
_IMG_TAG = re.compile(r"<img\b[^>]*>", re.IGNORECASE)
_SRC_ATTR = re.compile(r'\bsrc="([^"]+)"', re.IGNORECASE)


class webp_picture(nodes.Element):
    """Wraps a single PNG image node to emit a ``<picture>`` element."""


def _resolve_uri(translator: nodes.NodeVisitor, image: nodes.image) -> str:
    """
    Return the final page-relative, URL-quoted URI of *image*.

    Mirrors :meth:`sphinx.writers.html5.HTML5Translator.visit_image` so the
    ``<source srcset>`` points at exactly the same location as the ``<img>``
    fallback, only with a ``.webp`` suffix.
    """
    builder = translator.builder
    olduri = image["uri"]
    if olduri in builder.images:
        return posixpath.join(builder.imgpath, urllib.parse.quote(builder.images[olduri]))
    return olduri


def visit_webp_picture(translator: nodes.NodeVisitor, node: webp_picture) -> None:
    # The wrapped image is the only child; it is visited normally afterwards
    # and renders the PNG <img> fallback.
    image = node[0]
    webp_uri = _PNG_SUFFIX.sub(".webp", _resolve_uri(translator, image))
    translator.body.append(
        f'<picture class="ps-picture"><source srcset="{webp_uri}" type="image/webp">'
    )


def depart_webp_picture(translator: nodes.NodeVisitor, node: webp_picture) -> None:
    translator.body.append("</picture>")


def wrap_images(app: Sphinx, doctree: nodes.document, docname: str) -> None:
    """Wrap every local PNG image of the doctree in a :class:`webp_picture`."""
    if app.builder.format != "html" or not app.config.webp_images_enable:
        return
    for image in list(doctree.findall(nodes.image)):
        uri = image.get("uri", "")
        # Skip external / data URIs and non-PNG images.
        if not uri or "://" in uri or uri.startswith("data:"):
            continue
        if not _PNG_SUFFIX.search(uri):
            continue
        picture = webp_picture()
        image.replace_self(picture)
        picture += image

    # Raw HTML blocks (e.g. the ``.. raw:: html`` tile grid on the examples
    # page) bypass image nodes, so wrap their <img> tags directly in the text.
    for raw in list(doctree.findall(nodes.raw)):
        if raw.get("format") != "html":
            continue
        text = raw.astext()
        if "<img" not in text:
            continue
        wrapped = _wrap_raw_images(text)
        if wrapped != text:
            raw.replace_self(nodes.raw("", wrapped, format="html"))


def _wrap_raw_images(text: str) -> str:
    """Wrap every local PNG ``<img>`` tag in *text* in a ``<picture>`` element."""

    def repl(match: re.Match[str]) -> str:
        tag = match.group(0)
        src_match = _SRC_ATTR.search(tag)
        if not src_match:
            return tag
        src = src_match.group(1)
        if "://" in src or src.startswith("data:") or not _PNG_SUFFIX.search(src):
            return tag
        webp = _PNG_SUFFIX.sub(".webp", src)
        return (
            f'<picture class="ps-picture">'
            f'<source srcset="{webp}" type="image/webp">'
            f"{tag}</picture>"
        )

    return _IMG_TAG.sub(repl, text)


def _referenced_pngs(outdir: Path) -> set[Path]:
    """Return the PNG files referenced by ``<img src="...">`` in the output HTML."""
    referenced: set[Path] = set()
    for html in outdir.rglob("*.html"):
        text = html.read_text(encoding="utf-8", errors="replace")
        for tag in _IMG_TAG.findall(text):
            match = _SRC_ATTR.search(tag)
            if not match:
                continue
            url = urllib.parse.unquote(match.group(1))
            if "://" in url or url.startswith("data:"):
                continue
            if not _PNG_SUFFIX.search(url):
                continue
            if url.startswith("/"):
                png = (outdir / url.lstrip("/")).resolve()
            else:
                png = (html.parent / url).resolve()
            # Only consider files inside the output directory.
            if png.is_relative_to(outdir):
                referenced.add(png)
    return referenced


def convert_images(app: Sphinx, exception: Exception | None) -> None:
    """Convert every referenced PNG in the output directory to a sibling WebP."""
    if exception is not None:
        return
    if app.builder.format != "html" or not app.config.webp_images_enable:
        return

    outdir = Path(app.builder.outdir).resolve()
    quality = app.config.webp_images_quality
    lossless = app.config.webp_images_lossless
    method = app.config.webp_images_method

    converted = 0
    for png in sorted(_referenced_pngs(outdir)):
        if not png.exists():
            continue
        webp = png.with_suffix(".webp")
        # Skip files that are already converted and up to date.
        if webp.exists() and webp.stat().st_mtime >= png.stat().st_mtime:
            continue
        try:
            with Image.open(png) as im:
                im.save(webp, "WEBP", lossless=lossless, quality=quality, method=method)
            converted += 1
        except Exception:
            logger.warning("webp_images: failed to convert %s", png, exc_info=True)

    if converted:
        logger.info("webp_images: %d image(s) converted to WebP", converted)


def setup(app: Sphinx) -> dict[str, object]:
    app.add_config_value("webp_images_enable", True, "html")
    app.add_config_value("webp_images_quality", 80, "html")
    app.add_config_value("webp_images_lossless", False, "html")
    app.add_config_value("webp_images_method", 4, "html")

    app.add_node(webp_picture, html=(visit_webp_picture, depart_webp_picture))
    app.connect("doctree-resolved", wrap_images)
    app.connect("build-finished", convert_images)

    return {"parallel_read_safe": True, "parallel_write_safe": True}
