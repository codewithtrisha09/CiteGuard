
import json
from pathlib import Path

import pdfplumber
import pymupdf


ROOT = Path(__file__).resolve().parent.parent

OUTPUT = ROOT / "evaluation/v3_results"

OUTPUT.mkdir(parents=True, exist_ok=True)


TARGETS = [
    ("EfficientNet_2019.pdf", 6),
    ("DenseNet_2016.pdf", 4),
    ("ResNet_2015.pdf", 7)
]


STRATEGIES = {
    "DEFAULT": {},
    "LINES_STRICT": {
        "vertical_strategy": "lines_strict",
        "horizontal_strategy": "lines_strict"
    },
    "TEXT_TEXT": {
        "vertical_strategy": "text",
        "horizontal_strategy": "text",
        "min_words_vertical": 3,
        "min_words_horizontal": 1
    },
    "TEXT_LINES": {
        "vertical_strategy": "text",
        "horizontal_strategy": "lines",
        "min_words_vertical": 3
    }
}


def describe_table(table):

    rows = table.extract()

    return {
        "bbox": list(table.bbox),
        "row_count": len(rows),
        "column_count": max(
            (len(row) for row in rows),
            default=0
        ),
        "rows": rows
    }


results = []


for filename, page_number in TARGETS:

    path = ROOT / "data/pdfs" / filename

    print("\n" + "=" * 70)
    print(filename, "| Page", page_number)
    print("=" * 70)

    with pdfplumber.open(path) as pdf:

        page = pdf.pages[page_number - 1]

        for name, settings in STRATEGIES.items():

            try:

                tables = page.find_tables(
                    table_settings=settings
                )

                candidates = [
                    describe_table(table)
                    for table in tables
                ]

                results.append({
                    "filename": filename,
                    "page_number": page_number,
                    "strategy": name,
                    "tables": candidates
                })

                print(
                    f"\n{name}: "
                    f"{len(candidates)} candidates"
                )

                for i, table in enumerate(
                    candidates, 1
                ):

                    print(
                        f"  Table {i}: "
                        f"{table['row_count']} rows, "
                        f"{table['column_count']} columns"
                    )

                    print(
                        "  First row:",
                        table["rows"][0]
                        if table["rows"] else []
                    )

            except Exception as error:

                print(name, "ERROR:", error)

    with pymupdf.open(path) as pdf:

        page = pdf[page_number - 1]

        try:

            finder = page.find_tables()

            candidates = [
                describe_table(table)
                for table in finder.tables
            ]

            results.append({
                "filename": filename,
                "page_number": page_number,
                "strategy": "PYMUPDF_NATIVE",
                "tables": candidates
            })

            print(
                "\nPYMUPDF_NATIVE:",
                len(candidates),
                "candidates"
            )

            for i, table in enumerate(
                candidates, 1
            ):

                print(
                    f"  Table {i}: "
                    f"{table['row_count']} rows, "
                    f"{table['column_count']} columns"
                )

                print(
                    "  First row:",
                    table["rows"][0]
                    if table["rows"] else []
                )

        except Exception as error:

            print("PYMUPDF_NATIVE ERROR:", error)


output_path = OUTPUT / "table_region_experiment.json"

output_path.write_text(
    json.dumps(
        results,
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

print("\nResults saved:", output_path)
