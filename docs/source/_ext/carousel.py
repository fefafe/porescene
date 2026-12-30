"""Sphinx extensions for figures and carousels.

Regular figures accept optional metadata alongside their normal caption::

    .. figure:: /_static/image/example/figure-drying.png
       :figclass: ps-figure
       :source: Evans et al. (2026), Zenodo. https://doi.org/10.1234/abc
       :license: CC-BY-4.0
       :credit: Visualization by Felix Faber / OVGU Magdeburg

       Microstructure of a freeze-dried sugar solution.

``source`` and ``credit`` are free-text fields; HTTP(S), DOI, and ``www.``
URLs in them are linked.
``license`` is rendered as a canonical, case-sensitive SPDX identifier and
linked to the license steward's canonical URL, never to spdx.org.  Common
author-facing spellings such as ``CC BY 4.0`` and known canonical license URLs
are normalized to their SPDX identifiers (for example, ``CC-BY-4.0``).  For a
license outside the built-in table, ``license-url`` supplies the actual
canonical URL; unknown identifiers otherwise remain plain text.  Every field
is optional, and missing or whitespace-only fields produce no row or extra
caption spacing.  A ``<field>-label`` option overrides a row label; a quoted
empty label suppresses the prefix.

The ``slide`` directive remains available for carousels.  Carousel options are
fallbacks for each slide, field by field, and the same metadata renderer is
used for regular figures and slides.  The ``copyright`` and ``license-url``
options are accepted as well.

Autoplay pauses while the pointer hovers the carousel or keyboard focus is
inside it. A play/pause toggle in the upper right corner (styled like the
copy button of code blocks) indicates the effective state: pause bars while
the rotation runs, a play triangle while stopped -- dimmed for a transient
stop (hover/focus), solid and brand-colored after an explicit click. Clicking
the toggle latches or releases the pause; keyboard focus on the toggle itself
does not pause the rotation, so activating "play" via keyboard takes effect
immediately.

With ``:shuffle:`` the slide order is randomized on each page load
(client-side, Fisher-Yates); the static HTML keeps the authored order, so
without JavaScript the carousel degrades to the authored sequence.
"""

from __future__ import annotations

import re
from html import escape

from docutils import nodes
from docutils.parsers.rst import directives
from sphinx.application import Sphinx
from sphinx.directives.patches import Figure as SphinxFigure
from sphinx.util.docutils import SphinxDirective

# Default autoplay interval (ms) when ``:interval:`` is omitted
_DEFAULT_INTERVAL = 5000

# General figure metadata.  Each field also accepts a "<name>-label" option
# overriding its displayed label.
_FIGURE_META_FIELDS = (
    ("source", "Source"),
    ("license", "License"),
    ("credit", "Credit"),
    ("copyright", "Copyright"),
)
_FIGURE_META_KEYS = tuple(
    key for field, _ in _FIGURE_META_FIELDS for key in (field, f"{field}-label")
)
_ALL_META_KEYS = tuple(dict.fromkeys((*_FIGURE_META_KEYS, "license-url")))

# Node attribute used to hand a figure's own metadata to the renderer.  It is
# removed before the node reaches the HTML writer.
_META_ATTR = "ps_meta"

# Case-sensitive SPDX identifiers (keys) and canonical license-steward URLs
# (values). Identifiers were verified against the SPDX JSON license list; URLs
# were verified against the official Creative Commons and Open Data Commons sites.
# SPDX supplies the visible identifiers, not the link targets.
_LICENSE_URLS = {
    "CC0-1.0": "https://creativecommons.org/publicdomain/zero/1.0/",
    "CC-BY-4.0": "https://creativecommons.org/licenses/by/4.0/",
    "CC-BY-SA-4.0": "https://creativecommons.org/licenses/by-sa/4.0/",
    "CC-BY-NC-4.0": "https://creativecommons.org/licenses/by-nc/4.0/",
    "CC-BY-NC-SA-4.0": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
    "CC-BY-ND-4.0": "https://creativecommons.org/licenses/by-nd/4.0/",
    "CC-BY-NC-ND-4.0": "https://creativecommons.org/licenses/by-nc-nd/4.0/",
    "ODC-By-1.0": "https://opendatacommons.org/licenses/by/1-0/",
}

