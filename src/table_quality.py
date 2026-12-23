import re
import unicodedata

from src.numeric_normalizer import normalize_numeric


MISSING_VALUES = {
    "", "-", "—", "–", "N/A", "NA"
}


def normalize_text(value):

    if value is None:
        return ""

    return " ".join(
        unicodedata.normalize(
            "NFKC", str(value)
        ).split()
    )


def normalize_headers(headers):

    normalized = []
    previous_metric = None

    for raw_header in headers:

        header = normalize_text(raw_header)
        key = header.casefold()

        if key in {"#params", "parameters", "params"}:

            header = "Parameters"
            previous_metric = "Parameters"

        elif key in {"#flops", "flops"}:

            header = "FLOPS"
            previous_metric = "FLOPS"

        elif key.startswith("ratio-to-"):

            if previous_metric:

                header = (
                    f"{previous_metric} {header}"
                )

        else:

            previous_metric = None

        normalized.append(header)

    return normalized


def is_metric_header(header):

    key = header.casefold()

    return any(
        term in key
        for term in [
            "accuracy",
            "acc.",
            "parameters",
            "flops",
            "ratio",
            "error",
            "# layers",
            "channels"
        ]
    )


def is_metric_value(value):

    text = normalize_text(value)

    if text.upper() in MISSING_VALUES:
        return True

    if normalize_numeric(text)["is_numeric"]:
        return True

    if re.fullmatch(
        r"\d+(?:\.\d+)?\s*[x×]",
        text,
        re.IGNORECASE
    ):
        return True

    return False


def assess_table_quality(table):

    headers = normalize_headers(
        table.get("headers", [])
    )

    rows = table.get("rows", [])
    cells = table.get("cells", [])

    issues = []

    width = len(headers)

    if width < 2:
        issues.append("Insufficient columns.")

    if not rows:
        issues.append("No data rows.")

    if any(not header for header in headers):
        issues.append("Missing headers.")

    if len(set(h.casefold() for h in headers)) != width:
        issues.append("Duplicate headers.")

    if any(len(row) != width for row in rows):
        issues.append("Inconsistent row widths.")

    identity_headers = {
        "model",
        "method",
        "architecture",
        "network"
    }

    has_identity = bool(
        headers
        and headers[0].casefold() in identity_headers
    )

    if not has_identity:
        issues.append("Missing explicit row identity column.")

    if any(
        not row or not normalize_text(row[0])
        for row in rows
    ):
        issues.append("Missing row identity.")

    metric_columns = [
        index
        for index, header in enumerate(headers)
        if is_metric_header(header)
    ]

    if not metric_columns:
        issues.append("No recognized metric columns.")

    invalid_metrics = []

    for row_index, row in enumerate(rows):

        for column_index in metric_columns:

            if column_index >= len(row):
                continue

            if not is_metric_value(row[column_index]):

                invalid_metrics.append({
                    "row": row_index,
                    "column": column_index,
                    "value": row[column_index]
                })

    if invalid_metrics:
        issues.append("Unrecognized metric values.")

    populated_cells = sum(
        bool(normalize_text(value))
        for row in rows
        for value in row
    )

    provenance_cells = 0

    if len(cells) != len(rows):

        issues.append("Cell provenance row mismatch.")

    else:

        for row, cell_row in zip(rows, cells):

            if len(row) != len(cell_row):

                issues.append(
                    "Cell provenance column mismatch."
                )

                continue

            for value, cell in zip(row, cell_row):

                if not normalize_text(value):
                    continue

                if (
                    normalize_text(cell.get("text"))
                    == normalize_text(value)
                    and cell.get("bbox") is not None
                ):

                    provenance_cells += 1

    coverage = (
        provenance_cells / populated_cells
        if populated_cells else 0
    )

    if coverage < 1:

        issues.append("Incomplete cell provenance.")

    return {
        "status": (
            "STRUCTURALLY_VALID"
            if not issues
            else "REVIEW_REQUIRED"
        ),
        "headers": headers,
        "row_count": len(rows),
        "column_count": width,
        "has_row_identity": has_identity,
        "metric_columns": metric_columns,
        "invalid_metrics": invalid_metrics,
        "provenance_coverage": coverage,
        "issues": issues
    }