# Copyright 2026 Christophe Le Douarec
"""Unit tests for export."""

import importlib
import io
import sys
import warnings
from pathlib import Path

import pytest
from pypdf import PdfReader, PdfWriter

import confluenceexport
from confluenceexport.config import Config
from confluenceexport.export import PdfExport


def _make_pdf(*widths: int) -> bytes:
    """Generate a PDF with one blank page per given width.

    The width identifies each page, so the order of the merged pages can be
    checked.

    Args:
        widths: Width of each page, in points.

    Returns:
        PDF document content.
    """
    writer = PdfWriter()
    for width in widths:
        writer.add_blank_page(width=width, height=100)
    output = io.BytesIO()
    writer.write(output)
    return output.getvalue()


class _FakeConfluenceClient:
    """Confluence client returning generated PDF documents."""

    def __init__(self, documents: dict[tuple[str, str], bytes]) -> None:
        """Constructs the fake client.

        Args:
            documents: PDF document for each (space, title).
        """
        self._documents = documents

    def export_page_in_pdf(self, space: str, title: str) -> bytes:
        """Return the PDF document of the page.

        Args:
            space: Confluence space.
            title: Page title.

        Returns:
            Page content in Pdf format.
        """
        return self._documents[space, title]


def test_pdf_export_merges_pages_in_order(tmp_path: Path) -> None:
    """All exported pages must be merged in one PDF, in configuration order."""
    client = _FakeConfluenceClient(
        {
            ("SPACE1", "Page A"): _make_pdf(101, 102),
            ("SPACE1", "Page B"): _make_pdf(103),
            ("SPACE2", "Page C"): _make_pdf(104, 105),
        },
    )
    config = Config(
        {
            "Server": {"Confluence": "http://test"},
            "Pages to export": {
                "SPACE1": ["Page A", "Page B"],
                "SPACE2": "Page C",
            },
        },
    )
    destination = tmp_path / "Documentation.pdf"

    PdfExport(client, config, str(destination)).export()

    reader = PdfReader(destination)
    widths = [int(page.mediabox.width) for page in reader.pages]
    assert widths == [101, 102, 103, 104, 105]


def test_export_module_import_emits_no_deprecation_warning(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Importing the export module must not emit any deprecation warning.

    A module-level warning is only emitted on the first import, so the export
    module and its PDF library are removed from the module cache before being
    imported again. The cache is restored after the test.
    """
    for name in list(sys.modules):
        if name == "confluenceexport.export" or name.split(".")[0] in {
            "pypdf",
            "PyPDF2",
        }:
            monkeypatch.delitem(sys.modules, name)
    monkeypatch.setattr(confluenceexport, "export", confluenceexport.export)

    with warnings.catch_warnings():
        warnings.simplefilter("error", DeprecationWarning)
        importlib.import_module("confluenceexport.export")