# Common author-facing spellings are accepted for convenience, but the rendered
# value is always the canonical, case-sensitive SPDX identifier.  Unknown
# identifiers are deliberately not sent to spdx.org: a custom license can use
# ``license-url`` to name its actual license steward instead.
_LICENSE_URL_IDS = {
    url.rstrip("/"): identifier for identifier, url in _LICENSE_URLS.items()
}
_LICENSE_ALIASES = {
    "CC0": "CC0-1.0",
    "CC0 1.0": "CC0-1.0",
    "CC BY 4.0": "CC-BY-4.0",
    "CC BY-SA 4.0": "CC-BY-SA-4.0",
    "CC BY-NC 4.0": "CC-BY-NC-4.0",
    "CC BY-NC-SA 4.0": "CC-BY-NC-SA-4.0",
    "CC BY-ND 4.0": "CC-BY-ND-4.0",
    "CC BY-NC-ND 4.0": "CC-BY-NC-ND-4.0",
    "Creative Commons Attribution 4.0 International": "CC-BY-4.0",
    "Creative Commons Attribution-ShareAlike 4.0 International": "CC-BY-SA-4.0",
    "Creative Commons Attribution-NonCommercial 4.0 International": "CC-BY-NC-4.0",
    (
        "Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International"
    ): "CC-BY-NC-SA-4.0",
    "Creative Commons Attribution-NoDerivatives 4.0 International": "CC-BY-ND-4.0",
    (
        "Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International"
    ): "CC-BY-NC-ND-4.0",
    "ODC By 1.0": "ODC-By-1.0",
    "Open Data Commons Attribution License 1.0": "ODC-By-1.0",
}

# Generate the license alternative from the mapping so every supported canonical
# identifier is recognized. General URL matching remains case-insensitive;
# SPDX identifier matching is deliberately case-sensitive.
_LICENSE_PATTERN = "|".join(
    re.escape(identifier) for identifier in sorted(_LICENSE_URLS, key=len, reverse=True)
)
_TOKEN_RE = re.compile(
    r"(?P<url>(?i:https?://[^\s<>\"']+|doi\.org/[^\s<>\"']+"
    r"|www\.[^\s<>\"']+))"
    rf"|(?P<lic>\b(?:{_LICENSE_PATTERN})\b)"
)
# Sentence punctuation that belongs to the prose rather than to a trailing URL.
_TRAILING_PUNCT = ".,;:!)"

_NEXT_BUTTON = (
    '<button class="ps-carousel-btn ps-carousel-prev" type="button" '
    'aria-label="Previous slide">&#10094;</button>'
    '<button class="ps-carousel-btn ps-carousel-next" type="button" '
    'aria-label="Next slide">&#10095;</button>'
    '<div class="ps-carousel-dots"></div>'
)


class credit_link(nodes.reference):
    """An external credit link that opens in a new tab."""


def visit_credit_link(translator: nodes.NodeVisitor, node: credit_link) -> None:
    """Render a credit link with ``target="_blank"`` (docutils cannot emit it)."""
    href = escape(node["refuri"], quote=True)
    text = escape(node.astext())
    classes = escape(
        " ".join(["reference", "external", *node.get("classes", [])]), quote=True
    )
    translator.body.append(
        f'<a class="{classes}" href="{href}" target="_blank" '
        f'rel="noopener noreferrer">{text}</a>'
    )
    raise nodes.SkipNode


def _linkify(text: str) -> list[nodes.Node]:
    """
    Split *text* into Text/credit_link nodes.

    URLs become hyperlinks whose text is the URL itself (APA reference
    style). Exact, case-sensitive SPDX identifiers remain as link text and link
    to the license steward's canonical URL. Noncanonical or unknown license
    names are left as plain text.
    """
    result: list[nodes.Node] = []
    pos = 0
    for match in _TOKEN_RE.finditer(text):
        if match.group("lic"):
            if match.start() > pos:
                result.append(nodes.Text(text[pos : match.start()]))
            name = match.group("lic")
            url = _LICENSE_URLS.get(name)
            if url is None:
                result.append(nodes.Text(name))
            else:
                result.append(
                    credit_link("", name, refuri=url, classes=["ps-license-link"])
                )
            pos = match.end()
            continue
        url = match.group("url")
        trail = ""
        while url and url[-1] in _TRAILING_PUNCT:
            trail = url[-1] + trail
            url = url[:-1]
        if not url:
            continue
        if match.start() > pos:
            result.append(nodes.Text(text[pos : match.start()]))
        href = url if url.lower().startswith("http") else f"https://{url}"
        result.append(credit_link("", url, refuri=href))
        if trail:
            result.append(nodes.Text(trail))
        pos = match.end()
    if pos < len(text):
        result.append(nodes.Text(text[pos:]))
    return result


