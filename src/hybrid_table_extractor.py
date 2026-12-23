from src.native_table_detector import (
    detect_native_tables,
    find_expanded_region
)

from src.automatic_table_reconstructor import (
    reconstruct_automatically
)

from src.table_quality import assess_table_quality


def extract_hybrid_table(pdf_path, record):

    page_number = record["page_number"]

    original_bbox = record["bbox"]

    candidates = detect_native_tables(
        pdf_path,
        page_number
    )

    expanded = find_expanded_region(
        original_bbox,
        candidates
    )

    bbox = (
        expanded["bbox"]
        if expanded is not None
        else original_bbox
    )

    result = reconstruct_automatically(
        pdf_path=pdf_path,
        page_number=page_number,
        bbox=bbox
    )

    output = {
        "filename": record["filename"],
        "page_number": page_number,
        "table_number": record.get("table_number", 1),
        "section_title": record.get("section_title", ""),
        "original_bbox": original_bbox,
        "selected_bbox": bbox,
        "native_region_found": expanded is not None,
        "original_rows": record["rows"],
        "geometry_status": result["status"],
        "quality": None,
        "structured_table": None,
        "native_table": expanded,
        "eligible_for_numerical_reasoning": False
    }

    if result["status"] == "RECONSTRUCTED":

        quality = assess_table_quality(result)

        output["quality"] = quality

        result["normalized_headers"] = quality["headers"]

        output["structured_table"] = result

        if quality["status"] == "STRUCTURALLY_VALID":

            output["status"] = "STRUCTURED_CANDIDATE"

            output["method"] = "HYBRID_GEOMETRY"

            return output

    if expanded is not None:

        output["status"] = "NATIVE_FALLBACK"

        output["method"] = "PYMUPDF_NATIVE"

    else:

        output["status"] = "ORIGINAL_FALLBACK"

        output["method"] = "PDFPLUMBER_ORIGINAL"

    return output