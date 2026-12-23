
import pymupdf

from src.column_detector import (
    detect_column_boundaries
)

from src.header_detector import (
    detect_header_lines
)

from src.table_geometry import (
    reconstruct_geometry
)


def reconstruct_automatically(
    pdf_path,
    page_number,
    bbox
):

    with pymupdf.open(pdf_path) as pdf:

        if not 1 <= page_number <= len(pdf):
            raise ValueError("Invalid page number.")

        page = pdf[page_number - 1]

        words = page.get_text(
            "words",
            clip=pymupdf.Rect(bbox)
        )

    if not words:

        return {
            "status": "REJECTED",
            "reason": "No extractable words."
        }

    boundaries = detect_column_boundaries(
        words=words,
        bbox=bbox
    )

    if len(boundaries) < 3:

        return {
            "status": "REJECTED",
            "reason": "Insufficient detected columns."
        }

    header_result = detect_header_lines(
        words,
        boundaries
    )

    if header_result["header_lines"] is None:

        return {
            "status": "UNCERTAIN",
            "reason": "Header structure could not be inferred.",
            "column_boundaries": boundaries,
            "header_detection": header_result
        }

    result = reconstruct_geometry(
        pdf_path=pdf_path,
        page_number=page_number,
        bbox=bbox,
        column_boundaries=boundaries,
        header_lines=header_result["header_lines"]
    )

    result.update({
        "status": "RECONSTRUCTED",
        "filename": str(pdf_path),
        "column_boundaries": boundaries,
        "header_lines": header_result["header_lines"],
        "header_detection_method": header_result["method"]
    })

    return result