def _has_text(value: object) -> bool:
    """Whether a metadata option contains a non-whitespace value."""
    return value is not None and bool(str(value).strip())


def _license_nodes(value: str, url: str | None = None) -> list[nodes.Node]:
    """Return a canonical SPDX label linked to its license steward.

    SPDX is a naming system, not the license steward.  Consequently unknown
    identifiers are left as text rather than being linked to spdx.org; an
    explicit ``license-url`` is available for licenses outside the built-in
    table.
    """
    identifier = value.strip()
    identifier = _LICENSE_ALIASES.get(identifier, identifier)
    identifier = _LICENSE_URL_IDS.get(identifier.rstrip("/"), identifier)
    if identifier in _LICENSE_URLS:
        return _linkify(identifier)
    if url and url.strip():
        return [
            credit_link("", identifier, refuri=url.strip(), classes=["ps-license-link"])
        ]
    return [nodes.Text(identifier)]


def _render_figure_meta(
    figure: nodes.figure,
    defaults: dict[str, str] | None = None,
) -> None:
    """Append the populated metadata rows to *figure*'s caption.

    The normal caption is left untouched and remains the first content in the
    caption.  Each metadata value is an inline node styled as a block row,
    which is valid in docutils' HTML caption representation and lets CSS
    collapse the rows cleanly when fields are absent.  No caption or row is
    created for missing or whitespace-only values.
    """
    own = figure.attributes.pop(_META_ATTR, {})
    defaults = defaults or {}
    parts: list[tuple[str, str, str, str | None]] = []
    for key, default_label in _FIGURE_META_FIELDS:
        value = own.get(key) or defaults.get(key)
        if not _has_text(value):
            continue
        label_value = own.get(f"{key}-label")
        if label_value is None:
            label_value = defaults.get(f"{key}-label")
        if label_value is None:
            label_value = default_label
        label = str(label_value).strip()
        if label in {'""', "''"}:
            label = ""
        license_url = own.get("license-url") or defaults.get("license-url")
        parts.append((key, label, str(value).strip(), license_url))

    if not parts:
        return

    # Sphinx normally assigns figure IDs while processing an authored caption.
    # A metadata-only caption is created after that pass, so register an ID here
    # to keep Sphinx's figure-number/permalink handling warning-free.
    document = getattr(figure, "document", None)
    if document is not None and not figure["ids"]:
        document.set_id(figure)

    # Use a direct child lookup: a caption nested in a legend is not the
    # figure's own caption.  If necessary, insert before a legend so docutils
    # emits one valid figcaption rather than a second one.
    caption = next(
        (child for child in figure.children if isinstance(child, nodes.caption)),
        None,
    )
    if caption is None:
        caption = nodes.caption()
        insert_at = next(
            (
                i
                for i, child in enumerate(figure.children)
                if isinstance(child, nodes.legend)
            ),
            len(figure.children),
        )
        figure.insert(insert_at, caption)
    if not caption.astext().strip():
        if "ps-no-caption" not in caption["classes"]:
            caption["classes"].append("ps-no-caption")
        if "ps-no-caption" not in figure["classes"]:
            figure["classes"].append("ps-no-caption")

    for key, label, value, license_url in parts:
        line = nodes.inline(
            classes=[
                "ps-figure-meta",
                f"ps-figure-meta-{key}",
                # Keep the old hook for carousel CSS and user customizations.
                "ps-carousel-meta",
            ]
        )
        if label:
            line += nodes.Text(f"{label}: ")
        value_nodes = (
            _license_nodes(value, license_url) if key == "license" else _linkify(value)
        )
        for node in value_nodes:
            line += node
        caption += line

    if "ps-has-metadata" not in figure["classes"]:
        figure["classes"].append("ps-has-metadata")


def _render_pending_metadata(_app: Sphinx, doctree: nodes.document) -> None:
    """Render metadata on ordinary figures after all directives have run."""
    for figure in doctree.findall(nodes.figure):
        if _META_ATTR in figure.attributes:
            _render_figure_meta(figure)


