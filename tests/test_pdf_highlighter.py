
import hashlib

import pymupdf
import pytest

from src.pdf_highlighter import (
    normalize,
    find_evidence,
    render_highlighted_page
)


@pytest.fixture
def sample_pdf(tmp_path):

    path = tmp_path / "research.pdf"

    with pymupdf.open() as doc:

        page = doc.new_page()

        page.insert_text(
            (50, 100),
            "Model Alpha achieved 92.5% accuracy."
        )

        page = doc.new_page()

        page.insert_text(
            (50, 100),
            "Experimental methodology."
        )

        doc.save(path)

    return path


def test_unicode_normalization():
    assert normalize("efﬁcient") == "efficient"


def test_whitespace_normalization():
    assert normalize("Model   Alpha\naccuracy") == (
        "Model Alpha accuracy"
    )


def test_exact_highlight(sample_pdf):

    result = render_highlighted_page(
        sample_pdf,
        1,
        "Model Alpha achieved 92.5% accuracy."
    )

    assert result["highlight_found"]
    assert result["regions"] > 0


def test_fabricated_quote(sample_pdf):

    result = render_highlighted_page(
        sample_pdf,
        1,
        "Model Alpha achieved 100% accuracy."
    )

    assert not result["highlight_found"]


def test_wrong_page(sample_pdf):

    result = render_highlighted_page(
        sample_pdf,
        2,
        "Model Alpha achieved 92.5% accuracy."
    )

    assert not result["highlight_found"]


def test_empty_quote(sample_pdf):

    with pymupdf.open(sample_pdf) as doc:

        matches, method = find_evidence(doc[0], "")

        assert matches == []
        assert method == "NOT_FOUND"


def test_invalid_page(sample_pdf):

    with pytest.raises(ValueError):

        render_highlighted_page(
            sample_pdf,
            999,
            "Model Alpha"
        )


def test_png_output(sample_pdf):

    result = render_highlighted_page(
        sample_pdf,
        1,
        "Model Alpha"
    )

    assert result["image"].startswith(
        b"\x89PNG\r\n\x1a\n"
    )


def test_original_pdf_unchanged(sample_pdf):

    before = hashlib.sha256(
        sample_pdf.read_bytes()
    ).hexdigest()

    render_highlighted_page(
        sample_pdf,
        1,
        "Model Alpha"
    )

    after = hashlib.sha256(
        sample_pdf.read_bytes()
    ).hexdigest()

    assert before == after
