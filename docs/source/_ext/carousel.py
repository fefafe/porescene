"""
Sphinx extension: ``carousel``

Example::

    .. carousel::
       :interval: 2500
       :data-modification: Felix Faber, OVGU Magdeburg. Licensed under CC-BY-4.0.
       :data-modification-label: Visualization           # optional label override

       .. slide:: /_static/image/carousel/slide-0.png
          :data-source: Evans et al. (2026) Zenodo. https://doi.org/10.1234/abc

          Microstructure of a freeze-dried sugar solution.

Beneath each caption, one muted line per present credit field gives credit:
``Data source:`` (who produced the underlying data) and/or ``Data
modification:`` (who modified the data into the render). The lines sit
directly below each other, without a separator. The two fields are
independent because the data creator and the modifier are often different
people.

Both fields are optional. Author a slide as ``.. slide::`` -- a ``figure`` that
also accepts ``:data-source:`` and ``:data-modification:``. The carousel's own
options are the fallback for any slide that does not set its own, field by
field, so a shared credit is written once and overridden per slide where
needed. Each field additionally accepts a ``<field>-label`` option (e.g.
``:data-modification-label: Visualization``) that overrides the displayed
label, with the same slide-over-carousel fallback. A quoted empty label such as
``:data-modification-label: ""`` suppresses the prefix and renders the value as
a plain sentence.

URLs (``https://…``, ``doi.org/…``, ``www.…``) inside either field are rendered
as hyperlinks that open in a new tab, with the URL itself as link text (APA
reference style). Canonical, case-sensitive SPDX license identifiers
(``CC-BY-4.0``, ``CC0-1.0``, ``ODC-By-1.0``, …) remain as link text and are
linked to the license steward's canonical URL -- for example, ``CC-BY-4.0`` to
``https://creativecommons.org/licenses/by/4.0/``. SPDX supplies the identifiers,
not the link targets. Otherwise ``.. slide::`` behaves exactly like
``.. figure::`` (same image, caption and option handling).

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
from docutils.parsers.rst.directives.images import Figure
from sphinx.application import Sphinx
from sphinx.util.docutils import SphinxDirective

# Default autoplay interval (ms) when ``:interval:`` is omitted
_DEFAULT_INTERVAL = 5000

# The credit fields as (option name, default label) pairs, in render order.
# Each field also accepts a "<name>-label" option overriding its label.
_META_FIELDS = (
    ("data-source", "Data source"),
    ("data-modification", "Data modification"),
)

# All accepted credit option names: the fields plus their label overrides.
_META_KEYS = tuple(key for field, _ in _META_FIELDS for key in (field, f"{field}-label"))

# Node attribute used to hand a slide's own credit fields to the carousel.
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
    translator.body.append(
        f'<a class="reference external" href="{href}" target="_blank" '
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
                result.append(credit_link("", name, refuri=url))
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


def _render_meta(figure: nodes.figure, defaults: dict[str, str]) -> None:
    """
    Append the credit lines to *figure*'s caption.

    A slide's own fields (stored on the node by :class:`SlideDirective`) win
    over the carousel-wide *defaults*, field by field; the same fallback
    applies to the ``<field>-label`` options, which override the default
    labels from :data:`_META_FIELDS`. Quoted empty labels suppress the prefix.
    Each present field is rendered as its own muted line directly below the
    previous one, without a separator. The temporary attribute is removed again
    so it never reaches the output.
    """
    own = figure.attributes.pop(_META_ATTR, {})
    parts = []
    for key, default_label in _META_FIELDS:
        value = own.get(key) or defaults.get(key)
        if not value:
            continue
        label = (
            own.get(f"{key}-label") or defaults.get(f"{key}-label") or default_label
        ).strip()
        if label in {'""', "''"}:
            label = ""
        parts.append((label, value))
    if not parts:
        return
    caption = next(figure.findall(nodes.caption), None)
    if caption is None:
        caption = nodes.caption()
        figure += caption
    for label, value in parts:
        line = nodes.inline(classes=["ps-carousel-meta"])
        if label:
            line += nodes.Text(f"{label}: ")
        for node in _linkify(value.strip()):
            line += node
        caption += line


class SlideDirective(Figure):
    """A carousel slide: a ``figure`` that also accepts credit options."""

    option_spec = {
        **Figure.option_spec,
        **{key: directives.unchanged for key in _META_KEYS},
    }

    def run(self) -> list[nodes.Node]:
        # Read the credit fields before ``Figure.run`` consumes the options.
        meta = {key: self.options[key] for key in _META_KEYS if self.options.get(key)}
        result = super().run()
        if meta:
            for node in result:
                if isinstance(node, nodes.figure):
                    node[_META_ATTR] = meta
                    break
        return result


class CarouselDirective(SphinxDirective):
    """Wrap nested figures/images into a ``.ps-carousel`` slider."""

    has_content = True
    option_spec = {
        "interval": directives.positive_int,
        "class": directives.class_option,
        "shuffle": directives.flag,
        **{key: directives.unchanged for key in _META_KEYS},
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

        defaults = {key: self.options[key] for key in _META_KEYS if self.options.get(key)}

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
            _render_meta(figure, defaults)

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
    app.add_directive("carousel", CarouselDirective)
    app.add_directive("slide", SlideDirective)
    app.add_css_file("carousel.css")
    app.add_js_file("carousel.js")
    return {"parallel_read_safe": True, "parallel_write_safe": True}