class FigureDirective(SphinxFigure):
    """A standard Sphinx figure with optional source/license/credit metadata."""

    option_spec = {
        **SphinxFigure.option_spec,
        **{key: directives.unchanged for key in _ALL_META_KEYS},
    }

    def run(self) -> list[nodes.Node]:
        # Image.run() turns every remaining option into an image attribute, so
        # consume metadata before delegating to the standard figure directive.
        meta: dict[str, str] = {}
        for key in _ALL_META_KEYS:
            if key not in self.options:
                continue
            value = self.options.pop(key)
            # An empty local value does not mask a carousel-wide default.
            if _has_text(value):
                meta[key] = value
        result = super().run()
        if meta:
            for node in result:
                figures = (
                    [node]
                    if isinstance(node, nodes.figure)
                    else list(node.findall(nodes.figure))
                )
                for figure in figures:
                    figure[_META_ATTR] = dict(meta)
        return result


class SlideDirective(FigureDirective):
    """The original credit-capable carousel slide, retained as an alias API."""


class CarouselDirective(SphinxDirective):
    """Wrap nested figures/images into a ``.ps-carousel`` slider."""

    has_content = True
    option_spec = {
        "interval": directives.positive_int,
        "class": directives.class_option,
        "shuffle": directives.flag,
        **{key: directives.unchanged for key in _ALL_META_KEYS},
    }

    def run(self) -> list[nodes.Node]:
        parsed = nodes.Element()
        self.state.nested_parse(self.content, self.content_offset, parsed)

        slides: list[nodes.figure] = []
        for child in parsed.children:
            if isinstance(child, nodes.figure):
                slides.append(child)
            elif isinstance(child, nodes.image):
                # A bare `.. image::` becomes a slide too, wrapped so the
                # `.ps-carousel-slide img` selector still matches.
                slides.append(nodes.figure("", child))

        if not slides:
            error = self.state_machine.reporter.error(
                "carousel: expected at least one nested 'figure' or 'image'.",
                nodes.literal_block(self.block_text, self.block_text),
                line=self.lineno,
            )
            return [error]

        defaults = {
            key: self.options[key]
            for key in _ALL_META_KEYS
            if _has_text(self.options.get(key))
        }

        for i, figure in enumerate(slides):
            figure["classes"].append("ps-carousel-slide")
            if i == 0:
                figure["classes"].append("is-active")
            for image in figure.findall(nodes.image):
                image["loading"] = "lazy"
                # Without an explicit alt, Sphinx falls back to the file name;
                # treat un-described slides as decorative instead (the caption
                # is the text alternative).
                if not image.get("alt"):
                    image["alt"] = ""
            # Merge carousel defaults field by field, then render immediately.
            # Ordinary figures are rendered by the doctree-read handler below;
            # popping the attribute here prevents a second rendering pass.
            own = figure.attributes.get(_META_ATTR, {})
            merged = {**defaults, **own}
            if merged:
                figure[_META_ATTR] = merged
            _render_figure_meta(figure)

        interval = self.options.get("interval", _DEFAULT_INTERVAL)
        classes = " ".join(["ps-carousel", *self.options.get("class", [])])
        # ``:shuffle:`` is evaluated client-side on each page load; the data
        # attribute tells carousel.js to randomize the slide order. The static
        # HTML keeps the authored order as a no-JavaScript fallback.
        shuffle_attr = ' data-shuffle="true"' if "shuffle" in self.options else ""
        open_html = (
            f'<div class="{classes}" data-interval="{interval}"{shuffle_attr}>'
            '<div class="ps-carousel-track">'
        )
        close_html = f"</div>{_NEXT_BUTTON}</div>"

        return [
            nodes.raw("", open_html, format="html"),
            *slides,
            nodes.raw("", close_html, format="html"),
        ]


def setup(app: Sphinx) -> dict[str, object]:
    app.add_node(credit_link, html=(visit_credit_link, None))
    # Extend the standard directive rather than introducing a second figure
    # syntax.  ``override`` is required because Sphinx registers its own figure
    # directive during initialization.  The original slide/credit API remains
    # registered below for existing carousel documents.
    app.add_directive("figure", FigureDirective, override=True)
    app.add_directive("carousel", CarouselDirective)
    app.add_directive("slide", SlideDirective)
    app.connect("doctree-read", _render_pending_metadata)
    app.add_css_file("carousel.css")
    app.add_js_file("carousel.js")
    return {"parallel_read_safe": True, "parallel_write_safe": True}
