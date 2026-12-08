#!/usr/bin/env python3
# bmde - Bare Metal Development Environment CLI
# Copyright (C) 2026  Aleix Mariné Tena (AleixMT)
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.

"""Renders a page of the documentation into a standalone PDF.

The page is converted with the same Markdown extensions as the site (mkdocs.yml), so it is written once for both.
Links to other pages of the documentation point to the published site, since they are not in the PDF, and the parts
between <!-- pdf-skip-start --> and <!-- pdf-skip-end --> are left out of the PDF (e.g. the link to the PDF itself).

    scripts/render-pdf.py docs/getting-started/linux_students.md guide.pdf
"""

from __future__ import annotations

import argparse
import html
import posixpath
import re
import subprocess
from pathlib import Path

import markdown
from weasyprint import HTML

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
SKIP_RE = re.compile(r"<!-- pdf-skip-start -->.*?<!-- pdf-skip-end -->", re.DOTALL)
HREF_RE = re.compile(r'href="([^"#:]+\.md)(#[^"]*)?"')
TITLE_RE = re.compile(r"^# (.+)$", re.MULTILINE)

CSS = """
@page {
  size: A4;
  margin: 2.2cm 2cm 2cm 2cm;
  @top-left { content: string(doc-title); font-size: 8pt; color: #555; }
  @top-right { content: "pág. " counter(page); font-size: 8pt; color: #555; }
}
@page :first { @top-left { content: none; } @top-right { content: none; } }
html { font-family: "DejaVu Sans", sans-serif; font-size: 10pt; line-height: 1.4; }
h1 { string-set: doc-title content(); }
.cover { page-break-after: always; text-align: center; padding-top: 6cm; }
.cover h1 { font-size: 22pt; margin-bottom: 1.5cm; }
.cover p { font-size: 11pt; }
.cover .updated { margin-top: 4cm; font-size: 9pt; color: #555; }
.toc { page-break-after: always; }
.toc ul { list-style: none; padding-left: 1.2em; }
.toc > ul { padding-left: 0; }
.toc a { color: inherit; text-decoration: none; }
.toc a::after { content: leader(".") target-counter(attr(href), page); }
h2 { margin-top: 1.6em; border-bottom: 1px solid #999; }
h2, h3 { page-break-after: avoid; }
a { color: #00695c; }
code { font-family: "DejaVu Sans Mono", monospace; font-size: 8.5pt; background: #f2f2f2; padding: 0 2px; }
pre { background: #f2f2f2; padding: 6px 8px; border-left: 3px solid #009688; white-space: pre-wrap;
      page-break-inside: avoid; }
pre code { padding: 0; }
table { border-collapse: collapse; width: 100%; margin: 0.8em 0; font-size: 8.5pt; page-break-inside: avoid; }
th, td { border: 1px solid #bbb; padding: 3px 5px; text-align: left; vertical-align: top; }
th { background: #e0f2f1; }
.admonition { border-left: 4px solid #009688; background: #f5f5f5; padding: 4px 10px; margin: 0.8em 0;
              page-break-inside: avoid; }
.admonition.warning { border-color: #ff9100; }
.admonition-title { font-weight: bold; margin: 2px 0; }
"""


def site_url() -> str:
    """The URL where the documentation is published, from mkdocs.yml."""
    match = re.search(r"^site_url:\s*(\S+)", (ROOT / "mkdocs.yml").read_text(), re.MULTILINE)
    if match is None:
        raise ValueError("site_url not found in mkdocs.yml")
    return match.group(1).rstrip("/") + "/"


def page_url(page: Path, link: str) -> str:
    """URL in the published site of LINK (e.g. installation.md), a relative link of the page PAGE of docs/."""
    target = posixpath.normpath(posixpath.join(posixpath.dirname(page.relative_to(DOCS).as_posix()), link))
    # The site uses directory URLs: docs/a/b.md is published as a/b/, and docs/a/index.md as a/
    target = target.removesuffix(".md")
    target = target.removesuffix("index") if target == "index" or target.endswith("/index") else target + "/"
    return site_url() + target


def git_revision() -> str:
    """Date and commit of the last change of the repository, shown in the PDF to tell its version."""
    try:
        return subprocess.run(
            ["git", "log", "-1", "--format=%cs (commit %h)"], cwd=ROOT, check=True, capture_output=True, text=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def render(page: Path) -> str:
    """HTML of the PDF of the documentation page PAGE: a cover, a table of contents and the page."""
    text = SKIP_RE.sub("", page.read_text(encoding="utf-8"))
    title_match = TITLE_RE.search(text)
    if title_match is None:
        raise ValueError(f"{page} has no title (# ...)")
    title = title_match.group(1)
    # The title and the line after it go to the cover
    body_text = text[title_match.end() :].lstrip("\n")
    subtitle, _, body_text = body_text.partition("\n\n")

    md = markdown.Markdown(
        extensions=["toc", "tables", "admonition", "attr_list", "md_in_html", "pymdownx.superfences"],
        extension_configs={"toc": {"toc_depth": "2-3"}},
    )
    body = md.convert(body_text)
    body = HREF_RE.sub(lambda m: f'href="{page_url(page, m.group(1))}{m.group(2) or ""}"', body)
    # The toc extension sets it when converting
    toc = getattr(md, "toc", "")

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<meta name="author" content="Departamento de Ingeniería Informática y Matemáticas (DEIM), URV">
<style>{CSS}</style>
</head>
<body>
<section class="cover">
<h1>{html.escape(title)}</h1>
<p>{html.escape(subtitle)}</p>
<p class="updated">Actualizado: {html.escape(git_revision())}<br>
<a href="{site_url()}">{site_url()}</a></p>
</section>
<nav class="toc"><h2>Tabla de contenidos</h2>{toc}</nav>
{body}
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("page", type=Path, help="Markdown page of docs/")
    parser.add_argument("output", type=Path, help="PDF to write")
    args = parser.parse_args()

    page = args.page.resolve()
    HTML(string=render(page), base_url=str(page.parent)).write_pdf(args.output)
    print(f"Generated {args.output} from {args.page}")


if __name__ == "__main__":
    main()
